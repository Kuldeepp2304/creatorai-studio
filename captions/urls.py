from django.urls import path
from . import views

app_name = "captions"

urlpatterns = [
    path("", views.caption_generator_view, name="index"),
    path("<int:pk>/edit/", views.edit_caption_view, name="edit"),
    path("<int:pk>/delete/", views.delete_caption_view, name="delete"),
    path("hashtags/", views.hashtag_generator_view, name="hashtags"),
    path("hashtags/<int:pk>/delete/", views.delete_hashtag_view, name="delete_hashtag"),
]
