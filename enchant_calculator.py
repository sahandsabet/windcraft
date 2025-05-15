
import tkinter as tk
from tkinter import messagebox
from PIL import Image, ImageTk, ImageDraw, ImageFont
from itertools import combinations
import data
from tkinter import font as tkfont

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
        self.command = command

        self.bg_color = ["#008c45","#de0a26"]
        self.bg_hover = ["#0f7340","#b80b22"]
        self.text_color = "#FFFFFF"
        self.edge_light = ["#0dba62","#ff1f3c"]    # Top-left highlight
        self.edge_dark = ["#013d01","#4f0711"]     # Bottom-right shadow
        self.border_color = "#000000"

        self.font_path = "assets/mctitle.ttf"
        try:
            self.font = ImageFont.truetype(self.font_path, 20)
        except:
            self.font = ImageFont.load_default()

        img_normal = self.render_button(self.bg_color[self.color])
        img_hover = self.render_button(self.bg_hover[self.color])

        self.tk_image_normal = ImageTk.PhotoImage(img_normal)
        self.tk_image_hover = ImageTk.PhotoImage(img_hover)

        self.tk_image = self.tk_image_normal
        super().__init__(master, image=self.tk_image, bg="#111111", bd=0, **kwargs)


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
        draw.line([(3, 3), (self.width - 4, 3)], fill=self.edge_light[self.color], width=2)
        draw.line([(3, 3), (3, self.height - 4)], fill=self.edge_light[self.color], width=2)

        # Bottom and Right shadow
        draw.line([(3, self.height - 4), (self.width - 4, self.height - 4)], fill=self.edge_dark[self.color], width=3)
        draw.line([(self.width - 4, 3), (self.width - 4, self.height - 4)], fill=self.edge_dark[self.color], width=3)

        # Text
        bbox = draw.textbbox((0, 0), self.text, font=self.font)
        text_width = bbox[2] - bbox[0]
        text_height = bbox[3] - bbox[1]
        text_x = (self.width - text_width) // 2
        text_y = (self.height - text_height) // 2
        draw.text((text_x, text_y), self.text, font=self.font, fill=self.text_color)

        return img

    def on_enter(self, event):
        self.tk_image = self.tk_image_hover
        self.configure(image=self.tk_image)

    def on_leave(self, event):
        self.tk_image = self.tk_image_normal
        self.configure(image=self.tk_image)

    def on_press(self, event):
        self.place_configure(y=self.winfo_y() + 2)

    def on_release(self, event):
        self.place_configure(y=self.winfo_y() - 2)
        if self.command:
            self.command()

