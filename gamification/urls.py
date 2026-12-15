from django.urls import path
from . import views

app_name = "gamification"

urlpatterns = [
    path("dashboard/", views.dashboard_view, name="dashboard"),
    path("achievements/", views.achievements_view, name="achievements"),
    path("habits/<int:habit_id>/toggle/", views.toggle_habit_today, name="toggle_habit"),
]