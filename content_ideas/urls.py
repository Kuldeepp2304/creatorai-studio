from django.urls import path
from . import views

app_name = "content_ideas"

urlpatterns = [
    path("", views.idea_generator_view, name="index"),
    path("<int:pk>/edit/", views.edit_idea_view, name="edit"),
    path("<int:pk>/toggle-save/", views.toggle_save_idea_view, name="toggle_save"),
    path("<int:pk>/delete/", views.delete_idea_view, name="delete"),
]
