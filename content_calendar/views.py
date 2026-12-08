from datetime import timedelta
from django.contrib import messages
from django.contrib.auth.decorators import login_required
from django.db import transaction
from django.shortcuts import get_object_or_404, redirect, render
from django.views.decorators.http import require_POST
from django_ratelimit.decorators import ratelimit

from ai_tools.services.calendar_service import generate_calendar_plan
from ai_tools.services.gemini_client import AIConfigurationError, AIGenerationError, AIQuotaExceededError
from creator_profiles.models import CreatorProfile

from .forms import CalendarEntryForm, ContentCalendarCreateForm
from .models import CalendarEntry, ContentCalendar


@login_required
@ratelimit(key="user", rate="15/m", method="POST", block=True)
def calendar_index_view(request):
    profile, _ = CreatorProfile.objects.get_or_create(user=request.user)
    initial = {"niche": profile.niche}

    if request.method == "POST":
        form = ContentCalendarCreateForm(request.POST, user=request.user)
        if form.is_valid():
            cd = form.cleaned_data
            start = cd["start_date"]
            end = cd["end_date"]
            total_days = max(1, min((end - start).days + 1, 30))
            platforms = [p.slug for p in profile.platforms.all()] or ["youtube", "instagram", "facebook"]

            ai_entries = []
            if cd.get("use_ai_fill"):
                try:
                    ai_plan = generate_calendar_plan(
                        user=request.user,
                        niche=cd["niche"] or profile.niche or "Content Creation",
                        total_days=total_days,
                        platforms=platforms,
                        goal=cd.get("goal", ""),
                    )
                    ai_entries = ai_plan.entries
                except (AIConfigurationError, AIQuotaExceededError, AIGenerationError) as exc:
                    messages.warning(request, f"Created empty calendar because AI auto-fill could not run: {exc}")

            with transaction.atomic():
                cal = ContentCalendar.objects.create(
                    user=request.user,
                    project=cd.get("project"),
                    title=cd["title"],
                    plan_type=cd["plan_type"],
                    start_date=start,
                    end_date=end,
                    niche=cd["niche"],
                    notes=cd.get("goal", ""),
                )
                for item in ai_entries:
                    offset = max(0, min(item.day_offset, total_days - 1))
                    plat = item.platform.lower().strip()
                    if plat not in ("youtube", "instagram", "facebook"):
                        plat = "youtube"
                    CalendarEntry.objects.create(
                        calendar=cal,
                        user=request.user,
                        entry_date=start + timedelta(days=offset),
                        topic=item.topic[:255],
                        platform=plat,
                        content_type=item.content_type[:80],
                        hook=item.hook,
                        status="planned",
                        notes=item.notes,
                    )

            messages.success(request, f"Content Calendar '{cal.title}' created!")
            return redirect("content_calendar:detail", pk=cal.pk)
    else:
        form = ContentCalendarCreateForm(initial=initial, user=request.user)

    calendars = ContentCalendar.objects.filter(user=request.user).prefetch_related("entries")
    return render(request, "content_calendar/index.html", {"form": form, "calendars": calendars})


@login_required
def calendar_detail_view(request, pk):
    calendar_obj = get_object_or_404(ContentCalendar, pk=pk, user=request.user)
    if request.method == "POST":
        action = request.POST.get("action")
        if action == "add_entry":
            entry_form = CalendarEntryForm(request.POST)
            if entry_form.is_valid():
                entry = entry_form.save(commit=False)
                entry.calendar = calendar_obj
                entry.user = request.user
                entry.save()
                messages.success(request, "Calendar entry added.")
                return redirect("content_calendar:detail", pk=calendar_obj.pk)
        elif action == "update_status":
            entry = get_object_or_404(CalendarEntry, pk=request.POST.get("entry_id"), calendar=calendar_obj, user=request.user)
            new_status = request.POST.get("status")
            new_date = request.POST.get("entry_date")
            if new_status in dict(CalendarEntry.STATUS_CHOICES):
                entry.status = new_status
            if new_date:
                entry.entry_date = new_date
            entry.save()
            messages.success(request, "Entry updated.")
            return redirect("content_calendar:detail", pk=calendar_obj.pk)
    else:
        entry_form = CalendarEntryForm(initial={"entry_date": calendar_obj.start_date})

    entries = calendar_obj.entries.all().order_by("entry_date", "created_at")
    return render(
        request,
        "content_calendar/detail.html",
        {
            "calendar_obj": calendar_obj,
            "entries": entries,
            "entry_form": entry_form,
            "status_choices": CalendarEntry.STATUS_CHOICES,
        },
    )


@login_required
def edit_entry_view(request, pk):
    entry = get_object_or_404(CalendarEntry, pk=pk, user=request.user)
    if request.method == "POST":
        form = CalendarEntryForm(request.POST, instance=entry)
        if form.is_valid():
            form.save()
            messages.success(request, "Calendar entry updated.")
            return redirect("content_calendar:detail", pk=entry.calendar_id)
    else:
        form = CalendarEntryForm(instance=entry)
    return render(request, "content_calendar/edit_entry.html", {"form": form, "entry": entry})


@login_required
@require_POST
def delete_entry_view(request, pk):
    entry = get_object_or_404(CalendarEntry, pk=pk, user=request.user)
    cal_id = entry.calendar_id
    entry.delete()
    messages.info(request, "Entry deleted.")
    return redirect("content_calendar:detail", pk=cal_id)


@login_required
@require_POST
def delete_calendar_view(request, pk):
    cal = get_object_or_404(ContentCalendar, pk=pk, user=request.user)
    cal.delete()
    messages.info(request, "Calendar deleted.")
    return redirect("content_calendar:index")
