from django.contrib.auth import get_user_model
from django.test import TestCase
from django.urls import reverse

from .models import ContentProject

User = get_user_model()


class ProjectsOwnershipTests(TestCase):
    def setUp(self):
        self.u1 = User.objects.create_user(username="owner", email="o@example.com", password="Password123!")
        self.u2 = User.objects.create_user(username="intruder", email="i@example.com", password="Password123!")

    def test_project_crud_and_ownership(self):
        self.client.force_login(self.u1)
        resp = self.client.post(
            reverse("projects:index"),
            {
                "title": "YouTube Series",
                "description": "Weekly tutorials",
                "category": "Tech",
                "folder_name": "2026",
                "status": "active",
                "tags_input": "python, django",
            },
        )
        self.assertRedirects(resp, reverse("projects:index"))
        proj = ContentProject.objects.get(user=self.u1)
        self.assertEqual(proj.tags, ["python", "django"])

        # Other user cannot view or delete
        self.client.force_login(self.u2)
        self.assertEqual(self.client.get(reverse("projects:detail", args=[proj.id])).status_code, 404)
        self.assertEqual(self.client.post(reverse("projects:delete", args=[proj.id])).status_code, 404)
