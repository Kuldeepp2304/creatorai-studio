from unittest.mock import patch
from django.contrib.auth import get_user_model
from django.test import TestCase, override_settings
from django.urls import reverse

from ai_tools.services.schemas import ContentIdeaItem, IdeaBatchResponse
from .models import ContentIdea

User = get_user_model()


class ContentIdeasTests(TestCase):
    def setUp(self):
        self.user_a = User.objects.create_user(username="user_a", email="a@example.com", password="Password123!")
        self.user_b = User.objects.create_user(username="user_b", email="b@example.com", password="Password123!")

    @override_settings(GEMINI_API_KEY="")
    def test_missing_api_key_shows_clear_error(self):
        self.client.force_login(self.user_a)
        resp = self.client.post(
            reverse("content_ideas:index"),
            {
                "topic": "Study tips",
                "niche": "Education",
                "platform": "youtube_short",
                "target_audience": "Students",
                "language": "English",
                "content_style": "Educational",
                "video_duration": "45 seconds",
                "num_ideas": 2,
                "difficulty_level": "beginner",
            },
        )
        self.assertEqual(resp.status_code, 200)
        self.assertContains(resp, "Gemini API key is not configured")
        self.assertEqual(ContentIdea.objects.count(), 0)

    @patch("content_ideas.views.generate_content_ideas")
    def test_generate_edit_toggle_and_delete_idea_with_ownership(self, mock_gen):
        mock_gen.return_value = IdeaBatchResponse(
            ideas=[
                ContentIdeaItem(
                    title="3 Exam Hacks Nobody Talks About",
                    idea_description="Quick study workflow for finals.",
                    content_concept="Split-screen before/after.",
                    opening_hook="Stop rereading your textbook!",
                    target_audience="College students",
                    content_format="YouTube Shorts",
                    suggested_duration="45 seconds",
                    storytelling_direction="Fast-paced 3-step demo",
                    audience_appeal="Saves revision time",
                    difficulty="beginner",
                    thumbnail_idea="Red X over textbook",
                    cta="Save this for finals!",
                )
            ]
        )

        self.client.force_login(self.user_a)
        resp = self.client.post(
            reverse("content_ideas:index"),
            {
                "topic": "Exam study hacks",
                "niche": "Education",
                "platform": "youtube_short",
                "target_audience": "Students",
                "language": "English",
                "content_style": "Educational",
                "video_duration": "45 seconds",
                "num_ideas": 1,
                "difficulty_level": "beginner",
            },
        )
        self.assertRedirects(resp, reverse("content_ideas:index"))
        idea = ContentIdea.objects.get(user=self.user_a)
        self.assertEqual(idea.title, "3 Exam Hacks Nobody Talks About")

        # User B cannot access or modify User A's idea
        self.client.force_login(self.user_b)
        self.assertEqual(self.client.get(reverse("content_ideas:edit", args=[idea.id])).status_code, 404)
        self.assertEqual(self.client.post(reverse("content_ideas:delete", args=[idea.id])).status_code, 404)

        # User A edits, toggles save, and deletes
        self.client.force_login(self.user_a)
        edit_resp = self.client.post(
            reverse("content_ideas:edit", args=[idea.id]),
            {
                "title": "Updated Exam Hack Title",
                "idea_description": idea.idea_description,
                "content_concept": idea.content_concept,
                "opening_hook": idea.opening_hook,
                "storytelling_direction": idea.storytelling_direction,
                "thumbnail_idea": idea.thumbnail_idea,
                "cta": idea.cta,
                "is_saved": True,
            },
        )
        self.assertRedirects(edit_resp, reverse("content_ideas:index"))
        idea.refresh_from_db()
        self.assertEqual(idea.title, "Updated Exam Hack Title")

        self.client.post(reverse("content_ideas:toggle_save", args=[idea.id]))
        idea.refresh_from_db()
        self.assertFalse(idea.is_saved)

        self.client.post(reverse("content_ideas:delete", args=[idea.id]))
        self.assertEqual(ContentIdea.objects.count(), 0)
