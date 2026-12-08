from django.contrib.auth.decorators import login_required
from django.shortcuts import render

from projects.models import ContentProject
from .models import PLAN_SPECS, Subscription, UsageRecord


@login_required
def subscription_view(request):
    subscription, _ = Subscription.objects.get_or_create(user=request.user)
    usage_logs = UsageRecord.objects.filter(user=request.user)[:20]
    project_count = ContentProject.objects.filter(user=request.user).count()

    return render(
        request,
        "subscriptions/index.html",
        {
            "subscription": subscription,
            "plans": PLAN_SPECS,
            "usage_logs": usage_logs,
            "project_count": project_count,
        },
    )