class EnchantmentCalculator:
    def __init__(self, root):
        self.root = root
        self.root.title("Enchant Calculator")
        self.root.iconbitmap("assets/icon.ico")
        self.root.geometry("1200x700")
        self.root.resizable(False, False)

        bg_image = Image.open("assets/enchant_order.jpg")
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
        formatted_items = ["SELECT ITEM ▼"] + [i.replace("_", " ").title() for i in raw_items]
        self.item_map = dict(zip(formatted_items[1:], raw_items))  # maps display -> raw ID

        # Set up item selector
        self.selected_item.set(formatted_items[0])
        self.item_menu = tk.OptionMenu(self.root, self.selected_item, *formatted_items[1:], command=self.on_item_select)
        self.item_menu.place(x=30, y=20)

        # Style the dropdown
        self.item_menu.config(
            bg="#1e1e1e",
            fg="white",
            font=("Segoe UI", 15, "bold"),
            highlightthickness=0,
            bd=1,
            indicatoron=False,
            activebackground="#363636",
            activeforeground="white"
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
        self.enchant_frame.place(x=30, y=140, width=390, height=460)

        self.enchant_canvas = tk.Canvas(self.enchant_frame, bg="#1e1e1e", highlightthickness=0)
        self.scrollbar = tk.Scrollbar(self.enchant_frame, orient="vertical", command=self.enchant_canvas.yview)
        self.inner_frame = tk.Frame(self.enchant_canvas, bg="#1e1e1e")

        self.inner_frame.bind("<Configure>", self.update_scrollregion)
        self.enchant_canvas.create_window((0, 0), window=self.inner_frame, anchor="nw")
        self.enchant_canvas.configure(yscrollcommand=self.scrollbar.set)

        self.enchant_canvas.pack(side="left", fill="both", expand=True)

        self.enchant_canvas.bind_all("<MouseWheel>", self.on_mousewheel)

        self.results = tk.Text(self.root, width=85, height=29, bg="#1e1e1e", fg="white", font=("Consolas", 11))
        self.results.place(x=460, y=140)

        self.calc_btn = MinecraftButton(self.root, text="CALCULATE", color=0, command=self.calculate)
        self.calc_btn.place(x=230, y=610)

        self.reset_btn = MinecraftButton(self.root, text="RESET", color = 1, command=self.reset)
        self.reset_btn.place(x=30, y=610)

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
                label = tk.Label(self.inner_frame, text=eid.replace("_", " ").title() + ":", fg="white", bg="#111111", font=("Segoe UI", 11, "bold"))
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
        self.selected_item.set("SELECT ITEM ▼")
        self.results.delete(1.0, tk.END)
        self.allow_incompatible.set(False)
        self.allow_many.set(False)
        for key in self.selected_enchants:
            self.selected_enchants[key]["active"] = False
            self.selected_enchants[key]["button"].configure(bg="#444")
        self.update_enchants_list()
        self.enchant_canvas.yview_moveto(0)

    def calculate(self):
        item_name = self.selected_item.get()
        if item_name.startswith("--"):
            messagebox.showwarning("Error", "Please select a valid item first.")
            return

        selected = [{"enchant": e, "level": l} for (e, l), v in self.selected_enchants.items() if v["active"]]
        if not selected:
            messagebox.showwarning("Error", "Select at least one enchantment!")
            return
        try:
            id_map = {name: i for i, name in enumerate(self.data['enchants'])}
            books = []
            for e in selected:
                weight = self.data['enchants'][e['enchant']]['weight']
                val = e['level'] * weight
                eid = id_map[e['enchant']]
                book = Item("book", val, [eid])
                book.c = {'I': e['enchant'], 'l': val, 'w': 0, 'name': e['enchant']}
                books.append(book)
            base_item = Item(item_name)
            best = None
            for first in books:
                try:
                    tool = Merge(base_item, first)
                    tool.forbidden_right = True
                    remaining = [b for b in books if b != first]
                    for merged in all_merge_orders([tool] + remaining):
                        if not best or merged.x < best.x:
                            best = merged
                except:
                    continue
            steps = get_instructions(best.c)
            result = {
                'total_levels': sum(s[2] for s in steps),
                'total_xp': sum(s[3] for s in steps),
                'steps': [self.format_step(s) for s in steps]}
            self.display_results(result)
        except Exception as e:
            messagebox.showerror("Calculation Error", str(e))

    def format_step(self, step):
        def fmt(comp):
            if 'I' in comp:
                return comp['I'].replace('_', ' ').title()
            if 'name' in comp:
                return comp['name']
            return 'Book'
        left = fmt(step[0])
        right = fmt(step[1])
        return f"Combine {left} with {right} ({step[2]} levels, {step[3]} XP)"

    def display_results(self, result):
        self.results.delete(1.0, tk.END)
        self.results.insert(tk.END, "Optimal Enchantment Order:\n\n")
        self.results.insert(tk.END, f"Total Levels Needed: {result['total_levels']}\n")
        self.results.insert(tk.END, f"Total XP Needed: {result['total_xp']}\n\n")
        self.results.insert(tk.END, "Step-by-Step Instructions:\n")
        for step in result['steps']:
            self.results.insert(tk.END, f"• {step}\n")

def show_window():
    top = tk.Toplevel()
    app = EnchantmentCalculator(top)
    top.grab_set()
    top.focus_force()
    top.lift()
    top.attributes("-topmost", True)
    top.after_idle(top.attributes, '-topmost', False)

if __name__ == "__main__":
    show_window()
