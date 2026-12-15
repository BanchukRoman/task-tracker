from datetime import date, timedelta
from typing import Iterable
from django.utils import timezone
from .models import Achievement, UserAchievement


def calculate_current_streak(completed_dates: Iterable[date], today: date | None = None) -> int:
    """
    Считает текущую непрерывную серию дней без пропусков.
    """
    dates_set = set(completed_dates)
    if not dates_set:
        return 0

    if today is None:
        today = timezone.localdate()
    if today in dates_set:
        current_day = today
    elif (today - timedelta(days=1)) in dates_set:
        current_day = today - timedelta(days=1)
    else:
        return 0

    streak = 0
    while current_day in dates_set:
        streak += 1
        current_day -= timedelta(days=1)

    return streak


def calculate_best_streak(completed_dates: Iterable[date]) -> int:
    """Считает максимальную серию дней подряд за всё время."""
    sorted_dates = sorted(set(completed_dates))
    if not sorted_dates:
        return 0

    best = 1
    current = 1

    for i in range(1, len(sorted_dates)):
        if sorted_dates[i] == sorted_dates[i - 1] + timedelta(days=1):
            current += 1
            best = max(best, current)
        else:
            current = 1

    return best


def build_heatmap_data(
    daily_counts: dict[date, int],
    days: int = 84,
    today: date | None = None,
) -> list[dict]:
    """
    Формирует список дней для тепловой карты активности.
    """
    if today is None:
        today = timezone.localdate()

    start_date = today - timedelta(days=days - 1)
    heatmap = []

    for offset in range(days):
        day = start_date + timedelta(days=offset)
        count = daily_counts.get(day, 0)

        if count == 0:
            level = 0
        elif count == 1:
            level = 1
        elif count <= 3:
            level = 2
        elif count <= 5:
            level = 3
        else:
            level = 4

        heatmap.append({
            "date": day,
            "count": count,
            "level": level,
        })

    return heatmap


def grant_achievement_if_new(user, achievement_code: str) -> Achievement | None:
    """
    Выдаёт пользователю достижение по коду, если оно существует и ещё не получено.
    """
    achievement = Achievement.objects.filter(code=achievement_code).first()
    if not achievement:
        return None

    _, created = UserAchievement.objects.get_or_create(
        user=user,
        achievement=achievement,
    )
    return achievement if created else None

from django.db.models import Sum
from django.utils import timezone
from .models import Achievement, HabitLog, UserAchievement


XP_PER_HABIT_LOG = 10


def sync_user_progress_and_achievements(user, today=None):
    """
    Пересчитывает XP и уровень в профиле пользователя по факту выполнений HabitLog
    и выдаёт новые достижения при выполнении условий.
    Возвращает список новых полученных объектов Achievement.
    """
    if today is None:
        today = timezone.localdate()

    logs_qs = HabitLog.objects.filter(habit__user=user)
    total_logs = logs_qs.count()
    completed_dates = list(logs_qs.values_list("completed_date", flat=True).distinct())

    current_streak = calculate_current_streak(completed_dates, today=today)
    best_streak = calculate_best_streak(completed_dates)
    max_streak = max(current_streak, best_streak)

    newly_unlocked = []
    milestone_codes = ["first_step"]
    if max_streak >= 3:
        milestone_codes.append("streak_3")
    if max_streak >= 7:
        milestone_codes.append("streak_7")
    if max_streak >= 30:
        milestone_codes.append("streak_30")

    if total_logs >= 1:
        for code in milestone_codes:
            ach = Achievement.objects.filter(code=code).first()
            if ach:
                granted = grant_achievement_if_new(user, ach)
                if granted:
                    newly_unlocked.append(granted)

    achievements_xp = (
        UserAchievement.objects.filter(user=user).aggregate(total=Sum("achievement__xp_reward"))["total"]
        or 0
    )
    total_xp = total_logs * XP_PER_HABIT_LOG + achievements_xp

    profile = getattr(user, "profile", None)
    if profile is not None:
        profile.xp = total_xp
        profile.update_level()
        profile.save(update_fields=["xp", "level"])

    return newly_unlocked