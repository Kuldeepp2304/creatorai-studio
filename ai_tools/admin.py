from django.contrib import admin
from .models import AIConversation, AIMessage, MultiPlatformBundle


@admin.register(AIConversation)
class AIConversationAdmin(admin.ModelAdmin):
    list_display = ("title", "user", "use_saved_projects_context", "updated_at")


@admin.register(AIMessage)
class AIMessageAdmin(admin.ModelAdmin):
    list_display = ("conversation", "role", "model_used", "created_at")


@admin.register(MultiPlatformBundle)
class MultiPlatformBundleAdmin(admin.ModelAdmin):
    list_display = ("topic", "user", "language", "created_at")
