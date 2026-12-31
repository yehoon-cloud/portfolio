"""Progress page styled to match the dashboard."""

import datetime
import tkinter as tk

from questions import CheckInQuestions
from ui_components import BLUE, CARD, INK, MUTED, PAGE, PALE_BLUE, SAGE, SOFT
from ui_components import RoundedButton, RoundedCard

CATEGORY_COLORS = [
    "#477369", "#4D7180", "#E0A458", "#C96F5B", "#8E7CC3",
    "#6FA8A0", "#D8B45A", "#7A9E5B", "#B0708F",
]

MAX_DAY_SCORE = 50

class ProgressButton(RoundedButton):
    """Progress navigation with a back arrow and clear tab labels."""

    def __init__(self, parent, text, command, icon, width=210, selected=False):
        color = "white" if selected else INK
        super().__init__(
            parent, text, command, width=width, height=46,
            fill=SAGE if selected else SOFT,
            foreground=color, hover=INK if selected else "#D3E4DB",
            font=("Arial", 12, "bold"), icon="back" if icon == "back" else None,
        )
        if icon == "back":
            self._icon(icon, color)

    def _icon(self, kind, color):
        x, y = 24, 23
        if kind == "back":
            self.create_line(x+8, y, x-8, y, fill=color, width=2)
            self.create_line(x-8, y, x-2, y-6, fill=color, width=2)
            self.create_line(x-8, y, x-2, y+6, fill=color, width=2)

