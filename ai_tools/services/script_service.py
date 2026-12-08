"""AI Video Script Generation Service."""

from .gemini_client import generate_structured_output, get_user_ai_context, sanitize_prompt_input
from .schemas import VideoScriptResponse


def generate_video_script(
    *,
    user,
    topic: str,
    niche: str,
    platform: str,
    script_format: str,
    language: str,
    duration: str,
    num_characters: int,
    target_audience: str,
    tone: str,
    script_style: str,
    important_points: str = "",
    things_to_avoid: str = "",
) -> VideoScriptResponse:
    """Generate a complete, production-ready script matching duration, format, and characters."""
    num_characters = max(1, min(int(num_characters or 1), 10))
    profile_ctx = get_user_ai_context(user)

    format_notes = ""
    if script_format == "comedy":
        format_notes = (
            "COMEDY GUIDELINES: Use situational humor, relatable everyday moments, character-based comedy, "
            "natural conversations, unexpected twists, and family-friendly dialogues."
        )
    elif script_format in ("educational", "tutorials", "explainer"):
        format_notes = (
            "EDUCATIONAL GUIDELINES: Use a strong curiosity opening, clear step-by-step explanations, "
            "logical structure, concrete relatable examples, and a practical takeaway conclusion."
        )

    system_instruction = (
        "You are a senior video scriptwriter and director for YouTube, Instagram Reels, and Facebook Reels. "
        "Write scripts whose pacing and word count genuinely fit the requested video duration. "
        "Include scene-by-scene breakdowns, natural dialogues, character personalities, facial expressions, "
        "camera directions, visual suggestions, background music cues, ending, and CTA.\n"
        f"{format_notes}"
    )

    payload = (
        f"Creator Profile Context: {profile_ctx}\n"
        f"Topic: {sanitize_prompt_input(topic, 300)}\n"
        f"Niche: {sanitize_prompt_input(niche, 150)}\n"
        f"Platform: {sanitize_prompt_input(platform, 40)}\n"
        f"Script Format: {sanitize_prompt_input(script_format, 60)}\n"
        f"Language: {sanitize_prompt_input(language, 60)}\n"
        f"Target Duration: {sanitize_prompt_input(duration, 60)}\n"
        f"Number of Characters: {num_characters}\n"
        f"Target Audience: {sanitize_prompt_input(target_audience, 255)}\n"
        f"Tone: {sanitize_prompt_input(tone, 80)}\n"
        f"Script Style: {sanitize_prompt_input(script_style, 80)}\n"
        f"Important Points to Include: {sanitize_prompt_input(important_points, 800)}\n"
        f"Things to Avoid: {sanitize_prompt_input(things_to_avoid, 500)}\n"
    )

    return generate_structured_output(
        user=user,
        feature_name="script_writer",
        system_instruction=system_instruction,
        user_payload=payload,
        response_schema=VideoScriptResponse,
        temperature=0.75,
    )
