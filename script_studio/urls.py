from django.urls import path
from . import views

app_name = "script_studio"

urlpatterns = [
    path("", views.script_writer_view, name="index"),
    path("<int:pk>/", views.script_detail_view, name="detail"),
    path("<int:pk>/delete/", views.delete_script_view, name="delete"),
]
