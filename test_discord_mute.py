import ctypes
import time

user32 = ctypes.windll.user32

# INPUT structure for SendInput
PUL = ctypes.POINTER(ctypes.c_ulong)
class KeyBdInput(ctypes.Structure):
    _fields_ = [("wVk", ctypes.c_ushort),
                ("wScan", ctypes.c_ushort),
                ("dwFlags", ctypes.c_ulong),
                ("time", ctypes.c_ulong),
                ("dwExtraInfo", PUL)]

class HardwareInput(ctypes.Structure):
    _fields_ = [("uMsg", ctypes.c_ulong),
                ("wParamL", ctypes.c_short),
                ("wParamH", ctypes.c_ushort)]

class MouseInput(ctypes.Structure):
    _fields_ = [("dx", ctypes.c_long),
                ("dy", ctypes.c_long),
                ("mouseData", ctypes.c_ulong),
                ("dwFlags", ctypes.c_ulong),
                ("time", ctypes.c_ulong),
                ("dwExtraInfo", PUL)]

class Input_I(ctypes.Union):
    _fields_ = [("ki", KeyBdInput),
                ("mi", MouseInput),
                ("hi", HardwareInput)]

class Input(ctypes.Structure):
    _fields_ = [("type", ctypes.c_ulong),
                ("ii", Input_I)]

KEYEVENTF_KEYUP = 0x0002
KEYEVENTF_SCANCODE = 0x0008

def send_key_combo(vk_list):
    """
    Sends key combo using both virtual key and scan codes for maximum compatibility with background hooks.
    """
    inputs = []
    # Key downs
    for vk in vk_list:
        scan = user32.MapVirtualKeyW(vk, 0)
        inp = Input()
        inp.type = 1 # INPUT_KEYBOARD
        inp.ii.ki = KeyBdInput(wVk=vk, wScan=scan, dwFlags=0, time=0, dwExtraInfo=None)
        inputs.append(inp)

    # Key ups (reverse order)
    for vk in reversed(vk_list):
        scan = user32.MapVirtualKeyW(vk, 0)
        inp = Input()
        inp.type = 1 # INPUT_KEYBOARD
        inp.ii.ki = KeyBdInput(wVk=vk, wScan=scan, dwFlags=KEYEVENTF_KEYUP, time=0, dwExtraInfo=None)
        inputs.append(inp)

    n = len(inputs)
    arr = (Input * n)(*inputs)
    user32.SendInput(n, arr, ctypes.sizeof(Input))

if __name__ == "__main__":
    VK_CONTROL = 0x11
    VK_SHIFT = 0x10
    VK_M = 0x4D # 'M' key

    print("[TEST] Sending Ctrl+Shift+M via SendInput...")
    send_key_combo([VK_CONTROL, 0x10, VK_M])
    print("[TEST] Sent successfully!")
