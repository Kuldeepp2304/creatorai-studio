from django.conf import settings
from django.db import models


class AIConversation(models.Model):
    """Stores conversational threads with the AI Creator Assistant."""

    user = models.ForeignKey(
        settings.AUTH_USER_MODEL,
        on_delete=models.CASCADE,
        related_name="ai_conversations",
    )
    title = models.CharField(max_length=180, default="New Creator Chat")
    use_saved_projects_context = models.BooleanField(default=True)
    created_at = models.DateTimeField(auto_now_add=True)
    updated_at = models.DateTimeField(auto_now=True)

    class Meta:
        ordering = ["-updated_at"]

    def __str__(self) -> str:
        return f"{self.user.username}: {self.title}"


class AIMessage(models.Model):
    """Individual user or assistant messages inside an AIConversation."""

    ROLE_CHOICES = [
        ("user", "User"),
        ("assistant", "Assistant"),
    ]

    conversation = models.ForeignKey(
        AIConversation,
        on_delete=models.CASCADE,
        related_name="messages",
    )
    role = models.CharField(max_length=20, choices=ROLE_CHOICES)
    content = models.TextField()
    model_used = models.CharField(max_length=80, blank=True, default="")
    created_at = models.DateTimeField(auto_now_add=True)
    updated_at = models.DateTimeField(auto_now=True)

    class Meta:
        ordering = ["created_at"]

    def __str__(self) -> str:
        return f"[{self.role}] {self.content[:50]}"


class MultiPlatformBundle(models.Model):
    """Stores one-topic-to-multi-platform generated packages (YouTube, Instagram, Facebook)."""

    user = models.ForeignKey(
        settings.AUTH_USER_MODEL,
        on_delete=models.CASCADE,
        related_name="multiplatform_bundles",
    )
    project = models.ForeignKey(
        "projects.ContentProject",
        on_delete=models.SET_NULL,
        null=True,
        blank=True,
        related_name="multiplatform_bundles",
    )
    topic = models.CharField(max_length=255)
    niche = models.CharField(max_length=150, blank=True, default="")
    language = models.CharField(max_length=80, default="English")
    target_audience = models.CharField(max_length=255, blank=True, default="")
    selected_platforms = models.JSONField(default=list, blank=True)
    youtube_data = models.JSONField(default=dict, blank=True)
    instagram_data = models.JSONField(default=dict, blank=True)
    facebook_data = models.JSONField(default=dict, blank=True)
    created_at = models.DateTimeField(auto_now_add=True)
    updated_at = models.DateTimeField(auto_now=True)

    class Meta:
        ordering = ["-created_at"]

    def __str__(self) -> str:
        return f"Multi-Platform: {self.topic}"
