from datetime import date
from django.contrib.auth import get_user_model
from django.test import TestCase
from django.urls import reverse

from .models import CalendarEntry, ContentCalendar

User = get_user_model()


class ContentCalendarTests(TestCase):
    def setUp(self):
        self.user = User.objects.create_user(username="planner", email="p@example.com", password="Password123!")

    def test_calendar_crud_and_status_updates(self):
        self.client.force_login(self.user)
        resp = self.client.post(
            reverse("content_calendar:index"),
            {
                "title": "7-Day Launch",
                "plan_type": "7_days",
                "start_date": "2026-12-01",
                "niche": "Education",
                "use_ai_fill": False,
            },
        )
        cal = ContentCalendar.objects.get(user=self.user)
        self.assertRedirects(resp, reverse("content_calendar:detail", args=[cal.id]))

        add_resp = self.client.post(
            reverse("content_calendar:detail", args=[cal.id]),
            {
                "action": "add_entry",
                "entry_date": "2026-12-02",
                "topic": "Day 1 Hook Test",
                "platform": "instagram",
                "content_type": "Reel",
                "hook": "Watch this first",
                "status": "idea",
                "notes": "Shoot near window",
            },
        )
        self.assertRedirects(add_resp, reverse("content_calendar:detail", args=[cal.id]))
        entry = CalendarEntry.objects.get(calendar=cal)

        self.client.post(
            reverse("content_calendar:detail", args=[cal.id]),
            {
                "action": "update_status",
                "entry_id": entry.id,
                "status": "ready",
                "entry_date": "2026-12-03",
            },
        )
        entry.refresh_from_db()
        self.assertEqual(entry.status, "ready")
        self.assertEqual(entry.entry_date, date(2026, 12, 3))

        self.client.post(reverse("content_calendar:delete_entry", args=[entry.id]))
        self.assertEqual(CalendarEntry.objects.count(), 0)
