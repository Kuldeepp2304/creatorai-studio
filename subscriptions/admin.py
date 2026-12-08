from django.contrib import admin
from .models import Subscription, UsageRecord


@admin.register(Subscription)
class SubscriptionAdmin(admin.ModelAdmin):
    list_display = ("user", "plan", "status", "monthly_ai_limit", "monthly_project_limit", "updated_at")
    list_filter = ("plan", "status")


@admin.register(UsageRecord)
class UsageRecordAdmin(admin.ModelAdmin):
    list_display = ("user", "feature_name", "model_used", "tokens_used", "success", "created_at")
    list_filter = ("feature_name", "success")
