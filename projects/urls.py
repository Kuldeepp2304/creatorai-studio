from django.urls import path
from . import views

app_name = "projects"

urlpatterns = [
    path("", views.projects_index_view, name="index"),
    path("saved/", views.saved_content_view, name="saved_content"),
    path("<int:pk>/", views.project_detail_view, name="detail"),
    path("<int:pk>/delete/", views.delete_project_view, name="delete"),
]
