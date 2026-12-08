from django import forms
from .models import ContentProject


class ContentProjectForm(forms.ModelForm):
    tags_input = forms.CharField(
        required=False,
        label="Tags (comma-separated)",
        widget=forms.TextInput(attrs={"class": "form-control", "placeholder": "e.g. youtube, comedy, series"}),
    )

    class Meta:
        model = ContentProject
        fields = ("title", "description", "category", "folder_name", "status", "is_pinned")
        widgets = {
            "title": forms.TextInput(attrs={"class": "form-control", "placeholder": "e.g. College Comedy Series"}),
            "description": forms.Textarea(attrs={"class": "form-control", "rows": 2}),
            "category": forms.TextInput(attrs={"class": "form-control"}),
            "folder_name": forms.TextInput(attrs={"class": "form-control"}),
            "status": forms.Select(attrs={"class": "form-select"}),
            "is_pinned": forms.CheckboxInput(attrs={"class": "form-check-input"}),
        }

    def __init__(self, *args, **kwargs):
        super().__init__(*args, **kwargs)
        if self.instance and self.instance.pk and self.instance.tags:
            self.initial["tags_input"] = ", ".join(self.instance.tags)

    def save(self, commit=True):
        obj = super().save(commit=False)
        raw_tags = self.cleaned_data.get("tags_input", "")
        obj.tags = [t.strip() for t in raw_tags.split(",") if t.strip()]
        if commit:
            obj.save()
        return obj
