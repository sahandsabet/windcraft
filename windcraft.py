import tkinter as tk
from tkinter import messagebox
from PIL import Image, ImageTk, ImageDraw, ImageFont
import webbrowser
import requests
import threading
import sys
import os

from requests.exceptions import RequestException
import cache_cleaner
import enchant_calculator
import stronghold_calculator
import guide

# === Splash Screen ===
class SplashScreen(tk.Toplevel):
    def __init__(self, root, image_path, duration=3000):
        super().__init__(root)
        self.duration = duration
        self.overrideredirect(True)
        self.configure(bg='black')

        # Load and display splash image
        image = Image.open(image_path)
        self.photo = ImageTk.PhotoImage(image)
        self.image_width, self.image_height = image.size

        label = tk.Label(self, image=self.photo, bg='black')
        label.pack()

        # Add progress bar container
        self.progress_container = tk.Frame(self, bg='black', height=7)
        self.progress_container.pack(fill="x", pady=(0, 0))

        # Add animated cyan progress bar
        self.progress = tk.Frame(self.progress_container, bg="#00FFFF", height=7, width=0)
        self.progress.place(x=0, y=0)

        # Delay centering until size is known
        self.after(10, self.setup)

    def setup(self):
        self.center_window(self.image_width, self.image_height + 7)
        self.animate_progress_bar()
        self.after(self.duration, self.destroy)

    def animate_progress_bar(self):
        total_steps = 100
        step_duration = self.duration // total_steps
        bar_max_width = self.image_width

        def grow(step=0):
            if step <= total_steps:
                new_width = int((bar_max_width * step) / total_steps)
                self.progress.config(width=new_width)
                self.after(step_duration, lambda: grow(step + 1))

        grow()

    def center_window(self, width, height):
        screen_width = self.winfo_screenwidth()
        screen_height = self.winfo_screenheight()
        x = (screen_width - width) // 2
        y = (screen_height - height) // 2
        self.geometry(f"{width}x{height}+{x}+{y}")

# === Minecraft-Style Button ===
class MinecraftButton(tk.Label):
    def __init__(self, master, text, command=None, color=0, animation=True, **kwargs):
        self.width = 350
        self.height = 75
        self.text = text
        self.command = command
        self._hovering = False
        self.animation = animation
        self.color = int(color)

        self.bg_color = ["#008c45","#de0a26","#202020"]
        self.bg_hover = ["#0f7340","#b80b22"]
        self.text_color = "#FFFFFF"
        self.edge_light = ["#0dba62","#ff1f3c","#7a7a7a"]
        self.edge_dark = ["#013d01","#4f0711","#595959"]
        self.border_color = "#000000"

        self.font_path = resource_path("assets/mctitle.ttf")
        try:
            if self.color == 0:
                self.font = ImageFont.truetype(self.font_path, 24)
            elif self.color == 1:
                self.font = ImageFont.truetype(self.font_path, 16)
                self.width = 70
                self.height = 50
            elif self.color == 2:
                self.font = ImageFont.truetype(self.font_path, 28)
            else:
                self.font = ImageFont.truetype(self.font_path, 16)
                self.width = 270
                self.height = 50
                self.color = 0
        except:
            self.font = ImageFont.load_default()

        self.img_normal = self.render_button(self.bg_color[self.color])

        self.tk_image = ImageTk.PhotoImage(self.img_normal)
        super().__init__(master, image=self.tk_image, bd=0, **kwargs)
        
        if self.color != 2:
            self.img_hover = self.render_button(self.bg_hover[self.color])
            self.bind("<Enter>", self.on_enter)
            self.bind("<Leave>", self.on_leave)
            self.bind("<ButtonPress-1>", self.on_press)
            self.bind("<ButtonRelease-1>", self.on_release)

    def render_button(self, bg_color):
        img = Image.new("RGB", (self.width, self.height), bg_color)
        draw = ImageDraw.Draw(img)

        if self.color !=2:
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
        self._hovering = True
        self.tk_image = ImageTk.PhotoImage(self.img_hover)
        self.configure(image=self.tk_image)

    def on_leave(self, event):
        self._hovering = False
        self.tk_image = ImageTk.PhotoImage(self.img_normal)
        self.configure(image=self.tk_image)

    def on_press(self, event):
        if self.animation:
            self.place_configure(y=self.winfo_y() + 2)

    def on_release(self, event):
        if self.animation:
            self.place_configure(y=self.winfo_y() - 2)
        if hasattr(self, '_hovering') and self._hovering and self.command:
            self.command()

