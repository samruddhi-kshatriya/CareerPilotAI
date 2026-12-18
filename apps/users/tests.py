from django.contrib.auth import get_user_model
from django.test import TestCase
from django.urls import reverse

from apps.users.models import Application, Job, UserProfile


class UserApiTests(TestCase):
    def setUp(self):
        self.User = get_user_model()

    def test_register_and_login(self):
        register_response = self.client.post(
            "/api/users/register/",
            data={
                "full_name": "Career Pilot",
                "email": "pilot@example.com",
                "password": "strong-test-password",
            },
            content_type="application/json",
        )
        self.assertEqual(register_response.status_code, 201)
        self.assertEqual(register_response.json()["redirect_url"], "/profile/")
        self.assertIn("_auth_user_id", self.client.session)
        self.assertTrue(
            UserProfile.objects.filter(
                user_id=register_response.json()["user"]["id"]
            ).exists()
        )

        login_response = self.client.post(
            "/api/users/login/",
            data={
                "email": "pilot@example.com",
                "password": "strong-test-password",
            },
            content_type="application/json",
        )
        self.assertEqual(login_response.status_code, 200)

    def test_register_rejects_invalid_json_shape(self):
        response = self.client.post(
            "/api/users/register/",
            data=[],
            content_type="application/json",
        )
        self.assertEqual(response.status_code, 400)


class PageTests(TestCase):
    def setUp(self):
        self.User = get_user_model()
        self.user = self.User.objects.create_user(
            email="user@example.com",
            password="strong-test-password",
        )

    def test_profile_is_created_for_authenticated_dashboard(self):
        self.client.force_login(self.user)
        response = self.client.get(reverse("dashboard"))
        self.assertEqual(response.status_code, 200)
        self.assertTrue(UserProfile.objects.filter(user=self.user).exists())

    def test_missing_job_returns_404(self):
        self.client.force_login(self.user)
        response = self.client.get(reverse("job_details", args=[999999]))
        self.assertEqual(response.status_code, 404)

    def test_application_page_handles_apply(self):
        self.client.force_login(self.user)
        job = Job.objects.create(
            title="Python Developer",
            company="Test Company",
            location="Remote",
        )
        response = self.client.get(reverse("apply_job", args=[job.id]))
        self.assertEqual(response.status_code, 302)
        self.assertTrue(
            Application.objects.filter(user=self.user, job=job).exists()
        )

