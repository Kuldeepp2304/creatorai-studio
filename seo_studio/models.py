from django.conf import settings
from django.db import models


class SEOResult(models.Model):
    """Stores platform-specific AI SEO packages and title analysis."""

    PLATFORM_CHOICES = [
        ("youtube", "YouTube"),
        ("instagram", "Instagram"),
        ("facebook", "Facebook"),
    ]

    user = models.ForeignKey(
        settings.AUTH_USER_MODEL,
        on_delete=models.CASCADE,
        related_name="seo_results",
    )
    project = models.ForeignKey(
        "projects.ContentProject",
        on_delete=models.SET_NULL,
        null=True,
        blank=True,
        related_name="seo_results",
    )
    platform = models.CharField(max_length=20, choices=PLATFORM_CHOICES, default="youtube", db_index=True)
    topic = models.CharField(max_length=255)
    target_audience = models.CharField(max_length=255, blank=True, default="")
    language = models.CharField(max_length=80, default="English")

    generated_titles = models.JSONField(default=list, blank=True)
    description = models.TextField(blank=True, default="")
    keywords = models.JSONField(default=list, blank=True)
    tags = models.JSONField(default=list, blank=True)
    hashtags = models.JSONField(default=list, blank=True)
    thumbnail_text = models.CharField(max_length=200, blank=True, default="")
    search_phrases = models.JSONField(default=list, blank=True)
    chapters = models.JSONField(default=list, blank=True)

    # Instagram & Facebook specific fields
    opening_caption = models.TextField(blank=True, default="")
    cover_text = models.CharField(max_length=200, blank=True, default="")
    engagement_questions = models.JSONField(default=list, blank=True)
    cta = models.CharField(max_length=255, blank=True, default="")

    # Title Analysis (Relevance, Clarity, Readability, Search Intent, Audience Relevance)
    title_analysis = models.JSONField(default=dict, blank=True)
    data_source_label = models.CharField(
        max_length=200,
        default="AI-generated SEO recommendations (not verified external search volume metrics)",
    )
    raw_ai_data = models.JSONField(default=dict, blank=True)
    created_at = models.DateTimeField(auto_now_add=True)
    updated_at = models.DateTimeField(auto_now=True)

    class Meta:
        ordering = ["-created_at"]

    def __str__(self) -> str:
        return f"{self.get_platform_display()} SEO: {self.topic}"


class KeywordResearch(models.Model):
    """Stores keyword & search-intent brainstorming results."""

    PLATFORM_CHOICES = [
        ("youtube", "YouTube"),
        ("instagram", "Instagram"),
        ("facebook", "Facebook"),
    ]

    user = models.ForeignKey(
        settings.AUTH_USER_MODEL,
        on_delete=models.CASCADE,
        related_name="keyword_researches",
    )
    project = models.ForeignKey(
        "projects.ContentProject",
        on_delete=models.SET_NULL,
        null=True,
        blank=True,
        related_name="keyword_researches",
    )
    seed_topic = models.CharField(max_length=255)
    platform = models.CharField(max_length=20, choices=PLATFORM_CHOICES, default="youtube")
    country = models.CharField(max_length=80, blank=True, default="Global")
    language = models.CharField(max_length=80, default="English")

    primary_keywords = models.JSONField(default=list, blank=True)
    long_tail_keywords = models.JSONField(default=list, blank=True)
    question_keywords = models.JSONField(default=list, blank=True)
    content_angles = models.JSONField(default=list, blank=True)
    data_source_label = models.CharField(
        max_length=200,
        default="AI-generated keyword suggestions (search volume & difficulty require external analytics tools)",
    )
    raw_ai_data = models.JSONField(default=dict, blank=True)
    created_at = models.DateTimeField(auto_now_add=True)
    updated_at = models.DateTimeField(auto_now=True)

    class Meta:
        ordering = ["-created_at"]

    def __str__(self) -> str:
        return f"Keywords: {self.seed_topic} ({self.platform})"
