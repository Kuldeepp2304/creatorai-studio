from django import forms
from projects.models import ContentProject
from .models import ThumbnailProject


class ThumbnailStudioForm(forms.Form):
    topic = forms.CharField(
        max_length=255,
        widget=forms.TextInput(attrs={"class": "form-control", "placeholder": "e.g. I tried coding for 24 hours straight"}),
    )
    platform = forms.ChoiceField(
        choices=ThumbnailProject.PLATFORM_CHOICES,
        widget=forms.Select(attrs={"class": "form-select"}),
    )
    style = forms.CharField(
        max_length=80,
        initial="High-Contrast Bold",
        widget=forms.TextInput(attrs={"class": "form-control", "placeholder": "e.g. Minimal, High-Contrast Bold, Reaction Face"}),
    )
    target_audience = forms.CharField(
        max_length=255,
        required=False,
        widget=forms.TextInput(attrs={"class": "form-control"}),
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
