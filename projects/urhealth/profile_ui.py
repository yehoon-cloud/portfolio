"""Profile page styled to match the dashboard, progress, and habits pages."""

import tkinter as tk
from pathlib import Path

from PIL import Image, ImageTk

from ui_components import CARD, INK, MUTED, PAGE, SAGE, SOFT, RoundedButton, RoundedCard


class ProfileButton(RoundedButton):
    """A labeled pill button with a simple line icon."""

    def __init__(self, parent, text, command, icon, width=170, selected=False):
        color = "white" if selected else INK
        super().__init__(
            parent, text, command, width=width, height=42,
            fill=SAGE if selected else SOFT,
            foreground=color, hover=INK if selected else "#D3E4DB",
            font=("Arial", 11, "bold"), icon=icon,
        )
        x, y = 23, 21
        if icon == "back":
            self.create_line(x+7, y, x-7, y, fill=color, width=2)
            self.create_line(x-7, y, x-1, y-6, fill=color, width=2)
            self.create_line(x-7, y, x-1, y+6, fill=color, width=2)
        elif icon == "account":
            self.create_oval(x-5, y-9, x+5, y+1, outline=color, width=2)
            self.create_arc(x-10, y-1, x+10, y+13, start=0, extent=180,
                            style="arc", outline=color, width=2)
        elif icon == "wellness":
            self.create_line(x-10, y+5, x-4, y-2, x+1, y+2, x+9, y-7,
                             fill=color, width=2, smooth=True)
        elif icon == "edit":
            self.create_line(x-6, y+6, x+6, y-6, fill=color, width=2)
            self.create_line(x-8, y+8, x-3, y+7, fill=color, width=2)
        elif icon == "save":
            self.create_line(x-8, y, x-2, y+6, x+8, y-7,
                             fill=color, width=2, smooth=True)
        elif icon == "details":
            self.create_oval(x-9, y-6, x+9, y+6, outline=color, width=2)
            self.create_oval(x-2, y-2, x+2, y+2, fill=color, outline=color)


