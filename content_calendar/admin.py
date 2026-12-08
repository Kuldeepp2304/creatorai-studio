from django.contrib import admin
from .models import ContentCalendar, CalendarEntry


@admin.register(ContentCalendar)
class ContentCalendarAdmin(admin.ModelAdmin):
    list_display = ("title", "user", "plan_type", "start_date", "end_date")
    list_filter = ("plan_type",)


@admin.register(CalendarEntry)
class CalendarEntryAdmin(admin.ModelAdmin):
    list_display = ("entry_date", "topic", "user", "platform", "status")
    list_filter = ("platform", "status")
