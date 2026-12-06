from django.contrib.auth import get_user_model
from django.test import TestCase
from rest_framework.test import APIClient

from .models import UserRole


User = get_user_model()


class AuthenticationTests(TestCase):
    def setUp(self):
        self.client = APIClient()
        self.user = User.objects.create_user(
            username="rayan",
            password="MotDePasse123!",
            email="rayan@example.com",
            role=UserRole.MANAGER,
        )

    def test_profile_is_protected_for_anonymous_users(self):
        response = self.client.get("/api/auth/me/")

        self.assertEqual(response.status_code, 401)

    def test_user_can_obtain_jwt_and_read_profile(self):
        token_response = self.client.post(
            "/api/auth/token/",
            {"username": "rayan", "password": "MotDePasse123!"},
            format="json",
        )

        self.assertEqual(token_response.status_code, 200)
        self.assertIn("access", token_response.data)
        self.assertIn("refresh", token_response.data)

        self.client.credentials(HTTP_AUTHORIZATION=f"Bearer {token_response.data['access']}")
        profile_response = self.client.get("/api/auth/me/")

        self.assertEqual(profile_response.status_code, 200)
        self.assertEqual(profile_response.data["data"]["username"], "rayan")
        self.assertEqual(profile_response.data["data"]["role"], UserRole.MANAGER)
        self.assertEqual(profile_response.data["data"]["role_label"], "Gestionnaire")

    def test_wrong_password_is_rejected(self):
        response = self.client.post(
            "/api/auth/token/",
            {"username": "rayan", "password": "mauvais"},
            format="json",
        )

        self.assertEqual(response.status_code, 401)
