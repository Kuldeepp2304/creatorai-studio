"""Trend & Competitor Research Service with SSRF-safe public fetching and clear provenance."""

import ipaddress
import logging
import re
import socket
import xml.etree.ElementTree as ET
from urllib.parse import quote_plus, urlparse

import requests
from django.conf import settings

from .gemini_client import generate_structured_output, get_user_ai_context, sanitize_prompt_input
from .schemas import CompetitorAnalysisResponse, TrendAnalysisResponse

logger = logging.getLogger(__name__)

REQUEST_TIMEOUT = 8
USER_AGENT = "CreatorAIStudio/1.0 (+https://creatoraistudio.local)"


def is_safe_public_url(raw_url: str) -> tuple[bool, str]:
    """
    Validate that a user-supplied URL is strictly public HTTP/HTTPS and does not
    resolve to private, loopback, link-local, or reserved IP addresses (SSRF defense).
    """
    try:
        parsed = urlparse(raw_url.strip())
    except Exception:
        return False, "Invalid URL format."

    if parsed.scheme not in ("http", "https"):
        return False, "Only http:// and https:// URLs are allowed."
    if not parsed.hostname:
        return False, "URL must contain a valid domain name."

    hostname = parsed.hostname.lower()
    if hostname in ("localhost", "127.0.0.1", "::1", "0.0.0.0"):
        return False, "Local or internal addresses are not allowed."

    try:
        addr_info = socket.getaddrinfo(hostname, None)
        for item in addr_info:
            ip_str = item[4][0]
            ip_obj = ipaddress.ip_address(ip_str)
            if (
                ip_obj.is_private
                or ip_obj.is_loopback
                or ip_obj.is_link_local
                or ip_obj.is_reserved
                or ip_obj.is_multicast
            ):
                return False, "Private or restricted network addresses are not allowed."
    except socket.gaierror:
        return False, "Could not resolve domain name."
    except Exception:
        return False, "Invalid network address."

    return True, ""


def fetch_external_trends(*, niche: str, country: str = "US", language: str = "en") -> tuple[list[dict], str]:
    """
    Fetch real external trend headlines from public RSS feeds (Google News RSS / YouTube Data API if configured).
    Returns (list_of_items, provenance_note). Never invents fake trends if network fails.
    """
    items: list[dict] = []
    sources_used: list[str] = []

    yt_key = getattr(settings, "YOUTUBE_API_KEY", "").strip()
    if yt_key:
        try:
            resp = requests.get(
                "https://www.googleapis.com/youtube/v3/videos",
                params={
                    "part": "snippet,statistics",
                    "chart": "mostPopular",
                    "regionCode": (country or "US")[:2].upper(),
                    "maxResults": 8,
                    "key": yt_key,
                },
                timeout=REQUEST_TIMEOUT,
                headers={"User-Agent": USER_AGENT},
            )
            if resp.status_code == 200:
                data = resp.json()
                for v in data.get("items", []):
                    snippet = v.get("snippet", {})
                    stats = v.get("statistics", {})
                    items.append({
                        "topic": snippet.get("title", ""),
                        "source": f"YouTube Trending API ({snippet.get('channelTitle', 'YouTube')})",
                        "published_at": snippet.get("publishedAt", ""),
                        "metric_note": f"Views: {stats.get('viewCount', 'N/A')}",
                        "url": f"https://www.youtube.com/watch?v={v.get('id', '')}",
                    })
                sources_used.append("YouTube Data API v3")
        except Exception as exc:
            logger.warning("YouTube API trend fetch failed: %s", exc)

    # Public Google News RSS search for the creator's niche (verified external headlines with dates)
    query = quote_plus(f"{niche} trends")
    rss_url = f"https://news.google.com/rss/search?q={query}&hl=en-US&gl={(country or 'US')[:2].upper()}&ceid=US:en"
    try:
        resp = requests.get(rss_url, timeout=REQUEST_TIMEOUT, headers={"User-Agent": USER_AGENT})
        if resp.status_code == 200 and resp.text:
            root = ET.fromstring(resp.text)
            for item_el in root.findall("./channel/item")[:8]:
                title_el = item_el.find("title")
                pub_el = item_el.find("pubDate")
                source_el = item_el.find("source")
                link_el = item_el.find("link")
                if title_el is not None and title_el.text:
                    items.append({
                        "topic": title_el.text.strip(),
                        "source": source_el.text.strip() if (source_el is not None and source_el.text) else "Google News RSS",
                        "published_at": pub_el.text.strip() if (pub_el is not None and pub_el.text) else "Recent",
                        "metric_note": "Verified external news headline",
                        "url": link_el.text.strip() if (link_el is not None and link_el.text) else "",
                    })
            sources_used.append("Google News Public RSS")
    except Exception as exc:
        logger.warning("Public RSS trend fetch failed: %s", exc)

    if sources_used:
        provenance = f"External sources fetched: {', '.join(sources_used)}."
    else:
        provenance = "No external trend feeds were reachable right now. Only AI-suggested content angles are shown below."
    return items, provenance


