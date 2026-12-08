from django.contrib.auth.models import AbstractUser
from django.db import models


class User(AbstractUser):
    """Custom user model for CreatorAI Studio."""

    THEME_CHOICES = [
        ("system", "Follow System"),
        ("light", "Light Mode"),
        ("dark", "Dark Mode"),
    ]

    email = models.EmailField(unique=True, db_index=True)
    full_name = models.CharField(max_length=150, blank=True)
    is_onboarded = models.BooleanField(default=False)
    email_verified = models.BooleanField(default=False)
    preferred_theme = models.CharField(
        max_length=10,
        choices=THEME_CHOICES,
        default="system",
    )
    created_at = models.DateTimeField(auto_now_add=True)
    updated_at = models.DateTimeField(auto_now=True)

    class Meta:
        ordering = ["-created_at"]

    def get_display_name(self) -> str:
        """Return the cleanest display name for the user."""
        if self.full_name:
            return self.full_name
        full = self.get_full_name().strip()
        return full or self.username

    def __str__(self) -> str:
        return self.username
