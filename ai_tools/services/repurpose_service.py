"""Multi-Platform Content Repurposing Service."""

from .gemini_client import generate_structured_output, get_user_ai_context, sanitize_prompt_input
from .schemas import MultiPlatformResponse


def generate_multiplatform_content(
    *,
    user,
    topic: str,
    niche: str,
    language: str,
    target_audience: str,
    platforms: list[str],
) -> MultiPlatformResponse:
    """Turn one topic into tailored YouTube, Instagram, and/or Facebook packages."""
    selected = [p.lower().strip() for p in platforms if p.lower().strip() in ("youtube", "instagram", "facebook")]
    if not selected:
        selected = ["youtube", "instagram", "facebook"]

    profile_ctx = get_user_ai_context(user)
    system_instruction = (
        "You are an omnichannel creator strategist. Keep the core content idea consistent across platforms, "
        "but adapt formatting, hooks, titles, captions, hashtags, and engagement style natively for ONLY the "
        "selected platforms requested by the user. Leave unselected platform fields null."
    )
    payload = (
        f"Creator Profile Context: {profile_ctx}\n"
        f"Core Topic: {sanitize_prompt_input(topic, 400)}\n"
        f"Niche: {sanitize_prompt_input(niche, 150)}\n"
        f"Language: {sanitize_prompt_input(language, 60)}\n"
        f"Target Audience: {sanitize_prompt_input(target_audience, 255)}\n"
        f"Selected Platforms (ONLY generate for these): {', '.join(selected)}\n"
    )
    return generate_structured_output(
        user=user,
        feature_name="multiplatform_generator",
        system_instruction=system_instruction,
        user_payload=payload,
        response_schema=MultiPlatformResponse,
        temperature=0.75,
    )
