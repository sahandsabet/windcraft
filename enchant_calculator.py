import threading
import tkinter as tk
from tkinter import messagebox
from PIL import Image, ImageTk, ImageDraw, ImageFont
from itertools import combinations
import data
from tkinter import ttk
import os
import sys

MAXIMUM_MERGE_LEVELS = 39

class Item:
    def __init__(self, name, value=0, ids=None):
        self.i = name
        self.e = list(ids) if ids else []
        self.c = {'I': name, 'l': 0, 'w': 0, 'name': name} if name != "book" else {}
        self.w = 0
        self.l = value
        self.x = 0
        self.base = name != "book"
        self.forbidden_right = False

class Merge:
    def __init__(self, left, right):
        if right.forbidden_right:
            raise Exception("Tool with enchantments cannot be on right")
        merge_cost = right.l + 2 ** left.w - 1 + 2 ** right.w - 1
        if merge_cost > MAXIMUM_MERGE_LEVELS:
            raise Exception("Too expensive!")
        self.i = f"({left.i} + {right.i})"
        self.e = left.e + right.e
        self.w = max(left.w, right.w) + 1
        self.l = left.l + right.l
        self.x = left.x + right.x + experience(merge_cost)
        self.base = left.base or right.base
        self.forbidden_right = left.base or left.forbidden_right
        self.c = {
            'L': left.c,
            'R': right.c,
            'l': merge_cost,
            'w': self.w,
            'name': self.get_combined_name(left, right)
        }

    def get_combined_name(self, l, r):
        def get_names(comp):
            if 'I' in comp:
                return [comp['I']]
            names = []
            if 'L' in comp:
                names += get_names(comp['L'])
            if 'R' in comp:
                names += get_names(comp['R'])
            return names
        all_names = get_names(l.c) + get_names(r.c)
        return ', '.join(sorted(set(n.replace('_', ' ').title() for n in all_names)))

def experience(level):
    if level <= 16: return level ** 2 + 6 * level
    if level <= 31: return 2.5 * level ** 2 - 40.5 * level + 360
    return 4.5 * level ** 2 - 162.5 * level + 2220

def get_instructions(comb):
    instructions = []
    if 'L' in comb and 'R' in comb:
        instructions.extend(get_instructions(comb['L']))
        instructions.extend(get_instructions(comb['R']))
        merge_cost = comb['l']
        xp_cost = experience(merge_cost)
        instructions.append((comb['L'], comb['R'], merge_cost, xp_cost, comb['name']))
    return instructions

def all_merge_orders(items):
    if len(items) == 1:
        yield items[0]
        return
    for i in range(1, len(items)):
        temp_best = 1000000
        flag = True
        if flag:
            for left_items in combinations(items, i):
                right_items = [x for x in items if x not in left_items]
                for l in all_merge_orders(list(left_items)):
                    r_list = list(all_merge_orders(right_items))
                    r = r_list[-1]
                    try:
                        merged = Merge(l, r)
                        if merged.x < temp_best:
                            temp_best = merged.x
                            yield merged
                        else:
                            flag = False
                    except:
                        continue
                    
