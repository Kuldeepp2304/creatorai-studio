from django import forms
from projects.models import ContentProject
from .models import KeywordResearch, SEOResult


class SEOStudioForm(forms.Form):
    platform = forms.ChoiceField(
        choices=SEOResult.PLATFORM_CHOICES,
        widget=forms.Select(attrs={"class": "form-select"}),
    )
    topic = forms.CharField(
        max_length=255,
        widget=forms.TextInput(attrs={"class": "form-control", "placeholder": "e.g. How to edit YouTube Shorts on mobile"}),
    )
    draft_title = forms.CharField(
        max_length=200,
        required=False,
        label="Draft Title to Analyze (Optional)",
        widget=forms.TextInput(attrs={"class": "form-control", "placeholder": "Paste your current title for clarity & search intent check"}),
    )
    target_audience = forms.CharField(
        max_length=255,
        required=False,
        widget=forms.TextInput(attrs={"class": "form-control", "placeholder": "e.g. Beginner mobile creators"}),
    )
    language = forms.CharField(
        max_length=80,
        initial="English",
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


class KeywordResearchForm(forms.Form):
    seed_topic = forms.CharField(
        max_length=255,
        widget=forms.TextInput(attrs={"class": "form-control", "placeholder": "e.g. Python tutorials for beginners"}),
    )
    platform = forms.ChoiceField(
        choices=KeywordResearch.PLATFORM_CHOICES,
        widget=forms.Select(attrs={"class": "form-select"}),
    )
    country = forms.CharField(
        max_length=80,
        initial="Global",
        widget=forms.TextInput(attrs={"class": "form-control"}),
    )
    language = forms.CharField(
        max_length=80,
        initial="English",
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
