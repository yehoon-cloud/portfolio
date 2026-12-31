

import tempfile
import unittest
from pathlib import Path
from datetime import date

from database import Database
from dashboard import Dashboard
from questions import Question
from response import CheckInResponse

class TestDashboard(unittest.TestCase):

    def setUp(self):
        self.temp_dir = tempfile.TemporaryDirectory()
        db_path = Path(self.temp_dir.name) / "test_dashboard.db"

        self.database = Database(str(db_path))
        self.dashboard = Dashboard(self.database)

    def tearDown(self):
        self.temp_dir.cleanup()

    def test_latest_summary_returns_none_when_no_check_ins_exist(self):
        result = self.dashboard.get_latest_summary()

        self.assertIsNone(result)

    def test_latest_summary_returns_check_in_data(self):
        check_in_id = self.database.create_check_in()

        self.database.save_total_score(check_in_id, 38.0)
        self.database.save_category_score(
            check_in_id,
            "Physical Well-Being",
            4.0
        )

        result = self.dashboard.get_latest_summary()

        self.assertEqual(result["check_in_id"], check_in_id)
        self.assertEqual(result["date"], date.today().isoformat())
        self.assertEqual(result["total_score"], 38.0)
        self.assertEqual(
            result["category_scores"],
            {"Physical Well-Being": 4.0}
        )

    def test_score_history_returns_completed_check_ins(self):
        first_id = self.database.create_check_in()
        second_id = self.database.create_check_in()

        self.database.save_total_score(first_id, 35.0)
        self.database.save_total_score(second_id, 42.0)

        result = self.dashboard.get_score_history()

        self.assertEqual(len(result), 2)
        self.assertEqual(result[0]["check_in_id"], first_id)
        self.assertEqual(result[0]["total_score"], 35.0)
        self.assertEqual(result[1]["check_in_id"], second_id)
        self.assertEqual(result[1]["total_score"], 42.0)

    def test_check_in_details_returns_all_check_in_data(self):
        check_in_id = self.database.create_check_in()

        self.database.save_total_score(check_in_id, 38.0)
        self.database.save_category_score(
            check_in_id,
            "Physical Well-Being",
            4.0
        )

        result = self.dashboard.get_check_in_details(check_in_id)

        self.assertEqual(result["check_in_id"], check_in_id)
        self.assertEqual(result["total_score"], 38.0)
        self.assertEqual(
            result["category_scores"],
            {"Physical Well-Being": 4.0}
        )
        self.assertEqual(result["responses"], [])

    def test_check_in_details_returns_none_for_invalid_id(self):
        result = self.dashboard.get_check_in_details(999)

        self.assertIsNone(result)

    def test_category_history_returns_score_over_time(self):
        first_id = self.database.create_check_in()
        second_id = self.database.create_check_in()

        self.database.save_total_score(first_id, 35.0)
        self.database.save_total_score(second_id, 42.0)

        self.database.save_category_score(
            first_id, "Physical Well-Being", 3.5
        )

        self.database.save_category_score(
            second_id, "Physical Well-Being", 4.0
        )

        result = self.dashboard.get_category_history("Physical Well-Being")

        self.assertEqual(
            result,
            [
                {
                    "date": date.today().isoformat(),
                    "score": 3.5
                },
                {
                    "date": date.today().isoformat(),
                    "score": 4.0
                }
            ]
        )

    def test_category_history_returns_empty_list_for_unknown_category(self):
            result = self.dashboard.get_category_history(
                "Unknown Category"
            )
    
            self.assertEqual(result, [])

    def test_category_averages_returns_average_for_each_category(self):
        first_id = self.database.create_check_in()
        second_id = self.database.create_check_in()

        self.database.save_total_score(first_id, 35.0)
        self.database.save_total_score(second_id, 42.0)

        self.database.save_category_score(
            first_id, "Physical Well-Being", 3.0
        )
        self.database.save_category_score(
            second_id, "Physical Well-Being", 4.0
        )

        self.database.save_category_score(
            first_id, "Emotional Well-Being", 5.0
        )

        result = self.dashboard.get_category_averages()

        self.assertEqual(
            result,
            {
                "Physical Well-Being": 3.5,
                "Emotional Well-Being": 5.0
            }
        )

    def test_category_averages_returns_empty_dictionary_without_check_ins(self):
        result = self.dashboard.get_category_averages()

        self.assertEqual(result, {})

    def test_lowest_categories_returns_categories_in_score_order(self):
        check_in_id = self.database.create_check_in()

        self.database.save_total_score(check_in_id, 35.0)

        self.database.save_category_score(
            check_in_id, "Physical Well-Being", 2.0
        )
        self.database.save_category_score(
            check_in_id, "Emotional Well-Being", 4.0
        )
        self.database.save_category_score(
            check_in_id, "Healthy Habits", 3.0
        )

        result = self.dashboard.get_lowest_categories(limit = 2)

        self.assertEqual(
            result,
            [
                ("Physical Well-Being", 2.0),
                ("Healthy Habits", 3.0)
            ]
        )

    def test_lowest_categories_returns_empty_list_without_data(self):
        result = self.dashboard.get_lowest_categories()

        self.assertEqual(result, [])

    def test_recommendations_return_resources_for_lowest_category(self):
        check_in_id = self.database.create_check_in()

        self.database.save_total_score(check_in_id, 25.0)

        self.database.save_category_score(
            check_in_id, "Emotional Well-Being", 2.0
        )
        self.database.save_category_score(
            check_in_id, "Healthy Habits", 4.0
        )

        result = self.dashboard.get_recommendations(limit = 1)

        self.assertEqual(len(result), 1)
        self.assertEqual(
            result[0]["category"],
            "Emotional Well-Being"
        )
        self.assertEqual(result[0]["score"], 2.0)
        self.assertIn(
            "Resources for stress",
            result[0]["resources"]
        )
        self.assertIn(
            "Resources for anxiety",
            result[0]["resources"]
        )

    def test_recommendations_return_empty_list_without_check_ins(self):
        result = self.dashboard.get_recommendations()

        self.assertEqual(result, [])

    def test_no_check_in_today_returns_false(self):
        self.assertFalse(
            self.dashboard.has_completed_check_in_today()
        )

    def test_completed_check_in_today_returns_true(self):
        check_in_id = self.database.create_check_in()
        self.database.save_total_score(check_in_id, 40.0)

        self.assertTrue(
            self.dashboard.has_completed_check_in_today()
        )

    def test_comparison_options_return_past_check_ins_newest_first(self):
        dashboard = Dashboard(self.database, user_id = 1)

        first_id = self.database.create_check_in(1)
        second_id = self.database.create_check_in(1)
        latest_id = self.database.create_check_in(1)

        self.database.save_total_score(first_id, 35.0)
        self.database.save_total_score(second_id, 42.0)
        self.database.save_total_score(latest_id, 40.0)

        result = dashboard.get_comparison_options()

        self.assertEqual(
            [option["check_in_id"] for option in result],
            [second_id, first_id]
        )

    def test_comparison_options_return_empty_list_with_one_check_in(self):
        dashboard = Dashboard(self.database, user_id = 1)

        check_in_id = self.database.create_check_in(1)
        self.database.save_total_score(check_in_id, 40.0)

        self.assertEqual(dashboard.get_comparison_options(), [])

    def test_survey_comparison_uses_chosen_past_check_in(self):
        dashboard = Dashboard(self.database, user_id = 1)

        first_id = self.database.create_check_in(1)
        second_id = self.database.create_check_in(1)
        latest_id = self.database.create_check_in(1)

        self.database.save_total_score(first_id, 35.0)
        self.database.save_total_score(second_id, 42.0)
        self.database.save_total_score(latest_id, 40.0)

        result = dashboard.get_survey_comparison(first_id)

        self.assertEqual(result["previous_score"], 35.0)
        self.assertEqual(result["latest_score"], 40.0)
        self.assertEqual(result["score_change"], 5.0)

    def test_survey_comparison_defaults_to_previous_check_in(self):
        dashboard = Dashboard(self.database, user_id = 1)

        first_id = self.database.create_check_in(1)
        second_id = self.database.create_check_in(1)

        self.database.save_total_score(first_id, 35.0)
        self.database.save_total_score(second_id, 42.0)

        result = dashboard.get_survey_comparison()

        self.assertEqual(result["previous_score"], 35.0)
        self.assertEqual(result["latest_score"], 42.0)

    def test_survey_comparison_returns_none_for_latest_or_unknown_id(self):
        dashboard = Dashboard(self.database, user_id = 1)

        first_id = self.database.create_check_in(1)
        latest_id = self.database.create_check_in(1)

        self.database.save_total_score(first_id, 35.0)
        self.database.save_total_score(latest_id, 40.0)

        self.assertIsNone(dashboard.get_survey_comparison(latest_id))
        self.assertIsNone(dashboard.get_survey_comparison(9999))

    def test_weekly_category_scores_averages_same_day_check_ins(self):
        dashboard = Dashboard(self.database, user_id = 1)
        physical = Question(1, "Physical Well-Being", "Sleep?", False, "scale")
        emotional = Question(2, "Emotional Well-Being", "Mood?", False, "scale")

        first_id = self.database.create_check_in(1)
        second_id = self.database.create_check_in(1)
        self.database.save_response(first_id, CheckInResponse(physical, 2))
        self.database.save_response(first_id, CheckInResponse(emotional, 5))
        self.database.save_response(second_id, CheckInResponse(physical, 4))
        self.database.save_total_score(first_id, 7.0)
        self.database.save_total_score(second_id, 4.0)

        week = dashboard.get_weekly_category_scores(days = 7, today = date.today())

        self.assertEqual(len(week), 7)
        self.assertEqual(week[-1]["date"], date.today().isoformat())
        self.assertEqual(week[-1]["total"], 5.5)
        self.assertEqual(
            week[-1]["categories"],
            {"Physical Well-Being": 3.0, "Emotional Well-Being": 2.5}
        )
        self.assertTrue(all(day["categories"] is None for day in week[:-1]))
        self.assertTrue(all(day["total"] is None for day in week[:-1]))

    def test_weekly_category_scores_returns_none_for_days_without_check_ins(self):
        dashboard = Dashboard(self.database, user_id = 1)

        week = dashboard.get_weekly_category_scores(days = 7, today = date(2026, 11, 20))

        self.assertTrue(all(day["categories"] is None for day in week))

if __name__ == "__main__":
    unittest.main()
