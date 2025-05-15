import os
import sys
import ctypes
import shutil
import getpass
import tkinter as tk
from tkinter import messagebox
from PIL import Image, ImageDraw, ImageFont, ImageTk

def is_admin():
    try:
        return ctypes.windll.shell32.IsUserAnAdmin()
    except:
        return False

if not is_admin():
    ctypes.windll.shell32.ShellExecuteW(
        None, "runas", sys.executable, ' '.join([f'"{arg}"' for arg in sys.argv]), None, 1
    )
    sys.exit()

username = getpass.getuser()

no_redownload_paths = [
    r"C:\Users\{0}\.lunarclient\launcher-cache",
    r"C:\Users\{0}\.lunarclient\logs",
    r"C:\Users\{0}\.lunarclient\mx-cache",
    r"C:\Users\{0}\.lunarclient\offline",
    r"C:\Users\{0}\AppData\Roaming\lunarclient\blob_storage",
    r"C:\Users\{0}\AppData\Roaming\lunarclient\Cache",
    r"C:\Users\{0}\AppData\Roaming\lunarclient\Code Cache",
    r"C:\Users\{0}\AppData\Roaming\lunarclient\Crashpad",
    r"C:\Users\{0}\AppData\Roaming\lunarclient\DawnCache",
    r"C:\Users\{0}\AppData\Roaming\lunarclient\DawnGraphiteCache",
    r"C:\Users\{0}\AppData\Roaming\lunarclient\DawnWebGPUCache",
    r"C:\Users\{0}\AppData\Roaming\lunarclient\GPUCache",
    r"C:\Users\{0}\AppData\Roaming\lunarclient\Local Storage",
    r"C:\Users\{0}\AppData\Roaming\lunarclient\Network",
    r"C:\Users\{0}\AppData\Roaming\lunarclient\sentry",
    r"C:\Users\{0}\AppData\Roaming\lunarclient\Partitions",
    r"C:\Users\{0}\AppData\Roaming\lunarclient\Session Storage",
    r"C:\Users\{0}\AppData\Roaming\lunarclient\Shared Dictionary",
    r"C:\Users\{0}\AppData\Roaming\lunarclient\shared_proto_db",
    r"C:\Users\{0}\AppData\Roaming\lunarclient\VideoDecodeStats",
    r"C:\Users\{0}\AppData\Roaming\lunarclient\WebStorage",
    r"C:\Users\{0}\AppData\Roaming\launcher\blob_storage",
    r"C:\Users\{0}\AppData\Roaming\launcher\Cache",
    r"C:\Users\{0}\AppData\Roaming\launcher\Code Cache",
    r"C:\Users\{0}\AppData\Roaming\launcher\Crashpad",
    r"C:\Users\{0}\AppData\Roaming\launcher\DawnCache",
    r"C:\Users\{0}\AppData\Roaming\launcher\GPUCache",
    r"C:\Users\{0}\AppData\Roaming\launcher\Local Storage",
    r"C:\Users\{0}\AppData\Roaming\launcher\logs",
    r"C:\Users\{0}\AppData\Roaming\launcher\Network",
    r"C:\Users\{0}\AppData\Roaming\launcher\sentry",
    r"C:\Users\{0}\AppData\Roaming\launcher\Session Storage",
    r"C:\Users\{0}\AppData\Roaming\launcher\Shared Dictionary",
    r"C:\Users\{0}\AppData\Roaming\launcher\WebStorage",
    r"C:\Users\{0}\AppData\Roaming\Code\blob_storage",
    r"C:\Users\{0}\AppData\Roaming\Code\Cache",
    r"C:\Users\{0}\AppData\Roaming\Code\CachedData",
    r"C:\Users\{0}\AppData\Roaming\Code\CachedExtensionVSIXs",
    r"C:\Users\{0}\AppData\Roaming\Code\CachedProfilesData",
    r"C:\Users\{0}\AppData\Roaming\Code\Code Cache",
    r"C:\Users\{0}\AppData\Roaming\Code\Crashpad",
    r"C:\Users\{0}\AppData\Roaming\Code\DawnCache",
    r"C:\Users\{0}\AppData\Roaming\Code\DawnGraphiteCache",
    r"C:\Users\{0}\AppData\Roaming\Code\DawnWebGPUCache",
    r"C:\Users\{0}\AppData\Roaming\Code\GPUCache",
    r"C:\Users\{0}\AppData\Roaming\Code\Local Storage",
    r"C:\Users\{0}\AppData\Roaming\Code\logs",
    r"C:\Users\{0}\AppData\Roaming\Code\Network",
    r"C:\Users\{0}\AppData\Roaming\Code\Session Storage",
    r"C:\Users\{0}\AppData\Roaming\Code\Shared Dictionary",
    r"C:\Users\{0}\AppData\Roaming\Code\WebStorage",
    r"C:\Users\{0}\AppData\Roaming\.minecraft\logs",
    r"C:\Users\{0}\AppData\Roaming\.minecraft\webcache2",
    r"C:\Users\{0}\AppData\Roaming\.minecraft\assets\skins",
    r"C:\Users\{0}\AppData\Roaming\.minecraft\assets\log_configs"
]

