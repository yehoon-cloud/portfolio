
import sqlite3
import os
import secrets
import tkinter as tk
from database import Database
from PIL import Image, ImageTk
from pathlib import Path
from ui_components import PAGE, CARD, INK, MUTED, SAGE, SOFT, PALE_BLUE, RoundedButton, RoundedCard

os.chdir(os.path.dirname(os.path.abspath(__file__)))

REMEMBER_FILE = Path(__file__).parent / "remember_me.txt"

LAST_USER_FILE = Path(__file__).parent / "last_user.txt"

def save_last_username(username, last_user_file = None):
    Path(last_user_file or LAST_USER_FILE).write_text(username)

def get_last_username(last_user_file = None):
    last_user_file = Path(last_user_file or LAST_USER_FILE)
    if not last_user_file.exists():
        return None

    username = last_user_file.read_text().strip()
    return username or None

def create_remembered_logins_table(database):
    connection = sqlite3.connect(database.filename)
    connection.execute("""
        CREATE TABLE IF NOT EXISTS remembered_logins(
            token TEXT PRIMARY KEY,
            user_id INTEGER NOT NULL,
            FOREIGN KEY (user_id) REFERENCES users(id)
        )
    """)
    connection.commit()
    connection.close()

def save_remembered_login(database, user_id, remember_file = None):
    create_remembered_logins_table(database)
    token = secrets.token_hex(32)

    connection = sqlite3.connect(database.filename)
    connection.execute("""
        INSERT INTO remembered_logins(token, user_id)
        VALUES(?, ?)
    """, (token, user_id))
    connection.commit()
    connection.close()

    Path(remember_file or REMEMBER_FILE).write_text(token)

def get_remembered_user(database, remember_file = None):
    remember_file = Path(remember_file or REMEMBER_FILE)
    if not remember_file.exists():
        return None

    token = remember_file.read_text().strip()
    create_remembered_logins_table(database)

    connection = sqlite3.connect(database.filename)
    cursor = connection.execute("""
        SELECT user_id
        FROM remembered_logins
        WHERE token = ?
    """, (token,))
    row = cursor.fetchone()
    connection.close()

    if row is None:
        return None
    return row[0]

def clear_remembered_login(database, remember_file = None):
    remember_file = Path(remember_file or REMEMBER_FILE)
    if not remember_file.exists():
        return

    token = remember_file.read_text().strip()
    create_remembered_logins_table(database)

    connection = sqlite3.connect(database.filename)
    connection.execute("""
        DELETE FROM remembered_logins
        WHERE token = ?
    """, (token,))
    connection.commit()
    connection.close()

    remember_file.unlink()

