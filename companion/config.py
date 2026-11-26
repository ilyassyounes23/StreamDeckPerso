import os
import sys
import json
import secrets
import winreg

CONFIG_DIR = os.path.expandvars(r"%APPDATA%\StreamDeckPerso")
CONFIG_FILE = os.path.join(CONFIG_DIR, "config.json")
REG_KEY = r"Software\Microsoft\Windows\CurrentVersion\Run"
APP_NAME = "StreamDeckPersoCompanion"

DEFAULT_CONFIG = {
    "port": 8765,
    "server_secret": "",
    "pin_code": "1234",
    "pc_name": "",
    "paired_tokens": [],
    "autostart": False,
    "preferred_media_browser": "chrome",
    "preferred_gpu": "dedicated",
    "discord_hotkey": ["ctrl", "shift", "f12"]
}

def get_pc_name():
    import socket
    return socket.gethostname()

def load_config():
    os.makedirs(CONFIG_DIR, exist_ok=True)
    if os.path.exists(CONFIG_FILE):
        try:
            with open(CONFIG_FILE, "r", encoding="utf-8") as f:
                cfg = json.load(f)
                # merge with defaults
                merged = dict(DEFAULT_CONFIG)
                merged.update(cfg)
                return merged
        except Exception:
            pass

    # Create new default config
    cfg = dict(DEFAULT_CONFIG)
    cfg["server_secret"] = secrets.token_hex(16)
    cfg["pc_name"] = get_pc_name()
    save_config(cfg)
    return cfg

def save_config(cfg):
    os.makedirs(CONFIG_DIR, exist_ok=True)
    with open(CONFIG_FILE, "w", encoding="utf-8") as f:
        json.dump(cfg, f, ensure_ascii=False, indent=2)

def set_autostart(enable: bool, exe_path: str = None):
    try:
        if exe_path is None:
            exe_path = sys.executable if getattr(sys, 'frozen', False) else os.path.abspath(sys.argv[0])

        with winreg.OpenKey(winreg.HKEY_CURRENT_USER, REG_KEY, 0, winreg.KEY_SET_VALUE) as key:
            if enable:
                winreg.SetValueEx(key, APP_NAME, 0, winreg.REG_SZ, f'"{exe_path}" --minimized')
            else:
                try:
                    winreg.DeleteValue(key, APP_NAME)
                except FileNotFoundError:
                    pass
        cfg = load_config()
        cfg["autostart"] = enable
        save_config(cfg)
        return True
    except Exception as e:
        print(f"[CONFIG] Erreur modification autostart: {e}")
        return False

def is_autostart_enabled():
    try:
        with winreg.OpenKey(winreg.HKEY_CURRENT_USER, REG_KEY, 0, winreg.KEY_READ) as key:
            val, _ = winreg.QueryValueEx(key, APP_NAME)
            return True
    except FileNotFoundError:
        return False
    except Exception:
        return False
