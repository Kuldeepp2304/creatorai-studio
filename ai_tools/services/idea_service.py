"""AI Idea Generation Service."""

from .gemini_client import generate_structured_output, get_user_ai_context, sanitize_prompt_input
from .schemas import IdeaBatchResponse


def generate_content_ideas(
    *,
    user,
    niche: str,
    topic: str,
    target_audience: str,
    platform: str,
    content_format: str,
    language: str,
    content_style: str,
    video_duration: str,
    num_ideas: int,
    difficulty_level: str,
) -> IdeaBatchResponse:
    """Generate structured content ideas tailored to the creator's profile."""
    num_ideas = max(1, min(int(num_ideas or 5), 10))
    profile_ctx = get_user_ai_context(user)

    system_instruction = (
        "You are an expert social media strategist for YouTube, Instagram, and Facebook creators. "
        "Generate original, practical, engaging content ideas with clear opening hooks, storytelling "
        "directions, thumbnail concepts, and calls to action. Match the requested language and platform format."
    )

    payload = (
        f"Creator Profile Context: {profile_ctx}\n"
        f"Niche: {sanitize_prompt_input(niche, 150)}\n"
        f"Topic: {sanitize_prompt_input(topic, 255)}\n"
        f"Target Audience: {sanitize_prompt_input(target_audience, 255)}\n"
        f"Platform & Format: {sanitize_prompt_input(platform, 60)} ({sanitize_prompt_input(content_format, 80)})\n"
        f"Language: {sanitize_prompt_input(language, 60)}\n"
        f"Content Style: {sanitize_prompt_input(content_style, 80)}\n"
        f"Target Video Duration: {sanitize_prompt_input(video_duration, 60)}\n"
        f"Difficulty Level: {sanitize_prompt_input(difficulty_level, 40)}\n"
        f"Number of Ideas Requested: {num_ideas}\n"
        f"Return exactly {num_ideas} detailed ideas in the `ideas` array."
    )

    return generate_structured_output(
        user=user,
        feature_name="idea_generator",
        system_instruction=system_instruction,
        user_payload=payload,
        response_schema=IdeaBatchResponse,
        temperature=0.8,
    )
