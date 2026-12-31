

import tkinter as tk
import subprocess
import sys
import os
import webbrowser
import math
import time
import weakref

from tkinter import ttk, messagebox

from activities_ui import ActivitiesUI
from profile_ui import ProfileUI
from progress_ui import ProgressUI
from habits_ui import HabitTrackerUI
from Mentalhealth_resources import CRISIS_RESOURCES
from PIL import Image, ImageTk
from pathlib import Path

os.chdir(os.path.dirname(os.path.abspath(__file__)))

from ui_components import (
    PAGE, CARD, INK, MUTED, SAGE, SOFT, BLUE, DEEP_BLUE, PALE_BLUE, NAV,
    WARM_YELLOW, RoundedButton, RoundedCard
)

class DashboardUI:
    def __init__(self, root, dashboard, show_page, show_dashboard, on_logout = None):
        self.root = root
        self.dashboard = dashboard
        self.show_page = show_page
        self.show_dashboard = show_dashboard
        self.on_logout = on_logout

        self.root.title("URHealth DashBoard")
        self.root.geometry("1200x800")
        self.root.minsize(900, 600)
        self.root.resizable(True, True)
        self.root.configure(bg = PAGE)

        self.logo = Image.open("assets/URHealth_logo.png") 
        self.logo = self.logo.resize((75,75))
        self.photo = ImageTk.PhotoImage(self.logo)

        self.resources_page = None
        self.profile_page = None
        self.progress_page = None
        self.habits_page = None
        self.activities_page = None
        self.activities_ui = None
        

        self.touchpad_scroll_accumulator = 0
        self._scroll_bound_widgets = weakref.WeakSet()

        self.resources_page = None
        self.profile_page = None

        self.create_widgets()

    def add_vert_divider(self, parent):
        divider = tk.Frame(
            parent,
            bg="black",
            width=3
        )

        divider.place(
            relx=1.0,
            rely=0,
            relheight=1.0,
            anchor="ne"
        )

        return divider

   
    def bind_mousewheel(self, widget):
        """Handle gestures before a child canvas consumes them."""
        if widget not in self._scroll_bound_widgets:
            widget.bind("<MouseWheel>", self.on_mousewheel, add="+")
            widget.bind("<Button-4>", self.on_mousewheel, add="+")
            widget.bind("<Button-5>", self.on_mousewheel, add="+")
            try:
                widget.bind("<TouchpadScroll>", self.on_touchpad_scroll,
                            add="+")
            except tk.TclError:
                pass
            self._scroll_bound_widgets.add(widget)
        for child in widget.winfo_children():
            self.bind_mousewheel(child)

    def _resize_canvas_window(self, event):
        """Keep the embedded page as wide as the visible canvas."""
        self.canvas.itemconfigure(
            self.canvas_window,
            width = event.width
        )
        self.root.after_idle(self._sync_canvas_window)

    def _sync_canvas_window(self, event = None):
        """Fill the viewport while still allowing taller pages to scroll."""
        viewport_height = max(1, self.canvas.winfo_height())
        content_height = max(1, self.scrollable_frame.winfo_reqheight())
        target_height = max(viewport_height, content_height)
        current_value = self.canvas.itemcget(
            self.canvas_window,
            "height"
        )
        current_height = int(float(current_value)) if current_value else 0

        if current_height != target_height:
            self.canvas.itemconfigure(
                self.canvas_window,
                height = target_height
            )

        self.canvas.configure(
            scrollregion = self.canvas.bbox("all")
        )

    def start_background_animation(self):
        start_time = time.monotonic()
        previous_color = PAGE

        def blend(first, second, amount):
            first = first.lstrip("#")
            second = second.lstrip("#")
            channels = [
                round(
                    int(first[i:i + 2], 16) * (1 - amount)
                    + int(second[i:i + 2], 16) * amount
                )
                for i in (0, 2, 4)
            ]
            return "#{:02x}{:02x}{:02x}".format(*channels)

        def update_background(widget, old_color, new_color):
            try: 
                if widget.cget("bg") in (old_color, PAGE):
                    widget.configure(bg = new_color)
            except tk.TclError:
                pass

            for child in widget.winfo_children():
                update_background(child, old_color, new_color)

        def animate():
            nonlocal previous_color

            if not self.scrollable_frame.winfo_exists():
                return

            elapsed = time.monotonic() - start_time
            amount = (1 - math.cos(2 * math.pi * elapsed / 22)) / 2
            new_color = blend("#F6F0E7", "#E4EFEC", amount)

            update_background(self.root, previous_color, new_color)
            previous_color = new_color
            self.scrollable_frame.after(100, animate)

        animate()

    def create_widgets(self):
        self.canvas = tk.Canvas(
            self.root,
            bg = PAGE,
            highlightthickness = 0,
            takefocus=True
        )
        self.canvas.bind(
            "<Enter>",
            lambda event: self.canvas.focus_set()
        )

        self.scrollbar = tk.Scrollbar(
            self.root, 
            orient = "vertical",
            command = self.canvas.yview
        )

        self.scrollable_frame = tk.Frame(
            self.canvas,
            bg = PAGE
        )

        self.scrollable_frame.bind(
            "<Configure>",
            self._sync_canvas_window
        )

        self.canvas_window = self.canvas.create_window(
            (0,0),
            window = self.scrollable_frame,
            anchor = "nw"
        )
        self.canvas.bind(
            "<Configure>",
            self._resize_canvas_window
        )
        self.canvas.configure(
            yscrollcommand= self.scrollbar.set
        )
        self.canvas.pack(
            side = tk.LEFT,
            fill = "both",
            expand = True
        )
        self.scrollbar.pack(
            side = tk.RIGHT,
            fill = "y"
        ) 

        
        self.navbar = tk.Frame(
            self.scrollable_frame,
            bg = NAV,
            height = 45
        )
        self.navbar.pack(
            fill = "x",
            padx = 20,
            pady = (10,20)
        )

        self.nav_logo = tk.Label(
            self.navbar,
            image = self.photo,
            bg = NAV 
        )
        self.nav_logo.pack(
            side = "left",
            padx = (15,10)
        )

        self.nav_title = tk.Label(
            self.navbar,
            text = "URHealth",
            bg = NAV,
            fg = INK,
            font = ("Arial", 24, "bold")
        )
        self.nav_title.pack(
            side = "left"
        )

        self.nav_buttons = tk.Frame(
            self.navbar,
            bg = NAV
        )
        self.nav_buttons.pack(
            side = "left",
            padx = 15
        )

        self.dashboard_button = RoundedButton(
            self.nav_buttons, "Dashboard", self.show_dashboard_page,
            width=120, height=42, fill="#C9DDDA", foreground=INK, hover="#BDD4D0",
            font=("Arial", 12, "bold")
        )
        self.dashboard_button.pack(side = "left", padx = 5)

        self.progress_button = RoundedButton(
            self.nav_buttons, "Progress", self.show_progress_page,
            width=100, height=42, fill=NAV, foreground=INK, hover="#C9DDDA",
            font=("Arial", 12, "bold")
        )
        self.progress_button.pack(side = "left", padx = 5)

        self.habits_button = RoundedButton(
            self.nav_buttons, "Habits", self.show_habits_page,
            width=100, height=42, fill=NAV, foreground=INK, hover="#C9DDDA",
            font=("Arial", 12, "bold")
        )
        self.habits_button.pack(side = "left", padx = 5)

        self.resources_button = RoundedButton(
            self.nav_buttons, "Resources", self.show_resources_page,
            width=115, height=42, fill=NAV, foreground=INK, hover="#C9DDDA",
            font=("Arial", 12, "bold")
        )
        self.resources_button.pack(side = "left", padx = 5)

        self.profile_button = RoundedButton(
            self.nav_buttons, "Profile", self.show_profile_page,
            width=100, height=42, fill=NAV, foreground=INK, hover="#C9DDDA",
            font=("Arial", 12, "bold")
        )
        self.profile_button.pack(side = "left", padx = 5)

        self.logout_button = RoundedButton(
            self.nav_buttons, "Log Out", self.log_out,
            width=100, height=42, fill=NAV, foreground=INK, hover="#C9DDDA",
            font=("Arial", 12, "bold")
        )
        self.logout_button.pack(
            side = "right",
            padx = 15
        )

        self.main_content = tk.Frame(
            self.scrollable_frame,
            bg=PAGE
        )

        self.main_content.pack(
            anchor="center",
            pady=20
        )

        self.header_card = RoundedCard(self.main_content, width=820, padding=36)
        self.header_frame = self.header_card.content

        self.header_card.pack(anchor="center", pady=(10, 16))

        tk.Label(
            self.header_frame, text="A MOMENT FOR YOU", bg=CARD,
            fg="#827451", font=("Arial", 11, "bold")
        ).pack(pady=(0, 8))
        tk.Frame(self.header_frame, bg=WARM_YELLOW, width=72, height=3).pack(
            pady=(0, 14))

        self.welcome_label = tk.Label(
            self.header_frame,
            text="How are you feeling today?",
            font=("Arial", 28, "bold"),
            fg=INK,
            bg=CARD
        )
        self.welcome_label.pack(pady=(0, 10))

        tk.Label(
            self.header_frame,
            text="Take a moment to check in with yourself.",
            font=("Arial", 15),
            fg=MUTED,
            bg=CARD
        ).pack(pady=(0, 24))

        self.button_frame = tk.Frame(
            self.header_frame,
            bg=CARD
        )
        self.button_frame.pack()

        self.check_in_button = RoundedButton(
            self.button_frame, "Start Check-In", self.start_check_in,
            width=220, height=54, fill=SAGE, hover=INK
        )
        self.check_in_button.pack(side="left", padx=(0, 14))

        self.activities_button = RoundedButton(
            self.button_frame, "Guided Activities", self.open_activities_page,
            width=220, height=54, fill=PALE_BLUE, foreground=DEEP_BLUE,
            hover="#D8E6EA", icon="breathing"
        )
        self.activities_button.pack(side="left")

        self.refresh_button = tk.Label(
            self.header_frame, text="Refresh dashboard", font=("Arial", 11, "underline"),
            bg=CARD, fg=MUTED, cursor="hand2"
        )
        self.refresh_button.bind("<Button-1>", lambda event: self.refresh_dashboard())
        self.refresh_button.pack(pady=(18, 0))
        self.info_wrapper = tk.Frame(self.main_content, bg=PAGE)
        self.info_wrapper.pack(anchor="center", pady=(6, 30))

        self.latest_section = tk.Frame(self.info_wrapper, bg=PAGE)
        self.latest_section.pack(fill="x", pady=(0, 16))
        self.section_title(self.latest_section, "Your latest check-in")
        latest_row = tk.Frame(self.latest_section, bg=PAGE)
        latest_row.pack()

        self.score_card = RoundedCard(latest_row, width=495, fixed_height=310)
        self.score_frame = self.score_card.content
        self.score_card.pack(side="left", anchor="n", padx=(0, 15))
        self.display_scores()

        self.next_step_card = RoundedCard(
            latest_row, width=495, fixed_height=310, fill=SOFT
        )
        self.next_step_frame = self.next_step_card.content
        self.next_step_card.pack(side="left", anchor="n", padx=(15, 0))
        self.display_next_step()

        self.progress_section = tk.Frame(self.info_wrapper, bg=PAGE)
        self.progress_section.pack(fill="x", pady=(0, 16))
        self.section_title(self.progress_section, "Your progress")
        progress_row = tk.Frame(self.progress_section, bg=PAGE)
        progress_row.pack()

        self.history_card = RoundedCard(progress_row, width=495, fixed_height=260)
        self.history_frame = self.history_card.content
        self.history_card.pack(side="left", anchor="n", padx=(0, 15))
        self.display_score_history()

        self.survey_comparison_card = RoundedCard(progress_row, width=495, fixed_height=260)
        self.survey_comparison_frame = self.survey_comparison_card.content
        self.survey_comparison_card.pack(side="left", anchor="n", padx=(15, 0))
        self.display_survey_comparison()

        self.resources_section = tk.Frame(self.info_wrapper, bg=PAGE)
        self.resources_section.pack(fill="x")
        self.section_title(self.resources_section, "Explore resources")
        self.recommendation_card = RoundedCard(self.resources_section, width=1020)
        self.recommendation_frame = self.recommendation_card.content
        self.recommendation_card.pack()
        self.display_recommendations()

        try:
            self.root.bind_all("<TouchpadScroll>", self.on_touchpad_scroll, add = "+")
        except tk.TclError:
            pass
        self.root.bind_all("<MouseWheel>", self.on_mousewheel)
        self.root.bind_all("<Button-4>", self.on_mousewheel, add="+")
        self.root.bind_all("<Button-5>", self.on_mousewheel, add="+")
        self.bind_mousewheel(self.scrollable_frame)

        self.start_background_animation()

    def handle_nagivation():
        pass

    def log_out(self):
        if self.on_logout is None:
            return

        for event in ("<MouseWheel>", "<Button-4>", "<Button-5>"):
            self.root.unbind_all(event)
        try:
            self.root.unbind_all("<TouchpadScroll>")
        except tk.TclError:
            pass

        self.on_logout()

    def open_activities_page(self):
        self.close_open_page()
        self.main_content.pack_forget()

        self.activities_page = tk.Frame(
            self.scrollable_frame,
            bg=PAGE
        )
        self.activities_page.pack(
            fill="both",
            expand=True,
            padx=20,
            pady=20
        )

        self.activities_ui = ActivitiesUI(
            self.activities_page,
            self.dashboard,
            self.dashboard.activity_manager,
            self.show_dashboard_page,
            scroll_to_top=self._scroll_activities_to_top,
        )

        self.canvas.yview_moveto(0)
        self.root.after_idle(self._sync_canvas_window)

    def _scroll_activities_to_top(self):
        """Show the new activity screen after its shorter layout is measured."""
        if self.activities_page is None or not self.activities_page.winfo_exists():
            return
        self.scrollable_frame.update_idletasks()
        self._sync_canvas_window()
        self.canvas.yview_moveto(0)
    
    def _card_at_event(self, event):
        widget = event.widget
        while widget is not None:
            if isinstance(widget, RoundedCard) and widget.fixed_height is not None:
                return widget
            widget = widget.master
        return None

    def on_touchpad_scroll(self, event):
        delta_y = event.delta & 0xFFFF
        if delta_y >= 32768:
            delta_y -= 65536
        if delta_y == 0:
            return
        direction = -1 if delta_y > 0 else 1
        card = self._card_at_event(event)
        if card is not None and card.scroll(direction):
            return "break"
        self._sync_canvas_window()
        scroll_region = self.canvas.bbox("all")
        if scroll_region:
            scrollable_height = scroll_region[3] - scroll_region[1]
            if scrollable_height > 0:
                position = self.canvas.yview()[0]
                self.canvas.yview_moveto(position - delta_y / scrollable_height)
        return "break"
    
    def on_mousewheel(self, event):
        direction = -1 if event.num == 4 or event.delta > 0 else 1
        card = self._card_at_event(event)
        if card is not None and card.scroll(direction):
            return "break"
        self._sync_canvas_window()
        self.canvas.yview_scroll(direction, "units")
        return "break"

    def start_check_in(self):
        if self.dashboard.has_completed_check_in_today():
            messagebox.showinfo(
                "Check-In Already Completed",
                "You have already completed a Check-In today."
            )
            return

        file = Path(__file__).with_name("URHealth.py")
        subprocess.Popen([
            sys.executable,
            str(file),
            str(self.dashboard.user_id)
        ])
        self.root.destroy()
    
    def close_open_page(self):
        if self.resources_page is not None:
            self.resources_page.destroy()
            self.resources_page = None

        if self.profile_page is not None:
            self.profile_page.profile_frame.destroy()
            self.profile_page = None

        if self.progress_page is not None:
            self.progress_page.destroy()
            self.progress_page = None

        if self.habits_page is not None:
            self.habits_page.destroy()
            self.habits_page = None

        if self.activities_page is not None:
            self.activities_page.destroy()
            self.activities_page = None
            self.activities_ui = None

    def show_profile_page(self):
        self.close_open_page()

        self.main_content.pack_forget()

        self.profile_page = ProfileUI(
            self.scrollable_frame,
            self.dashboard,
            self.show_dashboard_page,
            self.show_check_in_details,
            self.log_out
        )

        self.canvas.yview_moveto(0)
        self.scrollable_frame.update_idletasks()
        self.canvas.configure(
            scrollregion=self.canvas.bbox("all")
        )
        self.root.after_idle(self._sync_canvas_window)

    def resource_button(self, parent, text, command, kind, width=110,
                        fill=SOFT, foreground=INK):
        """An icon and label together make resource actions easy to scan."""
        button = RoundedButton(
            parent, text, command, width=width, height=40,
            fill=fill, foreground=foreground, hover="#D3E4DB",
            font=("Arial", 11, "bold"), icon=kind,
        )
        color = foreground
        if kind == "back":
            button.create_line(30, 20, 16, 20, fill=color, width=2)
            button.create_line(16, 20, 23, 13, fill=color, width=2)
            button.create_line(16, 20, 23, 27, fill=color, width=2)
        elif kind == "open":
            button.create_line(17, 25, 29, 13, fill=color, width=2)
            button.create_line(21, 13, 29, 13, 29, 21, fill=color, width=2)
        return button

    def resource_topic_icon(self, parent, topic, size=38):
        """Draw a quiet visual cue beside each topic; labels carry the meaning."""
        background = parent.cget("bg")
        icon = tk.Canvas(parent, width=size, height=size, bg=background,
                         highlightthickness=0)
        icon.pack(side="left", padx=(0, 10))
        if size > 38:
            icon.create_oval(1, 1, 37, 37, fill=SOFT,
                             outline="")
        if topic == "Stress":
            for y in (9, 18, 27):
                icon.create_arc(4, y-3, 34, y+10, start=15, extent=150,
                                style="arc", outline=BLUE, width=2)
        elif topic == "Anxiety":
            icon.create_oval(5, 5, 33, 33, outline=BLUE, width=2)
            icon.create_oval(12, 12, 26, 26, outline=SAGE, width=2)
        elif topic == "Sleep":
            icon.create_oval(7, 5, 31, 31, fill=WARM_YELLOW, outline="")
            icon.create_oval(15, 2, 35, 26, fill=background, outline="")
        elif topic == "Self-Care":
            icon.create_line(19, 32, 19, 10, fill=SAGE, width=2)
            icon.create_polygon(19, 22, 6, 17, 4, 9, 13, 10, 19, 22,
                                fill=SOFT, outline=SAGE, smooth=True)
            icon.create_polygon(19, 18, 26, 7, 35, 6, 31, 15, 19, 18,
                                fill=PALE_BLUE, outline=BLUE, smooth=True)
        else:
            icon.create_oval(4, 5, 17, 18, outline=BLUE, width=2)
            icon.create_oval(21, 5, 34, 18, outline=SAGE, width=2)
            icon.create_arc(2, 17, 20, 35, start=0, extent=180,
                            style="arc", outline=BLUE, width=2)
            icon.create_arc(18, 17, 36, 35, start=0, extent=180,
                            style="arc", outline=SAGE, width=2)
        if size > 38:
            icon.scale("all", 0, 0, size / 38, size / 38)
        return icon

    def resource_hero_art(self, parent):
        """A small book and leaf illustration for the resource landing area."""
        art = tk.Canvas(parent, width=240, height=150, bg=PALE_BLUE,
                        highlightthickness=0)
        art.pack(side="right", padx=(0, 90))
        art.create_oval(34, 12, 206, 144, fill="#D6E7DF", outline="")
        art.create_rectangle(62, 91, 181, 108, fill=CARD, outline=DEEP_BLUE,
                             width=2)
        art.create_rectangle(75, 108, 194, 125, fill="#E9DAB9",
                             outline=DEEP_BLUE, width=2)
        art.create_rectangle(69, 64, 174, 91, fill=CARD, outline=DEEP_BLUE,
                             width=2)
        art.create_line(82, 70, 82, 85, fill=SAGE, width=3)
        art.create_line(91, 70, 91, 85, fill=SAGE, width=3)
        art.create_line(101, 78, 155, 78, fill="#B7C8BF", width=2)
        art.create_line(126, 64, 126, 43, fill=SAGE, width=3)
        art.create_oval(107, 34, 127, 51, fill=SAGE, outline="")
        art.create_oval(126, 29, 148, 46, fill=BLUE, outline="")
        return art

    def resource_topic_heading(self, parent, topic, subtitle=None):
        heading = tk.Frame(parent, bg=parent.cget("bg"))
        heading.pack(anchor="w", pady=(0, 12))
        self.resource_topic_icon(heading, topic)
        text = tk.Frame(heading, bg=heading.cget("bg"))
        text.pack(side="left")
        tk.Label(text, text=topic, bg=text.cget("bg"), fg=INK,
                 font=("Arial", 16, "bold")).pack(anchor="w")
        if subtitle:
            tk.Label(text, text=subtitle, bg=text.cget("bg"), fg=MUTED,
                     font=("Arial", 11)).pack(anchor="w", pady=(2, 0))

    def show_resources_page(self):
        self.close_open_page()
        self.main_content.pack_forget()

        self.resources_page = tk.Frame(self.scrollable_frame, bg=PAGE)
        self.resources_page.pack(fill="both", expand=True, padx=20, pady=20)

        header = tk.Frame(self.resources_page, bg=PAGE, width=1020, height=80)
        header.pack(anchor="center", pady=(8, 18))
        header.pack_propagate(False)
        self.resource_button(header, "Dashboard", self.show_dashboard_page,
                             "back", width=170).place(x=0, y=10)
        tk.Label(header, image=self.photo, bg=PAGE,
                 borderwidth=0).place(x=942, y=2)
        tk.Label(header, text="Resources for your well-being", bg=PAGE,
                 fg=INK, font=("Arial", 26, "bold")
                 ).pack(anchor="center")
        tk.Label(header, text="Find a small step or a place to reach out.",
                 bg=PAGE, fg=MUTED, font=("Arial", 13)
                 ).pack(anchor="center", pady=(6, 0))

        content = tk.Frame(self.resources_page, bg=PAGE)
        content.pack(anchor="center", pady=(0, 28))

        hero = tk.Frame(content, bg=PALE_BLUE, width=1020, height=170)
        hero.pack(fill="x", pady=(0, 26))
        hero.pack_propagate(False)
        self.resource_hero_art(hero)
        hero_copy = tk.Frame(hero, bg=PALE_BLUE)
        hero_copy.place(x=380, rely=0.5, anchor="center")
        tk.Label(hero_copy, text="A place to start", bg=PALE_BLUE, fg=DEEP_BLUE,
                 font=("Arial", 11, "bold")).pack(anchor="center")
        tk.Label(hero_copy, text="Support for the moment you're in",
                 bg=PALE_BLUE, fg=INK, font=("Arial", 19, "bold")
                 ).pack(anchor="center", pady=(8, 5))
        tk.Label(hero_copy, text="Explore a topic, open a trusted resource, or reach out.",
                 bg=PALE_BLUE, fg=MUTED, font=("Arial", 12),
                 wraplength=650, justify="center").pack(anchor="center")

        recommended_section = tk.Frame(content, bg=PAGE)
        recommended_section.pack(fill="x", pady=(0, 20))
        self.section_title(recommended_section, "Suggested for you")
        recommendations = self.dashboard.get_recommendations()
        if not recommendations:
            card = RoundedCard(recommended_section, width=1020, fill=SOFT)
            card.pack(anchor="w")
            self.resource_topic_heading(card.content, "Self-Care")
            message = (
                "Explore a topic below whenever you want support."
                if self.dashboard.get_score_history()
                else "Complete a check-in to see suggestions chosen for you."
            )
            tk.Label(card.content, text=message, bg=SOFT, fg=INK,
                     font=("Arial", 12)).pack(anchor="w")
        else:
            row = tk.Frame(recommended_section, bg=PAGE)
            row.pack(anchor="w")
            for index, recommendation in enumerate(recommendations):
                width = 1020 if len(recommendations) == 1 else 495
                card = RoundedCard(row, width=width, fixed_height=270,
                                   fill=SOFT)
                card.pack(side="left", anchor="n",
                          padx=(0, 30) if index == 0 and len(recommendations) > 1 else 0)
                self.resource_topic_heading(
                    card.content, recommendation["category"],
                    f"Check-in score {recommendation['score']:.1f} / 5",
                )
                for resource in recommendation["resources"]:
                    self.resource_row(card.content, resource,
                                      wraplength=330 if width == 495 else 760)

        all_section = tk.Frame(content, bg=PAGE)
        all_section.pack(fill="x", pady=(0, 20))
        self.section_title(all_section, "Browse by topic")
        from Mentalhealth_resources import RESOURCES
        topics = list(RESOURCES.items())
        for row_start in range(0, len(topics), 2):
            pair = topics[row_start:row_start + 2]
            row = tk.Frame(all_section, bg=PAGE)
            row.pack(anchor="w", pady=(0, 16))
            for column, (topic, resources) in enumerate(pair):
                width = 1020 if len(pair) == 1 else 495
                fill = CARD if row_start % 4 == 0 else PALE_BLUE
                card = RoundedCard(row, width=width, fixed_height=300,
                                   fill=fill)
                card.pack(side="left", anchor="n",
                          padx=(0, 30) if column == 0 and len(pair) > 1 else 0)
                topic_header = tk.Frame(card.content, bg=fill)
                topic_header.pack(fill="x", pady=(0, 12))
                self.resource_topic_icon(topic_header, topic, size=46)
                topic_copy = tk.Frame(topic_header, bg=fill)
                topic_copy.pack(side="left", pady=3)
                tk.Label(topic_copy, text=topic, bg=fill, fg=INK,
                         font=("Arial", 16, "bold")).pack(anchor="w")
                tk.Label(topic_copy, text=f"{len(resources)} resources to explore",
                         bg=fill, fg=MUTED, font=("Arial", 10)).pack(anchor="w")
                for resource in resources:
                    self.resource_row(card.content, resource,
                                      wraplength=330 if width == 495 else 760)

        crisis_fill = "#F7EAE6"
        crisis_card = RoundedCard(content, width=1020, fill=crisis_fill)
        crisis_card.pack(anchor="w")
        crisis = crisis_card.content
        heading = tk.Frame(crisis, bg=crisis_fill)
        heading.pack(anchor="w", pady=(0, 8))
        symbol = tk.Canvas(heading, width=34, height=34, bg=crisis_fill,
                           highlightthickness=0)
        symbol.pack(side="left", padx=(0, 10))
        symbol.create_oval(3, 3, 31, 31, outline="#89574F", width=2)
        symbol.create_line(17, 9, 17, 25, fill="#89574F", width=2)
        symbol.create_line(9, 17, 25, 17, fill="#89574F", width=2)
        tk.Label(heading, text="Need help right now?", bg=crisis_fill,
                 fg="#70433C", font=("Arial", 18, "bold")
                 ).pack(side="left")
        tk.Label(crisis,
                 text="Call, text, or connect with one of these support services.",
                 bg=crisis_fill, fg=MUTED, font=("Arial", 12)
                 ).pack(anchor="w", pady=(0, 12))
        for index, item in enumerate(CRISIS_RESOURCES):
            line = tk.Frame(crisis, bg=crisis_fill)
            line.pack(fill="x", pady=4)
            tk.Label(line, text=item["title"], bg=crisis_fill, fg=INK,
                     font=("Arial", 12, "bold"), width=34,
                     anchor="w").pack(side="left")
            tk.Label(line, text=item["contact"], bg=crisis_fill, fg=INK,
                     font=("Arial", 12), wraplength=540,
                     justify="left").pack(side="left")
            if index < len(CRISIS_RESOURCES) - 1:
                tk.Frame(crisis, bg="#E7CDC7", height=1).pack(fill="x", pady=2)

        self.canvas.yview_moveto(0)
        self.scrollable_frame.update_idletasks()
        self.canvas.configure(scrollregion=self.canvas.bbox("all"))
        self.root.after_idle(self._sync_canvas_window)

    def resource_row(self, parent, resource, wraplength):
        """Resource type, summary, and link in one row."""
        background = parent.cget("bg")
        row = tk.Frame(parent, bg=background)
        row.pack(fill="x", pady=(0, 11))
        details = tk.Frame(row, bg=background)
        details.pack(side="left", fill="x", expand=True)
        tk.Label(details, text=resource.get("type", "resource").upper(),
                 bg=background, fg=SAGE, font=("Arial", 9, "bold")
                 ).pack(anchor="w", pady=(0, 2))
        tk.Label(details, text=resource["title"], bg=background, fg=INK,
                 font=("Arial", 12, "bold"), wraplength=wraplength,
                 justify="left").pack(anchor="w")
        tk.Label(details, text=resource["description"], bg=background,
                 fg=MUTED, font=("Arial", 11), wraplength=wraplength,
                 justify="left").pack(anchor="w", pady=(2, 0))
        RoundedButton(
            row, "Open", lambda url=resource["url"]: webbrowser.open(url),
            width=88, height=40, fill=SOFT, foreground=INK,
            font=("Arial", 11, "bold"),
        ).pack(side="right", padx=(14, 0))
        tk.Frame(parent, bg="#DDE7E0", height=1).pack(fill="x", pady=(0, 10))

    def show_dashboard_page(self):
        

        self.close_open_page()

        self.main_content.pack(
            anchor="center",
            pady=20
        )

        self.canvas.yview_moveto(0)

        self.scrollable_frame.update_idletasks()

        self.root.after_idle(self._sync_canvas_window)
        self.bind_mousewheel(self.main_content)
    def refresh_dashboard(self):
        for widget in self.score_frame.winfo_children():
            widget.destroy()
        self.display_scores()

        for widget in self.next_step_frame.winfo_children():
            widget.destroy()
        self.display_next_step()

        for widget in self.recommendation_frame.winfo_children():
            widget.destroy()
        self.display_recommendations()

        for widget in self.history_frame.winfo_children():
            widget.destroy()
        self.display_score_history()

        for widget in self.survey_comparison_frame.winfo_children():
            widget.destroy()
        self.display_survey_comparison()

        self.scrollable_frame.update_idletasks()
        self.canvas.configure(
            scrollregion=self.canvas.bbox("all")
        )
        self.bind_mousewheel(self.main_content)

    def display_empty_message(self, frame, message):
        empty_label = tk.Label(
            frame,
            text=message,
            font=("Arial", 14),
            bg=CARD,
            wraplength = 300,
            justify = "center"
        )
        empty_label.pack(
            anchor="center",
            pady=5
        )

    def section_title(self, parent, text):
        color = BLUE if text == "Your progress" else INK
        tk.Label(parent, text=text, bg=PAGE, fg=color,
                 font=("Arial", 20, "bold")).pack(anchor="w", pady=(0, 12))

    def card_title(self, parent, text):
        color = BLUE if text == "One gentle next step" else INK
        tk.Label(parent, text=text, bg=parent.cget("bg"), fg=color,
                 font=("Arial", 16, "bold")).pack(anchor="center", pady=(2, 14))

    def icon_card_title(self, parent, text, icon):
        heading = tk.Frame(parent, bg=CARD)
        heading.pack(anchor="center", pady=(2, 14))
        drawing = tk.Canvas(heading, width=24, height=24, bg=CARD,
                            highlightthickness=0)
        drawing.pack(side="left", padx=(0, 8))
        if icon == "calendar":
            drawing.create_rectangle(3, 5, 21, 21, outline=BLUE, width=2)
            drawing.create_line(3, 10, 21, 10, fill=BLUE, width=2)
            drawing.create_line(8, 2, 8, 8, fill=BLUE, width=2)
            drawing.create_line(16, 2, 16, 8, fill=BLUE, width=2)
        elif icon == "compare":
            drawing.create_oval(2, 5, 16, 19, outline=BLUE, width=2)
            drawing.create_oval(8, 5, 22, 19, outline=SAGE, width=2)
        tk.Label(heading, text=text, bg=CARD, fg=INK,
                 font=("Arial", 16, "bold")).pack(side="left")

    def gentle_illustration(self, parent):
        art = tk.Canvas(parent, width=110, height=72, bg=parent.cget("bg"),
                        highlightthickness=0)
        art.pack(anchor="center", pady=(0, 12))
        art.create_oval(76, 5, 96, 25, fill=WARM_YELLOW, outline="")
        art.create_line(53, 58, 53, 24, fill=SAGE, width=3, smooth=True)
        art.create_polygon(52, 43, 30, 37, 24, 24, 37, 26, 52, 43,
                           fill=SOFT, outline=SAGE, smooth=True)
        art.create_polygon(53, 34, 68, 14, 82, 12, 77, 26, 53, 34,
                           fill=PALE_BLUE, outline=BLUE, smooth=True)
        art.create_line(25, 59, 82, 59, fill=MUTED, width=2)

    def display_scores(self):
        self.card_title(self.score_frame, "Latest summary")
        summary = self.dashboard.get_latest_summary()
        date_text = f"Last check-in · {summary['date']}" if summary else "No completed check-ins yet"
        self.latest_date_label = tk.Label(self.score_frame, text=date_text,
                                          bg=CARD, fg=MUTED, font=("Arial", 12))
        self.latest_date_label.pack(anchor="center", pady=(0, 12))
        if summary is None:
            self.display_empty_message(self.score_frame,
                                       "Start a check-in to see your summary here.")
            return

        tk.Label(self.score_frame, text=f"{summary['total_score']:.1f} / 50",
                 bg=CARD, fg=BLUE, font=("Arial", 24, "bold")).pack(anchor="center", pady=(0, 12))
        tk.Label(self.score_frame, text="Category breakdown", bg=CARD, fg=INK,
                 font=("Arial", 13, "bold")).pack(anchor="center", pady=(0, 6))
        for category, score in summary["category_scores"].items():
            row = tk.Frame(self.score_frame, bg=CARD)
            row.pack(anchor="center", pady=4)
            tk.Label(row, text=category, bg=CARD, fg=INK, font=("Arial", 12),
                     width=28, wraplength=275, justify="center", anchor="center"
                     ).pack(side="left")
            tk.Label(row, text=f"{score:.1f} / 5", bg=CARD, fg=SAGE,
                     font=("Arial", 12, "bold"), width=8,
                     anchor="center").pack(side="left", padx=(10, 0))

    def display_next_step(self):
        self.card_title(self.next_step_frame, "One gentle next step")
        self.gentle_illustration(self.next_step_frame)
        background = self.next_step_frame.cget("bg")
        recommendations = self.dashboard.get_recommendations()
        if recommendations and recommendations[0]["resources"]:
            resource = recommendations[0]["resources"][0]
            tk.Label(self.next_step_frame,
                     text=f"For {recommendations[0]['category'].lower()}",
                     bg=background, fg=MUTED, font=("Arial", 12),
                     wraplength=420, justify="center").pack(anchor="center", pady=(0, 12))
            tk.Label(self.next_step_frame, text=resource["description"],
                     bg=background, fg=INK, font=("Arial", 12),
                     wraplength=420, justify="center").pack(anchor="center", pady=(0, 14))
            button = RoundedButton(self.next_step_frame, resource["title"],
                                   lambda url=resource["url"]: webbrowser.open(url),
                                   width=280, height=42, fill=PALE_BLUE, foreground=DEEP_BLUE,
                                   hover="#D8E6EA", font=("Arial", 11))
        else:
            tk.Label(self.next_step_frame,
                     text="Try a short guided activity when you're ready.",
                     bg=background, fg=INK, font=("Arial", 12),
                     wraplength=420, justify="center").pack(anchor="center", pady=(0, 14))
            button = RoundedButton(self.next_step_frame, "Guided Activities",
                                   self.open_activities_page, width=220, height=42,
                                   fill=PALE_BLUE, foreground=DEEP_BLUE, hover="#D8E6EA")
        button.pack(anchor="center")

    def display_recommendations(self):
        recommendations = self.dashboard.get_recommendations()
        resources = [(item, resource) for item in recommendations
                     for resource in item["resources"]]
        resources = resources[1:] if resources else []
        if not resources:
            tk.Label(self.recommendation_frame,
                     text="Browse the full resource library for more support.",
                     bg=CARD, fg=MUTED, font=("Arial", 12)).pack(anchor="w", pady=(0, 12))
        else:
            for item, resource in resources:
                row = tk.Frame(self.recommendation_frame, bg=CARD)
                row.pack(fill="x", pady=8)
                details = tk.Frame(row, bg=CARD)
                details.pack(side="left", fill="x", expand=True)
                tk.Label(details, text=resource["title"], bg=CARD, fg=BLUE,
                         font=("Arial", 13, "bold")).pack(anchor="w")
                tk.Label(details, text=resource["description"], bg=CARD, fg=MUTED,
                         font=("Arial", 11), wraplength=760,
                         justify="left").pack(anchor="w", pady=(2, 0))
                RoundedButton(row, "Open", lambda url=resource["url"]: webbrowser.open(url),
                              width=90, height=36, fill=PALE_BLUE, foreground=DEEP_BLUE,
                              hover="#D8E6EA", font=("Arial", 11)).pack(
                                  side="right", padx=(16, 0))
        RoundedButton(self.recommendation_frame, "All Resources",
                      self.show_resources_page, width=180, height=40,
                      fill=BLUE, foreground="white", hover=DEEP_BLUE,
                      font=("Arial", 11)).pack(anchor="w", pady=(12, 0))

    def show_check_in_details(self, check_in_id):
        details = self.dashboard.get_check_in_details(check_in_id)

        if details is None:
            return

        details_window = tk.Toplevel(self.root)
        details_window.title("Check-In Details")
        details_window.configure(bg = INK)

        tk.Label(
            details_window,
            text = f"Check-In Date: {details['date']}",
            font = ("Arial", 16, "bold"),
            bg = INK,
            fg = "white"
        ).pack(pady = 10)

        tk.Label(
            details_window,
            text = f"Overall Score: {details['total_score']:.2f}",
            font = ("Arial", 14),
            bg = INK,
            fg = "white"
        ).pack(pady = 5)

        for category, score in details["category_scores"].items():
            tk.Label(
                details_window,
                text = f"{category}: {score:.2f}",
                font = ("Arial", 13),
                bg = INK,
                fg = "white"
            ).pack(pady = 3)

    def display_score_history(self):
        self.icon_card_title(self.history_frame, "Recent check-ins", "calendar")
        history = self.dashboard.get_score_history()

        if not history:
            empty_label = tk.Label(
                self.history_frame,
                text = "No score history available yet.",
                font = ("Arial", 14),
                bg = CARD
            )
            empty_label.pack(
                anchor = "center"
            )
            return

        for check_in in history:
            date = check_in["date"]
            score = check_in["total_score"]

            history_row = tk.Frame(
                self.history_frame, 
                bg = CARD
            )
            history_row.pack(
                anchor = "center",
                pady = 3
            )

            history_label = tk.Label(
                history_row,
                text = f"{date}: {score: .2f}",
                font = ("Arial", 14),
                bg = CARD
            )
            history_label.pack(side = "left")

            details_button = RoundedButton(
                history_row, "Details",
                lambda check_in_id=check_in["check_in_id"]: self.show_check_in_details(check_in_id),
                width=78, height=30, fill=SOFT, foreground=INK,
                hover="#D3E4DB", font=("Arial", 10)
            )
            details_button.pack(
                side = "left",
                padx = (8,0)
            )

    def display_survey_comparison(self):
        self.icon_card_title(self.survey_comparison_frame,
                             "Compare check-ins", "compare")

        self.comparison_options = self.dashboard.get_comparison_options()

        if not self.comparison_options:
            empty_label = tk.Label(
                self.survey_comparison_frame,
                text = "Need at least 2 check-ins to compare.",
                font = ("Arial", 14),
                bg = CARD
            )
            empty_label.pack(anchor = "center", pady = 10)
            return

        selector_frame = tk.Frame(
            self.survey_comparison_frame,
            bg = CARD
        )
        selector_frame.pack(anchor = "center", pady = (0, 10))

        tk.Label(
            selector_frame,
            text = "Compare latest with:",
            font = ("Arial", 12),
            bg = CARD
        ).pack(side = "left", padx = (0, 8))

        self.comparison_combo = ttk.Combobox(
            selector_frame,
            values = [
                f"{option['date']} (score {option['total_score']:.2f})"
                for option in self.comparison_options
            ],
            state = "readonly",
            width = 26
        )
        self.comparison_combo.current(0)
        self.comparison_combo.bind("<<ComboboxSelected>>", self.on_comparison_selected)
        self.comparison_combo.pack(side = "left")

        self.comparison_results_frame = tk.Frame(
            self.survey_comparison_frame,
            bg = CARD
        )
        self.comparison_results_frame.pack(anchor = "center", fill = "x")
        self.display_comparison_results(self.comparison_options[0]["check_in_id"])

    def on_comparison_selected(self, event = None):
        index = self.comparison_combo.current()
        self.display_comparison_results(self.comparison_options[index]["check_in_id"])

    def display_comparison_results(self, previous_check_in_id):
        for widget in self.comparison_results_frame.winfo_children():
            widget.destroy()

        comparison = self.dashboard.get_survey_comparison(previous_check_in_id)

        if comparison is None:
            return

        overall_frame = tk.Frame(
            self.comparison_results_frame,
            bg = CARD
        )
        overall_frame.pack(anchor = "center", pady = (10, 20), fill = "x", padx = 10)

        dates_label = tk.Label(
            overall_frame,
            text = f"{comparison['previous_date']} → {comparison['latest_date']}",
            font = ("Arial", 12, "italic"),
            bg = CARD,
            fg = MUTED
        )
        dates_label.pack(anchor = "center", pady = (0, 5))

        trend_icon = self.dashboard.get_trend_indicator(comparison["score_change"])
        color = INK

        overall_label = tk.Label(
            overall_frame,
            text = f"Overall: {comparison['previous_score']:.2f} {trend_icon} {comparison['latest_score']:.2f}",
            font = ("Arial", 16, "bold"),
            bg = CARD,
            fg = color
        )
        overall_label.pack(anchor = "center", pady = 5)

        change_label = tk.Label(
            overall_frame,
            text = f"Change: {comparison['score_change']:+.2f} ({comparison['score_change_percent']:+.1f}%)",
            font = ("Arial", 12),
            bg = CARD,
            fg = color
        )
        change_label.pack(anchor = "center", pady = 5)

        category_title = tk.Label(
            self.comparison_results_frame,
            text = "By Category",
            font = ("Arial", 14, "bold"),
            bg = CARD
        )
        category_title.pack(anchor = "center", pady = (15, 10))

        for category, data in comparison["categories"].items():
            cat_frame = tk.Frame(
                self.comparison_results_frame,
                bg = CARD
            )
            cat_frame.pack(anchor = "center", pady = 3, fill = "x", padx = 10)

            trend = self.dashboard.get_trend_indicator(data["change"])
            color = INK

            cat_label = tk.Label(
                cat_frame,
                text = f"{category}: {data['previous']:.2f} {trend} {data['latest']:.2f} ({data['change_percent']:+.1f}%)",
                font = ("Arial", 12),
                bg = CARD,
                fg = color,
                wraplength = 450,
                justify = "center"
            )
            cat_label.pack(anchor = "center")

    def show_progress_page(self):
        self.close_open_page()

        self.main_content.pack_forget()

        self.progress_page = tk.Frame(
            self.scrollable_frame,
            bg=PAGE
        )
        self.progress_page.pack(
            fill="both",
            expand=True,
            padx=20,
            pady=20
        )

        ProgressUI(
            self.progress_page,
            self.dashboard,
            self.dashboard.activity_manager,
            self.show_dashboard_page
        )

        self.canvas.yview_moveto(0)

        self.scrollable_frame.update_idletasks()

        self.canvas.configure(
            scrollregion=self.canvas.bbox("all")
        )
        self.root.after_idle(self._sync_canvas_window)
    def show_habits_page(self):
        self.close_open_page()

        self.main_content.pack_forget()

        self.habits_page = tk.Frame(
            self.scrollable_frame,
            bg=PAGE
        )
        self.habits_page.pack(
            fill="both",
            expand=True,
            padx=20,
            pady=20
        )

        HabitTrackerUI(
            self.habits_page,
            self.dashboard,
            self.show_dashboard_page
        )

        self.canvas.yview_moveto(0)

        self.scrollable_frame.update_idletasks()

        self.canvas.configure(
            scrollregion=self.canvas.bbox("all")
        )

        self.root.after_idle(self._sync_canvas_window)

