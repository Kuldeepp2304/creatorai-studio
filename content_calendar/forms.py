from datetime import date, timedelta
from django import forms
from projects.models import ContentProject
from .models import CalendarEntry, ContentCalendar


class ContentCalendarCreateForm(forms.Form):
    title = forms.CharField(
        max_length=180,
        widget=forms.TextInput(attrs={"class": "form-control", "placeholder": "e.g. December Growth Sprint"}),
    )
    plan_type = forms.ChoiceField(
        choices=ContentCalendar.PLAN_CHOICES,
        widget=forms.Select(attrs={"class": "form-select"}),
    )
    start_date = forms.DateField(
        initial=date.today,
        widget=forms.DateInput(attrs={"class": "form-control", "type": "date"}),
    )
    end_date = forms.DateField(
        required=False,
        widget=forms.DateInput(attrs={"class": "form-control", "type": "date"}),
    )
    niche = forms.CharField(
        max_length=150,
        required=False,
        widget=forms.TextInput(attrs={"class": "form-control"}),
    )
    goal = forms.CharField(
        max_length=300,
        required=False,
        label="Campaign Goal (Optional)",
        widget=forms.TextInput(attrs={"class": "form-control", "placeholder": "e.g. Launch 3 Reels per week + 1 YouTube video"}),
    )
    use_ai_fill = forms.BooleanField(
        required=False,
        initial=True,
        label="Auto-fill schedule using Gemini AI",
        widget=forms.CheckboxInput(attrs={"class": "form-check-input"}),
    )
    project = forms.ModelChoiceField(
        queryset=ContentProject.objects.none(),
        required=False,
        empty_label="No specific project",
        widget=forms.Select(attrs={"class": "form-select"}),
    )

    def __init__(self, *args, user=None, **kwargs):
        super().__init__(*args, **kwargs)
        if user is not None:
            self.fields["project"].queryset = ContentProject.objects.filter(user=user)

    def clean(self):
        cleaned = super().clean()
        plan_type = cleaned.get("plan_type")
        start = cleaned.get("start_date") or date.today()
        end = cleaned.get("end_date")
        days_map = {"7_days": 6, "15_days": 14, "30_days": 29}
        if plan_type in days_map:
            cleaned["end_date"] = start + timedelta(days=days_map[plan_type])
        elif not end or end < start:
            cleaned["end_date"] = start + timedelta(days=6)
        return cleaned


class CalendarEntryForm(forms.ModelForm):
    class Meta:
        model = CalendarEntry
        fields = ("entry_date", "topic", "platform", "content_type", "hook", "status", "notes")
        widgets = {
            "entry_date": forms.DateInput(attrs={"class": "form-control", "type": "date"}),
            "topic": forms.TextInput(attrs={"class": "form-control"}),
            "platform": forms.Select(attrs={"class": "form-select"}),
            "content_type": forms.TextInput(attrs={"class": "form-control", "placeholder": "e.g. Short, Long Video, Reel"}),
            "hook": forms.Textarea(attrs={"class": "form-control", "rows": 2}),
            "status": forms.Select(attrs={"class": "form-select"}),
            "notes": forms.Textarea(attrs={"class": "form-control", "rows": 2}),
        }
