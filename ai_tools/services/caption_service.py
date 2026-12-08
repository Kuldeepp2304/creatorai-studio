"""AI Caption & Hashtag Generation Service."""

from .gemini_client import generate_structured_output, get_user_ai_context, sanitize_prompt_input
from .schemas import CaptionResponse, HashtagResponse


def generate_captions(
    *,
    user,
    topic: str,
    platform: str,
    language: str,
    tone: str,
    style: str,
    target_audience: str,
    caption_length: str,
    cta_input: str = "",
) -> CaptionResponse:
    """Generate multiple caption options, keywords, hashtags, CTAs, and emoji suggestions."""
    profile_ctx = get_user_ai_context(user)
    system_instruction = (
        "You are an expert social media copywriter. Create engaging, platform-native captions "
        "in the requested style, tone, length, and language. Provide 4 distinct caption options, "
        "relevant keywords, hashtags, CTA ideas, and emoji suggestions."
    )
    payload = (
        f"Creator Profile Context: {profile_ctx}\n"
        f"Topic: {sanitize_prompt_input(topic, 300)}\n"
        f"Platform: {sanitize_prompt_input(platform, 40)}\n"
        f"Language: {sanitize_prompt_input(language, 60)}\n"
        f"Tone: {sanitize_prompt_input(tone, 80)}\n"
        f"Caption Style: {sanitize_prompt_input(style, 60)}\n"
        f"Target Audience: {sanitize_prompt_input(target_audience, 255)}\n"
        f"Desired Length: {sanitize_prompt_input(caption_length, 40)}\n"
        f"Preferred CTA (optional): {sanitize_prompt_input(cta_input, 200)}\n"
    )
    return generate_structured_output(
        user=user,
        feature_name="caption_generator",
        system_instruction=system_instruction,
        user_payload=payload,
        response_schema=CaptionResponse,
        temperature=0.8,
    )


def generate_hashtags(
    *,
    user,
    topic: str,
    platform: str,
    niche: str,
    language: str,
) -> HashtagResponse:
    """Generate categorized hashtags (broad, niche, community)."""
    profile_ctx = get_user_ai_context(user)
    system_instruction = (
        "You are a social media discoverability specialist. Generate relevant, clean hashtags "
        "organized into broad_hashtags, niche_hashtags, and community_hashtags. "
        "Every hashtag must start with '#' and contain no spaces."
    )
    payload = (
        f"Creator Profile Context: {profile_ctx}\n"
        f"Topic: {sanitize_prompt_input(topic, 300)}\n"
        f"Platform: {sanitize_prompt_input(platform, 40)}\n"
        f"Niche: {sanitize_prompt_input(niche, 150)}\n"
        f"Language: {sanitize_prompt_input(language, 60)}\n"
    )
    return generate_structured_output(
        user=user,
        feature_name="hashtag_generator",
        system_instruction=system_instruction,
        user_payload=payload,
        response_schema=HashtagResponse,
        temperature=0.65,
    )
