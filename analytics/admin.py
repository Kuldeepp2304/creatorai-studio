from django.contrib import admin
from .models import AnalyticsRecord


@admin.register(AnalyticsRecord)
class AnalyticsRecordAdmin(admin.ModelAdmin):
    list_display = ("content_title", "user", "platform", "published_date", "views", "reach", "data_source")
    list_filter = ("platform", "data_source")