class MinecraftButton(tk.Label):
    def __init__(self, master, text, color,command=None, **kwargs):
        self.width = 190
        self.height = 55
        self.text = text
        self.color = int(color)
        self.color_ = int(color)
        self.command = command
        self.enabled = True

        self.bg_color = ["#008c45","#de0a26","#5e5e5e"]
        self.bg_hover = ["#0f7340","#b80b22"]
        self.text_color = "#FFFFFF"
        self.edge_light = ["#0dba62","#ff1f3c","#828282"]    # Top-left highlight
        self.edge_dark = ["#013d01","#4f0711","#454545"]     # Bottom-right shadow
        self.disabled_color = ["#636363","#828282","#4a4a4a"]
        self.border_color = "#000000"

        self.font_path = resource_path("assets/mctitle.ttf")
        try:
            self.font = ImageFont.truetype(self.font_path, 20)
        except:
            self.font = ImageFont.load_default()

        img_normal = self.render_button(self.color,False)
        img_hover = self.render_button(self.color,True)


        self.tk_image_normal = ImageTk.PhotoImage(img_normal)
        self.tk_image_hover = ImageTk.PhotoImage(img_hover)

        self.tk_image = self.tk_image_normal
        super().__init__(master, image=self.tk_image, bg="#111111", bd=0, **kwargs)


        self.bind("<Enter>", self.on_enter)
        self.bind("<Leave>", self.on_leave)
        self.bind("<ButtonPress-1>", self.on_press)
        self.bind("<ButtonRelease-1>", self.on_release)

    def render_button(self, color_index, hover):
        btn_bg = self.bg_hover[color_index] if hover else self.bg_color[color_index]
        img = Image.new("RGB", (self.width, self.height), btn_bg)
        draw = ImageDraw.Draw(img)

        # Outer border
        draw.rectangle([0, 0, self.width - 1, self.height - 1], fill=btn_bg, outline=self.border_color, width=2)

        # Simulated 3D bevel:
        # Top and Left highlight
        draw.line([(3, 3), (self.width - 4, 3)], fill=self.edge_light[color_index], width=2)
        draw.line([(3, 3), (3, self.height - 4)], fill=self.edge_light[color_index], width=2)

        # Bottom and Right shadow
        draw.line([(3, self.height - 4), (self.width - 4, self.height - 4)], fill=self.edge_dark[color_index], width=3)
        draw.line([(self.width - 4, 3), (self.width - 4, self.height - 4)], fill=self.edge_dark[color_index], width=3)

        # Text
        bbox = draw.textbbox((0, 0), self.text, font=self.font)
        text_width = bbox[2] - bbox[0]
        text_height = bbox[3] - bbox[1]
        text_x = (self.width - text_width) // 2
        text_y = (self.height - text_height) // 2
        draw.text((text_x, text_y), self.text, font=self.font, fill=self.text_color)

        return img

    def on_enter(self, event):
        if not self.enabled:
            return
        self.tk_image = self.tk_image_hover
        self.configure(image=self.tk_image)

    def on_leave(self, event):
        if not self.enabled:
            self.tk_image = self.tk_image_disabled
        else:
            self.tk_image = self.tk_image_normal
        self.configure(image=self.tk_image)


    def on_press(self, event):
        if not self.enabled:
            return
        self.place_configure(y=self.winfo_y() + 2)

    def on_release(self, event):
        if not self.enabled:
            return
        self.place_configure(y=self.winfo_y() - 2)
        if self.command:
            self.command()

    def disable(self):
        self.enabled = False
        img_disabled = self.render_button(2,False)
        self.tk_image_disabled = ImageTk.PhotoImage(img_disabled)
        self.tk_image = self.tk_image_disabled
        self.configure(image=self.tk_image)

    def enable(self):
        self.enabled = True
        img_normal = self.render_button(self.color,False)
        self.tk_image_normal = ImageTk.PhotoImage(img_normal)
        self.tk_image = self.tk_image_normal
        self.configure(image=self.tk_image)

