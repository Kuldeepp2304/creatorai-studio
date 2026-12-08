from django import forms
from projects.models import ContentProject
from .models import ContentIdea


class IdeaGeneratorForm(forms.Form):
    topic = forms.CharField(
        max_length=255,
        widget=forms.TextInput(attrs={"class": "form-control", "placeholder": "e.g. Budget smartphone buying mistakes"}),
    )
    niche = forms.CharField(
        max_length=150,
        required=False,
        widget=forms.TextInput(attrs={"class": "form-control", "placeholder": "e.g. Tech Reviews"}),
    )
    platform = forms.ChoiceField(
        choices=ContentIdea.PLATFORM_CHOICES,
        widget=forms.Select(attrs={"class": "form-select"}),
    )
    target_audience = forms.CharField(
        max_length=255,
        required=False,
        widget=forms.TextInput(attrs={"class": "form-control", "placeholder": "e.g. College students & first-time buyers"}),
    )
    language = forms.CharField(
        max_length=80,
        initial="English",
        widget=forms.TextInput(attrs={"class": "form-control"}),
    )
    content_style = forms.CharField(
        max_length=80,
        initial="Engaging",
        widget=forms.TextInput(attrs={"class": "form-control", "placeholder": "e.g. Comedy, Educational, Storytelling"}),
    )
    video_duration = forms.CharField(
        max_length=80,
        initial="60 seconds",
        widget=forms.TextInput(attrs={"class": "form-control", "placeholder": "e.g. 45 seconds or 8-10 minutes"}),
    )
    num_ideas = forms.IntegerField(
        min_value=1,
        max_value=10,
        initial=5,
        widget=forms.NumberInput(attrs={"class": "form-control", "min": 1, "max": 10}),
    )
    difficulty_level = forms.ChoiceField(
        choices=ContentIdea.DIFFICULTY_CHOICES,
        widget=forms.Select(attrs={"class": "form-select"}),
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


class ContentIdeaEditForm(forms.ModelForm):
    class Meta:
        model = ContentIdea
        fields = (
            "project",
            "title",
            "idea_description",
            "content_concept",
            "opening_hook",
            "storytelling_direction",
            "thumbnail_idea",
            "cta",
            "is_saved",
        )
        widgets = {
            "project": forms.Select(attrs={"class": "form-select"}),
            "title": forms.TextInput(attrs={"class": "form-control"}),
            "idea_description": forms.Textarea(attrs={"class": "form-control", "rows": 3}),
            "content_concept": forms.Textarea(attrs={"class": "form-control", "rows": 3}),
            "opening_hook": forms.Textarea(attrs={"class": "form-control", "rows": 2}),
            "storytelling_direction": forms.Textarea(attrs={"class": "form-control", "rows": 3}),
            "thumbnail_idea": forms.Textarea(attrs={"class": "form-control", "rows": 2}),
            "cta": forms.TextInput(attrs={"class": "form-control"}),
            "is_saved": forms.CheckboxInput(attrs={"class": "form-check-input"}),
        }

    def __init__(self, *args, user=None, **kwargs):
        super().__init__(*args, **kwargs)
        if user is not None:
            self.fields["project"].queryset = ContentProject.objects.filter(user=user)
