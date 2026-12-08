from django.conf import settings
from django.db import models


class VideoScript(models.Model):
    """Stores AI-generated and user-edited video scripts."""

    FORMAT_CHOICES = [
        ("youtube_shorts", "YouTube Shorts"),
        ("instagram_reels", "Instagram Reels"),
        ("facebook_reels", "Facebook Reels"),
        ("youtube_long", "YouTube Long Videos"),
        ("comedy", "Comedy Videos"),
        ("educational", "Educational Videos"),
        ("gaming", "Gaming Videos"),
        ("vlogs", "Vlogs"),
        ("tutorials", "Tutorials"),
        ("storytelling", "Storytelling"),
        ("reviews", "Reviews"),
        ("explainer", "Explainer Videos"),
    ]

    PLATFORM_CHOICES = [
        ("youtube", "YouTube"),
        ("instagram", "Instagram"),
        ("facebook", "Facebook"),
    ]

    user = models.ForeignKey(
        settings.AUTH_USER_MODEL,
        on_delete=models.CASCADE,
        related_name="video_scripts",
    )
    project = models.ForeignKey(
        "projects.ContentProject",
        on_delete=models.SET_NULL,
        null=True,
        blank=True,
        related_name="scripts",
    )
    source_idea = models.ForeignKey(
        "content_ideas.ContentIdea",
        on_delete=models.SET_NULL,
        null=True,
        blank=True,
        related_name="scripts",
    )

    topic = models.CharField(max_length=255)
    niche = models.CharField(max_length=150, blank=True, default="")
    platform = models.CharField(max_length=20, choices=PLATFORM_CHOICES, default="youtube", db_index=True)
    script_format = models.CharField(max_length=30, choices=FORMAT_CHOICES, default="youtube_long")
    language = models.CharField(max_length=80, default="English")
    duration = models.CharField(max_length=60, default="60 seconds")
    num_characters = models.PositiveSmallIntegerField(default=1)
    target_audience = models.CharField(max_length=255, blank=True, default="")
    tone = models.CharField(max_length=80, blank=True, default="Engaging")
    script_style = models.CharField(max_length=80, blank=True, default="Conversational")
    important_points = models.TextField(blank=True, default="")
    things_to_avoid = models.TextField(blank=True, default="")

    # Generated Script Output
    title = models.CharField(max_length=255)
    opening_hook = models.TextField(blank=True, default="")
    full_script = models.TextField()
    scene_breakdown = models.JSONField(default=list, blank=True)
    dialogues = models.TextField(blank=True, default="")
    character_personalities = models.TextField(blank=True, default="")
    facial_expressions = models.TextField(blank=True, default="")
    camera_directions = models.TextField(blank=True, default="")
    visual_suggestions = models.TextField(blank=True, default="")
    bgm_suggestions = models.TextField(blank=True, default="")
    ending = models.TextField(blank=True, default="")
    cta = models.CharField(max_length=255, blank=True, default="")

    raw_ai_data = models.JSONField(default=dict, blank=True)
    created_at = models.DateTimeField(auto_now_add=True)
    updated_at = models.DateTimeField(auto_now=True)

    class Meta:
        ordering = ["-created_at"]
        indexes = [
            models.Index(fields=["user", "platform"]),
        ]

    def __str__(self) -> str:
        return self.title
