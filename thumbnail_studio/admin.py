from django.contrib import admin
from .models import ThumbnailProject


@admin.register(ThumbnailProject)
class ThumbnailProjectAdmin(admin.ModelAdmin):
    list_display = ("topic", "user", "platform", "image_generation_status", "created_at")
    list_filter = ("platform", "image_generation_status")
