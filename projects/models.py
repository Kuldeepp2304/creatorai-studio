from django.conf import settings
from django.db import models


class ContentProject(models.Model):
    """Organizes saved ideas, scripts, SEO packages, captions, and thumbnails into folders/projects."""

    STATUS_CHOICES = [
        ("active", "Active"),
        ("completed", "Completed"),
        ("archived", "Archived"),
    ]

    user = models.ForeignKey(
        settings.AUTH_USER_MODEL,
        on_delete=models.CASCADE,
        related_name="content_projects",
    )
    title = models.CharField(max_length=180)
    description = models.TextField(blank=True, default="")
    category = models.CharField(max_length=80, blank=True, default="General", db_index=True)
    folder_name = models.CharField(max_length=80, blank=True, default="Default", db_index=True)
    tags = models.JSONField(default=list, blank=True)
    status = models.CharField(max_length=20, choices=STATUS_CHOICES, default="active", db_index=True)
    is_pinned = models.BooleanField(default=False)
    created_at = models.DateTimeField(auto_now_add=True)
    updated_at = models.DateTimeField(auto_now=True)

    class Meta:
        ordering = ["-is_pinned", "-updated_at"]
        indexes = [
            models.Index(fields=["user", "status"]),
            models.Index(fields=["user", "folder_name"]),
        ]

    def __str__(self) -> str:
        return self.title
