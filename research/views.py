from django.contrib import messages
from django.contrib.auth.decorators import login_required
from django.shortcuts import get_object_or_404, redirect, render
from django.views.decorators.http import require_POST
from django_ratelimit.decorators import ratelimit

from ai_tools.services.gemini_client import AIConfigurationError, AIGenerationError, AIQuotaExceededError
from ai_tools.services.research_service import (
    analyze_competitor_with_ai,
    analyze_trends_with_ai,
    fetch_external_trends,
    fetch_public_competitor_info,
)
from creator_profiles.models import CreatorProfile

from .forms import CompetitorResearchForm, TrendResearchForm
from .models import ResearchReport


@login_required
@ratelimit(key="user", rate="12/m", method="POST", block=True)
def trends_view(request):
    profile, _ = CreatorProfile.objects.get_or_create(user=request.user)
    initial = {
        "niche": profile.niche,
        "language": profile.primary_language or "English",
    }

    if request.method == "POST":
        form = TrendResearchForm(request.POST)
        if form.is_valid():
            cd = form.cleaned_data
            external_items, provenance = fetch_external_trends(
                niche=cd["niche"],
                country=cd["country"],
                language=cd["language"],
            )
            ai_data = {}
            try:
                ai_res = analyze_trends_with_ai(
                    user=request.user,
                    niche=cd["niche"],
                    platform=cd["platform"],
                    country=cd["country"],
                    language=cd["language"],
                    date_range=cd["date_range"],
                    external_items=external_items,
                )
                ai_data = ai_res.model_dump()
            except (AIConfigurationError, AIQuotaExceededError, AIGenerationError) as exc:
                messages.warning(request, f"Fetched external headlines, but AI angle generation skipped: {exc}")

            ResearchReport.objects.create(
                user=request.user,
                report_type="trend",
                title=f"{cd['niche']} ({cd['platform'].title()})",
                query_params=cd,
                external_sources_data=external_items,
                ai_analysis_data=ai_data,
                data_provenance_note=provenance,
            )
            messages.success(request, "Trend research report saved!")
            return redirect("research:trends")
    else:
        form = TrendResearchForm(initial=initial)

    reports = ResearchReport.objects.filter(user=request.user, report_type="trend")[:8]
    return render(request, "research/trends.html", {"form": form, "reports": reports})


@login_required
@ratelimit(key="user", rate="12/m", method="POST", block=True)
def competitors_view(request):
    if request.method == "POST":
        form = CompetitorResearchForm(request.POST)
        if form.is_valid():
            url = form.cleaned_data["public_url"]
            try:
                observed_items, notes = fetch_public_competitor_info(url)
            except ValueError as exc:
                messages.error(request, f"URL blocked for security: {exc}")
                return redirect("research:competitors")

            ai_data = {}
            try:
                ai_res = analyze_competitor_with_ai(
                    user=request.user,
                    url=url,
                    observed_items=observed_items,
                    notes=notes,
                )
                ai_data = ai_res.model_dump()
            except (AIConfigurationError, AIQuotaExceededError, AIGenerationError) as exc:
                messages.warning(request, f"Public metadata fetched, but AI gap analysis skipped: {exc}")

            ResearchReport.objects.create(
                user=request.user,
                report_type="competitor",
                title=url[:255],
                query_params={"public_url": url},
                external_sources_data=observed_items,
                ai_analysis_data=ai_data,
                data_provenance_note=notes,
            )
            messages.success(request, "Competitor analysis report saved!")
            return redirect("research:competitors")
    else:
        form = CompetitorResearchForm()

    reports = ResearchReport.objects.filter(user=request.user, report_type="competitor")[:8]
    return render(request, "research/competitors.html", {"form": form, "reports": reports})


@login_required
@require_POST
def delete_report_view(request, pk):
    report = get_object_or_404(ResearchReport, pk=pk, user=request.user)
    target = "research:trends" if report.report_type == "trend" else "research:competitors"
    report.delete()
    messages.info(request, "Research report deleted.")
    return redirect(target)
