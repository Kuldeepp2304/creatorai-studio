from django.contrib import admin
from .models import ContentProject


@admin.register(ContentProject)
class ContentProjectAdmin(admin.ModelAdmin):
    list_display = ("title", "user", "category", "folder_name", "status", "is_pinned", "updated_at")
    list_filter = ("status", "category")
    search_fields = ("title", "description", "user__username")
