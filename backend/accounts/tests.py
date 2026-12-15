from django.contrib.auth import get_user_model
from django.contrib.auth.models import AnonymousUser
from django.core.management import call_command
from django.test import TestCase
from rest_framework.test import APIClient, APIRequestFactory

from .models import UserRole
from .permissions import (
    IsAuthenticatedUser,
    IsClient,
    IsCourier,
    IsManager,
    IsRelayManager,
)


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


class RolePermissionTests(TestCase):
    def setUp(self):
        self.factory = APIRequestFactory()
        self.anonymous_request = self.factory.get("/api/test/")
        self.anonymous_request.user = AnonymousUser()
        self.user_number = 0

    def request_for_role(self, role):
        self.user_number += 1
        user = User(username=f"user-{role.lower()}-{self.user_number}", role=role)
        user.set_password("MotDePasse123!")
        user.save()
        request = self.factory.get("/api/test/")
        request.user = user
        return request

    def test_anonymous_user_is_rejected_by_authenticated_permission(self):
        self.assertFalse(IsAuthenticatedUser().has_permission(self.anonymous_request, None))

    def test_manager_permission_accepts_manager_and_admin_only(self):
        self.assertTrue(IsManager().has_permission(self.request_for_role(UserRole.MANAGER), None))
        self.assertTrue(IsManager().has_permission(self.request_for_role(UserRole.ADMIN), None))
        self.assertFalse(IsManager().has_permission(self.request_for_role(UserRole.CLIENT), None))
        self.assertFalse(IsManager().has_permission(self.request_for_role(UserRole.COURIER), None))

    def test_relay_manager_permission_accepts_relay_manager_and_admin_only(self):
        self.assertTrue(IsRelayManager().has_permission(self.request_for_role(UserRole.RELAY_MANAGER), None))
        self.assertTrue(IsRelayManager().has_permission(self.request_for_role(UserRole.ADMIN), None))
        self.assertFalse(IsRelayManager().has_permission(self.request_for_role(UserRole.MANAGER), None))
        self.assertFalse(IsRelayManager().has_permission(self.request_for_role(UserRole.CLIENT), None))

    def test_client_and_courier_permissions_are_separated(self):
        self.assertTrue(IsClient().has_permission(self.request_for_role(UserRole.CLIENT), None))
        self.assertFalse(IsClient().has_permission(self.request_for_role(UserRole.COURIER), None))
        self.assertTrue(IsCourier().has_permission(self.request_for_role(UserRole.COURIER), None))
        self.assertFalse(IsCourier().has_permission(self.request_for_role(UserRole.CLIENT), None))


class RoleEndpointIntegrationTests(TestCase):
    def setUp(self):
        self.client = APIClient()

    def test_each_role_can_login_and_read_its_profile(self):
        roles = (
            UserRole.ADMIN,
            UserRole.MANAGER,
            UserRole.RELAY_MANAGER,
            UserRole.CLIENT,
            UserRole.COURIER,
        )

        for index, role in enumerate(roles):
            with self.subTest(role=role):
                username = f"endpoint-{role.lower()}-{index}"
                User.objects.create_user(
                    username=username,
                    password="MotDePasse123!",
                    role=role,
                )
                token_response = self.client.post(
                    "/api/auth/token/",
                    {"username": username, "password": "MotDePasse123!"},
                    format="json",
                )

                self.assertEqual(token_response.status_code, 200)
                self.client.credentials(
                    HTTP_AUTHORIZATION=f"Bearer {token_response.data['access']}"
                )
                profile_response = self.client.get("/api/auth/me/")

                self.assertEqual(profile_response.status_code, 200)
                self.assertEqual(profile_response.data["data"]["role"], role)

    def test_invalid_jwt_is_rejected_by_profile_endpoint(self):
        self.client.credentials(HTTP_AUTHORIZATION="Bearer token-invalide")

        response = self.client.get("/api/auth/me/")

        self.assertEqual(response.status_code, 401)


class DemoDataCommandTests(TestCase):
    def test_seed_demo_creates_one_user_per_role(self):
        call_command("seed_demo", verbosity=0)

        self.assertEqual(User.objects.count(), 10)
        self.assertSetEqual(
            set(User.objects.values_list("role", flat=True)),
            {
                UserRole.ADMIN,
                UserRole.MANAGER,
                UserRole.RELAY_MANAGER,
                UserRole.CLIENT,
                UserRole.COURIER,
            },
        )
        admin = User.objects.get(username="admin_demo")
        self.assertTrue(admin.is_staff)
        self.assertTrue(admin.is_superuser)
        self.assertTrue(admin.check_password("Demo123!"))
        self.assertEqual(User.objects.get(username="rayan").role, UserRole.ADMIN)
        self.assertEqual(User.objects.get(username="danielle").role, UserRole.MANAGER)
        self.assertEqual(User.objects.get(username="ryan").role, UserRole.RELAY_MANAGER)
        self.assertEqual(User.objects.get(username="pool").role, UserRole.CLIENT)
        self.assertEqual(User.objects.get(username="kelsey").role, UserRole.COURIER)

    def test_seed_demo_is_idempotent(self):
        call_command("seed_demo", verbosity=0)
        call_command("seed_demo", verbosity=0)

        self.assertEqual(User.objects.count(), 10)
