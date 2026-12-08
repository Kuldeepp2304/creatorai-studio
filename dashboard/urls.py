from django.urls import path
from . import views

app_name = "dashboard"

urlpatterns = [
    path("", views.landing_view, name="landing"),
    path("features/", views.features_view, name="features"),
    path("pricing/", views.pricing_view, name="pricing"),
    path("about/", views.about_view, name="about"),
    path("developer/", views.developer_view, name="developer"),
    path("contact/", views.contact_view, name="contact"),
    path("privacy-policy/", views.privacy_view, name="privacy"),
    path("terms/", views.terms_view, name="terms"),
    path("dashboard/", views.dashboard_home_view, name="home"),
    path("notifications/mark-read/", views.mark_notifications_read, name="mark_notifications_read"),
]
