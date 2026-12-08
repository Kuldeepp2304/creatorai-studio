from django.contrib import messages
from django.contrib.auth.decorators import login_required
from django.shortcuts import get_object_or_404, redirect, render
from django.views.decorators.http import require_POST
from django_ratelimit.decorators import ratelimit

from ai_tools.services.caption_service import generate_captions, generate_hashtags
from ai_tools.services.gemini_client import AIConfigurationError, AIGenerationError, AIQuotaExceededError
from creator_profiles.models import CreatorProfile

from .forms import CaptionEditForm, CaptionGeneratorForm, HashtagGeneratorForm
from .models import Caption, HashtagCollection


@login_required
@ratelimit(key="user", rate="15/m", method="POST", block=True)
def caption_generator_view(request):
    profile, _ = CreatorProfile.objects.get_or_create(user=request.user)
    initial = {
        "language": profile.primary_language or "English",
        "target_audience": profile.target_audience,
    }

    if request.method == "POST":
        form = CaptionGeneratorForm(request.POST, user=request.user)
        if form.is_valid():
            cd = form.cleaned_data
            try:
                res = generate_captions(
                    user=request.user,
                    topic=cd["topic"],
                    platform=cd["platform"],
                    language=cd["language"],
                    tone=cd["tone"],
                    style=cd["style"],
                    target_audience=cd["target_audience"],
                    caption_length=cd["caption_length"],
                    cta_input=cd["cta_input"],
                )
                first_cap = res.caption_options[0] if res.caption_options else ""
                Caption.objects.create(
                    user=request.user,
                    project=cd.get("project"),
                    topic=cd["topic"],
                    platform=cd["platform"],
                    language=cd["language"],
                    tone=cd["tone"],
                    style=cd["style"],
                    target_audience=cd["target_audience"],
                    caption_length=cd["caption_length"],
                    cta_input=cd["cta_input"],
                    caption_options=res.caption_options,
                    selected_caption=first_cap,
                    keywords=res.keywords,
                    hashtags=res.hashtags,
                    cta_suggestions=res.cta_suggestions,
                    emoji_suggestions=res.emoji_suggestions,
                    raw_ai_data=res.model_dump(),
                )
                messages.success(request, "Captions generated and saved!")
                return redirect("captions:index")
            except (AIConfigurationError, AIQuotaExceededError, AIGenerationError) as exc:
                messages.error(request, str(exc))
    else:
        form = CaptionGeneratorForm(initial=initial, user=request.user)

    captions_list = Caption.objects.filter(user=request.user)[:10]
    return render(request, "captions/index.html", {"form": form, "captions_list": captions_list})


@login_required
def edit_caption_view(request, pk):
    caption_obj = get_object_or_404(Caption, pk=pk, user=request.user)
    if request.method == "POST":
        form = CaptionEditForm(request.POST, instance=caption_obj, user=request.user)
        if form.is_valid():
            form.save()
            messages.success(request, "Caption updated.")
            return redirect("captions:index")
    else:
        form = CaptionEditForm(instance=caption_obj, user=request.user)
    return render(request, "captions/edit.html", {"form": form, "caption_obj": caption_obj})


@login_required
@require_POST
def delete_caption_view(request, pk):
    obj = get_object_or_404(Caption, pk=pk, user=request.user)
    obj.delete()
    messages.info(request, "Caption deleted.")
    return redirect("captions:index")


@login_required
@ratelimit(key="user", rate="15/m", method="POST", block=True)
def hashtag_generator_view(request):
    profile, _ = CreatorProfile.objects.get_or_create(user=request.user)
    initial = {
        "niche": profile.niche,
        "language": profile.primary_language or "English",
    }

    if request.method == "POST":
        form = HashtagGeneratorForm(request.POST, user=request.user)
        if form.is_valid():
            cd = form.cleaned_data
            try:
                res = generate_hashtags(
                    user=request.user,
                    topic=cd["topic"],
                    platform=cd["platform"],
                    niche=cd["niche"],
                    language=cd["language"],
                )
                all_tags = res.broad_hashtags + res.niche_hashtags + res.community_hashtags
                HashtagCollection.objects.create(
                    user=request.user,
                    project=cd.get("project"),
                    topic=cd["topic"],
                    platform=cd["platform"],
                    niche=cd["niche"],
                    language=cd["language"],
                    broad_hashtags=res.broad_hashtags,
                    niche_hashtags=res.niche_hashtags,
                    community_hashtags=res.community_hashtags,
                    all_hashtags_text=" ".join(all_tags),
                )
                messages.success(request, "Hashtags generated and saved!")
                return redirect("captions:hashtags")
            except (AIConfigurationError, AIQuotaExceededError, AIGenerationError) as exc:
                messages.error(request, str(exc))
    else:
        form = HashtagGeneratorForm(initial=initial, user=request.user)

    collections = HashtagCollection.objects.filter(user=request.user)[:12]
    return render(request, "captions/hashtags.html", {"form": form, "collections": collections})


@login_required
@require_POST
def delete_hashtag_view(request, pk):
    obj = get_object_or_404(HashtagCollection, pk=pk, user=request.user)
    obj.delete()
    messages.info(request, "Hashtag collection deleted.")
    return redirect("captions:hashtags")
