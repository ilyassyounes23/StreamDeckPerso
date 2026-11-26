import os
import glob
import time
import subprocess
import ctypes
import winreg
import win32api
import win32gui
import win32con
import win32process
import psutil

CREATE_NO_WINDOW = 0x08000000

class SpotifyController:
    def __init__(self):
        pass

    def detect_installation(self):
        """
        Détecte si Spotify est installé (version bureau standard, alias Microsoft Store WindowsApps, ou protocole URI).
        Renvoie (installed: bool, type: str, path_or_command: str)
        Ne lance JAMAIS de console PowerShell visible.
        """
        # 1. WindowsApps Execution Alias (Microsoft Store install on Windows 10/11)
        store_alias = os.path.expandvars(r"%LOCALAPPDATA%\Microsoft\WindowsApps\Spotify.exe")
        if os.path.exists(store_alias):
            return True, "microsoft_store", store_alias

        # 2. Desktop standard AppData path
        appdata_path = os.path.expandvars(r"%APPDATA%\Spotify\Spotify.exe")
        if os.path.exists(appdata_path):
            return True, "desktop_appdata", appdata_path

        # 3. LocalAppData standard path
        local_path = os.path.expandvars(r"%LOCALAPPDATA%\Spotify\Spotify.exe")
        if os.path.exists(local_path):
            return True, "desktop_local", local_path

        # 4. Check registry URI handler (HKCU or HKCR)
        for root in [winreg.HKEY_CURRENT_USER, winreg.HKEY_CLASSES_ROOT]:
            try:
                with winreg.OpenKey(root, r"Software\Classes\spotify\shell\open\command") as key:
                    val, _ = winreg.QueryValueEx(key, "")
                    if val:
                        return True, "uri_protocol", "spotify:"
            except Exception:
                pass
            try:
                with winreg.OpenKey(root, r"spotify\shell\open\command") as key:
                    val, _ = winreg.QueryValueEx(key, "")
                    if val:
                        return True, "uri_protocol", "spotify:"
            except Exception:
                pass

        # 5. Check Program Files WindowsApps without launching PowerShell
        try:
            store_dirs = glob.glob(r"C:\Program Files\WindowsApps\SpotifyAB.SpotifyMusic*")
            if store_dirs and os.path.exists(store_dirs[0]):
                return True, "microsoft_store", "spotify:"
        except Exception:
            pass

        return False, "absent", None

    def find_spotify_windows(self):
        """
        Trouve les fenêtres de processus Spotify en cours d'exécution.
        Utilise le bureau 'Default' pour détecter la vraie fenêtre interactive de l'utilisateur.
        """
        hwnds = []
        try:
            user32 = ctypes.windll.user32
            hdesk = user32.OpenDesktopW("Default", 0, False, 0x01FF)
            if hdesk:
                user32.SetThreadDesktop(hdesk)

            spotify_pids = {p.info['pid'] for p in psutil.process_iter(['pid', 'name']) if 'spotify' in (p.info.get('name') or '').lower()}
            if not spotify_pids:
                return []

            def enum_win_proc(hwnd, extra):
                try:
                    if win32gui.IsWindow(hwnd) and win32gui.IsWindowVisible(hwnd):
                        _, pid = win32process.GetWindowThreadProcessId(hwnd)
                        if pid in spotify_pids:
                            title = win32gui.GetWindowText(hwnd)
                            cls = win32gui.GetClassName(hwnd)
                            extra.append((hwnd, title, cls, pid))
                except Exception:
                    pass
                ctypes.windll.kernel32.SetLastError(0)
                return True

            if hdesk:
                win32gui.EnumDesktopWindows(hdesk, enum_win_proc, hwnds)
            else:
                win32gui.EnumWindows(enum_win_proc, hwnds)
        except Exception:
            pass
        return hwnds

    def launch_or_bring_to_front(self):
        """
        - Si Spotify est déjà ouvert, ramène sa fenêtre au premier plan via AttachThreadInput.
        - Si Spotify n'est pas ouvert mais installé, le lance via l'alias ou protocole.
        - Si Spotify est absent, l'indique clairement avec un message explicite et lien officiel.
        """
        installed, inst_type, path_or_cmd = self.detect_installation()

        # Check if already running
        hwnds = self.find_spotify_windows()
        if hwnds:
            # Find the main Spotify window (often title contains song or 'Spotify Free' / 'Spotify Premium' or class 'Chrome_WidgetWin_0')
            main_hwnd = None
            for h, title, cls, pid in hwnds:
                if title and ("spotify" in title.lower() or " - " in title):
                    main_hwnd = h
                    break
            if not main_hwnd and hwnds:
                main_hwnd = hwnds[0][0]

            if main_hwnd:
                try:
                    # Bring window to foreground properly from background process
                    fore_hwnd = win32gui.GetForegroundWindow()
                    fore_thread, _ = win32process.GetWindowThreadProcessId(fore_hwnd)
                    target_thread, _ = win32process.GetWindowThreadProcessId(main_hwnd)
                    curr_thread = win32api.GetCurrentThreadId()

                    if fore_thread != curr_thread:
                        win32process.AttachThreadInput(curr_thread, fore_thread, True)
                    if target_thread != curr_thread:
                        win32process.AttachThreadInput(curr_thread, target_thread, True)

                    win32gui.ShowWindow(main_hwnd, win32con.SW_RESTORE)
                    win32gui.SetForegroundWindow(main_hwnd)
                    win32gui.BringWindowToTop(main_hwnd)

                    if fore_thread != curr_thread:
                        win32process.AttachThreadInput(curr_thread, fore_thread, False)
                    if target_thread != curr_thread:
                        win32process.AttachThreadInput(curr_thread, target_thread, False)

                    return {
                        "success": True,
                        "status": "brought_to_front",
                        "label": "Spotify au premier plan",
                        "message": "Spotify était déjà ouvert : fenêtre ramenée au premier plan."
                    }
                except Exception as e:
                    return {
                        "success": True,
                        "status": "running",
                        "label": "Spotify actif",
                        "message": f"Spotify est actif en arrière-plan ({e})"
                    }

        # Correctif "The Spotify application is not responding" :
        # Si un lancement précédent s'est retrouvé sans fenêtre interactive (hdesk=0),
        # Spotify garde son mutex ouvert mais ne répond plus aux messages IPC de nouvelle instance.
        # On termine proprement ces processus zombies avant de relancer dans la session interactive.
        try:
            zombies = [p.info['pid'] for p in psutil.process_iter(['pid', 'name']) if 'spotify' in (p.info.get('name') or '').lower()]
            if zombies:
                subprocess.run(['taskkill', '/F', '/IM', 'Spotify.exe'], capture_output=True, creationflags=CREATE_NO_WINDOW)
                time.sleep(0.5)
        except Exception:
            pass

        if not installed:
            return {
                "success": False,
                "status": "absent",
                "label": "Spotify à installer",
                "download_url": "https://www.spotify.com/download/windows/",
                "message": "Spotify n'est pas installé sur ce PC (ni version Bureau, ni Microsoft Store)."
            }

        # Lancement via schtasks /it (Interactive Task) : garantit l'attachement au bureau utilisateur WinSta0\Default
        # même lorsque le compagnon tourne depuis un service ou une tâche de fond sans station de fenêtre active.
        try:
            launched = False
            if path_or_cmd and os.path.exists(path_or_cmd):
                try:
                    cmd_create = [
                        'schtasks', '/create', '/tn', 'StreamDeck_LaunchSpotify',
                        '/tr', f'"{path_or_cmd}"',
                        '/sc', 'once', '/st', '00:00', '/it', '/f'
                    ]
                    r1 = subprocess.run(cmd_create, capture_output=True, creationflags=CREATE_NO_WINDOW)
                    if r1.returncode == 0:
                        r2 = subprocess.run(['schtasks', '/run', '/tn', 'StreamDeck_LaunchSpotify'], capture_output=True, creationflags=CREATE_NO_WINDOW)
                        subprocess.run(['schtasks', '/delete', '/tn', 'StreamDeck_LaunchSpotify', '/f'], capture_output=True, creationflags=CREATE_NO_WINDOW)
                        if r2.returncode == 0:
                            launched = True
                except Exception:
                    launched = False

            if not launched:
                if path_or_cmd and os.path.exists(path_or_cmd):
                    os.startfile(path_or_cmd)
                else:
                    os.startfile("spotify:")

            # Wait for Spotify to create its window and bring to foreground
            time.sleep(1.5)
            new_hwnds = self.find_spotify_windows()
            if new_hwnds:
                main_new_h = None
                for h, title, cls, pid in new_hwnds:
                    if title and ("spotify" in title.lower() or " - " in title):
                        main_new_h = h
                        break
                if not main_new_h and new_hwnds:
                    main_new_h = new_hwnds[0][0]
                if main_new_h:
                    try:
                        win32gui.ShowWindow(main_new_h, win32con.SW_RESTORE)
                        win32gui.SetForegroundWindow(main_new_h)
                        win32gui.BringWindowToTop(main_new_h)
                    except Exception:
                        pass

            return {
                "success": True,
                "status": "launched",
                "label": "Spotify lancé",
                "message": f"Spotify ({inst_type}) lancé avec succès sur le bureau !"
            }
        except Exception as e:
            return {
                "success": False,
                "status": "error",
                "label": "Erreur Spotify",
                "message": f"Erreur lors du lancement de Spotify: {e}"
            }