class ProgressUI:
    def __init__(self, root, dashboard, activity_manager, show_dashboard):
        self.root = root
        self.dashboard = dashboard
        self.activity_manager = activity_manager
        self.show_dashboard = show_dashboard
        self.progress_frame = tk.Frame(root, bg=PAGE)
        self.progress_frame.pack(fill="both", expand=True)
        self.create_layout()

    def _sessions(self):
        if self.activity_manager is None:
            return []
        return self.activity_manager.get_completed_activity_sessions(
            self.dashboard.user_id
        )

    def create_layout(self):
        page = tk.Frame(self.progress_frame, bg=PAGE)
        page.pack(padx=24, pady=(20, 36))

        header = tk.Frame(page, bg=PAGE)
        header.pack(fill="x", pady=(0, 16))
        heading = tk.Frame(header, bg=PAGE)
        heading.pack(anchor="center")
        tk.Label(heading, text="Your progress", bg=PAGE, fg=INK,
                 font=("Arial", 28, "bold")).pack(anchor="center")
        tk.Label(heading, text="Notice the small steps you've taken.",
                 bg=PAGE, fg=MUTED, font=("Arial", 13)
                 ).pack(anchor="center", pady=(5, 0))
        ProgressButton(header, "Dashboard", self.show_dashboard, "back",
                       width=170).place(x=0, y=4)

        self._progress_illustration(page)
        self._overview(page)
        tk.Label(page, text="Explore your progress", bg=PAGE, fg=INK,
                 font=("Arial", 20, "bold")).pack(anchor="center", pady=(18, 12))
        self.tabs = tk.Frame(page, bg=PAGE)
        self.tabs.pack(fill="x", pady=(0, 16))
        self.detail_card = RoundedCard(page, width=860, padding=24)
        self.content_frame = self.detail_card.content
        self.detail_card.pack(anchor="center")
        self.show_section("activity")

    def _progress_illustration(self, parent):
        """A quiet checklist illustration above the progress summary."""
        panel = tk.Frame(parent, bg=PALE_BLUE, width=860, height=132)
        panel.pack(anchor="center", pady=(0, 18))
        panel.pack_propagate(False)

        drawing = tk.Canvas(panel, width=190, height=116, bg=PALE_BLUE,
                            highlightthickness=0)
        drawing.pack(side="right", padx=(0, 30), pady=8)
        drawing.create_rectangle(37, 9, 145, 107, fill=CARD,
                                 outline=BLUE, width=2)
        drawing.create_rectangle(47, 3, 135, 15, fill=SOFT,
                                 outline=BLUE, width=2)
        for y in (35, 58, 81):
            drawing.create_oval(51, y-7, 65, y+7, fill=SOFT,
                                outline=SAGE, width=2)
            drawing.create_line(54, y, 58, y+4, 64, y-4,
                                fill=SAGE, width=2)
            drawing.create_line(76, y, 127, y, fill="#A8BEB5", width=3)

        copy = tk.Frame(panel, bg=PALE_BLUE)
        copy.pack(side="left", padx=32, pady=29)
        tk.Label(copy, text="Every step counts", bg=PALE_BLUE, fg=INK,
                 font=("Arial", 18, "bold")).pack(anchor="w")
        tk.Label(copy, text="See your activities and check-ins at a glance.",
                 bg=PALE_BLUE, fg=MUTED, font=("Arial", 12)
                 ).pack(anchor="w", pady=(7, 0))

    def _overview(self, parent):
        sessions = self._sessions()
        history = self.dashboard.get_score_history()
        latest = history[-1] if history else None
        metrics = (
            ("Activities completed", str(len(sessions)), "Your guided practice"),
            ("Check-ins", str(len(history)), "Moments of reflection"),
            ("Latest check-in",
             f"{latest['total_score']:.1f} / 50" if latest else "—",
             latest["date"] if latest else "No check-in yet"),
        )
        row = tk.Frame(parent, bg=PAGE)
        row.pack()
        for index, (title, value, caption) in enumerate(metrics):
            background = SOFT if index == 1 else CARD
            card = RoundedCard(row, width=270, padding=20, fill=background)
            card.pack(side="left", padx=(0, 27) if index < 2 else 0)
            tk.Label(card.content, text=title, bg=background, fg=MUTED,
                     font=("Arial", 12, "bold")).pack(anchor="center")
            tk.Label(card.content, text=value, bg=background, fg=SAGE,
                     font=("Arial", 24, "bold")).pack(anchor="center", pady=(10, 4))
            tk.Label(card.content, text=caption, bg=background, fg=MUTED,
                     font=("Arial", 11)).pack(anchor="center")

    def show_section(self, section):
        for widget in self.tabs.winfo_children():
            widget.destroy()
        for widget in self.content_frame.winfo_children():
            widget.destroy()
        buttons_row = tk.Frame(self.tabs, bg=PAGE)
        buttons_row.pack(anchor="center")
        for key, label, icon in (
            ("activity", "Activities", "activity"),
            ("mood", "Mood after activities", "mood"),
            ("checkin", "Check-ins", "checkin"),
        ):
            ProgressButton(
                buttons_row, label,
                lambda selected=key: self.show_section(selected),
                icon, width=275 if key == "mood" else 210,
                selected=key == section,
            ).pack(side="left", padx=7)
        if section == "activity":
            self.show_activity_history()
        elif section == "mood":
            self.show_mood_trends()
        else:
            self.show_checkin_history()

    def _heading(self, title, description):
        tk.Label(self.content_frame, text=title, bg=CARD, fg=INK,
                 font=("Arial", 18, "bold")).pack(anchor="center")
        tk.Label(self.content_frame, text=description, bg=CARD, fg=MUTED,
                 font=("Arial", 12), wraplength=860, justify="center"
                 ).pack(anchor="center", pady=(5, 18))

    def _empty(self, message):
        tk.Label(self.content_frame, text=message, bg=CARD, fg=MUTED,
                 font=("Arial", 13), wraplength=800, justify="left"
                 ).pack(anchor="w", pady=(12, 22))

    def _row(self):
        row = tk.Frame(self.content_frame, bg=CARD)
        row.pack(fill="x", pady=(0, 12))
        return row

    def show_activity_history(self):
        self._heading("Activity history",
                      "Your completed guided activities, most recent first.")
        sessions = self._sessions()
        if not sessions:
            self._empty("No activities completed yet. A short activity is a good place to start.")
            return
        for index, session in enumerate(sessions):
            row = tk.Frame(self.content_frame, bg=CARD)
            row.pack(fill="x", padx=4, pady=(0, 10))
            details = tk.Frame(row, bg=CARD)
            details.pack(side="left", fill="x", expand=True)
            tk.Label(details, text=session["title"], bg=CARD, fg=INK,
                     font=("Arial", 14, "bold")).pack(anchor="w")
            tk.Label(details, text=f"Completed {session['date_completed']}",
                     bg=CARD, fg=MUTED, font=("Arial", 11)
                     ).pack(anchor="w", pady=(3, 0))
            before, after = session["mood_before"], session["mood_after"]
            if before is not None and after is not None:
                change = float(after) - float(before)
                mood_text = f"Mood {before}/5 → {after}/5   ({change:+.1f})"
            else:
                mood_text = "Mood not recorded"
            tk.Label(row, text=mood_text, bg=SOFT, fg=INK,
                     font=("Arial", 11), padx=12, pady=8
                     ).pack(side="right", padx=(16, 0))
            if index < len(sessions) - 1:
                tk.Frame(self.content_frame, bg=SOFT, height=1).pack(
                    fill="x", padx=4, pady=(0, 12))

    def show_mood_trends(self):
        self._heading("Mood after activities",
                      "Compare how you felt before and after each guided activity.")
        measured = [session for session in self._sessions()
                    if session["mood_before"] is not None
                    and session["mood_after"] is not None]
        if not measured:
            self._empty("No before-and-after mood ratings yet. Complete an activity to see them here.")
            return
        for session in measured:
            row = self._row()
            tk.Label(row, text=session["title"], bg=CARD, fg=INK,
                     font=("Arial", 13, "bold")).pack(anchor="w")
            tk.Label(row, text=session["date_completed"], bg=CARD, fg=MUTED,
                     font=("Arial", 11)).pack(anchor="w", pady=(2, 8))
            for label, score, color in (
                ("Before", float(session["mood_before"]), BLUE),
                ("After", float(session["mood_after"]), SAGE),
            ):
                line = tk.Frame(row, bg=CARD)
                line.pack(anchor="w", pady=2)
                tk.Label(line, text=label, width=7, anchor="w", bg=CARD,
                         fg=MUTED, font=("Arial", 11)).pack(side="left")
                bar = tk.Canvas(line, width=190, height=14, bg=CARD,
                                highlightthickness=0)
                bar.pack(side="left")
                bar.create_rectangle(0, 2, 185, 12, fill=SOFT, outline="")
                bar.create_rectangle(0, 2, max(0, min(185, 37 * score)), 12,
                                     fill=color, outline="")
                tk.Label(line, text=f"{score:g} / 5", bg=CARD, fg=INK,
                         font=("Arial", 11)).pack(side="left", padx=(10, 0))

    def _weekly_chart(self):
        week = self.dashboard.get_weekly_category_scores()
        categories = list(dict.fromkeys(
            category for _, category, *_ in CheckInQuestions.QUESTION_DATA
        ))
        colors = {
            category: CATEGORY_COLORS[index % len(CATEGORY_COLORS)]
            for index, category in enumerate(categories)
        }

        width, height = 760, 260
        left, top, bottom = 44, 12, 36
        plot_height = height - top - bottom
        slot = (width - left) / len(week)
        bar_width = 56

        def y_for(score):
            return top + plot_height - score * plot_height / MAX_DAY_SCORE

        chart = tk.Canvas(self.content_frame, width=width, height=height,
                          bg=CARD, highlightthickness=0)
        chart.pack(anchor="center")

        for value in range(0, MAX_DAY_SCORE + 1, 10):
            y = y_for(value)
            chart.create_line(left, y, width, y, fill=SOFT)
            chart.create_text(left - 8, y, text=str(value), anchor="e",
                              fill=MUTED, font=("Arial", 10))

        for index, day in enumerate(week):
            x_center = left + slot * index + slot / 2
            date = datetime.date.fromisoformat(day["date"])
            chart.create_text(x_center, height - bottom + 14,
                              text=f"{date.month}/{date.day}",
                              fill=MUTED, font=("Arial", 11))

            if day["categories"] is None:
                chart.create_text(x_center, y_for(0) - 10, text="No check-in",
                                  fill=MUTED, font=("Arial", 9))
                continue

            stacked = 0
            for category in categories:
                points = day["categories"].get(category)
                if not points:
                    continue
                chart.create_rectangle(
                    x_center - bar_width / 2, y_for(stacked + points),
                    x_center + bar_width / 2, y_for(stacked),
                    fill=colors[category], outline="")
                stacked += points

        self._chart_legend(categories, colors)

    def _chart_legend(self, categories, colors):
        legend = tk.Frame(self.content_frame, bg=CARD)
        legend.pack(anchor="center", pady=(14, 22))
        for index, category in enumerate(categories):
            row, column = divmod(index, 3)
            swatch = tk.Canvas(legend, width=12, height=12, bg=CARD,
                               highlightthickness=0)
            swatch.create_rectangle(0, 0, 12, 12, fill=colors[category], outline="")
            swatch.grid(row=row, column=column * 2, padx=(0, 6), pady=3)
            tk.Label(legend, text=category, bg=CARD, fg=INK,
                     font=("Arial", 11)).grid(row=row, column=column * 2 + 1,
                                              sticky="w", padx=(0, 28), pady=3)

    def show_checkin_history(self):
        self._heading("Check-in history",
                      "Your category scores for the last 7 days, then each check-in.")
        self._weekly_chart()

        tk.Label(self.content_frame, text="All check-ins", bg=CARD, fg=INK,
                 font=("Arial", 15, "bold")).pack(anchor="w", pady=(0, 8))
        history = self.dashboard.get_score_history()
        if not history:
            self._empty("No completed check-ins yet. Your first check-in will appear here.")
            return
        for check_in in reversed(history):
            row = self._row()
            tk.Label(row, text=check_in["date"], bg=CARD, fg=INK,
                     font=("Arial", 13, "bold")).pack(side="left")
            tk.Label(row, text=f"{check_in['total_score']:.1f} / 50",
                     bg=CARD, fg=SAGE, font=("Arial", 13, "bold")
                     ).pack(side="right")
