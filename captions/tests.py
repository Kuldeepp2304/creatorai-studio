from unittest.mock import patch
from django.contrib.auth import get_user_model
from django.test import TestCase
from django.urls import reverse

from ai_tools.services.schemas import CaptionResponse
from .models import Caption

User = get_user_model()


class CaptionsTests(TestCase):
    def setUp(self):
        self.user = User.objects.create_user(username="capuser", email="cap@example.com", password="Password123!")

    @patch("captions.views.generate_captions")
    def test_caption_generation_edit_and_delete(self, mock_cap):
        mock_cap.return_value = CaptionResponse(
            caption_options=["Option 1 caption", "Option 2 caption"],
            keywords=["study", "routine"],
            hashtags=["#studyroutine"],
            cta_suggestions=["Save for later!"],
            emoji_suggestions=["📚", "☕"],
        )
        self.client.force_login(self.user)
        resp = self.client.post(
            reverse("captions:index"),
            {
                "topic": "Morning study routine",
                "platform": "instagram",
                "style": "educational",
                "caption_length": "short",
                "tone": "Friendly",
                "language": "English",
            },
        )
        self.assertRedirects(resp, reverse("captions:index"))
        cap = Caption.objects.get(user=self.user)
        self.assertEqual(cap.selected_caption, "Option 1 caption")

        self.client.post(reverse("captions:edit", args=[cap.id]), {"selected_caption": "Edited caption"})
        cap.refresh_from_db()
        self.assertEqual(cap.selected_caption, "Edited caption")

        self.client.post(reverse("captions:delete", args=[cap.id]))
        self.assertEqual(Caption.objects.count(), 0)