redownload_paths = [
    r"C:\Users\{0}\.lunarclient\game-cache",
    r"C:\Users\{0}\.lunarclient\textures",
    r"C:\Users\{0}\AppData\Roaming\.minecraft\server-resource-packs"
]

no_redownload_paths = [path.format(username) for path in no_redownload_paths]
redownload_paths = [path.format(username) for path in redownload_paths]

def delete_paths(paths):
    deleted = []
    for path in paths:
        if os.path.exists(path):
            try:
                if os.path.isfile(path):
                    os.remove(path)
                else:
                    shutil.rmtree(path)
                deleted.append(path)
            except Exception as e:
                pass
    return deleted

def delete_no_redownload():
    deleted = delete_paths(no_redownload_paths)
    messagebox.showinfo("Done", f"Deleted {len(deleted)} light data paths.")

def delete_all():
    all_paths = no_redownload_paths + redownload_paths
    deleted = delete_paths(all_paths)
    messagebox.showinfo("Done", f"Deleted {len(deleted)} total paths.")

class MinecraftButton(tk.Label):
    def __init__(self, master, text, command=None, **kwargs):
        self.master = master
        self.width = 350
        self.height = 75
        self.text = text
        self.command = command
        self.bg_color = "#008c45"
        self.bg_hover = "#0f7340"
        self.text_color = "#FFFFFF"
        self.edge_light = "#0dba62"
        self.edge_dark = "#013d01"
        self.border_color = "#000000"
        self.font_path = "assets/mctitle.ttf"
        try:
            self.font = ImageFont.truetype(self.font_path, 24)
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
        self.place_configure(x=self.winfo_x(),y=self.winfo_y() + 2)

    def on_release(self, event):
        self.place_configure(x=self.winfo_x(),y=self.winfo_y() - 2)
        if self.command:
            self.command()

def show_window(parent=None):
    if not is_admin():
        ctypes.windll.shell32.ShellExecuteW(
            None, "runas", sys.executable, ' '.join([f'"{arg}"' for arg in sys.argv]), None, 1
        )
        sys.exit()
    top = tk.Toplevel(master=parent) if parent else tk.Toplevel()
    top.title("Cache Cleaner")
    top.geometry("400x300")
    top.iconbitmap("assets/icon.ico")
    top.resizable(False, False)
    script_dir = os.path.dirname(os.path.abspath(__file__))
    image_path = os.path.join(script_dir, "assets/cache_cleaner.jpg")
    bg_image = Image.open(image_path)
    top.bg_photo = ImageTk.PhotoImage(bg_image, master=top)
    bg_label = tk.Label(top, image=top.bg_photo)
    bg_label.place(relwidth=1, relheight=1)
    MinecraftButton(top, text="LIGHT CLEAN", command=delete_no_redownload).place(x=25, y=110)
    MinecraftButton(top, text="HEAVY CLEAN", command=delete_all).place(x=25, y=200)
    top.grab_set()
    top.focus_force()
    top.lift()
    top.attributes("-topmost", True)
    top.after_idle(top.attributes, '-topmost', False)

if __name__ == "__main__":
    show_window()