from django.urls import path
from . import views

app_name = "research"

urlpatterns = [
    path("trends/", views.trends_view, name="trends"),
    path("competitors/", views.competitors_view, name="competitors"),
    path("report/<int:pk>/delete/", views.delete_report_view, name="delete"),
]
