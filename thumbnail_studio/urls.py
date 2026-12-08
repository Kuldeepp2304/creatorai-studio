from django.urls import path
from . import views

app_name = "thumbnail_studio"

urlpatterns = [
    path("", views.thumbnail_studio_view, name="index"),
    path("<int:pk>/delete/", views.delete_thumbnail_view, name="delete"),
]
