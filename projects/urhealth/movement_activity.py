import tkinter as tk
from ui_components import PAGE, INK, MUTED, SAGE, SOFT, RoundedButton

class MovementActivity:
    def __init__(self, root, activity, on_back = None, on_complete = None):
        self.root = root
        self.activity = activity
        self.on_back = on_back
        self.on_complete = on_complete

        self.movements = [
            "Five slow squats",
            "Shake out your arms",
            "Walk in place"
        ]

        self.create_widgets()

    def create_widgets(self):
        self.clear_screen()
        self.create_center_frame()

        self.title_label = tk.Label(
            self.content_frame,
            text = self.activity["title"],
            font = ("Arial", 22, "bold"),
            bg = PAGE, fg=INK
        )
        self.title_label.pack(pady = 30)

        self.prompt_label = tk.Label(
            self.content_frame,
            text = "Choose a movement:",
            font = ("Arial", 18),
            bg = PAGE, fg=MUTED
        )
        self.prompt_label.pack(pady = 20)

        for movement in self.movements:
            self.movement_button = RoundedButton(
                self.content_frame, movement,
                lambda selected=movement: self.start_movement(selected),
                width=320, height=46, fill=SOFT, foreground=INK,
            )
            self.movement_button.pack(pady = 10)

    def start_movement(self, movement):

        self.current_movement = movement
        self.remaining_time = 10

        self.clear_screen()
        self.create_center_frame()

        self.movement_label = tk.Label(
            self.content_frame,
            text = f"Starting: {movement}",
            font = ("Arial", 24, "bold"),
            bg = PAGE
        )
        self.movement_label.pack(pady = 50)

        self.animation_label = tk.Label(
            self.content_frame,
            text="Get ready",
            font=("Arial", 20),
            bg=PAGE
        )
        self.animation_label.pack(pady=30)

        back_button = RoundedButton(
            self.content_frame, "Back to movement list",
            self.return_to_movement_list, width=230, height=42,
            fill=SOFT, foreground=INK,
        )
        back_button.pack(pady=30)

        self.run_animation()

    def return_to_movement_list(self):
        if hasattr(self, "animation_job"):
            self.root.after_cancel(self.animation_job)
            self.animation_job = None

        self.create_widgets()

    def run_animation(self):
        if self.remaining_time <= 0:
            self.finish_movement()
            return

        self.animation_label.config(
            text=f"{self.current_movement}\n\n"
                f"{self.remaining_time} seconds remaining"
        )

        self.remaining_time -= 1

        self.animation_job = self.root.after(
            1000,
            self.run_animation
        )

    def finish_movement(self):
        self.animation_job = None
        
        self.clear_screen()
        self.create_center_frame()

        self.completion_frame = tk.Frame(
            self.content_frame,
            bg=PAGE
        )
        self.completion_frame.pack(
            expand=True,
            anchor="center"
        )

        self.complete_label = tk.Label(
            self.completion_frame,
            text = f"{self.current_movement} complete!",
            font = ("Arial", 22, "bold"),
            bg = PAGE
        )
        self.complete_label.pack(pady = 30)

        self.another_button = RoundedButton(
            self.completion_frame, "Choose another movement",
            self.create_widgets, width=260, height=44,
            fill=SOFT, foreground=INK,
        )
        self.another_button.pack(pady = 15)

        self.back_button = RoundedButton(
            self.completion_frame, "Finish activity",
            self.complete_activity, width=220, height=44,
            fill=SAGE, hover=INK,
        )
        self.back_button.pack(pady = 15)

    def clear_screen(self):
        for widget in self.root.winfo_children():
            widget.destroy()

    def create_center_frame(self):
        self.center_frame = tk.Frame(
            self.root,
            bg=PAGE
        )
        self.center_frame.pack(
            expand=True,
            fill="both"
        )

        self.center_frame.grid_rowconfigure(0, weight=1)
        self.center_frame.grid_columnconfigure(0, weight=1)

        self.content_frame = tk.Frame(
            self.center_frame,
            bg=PAGE
        )
        self.content_frame.grid(
            row=0,
            column=0
        )

    def return_to_activities(self):
        if getattr(self, "animation_job", None) is not None:
            self.root.after_cancel(self.animation_job)
            self.animation_job = None
        if self.on_back is not None:
            self.on_back()

    def check_completion(self):
        all_completed = all(
            movement_var.get()
            for movement_var in self.movement_checks
        )

        if all_completed:
            self.complete_button.config(state = tk.NORMAL)

    def complete_activity(self):
        if self.on_complete is not None:
            self.on_complete()
if __name__ == "__main__":
    root = tk.Tk()
    root.title("Movement Activity")
    root.geometry("800x600")
    root.configure(bg=PAGE)

    test_activity = {
        "title": "Short Movement Break",
        "description": "Complete three short movements to refresh your body and energy.",
        "movements": [
            "Five slow squats",
            "Shake out your arms",
            "Walk in place"
        ]
    }

    MovementActivity(root, test_activity)

    root.mainloop()
