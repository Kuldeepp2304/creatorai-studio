from django import forms
from projects.models import ContentProject

PLATFORM_CHOICES = [
    ("youtube", "YouTube"),
    ("instagram", "Instagram"),
    ("facebook", "Facebook"),
]


class MultiPlatformForm(forms.Form):
    topic = forms.CharField(
        max_length=255,
        widget=forms.TextInput(attrs={"class": "form-control", "placeholder": "e.g. Funny situations every PG student experiences"}),
    )
    niche = forms.CharField(
        max_length=150,
        required=False,
        widget=forms.TextInput(attrs={"class": "form-control", "placeholder": "e.g. Student Comedy"}),
    )
    language = forms.CharField(
        max_length=80,
        initial="English",
        widget=forms.TextInput(attrs={"class": "form-control"}),
    )
    target_audience = forms.CharField(
        max_length=255,
        required=False,
        widget=forms.TextInput(attrs={"class": "form-control", "placeholder": "e.g. Hostel & PG students"}),
    )
    platforms = forms.MultipleChoiceField(
        choices=PLATFORM_CHOICES,
        initial=["youtube", "instagram", "facebook"],
        widget=forms.CheckboxSelectMultiple,
        required=True,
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
