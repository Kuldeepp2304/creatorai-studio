import json
from django.contrib import messages
from django.contrib.auth.decorators import login_required
from django.shortcuts import get_object_or_404, redirect, render
from django.views.decorators.http import require_POST

from ai_tools.services.analytics_service import generate_analytics_insights
from ai_tools.services.gemini_client import AIConfigurationError, AIGenerationError, AIQuotaExceededError

from .forms import AnalyticsRecordForm
from .models import AnalyticsRecord


@login_required
def analytics_index_view(request):
    ai_insights = None

    if request.method == "POST":
        action = request.POST.get("action", "add_record")
        if action == "add_record":
            form = AnalyticsRecordForm(request.POST)
            if form.is_valid():
                rec = form.save(commit=False)
                rec.user = request.user
                rec.data_source = "manual"
                rec.save()
                messages.success(request, "Performance record saved!")
                return redirect("analytics:index")
        elif action == "ai_analyze":
            form = AnalyticsRecordForm()
            records = list(AnalyticsRecord.objects.filter(user=request.user)[:25])
            if not records:
                messages.warning(request, "Add at least one performance record before running AI analysis.")
            else:
                try:
                    ai_insights = generate_analytics_insights(user=request.user, records=records).model_dump()
                except (AIConfigurationError, AIQuotaExceededError, AIGenerationError) as exc:
                    messages.error(request, str(exc))
        else:
            form = AnalyticsRecordForm()
    else:
        form = AnalyticsRecordForm()

    records = list(AnalyticsRecord.objects.filter(user=request.user))
    chart_labels = [r.content_title[:24] for r in reversed(records[:10])]
    chart_views = [r.views or 0 for r in reversed(records[:10])]
    chart_er = [r.engagement_rate_by_reach or 0 for r in reversed(records[:10])]

    return render(
        request,
        "analytics/index.html",
        {
            "form": form,
            "records": records,
            "ai_insights": ai_insights,
            "chart_labels_json": json.dumps(chart_labels),
            "chart_views_json": json.dumps(chart_views),
            "chart_er_json": json.dumps(chart_er),
        },
    )


@login_required
@require_POST
def delete_analytics_view(request, pk):
    rec = get_object_or_404(AnalyticsRecord, pk=pk, user=request.user)
    rec.delete()
    messages.info(request, "Analytics record deleted.")
    return redirect("analytics:index")
