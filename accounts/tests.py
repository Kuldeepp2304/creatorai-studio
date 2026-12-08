from django.contrib.auth import get_user_model
from django.db import connection
from django.test import TestCase
from django.urls import reverse

from creator_profiles.models import CreatorProfile, SocialPlatform
from subscriptions.models import Subscription

User = get_user_model()


class AuthenticationAndOnboardingTests(TestCase):
    def test_database_connection_works(self):
        with connection.cursor() as cursor:
            cursor.execute("SELECT 1")
            row = cursor.fetchone()
        self.assertEqual(row[0], 1)

    def test_tidb_mysql_compat_version_check(self):
        from types import SimpleNamespace
        from config.db_mysql_compat.base import DatabaseFeatures

        fake_tidb = SimpleNamespace(mysql_is_mariadb=False, mysql_server_info="8.0.11-TiDB-v8.1.0", settings_dict={"OPTIONS": {}})
        self.assertEqual(DatabaseFeatures(fake_tidb).minimum_database_version, (8, 0, 11))

        fake_mysql = SimpleNamespace(mysql_is_mariadb=False, mysql_server_info="8.4.9", settings_dict={"OPTIONS": {}})
        self.assertEqual(DatabaseFeatures(fake_mysql).minimum_database_version, (8, 4))

    def test_public_pages_load(self):
        for name in [
            "dashboard:landing",
            "dashboard:features",
            "dashboard:pricing",
            "dashboard:about",
            "dashboard:developer",
            "dashboard:contact",
            "dashboard:privacy",
            "dashboard:terms",
        ]:
            resp = self.client.get(reverse(name))
            self.assertEqual(resp.status_code, 200, f"Failed on {name}")

    def test_developer_profile_content_and_links(self):
        resp = self.client.get(reverse("dashboard:developer"))
        self.assertEqual(resp.status_code, 200)
        self.assertContains(resp, "Kuldeep Parmar")
        self.assertContains(resp, "AI &amp; Web Developer")
        self.assertContains(resp, "kuldeep-parmar.jpg")
        self.assertContains(resp, "mailto:kuldeepparmar2304@gmail.com")
        self.assertContains(resp, "https://github.com/kuldeepp2304")
        self.assertContains(resp, "https://www.linkedin.com/in/parmar-kuldeep/")
        self.assertContains(resp, "Designed &amp; Developed by")

        about_resp = self.client.get(reverse("dashboard:about"))
        self.assertContains(about_resp, "Meet the Developer")
        self.assertContains(about_resp, reverse("dashboard:developer"))

    def test_protected_pages_redirect_anonymous_users(self):
        protected_urls = [
            reverse("dashboard:home"),
            reverse("content_ideas:index"),
            reverse("script_studio:index"),
            reverse("seo_studio:index"),
            reverse("seo_studio:keywords"),
            reverse("captions:index"),
            reverse("captions:hashtags"),
            reverse("ai_tools:multiplatform"),
            reverse("ai_tools:assistant"),
            reverse("thumbnail_studio:index"),
            reverse("content_calendar:index"),
            reverse("research:trends"),
            reverse("research:competitors"),
            reverse("analytics:index"),
            reverse("projects:index"),
            reverse("projects:saved_content"),
            reverse("creator_profiles:profile"),
            reverse("accounts:settings"),
            reverse("subscriptions:index"),
        ]
        for url in protected_urls:
            resp = self.client.get(url)
            self.assertEqual(resp.status_code, 302, f"Expected redirect for {url}")
            self.assertIn("/accounts/login/", resp.url)

    def test_register_onboarding_login_logout(self):
        resp = self.client.post(
            reverse("accounts:register"),
            {
                "full_name": "Alex Creator",
                "username": "alexcreator",
                "email": "alex@example.com",
                "password1": "StrongPass123!",
                "password2": "StrongPass123!",
            },
        )
        self.assertRedirects(resp, reverse("accounts:onboarding"))
        user = User.objects.get(username="alexcreator")
        self.assertTrue(CreatorProfile.objects.filter(user=user).exists())
        self.assertTrue(Subscription.objects.filter(user=user, plan="free").exists())

        yt = SocialPlatform.objects.get(slug="youtube")
        ig = SocialPlatform.objects.get(slug="instagram")

        onboard_resp = self.client.post(
            reverse("accounts:onboarding"),
            {
                "niche": "Tech & Gadgets",
                "platforms": [yt.id, ig.id],
                "primary_language": "English",
                "target_audience": "College students",
                "content_types": ["Shorts & Reels", "Reviews"],
                "preferred_duration": "1_5_min",
                "content_style": "educational",
                "experience_level": "beginner",
                "country": "India",
                "bio": "Helpful tech tips",
            },
        )
        self.assertRedirects(onboard_resp, reverse("dashboard:home"))
        user.refresh_from_db()
        self.assertTrue(user.is_onboarded)
        self.assertEqual(user.creator_profile.platforms.count(), 2)

        # Logout
        logout_resp = self.client.post(reverse("accounts:logout"))
        self.assertEqual(logout_resp.status_code, 302)
        self.assertEqual(self.client.get(reverse("dashboard:home")).status_code, 302)

        # Login again
        login_resp = self.client.post(
            reverse("accounts:login"),
            {"username": "alexcreator", "password": "StrongPass123!"},
        )
        self.assertRedirects(login_resp, reverse("dashboard:home"))
