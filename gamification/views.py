from datetime import timedelta
from django.contrib.auth.decorators import login_required
from django.db.models import Sum
from django.shortcuts import render
from django.utils import timezone
from .models import Achievement, UserAchievement
from .services import build_heatmap_data, calculate_best_streak, calculate_current_streak


@login_required
def dashboard_view(request):
    today = timezone.localdate()

    # Временные тестовые данные
    mock_daily_counts = {
        today: 3,
        today - timedelta(days=1): 2,
        today - timedelta(days=2): 4,
        today - timedelta(days=3): 1,
        today - timedelta(days=5): 2,
        today - timedelta(days=6): 5,
        today - timedelta(days=10): 3,
    }

    completed_dates = list(mock_daily_counts.keys())
    heatmap = build_heatmap_data(mock_daily_counts, days=84, today=today)
    current_streak = calculate_current_streak(completed_dates, today=today)
    best_streak = calculate_best_streak(completed_dates)

    user_achievements = UserAchievement.objects.filter(user=request.user).select_related("achievement")
    achievements_xp = user_achievements.aggregate(total=Sum("achievement__xp_reward"))["total"] or 0
    total_xp = sum(mock_daily_counts.values()) * 10 + achievements_xp
    level = total_xp // 100 + 1

    profile = request.user.profile
    if profile.xp != total_xp or profile.level != level:
        profile.xp = total_xp
        profile.level = level
        profile.save(update_fields=["xp", "level"])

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
    all_achievements = Achievement.objects.all()
    unlocked_ids = set(
        UserAchievement.objects.filter(user=request.user).values_list("achievement_id", flat=True)
    )
    context = {
        "achievements": all_achievements,
        "unlocked_ids": unlocked_ids,
    }
    return render(request, "gamification/achievements.html", context)