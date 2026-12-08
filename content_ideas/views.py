from django.contrib import messages
from django.contrib.auth.decorators import login_required
from django.core.paginator import Paginator
from django.db import transaction
from django.shortcuts import get_object_or_404, redirect, render
from django.views.decorators.http import require_POST
from django_ratelimit.decorators import ratelimit

from ai_tools.services.gemini_client import AIConfigurationError, AIGenerationError, AIQuotaExceededError
from ai_tools.services.idea_service import generate_content_ideas
from creator_profiles.models import CreatorProfile

from .forms import ContentIdeaEditForm, IdeaGeneratorForm
from .models import ContentIdea


@login_required
@ratelimit(key="user", rate="15/m", method="POST", block=True)
def idea_generator_view(request):
    profile, _ = CreatorProfile.objects.get_or_create(user=request.user)
    initial = {
        "niche": profile.niche,
        "target_audience": profile.target_audience,
        "language": profile.primary_language or "English",
        "content_style": profile.get_content_style_display(),
        "video_duration": profile.get_preferred_duration_display(),
    }

    if request.method == "POST":
        form = IdeaGeneratorForm(request.POST, user=request.user)
        if form.is_valid():
            cd = form.cleaned_data
            platform_label = dict(ContentIdea.PLATFORM_CHOICES).get(cd["platform"], cd["platform"])
            try:
                result = generate_content_ideas(
                    user=request.user,
                    niche=cd["niche"],
                    topic=cd["topic"],
                    target_audience=cd["target_audience"],
                    platform=platform_label,
                    content_format=platform_label,
                    language=cd["language"],
                    content_style=cd["content_style"],
                    video_duration=cd["video_duration"],
                    num_ideas=cd["num_ideas"],
                    difficulty_level=cd["difficulty_level"],
                )
                with transaction.atomic():
                    for item in result.ideas:
                        ContentIdea.objects.create(
                            user=request.user,
                            project=cd.get("project"),
                            topic=cd["topic"],
                            niche=cd["niche"],
                            platform=cd["platform"],
                            language=cd["language"],
                            target_audience=item.target_audience or cd["target_audience"],
                            content_style=cd["content_style"],
                            video_duration=cd["video_duration"],
                            difficulty_level=cd["difficulty_level"],
                            title=item.title[:255],
                            idea_description=item.idea_description,
                            content_concept=item.content_concept,
                            opening_hook=item.opening_hook,
                            content_format=item.content_format[:120],
                            suggested_duration=item.suggested_duration[:80],
                            storytelling_direction=item.storytelling_direction,
                            audience_appeal=item.audience_appeal,
                            thumbnail_idea=item.thumbnail_idea,
                            cta=item.cta[:255],
                            raw_ai_data=item.model_dump(),
                            is_saved=True,
                        )
                messages.success(request, f"Generated {len(result.ideas)} content ideas and saved them to your workspace!")
                return redirect("content_ideas:index")
            except (AIConfigurationError, AIQuotaExceededError, AIGenerationError) as exc:
                messages.error(request, str(exc))
    else:
        form = IdeaGeneratorForm(initial=initial, user=request.user)

    ideas_qs = ContentIdea.objects.filter(user=request.user).select_related("project")
    paginator = Paginator(ideas_qs, 10)
    ideas_page = paginator.get_page(request.GET.get("page"))

    return render(
        request,
        "content_ideas/index.html",
        {"form": form, "ideas_page": ideas_page},
    )


@login_required
def edit_idea_view(request, pk):
    idea = get_object_or_404(ContentIdea, pk=pk, user=request.user)
    if request.method == "POST":
        form = ContentIdeaEditForm(request.POST, instance=idea, user=request.user)
        if form.is_valid():
            form.save()
            messages.success(request, "Idea updated.")
            return redirect("content_ideas:index")
    else:
        form = ContentIdeaEditForm(instance=idea, user=request.user)
    return render(request, "content_ideas/edit.html", {"form": form, "idea": idea})


@login_required
@require_POST
def toggle_save_idea_view(request, pk):
    idea = get_object_or_404(ContentIdea, pk=pk, user=request.user)
    idea.is_saved = not idea.is_saved
    idea.save(update_fields=["is_saved", "updated_at"])
    messages.info(request, "Idea saved." if idea.is_saved else "Idea moved out of saved list.")
    return redirect("content_ideas:index")


@login_required
@require_POST
def delete_idea_view(request, pk):
    idea = get_object_or_404(ContentIdea, pk=pk, user=request.user)
    idea.delete()
    messages.info(request, "Idea deleted.")
    return redirect("content_ideas:index")