class LoginUI:
    def __init__(self, root, database, on_success):
        self.root = root
        self.database = database
        self.on_success = on_success

        self.root.title("URHealth - Sign in")
        self.root.geometry("1200x800")
        self.root.minsize(900, 600)
        self.root.resizable(True, True)
        self.root.configure(bg=PAGE)

        self.logo = Image.open("assets/URHealth_logo.png") 
        self.logo = self.logo.resize((75, 75))
        self.photo = ImageTk.PhotoImage(self.logo)

        self.create_users_table()
        create_remembered_logins_table(self.database)

        self.page = tk.Frame(self.root, bg=PAGE)
        self.page.pack(fill="both", expand=True)

        card = RoundedCard(self.page, width=480, padding=38, fill=CARD)
        card.place(relx=0.5, rely=0.5, anchor="center")
        form = card.content

        tk.Label(form, image=self.photo, bg=CARD, borderwidth=0).pack(pady=(0, 8))
        tk.Label(form, text="URHealth", bg=CARD, fg=INK,
                 font=("Arial", 24, "bold")).pack()
        tk.Label(form, text="A gentle place to check in with yourself.",
                 bg=CARD, fg=MUTED, font=("Arial", 12)).pack(pady=(4, 24))

        self.welcome_label = tk.Label(form, text="Sign in to your account",
                                      bg=CARD, fg=INK,
                                      font=("Arial", 19, "bold"))
        self.welcome_label.pack(anchor="center", pady=(0, 16))

        tk.Label(form, text="Username", bg=CARD, fg=INK,
                 font=("Arial", 12, "bold")).pack(anchor="w")
        self.usernameField = tk.Entry(form, font=("Arial", 14), width=30,
                                      relief="solid", bd=1, highlightthickness=0)
        self.usernameField.pack(fill="x", ipady=8, pady=(6, 16))

        tk.Label(form, text="Password", bg=CARD, fg=INK,
                 font=("Arial", 12, "bold")).pack(anchor="w")
        self.inputField = tk.Entry(form, show="*", font=("Arial", 14),
                                   relief="solid", bd=1, highlightthickness=0)
        self.inputField.pack(fill="x", ipady=8, pady=(6, 10))
        self.inputField.bind("<Return>", lambda event: self.passwordCheck())

        self.remember_var = tk.BooleanVar(value=False)
        self.rememberCheck = tk.Checkbutton(
            form, text="Remember me", variable=self.remember_var,
            bg=CARD, fg=INK, activebackground=CARD, selectcolor=SOFT,
            font=("Arial", 11), highlightthickness=0,
        )
        self.rememberCheck.pack(anchor="w", pady=(0, 8))

        self.errorLabel = tk.Label(form, text="", bg=CARD, fg="#9B514B",
                                   font=("Arial", 11), wraplength=390)
        self.errorLabel.pack(anchor="w", pady=(0, 8))

        self.enterButton = RoundedButton(
            form, "Sign in", self.passwordCheck, width=390, height=46,
            fill=SAGE, hover=INK, font=("Arial", 12, "bold"),
        )
        self.enterButton.pack(anchor="center", pady=(0, 10))
        self.createProfileButton = RoundedButton(
            form, "Create profile", self.openCreateProfile,
            width=390, height=44, fill=PALE_BLUE, foreground=INK,
            hover=SOFT, font=("Arial", 12, "bold"),
        )
        self.createProfileButton.pack(anchor="center")
        self.usernameField.focus_set()

    def passwordCheck(self):
        username = self.usernameField.get().strip()
        password = self.inputField.get()

        connection = sqlite3.connect(self.database.filename)

        cursor = connection.execute("""
            SELECT id, username, password
            FROM users
            WHERE username = ? AND password = ?
        """, (username, password))

        user = cursor.fetchone()
        connection.close()

        if user is not None:
            self.errorLabel.config(
                text = "Login successful.",
                fg = SAGE
            )
            save_last_username(user[1])
            if self.remember_var.get():
                save_remembered_login(self.database, user[0])
            self.on_success(user[0])
        else:
            self.errorLabel.config(
                text = "Invalid username or password.",
                fg = "#9B514B"
            )

    def openCreateProfile(self):
        profile_window = tk.Toplevel(self.root)
        profile_window.title("Create profile")
        profile_window.geometry("470x420")
        profile_window.resizable(False, False)
        profile_window.configure(bg=PAGE)
        profile_window.transient(self.root)

        card = RoundedCard(profile_window, width=420, padding=28, fill=CARD)
        card.pack(pady=20)
        form = card.content
        tk.Label(form, text="Create your profile", bg=CARD, fg=INK,
                 font=("Arial", 20, "bold")).pack(anchor="w")
        tk.Label(form, text="Start with a username and password.",
                 bg=CARD, fg=MUTED, font=("Arial", 11)
                 ).pack(anchor="w", pady=(5, 18))

        tk.Label(form, text="Username", bg=CARD, fg=INK,
                 font=("Arial", 12, "bold")).pack(anchor="w")
        username_entry = tk.Entry(form, font=("Arial", 13), relief="solid", bd=1)
        username_entry.pack(fill="x", ipady=6, pady=(5, 13))

        tk.Label(form, text="Password", bg=CARD, fg=INK,
                 font=("Arial", 12, "bold")).pack(anchor="w")
        password_entry = tk.Entry(form, show="*", font=("Arial", 13),
                                  relief="solid", bd=1)
        password_entry.pack(fill="x", ipady=6, pady=(5, 18))

        self.profile_error_label = tk.Label(
            form, text="", bg=CARD, fg="#9B514B", font=("Arial", 11),
            wraplength=350,
        )
        self.profile_error_label.pack(anchor="w", pady=(0, 8))

        RoundedButton(
            form, "Create account",
            lambda: self.create_profile(username_entry.get(),
                                        password_entry.get(), profile_window),
            width=350, height=44, fill=SAGE,
            hover=INK, font=("Arial", 12, "bold"),
        ).pack(anchor="center")
        username_entry.focus_set()
        profile_window.bind("<Escape>", lambda event: profile_window.destroy())

    def create_profile(self, username, password, profile_window):
        if not username or not password:
            self.profile_error_label.config(
                text="Username and password cannot be empty."
            )
            return

        connection = sqlite3.connect(self.database.filename)

        try:
            connection.execute("""
                INSERT INTO users(username, password)
                VALUES(?, ?)
            """, (username, password))

            connection.commit()
            profile_window.destroy()
            self.errorLabel.config(
                text = "Profile created successfully.",
                fg = SAGE
            )
        except sqlite3.IntegrityError:
            self.profile_error_label.config(
                text = "Username already exists.",
                fg = "#9B514B"
            )
        finally:
            connection.close()

    def create_users_table(self):
        connection = sqlite3.connect(self.database.filename)
        connection.execute(
            """
            CREATE TABLE IF NOT EXISTS users(
                id INTEGER PRIMARY KEY,
                username TEXT NOT NULL UNIQUE,
                password TEXT NOT NULL
            )
        """)
        connection.commit()
        connection.close()

if __name__ == "__main__":
    root = tk.Tk()
    database = Database()

    app = LoginUI(
        root,
        database,
        on_success=lambda: None
    )

    root.mainloop()
