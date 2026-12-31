
import tempfile
import unittest
from datetime import date, timedelta
from pathlib import Path

from database import Database
from habits import HabitTracker, goal_day

TODAY = date(2026, 11, 24)

def days_ago(n):
    return TODAY - timedelta(days = n)

class TestHabitTracker(unittest.TestCase):

    def setUp(self):
        self.temp_dir = tempfile.TemporaryDirectory()
        self.database = Database(str(Path(self.temp_dir.name) / "test_habits.db"))
        self.tracker = HabitTracker(self.database)
        self.user_id = 1
        self.other_user_id = 2

    def tearDown(self):
        self.temp_dir.cleanup()

    def test_add_goal_shows_in_active_goals(self):
        habit_id = self.tracker.add_goal(self.user_id, "  Drink water  ",
                                         today = TODAY)
        self.assertEqual(
            self.tracker.get_active_goals(self.user_id),
            [{"habit_id": habit_id, "name": "Drink water", "category": None,
              "times_per_day": None, "duration_days": None,
              "date_created": TODAY}]
        )

    def test_add_goal_with_details(self):
        self.tracker.add_goal(self.user_id, "Drink water",
                              category = "Healthy Habits",
                              times_per_day = " 8 ", duration_days = "3")
        goal = self.tracker.get_active_goals(self.user_id)[0]
        self.assertEqual(goal["category"], "Healthy Habits")
        self.assertEqual(goal["times_per_day"], 8)
        self.assertEqual(goal["duration_days"], 3)

    def test_blank_details_are_saved_as_none(self):
        self.tracker.add_goal(self.user_id, "Drink water", category = "",
                              times_per_day = "   ", duration_days = "")
        goal = self.tracker.get_active_goals(self.user_id)[0]
        self.assertIsNone(goal["category"])
        self.assertIsNone(goal["times_per_day"])
        self.assertIsNone(goal["duration_days"])

    def test_invalid_details_are_rejected(self):
        bad_details = [
            {"category": "Not a category"},
            {"times_per_day": "eight"},
            {"times_per_day": 0},
            {"times_per_day": 51},
            {"duration_days": "2.5"},
            {"duration_days": -3},
            {"duration_days": 0},
            {"duration_days": 8},
        ]
        for details in bad_details:
            with self.assertRaises(ValueError):
                self.tracker.add_goal(self.user_id, "Drink water", **details)
        self.assertEqual(self.tracker.get_active_goals(self.user_id), [])

    def test_update_goal_changes_name_and_details(self):
        habit_id = self.tracker.add_goal(self.user_id, "Drink water",
                                         times_per_day = 6, duration_days = 5)
        self.assertTrue(self.tracker.update_goal(
            self.user_id, habit_id, "Drink more water",
            category = "Physical Well-Being", times_per_day = "8",
            duration_days = ""
        ))
        goal = self.tracker.get_active_goals(self.user_id)[0]
        self.assertEqual(goal["name"], "Drink more water")
        self.assertEqual(goal["category"], "Physical Well-Being")
        self.assertEqual(goal["times_per_day"], 8)
        self.assertIsNone(goal["duration_days"])

    def test_cannot_update_another_users_goal(self):
        habit_id = self.tracker.add_goal(self.user_id, "Drink water")
        self.assertFalse(self.tracker.update_goal(
            self.other_user_id, habit_id, "Hacked", times_per_day = 3))
        goal = self.tracker.get_active_goals(self.user_id)[0]
        self.assertEqual(goal["name"], "Drink water")
        self.assertIsNone(goal["times_per_day"])

    def test_goal_day_counts_from_the_day_it_was_created(self):
        self.tracker.add_goal(self.user_id, "Drink water", today = days_ago(3),
                              duration_days = 7)
        goal = self.tracker.get_active_goals(self.user_id, TODAY)[0]
        self.assertEqual(goal_day(goal, days_ago(3)), 1)
        self.assertEqual(goal_day(goal, TODAY), 4)

    def test_three_day_goal_shows_for_three_days_then_finishes(self):
        self.tracker.add_goal(self.user_id, "Gym", today = TODAY,
                              duration_days = 3)
        for offset, expected_day in [(0, 1), (1, 2), (2, 3)]:
            day = TODAY + timedelta(days = offset)
            goals = self.tracker.get_active_goals(self.user_id, day)
            self.assertEqual(len(goals), 1)
            self.assertEqual(goal_day(goals[0], day), expected_day)

        self.assertEqual(
            self.tracker.get_active_goals(self.user_id, TODAY + timedelta(days = 3)),
            []
        )

    def test_goal_with_no_end_keeps_showing(self):
        self.tracker.add_goal(self.user_id, "Drink water", today = days_ago(100))
        self.assertEqual(len(self.tracker.get_active_goals(self.user_id, TODAY)), 1)

    def test_finished_goal_cannot_be_checked_off(self):
        habit_id = self.tracker.add_goal(self.user_id, "Gym", today = days_ago(3),
                                         duration_days = 3)
        self.assertTrue(self.tracker.check_off(self.user_id, habit_id, days_ago(1)))
        self.assertFalse(self.tracker.check_off(self.user_id, habit_id, TODAY))

    def test_finished_goal_stays_in_history(self):
        habit_id = self.tracker.add_goal(self.user_id, "Gym", today = days_ago(4),
                                         duration_days = 3)
        for n in [4, 2]:
            self.tracker.check_off(self.user_id, habit_id, days_ago(n))

        per_goal = self.tracker.get_goal_completion(self.user_id, 7, today = TODAY)
        self.assertEqual(len(per_goal), 1)
        self.assertTrue(per_goal[0]["finished"])
        self.assertFalse(per_goal[0]["active"])
        self.assertEqual(per_goal[0]["completed"], 2)
        self.assertEqual(per_goal[0]["total"], 3)

        daily = self.tracker.get_daily_completion(self.user_id, 7, today = TODAY)
        self.assertEqual([row["date"] for row in daily],
                         [days_ago(n).isoformat() for n in [2, 3, 4]])

    def test_running_goal_is_not_marked_finished(self):
        self.tracker.add_goal(self.user_id, "Gym", today = TODAY, duration_days = 3)
        per_goal = self.tracker.get_goal_completion(self.user_id, 7, today = TODAY)
        self.assertTrue(per_goal[0]["active"])
        self.assertFalse(per_goal[0]["finished"])

    def test_name_can_be_reused_after_goal_finishes(self):
        self.tracker.add_goal(self.user_id, "Gym", today = days_ago(5),
                              duration_days = 3)
        self.tracker.add_goal(self.user_id, "Gym", duration_days = 3)
        self.assertEqual(len(self.tracker.get_active_goals(self.user_id)), 1)

    def test_old_database_gets_detail_columns(self):
        import sqlite3
        path = str(Path(self.temp_dir.name) / "old.db")
        connection = sqlite3.connect(path)
        connection.execute("""
            CREATE TABLE habits(
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                user_id INTEGER NOT NULL,
                name TEXT NOT NULL,
                active INTEGER NOT NULL DEFAULT 1,
                date_created TEXT NOT NULL,
                date_removed TEXT
            )
        """)
        connection.execute("""
            INSERT INTO habits (user_id, name, date_created)
            VALUES (1, 'Old goal', '2026-11-01')
        """)
        connection.commit()
        connection.close()

        tracker = HabitTracker(Database(path))
        goal = tracker.get_active_goals(1)[0]
        self.assertEqual(goal["name"], "Old goal")
        self.assertIsNone(goal["category"])
        self.assertIsNone(goal["times_per_day"])
        tracker.add_goal(1, "New goal", times_per_day = 2, duration_days = 7)
        new_goal = tracker.get_active_goals(1)[1]
        self.assertEqual(new_goal["times_per_day"], 2)
        self.assertEqual(new_goal["duration_days"], 7)

    def test_add_goal_rejects_empty_long_and_duplicate_names(self):
        self.tracker.add_goal(self.user_id, "Drink water")
        for bad_name in ["", "   ", "x" * 51, "drink WATER"]:
            with self.assertRaises(ValueError):
                self.tracker.add_goal(self.user_id, bad_name)
        self.assertEqual(len(self.tracker.get_active_goals(self.user_id)), 1)

    def test_same_name_allowed_for_different_users(self):
        self.tracker.add_goal(self.user_id, "Drink water")
        self.tracker.add_goal(self.other_user_id, "Drink water")
        self.assertEqual(len(self.tracker.get_active_goals(self.other_user_id)), 1)

    def test_rename_goal(self):
        habit_id = self.tracker.add_goal(self.user_id, "Drink water")
        self.assertTrue(self.tracker.rename_goal(self.user_id, habit_id, "Drink 8 glasses"))
        self.assertEqual(self.tracker.get_active_goals(self.user_id)[0]["name"],
                         "Drink 8 glasses")

    def test_rename_to_own_name_with_different_case_is_allowed(self):
        habit_id = self.tracker.add_goal(self.user_id, "drink water")
        self.assertTrue(self.tracker.rename_goal(self.user_id, habit_id, "Drink Water"))

    def test_rename_rejects_name_of_another_goal(self):
        self.tracker.add_goal(self.user_id, "Drink water")
        sleep_id = self.tracker.add_goal(self.user_id, "Sleep 7 hours")
        with self.assertRaises(ValueError):
            self.tracker.rename_goal(self.user_id, sleep_id, "Drink water")

    def test_cannot_rename_or_remove_another_users_goal(self):
        habit_id = self.tracker.add_goal(self.user_id, "Drink water")
        self.assertFalse(self.tracker.rename_goal(self.other_user_id, habit_id, "Hacked"))
        self.assertFalse(self.tracker.remove_goal(self.other_user_id, habit_id))
        self.assertEqual(self.tracker.get_active_goals(self.user_id)[0]["name"],
                         "Drink water")

    def test_remove_goal_hides_it_but_keeps_history(self):
        habit_id = self.tracker.add_goal(self.user_id, "Drink water", today = days_ago(3))
        self.tracker.check_off(self.user_id, habit_id, days_ago(2))
        self.assertTrue(self.tracker.remove_goal(self.user_id, habit_id, today = TODAY))

        self.assertEqual(self.tracker.get_active_goals(self.user_id), [])
        per_goal = self.tracker.get_goal_completion(self.user_id, 7, today = TODAY)
        self.assertEqual(len(per_goal), 1)
        self.assertFalse(per_goal[0]["active"])
        self.assertEqual(per_goal[0]["completed"], 1)
        self.assertEqual(per_goal[0]["total"], 3)

    def test_check_off_and_uncheck(self):
        habit_id = self.tracker.add_goal(self.user_id, "Drink water")
        self.assertTrue(self.tracker.check_off(self.user_id, habit_id))
        self.assertEqual(self.tracker.get_checked_goal_ids(self.user_id), {habit_id})

        self.assertTrue(self.tracker.uncheck(self.user_id, habit_id))
        self.assertEqual(self.tracker.get_checked_goal_ids(self.user_id), set())

    def test_check_off_twice_counts_once(self):
        habit_id = self.tracker.add_goal(self.user_id, "Drink water", today = TODAY)
        self.tracker.check_off(self.user_id, habit_id, TODAY)
        self.tracker.check_off(self.user_id, habit_id, TODAY)
        daily = self.tracker.get_daily_completion(self.user_id, 1, today = TODAY)
        self.assertEqual(daily[0]["completed"], 1)

    def test_check_offs_survive_a_new_tracker(self):
        habit_id = self.tracker.add_goal(self.user_id, "Drink water")
        self.tracker.check_off(self.user_id, habit_id)
        reloaded = HabitTracker(self.database)
        self.assertEqual(reloaded.get_checked_goal_ids(self.user_id), {habit_id})

    def test_cannot_check_off_another_users_goal(self):
        habit_id = self.tracker.add_goal(self.user_id, "Drink water")
        self.assertFalse(self.tracker.check_off(self.other_user_id, habit_id))
        self.assertEqual(self.tracker.get_checked_goal_ids(self.other_user_id), set())
        self.assertEqual(self.tracker.get_checked_goal_ids(self.user_id), set())

    def test_cannot_check_off_removed_goal(self):
        habit_id = self.tracker.add_goal(self.user_id, "Drink water")
        self.tracker.remove_goal(self.user_id, habit_id)
        self.assertFalse(self.tracker.check_off(self.user_id, habit_id))

    def test_daily_completion_percent(self):
        water = self.tracker.add_goal(self.user_id, "Drink water", today = days_ago(1))
        self.tracker.add_goal(self.user_id, "Sleep 7 hours", today = days_ago(1))
        self.tracker.check_off(self.user_id, water, days_ago(1))
        self.tracker.check_off(self.user_id, water, TODAY)

        daily = self.tracker.get_daily_completion(self.user_id, 7, today = TODAY)
        self.assertEqual([row["date"] for row in daily],
                         [TODAY.isoformat(), days_ago(1).isoformat()])
        self.assertEqual(daily[0]["completed"], 1)
        self.assertEqual(daily[0]["total"], 2)
        self.assertEqual(daily[0]["percent"], 50.0)

    def test_daily_completion_respects_range(self):
        habit_id = self.tracker.add_goal(self.user_id, "Drink water", today = days_ago(40))
        self.tracker.check_off(self.user_id, habit_id, days_ago(35))

        self.assertEqual(len(self.tracker.get_daily_completion(self.user_id, 7, today = TODAY)), 7)
        self.assertEqual(len(self.tracker.get_daily_completion(self.user_id, 30, today = TODAY)), 30)
        all_time = self.tracker.get_daily_completion(self.user_id, None, today = TODAY)
        self.assertEqual(len(all_time), 41)
        self.assertEqual(sum(row["completed"] for row in all_time), 1)

    def test_goal_only_counts_days_it_existed(self):
        habit_id = self.tracker.add_goal(self.user_id, "Drink water", today = days_ago(2))
        self.tracker.check_off(self.user_id, habit_id, days_ago(2))
        self.tracker.check_off(self.user_id, habit_id, TODAY)

        per_goal = self.tracker.get_goal_completion(self.user_id, 30, today = TODAY)
        self.assertEqual(per_goal[0]["total"], 3)
        self.assertEqual(per_goal[0]["completed"], 2)
        self.assertEqual(per_goal[0]["percent"], 66.7)

    def test_history_is_separate_per_user(self):
        habit_id = self.tracker.add_goal(self.user_id, "Drink water")
        self.tracker.check_off(self.user_id, habit_id)
        self.assertEqual(self.tracker.get_daily_completion(self.other_user_id), [])
        self.assertEqual(self.tracker.get_goal_completion(self.other_user_id), [])
        self.assertEqual(self.tracker.get_streak(self.other_user_id), 0)

    def test_no_goals_gives_empty_history(self):
        self.assertEqual(self.tracker.get_daily_completion(self.user_id, None), [])
        self.assertEqual(self.tracker.get_goal_completion(self.user_id, None), [])

    def test_streak_counts_days_in_a_row(self):
        habit_id = self.tracker.add_goal(self.user_id, "Drink water", today = days_ago(10))
        for n in [0, 1, 2, 4]:
            self.tracker.check_off(self.user_id, habit_id, days_ago(n))
        self.assertEqual(self.tracker.get_streak(self.user_id, today = TODAY), 3)

    def test_streak_still_counts_if_today_not_done_yet(self):
        habit_id = self.tracker.add_goal(self.user_id, "Drink water", today = days_ago(10))
        for n in [1, 2]:
            self.tracker.check_off(self.user_id, habit_id, days_ago(n))
        self.assertEqual(self.tracker.get_streak(self.user_id, today = TODAY), 2)

    def test_streak_breaks_after_a_missed_day(self):
        habit_id = self.tracker.add_goal(self.user_id, "Drink water", today = days_ago(10))
        self.tracker.check_off(self.user_id, habit_id, days_ago(2))
        self.assertEqual(self.tracker.get_streak(self.user_id, today = TODAY), 0)

    def test_streak_keeps_days_from_removed_goals(self):
        habit_id = self.tracker.add_goal(self.user_id, "Drink water", today = days_ago(10))
        self.tracker.check_off(self.user_id, habit_id, days_ago(1))
        self.tracker.check_off(self.user_id, habit_id, TODAY)
        self.tracker.remove_goal(self.user_id, habit_id, today = TODAY)
        self.assertEqual(self.tracker.get_streak(self.user_id, today = TODAY), 2)

if __name__ == "__main__":
    unittest.main()
