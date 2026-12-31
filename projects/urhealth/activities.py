import sqlite3
from datetime import date

ACTIVITIES = {
    "Emotional Well-Being":[
        {
            "id": 1,
            "title": "5-4-3-2-1",
            "activity_type": "grounding",
            "description": "Focus on your senses to return to the present moment.",
            "estimated_minutes": 5,
            "difficulty": "Easy",
            "steps": [
                "Identify 5 things you can see.",
                "Identify 4 things you can feel.",
                "Identify 3 things you can hear.",
                "Identify 2 things you can smell.",
                "Identify 1 thing you can taste."
            ]
        }
    ],
    "Healthy Habits": [
        {
            "id": 2,
            "title": "Healthy Habit Reset",
            "description": "Choose one small habit to improve today.",
            "estimated_minutes": 10,
            "difficulty": "Easy",
            "steps": [
                "Choose one habit to focus on.",
                "Set a small achievable goal.",
                "Complete the goal.",
                "Reflect on your progress."
            ]
        }
    ],
    "Physical Well-Being": [
    {
        "id": 3,
        "title": "Short Movement Break",
        "description": "Use gentle movement to refresh your body and energy.",
        "estimated_minutes": 5,
        "difficulty": "Easy",
        "activity_type": "movement",
        "movements": [
            "Five slow squats",
            "Shake out your arms",
            "Walk in place"
        ],
        "steps": [
            "Complete the first selected movement.",
            "Complete the second selected movement.",
            "Complete the last movement."
        ]
    }
    ],

    "Social Support & Safety": [
        {
            "id": 4,
            "title": "Reach Out to Someone",
            "description": "Strengthen your support system with a small connection.",
            "estimated_minutes": 10,
            "difficulty": "Easy",
            "steps": [
                "Think of someone you trust.",
                "Send them a message or call them.",
                "Share how you are feeling.",
                "Thank them for being available."
            ]
        }
    ],

    "Life Balance & Self-Care": [
        {
            "id": 5,
            "title": "Personal Self-Care Check",
            "description": "Take a few minutes to focus on your own needs.",
            "estimated_minutes": 5,
            "difficulty": "Easy",
            "steps": [
                "Identify one thing that is stressing you.",
                "Choose one small way to care for yourself.",
                "Spend a few minutes doing it.",
                "Reflect on whether it helped."
            ]
        }
    ],

    "Mindfulness": [
        {
            "id": 6,
            "title": "Three-Minute Mindfulness Session",
            "description":(
                "A short guided session to help you pause, "
                "notice the present moment, and reset."
            ),
            "estimated_minutes": 3,
            "difficulty": "Easy",
            "duration": 180,
            "activity_type": "mindfulness",
            "steps": [
                "Focus on your breathing.",
                "Notice five things around you.",
                "Observe your thoughts without judging them.",
                "Choose one positive intention."
            ]
        }
    ],
    "Breathing": [
        {
            "id": 7,
            "title": "Box Breathing",
            "description": "A guided breathing exercise using 4 second intervals",
            "estimated_minutes": 1,
            "difficulty": "Easy",
            "activity_type": "breathing"
        }
    ]

}

