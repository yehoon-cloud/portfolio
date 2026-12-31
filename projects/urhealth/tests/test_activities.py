
import tempfile
import unittest
from pathlib import Path

from database import Database
from activities import ActivityManager
from dashboard import Dashboard

class TestActivities(unittest.TestCase):

    def setUp(self):
        self.temp_dir = tempfile.TemporaryDirectory()
        db_path = Path(self.temp_dir.name) / "test_activities.db"

        self.database = Database(str(db_path))
        self.activity_manager = ActivityManager(self.database)

    def tearDown(self):
        self.temp_dir.cleanup()

    def test_activities_for_category(self):
        activities = self.activity_manager.get_activities_for_category("Emotional Well-Being")

        self.assertEqual(len(activities), 1)
        self.assertEqual(activities[0]["title"], "5-4-3-2-1")

    def test_unknown_category_returns_empty_list(self):
        activities = self.activity_manager.get_activities_for_category(
            "Unknown Category"
        )

        self.assertEqual(activities, [])

    def test_get_activity_by_id(self):
        activity = self.activity_manager.get_activity(1)

        self.assertIsNotNone(activity)
        self.assertEqual(activity["title"], "5-4-3-2-1")

    def test_invalid_activity_id_returns_none(self):
        activity = self.activity_manager.get_activity(999)

        self.assertIsNone(activity)

    def test_save_and_get_completion(self):
        self.activity_manager.save_completion(1, 1)

        completions = self.activity_manager.get_user_completion(1)

        self.assertEqual(len(completions), 1)
        self.assertEqual(completions[0][0], 1)

    def test_completions_are_separated_by_user(self):
        self.activity_manager.save_completion(1, 1)

        user_one_completions = (
            self.activity_manager.get_user_completion(1)
        )
        user_two_completions = (
            self.activity_manager.get_user_completion(2)
        )

        self.assertEqual(len(user_one_completions), 1)
        self.assertEqual(user_two_completions, [])

    def test_dashboard_returns_no_activities_without_check_ins(self):
        dashboard = Dashboard(
            self.database,
            user_id=1,
            activity_manager=self.activity_manager
        )

        result = dashboard.get_recommended_activities()

        self.assertEqual(result, [])

    def test_dashboard_recommends_activities_from_lowest_category(self):
        check_in_id = self.database.create_check_in(1)

        self.database.save_total_score(check_in_id, 20.0)
        self.database.save_category_score(
            check_in_id,
            "Emotional Well-Being",
            2.0
        )

        dashboard = Dashboard(
            self.database,
            user_id=1,
            activity_manager=self.activity_manager
        )

        result = dashboard.get_recommended_activities()

        self.assertEqual(len(result), 1)
        self.assertEqual(
            result[0]["category"],
            "Emotional Well-Being"
        )
        self.assertEqual(
            result[0]["activity"]["title"],
            "5-4-3-2-1"
        )

if __name__ == "__main__":
    unittest.main()

