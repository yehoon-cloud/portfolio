import tempfile
import unittest
from datetime import date
from pathlib import Path

from database import Database
from questions import Question
from response import CheckInResponse


class TestDatabaseReads(unittest.TestCase):
    def setUp(self):
        self.temp_dir = tempfile.TemporaryDirectory()
        db_path = Path(self.temp_dir.name) / "test_urhealth.db"
        self.database = Database(str(db_path))

    def tearDown(self):
        self.temp_dir.cleanup()

    def test_no_check_ins_returns_none_for_latest_and_specific(self):
        self.assertIsNone(self.database.get_latest_check_in())
        self.assertIsNone(self.database.get_check_in(1))

    def test_latest_check_in_returns_most_recent_row(self):
        first_id = self.database.create_check_in()
        second_id = self.database.create_check_in()

        latest = self.database.get_latest_check_in()

        self.assertEqual(latest, (second_id, date.today().isoformat(), None))
        self.assertNotEqual(first_id, second_id)

    def test_get_check_in_returns_requested_row(self):
        check_in_id = self.database.create_check_in()

        result = self.database.get_check_in(check_in_id)

        self.assertEqual(result[0], check_in_id)
        self.assertEqual(result[1], date.today().isoformat())
        self.assertIsNone(result[2])

    def test_no_responses_or_category_scores_returns_empty_lists(self):
        check_in_id = self.database.create_check_in()

        self.assertEqual(self.database.get_responses(check_in_id), [])
        self.assertEqual(self.database.get_category_scores(check_in_id), [])

    def test_reads_saved_responses_and_category_scores(self):
        check_in_id = self.database.create_check_in()
        question = Question(
            1,
            "Emotional Well-Being",
            "How are you feeling today?",
            response_type="scale"
        )
        response = CheckInResponse(question, 4)

        self.database.save_response(check_in_id, response)
        self.database.save_category_score(
            check_in_id,
            "Emotional Well-Being",
            4.0
        )

        self.assertEqual(
            self.database.get_responses(check_in_id),
            [(1, "Emotional Well-Being", "4", 4, date.today().isoformat())]
        )
        self.assertEqual(
            self.database.get_category_scores(check_in_id),
            [("Emotional Well-Being", 4.0)]
        )

    def test_get_all_check_ins_returns_completed_check_ins(self):
        first_id = self.database.create_check_in()
        second_id = self.database.create_check_in()

        self.database.save_total_score(first_id, 38.0)
        self.database.save_total_score(second_id, 41.0)

        result = self.database.get_all_check_ins()

        self.assertEqual(
            result,
            [
                (first_id, date.today().isoformat(), 38.0),
                (second_id, date.today().isoformat(), 41.0)
            ]
        )

    def test_get_all_check_ins_excludes_unfinished_check_ins(self):
        unfinished_id = self.database.create_check_in()

        result = self.database.get_all_check_ins()

        self.assertEqual(result, [])


if __name__ == "__main__":
    unittest.main()