class ProfileUI:
    CARD_WIDTH = 860

    def __init__(self, parent, dashboard, on_back, on_details, on_logout):
        self.parent = parent
        self.dashboard = dashboard
        self.on_back = on_back
        self.on_details = on_details
        self.on_logout = on_logout
        self.show_profile_page()

    def show_profile_page(self):
        self.profile_frame = tk.Frame(self.parent, bg=PAGE)
        self.profile_frame.pack(fill="both", expand=True, padx=20, pady=20)

        header = tk.Frame(self.profile_frame, bg=PAGE,
                          width=self.CARD_WIDTH, height=88)
        header.pack(anchor="center", pady=(10, 16))
        header.pack_propagate(False)
        ProfileButton(header, "Dashboard", self.on_back, "back",
                      width=170).place(x=0, y=8)
        logo_path = Path(__file__).resolve().parent / "assets" / "URHealth_logo.png"
        logo = Image.open(logo_path).convert("RGBA")
        self.profile_logo = ImageTk.PhotoImage(
            logo.resize((68, 68), Image.Resampling.LANCZOS)
        )
        tk.Label(header, image=self.profile_logo, bg=PAGE,
                 borderwidth=0).place(x=self.CARD_WIDTH - 78, y=3)
        tk.Label(header, text="Your profile", bg=PAGE, fg=INK,
                 font=("Arial", 26, "bold")).pack(anchor="center")
        tk.Label(header, text="Your details and the progress you've made.",
                 bg=PAGE, fg=MUTED, font=("Arial", 13)
                 ).pack(anchor="center", pady=(5, 0))

        self.tabs = tk.Frame(self.profile_frame, bg=PAGE)
        self.tabs.pack(anchor="center", pady=(0, 16))
        self.content_frame = tk.Frame(self.profile_frame, bg=PAGE)
        self.content_frame.pack(anchor="center")
        self.show_account_info()

    def _tabs(self, selected):
        for widget in self.tabs.winfo_children():
            widget.destroy()
        ProfileButton(self.tabs, "Account info", self.show_account_info,
                      "account", width=180, selected=selected == "account"
                      ).pack(side="left", padx=7)
        ProfileButton(self.tabs, "Wellness overview",
                      self.show_wellness_overview, "wellness", width=235,
                      selected=selected == "wellness").pack(side="left", padx=7)

    def clear_profile_content(self):
        for widget in self.content_frame.winfo_children():
            widget.destroy()

    def _card(self, title, description, parent=None, width=None, side=None):
        card = RoundedCard(parent or self.content_frame,
                           width=width or self.CARD_WIDTH, padding=24)
        if side:
            card.pack(side=side, anchor="n",
                      padx=(0, 20) if side == "left" else 0)
        else:
            card.pack(anchor="center", pady=(0, 14))
        tk.Label(card.content, text=title, bg=CARD, fg=INK,
                 font=("Arial", 19, "bold")).pack(anchor="center")
        tk.Label(card.content, text=description, bg=CARD, fg=MUTED,
                 font=("Arial", 12), wraplength=740, justify="center"
                 ).pack(anchor="center", pady=(5, 12))
        return card.content

    def _field(self, parent, label, value):
        row = tk.Frame(parent, bg=CARD)
        row.pack(fill="x", pady=7)
        tk.Label(row, text=label, bg=CARD, fg=MUTED,
                 font=("Arial", 12, "bold"), width=16,
                 anchor="w").pack(side="left")
        tk.Label(row, text=value or "Not provided", bg=CARD, fg=INK,
                 font=("Arial", 12), wraplength=315,
                 justify="left", anchor="w").pack(side="left")

    def show_account_info(self):
        self._tabs("account")
        self.clear_profile_content()
        row = tk.Frame(self.content_frame, bg=PAGE)
        row.pack(anchor="center")
        card = self._card("Account information",
                          "The personal details saved to your profile.",
                          parent=row, width=530, side="left")
        profile = self.dashboard.database.get_profile(self.dashboard.user_id)
        name, email, birth_date, bio = profile or ("", "", "", "")
        self._field(card, "Display name", name)
        self._field(card, "Email", email)
        self._field(card, "Date of birth", birth_date)
        self._field(card, "About me", bio)
        ProfileButton(card, "Edit profile", self.show_edit_fields, "edit",
                      width=170, selected=True).pack(anchor="center", pady=(12, 0))
        self._wellness_snapshot(row)

    def _wellness_snapshot(self, parent):
        card = RoundedCard(parent, width=310, padding=22, fill=SOFT)
        card.pack(side="left", anchor="n")
        stats = self.dashboard.get_profile_stats()
        tk.Label(card.content, text="Wellness at a glance", bg=SOFT, fg=INK,
                 font=("Arial", 16, "bold"), wraplength=250,
                 justify="center").pack(anchor="center", pady=(0, 12))
        if stats is None:
            tk.Label(card.content, text="Your check-ins will appear here.",
                     bg=SOFT, fg=MUTED, font=("Arial", 12),
                     wraplength=250, justify="center").pack(anchor="center")
        else:
            latest = self.dashboard.get_latest_summary()
            for label, value in (
                ("Check-ins", str(stats["total_check_ins"])),
                ("Latest score", f"{latest['total_score']:.1f} / 50"),
                ("Current streak", f"{self.dashboard.get_check_in_streak()} days"),
            ):
                tk.Label(card.content, text=label, bg=SOFT, fg=MUTED,
                         font=("Arial", 11)).pack(anchor="center", pady=(4, 0))
                tk.Label(card.content, text=value, bg=SOFT, fg=SAGE,
                         font=("Arial", 14, "bold")).pack(anchor="center")
        ProfileButton(card.content, "View wellness",
                      self.show_wellness_overview, "wellness",
                      width=175).pack(anchor="center", pady=(16, 0))

    def show_edit_fields(self):
        self._tabs("account")
        self.clear_profile_content()
        card = self._card("Edit profile",
                          "Update the details you would like to keep here.")
        profile = self.dashboard.database.get_profile(self.dashboard.user_id)
        values = profile or ("", "", "", "")
        self.display_name_var = tk.StringVar(value=values[0] or "")
        self.email_var = tk.StringVar(value=values[1] or "")
        self.date_of_birth_var = tk.StringVar(value=values[2] or "")
        self.bio_var = tk.StringVar(value=values[3] or "")
        for label, variable in (
            ("Display name", self.display_name_var),
            ("Email", self.email_var),
            ("Date of birth", self.date_of_birth_var),
            ("About me", self.bio_var),
        ):
            row = tk.Frame(card, bg=CARD)
            row.pack(anchor="center", pady=7)
            tk.Label(row, text=label, bg=CARD, fg=INK, width=16,
                     anchor="w", font=("Arial", 12)).pack(side="left")
            tk.Entry(row, textvariable=variable, font=("Arial", 12),
                     width=42, relief="solid", bd=1).pack(side="left")
        buttons = tk.Frame(card, bg=CARD)
        buttons.pack(anchor="center", pady=(18, 0))
        ProfileButton(buttons, "Cancel", self.show_account_info, "back",
                      width=125).pack(side="left", padx=6)
        ProfileButton(buttons, "Save profile", self.save_profile, "save",
                      width=170, selected=True).pack(side="left", padx=6)

    def save_profile(self):
        self.dashboard.database.save_profile(
            self.dashboard.user_id,
            self.display_name_var.get(),
            self.email_var.get(),
            self.date_of_birth_var.get(),
            self.bio_var.get(),
        )
        self.show_account_info()

    def show_wellness_overview(self):
        self._tabs("wellness")
        self.clear_profile_content()
        stats = self.dashboard.get_profile_stats()
        summary = self._card("Wellness overview",
                             "A gentle summary of your check-ins.")
        if stats is None:
            tk.Label(summary, text="Complete a check-in to see your summary.",
                     bg=CARD, fg=MUTED, font=("Arial", 12)
                     ).pack(anchor="center")
        else:
            streak = self.dashboard.get_check_in_streak()
            metrics = tk.Frame(summary, bg=CARD)
            metrics.pack(anchor="center")
            for title, value in (
                ("Check-ins", str(stats["total_check_ins"])),
                ("Average", f"{stats['average_score']:.1f} / 50"),
                ("Streak", f"{streak} day{'s' if streak != 1 else ''}"),
            ):
                cell = tk.Frame(metrics, bg=CARD, width=230)
                cell.pack(side="left", padx=15)
                tk.Label(cell, text=title, bg=CARD, fg=MUTED,
                         font=("Arial", 11, "bold")).pack(anchor="center")
                tk.Label(cell, text=value, bg=CARD, fg=SAGE,
                         font=("Arial", 20, "bold")
                         ).pack(anchor="center", pady=(5, 0))
            tk.Label(summary,
                     text=f"Latest check-in: {stats['last_check_in']}",
                     bg=CARD, fg=MUTED, font=("Arial", 11)
                     ).pack(anchor="center", pady=(14, 0))
            tk.Label(
                summary,
                text=(f"Highest: {stats['best_score']:.1f} / 50   ·   "
                      f"Lowest: {stats['lowest_score']:.1f} / 50"),
                bg=CARD, fg=MUTED, font=("Arial", 11),
            ).pack(anchor="center", pady=(5, 0))
            comparison = self.dashboard.get_survey_comparison()
            if comparison is not None:
                change = comparison["score_change"]
                trend = (
                    f"Up {change:.1f} from your previous check-in"
                    if change > 0 else
                    f"Down {abs(change):.1f} from your previous check-in"
                    if change < 0 else
                    "Same as your previous check-in"
                )
                tk.Label(summary, text=trend, bg=CARD, fg=INK,
                         font=("Arial", 11)).pack(anchor="center", pady=(8, 0))

        history = list(reversed(self.dashboard.get_score_history()))
        history_card = self._card(
            f"Past check-ins ({len(history)})",
            "Review previous check-ins and their details.",
        )
        if not history:
            tk.Label(history_card, text="No completed check-ins yet.",
                     bg=CARD, fg=MUTED, font=("Arial", 12)
                     ).pack(anchor="center")
        for check_in in history:
            row = tk.Frame(history_card, bg=CARD)
            row.pack(fill="x", pady=5)
            tk.Label(row, text=check_in["date"], bg=CARD, fg=INK,
                     font=("Arial", 12, "bold")).pack(side="left")
            ProfileButton(
                row, "Details",
                lambda check_in_id=check_in["check_in_id"]:
                    self.on_details(check_in_id),
                "details", width=125,
            ).pack(side="right")
            tk.Label(row, text=f"{check_in['total_score']:.1f} / 50",
                     bg=CARD, fg=SAGE, font=("Arial", 12, "bold")
                     ).pack(side="right", padx=(0, 16))

        completed = self.dashboard.get_completed_activities()
        activities_card = self._card(
            f"Completed activities ({len(completed)})",
            "Activities you've made time for.",
        )
        if not completed:
            tk.Label(activities_card, text="No completed activities yet.",
                     bg=CARD, fg=MUTED, font=("Arial", 12)
                     ).pack(anchor="center")
        for activity in completed[:10]:
            row = tk.Frame(activities_card, bg=CARD)
            row.pack(fill="x", pady=5)
            tk.Label(row, text=activity["title"], bg=CARD, fg=INK,
                     font=("Arial", 12)).pack(side="left")
            tk.Label(row, text=activity["date"], bg=CARD, fg=MUTED,
                     font=("Arial", 11)).pack(side="right")

    def show_profile_overview(self):
        self.show_account_info()
