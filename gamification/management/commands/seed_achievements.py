from django.core.management.base import BaseCommand
from gamification.models import Achievement

DEFAULT_ACHIEVEMENTS = [
    {
        "code": "first_step",
        "title": "Первый шаг",
        "description": "Выполните любую привычку первый раз.",
        "icon": "bi-star-fill",
        "xp_reward": 50,
    },
    {
        "code": "streak_3",
        "title": "Разогрев",
        "description": "Держите серию выполнения 3 дня подряд.",
        "icon": "bi-fire",
        "xp_reward": 100,
    },
    {
        "code": "streak_7",
        "title": "Неделя без срывов",
        "description": "Держите непрерывную серию 7 дней подряд.",
        "icon": "bi-lightning-charge-fill",
        "xp_reward": 200,
    },
    {
        "code": "streak_30",
        "title": "Железная дисциплина",
        "description": "30 дней непрерывного прогресса!",
        "icon": "bi-trophy-fill",
        "xp_reward": 500,
    },
]


class Command(BaseCommand):
    help = "Создаёт базовый набор достижений в базе данных"

    def handle(self, *args, **options):
        created_count = 0
        for item in DEFAULT_ACHIEVEMENTS:
            _, created = Achievement.objects.update_or_create(
                code=item["code"],
                defaults={
                    "title": item["title"],
                    "description": item["description"],
                    "icon": item["icon"],
                    "xp_reward": item["xp_reward"],
                },
            )
            if created:
                created_count += 1

        self.stdout.write(self.style.SUCCESS(f"Готово! Новых достижений создано: {created_count}"))