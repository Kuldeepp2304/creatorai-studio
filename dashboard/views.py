from django.contrib import messages
from django.contrib.auth.decorators import login_required
from django.shortcuts import redirect, render
from django.utils import timezone
from django.views.decorators.http import require_POST

from captions.models import Caption
from content_calendar.models import CalendarEntry
from content_ideas.models import ContentIdea
from creator_profiles.models import CreatorProfile, Notification
from projects.models import ContentProject
from script_studio.models import VideoScript
from seo_studio.models import SEOResult
from subscriptions.models import PLAN_SPECS, Subscription


def landing_view(request):
    return render(request, "landing/landing.html", {"plans": PLAN_SPECS})


def features_view(request):
    return render(request, "landing/features.html")


def pricing_view(request):
    return render(request, "landing/pricing.html", {"plans": PLAN_SPECS})


DEVELOPER_INFO = {
    "name": "Kuldeep Parmar",
    "role": "AI & Web Developer",
    "badge": "CreatorAI Studio Developer",
    "project_name": "CreatorAI Studio",
    "email": "kuldeepparmar2304@gmail.com",
    "github": "https://github.com/kuldeepp2304",
    "linkedin": "https://www.linkedin.com/in/parmar-kuldeep/",
    "photo_static": "images/kuldeep-parmar.jpg",
}

PROJECT_TECH_STACK = [
    {"name": "HTML5", "category": "Frontend Structure", "icon": "bi-filetype-html", "detail": "Semantic templates & accessible forms"},
    {"name": "CSS3", "category": "Styling & Themes", "icon": "bi-filetype-css", "detail": "Custom design tokens with light & dark mode"},
    {"name": "JavaScript", "category": "Client Interactions", "icon": "bi-filetype-js", "detail": "Clipboard tools, theme switching & UX helpers"},
    {"name": "Bootstrap 5", "category": "Responsive UI", "icon": "bi-bootstrap", "detail": "Mobile-friendly grid, components & Bootstrap Icons"},
    {"name": "Python", "category": "Backend Language", "icon": "bi-filetype-py", "detail": "Modular services, validation & Pydantic schemas"},
    {"name": "Django", "category": "Web Framework", "icon": "bi-layers", "detail": "Auth, ORM, migrations, views, DRF & security"},
    {"name": "MySQL", "category": "Relational Database", "icon": "bi-database", "detail": "Structured utf8mb4 storage for creator workspaces"},
    {"name": "Google Gemini API", "category": "AI Integration", "icon": "bi-stars", "detail": "Official google-genai SDK for structured generation"},
]

IMPLEMENTED_FEATURES = [
    {"title": "AI Idea Generator", "icon": "bi-lightbulb", "desc": "Generates platform-ready video concepts, hooks, storytelling angles, and CTAs."},
    {"title": "AI Script Writer", "icon": "bi-file-earmark-text", "desc": "Creates 12 script formats with scene-by-scene dialogues, camera cues, and BGM."},
    {"title": "AI SEO & Keyword Studio", "icon": "bi-graph-up-arrow", "desc": "Tailored YouTube, Instagram, and Facebook SEO packages with title clarity checks."},
    {"title": "Caption & Hashtag Generator", "icon": "bi-chat-quote", "desc": "Generates multi-style captions, CTAs, emojis, and categorized hashtag sets."},
    {"title": "Multi-Platform Generator", "icon": "bi-layers", "desc": "Turns one topic into native YouTube, Instagram, and Facebook content packs."},
    {"title": "Thumbnail Studio", "icon": "bi-image", "desc": "Plans headlines, color palettes, layouts, and detailed image prompts."},
    {"title": "Content Calendar", "icon": "bi-calendar3", "desc": "Organizes 7/15/30-day and custom publishing schedules with status tracking."},
    {"title": "Trend & Competitor Research", "icon": "bi-binoculars", "desc": "Fetches public feeds safely and highlights content gaps and angles."},
    {"title": "Content Analytics & Assistant", "icon": "bi-bar-chart-line", "desc": "Tracks post metrics with Chart.js and offers a conversational AI Creator Assistant."},
]


def about_view(request):
    return render(
        request,
        "landing/about.html",
        {
            "developer": DEVELOPER_INFO,
            "tech_stack": PROJECT_TECH_STACK,
        },
    )


def developer_view(request):
    return render(
        request,
        "landing/developer.html",
        {
            "developer": DEVELOPER_INFO,
            "tech_stack": PROJECT_TECH_STACK,
            "implemented_features": IMPLEMENTED_FEATURES,
        },
    )


def contact_view(request):
    if request.method == "POST":
        name = (request.POST.get("name") or "").strip()
        email = (request.POST.get("email") or "").strip()
        message_text = (request.POST.get("message") or "").strip()
        if not name or not email or not message_text:
            messages.error(request, "Please fill in your name, email, and message.")
        else:
            messages.success(
                request,
                "Thank you for reaching out! Your message has been received.",
            )
            return redirect("dashboard:contact")
    return render(request, "landing/contact.html")


def privacy_view(request):
    return render(request, "landing/privacy.html")


def terms_view(request):
    return render(request, "landing/terms.html")


@login_required
def dashboard_home_view(request):
    profile, _ = CreatorProfile.objects.get_or_create(user=request.user)
    subscription, _ = Subscription.objects.get_or_create(user=request.user)

    total_ideas = ContentIdea.objects.filter(user=request.user, is_saved=True).count()
    total_scripts = VideoScript.objects.filter(user=request.user).count()
    total_projects = ContentProject.objects.filter(user=request.user).count()
    total_seo = SEOResult.objects.filter(user=request.user).count()
    total_captions = Caption.objects.filter(user=request.user).count()

    recent_ideas = ContentIdea.objects.filter(user=request.user, is_saved=True)[:4]
    recent_scripts = VideoScript.objects.filter(user=request.user)[:4]
    upcoming_entries = CalendarEntry.objects.filter(
        user=request.user,
        entry_date__gte=timezone.localdate(),
    ).order_by("entry_date")[:5]

    return render(
        request,
        "dashboard/home.html",
        {
            "profile": profile,
            "subscription": subscription,
            "total_ideas": total_ideas,
            "total_scripts": total_scripts,
            "total_projects": total_projects,
            "total_seo": total_seo,
            "total_captions": total_captions,
            "recent_ideas": recent_ideas,
            "recent_scripts": recent_scripts,
            "upcoming_entries": upcoming_entries,
        },
    )


@login_required
@require_POST
def mark_notifications_read(request):
    Notification.objects.filter(user=request.user, is_read=False).update(is_read=True)
    return redirect(request.META.get("HTTP_REFERER") or "dashboard:home")
