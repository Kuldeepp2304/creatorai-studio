from django.conf import settings
from django.db import models


class ContentCalendar(models.Model):
    """Groups scheduled content entries into a 7-day, 15-day, 30-day, or custom plan."""

    PLAN_CHOICES = [
        ("7_days", "7-Day Plan"),
        ("15_days", "15-Day Plan"),
        ("30_days", "30-Day Plan"),
        ("custom", "Custom Date Range"),
    ]

    user = models.ForeignKey(
        settings.AUTH_USER_MODEL,
        on_delete=models.CASCADE,
        related_name="content_calendars",
    )
    project = models.ForeignKey(
        "projects.ContentProject",
        on_delete=models.SET_NULL,
        null=True,
        blank=True,
        related_name="calendars",
    )
    title = models.CharField(max_length=180)
    plan_type = models.CharField(max_length=20, choices=PLAN_CHOICES, default="7_days")
    start_date = models.DateField()
    end_date = models.DateField()
    niche = models.CharField(max_length=150, blank=True, default="")
    notes = models.TextField(blank=True, default="")
    created_at = models.DateTimeField(auto_now_add=True)
    updated_at = models.DateTimeField(auto_now=True)

    class Meta:
        ordering = ["-start_date", "-created_at"]

    def __str__(self) -> str:
        return f"{self.title} ({self.start_date} to {self.end_date})"


class CalendarEntry(models.Model):
    """Single scheduled content item inside a ContentCalendar."""

    PLATFORM_CHOICES = [
        ("youtube", "YouTube"),
        ("instagram", "Instagram"),
        ("facebook", "Facebook"),
    ]

    STATUS_CHOICES = [
        ("idea", "Idea"),
        ("planned", "Planned"),
        ("in_progress", "In Progress"),
        ("ready", "Ready"),
        ("published", "Published"),
    ]

    calendar = models.ForeignKey(
        ContentCalendar,
        on_delete=models.CASCADE,
        related_name="entries",
    )
    user = models.ForeignKey(
        settings.AUTH_USER_MODEL,
        on_delete=models.CASCADE,
        related_name="calendar_entries",
    )
    entry_date = models.DateField(db_index=True)
    topic = models.CharField(max_length=255)
    platform = models.CharField(max_length=20, choices=PLATFORM_CHOICES, default="youtube")
    content_type = models.CharField(max_length=80, default="Video")
    hook = models.TextField(blank=True, default="")
    status = models.CharField(max_length=20, choices=STATUS_CHOICES, default="idea", db_index=True)
    notes = models.TextField(blank=True, default="")
    created_at = models.DateTimeField(auto_now_add=True)
    updated_at = models.DateTimeField(auto_now=True)

    class Meta:
        ordering = ["entry_date", "created_at"]
        indexes = [
            models.Index(fields=["user", "entry_date"]),
        ]

    def __str__(self) -> str:
        return f"{self.entry_date}: {self.topic}"
