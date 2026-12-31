

import sqlite3
from datetime import date, timedelta

from Mentalhealth_resources import CATEGORY_TOPICS

TIME_RANGES = {
    "Last 7 days": 7,
    "Last 30 days": 30,
    "All time": None,
}

MAX_GOAL_NAME_LENGTH = 50
MAX_TIMES_PER_DAY = 50
MAX_DURATION_DAYS = 7

CATEGORIES = list(CATEGORY_TOPICS)

def clean_text(value):
    """Strip optional text; empty means not given (None)."""
    value = (value or "").strip()
    return value or None

def to_number(value, label, maximum):
    """Turn an optional whole number (int or typed text) into an int.
    Empty means not given (None). Raises ValueError with a friendly message."""
    if value is None or str(value).strip() == "":
        return None
    try:
        number = int(str(value).strip())
    except ValueError:
        raise ValueError(f"{label} must be a whole number.")
    if not 1 <= number <= maximum:
        raise ValueError(f"{label} must be between 1 and {maximum}.")
    return number

def goal_day(goal, today = None):
    """Which day of the goal today is: 1 on the day it was created."""
    return (to_date(today) - goal["date_created"]).days + 1

def goal_is_running(goal, today = None):
    """A goal with a number of days only shows until its last day.
    e.g. 3 days set today: shows today (day 1), tomorrow (day 2) and the
    day after (day 3), then it's finished."""
    if not goal["duration_days"]:
        return True
    return goal_day(goal, today) <= goal["duration_days"]

def to_date(day):
    """Accept a date, an ISO date string, or None (today)."""
    if day is None:
        return date.today()
    if isinstance(day, str):
        return date.fromisoformat(day)
    return day

