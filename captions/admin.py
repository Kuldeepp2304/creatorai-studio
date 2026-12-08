from django.contrib import admin
from .models import Caption, HashtagCollection


@admin.register(Caption)
class CaptionAdmin(admin.ModelAdmin):
    list_display = ("topic", "user", "platform", "style", "created_at")
    list_filter = ("platform", "style")


@admin.register(HashtagCollection)
class HashtagCollectionAdmin(admin.ModelAdmin):
    list_display = ("topic", "user", "platform", "created_at")
    list_filter = ("platform",)
