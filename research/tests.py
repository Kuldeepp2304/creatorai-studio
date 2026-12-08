from django.contrib.auth import get_user_model
from django.test import TestCase
from django.urls import reverse

from ai_tools.services.research_service import is_safe_public_url

User = get_user_model()


class ResearchSecurityTests(TestCase):
    def setUp(self):
        self.user = User.objects.create_user(username="resuser", email="r@example.com", password="Password123!")

    def test_ssrf_blocks_private_and_localhost_urls(self):
        for bad_url in [
            "http://127.0.0.1:8000/",
            "http://localhost/admin",
            "ftp://example.com/file",
            "http://192.168.1.1/",
        ]:
            ok, _ = is_safe_public_url(bad_url)
            self.assertFalse(ok, f"Expected SSRF protection to block {bad_url}")

    def test_competitor_view_blocks_localhost_url(self):
        self.client.force_login(self.user)
        resp = self.client.post(
            reverse("research:competitors"),
            {"public_url": "http://127.0.0.1:8000/"},
            follow=True,
        )
        self.assertContains(resp, "blocked for security")
