from datetime import date
from django.contrib.auth import get_user_model
from django.test import TestCase
from django.urls import reverse

from .models import AnalyticsRecord

User = get_user_model()


class AnalyticsTests(TestCase):
    def setUp(self):
        self.user = User.objects.create_user(username="metricuser", email="m@example.com", password="Password123!")

    def test_engagement_rate_by_reach_only_calculated_when_valid(self):
        rec_valid = AnalyticsRecord.objects.create(
            user=self.user,
            content_title="Test Video",
            platform="youtube",
            published_date=date(2026, 12, 1),
            likes=50,
            comments=10,
            shares=40,
            reach=1000,
        )
        self.assertEqual(rec_valid.engagement_rate_by_reach, 10.0)

        rec_no_reach = AnalyticsRecord.objects.create(
            user=self.user,
            content_title="No Reach Video",
            platform="instagram",
            published_date=date(2026, 12, 1),
            likes=50,
            reach=None,
        )
        self.assertIsNone(rec_no_reach.engagement_rate_by_reach)

    def test_manual_record_creation_via_view(self):
        self.client.force_login(self.user)
        resp = self.client.post(
            reverse("analytics:index"),
            {
                "action": "add_record",
                "content_title": "Reel #1",
                "platform": "instagram",
                "published_date": "2026-12-01",
                "views": 1200,
                "likes": 120,
                "comments": 15,
                "shares": 15,
                "reach": 1000,
            },
        )
        self.assertRedirects(resp, reverse("analytics:index"))
        rec = AnalyticsRecord.objects.get(user=self.user)
        self.assertEqual(rec.data_source, "manual")
        self.assertEqual(rec.engagement_rate_by_reach, 15.0)
