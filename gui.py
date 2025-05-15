import tkinter as tk
from tkinter import font as tkfont
from PIL import Image, ImageTk, ImageDraw, ImageFont
import io
import webbrowser
import cache_cleaner
import enchant_calculator
import guide

# === Splash Screen ===
class SplashScreen(tk.Toplevel):
    def __init__(self, root, image_path, duration=3000):
        super().__init__(root)
        self.duration = duration
        self.overrideredirect(True)
        self.configure(bg='black')

        image = Image.open(image_path)
        self.photo = ImageTk.PhotoImage(image)

        label = tk.Label(self, image=self.photo, bg='black')
        label.pack()

        self.center_window(image.width, image.height)
        self.after(self.duration, self.destroy)

    def center_window(self, width, height):
        screen_width = self.winfo_screenwidth()
        screen_height = self.winfo_screenheight()
        x = (screen_width - width) // 2
        y = (screen_height - height) // 2
        self.geometry(f"{width}x{height}+{x}+{y}")

# === Minecraft-Style Button ===
class MinecraftButton(tk.Label):
    def __init__(self, master, text, command=None, color=0, **kwargs):
        self.width = 350
        self.height = 75
        self.text = text
        self.command = command
        self.color = int(color)

        self.bg_color = ["#008c45","#de0a26"]
        self.bg_hover = ["#0f7340","#b80b22"]
        self.text_color = "#FFFFFF"
        self.edge_light = ["#0dba62","#ff1f3c"]
        self.edge_dark = ["#013d01","#4f0711"]
        self.border_color = "#000000"

        self.font_path = "assets/mctitle.ttf"
        try:
            if self.color == 0:
                self.font = ImageFont.truetype(self.font_path, 24)
            elif self.color == 1:
                self.font = ImageFont.truetype(self.font_path, 16)
                self.width = 60
                self.height = 50
            else:
                self.font = ImageFont.truetype(self.font_path, 16)
                self.width = 283
                self.height = 50
                self.color = 0
        except:
            self.font = ImageFont.load_default()

        self.img_normal = self.render_button(self.bg_color[self.color])
        self.img_hover = self.render_button(self.bg_hover[self.color])

        self.tk_image = ImageTk.PhotoImage(self.img_normal)
        super().__init__(master, image=self.tk_image, bd=0, **kwargs)

        self.bind("<Enter>", self.on_enter)
        self.bind("<Leave>", self.on_leave)
        self.bind("<ButtonPress-1>", self.on_press)
        self.bind("<ButtonRelease-1>", self.on_release)

    def render_button(self, bg_color):
        img = Image.new("RGB", (self.width, self.height), bg_color)
        draw = ImageDraw.Draw(img)

        # Outer border
        draw.rectangle([0, 0, self.width - 1, self.height - 1], fill=bg_color, outline=self.border_color, width=2)

        # Simulated 3D bevel:
        # Top and Left highlight
        draw.line([(3, 3), (self.width - 4, 3)], fill=self.edge_light[self.color], width=4)
        draw.line([(3, 3), (3, self.height - 4)], fill=self.edge_light[self.color], width=4)

        # Bottom and Right shadow
        draw.line([(3, self.height - 4), (self.width - 4, self.height - 4)], fill=self.edge_dark[self.color], width=4)
        draw.line([(self.width - 4, 3), (self.width - 4, self.height - 4)], fill=self.edge_dark[self.color], width=4)

        # Text
        bbox = draw.textbbox((0, 0), self.text, font=self.font)
        text_width = bbox[2] - bbox[0]
        text_height = bbox[3] - bbox[1]
        text_x = (self.width - text_width) // 2
        text_y = (self.height - text_height) // 2
        draw.text((text_x, text_y), self.text, font=self.font, fill=self.text_color)

        return img

    def on_enter(self, event):
        self.tk_image = ImageTk.PhotoImage(self.img_hover)
        self.configure(image=self.tk_image)

    def on_leave(self, event):
        self.tk_image = ImageTk.PhotoImage(self.img_normal)
        self.configure(image=self.tk_image)

    def on_press(self, event):
        self.place_configure(y=self.winfo_y() + 2)

    def on_release(self, event):
        self.place_configure(y=self.winfo_y() - 2)
        if self.command:
            self.command()


# === Main Application ===
class MinecraftApp(tk.Tk):
    def __init__(self):
        super().__init__()
        self.title("WindCraft")
        self.iconbitmap("assets/icon.ico")
        self.geometry("405x720")
        self.resizable(False, False)

        # Load background image
        bg_image = Image.open("assets/background.jpg")
        self.center_window(bg_image.width, bg_image.height)
        self.bg_photo = ImageTk.PhotoImage(bg_image)

        self.bg_label = tk.Label(self, image=self.bg_photo)
        self.bg_label.place(relwidth=1, relheight=1)

        # Minecraft-style buttons
        self.enchant_button = MinecraftButton(self, text="ENCHANT CALCULATOR", command=self.enchant_order)
        self.enchant_button.place(x=27, y=210)

        self.guide_button = MinecraftButton(self, text="IMAGE GUIDE", command=self.image_guide)
        self.guide_button.place(x=27, y=300)

        self.cache_button = MinecraftButton(self, text="CACHE CLEANER", command=self.clear_cache)
        self.cache_button.place(x=27, y=390)

        self.soon_button = MinecraftButton(self, text="COMING SOON")
        self.soon_button.place(x=27, y=480)

        self.help_button = MinecraftButton(self, text="HELP CENTER", command=self.help_center,color=2)
        self.help_button.place(x=95, y=650)

        self.exit_button = MinecraftButton(self, text="EXIT", command=self.quit,color=1)
        self.exit_button.place(x=27, y=650)

    def clear_cache(self):
        cache_cleaner.show_window(self)

    def enchant_order(self):
        enchant_calculator.show_window()

    def image_guide(self):
        guide.show_window()

    def help_center(self):
        webbrowser.open('https://windcraft.sa-sa.ir/')
    def center_window(self, width, height):
        screen_width = self.winfo_screenwidth()
        screen_height = self.winfo_screenheight()
        x = (screen_width - width) // 2
        y = (screen_height - height) // 2
        self.geometry(f"{width}x{height}+{x}+{y-30}")

# === Launch Sequence ===
def show_splash_then_main():
    root = MinecraftApp()
    splash = SplashScreen(root, "assets/splash.jpg", duration=500)
    root.withdraw()

    def start_main():
        splash.destroy()
        root.deiconify()

    root.after(500, start_main)
    root.mainloop()

# === Run Application ===
if __name__ == "__main__":
    show_splash_then_main()
