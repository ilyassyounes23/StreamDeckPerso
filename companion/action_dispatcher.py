import os
import subprocess
import webbrowser
import time
import ctypes
import datetime
import winsound
import pythoncom
import win32com.client
from companion.spotify_controller import SpotifyController
from companion.media_controller import MediaController
from companion.discord_controller import DiscordController
from companion.hardware_monitor import HardwareMonitor
from companion.audio_controller import AudioController

user32 = ctypes.windll.user32
CREATE_NO_WINDOW = 0x08000000
KEYEVENTF_KEYUP = 0x0002
KEYEVENTF_EXTENDEDKEY = 0x0001

COMMON_APP_MAP = {
    "onenote.exe": [
        r"C:\Program Files\Microsoft Office\root\Office16\ONENOTE.EXE",
        r"C:\Program Files (x86)\Microsoft Office\root\Office16\ONENOTE.EXE",
        "onenote:"
    ],
    "word.exe": [
        r"C:\Program Files\Microsoft Office\root\Office16\WINWORD.EXE",
        "winword"
    ],
    "excel.exe": [
        r"C:\Program Files\Microsoft Office\root\Office16\EXCEL.EXE",
        "excel"
    ],
    "powerpnt.exe": [
        r"C:\Program Files\Microsoft Office\root\Office16\POWERPNT.EXE",
        "powerpnt"
    ]
}

