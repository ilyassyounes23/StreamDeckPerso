import os
import time
import ctypes
import psutil
from companion.config import load_config, save_config

user32 = ctypes.windll.user32

# Virtual key constants
VK_SHIFT = 0x10
VK_CONTROL = 0x11
VK_MENU = 0x12 # ALT
VK_M = 0x4D    # 'M' key (Discord default for Mute)
VK_D = 0x44    # 'D' key (Discord default for Deafen)

KEYEVENTF_KEYUP = 0x0002
KEYEVENTF_SCANCODE = 0x0008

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

def send_combo_sendinput(vk_list):
    inputs = []
    # Key downs
    for vk in vk_list:
        scan = user32.MapVirtualKeyW(vk, 0)
        inp = Input()
        inp.type = 1 # INPUT_KEYBOARD
        inp.ii.ki = KeyBdInput(wVk=vk, wScan=scan, dwFlags=0, time=0, dwExtraInfo=None)
        inputs.append(inp)

    # Key ups in reverse order
    for vk in reversed(vk_list):
        scan = user32.MapVirtualKeyW(vk, 0)
        inp = Input()
        inp.type = 1
        inp.ii.ki = KeyBdInput(wVk=vk, wScan=scan, dwFlags=KEYEVENTF_KEYUP, time=0, dwExtraInfo=None)
        inputs.append(inp)

    n = len(inputs)
    arr = (Input * n)(*inputs)
    user32.SendInput(n, arr, ctypes.sizeof(Input))

def get_registered_discord_keybind():
    """
    Lit dynamiquement le raccourci global configuré dans Discord (LevelDB KeybindStore)
    pour 'TOGGLE_MUTE'. Renvoie la liste des Virtual Keys Windows (ex: [0xA2, 0xA0, 0x7B] pour Ctrl+Shift+F12).
    """
    ldb = os.path.expandvars(r"%APPDATA%\discord\Local Storage\leveldb")
    if not os.path.exists(ldb):
        return None
    try:
        import glob, json
        for f in sorted(glob.glob(os.path.join(ldb, "*.*")), key=os.path.getmtime, reverse=True):
            try:
                b = open(f, "rb").read()
                i = b.rfind(b"TOGGLE_MUTE")
                if i >= 0:
                    sub = b[i:i+200]
                    s = sub.find(b"[[")
                    e = sub.find(b"]]", s) + 2
                    if s >= 0 and e > s:
                        raw_sc = json.loads(sub[s:e].decode())
                        vk_list = [item[1] for item in raw_sc if len(item) >= 2 and isinstance(item[1], int)]
                        if vk_list:
                            return vk_list
            except Exception:
                continue
    except Exception:
        pass
    return None

VK_MAP = {
    "ctrl": VK_CONTROL,
    "control": VK_CONTROL,
    "shift": VK_SHIFT,
    "maj": VK_SHIFT,
    "alt": VK_MENU,
    "f1": 0x70, "f2": 0x71, "f3": 0x72, "f4": 0x73,
    "f5": 0x74, "f6": 0x75, "f7": 0x76, "f8": 0x77,
    "f9": 0x78, "f10": 0x79, "f11": 0x7A, "f12": 0x7B,
}

def resolve_hotkey_to_vks(hotkey_list):
    vks = []
    for k in hotkey_list:
        k_lower = str(k).lower().strip()
        if k_lower in VK_MAP:
            vks.append(VK_MAP[k_lower])
        elif len(k_lower) == 1 and k_lower.isalnum():
            vks.append(ord(k_lower.upper()))
    return vks if vks else [VK_CONTROL, VK_SHIFT, 0x7B]