class EnchantmentCalculator:
    def __init__(self, root):
        self.root = root
        self.root.title("Enchant Calculator")
        self.root.iconbitmap(resource_path("assets/icon.ico"))
        self.root.geometry("1200x700")
        self.center_window(1200,700)
        self.root.resizable(False, False)

        bg_image = Image.open(resource_path("assets/enchant_order.jpg"))
        self.bg_photo = ImageTk.PhotoImage(bg_image)
        self.bg_label = tk.Label(self.root, image=self.bg_photo)
        self.bg_label.place(x=0, y=0, relwidth=1, relheight=1)

        self.data = data.full_data
        self.selected_item = tk.StringVar()
        self.allow_incompatible = tk.BooleanVar()
        self.allow_many = tk.BooleanVar()
        self.selected_enchants = {}

        self.create_widgets()

    def create_widgets(self):
        raw_items = self.data["items"]
        formatted_items = ["▼ SELECT ITEM"] + [i.replace("_", " ").title() for i in raw_items]
        self.item_map = dict(zip(formatted_items[1:], raw_items))  # maps display -> raw ID

        # Set up item selector
        self.selected_item.set(formatted_items[0])
        self.item_menu = tk.OptionMenu(self.root, self.selected_item, *formatted_items[1:], command=self.on_item_select)
        self.item_menu.place(x=43, y=25)

        # Style the dropdown
        self.item_menu.config(
            bg="#dbdbdb",
            fg="black",
            font=("Segoe UI", 14, "bold"),
            highlightthickness=0,
            bd=0,
            relief="flat",
            indicatoron=False,
            activebackground="#adadad",
            activeforeground="black"
        )
        self.item_menu["menu"].config(
            bg="#1e1e1e",
            fg="white",
            font=("Segoe UI", 11, "bold"),
            activebackground="#363636",
            activeforeground="white"
        )

        tk.Checkbutton(self.root, text="Allow Incompatible", variable=self.allow_incompatible, activebackground="#363636",
                       activeforeground="white", fg="white", bg="#1e1e1e", font=("Segoe UI", 11, "bold"), selectcolor="#363636").place(x=30, y=80)
        tk.Checkbutton(self.root, text="Allow >10 Enchantments", variable=self.allow_many, activebackground="#363636",
                       activeforeground="white", fg="white", bg="#1e1e1e", font=("Segoe UI", 11, "bold"), selectcolor="#363636").place(x=204, y=80)

        self.enchant_frame = tk.Frame(self.root, bg="#1e1e1e")
        self.enchant_frame.place(x=30, y=140, width=390, height=450)

        self.enchant_canvas = tk.Canvas(self.enchant_frame, bg="#1e1e1e", highlightthickness=0)
        self.scrollbar = tk.Scrollbar(self.enchant_frame, orient="vertical", command=self.enchant_canvas.yview)
        self.inner_frame = tk.Frame(self.enchant_canvas, bg="#1e1e1e")

        self.inner_frame.bind("<Configure>", self.update_scrollregion)
        self.enchant_canvas.create_window((0, 0), window=self.inner_frame, anchor="nw")
        self.enchant_canvas.configure(yscrollcommand=self.scrollbar.set)

        self.enchant_canvas.pack(side="left", fill="both", expand=True)

        self.enchant_canvas.bind_all("<MouseWheel>", self.on_mousewheel)

        self.results = tk.Text(self.root, width=85, height=29, bg="#1e1e1e", fg="white", font=("Consolas", 11), bd=0)
        self.results.place(x=460, y=140)
        self.results.config(state=tk.DISABLED)

        self.calc_btn = MinecraftButton(self.root, text="CALCULATE", color=0, command=self.calculate)
        self.calc_btn.place(x=230, y=610)

        self.reset_btn = MinecraftButton(self.root, text="RESET", color = 1, command=self.reset)
        self.reset_btn.place(x=30, y=610)

        self.progresslable = tk.Label(self.root, fg="white", bg="#1e1e1e", font=("Consolas", 14),text="No Calculation Progress")
        self.progresslable.place(x=690,y=600)

        self.progressbar = ttk.Progressbar(self.root,orient=tk.HORIZONTAL, length=675)
        self.progressbar.place(x=464, y=637)

    def update_scrollregion(self, event):
        canvas_height = self.enchant_canvas.winfo_height()
        content_height = self.inner_frame.winfo_height()
        self.enchant_canvas.configure(scrollregion=self.enchant_canvas.bbox("all"))
        if content_height <= canvas_height:
            self.enchant_canvas.unbind_all("<MouseWheel>")
        else:
            self.enchant_canvas.bind_all("<MouseWheel>", self.on_mousewheel)

    def on_mousewheel(self, event):
        self.enchant_canvas.yview_scroll(int(-1 * (event.delta / 120)), "units")

    def on_item_select(self, display_name):
        item_id = self.item_map.get(display_name, "")
        if item_id:
            self.update_enchants_list(item_id)

    def update_enchants_list(self, item=None):
        for widget in self.inner_frame.winfo_children():
            widget.destroy()
        self.selected_enchants.clear()

        if item is None:
            item = self.item_map.get(self.selected_item.get(), "")
        if not item:
            return

        row = 0
        for eid, details in self.data["enchants"].items():
            if item in details["items"] or item == "book":
                label = tk.Label(self.inner_frame, text=eid.replace("_", " ").title() + ":", fg="white", bg="#1e1e1e", font=("Segoe UI", 11, "bold"))
                label.grid(row=row, column=0, sticky="w", pady=1)
                for lvl in range(1, details["levelMax"] + 1):
                    b = tk.Label(self.inner_frame, text=str(lvl), width=3, relief="ridge", bd=2, bg="#444", fg="white", font=("Segoe UI", 11, "bold"))
                    b.grid(row=row, column=lvl, padx=1)
                    b.bind("<Button-1>", lambda e, ench=eid, lv=lvl: self.toggle_enchant(ench, lv))
                    self.selected_enchants[(eid, lvl)] = {"button": b, "active": False}
                row += 1

    def toggle_enchant(self, enchant_id, level):
        key = (enchant_id, level)
        current = self.selected_enchants[key]
        if not current["active"]:
            for k in self.selected_enchants:
                if k[0] == enchant_id and self.selected_enchants[k]["active"]:
                    self.selected_enchants[k]["active"] = False
                    self.selected_enchants[k]["button"].configure(bg="#444")
            if not self.allow_many.get() and sum(v["active"] for v in self.selected_enchants.values()) >= 10:
                messagebox.showwarning("Limit Exceeded", "Max 10 enchantments allowed!")
                return
            if not self.allow_incompatible.get():
                self.disable_incompatible(enchant_id)
        current["active"] = not current["active"]
        current["button"].configure(bg="#228B22" if current["active"] else "#444")

    def disable_incompatible(self, enchant_id):
        incompatible = self.data["enchants"][enchant_id]["incompatible"]
        for key in self.selected_enchants:
            if key[0] in incompatible and self.selected_enchants[key]["active"]:
                self.selected_enchants[key]["active"] = False
                self.selected_enchants[key]["button"].configure(bg="#444")

    def reset(self):
        self.selected_item.set("▼ SELECT ITEM")
        self.results.config(state=tk.NORMAL)
        self.results.delete(1.0, tk.END)
        self.results.config(state=tk.DISABLED)
        self.progressbar["value"] = 0
        self.progresslable.config(text="No Calculation Progress")
        self.allow_incompatible.set(False)
        self.allow_many.set(False)
        for key in self.selected_enchants:
            self.selected_enchants[key]["active"] = False
            self.selected_enchants[key]["button"].configure(bg="#444")
        self.update_enchants_list()
        self.enchant_canvas.yview_moveto(0)

    def calculate(self):
        thread = threading.Thread(target=self.run_calculation)
        thread.start()

    def run_calculation(self):
        try:
            item_name = self.selected_item.get()
            if item_name.startswith("--"):
                self.show_warning("Error", "Please select a valid item first.")
                return

            selected = [{"enchant": e, "level": l} for (e, l), v in self.selected_enchants.items() if v["active"]]
            if not selected:
                self.show_warning("Error", "Select at least one enchantment!")
                return
            
            self.calc_btn.disable()
            self.reset_btn.disable()
            self.progressbar["value"] = 0
            self.progresslable.config(text="Calculation Has Started")
            self.results.config(state=tk.NORMAL)
            self.results.delete(1.0, tk.END)
            self.results.insert(tk.END, "Calculation progress for more than six books might take time. Please be patient ...")
            self.results.config(state=tk.DISABLED)
            id_map = {name: i for i, name in enumerate(self.data['enchants'])}
            books = []
            for e in selected:
                weight = self.data['enchants'][e['enchant']]['weight']
                val = e['level'] * weight
                eid = id_map[e['enchant']]
                book = Item("book", val, [eid])
                book.c = {'I': e['enchant'], 'l': val, 'w': 0, 'name': e['enchant']}
                books.append(book)

            base_item = Item(self.item_map[item_name])
            best = None
            prog_stp = 94.99/len(books)
            prog_status = 0
            self.progressbar.step(5)
            for first in books:
                try:
                    tool = Merge(base_item, first)
                    tool.forbidden_right = True
                    remaining = [b for b in books if b != first]
                    for merged in all_merge_orders([tool] + remaining):
                        if not best or merged.x < best.x:
                            best = merged
                except:
                    pass

                self.progressbar.step(prog_stp)
                prog_status += 1
                self.progresslable.config(text=f"{prog_status} Books Have Calculated")


            if best is None:
                raise Exception("No valid merge sequence found.")

            steps = get_instructions(best.c)
            result = {
                'total_levels': sum(s[2] for s in steps),
                'total_xp': sum(s[3] for s in steps),
                'steps': [self.format_step(s) for s in steps]
            }

            self.root.after(0, self.display_results, result)

        except Exception as e:
            self.root.after(0, lambda: messagebox.showerror("Calculation Error", str(e)))
        finally:
            self.calc_btn.enable()
            self.reset_btn.enable()
    
    def show_warning(self, title, msg):
        self.root.after(0, lambda: messagebox.showwarning(title, msg))
        self.root.after(0, lambda: self.calc_btn.config(state="normal"))
        self.root.after(0, lambda: self.reset_btn.config(state="normal"))


    def format_step(self, step):
        def fmt(comp):
            if 'I' in comp:
                return comp['I'].replace('_', ' ').title()
            if 'name' in comp:
                return comp['name']
            return 'Book'
        item_name = self.selected_item.get()
        left = fmt(step[0])
        right = fmt(step[1])
        return f"({left}) + ({right}) => {step[2]} Levels / {step[3]} XP"

    def get_tool_image(self, tool_name, size=(32, 32)):
        try:
            filename = tool_name.lower().replace(" ", "_") + ".gif"
            filename = filename.replace('(','')
            filename = filename.replace(')','')
            img = Image.open(resource_path(f"assets/enchant/{filename}"))
            img = img.resize(size, Image.Resampling.LANCZOS)
            return ImageTk.PhotoImage(img)
        except:
            img = Image.new("RGBA", size, (0, 0, 0, 0))
            return ImageTk.PhotoImage(img)
    
    def display_results(self, result):
        self.results.config(state=tk.NORMAL)
        self.results.delete(1.0, tk.END)
        self.results.insert(tk.END, "Optimal Enchantment Order:\n\n")
        self.results.insert(tk.END, f"Total Levels Needed: {result['total_levels']}\n")
        self.results.insert(tk.END, f"Total XP Needed: {result['total_xp']}\n\n")
        self.results.insert(tk.END, "Step-by-Step Instructions:\n")
        item_name = self.selected_item.get()
        for step in result['steps']:
            results_frame = tk.Frame(self.results, bg="#1e1e1e")
            self.results.window_create(tk.END, window=results_frame)
            step_frame = tk.Frame(results_frame, bg="#1e1e1e")
            step_frame.pack(anchor="w", pady=2)
            left,right = step.split(' + ')
            if item_name in left:
                left_img = self.get_tool_image(item_name)
                left = left.replace('(','')
                left = left.replace(')','')
                try:
                    left = left.replace(', '+item_name,'')
                except:
                    left = left.replace(item_name+', ','')
                step = f"{right}"
            else: 
                left_img = self.get_tool_image("book")
            right_img = self.get_tool_image("book")
            left_label = tk.Label(step_frame, image=left_img, bg="#1e1e1e")
            left_label.image = left_img
            left_label.pack(side="left")
            tk.Label(step_frame, text=" + ", fg="white", bg="#1e1e1e").pack(side="left")
            right_label = tk.Label(step_frame, image=right_img, bg="#1e1e1e")
            right_label.image = right_img
            right_label.pack(side="left")
            self.results.insert(tk.END, f" {step}\n")
        self.results.config(state=tk.DISABLED)

    def center_window(self, width, height):
        screen_width = self.root.winfo_screenwidth()
        screen_height = self.root.winfo_screenheight()
        x = (screen_width - width) // 2
        y = (screen_height - height) // 2
        self.root.geometry(f"{width}x{height}+{x}+{y-30}")

def show_window():
    top = tk.Toplevel()
    app = EnchantmentCalculator(top)
    top.grab_set()
    top.focus_force()
    top.lift()
    top.attributes("-topmost", True)
    top.after_idle(top.attributes, '-topmost', False)

def resource_path(relative_path):
        try:
            base_path = sys._MEIPASS
        except Exception:
            base_path = os.path.abspath(".")

        return os.path.join(base_path, relative_path)

if __name__ == "__main__":
    show_window()
