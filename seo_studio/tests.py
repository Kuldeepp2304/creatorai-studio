from unittest.mock import patch
from django.contrib.auth import get_user_model
from django.test import TestCase
from django.urls import reverse

from ai_tools.services.schemas import TitleAnalysis, YouTubeSEOResponse
from .models import SEOResult

User = get_user_model()


class SEOStudioTests(TestCase):
    def setUp(self):
        self.user = User.objects.create_user(username="seouser", email="seo@example.com", password="Password123!")

    @patch("seo_studio.views.generate_seo_package")
    def test_youtube_seo_generation_and_deletion(self, mock_seo):
        mock_seo.return_value = YouTubeSEOResponse(
            titles=["How to Edit Shorts Fast"],
            description="Step-by-step mobile editing guide.",
            keywords=["edit youtube shorts", "mobile video editing"],
            tags=["shorts", "editing"],
            thumbnail_text="EDIT IN 5 MIN",
            hashtags=["#youtubeshorts"],
            search_phrases=["how to edit shorts on phone"],
            chapters=["0:00 Intro", "0:45 Cuts"],
            title_analysis=TitleAnalysis(
                analyzed_title="How to Edit Shorts Fast",
                relevance_score="High",
                clarity_score="High",
                readability_score="Easy",
                search_intent="How-to tutorial",
                audience_relevance="Strong for beginners",
                improvement_tips=["Add year or app name for specificity"],
            ),
        )
        self.client.force_login(self.user)
        resp = self.client.post(
            reverse("seo_studio:index"),
            {
                "platform": "youtube",
                "topic": "Mobile Shorts editing",
                "draft_title": "How to Edit Shorts Fast",
                "target_audience": "Beginners",
                "language": "English",
            },
        )
        self.assertEqual(resp.status_code, 302)
        obj = SEOResult.objects.get(user=self.user)
        self.assertEqual(obj.generated_titles, ["How to Edit Shorts Fast"])
        self.assertIn("not verified external", obj.data_source_label)

        self.client.post(reverse("seo_studio:delete", args=[obj.id]))
        self.assertEqual(SEOResult.objects.count(), 0)
