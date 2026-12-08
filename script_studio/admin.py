from django.contrib import admin
from .models import VideoScript


@admin.register(VideoScript)
class VideoScriptAdmin(admin.ModelAdmin):
    list_display = ("title", "user", "platform", "script_format", "duration", "created_at")
    list_filter = ("platform", "script_format")
    search_fields = ("title", "topic", "user__username")
