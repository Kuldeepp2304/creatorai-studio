"""Conversational AI Creator Assistant Service."""

from content_ideas.models import ContentIdea
from projects.models import ContentProject
from script_studio.models import VideoScript

from .gemini_client import generate_chat_response, get_user_ai_context


def build_saved_projects_context(user) -> str:
    """Summarize the user's recent saved projects, ideas, and scripts for assistant context."""
    projects = list(ContentProject.objects.filter(user=user).values_list("title", "category")[:5])
    ideas = list(ContentIdea.objects.filter(user=user, is_saved=True).values_list("title", "platform")[:5])
    scripts = list(VideoScript.objects.filter(user=user).values_list("title", "script_format")[:5])

    parts = []
    if projects:
        parts.append("Saved Projects: " + "; ".join(f"{t} ({c})" for t, c in projects))
    if ideas:
        parts.append("Recent Saved Ideas: " + "; ".join(f"{t} [{p}]" for t, p in ideas))
    if scripts:
        parts.append("Recent Scripts: " + "; ".join(f"{t} [{f}]" for t, f in scripts))
    return "\n".join(parts) if parts else "No saved projects yet."


def send_assistant_message(*, user, conversation, messages_history: list[dict[str, str]]) -> tuple[str, str]:
    """Send conversation history to Gemini with creator profile and optional project context."""
    profile_ctx = get_user_ai_context(user)
    project_ctx = ""
    if conversation.use_saved_projects_context:
        project_ctx = "\nUser Saved Workspace Context:\n" + build_saved_projects_context(user)

    system_instruction = (
        "You are CreatorAI Studio's expert AI Creator Assistant for YouTube, Instagram, and Facebook creators. "
        "Help the creator brainstorm ideas, write or improve hooks, draft short/long scripts, optimize SEO, "
        "build content calendars, and repurpose videos across platforms.\n"
        f"Creator Profile: {profile_ctx}{project_ctx}\n"
        "Be practical, encouraging, structured, and beginner-friendly. Never invent fake analytics or guarantee viral results."
    )

    return generate_chat_response(
        user=user,
        feature_name="ai_assistant",
        system_instruction=system_instruction,
        messages_history=messages_history,
        temperature=0.7,
    )
