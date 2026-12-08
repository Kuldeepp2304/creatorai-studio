from datetime import date
from django import forms
from .models import AnalyticsRecord


class AnalyticsRecordForm(forms.ModelForm):
    class Meta:
        model = AnalyticsRecord
        fields = (
            "content_title",
            "platform",
            "published_date",
            "views",
            "likes",
            "comments",
            "shares",
            "reach",
            "saves",
            "notes",
        )
        widgets = {
            "content_title": forms.TextInput(attrs={"class": "form-control", "placeholder": "e.g. 5 Mistakes Every Beginner Makes"}),
            "platform": forms.Select(attrs={"class": "form-select"}),
            "published_date": forms.DateInput(attrs={"class": "form-control", "type": "date"}),
            "views": forms.NumberInput(attrs={"class": "form-control", "min": 0}),
            "likes": forms.NumberInput(attrs={"class": "form-control", "min": 0}),
            "comments": forms.NumberInput(attrs={"class": "form-control", "min": 0}),
            "shares": forms.NumberInput(attrs={"class": "form-control", "min": 0}),
            "reach": forms.NumberInput(attrs={"class": "form-control", "min": 0}),
            "saves": forms.NumberInput(attrs={"class": "form-control", "min": 0}),
            "notes": forms.Textarea(attrs={"class": "form-control", "rows": 2}),
        }

    def __init__(self, *args, **kwargs):
        super().__init__(*args, **kwargs)
        self.fields["published_date"].initial = date.today
