from django.conf import settings
from django.db import models


class UserProfile(models.Model):
    user = models.OneToOneField(
        settings.AUTH_USER_MODEL,
        on_delete=models.CASCADE,
        related_name="profile",
    )
    xp = models.PositiveIntegerField(default=0)
    level = models.PositiveIntegerField(default=1)
    bio = models.TextField(blank=True)

    def __str__(self):
        return f"{self.user.username} — ур. {self.level} ({self.xp} XP)"

    def update_level(self):
        self.level = self.xp // 100 + 1
        return self.level