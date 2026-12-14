from datetime import date, timedelta
from django.contrib.auth import get_user_model
from django.test import TestCase
from .models import Achievement, UserAchievement
from .services import (
    build_heatmap_data,
    calculate_best_streak,
    calculate_current_streak,
    grant_achievement_if_new,
)

User = get_user_model()


class GamificationServicesTests(TestCase):
    def setUp(self):
        self.user = User.objects.create_user(username="tester", password="strong_password_123")
        self.today = date(2026, 12, 13)

    def test_current_streak_active_today(self):
        dates = [
            self.today,
            self.today - timedelta(days=1),
            self.today - timedelta(days=2),
            self.today - timedelta(days=5),  # разрыв
        ]
        self.assertEqual(calculate_current_streak(dates, today=self.today), 3)

    def test_current_streak_active_from_yesterday(self):
        dates = [
            self.today - timedelta(days=1),
            self.today - timedelta(days=2),
        ]
        self.assertEqual(calculate_current_streak(dates, today=self.today), 2)

    def test_current_streak_broken(self):
        dates = [self.today - timedelta(days=2)]
        self.assertEqual(calculate_current_streak(dates, today=self.today), 0)

    def test_best_streak(self):
        base = date(2026, 12, 1)
        dates = [
            base,
            base + timedelta(days=1),
            # пропуск 1 дня
            base + timedelta(days=3),
            base + timedelta(days=4),
            base + timedelta(days=5),
            base + timedelta(days=6),
        ]
        self.assertEqual(calculate_best_streak(dates), 4)

    def test_heatmap_levels(self):
        counts = {
            self.today: 4,
            self.today - timedelta(days=1): 1,
        }
        heatmap = build_heatmap_data(counts, days=7, today=self.today)
        self.assertEqual(len(heatmap), 7)
        self.assertEqual(heatmap[-1]["level"], 3)  # 4 выполнения -> level 3
        self.assertEqual(heatmap[-2]["level"], 1)  # 1 выполнение -> level 1
        self.assertEqual(heatmap[0]["level"], 0)   # 0 выполнений -> level 0

    def test_grant_achievement_no_duplicates(self):
        Achievement.objects.create(
            code="first_step",
            title="Первый шаг",
            description="Выполнить первую привычку",
            xp_reward=50,
        )
        first_call = grant_achievement_if_new(self.user, "first_step")
        second_call = grant_achievement_if_new(self.user, "first_step")

        self.assertIsNotNone(first_call)
        self.assertIsNone(second_call)
        self.assertEqual(UserAchievement.objects.filter(user=self.user).count(), 1)

from django.urls import reverse

class GamificationViewsTests(TestCase):
    def setUp(self):
        self.user = User.objects.create_user(username="view_tester", password="strong_password_123")
        self.achievement = Achievement.objects.create(
            code="test_ach",
            title="Тестовая награда",
            description="Описание награды",
            xp_reward=100,
        )

    def test_dashboard_requires_login(self):
        response = self.client.get(reverse("gamification:dashboard"))
        self.assertEqual(response.status_code, 302)

    def test_dashboard_renders_for_authenticated_user(self):
        self.client.login(username="view_tester", password="strong_password_123")
        response = self.client.get(reverse("gamification:dashboard"))
        self.assertEqual(response.status_code, 200)
        self.assertContains(response, "Мой прогресс")

    def test_achievements_page_displays_unlocked_status(self):
        UserAchievement.objects.create(user=self.user, achievement=self.achievement)
        self.client.login(username="view_tester", password="strong_password_123")
        response = self.client.get(reverse("gamification:achievements"))
        self.assertEqual(response.status_code, 200)
        self.assertContains(response, "Тестовая награда")
        self.assertContains(response, "Получено")