import os
import sys
import customtkinter as ctk
from PIL import Image, ImageTk, ImageFont


def resource_path(path):
    return os.path.join(getattr(sys, "_MEIPASS", os.path.abspath(".")), path)


def minecraft_font(path, fallback="Segoe UI"):
    try:
        font_path = resource_path(path)
        if os.path.isfile(font_path):
            return ImageFont.truetype(font_path, 16).getname()[0]
    except Exception:
        pass
    return fallback


class GuideImageViewer(ctk.CTkFrame):
    """Clipped image viewport with wheel zoom and bounded click-and-drag panning."""
    def __init__(self, master, **kwargs):
        super().__init__(master, fg_color="#101820", corner_radius=10, **kwargs)
        self.canvas = __import__("tkinter").Canvas(
            self, bg="#101820", highlightthickness=0, bd=0
        )
        self.canvas.pack(fill="both", expand=True)
        self.source = None
        self.photo = None
        self.zoom = 1.0
        self.base_scale = 1.0
        self.offset_x = 0
        self.offset_y = 0
        self.drag_anchor = None
        self.canvas.bind("<Configure>", self._on_resize)
        self.canvas.bind("<ButtonPress-1>", self._start_drag)
        self.canvas.bind("<B1-Motion>", self._drag)
        self.canvas.bind("<MouseWheel>", self._wheel)
        self.canvas.bind("<Button-4>", lambda _e: self._zoom_by(1.15))
        self.canvas.bind("<Button-5>", lambda _e: self._zoom_by(1 / 1.15))

    def set_image(self, image):
        self.source = image.convert("RGBA")
        self.zoom = 1.0
        self.offset_x = self.offset_y = 0
        self.after(30, self._render)

    def _on_resize(self, _event=None):
        if self.source is not None:
            self._render()

    def _base_dimensions(self):
        w = max(1, self.canvas.winfo_width())
        h = max(1, self.canvas.winfo_height())
        # Fit to the viewport width; tall images are cropped to the viewport
        # and can be inspected by dragging. The canvas clips all overflow.
        scale = w / self.source.width
        return scale, w, max(1, int(self.source.height * scale))

    def _render(self):
        if self.source is None:
            return
        cw = max(1, self.canvas.winfo_width())
        ch = max(1, self.canvas.winfo_height())
        self.base_scale, base_w, base_h = self._base_dimensions()
        scale = self.base_scale * self.zoom
        iw = max(1, int(self.source.width * scale))
        ih = max(1, int(self.source.height * scale))
        # Clamp offsets so the image always covers the viewport; no empty
        # background can appear around it while zooming or panning.
        if iw <= cw:
            self.offset_x = (cw - iw) // 2
        else:
            self.offset_x = min(0, max(cw - iw, self.offset_x))
        if ih <= ch:
            self.offset_y = (ch - ih) // 2
        else:
            self.offset_y = min(0, max(ch - ih, self.offset_y))
        resized = self.source.resize((iw, ih), Image.Resampling.LANCZOS)
        self.photo = ImageTk.PhotoImage(resized)
        self.canvas.delete("all")
        self.canvas.create_image(self.offset_x, self.offset_y, image=self.photo, anchor="nw")

    def _zoom_by(self, factor, center=None):
        if self.source is None:
            return
        old = self.zoom
        self.zoom = min(4.0, max(1.0, self.zoom * factor))
        if self.zoom == old:
            return
        if center is None:
            center = (self.canvas.winfo_width() / 2, self.canvas.winfo_height() / 2)
        cx, cy = center
        ratio = self.zoom / old
        self.offset_x = int(cx - (cx - self.offset_x) * ratio)
        self.offset_y = int(cy - (cy - self.offset_y) * ratio)
        self._render()

    def _wheel(self, event):
        self._zoom_by(1.15 if event.delta > 0 else 1 / 1.15, (event.x, event.y))
        return "break"

    def _start_drag(self, event):
        self.drag_anchor = (event.x, event.y, self.offset_x, self.offset_y)
        self.canvas.configure(cursor="fleur")

    def _drag(self, event):
        if self.drag_anchor is None:
            return
        x, y, ox, oy = self.drag_anchor
        self.offset_x = ox + event.x - x
        self.offset_y = oy + event.y - y
        self._render()


def build_page(parent):
    page = ctk.CTkFrame(parent, fg_color="transparent")
    page.pack(fill="both", expand=True)
    page.grid_columnconfigure(1, weight=1)
    page.grid_rowconfigure(0, weight=1)

    sidebar = ctk.CTkFrame(page, width=190, corner_radius=14, fg_color="#14221D")
    sidebar.grid(row=0, column=0, sticky="nsw", padx=(0, 14), pady=4)
    sidebar.grid_propagate(False)
    ctk.CTkLabel(sidebar, text="FIELD GUIDE", font=(minecraft_font("assets/mctitle.ttf"), 20),
                 text_color="#62D995").pack(anchor="w", padx=16, pady=(20, 3))
    ctk.CTkLabel(sidebar, text="VISUAL REFERENCES", font=(minecraft_font("assets/mctext.ttf"), 10),
                 text_color="#A8B9B0").pack(anchor="w", padx=16, pady=(0, 18))

    view = ctk.CTkFrame(page, fg_color="#192630", corner_radius=14)
    view.grid(row=0, column=1, sticky="nsew", pady=4)
    view.grid_columnconfigure(0, weight=1)
    view.grid_rowconfigure(1, weight=1)
    title = ctk.CTkLabel(view, text="Choose a guide", font=(minecraft_font("assets/mctitle.ttf"), 22))
    title.grid(row=0, column=0, sticky="w", padx=16, pady=(12, 8))
    viewer = GuideImageViewer(view)
    viewer.grid(row=1, column=0, sticky="nsew", padx=12, pady=(0, 12))

    refs = {
        "Potions": "assets/guide/potions.jpg",
        "Trades": "assets/guide/trades.jpg",
        "Speedrun": "assets/guide/speedrun.jpg",
    }
    loaded = {}

    def show(name):
        title.configure(text=f"{name}  •  Scroll to zoom · Drag to pan")
        try:
            if name not in loaded:
                with Image.open(resource_path(refs[name])) as source:
                    loaded[name] = source.convert("RGBA")
            viewer.set_image(loaded[name])
        except Exception:
            viewer.canvas.delete("all")
            viewer.canvas.create_text(
                max(1, viewer.canvas.winfo_width() // 2),
                max(1, viewer.canvas.winfo_height() // 2),
                text=f"{name} guide image is missing.\\nExpected: {refs[name]}",
                fill="#9DB0B8", justify="center"
            )
            viewer.source = None

    for name in refs:
        ctk.CTkButton(sidebar, text=name, height=42, anchor="w",
                      font=(minecraft_font("assets/mctext.ttf"), 13),
                      command=lambda n=name: show(n)).pack(fill="x", padx=12, pady=4)
    show("Potions")
    return page


def show_window(parent=None):
    if parent is None:
        root = ctk.CTk()
        root.title("WindCraft • Image guide")
        root.geometry("1000x720")
        build_page(root)
        root.mainloop()
    else:
        return build_page(parent)


if __name__ == "__main__":
    show_window()
