from django.urls import path
from . import views

app_name = "content_calendar"

urlpatterns = [
    path("", views.calendar_index_view, name="index"),
    path("<int:pk>/", views.calendar_detail_view, name="detail"),
    path("<int:pk>/delete/", views.delete_calendar_view, name="delete"),
    path("entry/<int:pk>/edit/", views.edit_entry_view, name="edit_entry"),
    path("entry/<int:pk>/delete/", views.delete_entry_view, name="delete_entry"),
]
