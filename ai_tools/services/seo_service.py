"""AI SEO & Keyword Research Service."""

from .gemini_client import generate_structured_output, get_user_ai_context, sanitize_prompt_input
from .schemas import (
    FacebookSEOResponse,
    InstagramSEOResponse,
    KeywordResearchResponse,
    YouTubeSEOResponse,
)


def generate_seo_package(
    *,
    user,
    platform: str,
    topic: str,
    target_audience: str,
    language: str,
    draft_title: str = "",
):
    """Generate platform-specific SEO recommendations and title evaluation."""
    profile_ctx = get_user_ai_context(user)
    platform = (platform or "youtube").lower().strip()

    system_instruction = (
        "You are an ethical SEO & content discoverability specialist for social platforms. "
        "Provide practical title ideas, descriptions, keywords, tags, hashtags, and title analysis "
        "(evaluating Relevance, Clarity, Readability, Search Intent, and Audience Relevance). "
        "NEVER guarantee search rankings. NEVER invent fake search volume numbers or keyword difficulty scores."
    )

    payload = (
        f"Creator Profile Context: {profile_ctx}\n"
        f"Platform: {platform}\n"
        f"Topic: {sanitize_prompt_input(topic, 300)}\n"
        f"Draft Title to Analyze (if any): {sanitize_prompt_input(draft_title, 200) or sanitize_prompt_input(topic, 200)}\n"
        f"Target Audience: {sanitize_prompt_input(target_audience, 255)}\n"
        f"Language: {sanitize_prompt_input(language, 60)}\n"
    )

    schema_map = {
        "youtube": YouTubeSEOResponse,
        "instagram": InstagramSEOResponse,
        "facebook": FacebookSEOResponse,
    }
    schema = schema_map.get(platform, YouTubeSEOResponse)

    return generate_structured_output(
        user=user,
        feature_name=f"seo_{platform}",
        system_instruction=system_instruction,
        user_payload=payload,
        response_schema=schema,
        temperature=0.6,
    )


def generate_keyword_research(
    *,
    user,
    seed_topic: str,
    platform: str,
    country: str,
    language: str,
) -> KeywordResearchResponse:
    """Generate structured keyword ideas and search intent angles without inventing volumes."""
    profile_ctx = get_user_ai_context(user)
    system_instruction = (
        "You are a creator keyword & search intent strategist. Generate relevant primary keywords, "
        "long-tail phrases, question-based queries, and content angles. Do NOT invent fake monthly "
        "search volumes or fake difficulty percentages; state clearly in the disclaimer that these are "
        "AI-assisted topic suggestions."
    )
    payload = (
        f"Creator Profile Context: {profile_ctx}\n"
        f"Seed Topic: {sanitize_prompt_input(seed_topic, 255)}\n"
        f"Platform: {sanitize_prompt_input(platform, 40)}\n"
        f"Country/Region: {sanitize_prompt_input(country, 80)}\n"
        f"Language: {sanitize_prompt_input(language, 60)}\n"
    )
    return generate_structured_output(
        user=user,
        feature_name="keyword_research",
        system_instruction=system_instruction,
        user_payload=payload,
        response_schema=KeywordResearchResponse,
        temperature=0.6,
    )
