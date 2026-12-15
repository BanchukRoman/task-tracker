from unittest.mock import patch

from django.contrib.auth import get_user_model
from django.http import HttpResponse
from django.test import TestCase
from django.urls import reverse

from .models import Habit

User = get_user_model()


class HabitCrudTests(TestCase):
    def setUp(self):
        self.user = User.objects.create_user(
            username="alice",
            password="StrongPassword123!",
        )
        self.other_user = User.objects.create_user(
            username="bob",
            password="StrongPassword123!",
        )
        self.habit = Habit.objects.create(
            user=self.user,
            title="Читать книгу",
            description="20 страниц перед сном",
            frequency=Habit.Frequency.DAILY,
            is_active=True,
        )
        self.other_habit = Habit.objects.create(
            user=self.other_user,
            title="Пробежка",
            frequency=Habit.Frequency.WEEKLY,
            is_active=True,
        )

    def test_anonymous_user_redirected_from_habits_list(self):
        response = self.client.get(reverse("habits:list"))
        self.assertEqual(response.status_code, 302)
        self.assertIn(reverse("users:login"), response.url)

    @patch("habits.views.render", return_value=HttpResponse("OK"))
    def test_user_sees_only_own_habits(self, mock_render):
        self.client.login(username="alice", password="StrongPassword123!")
        response = self.client.get(reverse("habits:list"))
        self.assertEqual(response.status_code, 200)
        mock_render.assert_called_once()
        context = mock_render.call_args[0][2]
        habits = list(context["habits"])
        self.assertIn(self.habit, habits)
        self.assertNotIn(self.other_habit, habits)

    def test_user_can_create_habit(self):
        self.client.login(username="alice", password="StrongPassword123!")
        response = self.client.post(
            reverse("habits:create"),
            data={
                "title": "Пить воду",
                "description": "2 литра в день",
                "frequency": Habit.Frequency.DAILY,
                "is_active": True,
            },
        )
        self.assertEqual(response.status_code, 302)
        self.assertEqual(response.url, reverse("habits:list"))
        created = Habit.objects.filter(user=self.user, title="Пить воду").first()
        self.assertIsNotNone(created)
        self.assertEqual(created.user, self.user)

    def test_user_can_update_own_habit(self):
        self.client.login(username="alice", password="StrongPassword123!")
        response = self.client.post(
            reverse("habits:update", kwargs={"pk": self.habit.pk}),
            data={
                "title": "Читать книгу обновлено",
                "description": "30 страниц",
                "frequency": Habit.Frequency.WEEKLY,
                "is_active": False,
            },
        )
        self.assertEqual(response.status_code, 302)
        self.assertEqual(response.url, reverse("habits:list"))
        self.habit.refresh_from_db()
        self.assertEqual(self.habit.title, "Читать книгу обновлено")
        self.assertEqual(self.habit.frequency, Habit.Frequency.WEEKLY)
        self.assertFalse(self.habit.is_active)

    def test_user_cannot_update_other_users_habit(self):
        self.client.login(username="alice", password="StrongPassword123!")
        response = self.client.post(
            reverse("habits:update", kwargs={"pk": self.other_habit.pk}),
            data={
                "title": "Взломанная привычка",
                "frequency": Habit.Frequency.DAILY,
                "is_active": True,
            },
        )
        self.assertEqual(response.status_code, 404)
        self.other_habit.refresh_from_db()
        self.assertEqual(self.other_habit.title, "Пробежка")

    def test_user_can_delete_own_habit(self):
        self.client.login(username="alice", password="StrongPassword123!")
        response = self.client.post(
            reverse("habits:delete", kwargs={"pk": self.habit.pk})
        )
        self.assertEqual(response.status_code, 302)
        self.assertEqual(response.url, reverse("habits:list"))
        self.assertFalse(Habit.objects.filter(pk=self.habit.pk).exists())

    def test_user_cannot_delete_other_users_habit(self):
        self.client.login(username="alice", password="StrongPassword123!")
        response = self.client.post(
            reverse("habits:delete", kwargs={"pk": self.other_habit.pk})
        )
        self.assertEqual(response.status_code, 404)
        self.assertTrue(Habit.objects.filter(pk=self.other_habit.pk).exists())
