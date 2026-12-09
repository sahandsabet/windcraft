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

