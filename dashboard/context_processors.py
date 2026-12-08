from django.conf import settings


def studio_context(request):
    """Inject global CreatorAI Studio metadata, notifications, and DB fallback status."""
    context = {
        "SITE_NAME": getattr(settings, "SITE_NAME", "CreatorAI Studio"),
        "SITE_TAGLINE": getattr(settings, "SITE_TAGLINE", "Create Smarter. Grow Faster. All with AI."),
        "GEMINI_CONFIGURED": bool(getattr(settings, "GEMINI_API_KEY", "")),
        "USING_TEMPORARY_SQLITE_FALLBACK": getattr(settings, "USING_TEMPORARY_SQLITE_FALLBACK", False),
        "unread_notifications_count": 0,
        "recent_notifications": [],
        "user_subscription": None,
        "creator_profile": None,
    }
    if request.user.is_authenticated:
        from creator_profiles.models import CreatorProfile, Notification
        from subscriptions.models import Subscription

        notifs = Notification.objects.filter(user=request.user).order_by("-created_at")
        context["unread_notifications_count"] = notifs.filter(is_read=False).count()
        context["recent_notifications"] = list(notifs[:5])
        context["creator_profile"], _ = CreatorProfile.objects.get_or_create(user=request.user)
        context["user_subscription"], _ = Subscription.objects.get_or_create(user=request.user)
    return context
