from django.contrib import messages
from django.contrib.auth.decorators import login_required
from django.core.files.base import ContentFile
from django.shortcuts import get_object_or_404, redirect, render
from django.views.decorators.http import require_POST
from django_ratelimit.decorators import ratelimit

from ai_tools.services.gemini_client import AIConfigurationError, AIGenerationError, AIQuotaExceededError
from ai_tools.services.thumbnail_service import generate_thumbnail_plan
from creator_profiles.models import CreatorProfile

from .forms import ThumbnailStudioForm
from .models import ThumbnailProject


@login_required
@ratelimit(key="user", rate="12/m", method="POST", block=True)
def thumbnail_studio_view(request):
    profile, _ = CreatorProfile.objects.get_or_create(user=request.user)
    initial = {"target_audience": profile.target_audience}

    if request.method == "POST":
        form = ThumbnailStudioForm(request.POST, user=request.user)
        if form.is_valid():
            cd = form.cleaned_data
            try:
                plan, image_bytes = generate_thumbnail_plan(
                    user=request.user,
                    topic=cd["topic"],
                    platform=cd["platform"],
                    style=cd["style"],
                    target_audience=cd["target_audience"],
                )
                thumb = ThumbnailProject(
                    user=request.user,
                    project=cd.get("project"),
                    topic=cd["topic"],
                    platform=cd["platform"],
                    style=cd["style"],
                    target_audience=cd["target_audience"],
                    headline_options=plan.headline_options,
                    selected_headline=(plan.headline_options[0][:120] if plan.headline_options else ""),
                    thumbnail_ideas=plan.thumbnail_ideas,
                    image_prompt=plan.image_prompt,
                    color_palette=plan.color_palette,
                    layout_recommendation=plan.layout_recommendation,
                    background_suggestion=plan.background_suggestion,
                    image_generation_status="generated" if image_bytes else "prompt_only",
                    raw_ai_data=plan.model_dump(),
                )
                thumb.save()
                if image_bytes:
                    thumb.generated_image.save(f"thumb_{thumb.pk}.png", ContentFile(image_bytes), save=True)
                messages.success(request, "Thumbnail concept & prompt saved!")
                return redirect("thumbnail_studio:index")
            except (AIConfigurationError, AIQuotaExceededError, AIGenerationError) as exc:
                messages.error(request, str(exc))
    else:
        form = ThumbnailStudioForm(initial=initial, user=request.user)

    thumbnails = ThumbnailProject.objects.filter(user=request.user)[:10]
    return render(request, "thumbnail_studio/index.html", {"form": form, "thumbnails": thumbnails})


@login_required
@require_POST
def delete_thumbnail_view(request, pk):
    obj = get_object_or_404(ThumbnailProject, pk=pk, user=request.user)
    obj.delete()
    messages.info(request, "Thumbnail concept deleted.")
    return redirect("thumbnail_studio:index")