# === Maps And Packs Cards ===
class PacksCard(tk.Frame):
    def __init__(self, parent, image_path, button_url, **kwargs):
        super().__init__(parent, **kwargs)

        # Outer frame (white border)
        self.border = tk.Frame(self, bg="white", padx=2, pady=2)
        self.border.pack()  # External spacing if needed

        # Inner content frame (actual card)
        self.card = tk.Frame(self.border, bg="#202020")
        self.card.pack(fill="both", expand=True)

        # Load and display image
        img = Image.open(image_path).resize((350, 150))
        self.photo = ImageTk.PhotoImage(img)
        self.img_label = tk.Label(self.card, image=self.photo, bg="#202020", borderwidth=0, highlightthickness=0)
        self.img_label.pack()

        # Create button
        self.btn = MinecraftButton(self.card, text="DOWNLOAD NOW", command=lambda: webbrowser.open(button_url), animation=False)
        self.btn.pack()

# === Main Application ===
class MinecraftApp(tk.Tk):
    def __init__(self):
        super().__init__()
        self.title("WindCraft")
        self.iconbitmap(resource_path("assets/icon.ico"))
        self.geometry("405x720")
        self.resizable(False, False)

        # Load background image
        bg_image = Image.open(resource_path("assets/background.jpg"))
        eye_bg_image = Image.open(resource_path("assets/eye_bg.jpg"))
        self.center_window(bg_image.width, bg_image.height)
        self.bg_photo = ImageTk.PhotoImage(bg_image)
        self.eye_bg_photo = ImageTk.PhotoImage(eye_bg_image)
        self.thread = threading.Thread()
        self.thread_stop_event = threading.Event()

        self.bg_label = tk.Label(self, image=self.bg_photo)
        self.bg_label.place(relwidth=1, relheight=1)

        self.main_buttons = []

        self.calc_button = MinecraftButton(self, text="CALCULATORS", command=self.show_calc_menu)
        self.calc_button.place(x=27, y=210)
        self.main_buttons.append(self.calc_button)

        self.guide_button = MinecraftButton(self, text="IMAGE GUIDE", command=self.image_guide)
        self.guide_button.place(x=27, y=300)
        self.main_buttons.append(self.guide_button)

        self.cache_button = MinecraftButton(self, text="CACHE CLEANER", command=self.show_cache_menu)
        self.cache_button.place(x=27, y=390)
        self.main_buttons.append(self.cache_button)

        self.packs_button = MinecraftButton(self, text="MAPS AND PACKS", command=self.show_packs_menu)
        self.packs_button.place(x=27, y=480)
        self.main_buttons.append(self.packs_button)

        self.help_button = MinecraftButton(self, text="HELP CENTER", command=self.help_center, color=3)
        self.help_button.place(x=107, y=650)
        self.main_buttons.append(self.help_button)

        self.exit_button = MinecraftButton(self, text="EXIT", command=self.quit, color=1)
        self.exit_button.place(x=28, y=650)
        self.main_buttons.append(self.exit_button)

        # Submenu buttons (hidden initially)
        self.enchant_button = MinecraftButton(self, text="ENCHANT CALCULATOR", command=self.enchant_order)
        self.stronghold_button = MinecraftButton(self, text="STRONGHOLD FINDER", command=self.eye_calculator)
        self.lightcache_button = MinecraftButton(self, text="LIGHT CLEANER", command=cache_cleaner.delete_no_redownload)
        self.heavycache_button = MinecraftButton(self, text="HEAVY CLEANER", command=cache_cleaner.delete_all)
        self.lunarcache_button = MinecraftButton(self, text="LUNAR CLEANER", command=cache_cleaner.delete_lunar)
        self.back_button = MinecraftButton(self, text="BACK", command=self.show_main_menu, color=1)

        self.calc_buttons = [self.enchant_button, self.stronghold_button, self.back_button]
        self.cache_buttons = [self.lightcache_button, self.heavycache_button, self.lunarcache_button, self.back_button]
            
        self.eye_output_label = tk.Label(self,text="Use F9 First",bg="#202020",fg="#FFFFFF",font=("Arial", 17))
        self.eye_output_label_2 = tk.Label(self,text="Use F9 First",bg="#202020",fg="#FFFFFF",font=("Arial", 17))

    def enchant_order(self):
        enchant_calculator.show_window()

    def eye_calculator(self):
        self.eye_output_label.config(text="Use F9 First")
        self.eye_output_label_2.config(text="Use F9 First")
        self.thread_stop_event.clear()
        self.after(1, self._do_eye_calc)
    
    def _do_eye_calc(self):
        self.bg_label.configure(image=self.eye_bg_photo)
        for btn in self.calc_buttons:
            btn.place_forget()

        self.eye_output_label.place(x=195, y=497)
        self.eye_output_label_2.place(x=195, y=547)
        self.back_button.place(x=28, y=650)

        def run_eye_calc():
            result = stronghold_calculator.findStronghold(self.thread_stop_event)
            try:
                result_nether = f"{int(result[0]/8)} , {int(result[1]/8)}"
                result_over = f"{result[0]} , {result[1]}"
            except:
                result_over = "Failed"
                result_nether = "Failed"
            def update_labels():
                self.eye_output_label.config(text=result_over)
                self.eye_output_label_2.config(text=result_nether)
            self.after(0,update_labels)

        self.thread = threading.Thread(target=run_eye_calc)
        self.thread.start()

    def image_guide(self):
        guide.show_window()

    def show_packs_menu(self):
        for btn in self.main_buttons:
            btn.place_forget()
        self.bg_label.configure(image='', bg="#202020")
        self.scroll_canvas = tk.Canvas(self, width=405, height=640, bg="#202020", highlightthickness=0)
        self.scroll_frame = tk.Frame(self.scroll_canvas, bg="#202020", padx=16)
        self.scrollbar = tk.Scrollbar(self, orient="vertical", command=self.scroll_canvas.yview)
        self.scroll_canvas.configure(yscrollcommand=self.scrollbar.set)

        self.scroll_canvas.create_window((0, 0), window=self.scroll_frame, anchor="nw")
        self.scroll_canvas.bind_all("<MouseWheel>", self._on_mousewheel)

        self.scroll_canvas.place(x=0, y=0)
        self.scrollbar.place(x=385, y=0, relheight=1)

        self.scroll_frame.bind("<Configure>", lambda e: self.scroll_canvas.configure(scrollregion=self.scroll_canvas.bbox("all")))

        self.packs_lable = MinecraftButton(self.scroll_frame,text="MAPS AND PACKS",color=2)
        self.packs_lable.pack(pady=20,padx=(2,0))

        for _ in range(3):
            pack_card = PacksCard(self.scroll_frame,image_path=resource_path("assets/packs/card1.jpg"),button_url=f"https://windcraft.sa-sa.ir")
            pack_card.pack(pady=(20,5))

        self.back_button.place(x=28, y=650)

    def help_center(self):
        webbrowser.open('https://windcraft.sa-sa.ir/docs')

    def show_calc_menu(self):
        self.after(1, self._do_show_calc_menu)

    def _do_show_calc_menu(self):
        for btn in self.main_buttons:
            btn.place_forget()
        self.enchant_button.place(x=27, y=210)
        self.stronghold_button.place(x=27, y=300)
        self.back_button.place(x=28, y=650)

    def show_cache_menu(self):
        self.after(1, self._do_show_cache_menu)

    def _do_show_cache_menu(self):
        for btn in self.main_buttons:
            btn.place_forget()
        self.lightcache_button.place(x=27, y=210)
        self.heavycache_button.place(x=27, y=300)
        self.lunarcache_button.place(x=27, y=390)
        self.back_button.place(x=28, y=650)

    def show_main_menu(self):
        self.after(1, self._do_show_main_menu)

    def _do_show_main_menu(self):
        self.bg_label.configure(image=self.bg_photo)
        for btn in self.calc_buttons:
            btn.place_forget()

        for btn in self.cache_buttons:
            btn.place_forget()

        if self.thread and self.thread.is_alive():
            self.thread_stop_event.set()
            self.thread.join(timeout=0.1)

        self.eye_output_label.place_forget()
        self.eye_output_label_2.place_forget()

        if hasattr(self, 'scroll_canvas'):
            self.scroll_canvas.unbind_all("<MouseWheel>")
            self.scroll_canvas.destroy()
            self.scrollbar.destroy()
            self.scroll_frame.destroy()
            self.back_button.place_forget()

        for btn in self.main_buttons:
            btn.place(x=btn.winfo_x(), y=btn.winfo_y())

    def _on_mousewheel(self, event):
        self.scroll_canvas.yview_scroll(int(-1 * (event.delta / 120)), "units")

    def center_window(self, width, height):
        screen_width = self.winfo_screenwidth()
        screen_height = self.winfo_screenheight()
        x = (screen_width - width) // 2
        y = (screen_height - height) // 2
        self.geometry(f"{width}x{height}+{x}+{y-30}")

# === Launch Sequence ===
def show_splash_then_main():
    root = MinecraftApp()
    splash_duration = 3000
    splash = SplashScreen(root, resource_path("assets/splash.jpg"), splash_duration)
    root.withdraw()

    def start_main():
        splash.destroy()
        check_for_update()
        root.deiconify()

    root.after(splash_duration, start_main)
    root.mainloop()

def check_for_update():
    try:
        response = requests.get("https://windcraft.sa-sa.ir/version.php", headers={"Request_Secret": "GCCk=91'G6q%(Fu1Acki"}, timeout=5)
        response.raise_for_status()
        remote_version = response.text.strip()
        if remote_version != "1.0.0":
            messagebox.showinfo("Update Available", f"A new version ({remote_version}) is available!\nPlease update from the website.")
    except:
        pass

def resource_path(relative_path):
        try:
            base_path = sys._MEIPASS
        except Exception:
            base_path = os.path.abspath(".")

        return os.path.join(base_path, relative_path)

# === Run Application ===
if __name__ == "__main__":
    show_splash_then_main()
