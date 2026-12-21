import unittest
from unittest.mock import patch

from fastapi.testclient import TestClient

from src.app import activities, app


class UnregisterTests(unittest.TestCase):
    def setUp(self):
        self.activities = patch.dict(
            activities,
            {"Test Club": {"participants": ["student@example.com", "other@example.com"]}},
            clear=True,
        )
        self.activities.start()
        self.addCleanup(self.activities.stop)
        self.client = TestClient(app)

    def test_unregister_removes_only_the_selected_student(self):
        response = self.client.delete(
            "/activities/Test%20Club/signup", params={"email": "student@example.com"}
        )

        self.assertEqual(response.status_code, 200)
        self.assertEqual(activities["Test Club"]["participants"], ["other@example.com"])
        self.assertEqual(
            self.client.get("/activities").json()["Test Club"]["participants"],
            ["other@example.com"],
        )

    def test_unregister_missing_student_or_activity_returns_not_found(self):
        for activity, email in (
            ("Test Club", "missing@example.com"),
            ("Missing Club", "student@example.com"),
        ):
            with self.subTest(activity=activity, email=email):
                response = self.client.delete(
                    f"/activities/{activity}/signup", params={"email": email}
                )
                self.assertEqual(response.status_code, 404)
        self.assertEqual(
            activities["Test Club"]["participants"], ["student@example.com", "other@example.com"]
        )
