from django import forms


class TrendResearchForm(forms.Form):
    PLATFORM_CHOICES = [
        ("youtube", "YouTube"),
        ("instagram", "Instagram"),
        ("facebook", "Facebook"),
    ]
    DATE_RANGE_CHOICES = [
        ("last_7_days", "Last 7 days"),
        ("last_30_days", "Last 30 days"),
        ("seasonal", "Upcoming seasonal"),
    ]

    niche = forms.CharField(
        max_length=150,
        widget=forms.TextInput(attrs={"class": "form-control", "placeholder": "e.g. AI Tools, Personal Finance, Comedy"}),
    )
    platform = forms.ChoiceField(choices=PLATFORM_CHOICES, widget=forms.Select(attrs={"class": "form-select"}))
    country = forms.CharField(
        max_length=60,
        initial="US",
        help_text="2-letter country code (e.g. US, IN, GB)",
        widget=forms.TextInput(attrs={"class": "form-control"}),
    )
    language = forms.CharField(
        max_length=60,
        initial="English",
        widget=forms.TextInput(attrs={"class": "form-control"}),
    )
    date_range = forms.ChoiceField(choices=DATE_RANGE_CHOICES, widget=forms.Select(attrs={"class": "form-select"}))


class CompetitorResearchForm(forms.Form):
    public_url = forms.URLField(
        max_length=500,
        label="Public Creator or Channel URL",
        widget=forms.URLInput(attrs={"class": "form-control", "placeholder": "https://www.youtube.com/@ChannelName"}),
    )