class ActivityManager:
    def __init__(self, database):
        self.database = database
        self.create_activity_completion_table()
        self.create_activity_step_table()
        self.create_activity_session_table()

    def get_all_activities(self):
        all_activities = []

        for category, activities in ACTIVITIES.items():
            for activity in activities:
                all_activities.append({
                    "category": category,
                    "activity": activity
                })
        return all_activities

    def create_activity_completion_table(self):
        connection = sqlite3.connect(self.database.filename)

        connection.execute("""
            CREATE TABLE IF NOT EXISTS activity_completions(
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                user_id INTEGER NOT NULL,
                activity_id INTEGER NOT NULL,
                date_completed TEXT NOT NULL,
                FOREIGN KEY (user_id) REFERENCES users(id)
            )
        """)

        connection.commit()
        connection.close()

    def get_activities_for_category(self, category):
        return ACTIVITIES.get(category, [])

    def get_activity(self, activity_id):
        for activities in ACTIVITIES.values():
            for activity in activities:
                if activity["id"] == activity_id:
                    return activity
        return None

    def save_completion(self, user_id, activity_id):
        connection = sqlite3.connect(self.database.filename)

        connection.execute("""
            INSERT INTO activity_completions(
                user_id, activity_id, date_completed
            )
            VALUES(?, ?, ?)
        """, (user_id, activity_id, date.today().isoformat()))

        connection.commit()
        connection.close()

    def get_user_completion(self, user_id):
        connection = sqlite3.connect(self.database.filename)

        cursor = connection.execute("""
            SELECT activity_id, date_completed
            FROM activity_completions
            WHERE user_id = ?
            ORDER BY date_completed DESC, id DESC
        """, (user_id,))

        completions = cursor.fetchall()
        connection.close()
        return completions

    def create_activity_step_table(self):
        connection = sqlite3.connect(self.database.filename)
        connection.execute("""
            CREATE TABLE IF NOT EXISTS activity_step_completions(
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                user_id INTEGER NOT NULL,
                activity_id INTEGER NOT NULL,
                step_index INTEGER NOT NULL,
                date_completed TEXT NOT NULL,
                UNIQUE(user_id, activity_id, step_index)
            )
        """)
        connection.commit()
        connection.close()

    def save_step_completion(self, user_id, activity_id, step_index):
        connection = sqlite3.connect(self.database.filename)

        connection.execute("""
            INSERT OR IGNORE INTO activity_step_completions(
                user_id,
                activity_id,
                step_index,
                date_completed
            )VALUES(?, ?, ?, ?)
        """, (
            user_id, activity_id, step_index, date.today().isoformat()
        ))
        connection.commit()
        connection.close()

    def get_completed_steps(self, user_id, activity_id):
        connection = sqlite3.connect(self.database.filename)

        cursor = connection.execute("""
            SELECT step_index
            FROM activity_step_completions
            WHERE user_id = ?
            AND activity_id = ?
        """, (user_id, activity_id))

        completed_steps = {row[0] for row in cursor.fetchall()}

        connection.close()
        return completed_steps

    def create_activity_session_table(self):
        connection = sqlite3.connect(self.database.filename)
        connection.execute("""
            CREATE TABLE IF NOT EXISTS activity_sessions(
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                user_id INTEGER NOT NULL,
                activity_id INTEGER NOT NULL,
                mood_before INTEGER,
                mood_after INTEGER,
                mood_change INTEGER,
                date_started TEXT NOT NULL,
                date_completed TEXT
            )
        """)
        try:
            connection.execute("""
                ALTER TABLE activity_sessions
                ADD COLUMN mood_change INTEGER
            """)
        except sqlite3.OperationalError:
            pass

        connection.commit()
        connection.close()

    def start_activity_session(self, user_id, activity_id, mood_before):
        connection = sqlite3.connect(self.database.filename)

        cursor = connection.execute("""
            INSERT INTO activity_sessions(
                user_id,
                activity_id,
                mood_before,
                date_started
            )
            VALUES(?, ?, ?, ?)
        """, (
            user_id, activity_id, mood_before, date.today().isoformat()
        ))
        session_id = cursor.lastrowid

        connection.commit()
        connection.close()
        return session_id

    def complete_activity_session(self, session_id, mood_after):
        connection = sqlite3.connect(self.database.filename)

        cursor = connection.execute("""
            SELECT mood_before
            FROM activity_sessions
            WHERE id = ?
        """, (session_id,))

        result = cursor.fetchone()

        if result is not None:
            mood_before = result[0]
            mood_change = mood_after - mood_before

            connection.execute("""
                UPDATE activity_sessions
                SET mood_after = ?,
                    mood_change = ?,
                    date_completed = ?
                WHERE id = ?
            """,(
                mood_after,
                mood_change,
                date.today().isoformat(),
                session_id
            ))

        connection.commit()
        connection.close()

    def reset_activity_progress(self, user_id, activity_id):
        connection = sqlite3.connect(self.database.filename)

        connection.execute("""
            DELETE FROM activity_step_completions
            WHERE user_id = ? AND activity_id = ?
        """, (user_id, activity_id))
        connection.commit()
        connection.close()

    def get_completed_activity_sessions(self, user_id):
        connection = sqlite3.connect(self.database.filename)

        rows = connection.execute("""
            SELECT activity_id, mood_before, mood_after, mood_change, date_completed
            FROM activity_sessions
            WHERE user_id = ?
                AND date_completed IS NOT NULL
            ORDER BY date_completed DESC
        """, (user_id,)).fetchall()

        connection.close()

        sessions  = []

        for activity_id, mood_before, mood_after, mood_change, date_completed in rows:
            activity = self.get_activity(activity_id)

            sessions.append({
                "title": activity['title'] if activity else "Unknown Activity",
                "mood_before": mood_before,
                "mood_after": mood_after,
                "mood_change": mood_change,
                "date_completed": date_completed
            })
        return sessions