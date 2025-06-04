import keyboard
import time
from tkinter import Tk
import math

clipboard_result = None

def simulate_key_combination():
    # Simulate key press: F3 down, 'c', F3 up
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

def on_f9_press(e):
    global clipboard_result
    simulate_key_combination()
    time.sleep(0.5)
    clipboard_result = get_clipboard_content()
    return False  # Exit listener

def get_clipboard_on_f9():
    global clipboard_result
    clipboard_result = None
    keyboard.wait('f9')   # blocks until F9 is pressed
    on_f9_press(None)

    command_list = str(clipboard_result).split(' ')
    try:
        return float(command_list[-5]), float(command_list[-3]), float(command_list[-2])
    except:
        return False

def normalize_yaw(yaw):
    return ((yaw + 180) % 360) - 180

def findStronghold():
    try:
        mc_x1, mc_z1, mc_d1 = get_clipboard_on_f9()
        mc_x2, mc_z2, mc_d2 = get_clipboard_on_f9()
        mc_d1 = normalize_yaw(mc_d1)
        mc_d2 = normalize_yaw(mc_d2)
    
        if mc_d1 >= -90 and mc_d1 < 0: # Quadrant IV
            angle_eq1 = -90 - mc_d1
        elif mc_d1 < -90 and mc_d1 > -180: # Quadrant I
            angle_eq1 = -90 - mc_d1
        elif mc_d1 == 0 or mc_d1 == 180: # edge case to avoid undefined tangent error; could use try-except but nahhh
            angle_eq1 = 89.99
        elif mc_d1 > 0 and mc_d1 <= 90: # Quadrant II
            angle_eq1 = 90 - mc_d1
        elif mc_d1 < 180 and mc_d1 > 90: # Quadrant III
            angle_eq1 = 90 - mc_d1
        else:
            print("I is confuzion")

        slope_eq1 = math.tan(angle_eq1*math.pi/180)
        xpoint_eq1 = mc_x1
        ypoint_eq1 = -mc_z1
        yintercept_eq1 = ypoint_eq1-xpoint_eq1*slope_eq1

        #eq 2
        if mc_d2 >= -90 and mc_d2 < 0: # Quadrant IV
            angle_eq2 = -90 - mc_d2
        elif mc_d2 < -90 and mc_d2 > -180: # Quadrant I
            angle_eq2 = -90 - mc_d2
        elif mc_d2 == 0 or mc_d2 == 180: # edge case to avoid undefined tangent error; could use try-except but nahhh
            angle_eq2 = 89.99
        elif mc_d2 > 0 and mc_d2 <= 90: # Quadrant II
            angle_eq2 = 90 - mc_d2
        elif mc_d2 < 180 and mc_d2 > 90: # Quadrant III
            angle_eq2 = 90 - mc_d2
        else:
            print("I is confuzion")

        slope_eq2 = math.tan(angle_eq2*math.pi/180)
        xpoint_eq2 = mc_x2
        ypoint_eq2 = -mc_z2
        yintercept_eq2 = ypoint_eq2-xpoint_eq2*slope_eq2

        stronghold_x = (yintercept_eq2-yintercept_eq1)/(slope_eq1-slope_eq2)
        stronghold_y = slope_eq1*stronghold_x+yintercept_eq1
        #convert back to minecraft coords
        stronghold_mc_x = int(stronghold_x)
        stronghold_mc_z = int(-stronghold_y)
        return [stronghold_mc_x,stronghold_mc_z]
    except:
        return "Failed"