def analyze_trends_with_ai(
    *,
    user,
    niche: str,
    platform: str,
    country: str,
    language: str,
    date_range: str,
    external_items: list[dict],
) -> TrendAnalysisResponse:
    """Use Gemini to generate creator content angles grounded in fetched external items (if any)."""
    profile_ctx = get_user_ai_context(user)
    external_summary = "\n".join(
        f"- {i['topic']} (Source: {i['source']}, Date: {i['published_at']})"
        for i in external_items[:10]
    ) or "None fetched."

    system_instruction = (
        "You are a creator trend strategist. Distinguish clearly between verified external headlines "
        "and AI-suggested content angles. Never invent fake view counts or popularity metrics."
    )
    payload = (
        f"Creator Profile Context: {profile_ctx}\n"
        f"Niche: {sanitize_prompt_input(niche, 150)}\n"
        f"Platform: {sanitize_prompt_input(platform, 40)}\n"
        f"Country: {sanitize_prompt_input(country, 60)}\n"
        f"Language: {sanitize_prompt_input(language, 60)}\n"
        f"Date Range: {sanitize_prompt_input(date_range, 60)}\n"
        f"Fetched External Headlines:\n{external_summary}\n\n"
        "Generate 5 actionable AI-suggested content angles, hooks, and related keywords for this creator."
    )
    return generate_structured_output(
        user=user,
        feature_name="trend_research",
        system_instruction=system_instruction,
        user_payload=payload,
        response_schema=TrendAnalysisResponse,
        temperature=0.65,
    )


def fetch_public_competitor_info(url: str) -> tuple[list[dict], str]:
    """
    Safely retrieve publicly accessible metadata/RSS info from a creator URL.
    Never accesses private data and never fabricates metrics.
    """
    ok, reason = is_safe_public_url(url)
    if not ok:
        raise ValueError(reason)

    observed_items: list[dict] = []
    notes: list[str] = []

    try:
        resp = requests.get(
            url,
            timeout=REQUEST_TIMEOUT,
            headers={"User-Agent": USER_AGENT},
            allow_redirects=True,
        )
        # Re-check final redirected URL for SSRF
        final_ok, final_reason = is_safe_public_url(resp.url)
        if not final_ok:
            raise ValueError(final_reason)

        html = resp.text[:250000] if resp.text else ""
        title_match = re.search(r"<title[^>]*>(.*?)</title>", html, re.IGNORECASE | re.DOTALL)
        desc_match = re.search(
            r'<meta[^>]+name=["\']description["\'][^>]+content=["\'](.*?)["\']',
            html,
            re.IGNORECASE | re.DOTALL,
        )
        og_title = re.search(
            r'<meta[^>]+property=["\']og:title["\'][^>]+content=["\'](.*?)["\']',
            html,
            re.IGNORECASE | re.DOTALL,
        )

        page_title = (og_title.group(1) if og_title else (title_match.group(1) if title_match else "")).strip()
        page_desc = desc_match.group(1).strip() if desc_match else ""

        if page_title or page_desc:
            observed_items.append({
                "type": "Public Page Metadata",
                "title": re.sub(r"\s+", " ", page_title)[:250],
                "description": re.sub(r"\s+", " ", page_desc)[:400],
                "url": resp.url,
            })
            notes.append(f"Fetched public page metadata (HTTP {resp.status_code}).")

        # If it is a public YouTube channel page with channelId, fetch public YouTube RSS feed (no private auth!)
        channel_id_match = re.search(r'"externalId"\s*:\s*"(UC[a-zA-Z0-9_-]{20,})"', html)
        if channel_id_match:
            cid = channel_id_match.group(1)
            feed_resp = requests.get(
                f"https://www.youtube.com/feeds/videos.xml?channel_id={cid}",
                timeout=REQUEST_TIMEOUT,
                headers={"User-Agent": USER_AGENT},
            )
            if feed_resp.status_code == 200 and feed_resp.text:
                ns = {"atom": "http://www.w3.org/2005/Atom"}
                root = ET.fromstring(feed_resp.text)
                for entry in root.findall("atom:entry", ns)[:8]:
                    t_el = entry.find("atom:title", ns)
                    p_el = entry.find("atom:published", ns)
                    l_el = entry.find("atom:link", ns)
                    if t_el is not None and t_el.text:
                        observed_items.append({
                            "type": "Public YouTube Feed Video",
                            "title": t_el.text.strip(),
                            "published_at": p_el.text.strip() if (p_el is not None and p_el.text) else "",
                            "url": l_el.attrib.get("href", "") if l_el is not None else "",
                        })
                notes.append("Fetched public YouTube channel RSS feed.")
    except ValueError:
        raise
    except Exception as exc:
        logger.warning("Public competitor fetch failed for %s: %s", url, exc)
        notes.append(f"Could not retrieve full live page data ({exc}).")

    if not observed_items:
        notes.append("No public video titles or descriptions could be extracted from that URL (many social platforms restrict automated scraping without official API access).")

    return observed_items, " ".join(notes)


def analyze_competitor_with_ai(*, user, url: str, observed_items: list[dict], notes: str) -> CompetitorAnalysisResponse:
    """Analyze publicly observed competitor metadata using Gemini without inventing metrics."""
    profile_ctx = get_user_ai_context(user)
    observed_text = "\n".join(
        f"- [{item.get('type', 'Item')}] {item.get('title', '')} | {item.get('description', '')}"
        for item in observed_items
    ) or "No public titles extracted."

    system_instruction = (
        "You are a competitor content strategist. Analyze ONLY the publicly observed titles and descriptions "
        "provided below. NEVER invent subscriber counts, private metrics, or unverified view numbers. "
        "Identify topics, formats, recurring themes, content gaps, and actionable takeaways."
    )
    payload = (
        f"Creator Profile Context: {profile_ctx}\n"
        f"Public URL Analyzed: {sanitize_prompt_input(url, 400)}\n"
        f"Fetch Notes: {notes}\n"
        f"Publicly Observed Content:\n{observed_text}\n"
    )
    return generate_structured_output(
        user=user,
        feature_name="competitor_research",
        system_instruction=system_instruction,
        user_payload=payload,
        response_schema=CompetitorAnalysisResponse,
        temperature=0.5,
    )
