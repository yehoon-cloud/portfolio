import sqlite3
from datetime import date

class Database:
    def __init__(self, filename = "urhealth.db"):
        self.filename = filename
        self.create_questions_table()
        self.create_check_ins_table()
        self.create_responses_table()
        self.create_category_scores_table()
        self.create_profile_table()

    def create_questions_table(self):
        connection = sqlite3.connect(self.filename)

        connection.execute("""
            CREATE TABLE IF NOT EXISTS questions(
                id INTEGER PRIMARY KEY,
                category TEXT NOT NULL,
                question TEXT NOT NULL,
                reverse_score INTEGER NOT NULL,
                response_type TEXT NOT NULL
            );
        """)

        connection.commit()
        connection.close()

    def create_responses_table(self):
        connection = sqlite3.connect(self.filename)

        connection.execute("""
            CREATE TABLE IF NOT EXISTS responses(
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                check_in_id INTEGER NOT NULL,
                question_id INTEGER NOT NULL,
                category TEXT NOT NULL,
                answer TEXT NOT NULL, 
                score INTEGER NOT NULL,
                date_answered TEXT NOT NULL,
                FOREIGN KEY (check_in_id) REFERENCES check_ins(id)
            );
        """)

        connection.commit()
        connection.close()

    def create_check_ins_table(self):
        connection = sqlite3.connect(self.filename)

        connection.execute("""
            CREATE TABLE IF NOT EXISTS check_ins(
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                user_id INTEGER NOT NULL,
                date_created TEXT NOT NULL,
                total_score REAL,
                FOREIGN KEY (user_id) REFERENCES users(id)
            );
        """)

        connection.commit()
        connection.close()

    def create_check_in(self, user_id):
        connection = sqlite3.connect(self.filename)

        cursor = connection.execute("""
            INSERT INTO check_ins (user_id, date_created)
            VALUES (?, ?)
        """, (user_id, date.today().isoformat()))

        check_in_id = cursor.lastrowid

        connection.commit()
        connection.close()

        return check_in_id   

    def create_category_scores_table(self):
        connection = sqlite3.connect(self.filename)

        connection.execute("""
            CREATE TABLE IF NOT EXISTS category_scores(
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                check_in_id INTEGER NOT NULL,
                category TEXT NOT NULL,
                score REAL NOT NULL,
                FOREIGN KEY (check_in_id) REFERENCES check_ins(id)
            )
        """)

        connection.commit()
        connection.close()

    def save_total_score(self, check_in_id, total_score):
        connection = sqlite3.connect(self.filename)

        connection.execute("""
            UPDATE check_ins
            SET total_score = ? 
            WHERE id = ?
        """, (total_score, check_in_id))

        connection.commit()
        connection.close()

    def save_category_score(self, check_in_id, category, score):
        connection = sqlite3.connect(self.filename)

        connection.execute("""
                INSERT INTO category_scores
                (check_in_id, category, score)
                VALUES (?,?,?)
        """, (check_in_id, category, score))

        connection.commit()
        connection.close()

    def get_check_in(self, check_in_id, user_id):
        connection = sqlite3.connect(self.filename)

        cursor = connection.execute("""
            SELECT id, date_created, total_score
            FROM check_ins
            WHERE id = ?
                AND user_id = ?
        """, (check_in_id, user_id))

        check_in = cursor.fetchone()

        connection.close()

        return check_in

    def get_latest_check_in(self, user_id):
        """Return the most recent check-in, or None if there are no check-ins."""
        connection = sqlite3.connect(self.filename)

        cursor = connection.execute("""
            SELECT id, date_created, total_score
            FROM check_ins
            WHERE user_id = ?
            ORDER BY date_created DESC, id DESC
            LIMIT 1
        """, (user_id,))

        check_in = cursor.fetchone()
        connection.close()

        return check_in

    def get_all_check_ins(self, user_id):
        connection = sqlite3.connect(self.filename)

        cursor = connection.execute("""
            SELECT id, date_created, total_score
            FROM check_ins
            WHERE user_id = ?
                AND total_score IS NOT NULL
            ORDER BY date_created ASC, id ASC
        """, (user_id,)) 

        check_ins = cursor.fetchall()
        connection.close()

        return check_ins

    def get_username(self, user_id):
        """Return the username for a user id, or None if it isn't found."""
        connection = sqlite3.connect(self.filename)

        try:
            cursor = connection.execute("""
                SELECT username
                FROM users
                WHERE id = ?
            """, (user_id,))
            row = cursor.fetchone()
        except sqlite3.OperationalError:
            row = None
        finally:
            connection.close()

        if row is None:
            return None
        return row[0]

    def get_responses(self, check_in_id):
        connection = sqlite3.connect(self.filename)

        cursor = connection.execute("""
            SELECT question_id, category, answer, score, date_answered
            FROM responses
            WHERE check_in_id = ?
            ORDER BY id
        """, (check_in_id,))

        responses = cursor.fetchall()

        connection.close()
        return responses

    def get_category_scores(self, check_in_id):
        connection = sqlite3.connect(self.filename)

        cursor = connection.execute("""
            SELECT category, score
            FROM category_scores
            WHERE check_in_id = ?
            ORDER BY id
        """, (check_in_id,))

        category_scores = cursor.fetchall()

        connection.close()
        return category_scores

    def save_response(self, check_in_id, response):
        connection = sqlite3.connect(self.filename)

        connection.execute("""
            INSERT INTO responses
            (check_in_id, question_id, category, answer, score, date_answered)
            VALUES(?,?,?,?,?,?)
        """, (
            check_in_id,
            response.question.question_id,
            response.question.category,
            str(response.answer),
            response.get_score(),
            date.today().isoformat()
        ))

        connection.commit()
        connection.close()

    def create_profile_table(self):
        connection = sqlite3.connect(self.filename)
        connection.execute("""
            CREATE TABLE IF NOT EXISTS profiles(
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                user_id INTEGER NOT NULL UNIQUE,
                display_name TEXT,
                email TEXT,
                date_of_birth TEXT,
                bio TEXT, 
                FOREIGN KEY (user_id) REFERENCES users(id)
            )
        """)
        connection.commit()
        connection.close()

    def get_profile(self, user_id):
        connection = sqlite3.connect(self.filename)
        cursor = connection.execute("""
            SELECT display_name, email, date_of_birth, bio
            FROM profiles
            WHERE user_id = ?
        """, (user_id,))
        profile = cursor.fetchone()
        connection.close()
        return profile

    def save_profile(self, user_id, display_name, email, date_of_birth, bio):
        connection = sqlite3.connect(self.filename)
        connection.execute("""
            INSERT INTO profiles(
                user_id, 
                display_name,
                email,
                date_of_birth,
                bio
            )
            VALUES (?, ?, ?, ?, ?)
            ON CONFLICT (user_id)
            DO UPDATE SET
                display_name = excluded.display_name,
                email = excluded.email,
                date_of_birth = excluded.date_of_birth,
                bio = excluded.bio
        """, (user_id, display_name, email, date_of_birth, bio))
        connection.commit()
        connection.close()

    
