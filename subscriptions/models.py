from django.conf import settings
from django.db import models
from django.utils import timezone


PLAN_SPECS = {
    "free": {
        "name": "Free Plan",
        "price_label": "$0 / month",
        "monthly_ai_limit": 30,
        "monthly_project_limit": 10,
        "features": [
            "30 AI generations per month",
            "Up to 10 saved projects",
            "Basic Idea, Script, SEO & Caption tools",
            "7-day Content Calendar",
        ],
    },
    "creator": {
        "name": "Creator Plan",
        "price_label": "$19 / month (Preview)",
        "monthly_ai_limit": 250,
        "monthly_project_limit": 100,
        "features": [
            "250 AI generations per month",
            "Up to 100 saved projects",
            "Advanced multi-character Script Studio",
            "Full YouTube, Instagram & Facebook SEO Studio",
            "30-day Content Calendar & Multi-Platform Repurposer",
        ],
    },
    "pro": {
        "name": "Pro Plan",
        "price_label": "$49 / month (Preview)",
        "monthly_ai_limit": 1000,
        "monthly_project_limit": 1000,
        "features": [
            "1,000 AI generations per month",
            "1,000 saved projects",
            "Trend & Competitor Research tools",
            "AI Analytics insights & experiments",
            "Priority AI Creator Assistant workflows",
        ],
    },
}


class Subscription(models.Model):
    """Tracks the user's current plan and usage quotas."""

    PLAN_CHOICES = [
        ("free", "Free"),
        ("creator", "Creator"),
        ("pro", "Pro"),
    ]
    STATUS_CHOICES = [
        ("active", "Active"),
        ("inactive", "Inactive"),
    ]

    user = models.OneToOneField(
        settings.AUTH_USER_MODEL,
        on_delete=models.CASCADE,
        related_name="subscription",
    )
    plan = models.CharField(max_length=20, choices=PLAN_CHOICES, default="free")
    status = models.CharField(max_length=20, choices=STATUS_CHOICES, default="active")
    monthly_ai_limit = models.PositiveIntegerField(default=30)
    monthly_project_limit = models.PositiveIntegerField(default=10)
    billing_cycle_start = models.DateField(default=timezone.now)
    created_at = models.DateTimeField(auto_now_add=True)
    updated_at = models.DateTimeField(auto_now=True)

    def monthly_ai_used(self) -> int:
        now = timezone.now()
        return self.user.usage_records.filter(
            created_at__year=now.year,
            created_at__month=now.month,
            success=True,
        ).count()

    def remaining_ai_generations(self) -> int:
        used = self.monthly_ai_used()
        return max(0, self.monthly_ai_limit - used)

    def usage_percentage(self) -> int:
        if self.monthly_ai_limit <= 0:
            return 100
        return min(100, int((self.monthly_ai_used() / self.monthly_ai_limit) * 100))

    def has_ai_quota(self) -> bool:
        return self.status == "active" and self.monthly_ai_used() < self.monthly_ai_limit

    def __str__(self) -> str:
        return f"{self.user.username} ({self.get_plan_display()})"


class UsageRecord(models.Model):
    """Audit log of AI generation calls and feature usage."""

    user = models.ForeignKey(
        settings.AUTH_USER_MODEL,
        on_delete=models.CASCADE,
        related_name="usage_records",
    )
    feature_name = models.CharField(max_length=80, db_index=True)
    action_type = models.CharField(max_length=80, default="generate")
    model_used = models.CharField(max_length=80, blank=True, default="")
    tokens_used = models.PositiveIntegerField(default=0)
    success = models.BooleanField(default=True, db_index=True)
    error_message = models.TextField(blank=True, default="")
    created_at = models.DateTimeField(auto_now_add=True, db_index=True)
    updated_at = models.DateTimeField(auto_now=True)

    class Meta:
        ordering = ["-created_at"]

    def __str__(self) -> str:
        status_txt = "OK" if self.success else "ERR"
        return f"{self.user.username} - {self.feature_name} [{status_txt}]"
