from django.contrib.auth import get_user_model
from django.test import TestCase
from django.urls import reverse

from .models import UserProfile

User = get_user_model()


class UserProfileAndSignalsTests(TestCase):
    def test_profile_created_via_signal_on_signup(self):
        user = User.objects.create_user(username="ivan", password="StrongPassword123!")
        self.assertTrue(UserProfile.objects.filter(user=user).exists())
        self.assertEqual(user.profile.xp, 0)
        self.assertEqual(user.profile.level, 1)

    def test_update_level_calculates_from_xp(self):
        user = User.objects.create_user(username="petr", password="StrongPassword123!")
        profile = user.profile

        profile.xp = 0
        self.assertEqual(profile.update_level(), 1)

        profile.xp = 99
        self.assertEqual(profile.update_level(), 1)

        profile.xp = 100
        self.assertEqual(profile.update_level(), 2)

        profile.xp = 250
        self.assertEqual(profile.update_level(), 3)


class UserAuthAndProfileViewsTests(TestCase):
    def setUp(self):
        self.password = "StrongPassword123!"
        self.user = User.objects.create_user(username="anna", password=self.password)

    def test_signup_creates_user_logs_in_and_redirects(self):
        url = reverse("users:signup")
        response = self.client.post(
            url,
            {
                "username": "newuser",
                "email": "newuser@example.com",
                "password1": self.password,
                "password2": self.password,
            },
        )
        self.assertRedirects(response, reverse("gamification:dashboard"))
        self.assertTrue(User.objects.filter(username="newuser").exists())
        self.assertEqual(int(self.client.session["_auth_user_id"]), User.objects.get(username="newuser").pk)

    def test_authenticated_user_redirected_from_signup_and_login(self):
        self.client.login(username="anna", password=self.password)

        signup_resp = self.client.get(reverse("users:signup"))
        self.assertRedirects(signup_resp, reverse("gamification:dashboard"))

        login_resp = self.client.get(reverse("users:login"))
        self.assertRedirects(login_resp, reverse("gamification:dashboard"))

    def test_login_and_logout_flow(self):
        login_resp = self.client.post(
            reverse("users:login"),
            {"username": "anna", "password": self.password},
        )
        self.assertRedirects(login_resp, reverse("gamification:dashboard"))

        logout_resp = self.client.post(reverse("users:logout"))
        self.assertRedirects(logout_resp, reverse("users:login"))

    def test_profile_requires_authentication(self):
        response = self.client.get(reverse("users:profile"))
        self.assertEqual(response.status_code, 302)
        self.assertIn(reverse("users:login"), response["Location"])

    def test_profile_update_bio(self):
        self.client.login(username="anna", password=self.password)
        url = reverse("users:profile")

        get_resp = self.client.get(url)
        self.assertEqual(get_resp.status_code, 200)

        post_resp = self.client.post(url, {
            "avatar": self.user.profile.avatar,
            "bio": "Новый текст о себе",
        })
        self.assertRedirects(post_resp, url)

        self.user.profile.refresh_from_db()
        self.assertEqual(self.user.profile.bio, "Новый текст о себе")