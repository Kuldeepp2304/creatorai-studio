from django.conf import settings
from django.db import models


class ThumbnailProject(models.Model):
    """Stores thumbnail planning, image prompts, and optional real generated images."""

    PLATFORM_CHOICES = [
        ("youtube", "YouTube Thumbnail (16:9)"),
        ("instagram_reel", "Instagram Reel Cover (9:16)"),
        ("facebook", "Facebook Video Thumbnail"),
    ]

    IMAGE_STATUS_CHOICES = [
        ("prompt_only", "Prompt & Concept Only (No Image Service Configured)"),
        ("generated", "Image Generated"),
        ("failed", "Image Generation Failed"),
    ]

    user = models.ForeignKey(
        settings.AUTH_USER_MODEL,
        on_delete=models.CASCADE,
        related_name="thumbnail_projects",
    )
    project = models.ForeignKey(
        "projects.ContentProject",
        on_delete=models.SET_NULL,
        null=True,
        blank=True,
        related_name="thumbnails",
    )
    topic = models.CharField(max_length=255)
    platform = models.CharField(max_length=20, choices=PLATFORM_CHOICES, default="youtube")
    style = models.CharField(max_length=80, blank=True, default="High-Contrast Bold")
    target_audience = models.CharField(max_length=255, blank=True, default="")

    headline_options = models.JSONField(default=list, blank=True)
    selected_headline = models.CharField(max_length=120, blank=True, default="")
    thumbnail_ideas = models.JSONField(default=list, blank=True)
    image_prompt = models.TextField(blank=True, default="")
    color_palette = models.JSONField(default=list, blank=True)
    layout_recommendation = models.TextField(blank=True, default="")
    background_suggestion = models.TextField(blank=True, default="")

    generated_image = models.ImageField(upload_to="thumbnails/", null=True, blank=True)
    image_generation_status = models.CharField(
        max_length=30,
        choices=IMAGE_STATUS_CHOICES,
        default="prompt_only",
    )
    raw_ai_data = models.JSONField(default=dict, blank=True)
    created_at = models.DateTimeField(auto_now_add=True)
    updated_at = models.DateTimeField(auto_now=True)

    class Meta:
        ordering = ["-created_at"]

    def __str__(self) -> str:
        return f"Thumbnail: {self.topic}"
