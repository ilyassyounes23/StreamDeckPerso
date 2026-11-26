# StreamDeckPerso — Télécommande Tactile Android & Compagnon Windows

**StreamDeckPerso** transforme votre téléphone Android en véritable contrôleur matériel **Stream Deck** connecté en temps réel par WebSocket/HTTP à un compagnon léger Windows (sans dépendance cloud ni raccourci clavier instable pour l'audio/média).

---

## Architecture du Projet

1. **Compagnon Windows (`main_companion.py`, `companion/`)**
   - Serveur **FastAPI + Uvicorn** sur le port `8765` (WebSocket `/ws` + API REST `/api/*`).
   - **Télémétrie matérielle** (`hardware_monitor.py`) : CPU, Dual GPU (`NVIDIA NVML` + `Intel UHD`), VRAM et historique temps réel.
   - **Contrôle Média natif GSMTC** (`media_controller.py`) : Pause/Lecture fiable sur Chrome/Edge en arrière-plan via `winsdk`.
   - **Contrôle Audio Windows CoreAudio** (`audio_controller.py`) : Volume +/- et Muet via `pycaw`.
   - **Contrôle Discord** (`discord_controller.py`) : Lecture dynamique du raccourci Discord global (`Ctrl+Maj+F12` ou config LevelDB) et envoi bas niveau sans interférer avec Chrome.
   - **Lanceur Spotify interactif** (`spotify_controller.py`) : Lancement garanti sur `WinSta0\Default` (`schtasks /it`) et mise au premier plan propre via `EnumDesktopWindows` + `AttachThreadInput`.
   - **Interface Tray Windows** (`tray_app.py`) : QR Code d'appairage, sélecteur d'IP LAN filtrant les cartes virtuelles (WSL/Hyper-V), démarrage automatique.
   - **Catalogue de 325 actions** (`actions_catalog.json`).

2. **Application Android (`android_app/` — v1.3.0)**
   - Interface hybride **WebView matérielle** (`MainActivity.java` + `assets/www/`).
   - **Design matériel Stream Deck** : Châssis sombre mat, alvéoles encastrées et touches strictement **carrées `1:1`** (Portrait `3×4`/`3×5` et Paysage `4×3`/`5×3`).
   - **Sensations tactiles & haptique native** (`AndroidBridge.triggerHaptic`) + animations physiques d'enfoncement au toucher.
   - **Swipe fluide & Profils/Dossiers** : Navigation par glissement horizontal entre pages, indicateurs LED, dossiers hiérarchiques et éditeur **Bottom Sheet** tactile.
   - **Mode Plein Écran Immersif « Pure Deck »** : Masquage complet de l'UI et des barres système Android (`WindowInsetsControllerCompat`) avec sortie sécurisée anti-appui accidentel (double-tap dans le coin ou balayage depuis le haut).

---

## Installation & Connexion Rapide

1. **Côté PC** : Lancez `release/StreamDeckPerso-Setup.exe` (ou `python main_companion.py`). Attendez ~5 secondes que le voyant du compagnon passe au vert **`● Serveur Actif`**.
2. **Côté Téléphone** : Installez `release/StreamDeckPerso.apk` sur votre téléphone Android connecté au **même réseau Wi-Fi** que votre PC.
3. **Appairage par défaut** :
   - **IP** : Adresse LAN du PC (ex. `192.168.1.5`)
   - **Port** : `8765`
   - **Code PIN** : `1234` (ou code secret / QR code du compagnon)

---

## Historique détaillé des problèmes rencontrés et solutions

Consultez le journal technique complet dans [HISTORIQUE_PROBLEMES.md](HISTORIQUE_PROBLEMES.md) qui documente tous les blocages rencontrés durant le développement (connexion WebSocket, Discord vs Chrome, lancement de l'`.exe` sans console, blocage Spotify *not responding*, mode plein écran) ainsi que leurs causes racines et correctifs exacts.

---

## Compilation locale

### Compagnon Windows (.exe + Installateur)
```powershell
.venv\Scripts\pyinstaller.exe StreamDeckPerso.spec --noconfirm
# Puis compilation Inno Setup via StreamDeckPerso.iss
```

### Application Android (.apk)
*Créez un fichier local `android_app/signing.properties` (ignoré par Git) contenant `storeFile`, `storePassword`, `keyAlias`, `keyPassword`, puis :*
```powershell
cd android_app
..\tools\gradle-8.5\bin\gradle.bat assembleRelease
```
