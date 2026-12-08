from django.urls import path
from . import views

app_name = "creator_profiles"

urlpatterns = [
    path("", views.profile_view, name="profile"),
]
