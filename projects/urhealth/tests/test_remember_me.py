
import tempfile
import unittest
from pathlib import Path

from database import Database
from login import (
    save_remembered_login,
    get_remembered_user,
    clear_remembered_login,
    save_last_username,
    get_last_username
)


class TestRememberMe(unittest.TestCase):

    def setUp(self):
        self.temp_dir = tempfile.TemporaryDirectory()
        self.database = Database(str(Path(self.temp_dir.name) / "test_remember.db"))
        self.remember_file = Path(self.temp_dir.name) / "remember_me.txt"


    def tearDown(self):
        self.temp_dir.cleanup()


    def test_no_file_returns_none(self):
        self.assertIsNone(get_remembered_user(self.database, self.remember_file))


    def test_saved_login_is_remembered(self):
        save_remembered_login(self.database, 7, self.remember_file)

        self.assertEqual(get_remembered_user(self.database, self.remember_file), 7)


    def test_file_does_not_contain_user_id(self):
        save_remembered_login(self.database, 7, self.remember_file)

        self.assertNotEqual(self.remember_file.read_text().strip(), "7")


    def test_unknown_token_returns_none(self):
        self.remember_file.write_text("not-a-real-token")

        self.assertIsNone(get_remembered_user(self.database, self.remember_file))


    def test_clear_forgets_login(self):
        save_remembered_login(self.database, 7, self.remember_file)
        clear_remembered_login(self.database, self.remember_file)

        self.assertFalse(self.remember_file.exists())
        self.assertIsNone(get_remembered_user(self.database, self.remember_file))


    def test_no_last_username_returns_none(self):
        last_user_file = Path(self.temp_dir.name) / "last_user.txt"

        self.assertIsNone(get_last_username(last_user_file))


    def test_last_username_is_saved(self):
        last_user_file = Path(self.temp_dir.name) / "last_user.txt"
        save_last_username("khizer", last_user_file)

        self.assertEqual(get_last_username(last_user_file), "khizer")


if __name__ == "__main__":
    unittest.main()
