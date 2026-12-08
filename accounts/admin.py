from django.contrib import admin
from django.contrib.auth.admin import UserAdmin as BaseUserAdmin
from .models import User


@admin.register(User)
class UserAdmin(BaseUserAdmin):
    list_display = ("username", "email", "full_name", "is_onboarded", "is_staff", "created_at")
    list_filter = ("is_onboarded", "email_verified", "is_staff", "is_active")
    search_fields = ("username", "email", "full_name")
    fieldsets = BaseUserAdmin.fieldsets + (
        ("CreatorAI Studio", {"fields": ("full_name", "is_onboarded", "email_verified", "preferred_theme")}),
    )
