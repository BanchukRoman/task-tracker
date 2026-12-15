from django.urls import path
from . import views

app_name = "habits"

urlpatterns = [
    path("", views.habit_list, name="list"),
    path("create/", views.habit_create, name="create"),
    path("<int:pk>/edit/", views.habit_update, name="update"),
    path("<int:pk>/delete/", views.habit_delete, name="delete"),
]