"""Habit tracker page with dashboard-style cards and controls."""

import tkinter as tk
from tkinter import ttk
from datetime import date
from pathlib import Path

from PIL import Image, ImageTk

from habits import (
    HabitTracker, TIME_RANGES, CATEGORIES, MAX_DURATION_DAYS, goal_day
)
from ui_components import CARD, INK, MUTED, PAGE, SAGE, SOFT, RoundedButton, RoundedCard

BG = CARD
ERROR = "#9B514B"
NO_CATEGORY = "No category"
NO_END = "No end"
DURATION_CHOICES = [NO_END] + [
    f"{days} day{'' if days == 1 else 's'}"
    for days in range(1, MAX_DURATION_DAYS + 1)
]
EMPTY_DRAFT = {"name": "", "category": "", "times_per_day": "",
               "duration_days": ""}

class HabitButton(RoundedButton):
    """Dashboard-style button with an icon only for primary navigation."""

    def __init__(self, parent, text, command, icon, width=120, selected=False):
        color = "white" if selected else INK
        super().__init__(
            parent, text, command, width=width, height=42,
            fill=SAGE if selected else SOFT,
            foreground=color, hover=INK if selected else "#D3E4DB",
            font=("Arial", 11, "bold"),
            icon=icon if icon in ("back", "add") else None,
        )
        x, y = 23, 21
        if icon == "back":
            self.create_line(x+7, y, x-7, y, fill=color, width=2)
            self.create_line(x-7, y, x-1, y-6, fill=color, width=2)
            self.create_line(x-7, y, x-1, y+6, fill=color, width=2)
        elif icon == "add":
            self.create_line(x-7, y, x+7, y, fill=color, width=2)
            self.create_line(x, y-7, x, y+7, fill=color, width=2)

def duration_label(days):
    """3 -> "3 days", nothing -> "No end"."""
    if days in (None, ""):
        return NO_END
    days = int(days)
    return f"{days} day{'' if days == 1 else 's'}"

def duration_number(label):
    """"3 days" -> "3", "No end" -> ""."""
    return "" if label == NO_END else label.split()[0]

def goal_detail_fields(parent, values):
    """Build the optional goal fields in two compact rows."""
    background = parent.cget("bg")
    first_row = tk.Frame(parent, bg=background)
    first_row.pack(anchor="center", pady=(8, 0))

    tk.Label(first_row, text = "Category", font = ("Arial", 12), bg = background
             ).pack(side = "left", padx = (0, 5))
    category = ttk.Combobox(first_row, values = [NO_CATEGORY] + CATEGORIES,
                            state = "readonly", width = 22)
    category.set(values.get("category") or NO_CATEGORY)
    category.pack(side = "left")

    second_row = tk.Frame(parent, bg=background)
    second_row.pack(anchor="center", pady=(8, 0))
    tk.Label(second_row, text = "Times a day", font = ("Arial", 12), bg = background
             ).pack(side = "left", padx = (0, 5))
    times_per_day = tk.Entry(second_row, font = ("Arial", 12), width = 4)
    times_value = values.get("times_per_day")
    times_per_day.insert(0, "" if times_value is None else str(times_value))
    times_per_day.pack(side = "left", padx = (0, 15))

    tk.Label(second_row, text = "Duration", font = ("Arial", 12), bg = background
             ).pack(side = "left", padx = (0, 5))
    duration_days = ttk.Combobox(second_row, values = DURATION_CHOICES,
                                 state = "readonly", width = 8)
    duration_days.set(duration_label(values.get("duration_days")))
    duration_days.pack(side = "left")

    def read():
        chosen = category.get()
        return {
            "category": "" if chosen == NO_CATEGORY else chosen,
            "times_per_day": times_per_day.get(),
            "duration_days": duration_number(duration_days.get()),
        }

    return read

def goal_details_text(goal):
    """e.g. "1 time a day · Day 2 of 3 · Healthy Habits"."""
    parts = []
    times = goal["times_per_day"]
    if times:
        parts.append(f"{times} time{'' if times == 1 else 's'} a day")
    if goal["duration_days"]:
        parts.append(f"Day {goal_day(goal)} of {goal['duration_days']}")
    if goal["category"]:
        parts.append(goal["category"])
    return " · ".join(parts)

