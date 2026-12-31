
import sqlite3
import tempfile
import unittest
from pathlib import Path

from database import Database
from dashboard import Dashboard

class TestProfile(unittest.TestCase):

    def setUp(self):
        self.temp_dir = tempfile.TemporaryDirectory()
        self.database = Database(str(Path(self.temp_dir.name) / "test_profile.db"))

        connection = sqlite3.connect(self.database.filename)
        connection.execute("""
            CREATE TABLE users(
                id INTEGER PRIMARY KEY,
                username TEXT NOT NULL UNIQUE,
                password TEXT NOT NULL
            )
        """)
        cursor = connection.execute(
            "INSERT INTO users(username, password) VALUES('khizer', 'pw')"
        )
        self.user_id = cursor.lastrowid
        connection.commit()
        connection.close()

        self.dashboard = Dashboard(self.database, self.user_id)

    def tearDown(self):
        self.temp_dir.cleanup()

    def test_get_username(self):
        self.assertEqual(self.dashboard.get_username(), "khizer")

    def test_unknown_user_returns_none(self):
        self.assertIsNone(self.database.get_username(999))

    def test_missing_users_table_returns_none(self):
        other_database = Database(str(Path(self.temp_dir.name) / "empty.db"))

        self.assertIsNone(other_database.get_username(1))

    def test_past_check_ins_only_show_this_user(self):
        my_check_in = self.database.create_check_in(self.user_id)
        self.database.save_total_score(my_check_in, 3.5)

        other_check_in = self.database.create_check_in(self.user_id + 1)
        self.database.save_total_score(other_check_in, 2.0)

        history = self.dashboard.get_score_history()

        self.assertEqual(len(history), 1)
        self.assertEqual(history[0]["check_in_id"], my_check_in)

if __name__ == "__main__":
    unittest.main()
