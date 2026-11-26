import os
import sys
import threading
import asyncio
import uvicorn
import tkinter as tk

# Correctif critique PyInstaller (--noconsole / console=False) :
# Sans console attachée sous Windows, sys.stdout et sys.stderr valent None, ce qui faisait
# planter uvicorn silencieusement au démarrage (AttributeError: 'NoneType' object has no attribute 'isatty')
# et empêchait le port 8765 d'écouter lorsqu'on lançait StreamDeckPerso.exe directement.
if sys.stdout is None or sys.stderr is None:
    try:
        _log_dir = os.path.expandvars(r"%APPDATA%\StreamDeckPerso")
        os.makedirs(_log_dir, exist_ok=True)
        _log_file = open(os.path.join(_log_dir, "companion.log"), "a", encoding="utf-8", buffering=1)
        if sys.stdout is None:
            sys.stdout = _log_file
        if sys.stderr is None:
            sys.stderr = _log_file
    except Exception:
        class _NullStream:
            def write(self, *args, **kwargs): pass
            def flush(self): pass
            def isatty(self): return False
        if sys.stdout is None:
            sys.stdout = _NullStream()
        if sys.stderr is None:
            sys.stderr = _NullStream()

# Ensure current directory is in sys.path
BASE_DIR = os.path.dirname(os.path.abspath(__file__))
if BASE_DIR not in sys.path:
    sys.path.insert(0, BASE_DIR)

from companion.server import app, dispatcher, hw_monitor
from companion.tray_app import CompanionWindow, TrayManager
from companion.config import load_config

import socket
import time

def run_uvicorn_server(port: int):
    while True:
        try:
            # use_colors=False et log_config=None évitent tout appel isatty() sur flux redirigés/absents
            config = uvicorn.Config(
                app,
                host="0.0.0.0",
                port=port,
                log_level="warning",
                access_log=False,
                use_colors=False,
                log_config=None,
            )
            server = uvicorn.Server(config)
            server.run()
            break
        except Exception as e:
            try:
                print(f"[UVICORN ERROR] {e}", flush=True)
            except Exception:
                pass
            time.sleep(2.0)

def handle_direct_trigger(action_name: str):
    loop = asyncio.new_event_loop()
    asyncio.set_event_loop(loop)
    try:
        if action_name == "spotify_launch":
            return dispatcher.spotify.launch_or_bring_to_front()
        elif action_name == "video_toggle":
            return loop.run_until_complete(dispatcher.media.toggle_video_pause())
        elif action_name == "discord_mute":
            return dispatcher.discord.toggle_mute()
        elif action_name == "refresh_hw":
            stats = hw_monitor.get_full_snapshot()
            cpu_p = stats['cpu']['percent']
            gpu_p = stats['gpu_active']['percent']
            return {"success": True, "message": f"CPU: {cpu_p}% | GPU: {gpu_p}%"}
        return {"success": True, "message": "Commande exécutée"}
    finally:
        loop.close()

def main():
    cfg = load_config()
    port = cfg.get("port", 8765)

    # 1. Start FastAPI server thread
    server_thread = threading.Thread(target=run_uvicorn_server, args=(port,), daemon=True)
    server_thread.start()

    # 2. Tkinter Root Window
    root = tk.Tk()
    comp_window = CompanionWindow(root, on_action_trigger=handle_direct_trigger)

    # 3. System Tray Manager
    tray_mgr = TrayManager(comp_window, on_action_trigger=handle_direct_trigger)
    tray_mgr.start()

    # 4. If started with --minimized (e.g. from autostart), hide immediately
    if "--minimized" in sys.argv:
        comp_window.hide_to_tray()

    root.mainloop()

if __name__ == "__main__":
    try:
        main()
    except Exception:
        import traceback
        with open(r"d:\StreamDeckPerso\startup_debug.log", "w", encoding="utf-8") as f:
            f.write(traceback.format_exc())
