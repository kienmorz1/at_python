from django.test import TestCase
from rest_framework.test import APIClient

from .authentication import create_access_token
from .models import User
from .utils import BcryptPasswordUtil


class JWTAuthenticationTests(TestCase):
    def setUp(self):
        self.password = "test-password"
        self.user = User.objects.create(
            first_name="Test",
            last_name="User",
            email="test@example.com",
            password=BcryptPasswordUtil.hash_password(self.password),
        )
        self.client = APIClient()

    def test_login_token_authenticates_custom_user(self):
        login_response = self.client.post(
            "/api/login/",
            {"email": self.user.email, "password": self.password},
            format="json",
        )
        self.assertEqual(login_response.status_code, 200)

        token = login_response.json()["token"]
        response = self.client.get(
            "/api/protected/",
            HTTP_AUTHORIZATION=f"Bearer {token}",
        )

        self.assertEqual(response.status_code, 200)
        self.assertEqual(response.json()["user_id"], self.user.pk)

    def test_protected_view_rejects_missing_token(self):
        response = self.client.get("/api/protected/")

        self.assertEqual(response.status_code, 401)

    def test_protected_view_rejects_token_for_deleted_user(self):
        token = str(create_access_token(self.user))
        self.user.delete()

        response = self.client.get(
            "/api/protected/",
            HTTP_AUTHORIZATION=f"Bearer {token}",
        )

        self.assertEqual(response.status_code, 401)
        self.assertEqual(response.json()["detail"], "User not found")

    def test_login_rejects_inactive_user(self):
        self.user.is_active = False
        self.user.save(update_fields=["is_active"])

        response = self.client.post(
            "/api/login/",
            {"email": self.user.email, "password": self.password},
            format="json",
        )

        self.assertEqual(response.status_code, 401)


class TaskOwnershipTests(TestCase):
    """Each user can only see and modify their own tasks."""

    def setUp(self):
        from .models import Task

        self.alice = User.objects.create_user(
            username="alice", email="alice@example.com", password="pw-alice-123"
        )
        self.bob = User.objects.create_user(
            username="bob", email="bob@example.com", password="pw-bob-123"
        )
        self.alice_task = Task.objects.create(
            title="Alice task", description="a", user=self.alice
        )
        self.bob_task = Task.objects.create(
            title="Bob task", description="b", completed=True, user=self.bob
        )
        self.client = APIClient()

    def auth(self, user):
        token = create_access_token(user).access_token
        self.client.credentials(HTTP_AUTHORIZATION=f"Bearer {token}")

    def test_anonymous_cannot_list_or_create_tasks(self):
        self.assertEqual(self.client.get("/api/tasks/").status_code, 401)
        response = self.client.post(
            "/api/tasks/", {"title": "x", "description": "y"}, format="json"
        )
        self.assertEqual(response.status_code, 401)

    def test_list_only_returns_own_tasks(self):
        self.auth(self.alice)
        response = self.client.get("/api/tasks/?limit=50")
        self.assertEqual(response.status_code, 200)
        ids = [t["id"] for t in response.json()["results"]]
        self.assertEqual(ids, [self.alice_task.id])

    def test_cannot_access_other_users_task(self):
        self.auth(self.alice)
        url = f"/api/tasks/{self.bob_task.id}/"
        self.assertEqual(self.client.get(url).status_code, 404)
        self.assertEqual(
            self.client.patch(url, {"completed": False}, format="json").status_code,
            404,
        )
        self.assertEqual(self.client.delete(url).status_code, 404)
        self.assertEqual(self.client.get(f"{url}specific/").status_code, 404)
        self.bob_task.refresh_from_db()
        self.assertTrue(self.bob_task.completed)

    def test_create_assigns_current_user(self):
        self.auth(self.bob)
        response = self.client.post(
            "/api/tasks/", {"title": "New", "description": "d"}, format="json"
        )
        self.assertEqual(response.status_code, 201)
        self.assertEqual(response.json()["user"]["id"], self.bob.id)

    def test_completed_and_filter_endpoints_are_scoped(self):
        self.auth(self.alice)
        self.assertEqual(self.client.get("/api/tasks/completed/").json(), [])
        response = self.client.get("/api/tasks-with-filter/")
        self.assertEqual([t["id"] for t in response.json()], [self.alice_task.id])

    def test_users_endpoint_only_shows_self(self):
        self.auth(self.alice)
        response = self.client.get("/api/users/?limit=50")
        self.assertEqual([u["id"] for u in response.json()["results"]], [self.alice.id])
        self.assertEqual(self.client.get(f"/api/users/{self.bob.id}/").status_code, 404)

    def test_signup_and_login_remain_public(self):
        response = self.client.post(
            "/api/users/",
            {
                "username": "carol",
                "email": "carol@example.com",
                "first_name": "C",
                "last_name": "D",
                "password": "pw-carol-123",
            },
            format="json",
        )
        self.assertEqual(response.status_code, 201)
        response = self.client.post(
            "/api/login/",
            {"email": "carol@example.com", "password": "pw-carol-123"},
            format="json",
        )
        self.assertEqual(response.status_code, 200)
