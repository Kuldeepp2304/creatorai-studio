from django.contrib import admin
from .models import ContentIdea


@admin.register(ContentIdea)
class ContentIdeaAdmin(admin.ModelAdmin):
    list_display = ("title", "user", "platform", "difficulty_level", "is_saved", "created_at")
    list_filter = ("platform", "difficulty_level", "is_saved")
    search_fields = ("title", "topic", "user__username")
