"""AI Performance Analytics Insight Service."""

from .gemini_client import generate_structured_output, get_user_ai_context
from .schemas import AnalyticsInsightResponse


def generate_analytics_insights(*, user, records: list) -> AnalyticsInsightResponse:
    """Analyze the creator's actual database AnalyticsRecord rows using Gemini."""
    profile_ctx = get_user_ai_context(user)
    rows = []
    for rec in records[:25]:
        er = rec.engagement_rate_by_reach
        er_txt = f"{er}%" if er is not None else "N/A (reach not provided)"
        rows.append(
            f"- Title: {rec.content_title} | Platform: {rec.get_platform_display()} | "
            f"Date: {rec.published_date} | Views: {rec.views if rec.views is not None else 'N/A'} | "
            f"Likes: {rec.likes if rec.likes is not None else 'N/A'} | "
            f"Comments: {rec.comments if rec.comments is not None else 'N/A'} | "
            f"Shares: {rec.shares if rec.shares is not None else 'N/A'} | "
            f"Reach: {rec.reach if rec.reach is not None else 'N/A'} | "
            f"Engagement Rate by Reach: {er_txt} | Source: {rec.get_data_source_display()}"
        )

    system_instruction = (
        "You are a creator analytics coach. Analyze ONLY the provided performance records. "
        "Do NOT invent numbers not present in the data. Highlight top-performing topics, patterns, "
        "areas for improvement, and concrete content experiments to run next."
    )
    payload = (
        f"Creator Profile Context: {profile_ctx}\n"
        "Performance Records:\n" + "\n".join(rows)
    )
    return generate_structured_output(
        user=user,
        feature_name="analytics_insights",
        system_instruction=system_instruction,
        user_payload=payload,
        response_schema=AnalyticsInsightResponse,
        temperature=0.5,
    )
