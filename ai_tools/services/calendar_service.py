"""AI Content Calendar Planning Service."""

from .gemini_client import generate_structured_output, get_user_ai_context, sanitize_prompt_input
from .schemas import CalendarPlanResponse


def generate_calendar_plan(
    *,
    user,
    niche: str,
    total_days: int,
    platforms: list[str],
    goal: str = "",
) -> CalendarPlanResponse:
    """Generate structured calendar entries across the requested day span."""
    total_days = max(1, min(int(total_days or 7), 30))
    profile_ctx = get_user_ai_context(user)
    platforms_str = ", ".join(platforms) if platforms else "youtube, instagram, facebook"

    system_instruction = (
        "You are an editorial content planner for social creators. Create a practical, balanced "
        "publishing schedule spread evenly across day_offset values from 0 to (total_days - 1). "
        "Each platform value MUST be one of: youtube, instagram, facebook."
    )
    payload = (
        f"Creator Profile Context: {profile_ctx}\n"
        f"Niche: {sanitize_prompt_input(niche, 150)}\n"
        f"Total Days in Plan: {total_days} (valid day_offset range: 0 to {total_days - 1})\n"
        f"Target Platforms: {sanitize_prompt_input(platforms_str, 120)}\n"
        f"Campaign Goal / Focus: {sanitize_prompt_input(goal, 300)}\n"
        f"Generate a realistic posting cadence (e.g., up to {min(total_days, 15)} key posts across the range)."
    )
    return generate_structured_output(
        user=user,
        feature_name="content_calendar",
        system_instruction=system_instruction,
        user_payload=payload,
        response_schema=CalendarPlanResponse,
        temperature=0.7,
    )
