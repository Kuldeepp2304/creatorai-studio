from django.contrib import admin
from .models import ResearchReport


@admin.register(ResearchReport)
class ResearchReportAdmin(admin.ModelAdmin):
    list_display = ("title", "user", "report_type", "created_at")
    list_filter = ("report_type",)
