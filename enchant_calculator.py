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

import customtkinter as ctk
from tkinter import messagebox
from itertools import combinations
import threading, os, sys
import data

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

class EnchantmentCalculator:
    def __init__(self, root):
        # `root` is the main window's page container; this tool is embedded, never a Toplevel.
        self.root=root
        self.data=data.full_data; self.selected_enchants={}; self.item_map={}
        self.selected_item=ctk.StringVar(value="Select an item")
        self.allow_incompatible=ctk.BooleanVar(value=False); self.allow_many=ctk.BooleanVar(value=False)
        self._build()

    def _build(self):
        controls=ctk.CTkFrame(self.root,fg_color="transparent");controls.pack(fill="x",padx=8,pady=10)
        items=self.data["items"]; self.item_map={i.replace("_"," ").title():i for i in items}
        self.item_menu=ctk.CTkOptionMenu(controls,values=list(self.item_map),variable=self.selected_item,font=(minecraft_font("assets/mctext.ttf"),14,"bold"),
                                         dropdown_font=(minecraft_font("assets/mctext.ttf"),14,"bold"),command=self.on_item_select,width=230,height=38)
        self.item_menu.pack(side="left",padx=(0,10))
        self.item_preview=ctk.CTkLabel(controls,text="",width=42,height=42)
        self.item_preview.pack(side="left",padx=(0,12))
        self._item_preview_image=None
        ctk.CTkCheckBox(controls,text="Allow incompatible",variable=self.allow_incompatible,font=(minecraft_font("assets/mctext.ttf"),14)).pack(side="left",padx=10)
        ctk.CTkCheckBox(controls,text="Allow more than 10",variable=self.allow_many,font=(minecraft_font("assets/mctext.ttf"),14)).pack(side="left",padx=10)
        body=ctk.CTkFrame(self.root,fg_color="transparent");body.pack(fill="both",expand=True,padx=8,pady=(0,10))
        body.grid_columnconfigure(0,weight=1);body.grid_columnconfigure(1,weight=2);body.grid_rowconfigure(0,weight=1)
        self.left=ctk.CTkFrame(body,fg_color="#192630",corner_radius=14);self.left.grid(row=0,column=0,sticky="nsew",padx=(0,8))
        ctk.CTkLabel(self.left,text="AVAILABLE ENCHANTMENTS",font=(minecraft_font("assets/mctitle.ttf"),15),text_color="#9DB0B8").pack(anchor="w",padx=16,pady=14)
        self.enchant_frame=ctk.CTkScrollableFrame(self.left,fg_color="transparent");self.enchant_frame.pack(fill="both",expand=True,padx=10,pady=(0,10))
        right=ctk.CTkFrame(body,fg_color="#192630",corner_radius=14);right.grid(row=0,column=1,sticky="nsew",padx=(8,0))
        ctk.CTkLabel(right,text="OPTIMAL MERGE PLAN",font=(minecraft_font("assets/mctitle.ttf"),15),text_color="#9DB0B8").pack(anchor="w",padx=18,pady=14)
        self.summary = ctk.CTkLabel(right, text="Select enchantments, then calculate to see your optimal anvil sequence.",
                                    font=("Consolas", 11), text_color="#EAF1ED", justify="left", anchor="w")
        self.summary.pack(fill="x", padx=16, pady=(0, 8))
        self.results = ctk.CTkScrollableFrame(right, fg_color="#111B22", corner_radius=10)
        self.results.pack(fill="both", expand=True, padx=14, pady=(0, 12))
        self.progress=ctk.CTkProgressBar(right);self.progress.pack(fill="x",padx=15,pady=6);self.progress.set(0)
        self.progress_label=ctk.CTkLabel(right,text="No calculation yet",text_color="#9DB0B8");self.progress_label.pack(anchor="w",padx=16,pady=(0,12))
        foot=ctk.CTkFrame(self.root,fg_color="transparent");foot.pack(fill="x",padx=8,pady=(0,8))
        self.reset_btn=ctk.CTkButton(foot,text="RESET",command=self.reset,fg_color="#844444",hover_color="#723939",height=42,font=(minecraft_font("assets/mctitle.ttf"),18))
        self.reset_btn.pack(side="left")
        self.calc_btn=ctk.CTkButton(foot,text="CALCULATE",command=self.calculate,height=42,font=(minecraft_font("assets/mctitle.ttf"),18));self.calc_btn.pack(side="right")

    def on_item_select(self,name):
        item_id=self.item_map.get(name)
        self.update_enchants_list(item_id)
        try:
            image_path=resource_path(f"assets/enchant/{item_id}.gif")
            with Image.open(image_path) as source:
                image=source.convert("RGBA").resize((38,38),Image.Resampling.LANCZOS)
            self._item_preview_image=ctk.CTkImage(light_image=image,dark_image=image,size=(38,38))
            self.item_preview.configure(image=self._item_preview_image,text="")
        except Exception:
            self._item_preview_image=None
            self.item_preview.configure(image=None,text="")

    def update_enchants_list(self,item=None):
        for w in self.enchant_frame.winfo_children():w.destroy()
        self.selected_enchants.clear()
        item=item or self.item_map.get(self.selected_item.get())
        if not item:return
        for eid,details in self.data["enchants"].items():
            if item in details["items"] or item=="book":
                row=ctk.CTkFrame(self.enchant_frame,fg_color="#223440",corner_radius=8);row.pack(fill="x",pady=3)
                ctk.CTkLabel(row,text=eid.replace("_"," ").title(),font=(minecraft_font("assets/mctext.ttf"),11,"bold"),anchor="w").pack(side="left",padx=9,fill="x",expand=True)
                for lvl in range(1,details["levelMax"]+1):
                    btn=ctk.CTkButton(row,text=str(lvl),width=20,height=28,fg_color="#465761",hover_color="#39B86B",command=lambda e=eid,l=lvl:self.toggle_enchant(e,l))
                    btn.pack(side="left",padx=2,pady=5)
                    self.selected_enchants[(eid,lvl)]={"button":btn,"active":False}
    def toggle_enchant(self,eid,level):
        cur=self.selected_enchants[(eid,level)]
        if not cur["active"]:
            for key,val in self.selected_enchants.items():
                if key[0]==eid and val["active"]:
                    val["active"]=False;val["button"].configure(fg_color="#465761")
            if not self.allow_many.get() and sum(v["active"] for v in self.selected_enchants.values())>=10:
                messagebox.showwarning("Limit exceeded","Maximum 10 enchantments allowed.");return
            if not self.allow_incompatible.get():
                for other in self.data["enchants"][eid]["incompatible"]:
                    for key,val in self.selected_enchants.items():
                        if key[0]==other and val["active"]:
                            val["active"]=False;val["button"].configure(fg_color="#465761")
        cur["active"]=not cur["active"];cur["button"].configure(fg_color="#23834C" if cur["active"] else "#465761")
    def reset(self):
        self.allow_incompatible.set(False);self.allow_many.set(False);self.selected_item.set(list(self.item_map)[0])
        self.update_enchants_list()
        self.summary.configure(text="Select enchantments, then calculate to see your optimal anvil sequence.")
        for child in self.results.winfo_children(): child.destroy()
        self.progress.set(0);self.progress_label.configure(text="No calculation yet")
    def calculate(self):
        selected=[{"enchant":e,"level":l} for (e,l),v in self.selected_enchants.items() if v["active"]]
        if not selected:messagebox.showwarning("Missing enchantments","Select at least one enchantment.");return
        item_name=self.selected_item.get(); item_id=self.item_map[item_name]
        self.calc_btn.configure(state="disabled");self.reset_btn.configure(state="disabled");self.progress.set(0)
        self.summary.configure(text="Calculating optimal merge sequence… This may take a while with many books.")
        for child in self.results.winfo_children(): child.destroy()
        threading.Thread(target=self._calculate_worker,args=(item_name,item_id,selected),daemon=True).start()
    def _calculate_worker(self,item_name,item_id,selected):
        try:
            id_map={n:i for i,n in enumerate(self.data["enchants"])};books=[]
            for e in selected:
                val=e["level"]*self.data["enchants"][e["enchant"]]["weight"]
                book=Item("book",val,[id_map[e["enchant"]]])
                book.c={"I":e["enchant"],"l":val,"w":0,"name":e["enchant"]};books.append(book)
            base=Item(item_id);best=None
            for idx,first in enumerate(books):
                tool=Merge(base,first);tool.forbidden_right=True
                for merged in all_merge_orders([tool]+[b for b in books if b is not first]):
                    if best is None or merged.x<best.x:best=merged
                self.root.after(0,lambda p=(idx+1)/len(books):self.progress.set(p))
                self.root.after(0,lambda n=idx+1:self.progress_label.configure(text=f"{n} / {len(books)} first-book cases checked"))
            if best is None:raise ValueError("No valid merge sequence found. Try allowing incompatible enchantments or fewer enchantments.")
            steps=get_instructions(best.c)
            total_levels=sum(s[2] for s in steps);total_xp=sum(s[3] for s in steps)
            result_data = {"item_name": item_name, "item_id": item_id,
                           "total_levels": total_levels, "total_xp": total_xp, "steps": steps}
            self.root.after(0, lambda data=result_data: self._finish(data))
        except Exception as e:self.root.after(0,lambda msg=str(e):self._finish_error(msg))

    def _component_details(self, component, item_id):
        leaves = []
        def walk(node):
            if "I" in node:
                leaves.append(node["I"])
            else:
                if "L" in node: walk(node["L"])
                if "R" in node: walk(node["R"])
        walk(component)
        has_item = item_id in leaves
        enchants = sorted({name for name in leaves if name != item_id})
        enchant_names = [name.replace("_", " ").title() for name in enchants]
        if has_item:
            label = self.selected_item.get()
            if enchant_names: label += " (" + ", ".join(enchant_names) + ")"
            icon_id = item_id
        else:
            label = "Book" + (" (" + ", ".join(enchant_names) + ")" if enchant_names else "")
            icon_id = "book"
        return label, icon_id

    def _load_output_icon(self, icon_id, size=(34, 34)):
        aliases = {
            "gear": ["assets/enchant/gear.gif", "assets/enchant/gears.gif",
                     "assets/gear.gif", "assets/gears.gif", "assets/anvil.gif"],
        }
        candidates = aliases.get(icon_id, [f"assets/enchant/{icon_id}.gif",
                                            f"assets/enchant/{icon_id}.png"])
        for path in candidates:
            try:
                with Image.open(resource_path(path)) as source:
                    image = source.convert("RGBA")
                image.thumbnail(size, Image.Resampling.LANCZOS)
                photo = ctk.CTkImage(light_image=image, dark_image=image, size=image.size)
                self._output_images.append(photo)
                return photo
            except Exception:
                pass
        return None

    def _finish(self, result):
        for child in self.results.winfo_children(): child.destroy()
        self._output_images = []
        self._output_icon_cache = {}
        self.summary.configure(text=(f"ITEM: {result['item_name']}     •     "
                                     f"TOTAL ANVIL LEVELS: {result['total_levels']}     •     "
                                     f"TOTAL XP: {result['total_xp']:,}"))
        ctk.CTkLabel(self.results, text="STEP-BY-STEP MERGE ORDER", anchor="w",
                     font=(minecraft_font("assets/mctitle.ttf"), 12, "bold"),
                     text_color="#9DB0B8").pack(fill="x", padx=12, pady=(10, 6))
        for index, step in enumerate(result["steps"], 1):
            left_text, left_icon = self._component_details(step[0], result["item_id"])
            right_text, right_icon = self._component_details(step[1], result["item_id"])
            row = ctk.CTkFrame(self.results, fg_color="#1B2A34", corner_radius=9)
            row.pack(fill="x", padx=8, pady=4)
            ctk.CTkLabel(row, text=f"{index:02d}", width=28, text_color="#8DE0AA",
                         font=("Consolas", 11, "bold")).pack(side="left", padx=(8, 4), pady=8)
            left_img = self._load_output_icon(left_icon)
            if left_img:
                ctk.CTkLabel(row, text="", image=left_img).pack(side="left", padx=4, pady=5)
            ctk.CTkLabel(row, text=left_text, text_color="#F2F6F3", anchor="w",
                         justify="left", wraplength=230,
                         font=(minecraft_font("assets/mctext.ttf"), 11)).pack(side="left", padx=4, pady=7)
            gear = self._output_icon_cache.get("gear")
            if gear is None:
                gear = self._load_output_icon("gear")
                self._output_icon_cache["gear"] = gear or False
            if gear is False: gear = None
            if gear:
                ctk.CTkLabel(row, text="", image=gear).pack(side="left", padx=5)
            else:
                ctk.CTkLabel(row, text="⚙", text_color="#8DA2AE",
                             font=("Segoe UI Symbol", 18)).pack(side="left", padx=5)
            right_img = self._load_output_icon(right_icon)
            if right_img:
                ctk.CTkLabel(row, text="", image=right_img).pack(side="left", padx=4, pady=5)
            ctk.CTkLabel(row, text=right_text, text_color="#F2F6F3", anchor="w",
                         justify="left", wraplength=230,
                         font=(minecraft_font("assets/mctext.ttf"), 11)).pack(side="left", padx=4, pady=7)
            ctk.CTkLabel(row, text=f"{step[2]} levels  •  {int(step[3]):,} XP",
                         text_color="#8DE0AA", font=("Consolas", 10, "bold")
                         ).pack(side="right", padx=10, pady=8)
        self.progress.set(1);self.progress_label.configure(text="Calculation complete")
        self.calc_btn.configure(state="normal");self.reset_btn.configure(state="normal")

    def _finish_error(self, message):
        self.summary.configure(text="Calculation failed: " + message)
        for child in self.results.winfo_children(): child.destroy()
        self.progress_label.configure(text="Calculation failed")
        self.calc_btn.configure(state="normal");self.reset_btn.configure(state="normal")

def show_window(parent):
    """Embed the enchantment calculator into an existing CustomTkinter page."""
    return EnchantmentCalculator(parent)

if __name__=="__main__":show_window()
