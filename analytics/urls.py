from django.urls import path
from . import views

app_name = "analytics"

urlpatterns = [
    path("", views.analytics_index_view, name="index"),
    path("<int:pk>/delete/", views.delete_analytics_view, name="delete"),
]
