from django.urls import path
from . import views

app_name = "ai_tools"

urlpatterns = [
    path("multi-platform/", views.multiplatform_view, name="multiplatform"),
    path("multi-platform/<int:pk>/delete/", views.delete_multiplatform_view, name="delete_multiplatform"),
    path("assistant/", views.assistant_view, name="assistant"),
]
