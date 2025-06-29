import tkinter as tk
from PIL import Image, ImageTk, ImageFont, ImageDraw
import os
import sys

class MinecraftButton(tk.Label):
    def __init__(self, master, text, command=None, **kwargs):
        self.master = master
        self.width = 200
        self.height = 50
        self.text = text
        self.command = command
        self.bg_color = "#008c45"
        self.bg_hover = "#0f7340"
        self.text_color = "#FFFFFF"
        self.edge_light = "#0dba62"
        self.edge_dark = "#013d01"
        self.border_color = "#000000"
        self.font_path = resource_path("assets/mctitle.ttf")
        try:
            self.font = ImageFont.truetype(self.font_path, 22)
        except:
            self.font = ImageFont.load_default()
        self.img_normal = self.render_button(self.bg_color)
        self.img_hover = self.render_button(self.bg_hover)
        self.tk_image = ImageTk.PhotoImage(self.img_normal, master=master)
        super().__init__(master, image=self.tk_image, bd=0, **kwargs)
        self.bind("<Enter>", self.on_enter)
        self.bind("<Leave>", self.on_leave)
        self.bind("<ButtonPress-1>", self.on_press)
        self.bind("<ButtonRelease-1>", self.on_release)

    def render_button(self, bg_color):
        img = Image.new("RGB", (self.width, self.height), bg_color)
        draw = ImageDraw.Draw(img)
        draw.rectangle([0, 0, self.width - 1, self.height - 1], fill=bg_color, outline=self.border_color, width=2)
        draw.line([(3, 3), (self.width - 4, 3)], fill=self.edge_light, width=4)
        draw.line([(3, 3), (3, self.height - 4)], fill=self.edge_light, width=4)
        draw.line([(3, self.height - 4), (self.width - 4, self.height - 4)], fill=self.edge_dark, width=4)
        draw.line([(self.width - 4, 3), (self.width - 4, self.height - 4)], fill=self.edge_dark, width=4)
        bbox = draw.textbbox((0, 0), self.text, font=self.font)
        text_width = bbox[2] - bbox[0]
        text_height = bbox[3] - bbox[1]
        text_x = (self.width - text_width) // 2
        text_y = (self.height - text_height) // 2
        draw.text((text_x, text_y), self.text, font=self.font, fill=self.text_color)
        return img

    def on_enter(self, event):
        self.tk_image = ImageTk.PhotoImage(self.img_hover, master=self.master)
        self.configure(image=self.tk_image)

    def on_leave(self, event):
        self.tk_image = ImageTk.PhotoImage(self.img_normal, master=self.master)
        self.configure(image=self.tk_image)

    def on_press(self, event):
        self.place_configure(y=self.winfo_y() + 2)

    def on_release(self, event):
        self.place_configure(y=self.winfo_y() - 2)
        if self.command:
            self.command()

# ---------------- GUI Layout ------------------

def center_window(win, width, height):
    screen_width = win.winfo_screenwidth()
    screen_height = win.winfo_screenheight()
    x = (screen_width - width) // 2
    y = (screen_height - height) // 2
    win.geometry(f"{width}x{height}+{x}+{y-40}")

def resource_path(relative_path):
        try:
            base_path = sys._MEIPASS
        except Exception:
            base_path = os.path.abspath(".")

        return os.path.join(base_path, relative_path)

def show_window():
    root = tk.Toplevel()
    root.title("Image Guide")
    root.iconbitmap(resource_path("assets/icon.ico"))
    center_window(root, 970, 720)
    root.resizable(False, False)

    # Background images
    btn_bg = ImageTk.PhotoImage(Image.open(resource_path("assets/guide_buttons.jpg")), master=root)
    img_bg = ImageTk.PhotoImage(Image.open(resource_path("assets/guide_frame.jpg")), master=root)

    # Left frame with background
    button_frame = tk.Frame(root, width=250, height=720)
    button_frame.place(x=0, y=0)

    # Add background label inside the frame
    bg_label = tk.Label(button_frame, image=btn_bg)
    bg_label.image = btn_bg
    bg_label.place(relwidth=1, relheight=1)

    # Right frame with background
    image_frame = tk.Label(root, image=img_bg)
    image_frame.image = img_bg
    image_frame.place(x=250, y=0, width=720, height=720)

    image_label = tk.Label(image_frame, bg="gray")
    image_label.place(relx=0.5, rely=0.5, anchor="center")

    def show_image(image_file):
        try:
            img = Image.open(image_file)
            try:
                resample = Image.Resampling.LANCZOS
            except AttributeError:
                resample = Image.LANCZOS
            img = img.resize((720, 720), resample)
            img_tk = ImageTk.PhotoImage(img, master=image_label)
            image_label.configure(image=img_tk)
            image_label.image = img_tk  # Keep reference to prevent GC
        except Exception as e:
            print(f"Error loading image: {e}")

    # Buttons
    images = {
        "Potions": resource_path("assets/guide/potions.jpg"),
        "Trades": resource_path("assets/guide/trades.jpg"),
        "Speedrun": resource_path("assets/guide/speedrun.jpg")
    }

    y_pos = 150
    for label, img_file in images.items():
        MinecraftButton(button_frame, text=label, command=lambda f=img_file: show_image(f)).place(x=25, y=y_pos)
        y_pos += 70
    
    root.grab_set()
    root.focus_force()
    root.lift()
    root.attributes("-topmost", True)
    root.after_idle(root.attributes, '-topmost', False)

if __name__ == "__main__":
    show_window()
