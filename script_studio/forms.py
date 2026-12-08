from django import forms
from projects.models import ContentProject
from .models import VideoScript


class ScriptWriterForm(forms.Form):
    topic = forms.CharField(
        max_length=255,
        widget=forms.TextInput(attrs={"class": "form-control", "placeholder": "e.g. Hostel midnight Maggi drama"}),
    )
    niche = forms.CharField(
        max_length=150,
        required=False,
        widget=forms.TextInput(attrs={"class": "form-control", "placeholder": "e.g. Student Comedy"}),
    )
    platform = forms.ChoiceField(
        choices=VideoScript.PLATFORM_CHOICES,
        widget=forms.Select(attrs={"class": "form-select"}),
    )
    script_format = forms.ChoiceField(
        choices=VideoScript.FORMAT_CHOICES,
        widget=forms.Select(attrs={"class": "form-select"}),
    )
    language = forms.CharField(
        max_length=80,
        initial="English",
        widget=forms.TextInput(attrs={"class": "form-control"}),
    )
    duration = forms.CharField(
        max_length=60,
        initial="60 seconds",
        widget=forms.TextInput(attrs={"class": "form-control", "placeholder": "e.g. 45 seconds or 8 minutes"}),
    )
    num_characters = forms.IntegerField(
        min_value=1,
        max_value=10,
        initial=1,
        widget=forms.NumberInput(attrs={"class": "form-control", "min": 1, "max": 10}),
    )
    target_audience = forms.CharField(
        max_length=255,
        required=False,
        widget=forms.TextInput(attrs={"class": "form-control"}),
    )
    tone = forms.CharField(
        max_length=80,
        initial="Engaging",
        widget=forms.TextInput(attrs={"class": "form-control", "placeholder": "e.g. Witty, Clear, Inspirational"}),
    )
    script_style = forms.CharField(
        max_length=80,
        initial="Conversational",
        widget=forms.TextInput(attrs={"class": "form-control", "placeholder": "e.g. Fast-paced dialogue, Step-by-step"}),
    )
    important_points = forms.CharField(
        required=False,
        widget=forms.Textarea(attrs={"class": "form-control", "rows": 2, "placeholder": "Key points or jokes to include..."}),
    )
    things_to_avoid = forms.CharField(
        required=False,
        widget=forms.Textarea(attrs={"class": "form-control", "rows": 2, "placeholder": "Topics, words, or clichés to avoid..."}),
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


class VideoScriptEditForm(forms.ModelForm):
    class Meta:
        model = VideoScript
        fields = ("project", "title", "opening_hook", "full_script", "dialogues", "ending", "cta")
        widgets = {
            "project": forms.Select(attrs={"class": "form-select"}),
            "title": forms.TextInput(attrs={"class": "form-control"}),
            "opening_hook": forms.Textarea(attrs={"class": "form-control", "rows": 2}),
            "full_script": forms.Textarea(attrs={"class": "form-control", "rows": 10}),
            "dialogues": forms.Textarea(attrs={"class": "form-control", "rows": 5}),
            "ending": forms.Textarea(attrs={"class": "form-control", "rows": 2}),
            "cta": forms.TextInput(attrs={"class": "form-control"}),
        }

    def __init__(self, *args, user=None, **kwargs):
        super().__init__(*args, **kwargs)
        if user is not None:
            self.fields["project"].queryset = ContentProject.objects.filter(user=user)
