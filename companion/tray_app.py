import os
import sys
import socket
import threading
import tkinter as tk
from tkinter import ttk, messagebox
from PIL import Image, ImageTk, ImageDraw
import pystray
from companion.config import load_config, save_config, set_autostart, is_autostart_enabled, get_pc_name
from companion.network_detector import get_network_interfaces, get_primary_lan_ip
from companion.qr_manager import generate_pairing_payload, generate_qr_image

def create_tray_icon_image():
    # Generate a sleek stream deck style icon (32x32)
    img = Image.new("RGBA", (32, 32), (0, 0, 0, 0))
    d = ImageDraw.Draw(img)
    # Rounded background
    d.rounded_rectangle([2, 2, 30, 30], radius=6, fill="#121316", outline="#00E5FF", width=2)
    # 4 deck tactile buttons
    d.rounded_rectangle([6, 6, 13, 13], radius=2, fill="#00E5FF")
    d.rounded_rectangle([18, 6, 25, 13], radius=2, fill="#7928CA")
    d.rounded_rectangle([6, 18, 13, 25], radius=2, fill="#FF0080")
    d.rounded_rectangle([18, 18, 25, 25], radius=2, fill="#0070F3")
    return img

class CompanionWindow:
    def __init__(self, root, on_action_trigger=None):
        self.root = root
        self.root.title("StreamDeckPerso — Compagnon Windows")
        self.root.geometry("620x760")
        self.root.configure(bg="#121316")
        self.root.resizable(False, False)
        
        self.on_action_trigger = on_action_trigger
        self.cfg = load_config()
        self.current_ip = get_primary_lan_ip()
        self.qr_photo = None

        self._build_ui()
        self.root.protocol("WM_DELETE_WINDOW", self.hide_to_tray)

    def _build_ui(self):
        # Header
        hdr = tk.Frame(self.root, bg="#18191C", height=70)
        hdr.pack(fill="x", side="top")
        
        title_lbl = tk.Label(hdr, text="STREAM DECK PERSO", font=("Segoe UI", 16, "bold"), fg="#00E5FF", bg="#18191C")
        title_lbl.pack(side="left", padx=20, pady=15)
        
        status_lbl = tk.Label(hdr, text="● Démarrage...", font=("Segoe UI", 10, "bold"), fg="#F59E0B", bg="#18191C")
        status_lbl.pack(side="right", padx=20, pady=15)

        def update_server_status():
            try:
                s = socket.socket(socket.AF_INET, socket.SOCK_STREAM)
                s.settimeout(0.3)
                ok = (s.connect_ex(("127.0.0.1", self.cfg.get("port", 8765))) == 0)
                s.close()
            except Exception:
                ok = False
            if ok:
                status_lbl.config(text="● Serveur Actif", fg="#10B981")
            else:
                status_lbl.config(text=f"● Port {self.cfg.get('port', 8765)} en attente", fg="#F59E0B")
            self.root.after(2000, update_server_status)

        self.root.after(1000, update_server_status)

        # Content frame
        content = tk.Frame(self.root, bg="#121316", padx=25, pady=15)
        content.pack(fill="both", expand=True)

        # PC Info & IP Section
        info_card = tk.LabelFrame(content, text=" Réseau & Appairage ", font=("Segoe UI", 11, "bold"), 
                                  fg="#E5E7EB", bg="#1E2024", padx=15, pady=12)
        info_card.pack(fill="x", pady=6)

        row1 = tk.Frame(info_card, bg="#1E2024")
        row1.pack(fill="x", pady=3)
        tk.Label(row1, text="Nom du PC :", font=("Segoe UI", 10), fg="#9CA3AF", bg="#1E2024", width=14, anchor="w").pack(side="left")
        tk.Label(row1, text=self.cfg.get("pc_name") or get_pc_name(), font=("Segoe UI", 10, "bold"), fg="#FFFFFF", bg="#1E2024").pack(side="left")

        # Network interface dropdown
        row2 = tk.Frame(info_card, bg="#1E2024")
        row2.pack(fill="x", pady=4)
        tk.Label(row2, text="Adresse IP (LAN) :", font=("Segoe UI", 10), fg="#9CA3AF", bg="#1E2024", width=14, anchor="w").pack(side="left")
        
        self.interfaces = get_network_interfaces()
        ip_options = [f"{i['ip']} ({i['alias']})" for i in self.interfaces] or [self.current_ip]
        self.ip_combo = ttk.Combobox(row2, values=ip_options, state="readonly", width=34)
        if ip_options:
            self.ip_combo.current(0)
        self.ip_combo.pack(side="left", padx=5)
        self.ip_combo.bind("<<ComboboxSelected>>", self._on_ip_change)

        # Port & Secret
        row3 = tk.Frame(info_card, bg="#1E2024")
        row3.pack(fill="x", pady=3)
        tk.Label(row3, text="Port :", font=("Segoe UI", 10), fg="#9CA3AF", bg="#1E2024", width=14, anchor="w").pack(side="left")
        tk.Label(row3, text=str(self.cfg.get("port", 8765)), font=("Segoe UI", 10, "bold"), fg="#00E5FF", bg="#1E2024").pack(side="left")

        row4 = tk.Frame(info_card, bg="#1E2024")
        row4.pack(fill="x", pady=3)
        tk.Label(row4, text="Code secret :", font=("Segoe UI", 10), fg="#9CA3AF", bg="#1E2024", width=14, anchor="w").pack(side="left")
        self.secret_lbl = tk.Label(row4, text=self.cfg.get("server_secret", "")[:8] + "********", font=("Consolas", 10), fg="#A78BFA", bg="#1E2024")
        self.secret_lbl.pack(side="left")

        def copy_secret():
            self.root.clipboard_clear()
            self.root.clipboard_append(self.cfg.get("server_secret", ""))
            self.log_lbl.config(text="Code secret copié dans le presse-papier Windows !", fg="#10B981")

        tk.Button(row4, text="📋 Copier", font=("Segoe UI", 8, "bold"), bg="#2E333D", fg="#00E5FF", relief="flat", padx=6, pady=1, command=copy_secret).pack(side="left", padx=10)

        # QR Code Display
        qr_frame = tk.Frame(content, bg="#1E2024", padx=15, pady=12)
        qr_frame.pack(fill="x", pady=8)
        
        tk.Label(qr_frame, text="Scannez ce QR Code depuis l'application Android :", 
                 font=("Segoe UI", 10, "bold"), fg="#E5E7EB", bg="#1E2024").pack(pady=4)

        self.qr_label = tk.Label(qr_frame, bg="#18191C", bd=2, relief="solid")
        self.qr_label.pack(pady=6)
        self._update_qr_image()

        # Autostart Option
        opt_frame = tk.Frame(content, bg="#121316")
        opt_frame.pack(fill="x", pady=4)
        
        self.autostart_var = tk.BooleanVar(value=is_autostart_enabled())
        self.autostart_chk = tk.Checkbutton(
            opt_frame, text="Démarrer automatiquement le compagnon avec Windows",
            variable=self.autostart_var, command=self._toggle_autostart,
            font=("Segoe UI", 10), fg="#E5E7EB", bg="#121316", selectcolor="#1E2024", activebackground="#121316"
        )
        self.autostart_chk.pack(anchor="w")

        # Quick Test Buttons for the 4 core actions
        test_frame = tk.LabelFrame(content, text=" Tests directs des 4 fonctions clés ", 
                                   font=("Segoe UI", 10, "bold"), fg="#E5E7EB", bg="#1E2024", padx=12, pady=10)
        test_frame.pack(fill="x", pady=8)

        btn_grid = tk.Frame(test_frame, bg="#1E2024")
        btn_grid.pack(fill="x")

        tk.Button(btn_grid, text="🎵 Lancer Spotify", font=("Segoe UI", 9, "bold"), bg="#1DB954", fg="#FFFFFF",
                  activebackground="#1AA34A", relief="flat", padx=10, pady=6, command=lambda: self._trigger("spotify_launch")).grid(row=0, column=0, padx=5, pady=4, sticky="ew")

        tk.Button(btn_grid, text="⏯️ Pause/Lecture Vidéo", font=("Segoe UI", 9, "bold"), bg="#0070F3", fg="#FFFFFF",
                  activebackground="#0060DF", relief="flat", padx=10, pady=6, command=lambda: self._trigger("video_toggle")).grid(row=0, column=1, padx=5, pady=4, sticky="ew")

        tk.Button(btn_grid, text="🎙️ Micro Discord", font=("Segoe UI", 9, "bold"), bg="#5865F2", fg="#FFFFFF",
                  activebackground="#4752C4", relief="flat", padx=10, pady=6, command=lambda: self._trigger("discord_mute")).grid(row=1, column=0, padx=5, pady=4, sticky="ew")

        tk.Button(btn_grid, text="📊 Actualiser CPU/GPU", font=("Segoe UI", 9, "bold"), bg="#7928CA", fg="#FFFFFF",
                  activebackground="#6622AA", relief="flat", padx=10, pady=6, command=lambda: self._trigger("refresh_hw")).grid(row=1, column=1, padx=5, pady=4, sticky="ew")

        btn_grid.columnconfigure(0, weight=1)
        btn_grid.columnconfigure(1, weight=1)

        # Status footer message
        self.log_lbl = tk.Label(content, text="En attente du téléphone (même Wi-Fi • autorisez le pare-feu Windows si demandé)", font=("Segoe UI", 9), fg="#9CA3AF", bg="#121316")
        self.log_lbl.pack(side="bottom", pady=4)

    def _update_qr_image(self):
        payload = generate_pairing_payload(
            self.current_ip,
            self.cfg.get("port", 8765),
            self.cfg.get("server_secret", ""),
            self.cfg.get("pc_name") or get_pc_name()
        )
        pil_img = generate_qr_image(payload, box_size=5)
        self.qr_photo = ImageTk.PhotoImage(pil_img)
        self.qr_label.configure(image=self.qr_photo)

    def _on_ip_change(self, event):
        val = self.ip_combo.get()
        if "(" in val:
            ip = val.split(" ")[0].strip()
            self.current_ip = ip
            self._update_qr_image()

    def _toggle_autostart(self):
        enable = self.autostart_var.get()
        set_autostart(enable)

    def _trigger(self, action_name):
        if self.on_action_trigger:
            res = self.on_action_trigger(action_name)
            if res and isinstance(res, dict):
                msg = res.get("message", "Action effectuée")
                self.log_lbl.config(text=f"Retour : {msg}", fg="#00E5FF")

    def hide_to_tray(self):
        self.root.withdraw()

    def show_window(self):
        self.root.deiconify()
        self.root.lift()
        self.root.focus_force()

