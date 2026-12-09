import os
import sys
import customtkinter as ctk
from PIL import Image, ImageFont

def minecraft_font(path, fallback="Segoe UI"):
    try:
        font_path = resource_path(path)
        if os.path.isfile(font_path):
            return ImageFont.truetype(font_path, 16).getname()[0]
    except Exception:
        pass
    return fallback

def resource_path(path):
    return os.path.join(getattr(sys, "_MEIPASS", os.path.abspath(".")), path)

def build_page(parent):
    """Build the image guide inside the supplied main-window content frame."""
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
    title.grid(row=0, column=0, sticky="w", padx=20, pady=(18, 8))
    image_label = ctk.CTkLabel(view, text="Select a category from the left.",
                               text_color="#9DB0B8", font=(minecraft_font("assets/mctext.ttf"), 13))
    image_label.grid(row=1, column=0, sticky="nsew", padx=14, pady=(0, 14))

    refs = {
        "Potions": "assets/guide/potions.jpg",
        "Trades": "assets/guide/trades.jpg",
        "Speedrun": "assets/guide/speedrun.jpg",
    }
    image_label._guide_image = None

    def show(name):
        title.configure(text=name)
        path = resource_path(refs[name])
        try:
            with Image.open(path) as source:
                image = source.convert("RGB")
            # Fit the image to the available view area without distorting it.
            view.update_idletasks()
            max_w = max(320, view.winfo_width() - 48)
            max_h = max(260, view.winfo_height() - 105)
            image.thumbnail((max_w, max_h), Image.Resampling.LANCZOS)
            photo = ctk.CTkImage(light_image=image, dark_image=image, size=image.size)
            image_label.configure(image=photo, text="")
            image_label._guide_image = photo
        except Exception:
            image_label.configure(image=None,
                text=f"{name} guide image is missing.\nExpected file: {refs[name]}")
            image_label._guide_image = None

    for name in refs:
        ctk.CTkButton(sidebar, text=name, height=42, anchor="w",
                      font=(minecraft_font("assets/mctext.ttf"), 13), command=lambda n=name: show(n)
                      ).pack(fill="x", padx=12, pady=4)
    show("Potions")
    return page

def show_window(parent=None):
    # Backward-compatible name; when parent is supplied this is an embedded page.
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
