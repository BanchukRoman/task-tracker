from django.db import models
from django.conf import settings
from habits.models import Habit



class Achievement(models.Model):
    """Справочник всех возможных достижений в системе."""
    code = models.CharField(
        max_length=50,
        unique=True,
        verbose_name="Уникальный код",
        help_text="Например: first_check, streak_7, streak_30",
    )
    title = models.CharField(max_length=100, verbose_name="Название награды")
    description = models.TextField(verbose_name="Описание условия")
    icon = models.CharField(
        max_length=50,
        default="bi-trophy",
        verbose_name="Иконка Bootstrap Icons",
    )
    xp_reward = models.PositiveIntegerField(default=50, verbose_name="Награда в XP")

    class Meta:
        verbose_name = "Достижение"
        verbose_name_plural = "Достижения"
        ordering = ["xp_reward", "id"]

    def __str__(self) -> str:
        return f"{self.title} (+{self.xp_reward} XP)"


class UserAchievement(models.Model):
    """Связь пользователя с полученным достижением."""
    user = models.ForeignKey(
        settings.AUTH_USER_MODEL,
        on_delete=models.CASCADE,
        related_name="user_achievements",
        verbose_name="Пользователь",
    )
    achievement = models.ForeignKey(
        Achievement,
        on_delete=models.CASCADE,
        related_name="awarded_to",
        verbose_name="Достижение",
    )
    unlocked_at = models.DateTimeField(auto_now_add=True, verbose_name="Дата получения")

    class Meta:
        verbose_name = "Достижение пользователя"
        verbose_name_plural = "Достижения пользователей"
        constraints = [
            models.UniqueConstraint(
                fields=["user", "achievement"],
                name="unique_user_achievement",
            )
        ]
        ordering = ["-unlocked_at"]

    def __str__(self) -> str:
        return f"{self.user} — {self.achievement.title}"

class HabitLog(models.Model):
    habit = models.ForeignKey(
        Habit,
        on_delete=models.CASCADE,
        related_name="logs",
        verbose_name="Привычка",
    )
    completed_date = models.DateField(verbose_name="Дата выполнения")
    created_at = models.DateTimeField(auto_now_add=True, verbose_name="Время отметки")

    class Meta:
        constraints = [
            models.UniqueConstraint(
                fields=["habit", "completed_date"],
                name="unique_habit_log_per_day",
            )
        ]
        ordering = ["-completed_date", "-id"]
        verbose_name = "Отметка выполнения привычки"
        verbose_name_plural = "Отметки выполнения привычек"

    def __str__(self) -> str:
        return f"{self.habit.title} — {self.completed_date}"