from django.conf import settings
from django.db import models


class SocialPlatform(models.Model):
    """Supported social media platforms (YouTube, Instagram, Facebook)."""

    name = models.CharField(max_length=50, unique=True)
    slug = models.SlugField(max_length=50, unique=True)
    icon_class = models.CharField(max_length=60, default="bi-globe")
    brand_color = models.CharField(max_length=20, default="#6C4CE8")
    is_active = models.BooleanField(default=True)
    created_at = models.DateTimeField(auto_now_add=True)
    updated_at = models.DateTimeField(auto_now=True)

    class Meta:
        ordering = ["name"]

    def __str__(self) -> str:
        return self.name


class CreatorProfile(models.Model):
    """Stores creator onboarding answers and AI personalization preferences."""

    EXPERIENCE_CHOICES = [
        ("beginner", "Beginner (Just starting out)"),
        ("intermediate", "Intermediate (Growing steadily)"),
        ("pro", "Professional (Full-time / Monetized)"),
    ]

    DURATION_CHOICES = [
        ("under_60s", "Under 60 seconds (Shorts / Reels)"),
        ("1_5_min", "1 to 5 minutes"),
        ("5_15_min", "5 to 15 minutes"),
        ("15_plus_min", "15+ minutes (Deep dive)"),
        ("mixed", "Mixed (Short & Long form)"),
    ]

    STYLE_CHOICES = [
        ("educational", "Educational & Informative"),
        ("comedy", "Comedy & Relatable"),
        ("storytelling", "Storytelling & Documentary"),
        ("entertaining", "Fast-Paced & Entertaining"),
        ("tutorial", "Step-by-Step Tutorials"),
        ("vlog", "Lifestyle & Vlogs"),
        ("review", "Reviews & Comparisons"),
    ]

    user = models.OneToOneField(
        settings.AUTH_USER_MODEL,
        on_delete=models.CASCADE,
        related_name="creator_profile",
    )
    niche = models.CharField(max_length=150, blank=True, default="")
    platforms = models.ManyToManyField(SocialPlatform, blank=True, related_name="creators")
    primary_language = models.CharField(max_length=80, blank=True, default="English")
    country = models.CharField(max_length=80, blank=True, default="Global")
    target_audience = models.CharField(max_length=255, blank=True, default="")
    content_types = models.JSONField(default=list, blank=True)
    preferred_duration = models.CharField(
        max_length=30,
        choices=DURATION_CHOICES,
        default="mixed",
    )
    content_style = models.CharField(
        max_length=30,
        choices=STYLE_CHOICES,
        default="educational",
    )
    experience_level = models.CharField(
        max_length=20,
        choices=EXPERIENCE_CHOICES,
        default="beginner",
    )
    bio = models.TextField(blank=True, default="")
    created_at = models.DateTimeField(auto_now_add=True)
    updated_at = models.DateTimeField(auto_now=True)

    def get_platform_names(self) -> list[str]:
        return list(self.platforms.values_list("name", flat=True))

    def to_ai_context(self) -> str:
        """Build a concise profile summary string for AI personalization."""
        platforms = ", ".join(self.get_platform_names()) or "YouTube, Instagram, Facebook"
        types = ", ".join(self.content_types) if self.content_types else "Videos & Reels"
        return (
            f"Creator Niche: {self.niche or 'General Content'}; "
            f"Platforms: {platforms}; "
            f"Language: {self.primary_language or 'English'}; "
            f"Country/Region: {self.country or 'Global'}; "
            f"Target Audience: {self.target_audience or 'General viewers'}; "
            f"Content Types: {types}; "
            f"Preferred Duration: {self.get_preferred_duration_display()}; "
            f"Content Style: {self.get_content_style_display()}; "
            f"Experience Level: {self.get_experience_level_display()}."
        )

    def __str__(self) -> str:
        return f"Profile: {self.user.username}"


class ConnectedSocialAccount(models.Model):
    """Stores public creator channel/account links configured by the user."""

    user = models.ForeignKey(
        settings.AUTH_USER_MODEL,
        on_delete=models.CASCADE,
        related_name="connected_social_accounts",
    )
    platform = models.ForeignKey(
        SocialPlatform,
        on_delete=models.CASCADE,
        related_name="connected_accounts",
    )
    handle_or_name = models.CharField(max_length=150)
    public_url = models.URLField(max_length=500, blank=True)
    is_oauth_connected = models.BooleanField(default=False)
    created_at = models.DateTimeField(auto_now_add=True)
    updated_at = models.DateTimeField(auto_now=True)

    class Meta:
        unique_together = ("user", "platform")
        ordering = ["platform__name"]

    def __str__(self) -> str:
        return f"{self.user.username} - {self.platform.name}: {self.handle_or_name}"


class Notification(models.Model):
    """In-app notification items for a user."""

    CATEGORY_CHOICES = [
        ("info", "Info"),
        ("success", "Success"),
        ("warning", "Warning"),
    ]

    user = models.ForeignKey(
        settings.AUTH_USER_MODEL,
        on_delete=models.CASCADE,
        related_name="notifications",
    )
    title = models.CharField(max_length=150)
    message = models.TextField()
    category = models.CharField(max_length=20, choices=CATEGORY_CHOICES, default="info")
    action_url = models.CharField(max_length=255, blank=True, default="")
    is_read = models.BooleanField(default=False, db_index=True)
    created_at = models.DateTimeField(auto_now_add=True)
    updated_at = models.DateTimeField(auto_now=True)

    class Meta:
        ordering = ["-created_at"]

    def __str__(self) -> str:
        return f"{self.user.username}: {self.title}"
