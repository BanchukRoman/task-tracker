from django.shortcuts import redirect
from django.urls import path

app_name = "habits"

urlpatterns = [
    path("", lambda request: redirect("gamification:dashboard"), name="list"),
]