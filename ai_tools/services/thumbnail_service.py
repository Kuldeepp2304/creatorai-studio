"""Thumbnail Studio AI Service."""

from .gemini_client import (
    generate_structured_output,
    generate_thumbnail_image_bytes,
    get_user_ai_context,
    sanitize_prompt_input,
)
from .schemas import ThumbnailStudioResponse


def generate_thumbnail_plan(
    *,
    user,
    topic: str,
    platform: str,
    style: str,
    target_audience: str,
) -> tuple[ThumbnailStudioResponse, bytes | None]:
    """Generate thumbnail concepts, headlines, color palette, layout, and optional real image."""
    profile_ctx = get_user_ai_context(user)
    system_instruction = (
        "You are a high-CTR YouTube thumbnail & Instagram Reel cover designer. "
        "Provide crisp 2-4 word headline options, detailed visual composition ideas, "
        "a rich AI image generation prompt, hex color palette suggestions, layout instructions, "
        "and background recommendations."
    )
    payload = (
        f"Creator Profile Context: {profile_ctx}\n"
        f"Topic: {sanitize_prompt_input(topic, 300)}\n"
        f"Platform Format: {sanitize_prompt_input(platform, 60)}\n"
        f"Visual Style: {sanitize_prompt_input(style, 80)}\n"
        f"Target Audience: {sanitize_prompt_input(target_audience, 255)}\n"
    )
    plan = generate_structured_output(
        user=user,
        feature_name="thumbnail_studio",
        system_instruction=system_instruction,
        user_payload=payload,
        response_schema=ThumbnailStudioResponse,
        temperature=0.75,
    )
    aspect = "9:16" if platform == "instagram_reel" else "16:9"
    image_bytes = generate_thumbnail_image_bytes(
        user=user,
        image_prompt=plan.image_prompt,
        aspect_ratio=aspect,
    )
    return plan, image_bytes
