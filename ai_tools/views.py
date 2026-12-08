from django.contrib import messages
from django.contrib.auth.decorators import login_required
from django.shortcuts import get_object_or_404, redirect, render
from django.views.decorators.http import require_POST
from django_ratelimit.decorators import ratelimit

from ai_tools.services.chat_service import send_assistant_message
from ai_tools.services.gemini_client import AIConfigurationError, AIGenerationError, AIQuotaExceededError
from ai_tools.services.repurpose_service import generate_multiplatform_content
from creator_profiles.models import CreatorProfile

from .forms import MultiPlatformForm
from .models import AIConversation, AIMessage, MultiPlatformBundle


@login_required
@ratelimit(key="user", rate="15/m", method="POST", block=True)
def multiplatform_view(request):
    profile, _ = CreatorProfile.objects.get_or_create(user=request.user)
    initial = {
        "niche": profile.niche,
        "language": profile.primary_language or "English",
        "target_audience": profile.target_audience,
        "platforms": ["youtube", "instagram", "facebook"],
    }

    if request.method == "POST":
        form = MultiPlatformForm(request.POST, user=request.user)
        if form.is_valid():
            cd = form.cleaned_data
            try:
                res = generate_multiplatform_content(
                    user=request.user,
                    topic=cd["topic"],
                    niche=cd["niche"],
                    language=cd["language"],
                    target_audience=cd["target_audience"],
                    platforms=cd["platforms"],
                )
                MultiPlatformBundle.objects.create(
                    user=request.user,
                    project=cd.get("project"),
                    topic=cd["topic"],
                    niche=cd["niche"],
                    language=cd["language"],
                    target_audience=cd["target_audience"],
                    selected_platforms=cd["platforms"],
                    youtube_data=res.youtube.model_dump() if res.youtube else {},
                    instagram_data=res.instagram.model_dump() if res.instagram else {},
                    facebook_data=res.facebook.model_dump() if res.facebook else {},
                )
                messages.success(request, "Multi-platform content package generated and saved!")
                return redirect("ai_tools:multiplatform")
            except (AIConfigurationError, AIQuotaExceededError, AIGenerationError) as exc:
                messages.error(request, str(exc))
    else:
        form = MultiPlatformForm(initial=initial, user=request.user)

    bundles = MultiPlatformBundle.objects.filter(user=request.user)[:10]
    return render(request, "ai_tools/multiplatform.html", {"form": form, "bundles": bundles})


@login_required
@require_POST
def delete_multiplatform_view(request, pk):
    bundle = get_object_or_404(MultiPlatformBundle, pk=pk, user=request.user)
    bundle.delete()
    messages.info(request, "Multi-platform package deleted.")
    return redirect("ai_tools:multiplatform")


@login_required
@ratelimit(key="user", rate="25/m", method="POST", block=True)
def assistant_view(request):
    conversations = AIConversation.objects.filter(user=request.user)
    conv_id = request.GET.get("c") or request.POST.get("conversation_id")

    if conv_id:
        active_conv = get_object_or_404(AIConversation, pk=conv_id, user=request.user)
    else:
        active_conv = conversations.first()
        if active_conv is None:
            active_conv = AIConversation.objects.create(user=request.user, title="Creator Assistant Chat")

    if request.method == "POST":
        action = request.POST.get("action", "send_message")
        if action == "new_chat":
            new_conv = AIConversation.objects.create(user=request.user, title="New Creator Chat")
            return redirect(f"{request.path}?c={new_conv.id}")
        elif action == "toggle_context":
            active_conv.use_saved_projects_context = not active_conv.use_saved_projects_context
            active_conv.save(update_fields=["use_saved_projects_context", "updated_at"])
            return redirect(f"{request.path}?c={active_conv.id}")
        elif action == "delete_chat":
            active_conv.delete()
            return redirect("ai_tools:assistant")
        elif action == "send_message":
            prompt_text = (request.POST.get("prompt") or "").strip()
            if not prompt_text:
                messages.error(request, "Please type a message or pick a starter prompt.")
            else:
                history = list(active_conv.messages.values("role", "content"))
                history.append({"role": "user", "content": prompt_text})
                try:
                    reply_text, model_used = send_assistant_message(
                        user=request.user,
                        conversation=active_conv,
                        messages_history=history,
                    )
                    AIMessage.objects.create(conversation=active_conv, role="user", content=prompt_text)
                    AIMessage.objects.create(
                        conversation=active_conv,
                        role="assistant",
                        content=reply_text,
                        model_used=model_used,
                    )
                    if active_conv.title in ("Creator Assistant Chat", "New Creator Chat"):
                        active_conv.title = prompt_text[:70]
                        active_conv.save(update_fields=["title", "updated_at"])
                    return redirect(f"{request.path}?c={active_conv.id}")
                except (AIConfigurationError, AIQuotaExceededError, AIGenerationError) as exc:
                    messages.error(request, str(exc))

    chat_messages = active_conv.messages.all()
    starter_prompts = [
        "Give me 10 new video ideas tailored to my niche",
        "Write a 30-second Instagram Reel script with a strong hook",
        "Suggest 5 SEO-friendly YouTube titles for my next video",
        "Create a 7-day content plan across YouTube, Instagram, and Facebook",
    ]
    return render(
        request,
        "ai_tools/assistant.html",
        {
            "conversations": conversations,
            "active_conv": active_conv,
            "chat_messages": chat_messages,
            "starter_prompts": starter_prompts,
        },
    )
