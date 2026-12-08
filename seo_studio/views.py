from django.contrib import messages
from django.contrib.auth.decorators import login_required
from django.shortcuts import get_object_or_404, redirect, render
from django.views.decorators.http import require_POST
from django_ratelimit.decorators import ratelimit

from ai_tools.services.gemini_client import AIConfigurationError, AIGenerationError, AIQuotaExceededError
from ai_tools.services.seo_service import generate_keyword_research, generate_seo_package
from creator_profiles.models import CreatorProfile

from .forms import KeywordResearchForm, SEOStudioForm
from .models import KeywordResearch, SEOResult


@login_required
@ratelimit(key="user", rate="15/m", method="POST", block=True)
def seo_studio_view(request):
    profile, _ = CreatorProfile.objects.get_or_create(user=request.user)
    active_platform = request.GET.get("platform", "youtube")
    if active_platform not in ("youtube", "instagram", "facebook"):
        active_platform = "youtube"

    initial = {
        "platform": active_platform,
        "target_audience": profile.target_audience,
        "language": profile.primary_language or "English",
    }

    if request.method == "POST":
        form = SEOStudioForm(request.POST, user=request.user)
        if form.is_valid():
            cd = form.cleaned_data
            platform = cd["platform"]
            try:
                res = generate_seo_package(
                    user=request.user,
                    platform=platform,
                    topic=cd["topic"],
                    target_audience=cd["target_audience"],
                    language=cd["language"],
                    draft_title=cd["draft_title"],
                )
                kwargs = {
                    "user": request.user,
                    "project": cd.get("project"),
                    "platform": platform,
                    "topic": cd["topic"],
                    "target_audience": cd["target_audience"],
                    "language": cd["language"],
                    "keywords": res.keywords,
                    "hashtags": res.hashtags,
                    "title_analysis": res.title_analysis.model_dump(),
                    "raw_ai_data": res.model_dump(),
                }
                if platform == "youtube":
                    kwargs.update({
                        "generated_titles": res.titles,
                        "description": res.description,
                        "tags": res.tags,
                        "thumbnail_text": res.thumbnail_text[:200],
                        "search_phrases": res.search_phrases,
                        "chapters": res.chapters,
                    })
                elif platform == "instagram":
                    kwargs.update({
                        "description": res.reel_caption,
                        "opening_caption": res.opening_caption,
                        "cover_text": res.reel_cover_text[:200],
                        "cta": res.cta[:255],
                    })
                else:
                    kwargs.update({
                        "description": res.video_description,
                        "opening_caption": res.reel_caption,
                        "engagement_questions": res.engagement_questions,
                        "cta": res.cta[:255],
                    })

                SEOResult.objects.create(**kwargs)
                messages.success(request, f"{platform.title()} SEO package generated and saved!")
                return redirect(f"{request.path}?platform={platform}")
            except (AIConfigurationError, AIQuotaExceededError, AIGenerationError) as exc:
                messages.error(request, str(exc))
    else:
        form = SEOStudioForm(initial=initial, user=request.user)

    seo_results = SEOResult.objects.filter(user=request.user, platform=active_platform)[:10]
    return render(
        request,
        "seo/index.html",
        {"form": form, "seo_results": seo_results, "active_platform": active_platform},
    )


@login_required
@require_POST
def delete_seo_view(request, pk):
    obj = get_object_or_404(SEOResult, pk=pk, user=request.user)
    platform = obj.platform
    obj.delete()
    messages.info(request, "SEO record deleted.")
    return redirect(f"/seo/?platform={platform}")


@login_required
@ratelimit(key="user", rate="15/m", method="POST", block=True)
def keyword_research_view(request):
    profile, _ = CreatorProfile.objects.get_or_create(user=request.user)
    initial = {
        "country": profile.country or "Global",
        "language": profile.primary_language or "English",
    }

    if request.method == "POST":
        form = KeywordResearchForm(request.POST, user=request.user)
        if form.is_valid():
            cd = form.cleaned_data
            try:
                res = generate_keyword_research(
                    user=request.user,
                    seed_topic=cd["seed_topic"],
                    platform=cd["platform"],
                    country=cd["country"],
                    language=cd["language"],
                )
                KeywordResearch.objects.create(
                    user=request.user,
                    project=cd.get("project"),
                    seed_topic=cd["seed_topic"],
                    platform=cd["platform"],
                    country=cd["country"],
                    language=cd["language"],
                    primary_keywords=res.primary_keywords,
                    long_tail_keywords=res.long_tail_keywords,
                    question_keywords=res.question_keywords,
                    content_angles=res.content_angles,
                    raw_ai_data=res.model_dump(),
                )
                messages.success(request, "Keyword research saved!")
                return redirect("seo_studio:keywords")
            except (AIConfigurationError, AIQuotaExceededError, AIGenerationError) as exc:
                messages.error(request, str(exc))
    else:
        form = KeywordResearchForm(initial=initial, user=request.user)

    researches = KeywordResearch.objects.filter(user=request.user)[:10]
    return render(request, "seo/keywords.html", {"form": form, "researches": researches})


@login_required
@require_POST
def delete_keyword_view(request, pk):
    obj = get_object_or_404(KeywordResearch, pk=pk, user=request.user)
    obj.delete()
    messages.info(request, "Keyword research deleted.")
    return redirect("seo_studio:keywords")
