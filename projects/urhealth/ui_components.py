

import tkinter as tk

from PIL import Image, ImageColor, ImageDraw, ImageTk

PAGE = "#F6F0E7"
CARD = "#FCFDFC"
INK = "#2D4745"
MUTED = "#5A6F6B"
SAGE = "#477369"
SOFT = "#E2ECE6"
BLUE = "#4D7180"
DEEP_BLUE = "#365963"
PALE_BLUE = "#E6EEF0"
NAV = "#DDE8E6"
WARM_YELLOW = "#CDB989"

def rounded_rect(canvas, x1, y1, x2, y2, radius, **kwargs):
    points = [x1+radius,y1, x2-radius,y1, x2,y1, x2,y1+radius,
              x2,y2-radius, x2,y2, x2-radius,y2, x1+radius,y2,
              x1,y2, x1,y2-radius, x1,y1+radius, x1,y1]
    return canvas.create_polygon(points, smooth=True, splinesteps=12, **kwargs)

class RoundedButton(tk.Canvas):
    def __init__(self, parent, text, command, width, height=48,
                 fill=SAGE, foreground="white", hover=None, font=("Arial", 13, "bold"),
                 icon=None):
        background = parent.cget("bg")
        super().__init__(parent, width=width, height=height, bg=background,
                         highlightthickness=0, takefocus=1, cursor="hand2")
        self.command = command
        self.hovered = False
        self.focused = False
        self.images = {
            "normal": self._pill_image(width, height, fill, background),
            "hover": self._pill_image(width, height, hover or fill, background),
            "focus": self._pill_image(width, height, fill, background, outline=INK),
            "hover_focus": self._pill_image(width, height, hover or fill, background,
                                             outline=INK),
        }
        self.shape = self.create_image(0, 0, anchor="nw", image=self.images["normal"])
        if icon == "breathing":
            center_y = height // 2
            for radius in (4, 8, 12):
                self.create_oval(26-radius, center_y-radius,
                                 26+radius, center_y+radius,
                                 outline=foreground, width=1)
        self.create_text(width // 2 + (12 if icon else 0), height // 2, text=text,
                         fill=foreground, font=font)
        self.bind("<Button-1>", self._click)
        self.bind("<Return>", self._click)
        self.bind("<space>", self._click)
        self.bind("<Enter>", lambda event: self._set_hover(True))
        self.bind("<Leave>", lambda event: self._set_hover(False))
        self.bind("<FocusIn>", lambda event: self._set_focus(True))
        self.bind("<FocusOut>", lambda event: self._set_focus(False))

    @staticmethod
    def _pill_image(width, height, fill, background, outline=None):
        scale = 4
        image = Image.new("RGBA", (width * scale, height * scale),
                          ImageColor.getrgb(fill) + (0,))
        draw = ImageDraw.Draw(image)
        inset = 2 * scale if outline else scale
        draw.rounded_rectangle(
            (inset, inset, width * scale - inset - 1, height * scale - inset - 1),
            radius=height * scale // 2 - inset, fill=fill,
            outline=outline, width=2 * scale if outline else 1,
        )
        return ImageTk.PhotoImage(image.resize((width, height), Image.Resampling.LANCZOS))

    def _update_image(self):
        key = "hover" if self.hovered else "normal"
        if self.focused:
            key = "hover_focus" if self.hovered else "focus"
        self.itemconfigure(self.shape, image=self.images[key])

    def _set_hover(self, value):
        self.hovered = value
        self._update_image()

    def _set_focus(self, value):
        self.focused = value
        self._update_image()

    def _click(self, event):
        self.focus_set()
        self.command()

class RoundedCard(tk.Canvas):
    def __init__(self, parent, width, padding=22, fill=CARD, fixed_height=None):
        super().__init__(parent, width=width, height=fixed_height or 80,
                         bg=PAGE, highlightthickness=0)
        self.card_width = width
        self.padding = padding
        self.fill = fill
        self.fixed_height = fixed_height
        inner_width = width - 2 * padding
        if fixed_height is None:
            self.content = tk.Frame(self, bg=fill, width=inner_width)
            self.create_window(padding, padding, window=self.content,
                               anchor="nw", width=inner_width)
            self.content.bind("<Configure>", self._resize)
            self._resize()
        else:
            viewport_height = fixed_height - 2 * padding
            self.viewport = tk.Canvas(self, width=inner_width - 12,
                                      height=viewport_height, bg=fill,
                                      highlightthickness=0, yscrollincrement=12)
            self.content = tk.Frame(self.viewport, bg=fill)
            self.viewport.create_window(0, 0, window=self.content,
                                        anchor="nw", width=inner_width - 12)
            self.content.bind("<Configure>", self._update_scroll_region)
            self.create_window(padding, padding, window=self.viewport,
                               anchor="nw")
            scrollbar = tk.Scrollbar(self, orient="vertical",
                                     command=self.viewport.yview,
                                     width=10, troughcolor=fill,
                                     activebackground=SOFT)
            self.viewport.configure(yscrollcommand=scrollbar.set)
            self.scrollbar_window = self.create_window(
                width - padding - 10, padding, window=scrollbar,
                anchor="nw", height=viewport_height)
            self._draw_background(fixed_height)

    def _update_scroll_region(self, event=None):
        self.viewport.configure(scrollregion=self.viewport.bbox("all"))
        needs_scroll = self.content.winfo_reqheight() > self.viewport.winfo_height()
        self.itemconfigure(self.scrollbar_window,
                           state="normal" if needs_scroll else "hidden")

    def scroll(self, direction):
        if self.fixed_height is None:
            return False
        first, last = self.viewport.yview()
        if (direction < 0 and first <= 0) or (direction > 0 and last >= 1):
            return False
        self.viewport.yview_scroll(direction, "units")
        return True

    def _draw_background(self, height):
        self.delete("background")
        rounded_rect(self, 1, 1, self.card_width-1, height-1, 22,
                     fill=self.fill, outline="", tags="background")
        self.tag_lower("background")

    def _resize(self, event=None):
        height = max(80, self.content.winfo_reqheight() + 2*self.padding)
        self.configure(height=height)
        self._draw_background(height)
