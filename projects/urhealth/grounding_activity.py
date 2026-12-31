import tkinter as tk
from ui_components import PAGE, INK, SAGE, SOFT, RoundedButton

class GroundingActivity:
    def __init__(self, root, on_complete = None, on_activities = None):
        self.root = root
        self.on_complete = on_complete
        self.on_activities = on_activities
        

        self.steps = [
            "Name 5 things you can see.",
            "Name 4 things you can feel.",
            "Name 3 things you can hear.",
            "Name 2 things you can smell.",
            "Name 1 things you can taste."
        ]
        self.current_step = 0
        self.responses = []
        self.response_entries = []

        self.create_widgets()

    def create_widgets(self):
        self.title_label = tk.Label(
            self.root,
            text = "5-4-3-2-1 Grounding",
            bg = PAGE,
            fg = INK,
            font = ("Arial", 22, "bold")
        )
        self.title_label.pack(pady = (30, 5))

        self.prompt_label = tk.Label(
            self.root,
            text = self.steps[self.current_step],
            bg = PAGE,
            fg = INK,
            font = ("Arial", 18, "bold")
        )
        self.prompt_label.pack(pady = (5, 20))

        self.response_entries = []

        number_of_entries = 5 - self.current_step

        for _ in range(number_of_entries):
            entry = tk.Entry(
                self.root,
                font = ("Arial", 14),
                bg = "white",
                width = 45
            )
            entry.pack(pady = 5)
            self.response_entries.append(entry)

        self.next_button = RoundedButton(
            self.root, "Next", self.next_step, width=180, height=44,
            fill=SAGE, hover=INK,
        )
        self.next_button.pack(pady = 20)

    def next_step(self):
        current_responses = []

        for entry in self.response_entries:
            response = entry.get().strip()

            if response == "":
                return

            current_responses.append(response)

        self.responses.append(current_responses)
        self.current_step += 1

        if self.current_step < len(self.steps):
            self.prompt_label.destroy()

            for entry in self.response_entries:
                entry.destroy()

            self.next_button.destroy()
            self.title_label.destroy()

            self.create_widgets()
        else:
            self.finish_activity()

    def return_to_activities(self):
        if self.on_activities is not None:
            self.on_activities()

    def finish_activity(self):
        self.prompt_label.config(
            text = "Grounding activity complete!",
            bg = PAGE
        )

        for entry in self.response_entries:
            entry.destroy()
        
        self.next_button.destroy()

        self.complete_label = tk.Label(
            self.root,
            text = "Grounding activity complete!",
            bg = PAGE,
            font = ("Arial", 22, "bold")
        )
        self.complete_label.pack(pady = 40)

        self.summary_label = tk.Label(
            self.root,
            text = f"You completed all {len(self.responses)} grounding steps.",
            bg = PAGE,
            font = ("Arial", 16)
        )
        self.summary_label.pack(pady = 15)

        self.restart_button = RoundedButton(
            self.root, "Restart activity", self.restart_activity,
            width=190, height=42, fill=SOFT, foreground=INK,
        )
        self.restart_button.pack(pady=10)

        if self.on_complete is not None:
            self.on_complete(self.responses)

    def restart_activity(self):
        self.current_step = 0
        self.responses = []

        if self.current_step < len(self.steps):
            self.complete_label.destroy()
            self.summary_label.destroy()
            self.restart_button.destroy()

        self.create_widgets()

if __name__ == "__main__":
    root = tk.Tk()
    root.title("Grounding Activity")
    root.geometry("800x600")
    root.configure(bg=PAGE)

    activity = GroundingActivity(root)

    root.mainloop()
