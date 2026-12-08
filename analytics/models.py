from django.conf import settings
from django.db import models


class AnalyticsRecord(models.Model):
    """Stores creator content performance metrics (manually entered or imported)."""

    PLATFORM_CHOICES = [
        ("youtube", "YouTube"),
        ("instagram", "Instagram"),
        ("facebook", "Facebook"),
    ]

    SOURCE_CHOICES = [
        ("manual", "Manually Entered"),
        ("imported", "Imported from Platform API"),
    ]

    user = models.ForeignKey(
        settings.AUTH_USER_MODEL,
        on_delete=models.CASCADE,
        related_name="analytics_records",
    )
    content_title = models.CharField(max_length=255)
    platform = models.CharField(max_length=20, choices=PLATFORM_CHOICES, default="youtube", db_index=True)
    published_date = models.DateField(db_index=True)
    views = models.PositiveIntegerField(null=True, blank=True)
    likes = models.PositiveIntegerField(null=True, blank=True)
    comments = models.PositiveIntegerField(null=True, blank=True)
    shares = models.PositiveIntegerField(null=True, blank=True)
    reach = models.PositiveIntegerField(null=True, blank=True)
    saves = models.PositiveIntegerField(null=True, blank=True)
    data_source = models.CharField(max_length=20, choices=SOURCE_CHOICES, default="manual")
    notes = models.TextField(blank=True, default="")
    created_at = models.DateTimeField(auto_now_add=True)
    updated_at = models.DateTimeField(auto_now=True)

    class Meta:
        ordering = ["-published_date", "-created_at"]

    @property
    def engagement_rate_by_reach(self) -> float | None:
        """
        Compute ((Likes + Comments + Shares) / Reach) * 100 ONLY when Reach > 0
        and at least one engagement metric is provided.
        """
        if not self.reach or self.reach <= 0:
            return None
        metrics = [self.likes, self.comments, self.shares]
        if all(m is None for m in metrics):
            return None
        total_engagement = sum(m or 0 for m in metrics)
        return round((total_engagement / self.reach) * 100, 2)

    def __str__(self) -> str:
        return f"{self.content_title} ({self.platform})"
