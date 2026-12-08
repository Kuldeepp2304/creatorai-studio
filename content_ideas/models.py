from django.conf import settings
from django.db import models


class ContentIdea(models.Model):
    """Stores generated and user-saved content ideas."""

    PLATFORM_CHOICES = [
        ("youtube_long", "YouTube Long Video"),
        ("youtube_short", "YouTube Shorts"),
        ("instagram_reel", "Instagram Reels"),
        ("instagram_post", "Instagram Posts"),
        ("facebook_reel", "Facebook Reels"),
        ("facebook_post", "Facebook Posts"),
    ]

    DIFFICULTY_CHOICES = [
        ("beginner", "Beginner"),
        ("intermediate", "Intermediate"),
        ("advanced", "Advanced"),
    ]

    user = models.ForeignKey(
        settings.AUTH_USER_MODEL,
        on_delete=models.CASCADE,
        related_name="content_ideas",
    )
    project = models.ForeignKey(
        "projects.ContentProject",
        on_delete=models.SET_NULL,
        null=True,
        blank=True,
        related_name="ideas",
    )
    topic = models.CharField(max_length=255)
    niche = models.CharField(max_length=150, blank=True, default="")
    platform = models.CharField(max_length=30, choices=PLATFORM_CHOICES, default="youtube_long", db_index=True)
    language = models.CharField(max_length=80, default="English")
    target_audience = models.CharField(max_length=255, blank=True, default="")
    content_style = models.CharField(max_length=80, blank=True, default="")
    video_duration = models.CharField(max_length=80, blank=True, default="")
    difficulty_level = models.CharField(max_length=20, choices=DIFFICULTY_CHOICES, default="beginner")

    # Structured AI Output Fields
    title = models.CharField(max_length=255)
    idea_description = models.TextField()
    content_concept = models.TextField(blank=True, default="")
    opening_hook = models.TextField(blank=True, default="")
    content_format = models.CharField(max_length=120, blank=True, default="")
    suggested_duration = models.CharField(max_length=80, blank=True, default="")
    storytelling_direction = models.TextField(blank=True, default="")
    audience_appeal = models.TextField(blank=True, default="")
    thumbnail_idea = models.TextField(blank=True, default="")
    cta = models.CharField(max_length=255, blank=True, default="")

    raw_ai_data = models.JSONField(default=dict, blank=True)
    is_saved = models.BooleanField(default=True, db_index=True)
    created_at = models.DateTimeField(auto_now_add=True)
    updated_at = models.DateTimeField(auto_now=True)

    class Meta:
        ordering = ["-created_at"]
        indexes = [
            models.Index(fields=["user", "is_saved"]),
            models.Index(fields=["user", "platform"]),
        ]

    def __str__(self) -> str:
        return self.title
