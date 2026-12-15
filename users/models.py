from django.conf import settings
from django.db import models


class UserProfile(models.Model):
    AVATAR_CHOICES = [
        ("pilot", "Пилот"),
        ("flame", "Искра"),
        ("bolt", "Импульс"),
        ("shield", "Страж"),
        ("crown", "Лидер"),
        ("terminal", "Оператор"),
    ]

    user = models.OneToOneField(
        settings.AUTH_USER_MODEL,
        on_delete=models.CASCADE,
        related_name="profile",
    )
    avatar = models.CharField(
        max_length=24,
        choices=AVATAR_CHOICES,
        default="pilot",
    )
    xp = models.PositiveIntegerField(default=0)
    level = models.PositiveIntegerField(default=1)
    bio = models.TextField(blank=True)

    def __str__(self):
        return f"{self.user.username} — ур. {self.level} ({self.xp} XP)"

    def update_level(self):
        self.level = self.xp // 100 + 1
        return self.level