from django import forms
from projects.models import ContentProject
from .models import Caption, HashtagCollection


class CaptionGeneratorForm(forms.Form):
    topic = forms.CharField(
        max_length=255,
        widget=forms.TextInput(attrs={"class": "form-control", "placeholder": "e.g. Morning productivity routine for students"}),
    )
    platform = forms.ChoiceField(
        choices=Caption.PLATFORM_CHOICES,
        widget=forms.Select(attrs={"class": "form-select"}),
    )
    style = forms.ChoiceField(
        choices=Caption.STYLE_CHOICES,
        widget=forms.Select(attrs={"class": "form-select"}),
    )
    caption_length = forms.ChoiceField(
        choices=Caption.LENGTH_CHOICES,
        widget=forms.Select(attrs={"class": "form-select"}),
    )
    tone = forms.CharField(
        max_length=80,
        initial="Relatable",
        widget=forms.TextInput(attrs={"class": "form-control"}),
    )
    language = forms.CharField(
        max_length=80,
        initial="English",
        widget=forms.TextInput(attrs={"class": "form-control"}),
    )
    target_audience = forms.CharField(
        max_length=255,
        required=False,
        widget=forms.TextInput(attrs={"class": "form-control"}),
    )
    cta_input = forms.CharField(
        max_length=255,
        required=False,
        label="CTA Preference (Optional)",
        widget=forms.TextInput(attrs={"class": "form-control", "placeholder": "e.g. Comment your favorite tip below"}),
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


class CaptionEditForm(forms.ModelForm):
    class Meta:
        model = Caption
        fields = ("project", "selected_caption")
        widgets = {
            "project": forms.Select(attrs={"class": "form-select"}),
            "selected_caption": forms.Textarea(attrs={"class": "form-control", "rows": 4}),
        }

    def __init__(self, *args, user=None, **kwargs):
        super().__init__(*args, **kwargs)
        if user is not None:
            self.fields["project"].queryset = ContentProject.objects.filter(user=user)


class HashtagGeneratorForm(forms.Form):
    topic = forms.CharField(
        max_length=255,
        widget=forms.TextInput(attrs={"class": "form-control", "placeholder": "e.g. Homemade protein smoothie"}),
    )
    platform = forms.ChoiceField(
        choices=HashtagCollection.PLATFORM_CHOICES,
        widget=forms.Select(attrs={"class": "form-select"}),
    )
    niche = forms.CharField(
        max_length=150,
        required=False,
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