class HabitTracker:
    def __init__(self, database):
        self.database = database
        self.create_habits_table()
        self.create_habit_checks_table()

    def connect(self):
        return sqlite3.connect(self.database.filename)

    def create_habits_table(self):
        connection = self.connect()
        connection.execute("""
            CREATE TABLE IF NOT EXISTS habits(
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                user_id INTEGER NOT NULL,
                name TEXT NOT NULL,
                active INTEGER NOT NULL DEFAULT 1,
                date_created TEXT NOT NULL,
                date_removed TEXT,
                category TEXT,
                times_per_day INTEGER,
                duration_days INTEGER,
                FOREIGN KEY (user_id) REFERENCES users(id)
            )
        """)

        new_columns = [
            ("category", "TEXT"),
            ("times_per_day", "INTEGER"),
            ("duration_days", "INTEGER"),
        ]
        for column, column_type in new_columns:
            try:
                connection.execute(
                    f"ALTER TABLE habits ADD COLUMN {column} {column_type}")
            except sqlite3.OperationalError:
                pass

        connection.commit()
        connection.close()

    def create_habit_checks_table(self):
        connection = self.connect()
        connection.execute("""
            CREATE TABLE IF NOT EXISTS habit_checks(
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                habit_id INTEGER NOT NULL,
                user_id INTEGER NOT NULL,
                date_checked TEXT NOT NULL,
                UNIQUE (habit_id, date_checked),
                FOREIGN KEY (habit_id) REFERENCES habits(id),
                FOREIGN KEY (user_id) REFERENCES users(id)
            )
        """)
        connection.commit()
        connection.close()

    def validate_goal_name(self, user_id, name, habit_id = None):
        """Return (is_valid, error_message) for a goal name.
        habit_id is the goal being renamed, so it doesn't clash with itself."""
        name = (name or "").strip()

        if not name:
            return False, "Please enter a name for your goal."

        if len(name) > MAX_GOAL_NAME_LENGTH:
            return False, (f"Goal names can be at most "
                           f"{MAX_GOAL_NAME_LENGTH} characters.")

        for goal in self.get_active_goals(user_id):
            if (goal["name"].lower() == name.lower()
                    and goal["habit_id"] != habit_id):
                return False, "You already have a goal with that name."

        return True, ""

    def clean_goal_details(self, category, times_per_day, duration_days):
        """Check the optional goal details and return them cleaned up as
        (category, times_per_day, duration_days). Raises ValueError."""
        category = clean_text(category)
        if category is not None and category not in CATEGORIES:
            raise ValueError("Please pick a category from the list.")

        times_per_day = to_number(times_per_day, "Times a day",
                                  MAX_TIMES_PER_DAY)
        duration_days = to_number(duration_days, "Number of days",
                                  MAX_DURATION_DAYS)
        return category, times_per_day, duration_days

    def add_goal(self, user_id, name, today = None, category = None,
                 times_per_day = None, duration_days = None):
        """Create a new goal for the user and return its id.
        category, times_per_day and duration_days are optional details
        (shown as labels; a goal is still one checkbox a day).
        Raises ValueError if anything is not valid."""
        is_valid, error = self.validate_goal_name(user_id, name)
        if not is_valid:
            raise ValueError(error)
        details = self.clean_goal_details(category, times_per_day, duration_days)

        connection = self.connect()
        cursor = connection.execute("""
            INSERT INTO habits
                (user_id, name, date_created, category,
                 times_per_day, duration_days)
            VALUES (?, ?, ?, ?, ?, ?)
        """, (user_id, name.strip(), to_date(today).isoformat(), *details))
        habit_id = cursor.lastrowid
        connection.commit()
        connection.close()
        return habit_id

    def update_goal(self, user_id, habit_id, name, category = None,
                    times_per_day = None, duration_days = None):
        """Change a goal's name and details. Return True if a row was updated.
        Raises ValueError if anything is not valid."""
        is_valid, error = self.validate_goal_name(user_id, name, habit_id)
        if not is_valid:
            raise ValueError(error)
        details = self.clean_goal_details(category, times_per_day, duration_days)

        connection = self.connect()
        cursor = connection.execute("""
            UPDATE habits
            SET name = ?, category = ?, times_per_day = ?, duration_days = ?
            WHERE id = ? AND user_id = ? AND active = 1
        """, (name.strip(), *details, habit_id, user_id))
        connection.commit()
        connection.close()
        return cursor.rowcount == 1

    def rename_goal(self, user_id, habit_id, new_name):
        """Change a goal's name. Return True if a row was updated.
        Raises ValueError if the name is not valid."""
        is_valid, error = self.validate_goal_name(user_id, new_name, habit_id)
        if not is_valid:
            raise ValueError(error)

        connection = self.connect()
        cursor = connection.execute("""
            UPDATE habits
            SET name = ?
            WHERE id = ? AND user_id = ? AND active = 1
        """, (new_name.strip(), habit_id, user_id))
        connection.commit()
        connection.close()
        return cursor.rowcount == 1

    def remove_goal(self, user_id, habit_id, today = None):
        """Hide a goal but keep its check-off history (soft delete)."""
        connection = self.connect()
        cursor = connection.execute("""
            UPDATE habits
            SET active = 0, date_removed = ?
            WHERE id = ? AND user_id = ? AND active = 1
        """, (to_date(today).isoformat(), habit_id, user_id))
        connection.commit()
        connection.close()
        return cursor.rowcount == 1

    def get_active_goals(self, user_id, today = None):
        """Return the user's current goals as a list of dicts:
        [{"habit_id": 1, "name": "Drink water", "category": "Healthy Habits",
          "times_per_day": 8, "duration_days": 30,
          "date_created": date(2026, 11, 20)}, ...]
        Details that weren't given are None.
        """
        connection = self.connect()
        rows = connection.execute("""
            SELECT id, name, category, times_per_day, duration_days,
                   date_created
            FROM habits
            WHERE user_id = ? AND active = 1
            ORDER BY id
        """, (user_id,)).fetchall()
        connection.close()
        goals = [{
            "habit_id": row[0],
            "name": row[1],
            "category": row[2],
            "times_per_day": row[3],
            "duration_days": row[4],
            "date_created": date.fromisoformat(row[5]),
        } for row in rows]

        return [goal for goal in goals if goal_is_running(goal, today)]

    def get_all_goals(self, user_id, today = None):
        """Return every goal, including removed and finished ones
        (for history views).

        date_removed is the first day the goal no longer counts: the day it
        was removed, or the day after its last day if it had a number of days.
        """
        connection = self.connect()
        rows = connection.execute("""
            SELECT id, name, active, date_created, date_removed, duration_days
            FROM habits
            WHERE user_id = ?
            ORDER BY id
        """, (user_id,)).fetchall()
        connection.close()

        goals = []
        for row in rows:
            date_created = date.fromisoformat(row[3])
            date_removed = date.fromisoformat(row[4]) if row[4] else None
            duration_days = row[5]

            finished = False
            if duration_days:
                date_ended = date_created + timedelta(days = duration_days)
                if date_removed is None or date_ended < date_removed:
                    date_removed = date_ended
                    finished = date_ended <= to_date(today)

            goals.append({
                "habit_id": row[0],
                "name": row[1],
                "active": bool(row[2]) and not finished,
                "finished": finished,
                "date_created": date_created,
                "date_removed": date_removed,
            })

        return sorted(goals, key = lambda goal: not goal["active"])

    def check_off(self, user_id, habit_id, day = None):
        """Mark a goal complete for a day (defaults to today).
        Return True if the goal belongs to the user and is now checked.
        Removed goals and goals whose days are over can't be checked."""
        current = self.get_active_goals(user_id, day)
        if not any(goal["habit_id"] == habit_id for goal in current):
            return False

        connection = self.connect()
        connection.execute("""
            INSERT OR IGNORE INTO habit_checks (habit_id, user_id, date_checked)
            VALUES (?, ?, ?)
        """, (habit_id, user_id, to_date(day).isoformat()))
        connection.commit()
        connection.close()
        return True

    def uncheck(self, user_id, habit_id, day = None):
        """Undo a check-off for a day (defaults to today).
        Return True if a check-off was removed."""
        connection = self.connect()
        cursor = connection.execute("""
            DELETE FROM habit_checks
            WHERE habit_id = ? AND user_id = ? AND date_checked = ?
        """, (habit_id, user_id, to_date(day).isoformat()))
        connection.commit()
        connection.close()
        return cursor.rowcount == 1

    def get_checked_goal_ids(self, user_id, day = None):
        """Return the set of habit ids checked off on a day (defaults to today).
        Used to restore the checkboxes when the user logs back in."""
        connection = self.connect()
        rows = connection.execute("""
            SELECT habit_id
            FROM habit_checks
            WHERE user_id = ? AND date_checked = ?
        """, (user_id, to_date(day).isoformat())).fetchall()
        connection.close()
        return {row[0] for row in rows}

    def get_checks_between(self, user_id, start, end):
        """Return a set of (habit_id, date) check-offs from start to end."""
        connection = self.connect()
        rows = connection.execute("""
            SELECT habit_id, date_checked
            FROM habit_checks
            WHERE user_id = ? AND date_checked BETWEEN ? AND ?
        """, (user_id, start.isoformat(), end.isoformat())).fetchall()
        connection.close()
        return {(row[0], date.fromisoformat(row[1])) for row in rows}

    def get_range_start(self, goals, days, today):
        """First day of the selected range. All time starts at the first goal."""
        if days is None:
            return min(goal["date_created"] for goal in goals)
        return today - timedelta(days = days - 1)

    @staticmethod
    def goal_existed_on(goal, day):
        if goal["date_created"] > day:
            return False
        return goal["date_removed"] is None or goal["date_removed"] > day

    def get_daily_completion(self, user_id, days = 7, today = None):
        """Return the % of goals completed for each day in the range,
        newest first:
        [{"date": "2026-11-14", "completed": 2, "total": 3, "percent": 66.7}, ...]

        days = None means all time. Days with no goals are skipped.
        """
        today = to_date(today)
        goals = self.get_all_goals(user_id, today)
        if not goals:
            return []

        start = self.get_range_start(goals, days, today)
        checks = self.get_checks_between(user_id, start, today)

        results = []
        day = today
        while day >= start:
            existing = [goal for goal in goals if self.goal_existed_on(goal, day)]
            if existing:
                completed = sum(
                    1 for goal in existing if (goal["habit_id"], day) in checks
                )
                results.append({
                    "date": day.isoformat(),
                    "completed": completed,
                    "total": len(existing),
                    "percent": round(completed / len(existing) * 100, 1),
                })
            day -= timedelta(days = 1)

        return results

    def get_goal_completion(self, user_id, days = 7, today = None):
        """Return the % of days each goal was completed in the range:
        [{"habit_id": 1, "name": "Drink water", "active": True,
          "finished": False, "completed": 5, "total": 7, "percent": 71.4}, ...]

        Removed and finished goals are included for the days they existed.
        """
        today = to_date(today)
        goals = self.get_all_goals(user_id, today)
        if not goals:
            return []

        start = self.get_range_start(goals, days, today)
        checks = self.get_checks_between(user_id, start, today)

        results = []
        for goal in goals:
            first = max(start, goal["date_created"])
            last = today
            if goal["date_removed"] is not None:
                last = min(today, goal["date_removed"] - timedelta(days = 1))
            if first > last:
                continue

            total = (last - first).days + 1
            completed = sum(
                1 for habit_id, day in checks
                if habit_id == goal["habit_id"] and first <= day <= last
            )
            results.append({
                "habit_id": goal["habit_id"],
                "name": goal["name"],
                "active": goal["active"],
                "finished": goal["finished"],
                "completed": completed,
                "total": total,
                "percent": round(completed / total * 100, 1),
            })

        return results

    def get_streak(self, user_id, today = None):
        """Return the number of days in a row (ending today, or yesterday if
        today has no check-offs yet) with at least one goal completed."""
        today = to_date(today)

        connection = self.connect()
        rows = connection.execute("""
            SELECT DISTINCT date_checked
            FROM habit_checks
            WHERE user_id = ? AND date_checked <= ?
        """, (user_id, today.isoformat())).fetchall()
        connection.close()

        checked_days = {date.fromisoformat(row[0]) for row in rows}

        day = today if today in checked_days else today - timedelta(days = 1)
        streak = 0
        while day in checked_days:
            streak += 1
            day -= timedelta(days = 1)
        return streak
