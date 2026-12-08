from django.conf import settings
from django.db.models.signals import post_save
from django.dispatch import receiver


@receiver(post_save, sender=settings.AUTH_USER_MODEL)
def create_user_defaults(sender, instance, created, **kwargs):
    """Automatically provision CreatorProfile, Free Subscription, and welcome Notification."""
    if not created:
        return
    from creator_profiles.models import CreatorProfile, Notification
    from subscriptions.models import Subscription

    CreatorProfile.objects.get_or_create(user=instance)
    Subscription.objects.get_or_create(user=instance)
    Notification.objects.create(
        user=instance,
        title="Welcome to CreatorAI Studio!",
        message="Complete your creator onboarding so AI tools tailor ideas, scripts, and SEO to your niche.",
        category="info",
        action_url="/accounts/onboarding/",
    )