class TrayManager:
    def __init__(self, companion_window, on_action_trigger=None):
        self.window = companion_window
        self.on_action_trigger = on_action_trigger
        self.icon = None

    def start(self):
        menu = pystray.Menu(
            pystray.MenuItem("Ouvrir Stream Deck Perso", self._show_window, default=True),
            pystray.Menu.SEPARATOR,
            pystray.MenuItem("⏯️ Pause / Lecture Vidéo", lambda: self._trigger("video_toggle")),
            pystray.MenuItem("🎵 Lancer Spotify", lambda: self._trigger("spotify_launch")),
            pystray.MenuItem("🎙️ Micro Discord", lambda: self._trigger("discord_mute")),
            pystray.Menu.SEPARATOR,
            pystray.MenuItem("Quitter", self._quit)
        )
        image = create_tray_icon_image()
        self.icon = pystray.Icon("StreamDeckPerso", image, "Stream Deck Perso Companion", menu)
        threading.Thread(target=self.icon.run, daemon=True).start()

    def _show_window(self, icon=None, item=None):
        self.window.root.after(0, self.window.show_window)

    def _trigger(self, act):
        if self.on_action_trigger:
            self.on_action_trigger(act)

    def _quit(self, icon=None, item=None):
        if self.icon:
            self.icon.stop()
        self.window.root.after(0, self.window.root.destroy)
        os._exit(0)
