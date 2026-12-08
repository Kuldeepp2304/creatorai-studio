from django.urls import path
from . import views

app_name = "seo_studio"

urlpatterns = [
    path("", views.seo_studio_view, name="index"),
    path("<int:pk>/delete/", views.delete_seo_view, name="delete"),
    path("keywords/", views.keyword_research_view, name="keywords"),
    path("keywords/<int:pk>/delete/", views.delete_keyword_view, name="delete_keyword"),
]