class HabitTrackerUI:
    CARD_WIDTH = 860

    def __init__(self, root, dashboard, show_dashboard):
        self.root = root
        self.dashboard = dashboard
        self.user_id = dashboard.user_id
        self.show_dashboard = show_dashboard
        self.habit_tracker = HabitTracker(dashboard.database)

        self.selected_range = tk.StringVar(value = "Last 7 days")
        self.check_vars = {}
        self.edit_window = None

        self.habit_frame = tk.Frame(self.root, bg = PAGE)
        self.habit_frame.pack(fill = "both", expand = True)

        self.create_header()
        self.create_intro()
        self.top_row = tk.Frame(self.habit_frame, bg=PAGE)
        self.top_row.pack(anchor="center", pady=(0, 12))
        self.create_add_goal_section()
        self.create_today_section()
        self.create_history_section()

        self.refresh()

    def create_header(self):
        header = tk.Frame(self.habit_frame, bg=PAGE,
                          width=self.CARD_WIDTH, height=88)
        header.pack(anchor="center", pady=(10, 12))
        header.pack_propagate(False)
        HabitButton(header, "Dashboard", self.show_dashboard, "back",
                    width=170).place(x=0, y=8)
        logo_path = Path(__file__).resolve().parent / "assets" / "URHealth_logo.png"
        logo = Image.open(logo_path).convert("RGBA")
        self.habit_logo = ImageTk.PhotoImage(
            logo.resize((68, 68), Image.Resampling.LANCZOS)
        )
        tk.Label(header, image=self.habit_logo, bg=PAGE, borderwidth=0
                 ).place(x=self.CARD_WIDTH - 78, y=3)
        tk.Label(header, text="Your habits", bg=PAGE, fg=INK,
                 font=("Arial", 26, "bold")).pack(anchor="center")
        tk.Label(header, text="Small, steady steps toward feeling well.",
                 bg=PAGE, fg=MUTED, font=("Arial", 13)
                 ).pack(anchor="center", pady=(5, 0))

    def create_intro(self):
        panel = tk.Frame(self.habit_frame, bg=SOFT,
                         width=self.CARD_WIDTH, height=128)
        panel.pack(anchor="center", pady=(0, 16))
        panel.pack_propagate(False)

        art = tk.Canvas(panel, width=170, height=112, bg=SOFT,
                        highlightthickness=0)
        art.pack(side="right", padx=(0, 38), pady=8)
        art.create_oval(17, 6, 153, 108, fill="#D1E4D8", outline="")
        art.create_line(85, 74, 85, 32, fill=SAGE, width=3)
        art.create_oval(56, 31, 86, 49, fill=SAGE, outline="")
        art.create_oval(85, 20, 117, 39, fill="#668D79", outline="")
        art.create_polygon(58, 70, 112, 70, 104, 99, 66, 99,
                           fill=CARD, outline=SAGE, width=2)

        copy = tk.Frame(panel, bg=SOFT)
        copy.pack(side="left", padx=30, pady=27)
        tk.Label(copy, text="Build one day at a time", bg=SOFT, fg=INK,
                 font=("Arial", 18, "bold")).pack(anchor="w")
        tk.Label(copy, text="Set a goal, check it off, and see your progress.",
                 bg=SOFT, fg=MUTED, font=("Arial", 12)
                 ).pack(anchor="w", pady=(7, 0))

    def create_section(self, title, description, compact=False):
        parent = self.top_row if compact else self.habit_frame
        card = RoundedCard(
            parent, width=420 if compact else self.CARD_WIDTH,
            padding=20 if compact else 24,
            fixed_height=250 if compact else None,
        )
        if compact:
            card.pack(side="left", anchor="n", padx=10)
        else:
            card.pack(anchor="center", pady=(0, 12))
        section = card.content
        heading = tk.Frame(section, bg=CARD)
        heading.pack(anchor="center")
        tk.Label(heading, text=title, bg=CARD, fg=INK,
                 font=("Arial", 18, "bold")).pack(side="left")
        tk.Label(section, text=description, bg=CARD, fg=MUTED,
                 font=("Arial", 12), wraplength=720, justify="center"
                 ).pack(anchor="center", pady=(5, 12))
        return section

    def create_add_goal_section(self):
        section = self.create_section(
            "Create a goal", "Choose one habit you would like to practice.",
            compact=True,
        )

        entry_row = tk.Frame(section, bg = BG)
        entry_row.pack(anchor = "center")

        self.goal_entry = tk.Entry(entry_row, font = ("Arial", 14), width = 16,
                                   relief="solid", bd=1)
        self.goal_entry.pack(side = "left", padx = (0, 10))
        self.goal_entry.bind("<Return>", lambda event: self.add_goal())

        HabitButton(entry_row, "Add goal", self.add_goal, "add",
                    width=140, selected=True).pack(side="left")

        self.details_holder = tk.Frame(section, bg = BG)
        self.details_holder.pack(anchor = "center")
        self.read_details = goal_detail_fields(self.details_holder, EMPTY_DRAFT)

        self.add_error = tk.Label(section, text = "", font = ("Arial", 11),
                                  fg = ERROR, bg = BG)

    def create_today_section(self):
        self.today_section = self.create_section(
            "Today's goals", date.today().strftime("%B %d, %Y"),
            compact=True,
        )
        self.progress_label = tk.Label(self.today_section, text = "",
                                       font = ("Arial", 13, "bold"),
                                       bg = BG, fg=SAGE)
        self.today_progress = tk.Canvas(self.today_section, width=330, height=12,
                                        bg=BG, highlightthickness=0)
        self.goals_list = tk.Frame(self.today_section, bg = BG)
        self.goals_list.pack(fill = "x")

    def create_history_section(self):
        section = self.create_section(
            "Habit history", "Look back at the days you showed up for yourself."
        )

        self.range_row = tk.Frame(section, bg=BG)
        self.range_row.pack(anchor="center", pady=(0, 10))
        self.refresh_range_buttons()

        self.streak_label = tk.Label(
            section,
            text = "",
            font = ("Arial", 14, "bold"),
            bg = BG, fg=SAGE
        )
        self.streak_label.pack(anchor = "center", pady = (0, 10))

        columns = tk.Frame(section, bg = BG)
        columns.pack(fill = "x")

        self.daily_frame = tk.Frame(columns, bg = BG)
        self.daily_frame.pack(side = "left", fill = "both", expand = True,
                              anchor = "n")

        self.per_goal_frame = tk.Frame(columns, bg = BG)
        self.per_goal_frame.pack(side = "left", fill = "both", expand = True,
                                 anchor = "n")

    def refresh_range_buttons(self):
        for widget in self.range_row.winfo_children():
            widget.destroy()
        for label in TIME_RANGES:
            HabitButton(
                self.range_row, label,
                lambda choice=label: self.select_range(choice),
                "calendar", width=170,
                selected=self.selected_range.get() == label,
            ).pack(side="left", padx=7)

    def select_range(self, label):
        self.selected_range.set(label)
        self.refresh_range_buttons()
        self.display_history()

    def refresh(self):
        self.display_goals()
        self.display_history()

    def clear(self, frame):
        for widget in frame.winfo_children():
            widget.destroy()

    def display_goals(self):
        self.clear(self.goals_list)
        self.check_vars = {}

        goals = self.habit_tracker.get_active_goals(self.user_id)
        checked_ids = self.habit_tracker.get_checked_goal_ids(self.user_id)

        if not goals:
            self.progress_label.config(text = "")
            self.progress_label.pack_forget()
            self.today_progress.pack_forget()
            tk.Label(
                self.goals_list,
                text = "No goals yet. Add one above to get started.",
                font = ("Arial", 13), fg=MUTED,
                bg = BG
            ).pack(anchor = "center", pady=8)
            return

        done = sum(1 for goal in goals if goal["habit_id"] in checked_ids)
        self.progress_label.config(text = f"{done} of {len(goals)} done today")
        self.progress_label.pack(before=self.goals_list, anchor="center",
                                 pady=(0, 8))
        self.today_progress.delete("all")
        self.today_progress.create_rectangle(0, 2, 330, 10,
                                              fill=SOFT, outline="")
        self.today_progress.create_rectangle(0, 2, 330 * done / len(goals), 10,
                                              fill=SAGE, outline="")
        self.today_progress.pack(before=self.goals_list, anchor="center",
                                 pady=(0, 10))

        for index, goal in enumerate(goals):
            habit_id = goal["habit_id"]
            row = tk.Frame(self.goals_list, bg = BG)
            row.pack(fill = "x", pady = 5)

            var = tk.BooleanVar(value = habit_id in checked_ids)
            self.check_vars[habit_id] = var

            goal_text = tk.Frame(row, bg=BG)
            goal_text.pack(fill="x")
            tk.Checkbutton(
                goal_text,
                text = goal["name"],
                variable = var,
                font = ("Arial", 14, "bold"),
                bg = BG, fg=INK, activebackground=BG,
                selectcolor=SOFT, highlightthickness=0,
                wraplength=310, justify="left",
                command = lambda h = habit_id: self.toggle_goal(h)
            ).pack(anchor="w")

            details = goal_details_text(goal)
            if details:
                tk.Label(goal_text, text=details, font=("Arial", 11),
                         fg=MUTED, bg=BG, wraplength=310,
                         justify="left").pack(anchor="w", padx=(26, 0))

            actions = tk.Frame(row, bg=BG)
            actions.pack(anchor="e", pady=(5, 0))
            HabitButton(actions, "Edit", lambda g=goal: self.open_edit_window(g),
                        "edit", width=90).pack(side="left", padx=(0, 8))
            HabitButton(actions, "Remove", lambda h=habit_id: self.remove_goal(h),
                        "remove", width=115).pack(side="left")
            if index < len(goals) - 1:
                tk.Frame(self.goals_list, bg=SOFT, height=1).pack(fill="x")

    def display_history(self):
        days = TIME_RANGES[self.selected_range.get()]

        streak = self.habit_tracker.get_streak(self.user_id)
        self.streak_label.config(
            text = f"Current streak: {streak} day{'s' if streak != 1 else ''}"
        )

        today = date.today().isoformat()
        self.display_history_column(
            self.daily_frame,
            "By Day",
            [("Today" if row["date"] == today else row["date"], row)
             for row in self.habit_tracker.get_daily_completion(self.user_id, days)]
        )

        per_goal = []
        for row in self.habit_tracker.get_goal_completion(self.user_id, days):
            name = row["name"]
            if row["finished"]:
                name += " (finished)"
            elif not row["active"]:
                name += " (removed)"
            per_goal.append((name, row))
        self.display_history_column(self.per_goal_frame, "By Goal", per_goal)

    def display_history_column(self, frame, title, rows):
        self.clear(frame)
        tk.Label(
            frame,
            text = title,
            font = ("Arial", 14, "bold"),
            bg = BG, fg=INK
        ).pack(anchor = "center", pady=(0, 8))

        if not rows:
            tk.Label(
                frame,
                text = "No history yet.",
                font = ("Arial", 12),
                bg = BG, fg=MUTED
            ).pack(anchor = "center")
            return

        for label, row in rows:
            item = tk.Frame(frame, bg=BG)
            item.pack(fill="x", padx=10, pady=3)
            tk.Label(item, text=label, font=("Arial", 12), bg=BG,
                     fg=INK, wraplength=190, justify="left"
                     ).pack(side="left")
            tk.Label(item,
                     text=f"{row['completed']}/{row['total']}  ({row['percent']:.0f}%)",
                     font=("Arial", 12, "bold"), bg=BG, fg=SAGE
                     ).pack(side="right")

    def add_goal(self):
        try:
            self.habit_tracker.add_goal(
                self.user_id, self.goal_entry.get(), **self.read_details()
            )
        except ValueError as error:
            self.add_error.config(text = str(error))
            self.add_error.pack(anchor="center", pady=(6, 0))
            return

        self.add_error.config(text = "")
        self.add_error.pack_forget()
        self.goal_entry.delete(0, "end")
        self.reset_detail_fields()
        self.refresh()
        self.goal_entry.focus_set()

    def reset_detail_fields(self):
        self.clear(self.details_holder)
        self.read_details = goal_detail_fields(self.details_holder, EMPTY_DRAFT)

    def toggle_goal(self, habit_id):
        if self.check_vars[habit_id].get():
            self.habit_tracker.check_off(self.user_id, habit_id)
        else:
            self.habit_tracker.uncheck(self.user_id, habit_id)
        self.refresh()

    def remove_goal(self, habit_id):
        self.habit_tracker.remove_goal(self.user_id, habit_id)
        self.refresh()

    def open_edit_window(self, goal):
        if self.edit_window is not None and self.edit_window.winfo_exists():
            self.edit_window.destroy()

        window = tk.Toplevel(self.habit_frame)
        self.edit_window = window
        window.title("Edit Goal")
        window.configure(bg=PAGE, padx=24, pady=20)
        window.resizable(False, False)
        window.transient(self.habit_frame.winfo_toplevel())

        tk.Label(window, text="Edit your goal", font=("Arial", 18, "bold"),
                 bg=PAGE, fg=INK).pack(anchor="center", pady=(0, 14))
        tk.Label(window, text = "Goal name", font = ("Arial", 12), bg = PAGE,
                 fg=INK
                 ).pack(anchor = "w")
        name_entry = tk.Entry(window, font = ("Arial", 14), width = 40)
        name_entry.insert(0, goal["name"])
        name_entry.pack(anchor = "w", pady = (2, 0))

        read_details = goal_detail_fields(window, goal)

        error_label = tk.Label(window, text = "", font = ("Arial", 11),
                               fg = ERROR, bg = PAGE)
        error_label.pack(anchor = "w", pady = (6, 0))

        def save():
            try:
                self.habit_tracker.update_goal(
                    self.user_id, goal["habit_id"], name_entry.get(),
                    **read_details()
                )
            except ValueError as error:
                error_label.config(text = str(error))
                return
            window.destroy()
            self.refresh()

        buttons = tk.Frame(window, bg=PAGE)
        buttons.pack(anchor = "e", pady = (10, 0))
        HabitButton(buttons, "Cancel", window.destroy, "back",
                    width=110).pack(side="left", padx=(0, 8))
        HabitButton(buttons, "Save", save, "add", width=100,
                    selected=True).pack(side="left")

        name_entry.bind("<Return>", lambda event: save())
        window.bind("<Escape>", lambda event: window.destroy())
        name_entry.focus_set()
        window.grab_set()
