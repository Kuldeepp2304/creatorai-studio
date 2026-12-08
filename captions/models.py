from django.conf import settings
from django.db import models


class Caption(models.Model):
    """Stores generated and edited social media captions."""

    PLATFORM_CHOICES = [
        ("youtube", "YouTube"),
        ("instagram", "Instagram"),
        ("facebook", "Facebook"),
    ]

    STYLE_CHOICES = [
        ("funny", "Funny"),
        ("professional", "Professional"),
        ("educational", "Educational"),
        ("emotional", "Emotional"),
        ("storytelling", "Storytelling"),
        ("informative", "Informative"),
        ("promotional", "Promotional"),
        ("engaging", "Engaging"),
    ]

    LENGTH_CHOICES = [
        ("short", "Short (1-2 lines)"),
        ("medium", "Medium (3-5 lines)"),
        ("long", "Long (Story / Micro-blog)"),
    ]

    user = models.ForeignKey(
        settings.AUTH_USER_MODEL,
        on_delete=models.CASCADE,
        related_name="captions",
    )
    project = models.ForeignKey(
        "projects.ContentProject",
        on_delete=models.SET_NULL,
        null=True,
        blank=True,
        related_name="captions",
    )
    topic = models.CharField(max_length=255)
    platform = models.CharField(max_length=20, choices=PLATFORM_CHOICES, default="instagram", db_index=True)
    language = models.CharField(max_length=80, default="English")
    tone = models.CharField(max_length=80, blank=True, default="Relatable")
    style = models.CharField(max_length=30, choices=STYLE_CHOICES, default="engaging")
    target_audience = models.CharField(max_length=255, blank=True, default="")
    caption_length = models.CharField(max_length=20, choices=LENGTH_CHOICES, default="medium")
    cta_input = models.CharField(max_length=255, blank=True, default="")

    caption_options = models.JSONField(default=list, blank=True)
    selected_caption = models.TextField(blank=True, default="")
    keywords = models.JSONField(default=list, blank=True)
    hashtags = models.JSONField(default=list, blank=True)
    cta_suggestions = models.JSONField(default=list, blank=True)
    emoji_suggestions = models.JSONField(default=list, blank=True)
    raw_ai_data = models.JSONField(default=dict, blank=True)
    created_at = models.DateTimeField(auto_now_add=True)
    updated_at = models.DateTimeField(auto_now=True)

    class Meta:
        ordering = ["-created_at"]

    def __str__(self) -> str:
        return f"Caption: {self.topic} ({self.platform})"


class HashtagCollection(models.Model):
    """Stores categorized hashtag sets generated for a topic & platform."""

    PLATFORM_CHOICES = [
        ("youtube", "YouTube"),
        ("instagram", "Instagram"),
        ("facebook", "Facebook"),
    ]

    user = models.ForeignKey(
        settings.AUTH_USER_MODEL,
        on_delete=models.CASCADE,
        related_name="hashtag_collections",
    )
    project = models.ForeignKey(
        "projects.ContentProject",
        on_delete=models.SET_NULL,
        null=True,
        blank=True,
        related_name="hashtag_collections",
    )
    topic = models.CharField(max_length=255)
    platform = models.CharField(max_length=20, choices=PLATFORM_CHOICES, default="instagram")
    niche = models.CharField(max_length=150, blank=True, default="")
    language = models.CharField(max_length=80, default="English")

    broad_hashtags = models.JSONField(default=list, blank=True)
    niche_hashtags = models.JSONField(default=list, blank=True)
    community_hashtags = models.JSONField(default=list, blank=True)
    all_hashtags_text = models.TextField(blank=True, default="")
    created_at = models.DateTimeField(auto_now_add=True)
    updated_at = models.DateTimeField(auto_now=True)

    class Meta:
        ordering = ["-created_at"]

    def __str__(self) -> str:
        return f"Hashtags: {self.topic} ({self.platform})"
