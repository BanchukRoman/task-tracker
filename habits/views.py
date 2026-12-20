from django import forms
from django.contrib import messages
from django.contrib.auth.decorators import login_required
from django.shortcuts import get_object_or_404, redirect, render
from django.utils import timezone

from gamification.models import HabitLog
from .models import Habit


class HabitForm(forms.ModelForm):
    class Meta:
        model = Habit
        fields = ["title", "description", "frequency", "is_active"]
        widgets = {
            "title": forms.TextInput(attrs={
                "class": "form-control",
                "placeholder": "Например: Читать 20 минут",
            }),
            "description": forms.Textarea(attrs={
                "class": "form-control",
                "rows": 3,
                "placeholder": "Необязательное описание или цель привычки",
            }),
            "frequency": forms.Select(attrs={
                "class": "form-select",
            }),
            "is_active": forms.CheckboxInput(attrs={
                "class": "form-check-input",
            }),
        }


@login_required
def habit_list(request):
    habits = Habit.objects.filter(user=request.user).order_by("id")
    today = timezone.localdate()
    completed_today_ids = set(
        HabitLog.objects.filter(
            habit__user=request.user,
            completed_date=today,
        ).values_list("habit_id", flat=True)
    )
    return render(
        request,
        "habits/habit_list.html",
        {
            "habits": habits,
            "completed_today_ids": completed_today_ids,
        },
    )

@login_required
def habit_create(request):
    if request.method == "POST":
        form = HabitForm(request.POST)
        if form.is_valid():
            habit = form.save(commit=False)
            habit.user = request.user
            habit.save()
            messages.success(request, f"Привычка «{habit.title}» создана!")
            return redirect("habits:list")
    else:
        form = HabitForm()
    return render(request, "habits/habit_form.html", {
        "form": form,
        "title": "Новая привычка",
    })


@login_required
def habit_update(request, pk):
    habit = get_object_or_404(Habit, pk=pk, user=request.user)
    if request.method == "POST":
        form = HabitForm(request.POST, instance=habit)
        if form.is_valid():
            form.save()
            messages.success(request, f"Привычка «{habit.title}» обновлена!")
            return redirect("habits:list")
    else:
        form = HabitForm(instance=habit)
    return render(request, "habits/habit_form.html", {
        "form": form,
        "habit": habit,
        "title": "Редактировать привычку",
    })


@login_required
def habit_delete(request, pk):
    habit = get_object_or_404(Habit, pk=pk, user=request.user)
    if request.method == "POST":
        title = habit.title
        habit.delete()
        messages.success(request, f"Привычка «{title}» удалена.")
        return redirect("habits:list")
    return render(request, "habits/habit_confirm_delete.html", {"habit": habit})