class DiscordController:
    def __init__(self):
        self.cfg = load_config()
        self.hotkey = self.cfg.get("discord_hotkey", ["ctrl", "shift", "f12"])
        self.is_muted = False
        self.last_toggle_time = 0.0

    def is_discord_running(self):
        """
        Vérifie si un processus Discord est actuellement actif en arrière-plan.
        """
        for p in psutil.process_iter(['name']):
            try:
                pname = p.info['name']
                if pname and 'discord' in pname.lower() and 'helper' not in pname.lower():
                    return True
            except (psutil.NoSuchProcess, psutil.AccessDenied):
                pass
        return False

    def toggle_mute(self):
        """
        Bascule la sourdine du micro Discord en arrière-plan.
        Détecte automatiquement le raccourci global enregistré dans Discord (par ex. Ctrl+Maj+F12),
        et envoie les scan codes matériels avec délai de maintien de 60ms sur le bureau interactif.
        Ne coupe PAS le micro général de Windows (Zoom, Teams, OBS restent intacts).
        Ne perturbe JAMAIS Google Chrome (pas d'envoi de Ctrl+Shift+M qui déclenche le mode responsive).
        """
        if not self.is_discord_running():
            return {
                "success": False,
                "status": "not_running",
                "label": "Discord non lancé",
                "message": "Discord n'est pas ouvert sur votre PC. Lancez Discord d'abord.",
                "guide_required": True
            }

        now = time.time()
        if now - self.last_toggle_time < 0.4:
            return {
                "success": True,
                "status": "debounced",
                "label": "Micro Discord",
                "message": f"Micro Discord : {'Coupé' if self.is_muted else 'Actif'}.",
                "is_muted": self.is_muted,
                "action_id": "act_071"
            }
        self.last_toggle_time = now

        try:
            # 1. Attacher le thread au bureau actif 'Default'
            try:
                hdesk = user32.OpenDesktopW("Default", 0, False, 0x01FF)
                if hdesk:
                    user32.SetThreadDesktop(hdesk)
            except Exception:
                pass

            # 2. Déterminer la combinaison unique à envoyer
            # Ne JAMAIS envoyer Ctrl+Shift+M car cela active le mode mobile dans Google Chrome et coupe la série !
            registered_vk = get_registered_discord_keybind()
            if registered_vk and registered_vk != [VK_CONTROL, VK_SHIFT, VK_M]:
                vk_list = registered_vk
            else:
                self.cfg = load_config()
                hotkey_cfg = self.cfg.get("discord_hotkey", ["ctrl", "shift", "f12"])
                vk_list = resolve_hotkey_to_vks(hotkey_cfg)

            # Sécurité anti-conflit Chrome
            if vk_list == [VK_CONTROL, VK_SHIFT, VK_M]:
                vk_list = [VK_CONTROL, VK_SHIFT, 0x7B] # Ctrl+Shift+F12

            # 3. Envoyer la combinaison unique (DOWN -> pause -> UP)
            for vk in vk_list:
                scan = user32.MapVirtualKeyW(vk, 0)
                user32.keybd_event(vk, scan, 0, 0)
            time.sleep(0.06)
            for vk in reversed(vk_list):
                scan = user32.MapVirtualKeyW(vk, 0)
                user32.keybd_event(vk, scan, KEYEVENTF_KEYUP, 0)

            self.is_muted = not self.is_muted
            state_str = "Coupé" if self.is_muted else "Actif"

            return {
                "success": True,
                "status": "toggled",
                "label": "Micro Discord",
                "message": f"Micro Discord basculé : {state_str}.",
                "is_muted": self.is_muted
            }
        except Exception as e:
            return {
                "success": False,
                "status": "error",
                "label": "Erreur Discord",
                "message": f"Erreur lors de l'envoi du raccourci Discord: {e}"
            }

    def toggle_deafen(self):
        """
        Coupe ou rétablit le son du casque dans Discord (Deafen - Ctrl+Maj+D).
        """
        if not self.is_discord_running():
            return {
                "success": False,
                "status": "not_running",
                "message": "Discord n'est pas ouvert sur votre PC."
            }
        try:
            user32.keybd_event(VK_CONTROL, 0, 0, 0)
            user32.keybd_event(VK_SHIFT, 0, 0, 0)
            user32.keybd_event(VK_D, 0, 0, 0)
            time.sleep(0.04)
            user32.keybd_event(VK_D, 0, KEYEVENTF_KEYUP, 0)
            user32.keybd_event(VK_SHIFT, 0, KEYEVENTF_KEYUP, 0)
            user32.keybd_event(VK_CONTROL, 0, KEYEVENTF_KEYUP, 0)
            return {
                "success": True,
                "status": "deafened",
                "message": "Raccourci casque Discord (Deafen Ctrl+Maj+D) envoyé."
            }
        except Exception as e:
            return {"success": False, "message": f"Erreur deafen: {e}"}

    def get_discord_setup_guide(self):
        """
        Guide pas-à-pas pour la configuration dans Discord si ce n'est pas encore fait.
        """
        return {
            "hotkey_str": "+".join(k.upper() for k in self.hotkey),
            "steps": [
                "1. Dans Discord, cliquez sur les Paramètres utilisateur (icône engrenage ⚙️ en bas à gauche).",
                "2. Dans le menu de gauche, rendez-vous dans 'Raccourcis clavier'.",
                "3. Cliquez sur 'Ajouter un raccourci'.",
                "4. Dans la colonne Action, choisissez : 'Basculer la coupure micro'.",
                "5. Dans la colonne Touche, appuyez sur : Ctrl + Maj + F12."
            ]
        }
