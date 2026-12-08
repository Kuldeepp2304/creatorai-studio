from django.conf import settings
from django.conf.urls.static import static
from django.contrib import admin
from django.urls import include, path

urlpatterns = [
    path("admin/", admin.site.urls),
    path("", include("dashboard.urls")),
    path("accounts/", include("accounts.urls")),
    path("profile/", include("creator_profiles.urls")),
    path("ai/", include("ai_tools.urls")),
    path("ideas/", include("content_ideas.urls")),
    path("scripts/", include("script_studio.urls")),
    path("seo/", include("seo_studio.urls")),
    path("captions/", include("captions.urls")),
    path("thumbnails/", include("thumbnail_studio.urls")),
    path("calendar/", include("content_calendar.urls")),
    path("research/", include("research.urls")),
    path("analytics/", include("analytics.urls")),
    path("projects/", include("projects.urls")),
    path("subscriptions/", include("subscriptions.urls")),
]

if settings.DEBUG:
    urlpatterns += static(settings.MEDIA_URL, document_root=settings.MEDIA_ROOT)
