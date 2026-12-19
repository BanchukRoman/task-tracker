from collections import Counter
from django.contrib import messages
from django.contrib.auth.decorators import login_required
from django.db.models import Sum
from django.shortcuts import get_object_or_404, redirect, render
from django.utils import timezone
from django.views.decorators.http import require_POST
from habits.models import Habit
from .models import Achievement, HabitLog, UserAchievement
from .services import (
    build_heatmap_data,
    calculate_best_streak,
    calculate_current_streak,
    sync_user_progress_and_achievements,
)
@login_required
def dashboard_view(request):
    today = timezone.localdate()

    logs = HabitLog.objects.filter(habit__user=request.user).values_list("completed_date", flat=True)
    daily_counts = dict(Counter(logs))
    completed_dates = list(daily_counts.keys())

    heatmap = build_heatmap_data(daily_counts, days=84, today=today)
    current_streak = calculate_current_streak(completed_dates, today=today)
    best_streak = calculate_best_streak(completed_dates)

    user_achievements = (
        UserAchievement.objects.filter(user=request.user)
        .select_related("achievement")
        .order_by("-unlocked_at")
    )
    achievements_xp = (
        user_achievements.aggregate(total=Sum("achievement__xp_reward"))["total"] or 0
    )
    total_xp = sum(daily_counts.values()) * 10 + achievements_xp
    level = total_xp // 100 + 1

    context = {
        "heatmap": heatmap,
        "current_streak": current_streak,
        "best_streak": best_streak,
        "level": level,
        "total_xp": total_xp,
        "unlocked_count": user_achievements.count(),
        "total_achievements": Achievement.objects.count(),
        "recent_achievements": user_achievements[:3],
    }
    return render(request, "gamification/dashboard.html", context)

@login_required
def achievements_view(request):
    all_achievements = list(Achievement.objects.all())
    unlocked_ids = set(
        UserAchievement.objects.filter(user=request.user).values_list("achievement_id", flat=True)
    )
    for ach in all_achievements:
        ach.unlocked = ach.id in unlocked_ids

    context = {
        "achievements": all_achievements,
        "unlocked_ids": unlocked_ids,
    }
    return render(request, "gamification/achievements.html", context)

@login_required
@require_POST
def toggle_habit_today(request, habit_id):
    habit = get_object_or_404(Habit, pk=habit_id, user=request.user)
    today = timezone.localdate()

    existing_log = HabitLog.objects.filter(habit=habit, completed_date=today).first()
    if existing_log:
        existing_log.delete()
        messages.info(request, f"Отметка за сегодня по привычке «{habit.title}» снята.")
    else:
        HabitLog.objects.create(habit=habit, completed_date=today)
        messages.success(request, f"Привычка «{habit.title}» выполнена сегодня! +10 XP")

    newly_unlocked = sync_user_progress_and_achievements(request.user, today=today)
    for ach in newly_unlocked:
        messages.success(request, f"Новое достижение: «{ach.title}» (+{ach.xp_reward} XP)!")

    next_url = request.POST.get("next") or "habits:list"
    if next_url == "habits:list":
        return redirect("habits:list")
    if next_url == "gamification:dashboard":
        return redirect("gamification:dashboard")
    return redirect("habits:list")