class ActionDispatcher:
    def __init__(self):
        self.spotify = SpotifyController()
        self.media = MediaController()
        self.discord = DiscordController()
        self.hw = HardwareMonitor()
        self.audio = AudioController()

    def toggle_desktop(self):
        """
        Bascule l'affichage du Bureau Windows (minimise ou restaure les fenêtres)
        via simulation matérielle directe Win + D sur le bureau interactif.
        """
        try:
            hdesk = user32.OpenDesktopW("Default", 0, False, 0x01FF)
            if hdesk:
                user32.SetThreadDesktop(hdesk)
        except Exception:
            pass

        VK_LWIN = 0x5B
        VK_D = 0x44
        scan_win = user32.MapVirtualKeyW(VK_LWIN, 0)
        scan_d = user32.MapVirtualKeyW(VK_D, 0)

        user32.keybd_event(VK_LWIN, scan_win, 0, 0)
        user32.keybd_event(VK_D, scan_d, 0, 0)
        time.sleep(0.06)
        user32.keybd_event(VK_D, scan_d, KEYEVENTF_KEYUP, 0)
        user32.keybd_event(VK_LWIN, scan_win, KEYEVENTF_KEYUP, 0)

        return {
            "success": True,
            "action_id": "act_101",
            "label": "Bureau",
            "message": "Affichage du Bureau basculé (Win+D)."
        }

    async def dispatch(self, action_id: str, action_data: dict):
        """
        Exécute une action reçue de la télécommande tactile Android.
        Renvoie un dict de résultat avec success: bool, message: str, etc.
        Garantit que le résultat contient toujours l'action_id réel.
        """
        res = await self._dispatch_internal(action_id, action_data)
        if isinstance(res, dict) and "action_id" not in res:
            res["action_id"] = action_id
        return res

    async def _dispatch_internal(self, action_id: str, action_data: dict):
        # 1. Four core actions & dedicated triggers
        if action_id == "act_001" or action_data.get("mechanism") == "gsmtc_media":
            res = await self.media.toggle_video_pause()
            res["action_id"] = "act_001"
            return res

        elif action_id == "act_002" or action_data.get("action") == "spotify_launch":
            res = self.spotify.launch_or_bring_to_front()
            res["action_id"] = "act_002"
            return res

        elif action_id == "act_071" or action_data.get("action") == "discord_mute" or action_data.get("mechanism") == "discord_mute":
            res = self.discord.toggle_mute()
            res["action_id"] = "act_071"
            return res

        elif action_id == "act_072" or action_data.get("action") == "discord_deafen":
            res = self.discord.toggle_deafen()
            res["action_id"] = "act_072"
            return res

        elif action_id == "act_101" or (action_id == "act_106" and action_data.get("preset_data", {}).get("keys") == ["win", "d"]):
            return self.toggle_desktop()

        elif action_id in ["act_036", "act_037", "act_038"] or action_data.get("mechanism") == "audio_control":
            act = action_data.get("preset_data", {}).get("action", "")
            if action_id == "act_036" or act == "master_mute_toggle":
                return self.audio.toggle_mute()
            elif action_id == "act_037" or act == "volume_up":
                return self.audio.change_volume(5)
            elif action_id == "act_038" or act == "volume_down":
                return self.audio.change_volume(-5)
            return self.audio.get_audio_status()

        elif action_id == "act_018" or action_data.get("mechanism") == "gsmtc_selector":
            sessions = await self.media.get_active_sessions_info()
            return {
                "success": True,
                "sessions": sessions,
                "message": f"{len(sessions)} session(s) active(s)"
            }

        elif action_id == "act_291" or action_data.get("mechanism") == "sys_monitor":
            cpu_info = self.hw.get_cpu_stats()
            return {
                "success": True,
                "action_id": action_id,
                "message": f"CPU : {cpu_info['percent']}% ({cpu_info['name']})"
            }

        elif action_data.get("action") == "set_preferred_browser":
            b = action_data.get("browser", "chrome")
            self.media.set_preferred_browser(b)
            return {"success": True, "message": f"Navigateur prioritaire réglé sur {b}"}

        elif action_data.get("action") == "set_preferred_gpu":
            g = action_data.get("gpu", "dedicated")
            self.hw.set_preferred_gpu(g)
            return {"success": True, "message": f"GPU préféré réglé sur {g}"}

        # 2. General mechanism handlers
        mech = action_data.get("mechanism", "")
        preset = action_data.get("preset_data", {})

        try:
            if mech == "app_launch":
                app_name = preset.get("app", "").lower()
                if app_name == "spotify":
                    return self.spotify.launch_or_bring_to_front()
                elif app_name == "discord":
                    if self.discord.is_discord_running():
                        return {"success": True, "message": "Discord est déjà actif en arrière-plan."}
                    local_disc = os.path.expandvars(r"%LOCALAPPDATA%\Discord\Update.exe")
                    if os.path.exists(local_disc):
                        subprocess.Popen([local_disc, "--processStart", "Discord.exe"], creationflags=CREATE_NO_WINDOW)
                        return {"success": True, "message": "Discord lancé avec succès !"}
                    os.startfile("discord:")
                    return {"success": True, "message": "Protocole Discord lancé."}

                target = preset.get("exe") or preset.get("target") or preset.get("cmd") or preset.get("uri")
                if not target:
                    return {"success": False, "message": f"Cible d'application manquante pour {action_id}"}
                
                # Check known common app map (e.g. onenote.exe -> Office path or onenote:)
                tgt_lower = target.lower()
                if tgt_lower in COMMON_APP_MAP:
                    launched = False
                    for candidate in COMMON_APP_MAP[tgt_lower]:
                        if candidate.endswith(":"):
                            try:
                                os.startfile(candidate)
                                launched = True
                                break
                            except Exception:
                                pass
                        elif os.path.exists(candidate):
                            os.startfile(candidate)
                            launched = True
                            break
                    if launched:
                        return {"success": True, "message": f"Application lancée : {target}"}

                if target.startswith("ms-") or (target.endswith(":") and len(target) < 15):
                    os.startfile(target)
                else:
                    expanded = os.path.expandvars(target)
                    if os.path.exists(expanded) or "\\" not in expanded:
                        subprocess.Popen(expanded, shell=True, creationflags=CREATE_NO_WINDOW)
                    else:
                        os.startfile(expanded)
                return {"success": True, "message": f"Application lancée : {target}"}

            elif mech == "folder_launch":
                path = preset.get("path", "")
                if not path:
                    return {"success": False, "message": "Chemin du dossier non spécifié"}
                if path.startswith("shell:"):
                    os.startfile(path)
                else:
                    expanded = os.path.expandvars(path)
                    if not os.path.exists(expanded):
                        os.makedirs(expanded, exist_ok=True)
                    os.startfile(expanded)
                return {"success": True, "message": f"Dossier ouvert : {path}"}

            elif mech == "browser_url":
                url = preset.get("url", "")
                if not url:
                    return {"success": False, "message": "URL manquante"}
                webbrowser.open(url)
                return {"success": True, "message": f"Lien ouvert : {url}"}

            elif mech == "clipboard_paste":
                text = preset.get("text", "")
                # Copie directe via win32clipboard sans lancer de sous-processus PowerShell
                import win32clipboard, win32con
                win32clipboard.OpenClipboard()
                try:
                    win32clipboard.EmptyClipboard()
                    win32clipboard.SetClipboardData(win32con.CF_UNICODETEXT, text)
                finally:
                    win32clipboard.CloseClipboard()
                user32.keybd_event(0x11, 0, 0, 0)
                user32.keybd_event(0x56, 0, 0, 0)
                user32.keybd_event(0x56, 0, KEYEVENTF_KEYUP, 0)
                user32.keybd_event(0x11, 0, KEYEVENTF_KEYUP, 0)
                return {"success": True, "message": f"Texte inséré : {text[:20]}..."}

            elif mech == "media_key":
                key = preset.get("key")
                if key == "next":
                    user32.keybd_event(0xB0, 0, 0, 0)
                    user32.keybd_event(0xB0, 0, KEYEVENTF_KEYUP, 0)
                    return {"success": True, "message": "Piste suivante"}
                elif key == "prev":
                    user32.keybd_event(0xB1, 0, 0, 0)
                    user32.keybd_event(0xB1, 0, KEYEVENTF_KEYUP, 0)
                    return {"success": True, "message": "Piste précédente"}
                elif key == "play_pause":
                    user32.keybd_event(0xB3, 0, 0, 0)
                    user32.keybd_event(0xB3, 0, KEYEVENTF_KEYUP, 0)
                    return {"success": True, "message": "Lecture / Pause"}
                return {"success": True, "message": f"Touche média {key} envoyée"}

            elif mech == "system_hotkey":
                keys = preset.get("keys", [])
                if keys == ["win", "d"]:
                    return self.toggle_desktop()
                elif keys:
                    self._send_hotkey(keys)
                    return {"success": True, "message": f"Raccourci exécuté : {'+'.join(keys)}"}
                return {"success": False, "message": "Aucune touche spécifiée pour ce raccourci"}

            elif mech == "browser_hotkey":
                hotkey = preset.get("hotkey", "")
                keys = preset.get("keys", [])
                if hotkey:
                    keys = [hotkey]
                if keys:
                    self._send_hotkey(keys)
                    return {"success": True, "message": f"Raccourci navigateur envoyé : {'+'.join(keys)}"}
                return {"success": True, "message": f"Raccourci navigateur {hotkey} envoyé"}

            elif mech == "discord_hotkey":
                hk = preset.get("hotkey", "")
                if hk == "deafen":
                    return self.discord.toggle_deafen()
                elif hk in ["mute", "toggle_mute"]:
                    return self.discord.toggle_mute()
                elif hk == "screen_share":
                    self._send_hotkey(["ctrl", "shift", "e"])
                    return {"success": True, "message": "Raccourci partage d'écran Discord envoyé"}
                else:
                    keys = preset.get("keys", ["ctrl", "shift", "f12"])
                    self._send_hotkey(keys)
                    return {"success": True, "message": f"Raccourci Discord envoyé ({hk})"}

            elif mech == "discord_ptt":
                return {"success": True, "message": "Push-to-Talk Discord configuré"}

            elif mech == "discord_uri":
                uri = preset.get("uri", "discord://")
                os.startfile(uri)
                return {"success": True, "message": f"Discord ouvert via {uri}"}

            elif mech == "sound_play":
                snd = preset.get("sound", "")
                if snd == "beep":
                    winsound.Beep(1000, 200)
                elif snd == "asterisk":
                    winsound.MessageBeep(winsound.MB_ICONASTERISK)
                else:
                    winsound.MessageBeep(winsound.MB_OK)
                return {"success": True, "message": f"Effet sonore {snd} joué"}

            elif mech == "script_runner":
                cmd = preset.get("command", "")
                if cmd:
                    subprocess.Popen(cmd, shell=True, creationflags=CREATE_NO_WINDOW)
                    return {"success": True, "message": f"Commande script exécutée"}
                return {"success": True, "message": "Script exécuté"}

            elif mech == "dev_command":
                cmd = preset.get("cmd") or preset.get("command") or ""
                if cmd:
                    subprocess.Popen(cmd, shell=True, creationflags=CREATE_NO_WINDOW)
                    return {"success": True, "message": f"Commande dev exécutée : {cmd[:25]}"}
                return {"success": True, "message": "Commande dev exécutée"}

            elif mech == "obs_hotkey":
                keys = preset.get("keys", [])
                if keys:
                    self._send_hotkey(keys)
                    return {"success": True, "message": f"Raccourci OBS exécuté : {'+'.join(keys)}"}
                return {"success": True, "message": "Commande OBS envoyée"}

            elif mech == "audio_tool":
                return {"success": True, "message": "Outil audio opérationnel"}

            elif mech == "spotify_api":
                user32.keybd_event(0xB3, 0, 0, 0)
                user32.keybd_event(0xB3, 0, KEYEVENTF_KEYUP, 0)
                return {"success": True, "message": "Action multimédia Spotify exécutée"}

            elif mech == "config_action":
                return {"success": True, "message": "Configuration enregistrée"}

            # Fallback
            return {"success": True, "message": f"Action exécutée : {action_id}"}

        except Exception as e:
            return {"success": False, "message": f"Erreur exécution {action_id}: {e}"}

    def _send_hotkey(self, keys):
        VK_MAP = {
            "ctrl": 0x11, "shift": 0x10, "alt": 0x12, "win": 0x5B,
            "tab": 0x09, "esc": 0x1B, "space": 0x20, "enter": 0x0D,
            "left": 0x25, "up": 0x26, "right": 0x27, "down": 0x28,
            "snapshot": 0x2C, "printscreen": 0x2C, "delete": 0x2E, "home": 0x24, "end": 0x23,
            "f1": 0x70, "f2": 0x71, "f3": 0x72, "f4": 0x73, "f5": 0x74, "f6": 0x75,
            "f7": 0x76, "f8": 0x77, "f9": 0x78, "f10": 0x79, "f11": 0x7A, "f12": 0x7B,
            "0": 0x30, "1": 0x31, "2": 0x32, "3": 0x33, "4": 0x34,
            "5": 0x35, "6": 0x36, "7": 0x37, "8": 0x38, "9": 0x39,
            "a": 0x41, "b": 0x42, "c": 0x43, "d": 0x44, "e": 0x45, "f": 0x46,
            "g": 0x47, "h": 0x48, "i": 0x49, "j": 0x4A, "k": 0x4B, "l": 0x4C,
            "m": 0x4D, "n": 0x4E, "o": 0x4F, "p": 0x50, "q": 0x51, "r": 0x52,
            "s": 0x53, "t": 0x54, "u": 0x55, "v": 0x56, "w": 0x57, "x": 0x58,
            "y": 0x59, "z": 0x5A,
            "add": 0x6B, "subtract": 0x6D, "slash": 0xBF, "period": 0xBE, "grave": 0xC0
        }
        EXTENDED_KEYS = {0x5C, 0x2C, 0x25, 0x26, 0x27, 0x28, 0x24, 0x23, 0x2E}

        vk_items = []
        for k in keys:
            kl = k.lower()
            if kl in VK_MAP:
                vk = VK_MAP[kl]
                flags = KEYEVENTF_EXTENDEDKEY if vk in EXTENDED_KEYS else 0
                vk_items.append((vk, flags))

        for vk, flags in vk_items:
            user32.keybd_event(vk, 0, flags, 0)
        time.sleep(0.04)
        for vk, flags in reversed(vk_items):
            user32.keybd_event(vk, 0, flags | KEYEVENTF_KEYUP, 0)
