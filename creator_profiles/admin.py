from django.contrib import admin
from .models import SocialPlatform, CreatorProfile, ConnectedSocialAccount, Notification


@admin.register(SocialPlatform)
class SocialPlatformAdmin(admin.ModelAdmin):
    list_display = ("name", "slug", "is_active", "created_at")
    prepopulated_fields = {"slug": ("name",)}


@admin.register(CreatorProfile)
class CreatorProfileAdmin(admin.ModelAdmin):
    list_display = ("user", "niche", "primary_language", "experience_level", "updated_at")
    search_fields = ("user__username", "niche", "target_audience")
    filter_horizontal = ("platforms",)


@admin.register(ConnectedSocialAccount)
class ConnectedSocialAccountAdmin(admin.ModelAdmin):
    list_display = ("user", "platform", "handle_or_name", "is_oauth_connected", "updated_at")


@admin.register(Notification)
class NotificationAdmin(admin.ModelAdmin):
    list_display = ("user", "title", "category", "is_read", "created_at")
    list_filter = ("category", "is_read")
