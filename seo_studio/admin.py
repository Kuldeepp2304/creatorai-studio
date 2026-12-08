from django.contrib import admin
from .models import SEOResult, KeywordResearch


@admin.register(SEOResult)
class SEOResultAdmin(admin.ModelAdmin):
    list_display = ("topic", "user", "platform", "language", "created_at")
    list_filter = ("platform",)
    search_fields = ("topic", "user__username")


@admin.register(KeywordResearch)
class KeywordResearchAdmin(admin.ModelAdmin):
    list_display = ("seed_topic", "user", "platform", "country", "created_at")
    list_filter = ("platform",)
