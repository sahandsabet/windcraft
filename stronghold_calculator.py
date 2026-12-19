import keyboard
import time
from tkinter import Tk
import math

clipboard_result = None

def simulate_key_combination():
    keyboard.press('f3')
    keyboard.press_and_release('c')
    keyboard.release('f3')

def get_clipboard_content():
    r = Tk()
    r.withdraw()
    try:
        content = r.clipboard_get()
    except:
        content = ''
    r.destroy()
    return content

def on_f9_press():
    global clipboard_result
    simulate_key_combination()
    time.sleep(0.5)
    clipboard_result = get_clipboard_content()
    return False

def get_clipboard_on_f9(stop_event):
    global clipboard_result
    clipboard_result = None
    return_result = None
    stop_flag = False
    def on_f9(e):
        if e.name == 'f9' and e.event_type == 'down':
            on_f9_press()
            command_list = str(clipboard_result).split(' ')
            nonlocal return_result 
            return_result = command_list
            nonlocal stop_flag
            stop_flag = True
    keyboard.hook(on_f9)
    while not stop_event.is_set() and not stop_flag:
        time.sleep(0.5)
    keyboard.unhook_all()
    stop_flag = False
    try:
        return float(return_result[-5]), float(return_result[-3]), float(return_result[-2])
    except:
        return False

def normalize_yaw(yaw):
    return ((yaw + 180) % 360) - 180

def findStronghold(stop_event):
    try:
        mc_x1, mc_z1, mc_d1 = get_clipboard_on_f9(stop_event)
        mc_x2, mc_z2, mc_d2 = get_clipboard_on_f9(stop_event)
        mc_d1 = normalize_yaw(mc_d1)
        mc_d2 = normalize_yaw(mc_d2)
        if mc_d1 >= -90 and mc_d1 < 0:
            angle_eq1 = -90 - mc_d1
        elif mc_d1 < -90 and mc_d1 > -180:
            angle_eq1 = -90 - mc_d1
        elif mc_d1 == 0 or mc_d1 == 180:
            angle_eq1 = 89.99
        elif mc_d1 > 0 and mc_d1 <= 90:
            angle_eq1 = 90 - mc_d1
        elif mc_d1 < 180 and mc_d1 > 90:
            angle_eq1 = 90 - mc_d1
        else:
            return
        slope_eq1 = math.tan(angle_eq1*math.pi/180)
        xpoint_eq1 = mc_x1
        ypoint_eq1 = -mc_z1
        yintercept_eq1 = ypoint_eq1-xpoint_eq1*slope_eq1
        if mc_d2 >= -90 and mc_d2 < 0:
            angle_eq2 = -90 - mc_d2
        elif mc_d2 < -90 and mc_d2 > -180:
            angle_eq2 = -90 - mc_d2
        elif mc_d2 == 0 or mc_d2 == 180:
            angle_eq2 = 89.99
        elif mc_d2 > 0 and mc_d2 <= 90:
            angle_eq2 = 90 - mc_d2
        elif mc_d2 < 180 and mc_d2 > 90:
            angle_eq2 = 90 - mc_d2
        else:
            return
        slope_eq2 = math.tan(angle_eq2*math.pi/180)
        xpoint_eq2 = mc_x2
        ypoint_eq2 = -mc_z2
        yintercept_eq2 = ypoint_eq2-xpoint_eq2*slope_eq2
        stronghold_x = (yintercept_eq2-yintercept_eq1)/(slope_eq1-slope_eq2)
        stronghold_y = slope_eq1*stronghold_x+yintercept_eq1
        stronghold_mc_x = int(stronghold_x)
        stronghold_mc_z = int(-stronghold_y)
        return [stronghold_mc_x,stronghold_mc_z]
    except:
        return