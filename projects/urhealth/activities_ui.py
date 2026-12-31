import tkinter as tk
import subprocess
import sys
from pathlib import Path
from grounding_activity import GroundingActivity
from movement_activity import MovementActivity
from ui_components import PAGE, CARD, INK, MUTED, SAGE, SOFT, PALE_BLUE, BLUE, RoundedButton, RoundedCard

class ActivitiesUI:

    def __init__(
        self,
        root,
        dashboard,
        activity_manager,
        show_dashboard,
        scroll_to_top=None,
    ):
        self.root = root
        self.dashboard = dashboard
        self.activity_manager = activity_manager
        self.show_dashboard = show_dashboard
        self.scroll_to_top = scroll_to_top

        self.current_activity = None
        self.step_checks = []
        self.step_widgets = []
        self.complete_button = None
        self.completed_steps = set()
        self.movement_ui = None
        self.mindfulness_job = None
        self.breathing_process = None
        self.breathing_cancelled = False

        self.create_widgets()

    def create_widgets(self):
        self.root.configure(bg=PAGE)
        header = tk.Frame(self.root, bg=PAGE, width=860, height=112)
        header.pack(anchor="center", pady=(10, 12))
        header.pack_propagate(False)
        RoundedButton(header, "Dashboard", self.show_dashboard,
                      width=160, height=42, fill=SOFT, foreground=INK,
                      font=("Arial", 11, "bold")).place(x=0, y=12)
        self.back_to_activities_button = RoundedButton(
            header, "Back to activities", self._back_to_activities,
            width=190, height=42, fill=SOFT, foreground=INK,
            font=("Arial", 11, "bold"),
        )
        self.stage_label = tk.Label(header, bg=PAGE, fg=SAGE,
                                    font=("Arial", 10, "bold"))
        self.stage_label.pack(anchor="center", pady=(4, 4))
        tk.Label(header, text="Guided activities", bg=PAGE, fg=INK,
                 font=("Arial", 26, "bold")).pack(anchor="center")
        tk.Label(header, text="A small pause can make a difference.",
                 bg=PAGE, fg=MUTED, font=("Arial", 13)
                 ).pack(anchor="center", pady=(5, 0))

        self.activity_frame = tk.Frame(self.root, bg=PAGE)
        self.activity_frame.pack(fill="x", padx=20, pady=(0, 28))
        self.show_activities_screen()

    def _set_stage(self, stage):
        self.stage_label.config(text=stage.upper())

    def _clear(self):
        for widget in self.activity_frame.winfo_children():
            widget.destroy()
        if self.scroll_to_top is not None:
            self.root.after_idle(self.scroll_to_top)

    def _detail_card(self, title, description=None):
        card = RoundedCard(self.activity_frame, width=760, padding=30,
                           fill=CARD)
        card.pack(anchor="center", pady=(18, 20))
        tk.Label(card.content, text=title, bg=CARD, fg=INK,
                 font=("Arial", 21, "bold"), wraplength=680,
                 justify="center").pack(anchor="center", pady=(0, 8))
        if description:
            tk.Label(card.content, text=description, bg=CARD, fg=MUTED,
                     font=("Arial", 12), wraplength=660,
                     justify="center").pack(anchor="center", pady=(0, 18))
        return card.content

    def _mood_scale(self, parent, variable):
        tk.Label(parent, text="1 = very low     ·     5 = very good",
                 bg=CARD, fg=MUTED, font=("Arial", 11)).pack(pady=(0, 4))
        scale = tk.Scale(parent, from_=1, to=5, orient=tk.HORIZONTAL,
                         variable=variable, length=330, bg=CARD, fg=INK,
                         troughcolor=SOFT, activebackground=SAGE,
                         highlightthickness=0)
        scale.pack(anchor="center", pady=(0, 16))
        return scale

    def show_activities_screen(self):
        self.back_to_activities_button.place_forget()
        self._set_stage("Explore activities")
        self._clear()
        recommended = self.dashboard.get_recommended_activities(limit=2)
        all_activities = self.activity_manager.get_all_activities()
        if not all_activities:
            self._detail_card("No guided activities available yet.")
            return

        intro = tk.Frame(self.activity_frame, bg=PALE_BLUE,
                         width=760, height=94)
        intro.pack(anchor="center", pady=(4, 22))
        intro.pack_propagate(False)
        tk.Label(intro, text="Choose a moment for yourself", bg=PALE_BLUE,
                 fg=INK, font=("Arial", 18, "bold")).pack(pady=(18, 5))
        tk.Label(intro,
                 text="Explore short exercises for grounding, movement, and mindfulness.",
                 bg=PALE_BLUE, fg=MUTED, font=("Arial", 12)).pack()

        recommended_ids = set()
        if recommended:
            self._section_title("Suggested for you")
            for item in recommended:
                activity = item["activity"]
                recommended_ids.add(activity["id"])
                self.create_activity_card(activity, item["category"], True)

        others = [item for item in all_activities
                  if item["activity"]["id"] not in recommended_ids]
        if others:
            self._section_title("Browse activities")
            for item in others:
                self.create_activity_card(item["activity"], item["category"])

    def _section_title(self, title):
        tk.Label(self.activity_frame, text=title, bg=PAGE, fg=INK,
                 font=("Arial", 18, "bold")).pack(anchor="center",
                                                   pady=(8, 10))

    def _category_icon(self, parent, category, background):
        """A single quiet pictogram identifies each activity category."""
        icon = tk.Canvas(parent, width=44, height=44, bg=background,
                         highlightthickness=0)
        icon.pack(side="left", anchor="n", padx=(0, 14), pady=(4, 0))
        icon.create_oval(1, 1, 43, 43, fill=PALE_BLUE, outline="")
        if category == "Emotional Well-Being":
            icon.create_polygon(22, 34, 10, 22, 10, 16, 15, 12,
                                22, 16, 29, 12, 34, 16, 34, 22,
                                fill=SAGE, outline="", smooth=True)
        elif category == "Healthy Habits":
            icon.create_oval(11, 11, 33, 33, outline=SAGE, width=2)
            icon.create_line(15, 22, 20, 27, 29, 17, fill=SAGE, width=2)
        elif category == "Physical Well-Being":
            icon.create_line(10, 28, 18, 28, 22, 16, 26, 31, 34, 31,
                             fill=BLUE, width=2, smooth=True)
        elif category == "Social Support & Safety":
            icon.create_oval(11, 11, 20, 20, fill=BLUE, outline="")
            icon.create_oval(24, 11, 33, 20, fill=SAGE, outline="")
            icon.create_arc(8, 19, 23, 35, start=0, extent=180,
                            style="arc", outline=BLUE, width=2)
            icon.create_arc(21, 19, 36, 35, start=0, extent=180,
                            style="arc", outline=SAGE, width=2)
        elif category == "Life Balance & Self-Care":
            icon.create_line(22, 33, 22, 17, fill=SAGE, width=2)
            icon.create_oval(11, 12, 23, 24, fill=SAGE, outline="")
            icon.create_oval(22, 10, 34, 22, fill=BLUE, outline="")
        elif category == "Mindfulness":
            icon.create_oval(11, 11, 33, 33, outline=BLUE, width=2)
            icon.create_oval(17, 17, 27, 27, outline=SAGE, width=2)
        else:
            for y in (15, 22, 29):
                icon.create_arc(10, y-4, 34, y+6, start=15, extent=150,
                                style="arc", outline=BLUE, width=2)
        return icon

    def create_activity_card(self, activity, category, recommended=False):
        fill = SOFT if recommended else CARD
        card = RoundedCard(self.activity_frame, width=760, padding=22,
                           fill=fill)
        card.pack(anchor="center", pady=(0, 12))
        row = tk.Frame(card.content, bg=fill)
        row.pack(fill="x")
        self._category_icon(row, category, fill)
        details = tk.Frame(row, bg=fill)
        details.pack(side="left", fill="x", expand=True)
        tk.Label(details, text=category.upper(), bg=fill, fg=SAGE,
                 font=("Arial", 10, "bold")).pack(anchor="w")
        tk.Label(details, text=activity.get("title", "Guided activity"),
                 bg=fill, fg=INK, font=("Arial", 17, "bold"),
                 wraplength=430, justify="left").pack(anchor="w", pady=(5, 3))
        tk.Label(details, text=activity.get("description", ""), bg=fill,
                 fg=MUTED, font=("Arial", 11), wraplength=430,
                 justify="left").pack(anchor="w", pady=(4, 8))
        metadata = (f"{activity.get('estimated_minutes', '?')} min  ·  "
                    f"{activity.get('difficulty', 'Not rated')}")
        tk.Label(details, text=metadata, bg=fill, fg=SAGE,
                 font=("Arial", 10, "bold")).pack(anchor="w")
        RoundedButton(row, "Begin", lambda selected=activity:
                      self.select_activity(selected), width=110, height=42,
                      fill=SAGE, hover=INK, font=("Arial", 11, "bold")
                      ).pack(side="right", padx=(16, 0))

    def select_activity(self, activity):
        self.current_activity = activity
        self.back_to_activities_button.place(x=670, y=12)
        self._set_stage("Check in before")
        self._clear()
        self.show_mood_screen_for_activity()

    def _back_to_activities(self):
        if self.mindfulness_job is not None:
            self.root.after_cancel(self.mindfulness_job)
            self.mindfulness_job = None
        if self.movement_ui is not None:
            job = getattr(self.movement_ui, "animation_job", None)
            if job is not None:
                self.root.after_cancel(job)
                self.movement_ui.animation_job = None
            self.movement_ui = None
        if self.breathing_process is not None:
            self.breathing_cancelled = True
            if self.breathing_process.poll() is None:
                self.breathing_process.terminate()
            self.breathing_process = None
        self.show_activities_screen()

    def show_mood_screen_for_activity(self):
        panel = self._detail_card(
            f"Starting: {self.current_activity['title']}",
            "Take a moment to notice how you feel before you begin.",
        )

        mood_label = tk.Label(
            panel,
            text = "How do you feel before starting?",
            font = ("Arial", 15, "bold"),
            bg = CARD, fg=INK
        )
        mood_label.pack(pady = (0, 12))

        self.mood_before = tk.IntVar(value = 3)
        self._mood_scale(panel, self.mood_before)
        RoundedButton(panel, "Start activity", self.start_selected_activity,
                      width=210, height=44, fill=SAGE, hover=INK
                      ).pack(anchor="center")

    def show_mood_after(self):
        self._set_stage("Reflect after")
        self._clear()

        self.mood_after = tk.IntVar(value = 3)
        panel = self._detail_card("Activity complete",
                                  "Notice how you feel after this activity.")
        tk.Label(panel, text="How do you feel now?", bg=CARD, fg=INK,
                 font=("Arial", 15, "bold")).pack(pady=(0, 12))
        self._mood_scale(panel, self.mood_after)
        RoundedButton(panel, "Save mood", self.submit_mood_after,
                      width=190, height=44, fill=SAGE, hover=INK
                      ).pack(anchor="center")

    def submit_mood_after(self):
        self.activity_manager.complete_activity_session(
            self.session_id,
            self.mood_after.get()
        )
        self.show_activity_summary(self.mood_after.get())

    def show_activity_summary(self, mood_after):
        self._set_stage("Completed")
        self._clear()

        mood_before = self.mood_before.get()
        mood_change = mood_after - mood_before

        if mood_change > 0:
            change_text = f"+{mood_change}"
        else:
            change_text = str(mood_change)

        panel = self._detail_card("Activity complete",
                                  self.current_activity["title"])
        tk.Label(panel,
                 text=f"Before  {mood_before}/5     After  {mood_after}/5",
                 bg=CARD, fg=INK, font=("Arial", 16, "bold")
                 ).pack(pady=(2, 7))
        tk.Label(panel, text=f"Mood change: {change_text}", bg=CARD,
                 fg=SAGE, font=("Arial", 13)).pack(pady=(0, 22))

    def start_selected_activity(self):
        self._set_stage("Practice")
        self.session_id = (
            self.activity_manager.start_activity_session(
                self.dashboard.user_id,
                self.current_activity["id"],
                self.mood_before.get()
            )
        )
        self._clear()

        self.steps_check = []
        self.steps_widget = []

        if self.current_activity.get("activity_type") == "grounding":
            GroundingActivity(
                self.activity_frame,
                on_complete = lambda responses: self.show_mood_after(),
                on_activities=self.show_activities_screen,
            )
        elif self.current_activity.get("activity_type") == "movement":
            self.movement_ui = MovementActivity(
                self.activity_frame,
                self.current_activity,
                on_back = self._back_to_activities,
                on_complete = lambda: self.show_mood_after()
            )
        elif self.current_activity.get("activity_type") == "mindfulness":
            self.show_mindfulness_session()
        elif self.current_activity.get("activity_type") == "breathing":
            self.launch_box_breathing(
                on_complete = self.show_mood_after
            )
        else:
            self.display_activities(self.current_activity)

    def launch_box_breathing(self, duration=None, on_complete=None):
        breathing_file = Path(__file__).with_name("boxBreathing.py")
        self.breathing_cancelled = False

        self.breathing_process = subprocess.Popen([
            sys.executable,
            str(breathing_file)
        ])

        if on_complete is not None:
            self.wait_for_breathing_completion(on_complete)

    def wait_for_breathing_completion(self, on_complete):
        if self.breathing_cancelled or self.breathing_process is None:
            return
        if self.breathing_process.poll() is None:
            self.root.after(
                200,
                lambda: self.wait_for_breathing_completion(on_complete)
            )
        else:
            returned_to_list = self.breathing_process.returncode == 2
            self.breathing_process = None
            if returned_to_list:
                self._back_to_activities()
            else:
                on_complete()

    def finish_external_breathing(self, on_complete):
        if self.breathing_process.poll() is None:
            self.breathing_process.terminate()

        on_complete()

    def display_activities(self, selected_activity=None):
        if selected_activity is None:
            activities = self.dashboard.get_recommended_activities()
            if not activities:
                self._detail_card("No guided activities available yet.")
                return
            self.current_activity = activities[0]["activity"]
        else:
            self.current_activity = selected_activity

        activity = self.current_activity
        panel = self._detail_card(activity["title"], activity["description"])
        tk.Label(panel,
                 text=(f"{activity.get('estimated_minutes', '?')} minutes  ·  "
                       f"{activity.get('difficulty', 'Not rated')}"),
                 bg=CARD, fg=MUTED, font=("Arial", 11)).pack(pady=(0, 16))

        self.completed_steps = self.activity_manager.get_completed_steps(
            self.dashboard.user_id, activity["id"]
        )
        self.progress_label = tk.Label(
            panel,
            text="",
            bg=CARD, fg=SAGE, font=("Arial", 12, "bold"),
        )
        self.progress_label.pack(anchor="w", pady=(0, 5))
        self.step_progress = tk.Canvas(panel, width=620, height=12, bg=CARD,
                                       highlightthickness=0)
        self.step_progress.pack(anchor="w", pady=(0, 14))
        self._update_step_progress()
        self.step_checks = []
        self.step_widgets = []
        for step_index, step in enumerate(activity["steps"]):
            if step_index in self.completed_steps:
                continue
            step_var = tk.BooleanVar(value=False)
            step_checkbutton = tk.Checkbutton(
                panel, text=step, variable=step_var,
                command=lambda index=step_index, var=step_var:
                    self.check_step(index, var),
                font=("Arial", 12), bg=CARD, fg=INK,
                activebackground=CARD, selectcolor=SOFT,
                wraplength=620, justify="left", anchor="w",
            )
            step_checkbutton.pack(anchor="w", pady=5)
            self.step_checks.append(step_var)
            self.step_widgets.append(step_checkbutton)

        button_state = (tk.NORMAL if len(self.completed_steps) ==
                        len(activity["steps"]) else tk.DISABLED)
        self.complete_button = tk.Button(
            panel, text="Mark activity complete", state=button_state,
            command=self.complete_activity, font=("Arial", 12, "bold"),
            bg=SAGE, fg="white", activebackground=INK,
            activeforeground="white", relief="flat", padx=22, pady=10,
        )
        self.complete_button.pack(anchor="center", pady=(20, 10))
        RoundedButton(panel, "Restart activity", self.restart_activity,
                      width=190, height=40, fill=SOFT, foreground=INK
                      ).pack(anchor="center")

    def _update_step_progress(self):
        total = len(self.current_activity["steps"])
        completed = len(self.completed_steps)
        self.progress_label.config(text=f"{completed} of {total} steps completed")
        self.step_progress.delete("all")
        self.step_progress.create_rectangle(0, 2, 620, 10,
                                            fill=SOFT, outline="")
        if total:
            self.step_progress.create_rectangle(0, 2, 620 * completed / total,
                                                10, fill=SAGE, outline="")

    def check_step(self, step_index, step_var):
        if not step_var.get():
            return

        self.activity_manager.save_step_completion(
            self.dashboard.user_id,
            self.current_activity["id"],
            step_index
        )

        self.completed_steps.add(step_index)

        self._update_step_progress()

        for step_widget in self.step_widgets:
            if step_widget.cget("text") == (
                self.current_activity["steps"][step_index]
            ):
                step_widget.pack_forget()
                break

        if len(self.completed_steps) == len(
            self.current_activity["steps"]
        ):
            self.complete_button.config(state=tk.NORMAL)

    def complete_activity(self):
        self.activity_manager.save_completion(
            self.dashboard.user_id,
            self.current_activity["id"]
        )

        self.complete_button.config(
            text="Activity Completed",
            state=tk.DISABLED
        )
        self.show_mood_after()

    def restart_activity(self):
        self.activity_manager.reset_activity_progress(
            self.dashboard.user_id,
            self.current_activity["id"]
        )

        self.completed_steps = set()
        self.step_checks = []
        self.step_widgets = []

        self._clear()

        self.display_activities(self.current_activity)
    
    def show_mindfulness_session(self):
        panel = self._detail_card("Three-minute mindfulness",
                                  "Get comfortable and prepare to focus.")
        RoundedButton(panel, "Begin session", self.begin_mindfulness_timer,
                      width=200, height=44, fill=SAGE, hover=INK
                      ).pack(anchor="center")

    def begin_mindfulness_timer(self):
        self.mindfulness_phases = [
            ("Focus on your breathing.", 45),
            ("Notice 5 things around you.", 45),
            ("Observe your thoughts without judging them.", 45),
            ("Choose one positive intention.", 45),
        ]

        self.mindfulness_phase_index = 0
        self.mindfulness_seconds_remaining = 45

        self._clear()

        panel = self._detail_card("A moment to pause")
        self.mindfulness_instruction = tk.Label(
            panel,
            text = "",
            font = ("Arial", 20, "bold"),
            bg = CARD, fg=INK,
            wraplength = 650
        )
        self.mindfulness_instruction.pack(pady = (12, 24))

        self.mindfulness_timer_label = tk.Label(
            panel,
            text = "",
            font = ("Arial", 32, "bold"),
            bg = CARD, fg=SAGE
        )
        self.mindfulness_timer_label.pack(pady = (0, 18))

        self.run_mindfulness_timer()

    def run_mindfulness_timer(self):
        instruction, duration = self.mindfulness_phases[self.mindfulness_phase_index]

        self.mindfulness_instruction.config(text = instruction)

        minutes, seconds = divmod(self.mindfulness_seconds_remaining, 60)

        self.mindfulness_timer_label.config(text = f"{minutes}:{seconds:02d}")

        if self.mindfulness_seconds_remaining > 0:
            self.mindfulness_seconds_remaining -= 1
            self.mindfulness_job = self.root.after(1000, self.run_mindfulness_timer)
        else:
            self.mindfulness_phase_index += 1

            if self.mindfulness_phase_index < len(self.mindfulness_phases):
                self.mindfulness_seconds_remaining = (
                    self.mindfulness_phases[
                        self.mindfulness_phase_index
                    ][1]
                )
                self.run_mindfulness_timer()
            else:
                self.mindfulness_job = None
                self.finish_mindfulness_session()

    def finish_mindfulness_session(self):
        self._clear()
        panel = self._detail_card("Mindfulness session complete",
                                  "Take one more moment to notice how you feel.")
        RoundedButton(panel, "Continue", self.show_mood_after,
                      width=180, height=44, fill=SAGE, hover=INK
                      ).pack(anchor="center")

if __name__ == "__main__":
    from database import Database
    from dashboard import Dashboard
    from activities import ActivityManager

    database = Database()
    activity_manager = ActivityManager(database)

    dashboard = Dashboard(
        database,
        user_id=1,
        activity_manager=activity_manager
    )

    root = tk.Tk()

    def return_to_dashboard():
        pass

    ActivitiesUI(
        root,
        dashboard,
        activity_manager,
        return_to_dashboard
    )

    root.mainloop()
