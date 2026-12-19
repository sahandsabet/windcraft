import os
import sys
import threading
import webbrowser
import ctypes

import requests
import customtkinter as ctk
from tkinter import messagebox
from PIL import Image

import cache_cleaner
import enchant_calculator
import guide
import stronghold_calculator


def resource_path(path):
    base = getattr(sys, "_MEIPASS", os.path.abspath("."))
    return os.path.join(base, path)


BG = "#101820"
PANEL = "#192630"
PANEL2 = "#223440"
GREEN = "#39B86B"
YELLOW = "#C98A48"
BLUE = "#6489C8"
RED = "#844444"
TEXT = "#F2F6F3"
MUTED = "#9DB0B8"
HOVERS = {GREEN: "#278D4F",
          YELLOW: "#A36E34",
          BLUE: "#4466A0",
          RED: "#723939"}

def register_minecraft_fonts():
    """Register the supplied Minecraft fonts with Windows so Tk can use them."""
    registered = {}
    for key, rel_path, fallback in (
        ("title", "assets/mctitle.ttf", "Segoe UI"),
        ("text", "assets/mctext.ttf", "Segoe UI"),
    ):
        path = resource_path(rel_path)
        family = fallback
        if os.path.isfile(path):
            try:
                from PIL import ImageFont
                family = ImageFont.truetype(path, 16).getname()[0]
                if sys.platform == "win32":
                    gdi32 = ctypes.windll.gdi32
                    gdi32.AddFontResourceW(str(path))
                    ctypes.windll.user32.SendMessageW(0xFFFF, 0x001D, 0, 0)
            except Exception:
                pass
        registered[key] = family
    return registered


