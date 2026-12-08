from django import forms
from .models import ConnectedSocialAccount, CreatorProfile, SocialPlatform

CONTENT_TYPE_CHOICES = [
    ("Long Videos", "Long Videos (YouTube)"),
    ("Shorts & Reels", "Shorts & Reels (Vertical Short-Form)"),
    ("Posts & Carousels", "Image Posts & Carousels"),
    ("Comedy & Skits", "Comedy & Skits"),
    ("Educational", "Educational & Explainers"),
    ("Tutorials", "Tutorials & How-To"),
    ("Vlogs", "Vlogs & Lifestyle"),
    ("Reviews", "Product / Tech Reviews"),
]


class OnboardingForm(forms.ModelForm):
    """Captures all 8 onboarding questions and supports profile updates."""

    platforms = forms.ModelMultipleChoiceField(
        queryset=SocialPlatform.objects.filter(is_active=True),
        widget=forms.CheckboxSelectMultiple,
        required=True,
        label="2. Which platforms do you use?",
    )
    content_types = forms.MultipleChoiceField(
        choices=CONTENT_TYPE_CHOICES,
        widget=forms.CheckboxSelectMultiple,
        required=False,
        label="5. What type of content do you create?",
    )

    class Meta:
        model = CreatorProfile
        fields = (
            "niche",
            "platforms",
            "primary_language",
            "target_audience",
            "content_types",
            "preferred_duration",
            "content_style",
            "experience_level",
            "country",
            "bio",
        )
        labels = {
            "niche": "1. What is your creator niche?",
            "primary_language": "3. What language do you create content in?",
            "target_audience": "4. Who is your target audience?",
            "preferred_duration": "6. What is your preferred video duration?",
            "content_style": "7. What is your content style?",
            "experience_level": "8. What is your experience level?",
            "country": "Country / Region (Optional)",
            "bio": "Channel / Creator Bio (Optional)",
        }
        widgets = {
            "niche": forms.TextInput(attrs={"class": "form-control", "placeholder": "e.g. Tech Reviews, Student Comedy, Personal Finance, Cooking"}),
            "primary_language": forms.TextInput(attrs={"class": "form-control", "placeholder": "e.g. English, Hindi, Spanish"}),
            "target_audience": forms.TextInput(attrs={"class": "form-control", "placeholder": "e.g. College students, beginner freelancers, busy parents"}),
            "preferred_duration": forms.Select(attrs={"class": "form-select"}),
            "content_style": forms.Select(attrs={"class": "form-select"}),
            "experience_level": forms.Select(attrs={"class": "form-select"}),
            "country": forms.TextInput(attrs={"class": "form-control", "placeholder": "e.g. India, United States, Global"}),
            "bio": forms.Textarea(attrs={"class": "form-control", "rows": 3, "placeholder": "Tell AI about your channel voice and mission..."}),
        }

    def __init__(self, *args, **kwargs):
        super().__init__(*args, **kwargs)
        self.fields["platforms"].queryset = SocialPlatform.objects.filter(is_active=True)
        if self.instance and self.instance.pk and self.instance.content_types:
            self.initial["content_types"] = self.instance.content_types

    def save(self, commit=True):
        instance = super().save(commit=False)
        instance.content_types = self.cleaned_data.get("content_types", [])
        if commit:
            instance.save()
            self.save_m2m()
        return instance


class ConnectedSocialAccountForm(forms.ModelForm):
    class Meta:
        model = ConnectedSocialAccount
        fields = ("platform", "handle_or_name", "public_url")
        widgets = {
            "platform": forms.Select(attrs={"class": "form-select"}),
            "handle_or_name": forms.TextInput(attrs={"class": "form-control", "placeholder": "@yourchannel"}),
            "public_url": forms.URLInput(attrs={"class": "form-control", "placeholder": "https://youtube.com/@yourchannel"}),
        }
