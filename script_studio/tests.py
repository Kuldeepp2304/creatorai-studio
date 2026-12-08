from unittest.mock import patch
from django.contrib.auth import get_user_model
from django.test import TestCase
from django.urls import reverse

from ai_tools.services.schemas import SceneItem, VideoScriptResponse
from .models import VideoScript

User = get_user_model()


class ScriptStudioTests(TestCase):
    def setUp(self):
        self.user = User.objects.create_user(username="writer", email="w@example.com", password="Password123!")

    @patch("script_studio.views.generate_video_script")
    def test_script_generation_and_edit(self, mock_script):
        mock_script.return_value = VideoScriptResponse(
            title="Hostel Chai Disaster",
            opening_hook="Never boil milk on an iron!",
            full_script="Scene 1: Roommates panic...",
            scene_breakdown=[
                SceneItem(
                    scene_number=1,
                    time_range="0:00-0:15",
                    setting="Hostel Room",
                    dialogue_or_voiceover="Bro, where is the kettle?",
                    facial_expression="Wide-eyed panic",
                    camera_direction="Quick zoom in",
                    visual_suggestion="Show steam rising",
                    bgm_cue="Playful plucked strings",
                )
            ],
            dialogues="Hostel mates banter",
            character_personalities="Rohan: optimistic; Kabir: skeptical",
            facial_expressions="Expressive comedy timing",
            camera_directions="Handheld close-ups",
            visual_suggestions="Warm hostel lighting",
            bgm_suggestions="Light comedic pizzicato",
            ending="Warden walks in",
            cta="Subscribe for Episode 2!",
        )
        self.client.force_login(self.user)
        resp = self.client.post(
            reverse("script_studio:index"),
            {
                "topic": "Hostel chai disaster",
                "niche": "Comedy",
                "platform": "instagram",
                "script_format": "comedy",
                "language": "English",
                "duration": "45 seconds",
                "num_characters": 2,
                "target_audience": "Students",
                "tone": "Funny",
                "script_style": "Situational",
            },
        )
        script = VideoScript.objects.get(user=self.user)
        self.assertRedirects(resp, reverse("script_studio:detail", args=[script.id]))
        self.assertEqual(len(script.scene_breakdown), 1)