class WindCraft(ctk.CTk):
    def __init__(self):
        super().__init__()
        self.fonts = register_minecraft_fonts()
        self.title_font = self.fonts["title"]
        self.text_font = self.fonts["text"]
        self.title("WindCraft • Minecraft Toolkit")
        x = (self.winfo_screenwidth() - 1280) // 2
        y = (self.winfo_screenheight() - 720) // 2
        self.geometry(f"1280x720+{x}+{y}")
        self.minsize(1100, 600)
        self.configure(fg_color=BG)
        try:
            self.iconbitmap(resource_path("assets/icon.ico"))
        except Exception:
            pass

        # Keep the main window hidden until the launcher-style splash is ready.
        self.withdraw()
        self._splash_photo = None
        self._show_splash()

        self.stop_event = threading.Event()
        self.stronghold_worker = None
        self._image_refs = []
        self._build_shell()
        self.show_home()

        # Let Tk paint the splash first, then reveal the completed application.
        self.after(2000, self._finish_splash)

    def _show_splash(self):
        """Show a centered, animated startup screen using assets/splash.png."""
        self.splash = ctk.CTkToplevel(self)
        self.splash.withdraw()
        self.splash.overrideredirect(True)
        self.splash.configure(fg_color=BG)

        # Use the artwork's natural proportions, capped to a sensible desktop size.
        splash_w, splash_h = 900, 540
        try:
            with Image.open(resource_path("assets/splash.png")) as im:
                artwork = im.convert("RGBA")
            artwork.thumbnail((splash_w, 475), Image.Resampling.LANCZOS)
            image_size = artwork.size
            self._splash_photo = ctk.CTkImage(
                light_image=artwork,
                dark_image=artwork,
                size=image_size
            )
            splash_w = max(620, image_size[0])
            splash_h = image_size[1] + 88
        except Exception:
            # Keep a polished fallback if the splash asset is missing.
            image_size = None

        self.splash.geometry(f"{splash_w}x{splash_h}")
        self.splash.update_idletasks()
        # Center the splash over the main app rather than independently using
        # screen coordinates; this avoids DPI / multi-monitor offset differences.
        self.update_idletasks()
        x = (self.winfo_screenwidth() + self.winfo_width() - splash_w) // 2
        y = (self.winfo_screenheight() - splash_h) // 2
        self.splash.geometry(f"{splash_w}x{splash_h}+{x}+{y}")

        shell = ctk.CTkFrame(
            self.splash,
            fg_color="#111C23",
            corner_radius=0,
            border_width=1,
            border_color="#294039"
        )
        shell.pack(fill="both", expand=True)
        ctk.CTkLabel(
            shell,
            text="",
            image=self._splash_photo,
            fg_color="transparent"
        ).pack(fill="both", expand=True, padx=1, pady=(1, 0))

        loading = ctk.CTkFrame(shell, fg_color="#111C23", corner_radius=0)
        loading.pack(fill="x", padx=22, pady=(15, 25))
        loading.grid_columnconfigure(0, weight=1)

        ctk.CTkLabel(
            loading,
            text="Preparing your world ...",
            font=(self.text_font, 20),
            text_color="#B9C9C1"
        ).grid(row=0, column=0, pady=(0, 15))

        self._splash_progress = ctk.CTkProgressBar(
            loading,
            height=7,
            corner_radius=5,
            fg_color="#263A35",
            progress_color=GREEN,
            mode="indeterminate"
        )
        self._splash_progress.grid(row=1, column=0, sticky="ew")
        self._splash_progress.start()

        self.splash.deiconify()
        self.splash.lift()
        self.splash.attributes("-topmost", True)

    def _finish_splash(self):
        """Close the splash and reveal the fully constructed main window."""
        try:
            if hasattr(self, "_splash_progress"):
                self._splash_progress.stop()
            if hasattr(self, "splash") and self.splash.winfo_exists():
                self.splash.destroy()
        except Exception:
            pass

        self.deiconify()
        self.lift()
        self.focus_force()
        self.after(500, self.check_update)

    def font(self, family="text", size=13, weight="normal"):
        return (self.title_font if family == "title" else self.text_font, size, weight)

    def image(self, path, size):
        try:
            with Image.open(resource_path(path)) as im:
                source = im.convert("RGBA")
            photo = ctk.CTkImage(light_image=source, dark_image=source, size=size)
            self._image_refs.append(photo)
            return photo
        except Exception:
            return None

    def _build_shell(self):
        self.grid_columnconfigure(1, weight=1)
        self.grid_rowconfigure(0, weight=1)

        self.sidebar = ctk.CTkFrame(self, width=226, corner_radius=0, fg_color="#0B131A")
        self.sidebar.grid(row=0, column=0, sticky="nsew")
        self.sidebar.grid_propagate(False)

        logo = self.image("assets/logo.png", (42, 42))
        brand = ctk.CTkFrame(self.sidebar, fg_color="transparent")
        brand.pack(fill="x", padx=18, pady=(24, 3))
        if logo:
            ctk.CTkLabel(brand, text="", image=logo).pack(side="left", padx=(0, 9))
        ctk.CTkLabel(brand, text="WINDCRAFT", font=self.font("title", 23),
                     text_color=GREEN).pack(side="left")
        ctk.CTkLabel(self.sidebar, text="Best Minecraft Toolkit",
                     font=self.font("text", 16, "bold"), text_color=MUTED
                     ).pack(anchor="w", padx=21, pady=(5, 25))

        self.nav_buttons = {}
        nav_items = [
            ("Home", "⌂", self.show_home),
            ("Enchant Calculator", "📚", self.show_enchant),
            ("Stronghold Finder", "👁", self.show_stronghold),
            ("Image Guide", "🖼", self.show_guide),
            ("Cache Cleaner", "🧹", self.show_cache),
            # ("Maps And Packs", "📦", self.show_packs),
        ]
        for name, glyph, command in nav_items:
            button = ctk.CTkButton(
                self.sidebar, text=f"{glyph}   {name}", anchor="w",
                height=43, corner_radius=10, fg_color="transparent",
                hover_color=PANEL2, text_color=TEXT, font=self.font("title", 16),
                command=command,
            )
            button.pack(fill="x", padx=12, pady=3)
            self.nav_buttons[name] = button

        ctk.CTkFrame(self.sidebar, fg_color="#24343D", height=1).pack(
            fill="x", padx=18, pady=17)
        ctk.CTkButton(
            self.sidebar, text="Help center ↗", height=40,
            fg_color=PANEL2, hover_color="#304653", font=self.font("title", 16),
            command=lambda: webbrowser.open("https://windcraft.sa-sa.ir/docs")
        ).pack(side="bottom", fill="x", padx=14, pady=22)

        self.content = ctk.CTkFrame(self, fg_color=BG, corner_radius=0)
        self.content.grid(row=0, column=1, sticky="nsew")
        self.content.grid_columnconfigure(0, weight=1)
        self.content.grid_rowconfigure(1, weight=1)

    def page(self, title, subtitle, scroll=True):
        # Stop any active F9 capture when navigating away from a tool page.
        if hasattr(self, "stop_event"):
            self.stop_event.set()
        for widget in self.content.winfo_children():
            widget.destroy()
        self._image_refs.clear()
        head = ctk.CTkFrame(self.content, fg_color="transparent")
        head.grid(row=0, column=0, sticky="ew", padx=30, pady=(25, 13))
        ctk.CTkLabel(head, text=title, font=self.font("title", 26),
                     text_color=TEXT).pack(anchor="w")
        ctk.CTkLabel(head, text=subtitle, font=self.font("text", 17),
                     text_color=MUTED).pack(anchor="w", pady=(5, 0), padx=4)
        if scroll:
            body = ctk.CTkScrollableFrame(self.content, fg_color="transparent")
        else:
            body = ctk.CTkFrame(self.content, fg_color="transparent")
        body.grid(row=1, column=0, sticky="nsew", padx=22, pady=(0, 18))
        return body

    def set_active(self, name):
        for label, button in self.nav_buttons.items():
            active = label == name
            button.configure(
                fg_color="#183C30" if active else "transparent",
                text_color="#8DE0AA" if active else TEXT,
            )

    def card(self, parent, title, desc, button, command, image_path=None, accent=GREEN):
        frame = ctk.CTkFrame(parent, fg_color=PANEL, corner_radius=15,
                             border_width=1, border_color="#2A3C46")
        frame.grid_columnconfigure(0, weight=1)
        image = None
        if image_path:
            image = self.image(image_path, (140, 70) if "assets/packs/" in image_path else (70,70))
        top = ctk.CTkFrame(frame, fg_color="transparent")
        top.grid(row=0, column=0, sticky="ew", padx=17, pady=(16, 13))

        # Text container on the left
        text_frame = ctk.CTkFrame(top, fg_color="transparent")
        text_frame.pack(side="left", fill="both", expand=True)

        ctk.CTkLabel(text_frame, text=title, font=self.font("title", 20),
            text_color=TEXT, anchor="w").pack(side="top", fill="x", anchor="w", pady=(8, 5))

        ctk.CTkLabel(text_frame, text=desc, font=self.font("text", 14),
            text_color=MUTED, justify="left", anchor="w"
            ).pack(side="top", fill="x", anchor="w")

        ctk.CTkLabel(top, text="", image=image).pack(side="right", padx=(10, 0))
        ctk.CTkButton(frame, text=button, command=command, height=37,
                      fg_color=accent, hover_color=HOVERS[accent],
                      text_color="#07140C", font=self.font("title", 20)
                      ).grid(row=2, column=0, sticky="ew", padx=17, pady=(0, 16))
        return frame

    def show_home(self):
        self.set_active("Home")
        body = self.page("Your Minecraft assistant is here",
                         "Welcome back to WindCraft, a complete toolkit for Minecraft players.")
        hero = ctk.CTkFrame(body, fg_color="#183C30", corner_radius=18)
        hero.pack(fill="x", padx=7, pady=7)
        hero.grid_columnconfigure(0, weight=1)
        hero_image = self.image("assets/home/hero.png", (100, 100))
        left = ctk.CTkFrame(hero, fg_color="transparent")
        left.grid(row=0, column=0, sticky="ew", padx=22, pady=19)
        ctk.CTkLabel(left, text="READY TO PLAY?", font=self.font("text", 14, "bold"),
                     text_color="#9FE7B9").pack(anchor="w", pady=(0, 5))
        ctk.CTkLabel(left, text="Everything you need in one toolkit.",
                     font=self.font("title", 24), text_color="white",
                     justify="left").pack(anchor="w")
        ctk.CTkLabel(left, text=" Just select the tool you need for your Minecraft world.",
                     font=self.font("text", 14), text_color="#C5E8D3"
                     ).pack(anchor="w", pady=(8, 0))
        if hero_image:
            ctk.CTkLabel(hero, text="", image=hero_image).grid(
                row=0, column=1, padx=18, pady=12, sticky="e")

        grid = ctk.CTkFrame(body, fg_color="transparent")
        grid.pack(fill="x", padx=5, pady=10)
        grid.grid_columnconfigure((0, 1), weight=1)
        cards = [
            ("Enchant calculator", "Find the lowest cost merge order.",
             "OPEN CALCULATOR", self.show_enchant, "assets/home/enchant.png"),
            ("Stronghold finder", "Easily find stronghold location.",
             "OPEN FINDER", self.show_stronghold, "assets/home/stronghold.png"),
            ("Image guide", "Visual guide for every player.",
             "OPEN GUIDE", self.show_guide, "assets/home/guide.png"),
            ("Cache cleaner", "Free up Minecraft cache space.",
             "OPEN CLEANER", self.show_cache, "assets/home/cleaner.png"),
        ]
        for i, (title, desc, label, fn, art) in enumerate(cards):
            self.card(grid, title, desc, label, fn, art).grid(
                row=i // 2, column=i % 2, sticky="nsew", padx=6, pady=6)

    def show_enchant(self):
        self.set_active("Enchant Calculator")
        body = self.page("Enchantment calculator",
                         "Choose your gear and enchantments, then calculate the optimal merge order.",
                         scroll=False)
        enchant_calculator.show_window(body)

    def show_stronghold(self):
        self.set_active("Stronghold Finder")
        body = self.page("Stronghold finder",
                         "Triangulate a stronghold using two in-game F3+C direction readings.",
                         scroll=False)
        body.grid_columnconfigure(0, weight=1)
        panel = ctk.CTkFrame(body, fg_color=PANEL, corner_radius=16)
        panel.pack(fill="both", expand=True, padx=6, pady=5)
        panel.grid_columnconfigure(0, weight=1)
        panel.grid_columnconfigure(1, weight=0)
        panel.grid_rowconfigure(0, weight=1)

        # Keep the controls on the left and place the eye artwork at the
        # top-right directly on the main panel, without a separate frame.
        info = ctk.CTkFrame(panel, fg_color="transparent")
        info.grid(row=0, column=0, sticky="nsew", padx=(20, 10), pady=18)
        info.grid_columnconfigure(0, weight=1)
        ctk.CTkLabel(info, text="How to use calculator",
                     font=self.font("title", 20), text_color=BLUE
                     ).grid(row=0, column=0, pady=(2, 6))
        ctk.CTkLabel(info,
                     text="1. Press START button.\n"
                          "2. Use the guide page. \n"
                          "3. Get exact locations.",
                     font=self.font("text", 16), text_color=MUTED,
                     wraplength=520
                     ).grid(row=1, column=0, pady=5)
        status = ctk.CTkLabel(info, text="Press START to begin.",
                              font=self.font("text", 20, "bold"), text_color="#8DE0AA")
        status.grid(row=2, column=0, pady=(28, 8))
        results = ctk.CTkFrame(info, fg_color="#111B22", corner_radius=12)
        results.grid(row=3, column=0, sticky="ew", pady=8)
        results.grid_columnconfigure((0, 1), weight=1)

        ctk.CTkLabel(results, text="OVERWORLD", font=self.font("title", 18), text_color=TEXT
                    ).grid(row=0, column=0, padx=12, pady=(18,0), sticky="ew")
        ctk.CTkLabel(results, text="NETHER", font=self.font("title", 18), text_color=TEXT
                    ).grid(row=0, column=1, padx=12, pady=(18,0), sticky="ew")

        overworld = ctk.CTkLabel(results, text="Press Start",
                                 font=("Consolas", 18), text_color=TEXT)
        overworld.grid(row=1, column=0, padx=12, pady=(4,16), sticky="ew")
        nether = ctk.CTkLabel(results, text="Press Start",
                              font=("Consolas", 18), text_color=TEXT)
        nether.grid(row=1, column=1, padx=12, pady=(4,16), sticky="ew")
        actions = ctk.CTkFrame(info, fg_color="transparent")
        actions.grid(row=4, column=0, sticky="ew", pady=(10, 2))
        actions.grid_columnconfigure((0, 1), weight=1)

        art_label = ctk.CTkLabel(panel, text="", fg_color="transparent")
        art_label.grid(row=0, column=1, sticky="ne", padx=(8, 18), pady=(12, 0))
        try:
            from PIL import Image
            eye_source = Image.open(resource_path("assets/stronghold.png")).convert("RGBA")
            art_label._source_image = eye_source
            image_width = 400
            image_height = max(1, int(image_width * eye_source.height / eye_source.width))
            resized = eye_source.resize((image_width, image_height), Image.Resampling.LANCZOS)
            photo = ctk.CTkImage(
                light_image=resized, dark_image=resized,
                size=(image_width, image_height)
            )
            art_label.configure(image=photo)
            art_label._photo = photo
        except Exception:
            art_label.configure(text="Ender Eye", text_color=MUTED)

        def start():
            if self.stronghold_worker and self.stronghold_worker.is_alive():
                return
            self.stop_event = threading.Event()
            stop = self.stop_event
            status.configure(text="Press F9 twice in Minecraft")
            overworld.configure(text="Waiting for F9…")
            nether.configure(text="Waiting for F9…")
            def worker():
                try:
                    result = stronghold_calculator.findStronghold(stop)
                    if stop.is_set():
                        return
                    def finish():
                        if result:
                            x, z = result
                            overworld.configure(text=f"x= {x:,} | z= {z:,}")
                            nether.configure(text=f"x= {int(x / 8):,} | z= {int(z / 8):,}")
                            status.configure(text="Stronghold location calculated")
                        else:
                            status.configure(text="No result • try different angles")
                    self.after(0, finish)
                except Exception as exc:
                    message = str(exc)
                    self.after(0, lambda msg=message: status.configure(text=f"Finder error: {msg}"))
            self.stronghold_worker = threading.Thread(target=worker, daemon=True)
            self.stronghold_worker.start()

        def stop():
            self.stop_event.set()
            status.configure(text="Press START to begin.")
            overworld.configure(text="Press Start")
            nether.configure(text="Press Start")
        ctk.CTkButton(actions, text="START", height=42,
                      font=self.font("title", 16), command=start
                      ).grid(row=0, column=0, sticky="ew", padx=(0, 6))
        ctk.CTkButton(actions, text="STOP", height=42,
                      font=self.font("title", 16), command=stop,
                      fg_color=RED, hover_color=HOVERS[RED],
                      ).grid(row=0, column=1, sticky="ew", padx=(6, 0))

    def show_guide(self):
        self.set_active("Image Guide")
        body = self.page("Image guide",
                         "Minecraft visual guide for any level of playing.",
                         scroll=False)
        body.grid_rowconfigure(0, weight=1)
        body.grid_columnconfigure(0, weight=1)
        guide.build_page(body)

    def show_cache(self):
        self.set_active("Cache Cleaner")
        body = self.page("Cache cleaner",
                         "Choose a cleanup profile to clean Minecraft cache.")
        warning = ctk.CTkFrame(body, fg_color="#3A3020", corner_radius=10)
        warning.pack(fill="x", padx=8, pady=8)
        ctk.CTkLabel(warning,
                     text="Cleanup only runs after confirmation. Cache files may be recreated by their launchers.",
                     text_color="#F0D49A", font=self.font("text", 14),
                     wraplength=760, justify="left"
                     ).pack(anchor="w", padx=14, pady=12)
        self.card(body, "Light cleaner",
                  "Remove logs and cache folders that regenerate safely.",
                  "RUN LIGHT CLEAN", lambda: self.clean(
                      cache_cleaner.delete_no_redownload, "Light cleanup"),
                  "assets/cleaner/light.png").pack(fill="x", padx=8, pady=7)
        self.card(body, "Heavy cleaner",
                  "Also remove Minecraft server resource-pack cache data.",
                  "RUN HEAVY CLEAN", lambda: self.clean(
                      cache_cleaner.delete_all, "Heavy cleanup"),
                  "assets/cleaner/heavy.png", YELLOW).pack(fill="x", padx=8, pady=7)
        self.card(body, "Lunar cleaner",
                  "Remove Lunar Client game and texture cache folders.",
                  "RUN LUNAR CLEAN", lambda: self.clean(
                      cache_cleaner.delete_lunar, "Lunar cleanup"),
                  "assets/cleaner/lunar.png", BLUE).pack(fill="x", padx=8, pady=7)

    def clean(self, fn, label):
        if messagebox.askyesno(label,
                               "This will permanently delete matching cache folders. Continue?",
                               parent=self):
            deleted = fn()
            messagebox.showinfo(label, f"Removed {len(deleted)} path(s).", parent=self)

    def show_packs(self):
        self.set_active("Maps And Packs")
        body = self.page("Maps and Packs", "Community resources from WindCraft.")
        grid = ctk.CTkFrame(body, fg_color="transparent")
        grid.pack(fill="x")
        grid.grid_columnconfigure((0, 1), weight=1)
        packs = [
            ("Maps and Worlds", "Explore maps, worlds and\ncommunity resources online.",
                "DOWNLOAD ↗", "https://windcraft.sa-sa.ir", "assets/packs/card1.jpg"),
            ("Resource Packs", "Minecraft ResourcePacks for\nSurvival, Bedwars, and etc.",
                "DOWNLOAD ↗", "https://windcraft.sa-sa.ir", "assets/packs/card1.jpg"),
        ]
        for i, (title, desc, label, fn, art) in enumerate(packs):
            self.card(grid, title, desc, label, lambda: webbrowser.open(fn), art).grid(
                row=i // 2, column=i % 2, sticky="nsew", padx=6, pady=6)

    def check_update(self):
        try:
            response = requests.get(
                "https://windcraft.serein.ir/version.php",
                headers={"Request_Secret": "GCCk=91'G6q%(Fu1Acki"},
                timeout=5,
            )
            response.raise_for_status()
            if response.text.strip() != "2.0.0":
                messagebox.showinfo(
                    "Update available",
                    f"Version {response.text.strip()} is available.",
                    parent=self,
                )
        except Exception:
            pass


if __name__ == "__main__":
    ctk.set_appearance_mode("dark")
    ctk.set_default_color_theme("green")
    app = WindCraft()
    app.mainloop()
