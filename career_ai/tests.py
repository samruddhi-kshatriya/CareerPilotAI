from django.contrib.auth import get_user_model
from django.test import TestCase

from career_ai.profile_ai import get_profile_data


class ProfileAiTests(TestCase):
    def test_profile_data_creates_missing_profile(self):
        user = get_user_model().objects.create_user(
            email="roadmap@example.com",
            password="strong-test-password",
        )

        data = get_profile_data(user)

        self.assertEqual(data["target_role"], "")
        self.assertTrue(hasattr(user, "profile"))
