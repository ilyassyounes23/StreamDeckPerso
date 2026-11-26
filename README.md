# StreamDeckPerso — Télécommande Tactile Android & Compagnon Windows

**StreamDeckPerso** transforme n'importe quel téléphone Android en véritable contrôleur matériel **Stream Deck** connecté en temps réel par Wi-Fi à un compagnon Windows autonome (sans compte cloud, sans Python requis pour l'utilisateur final).

---

## Installation Prête à l'Emploi (Tout PC Windows + Tout Téléphone Android)

1. **Installer sur PC Windows :**
   - Téléchargez et exécutez [`release/StreamDeckPerso-Setup.exe`](release/StreamDeckPerso-Setup.exe).
   - Lancez **Stream Deck Perso** depuis le bureau.
   - *Au tout premier démarrage :* acceptez la fenêtre du **Pare-feu Windows** (*Autoriser l'accès* sur votre réseau) pour que votre téléphone puisse joindre le PC. Attendez ~5 secondes que le voyant passe au vert **`● Serveur Actif`**.

2. **Installer sur Android :**
   - Téléchargez et installez [`release/StreamDeckPerso.apk`](release/StreamDeckPerso.apk) sur votre téléphone Android (connecté au **même Wi-Fi** que le PC).
   - Ouvrez l'application : elle **détecte et se connecte automatiquement** au PC (Broadcast UDP + scan du réseau local Wi-Fi, PIN par défaut `1234`).
   - *(Si votre box Wi-Fi bloque la découverte automatique, entrez simplement l'adresse IP et le port `8765` affichés sur la fenêtre du compagnon PC dans **Réglages**.)*

---

## Fonctionnalités Clés

* **Style Matériel Stream Deck v1.3.1 (« Pure Deck »)** : Touches strictement **carrées `1:1`** en mode Portrait (`3×4` ou `3×5`) comme en Paysage (`4×3` ou `5×3`), avec enfoncement tactile immédiat et retour haptique natif Android.
* **Mode Plein Écran Immersif** : Masque en-tête, onglets, télémétrie et barres système Android tout en respectant les encoches (`2× Quitter` en haut à droite ou glissement depuis le bord supérieur pour sortir sans erreur).
* **Navigation & Édition Tactile** : Swipe horizontal fluide entre pages, dossiers imbriqués avec touche `Retour`, multi-profils et tiroir **Bottom Sheet** pour personnaliser icône, couleur, libellé ou action.
* **Contrôles Windows natifs & Télémétrie universelle** :
  - **Pause/Lecture Vidéo Chrome/Edge** en arrière-plan (API Windows GSMTC).
  - **Volume +/- & Sourdine Windows** précis via CoreAudio (`pycaw`).
  - **Micro / Casque Discord** en arrière-plan (`Ctrl+Maj+F12` sans perturber le navigateur).
  - **Lancement & Focus Spotify** garanti dans la session interactive (`WinSta0\Default`).
  - **Bascule Bureau (`Win+D`)** & **325 actions** prêtes à l'emploi.
  - **Monitoring CPU / GPU universel** : nom du processeur et des cartes graphiques (NVIDIA NVML, AMD Radeon ou Intel via compteurs PDH multilingues) lus dynamiquement sur chaque PC.

---

## Architecture du Dépôt

* `main_companion.py` — Point d'entrée Windows (Uvicorn + répondeur découverte UDP `8766` + mutex instance unique + Tray Tkinter).
* `companion/` — Contrôleurs modulaires (`server.py`, `action_dispatcher.py`, `hardware_monitor.py`, `media_controller.py`, `audio_controller.py`, `discord_controller.py`, `spotify_controller.py`, `network_detector.py`, `tray_app.py`, `config.py`, `qr_manager.py`).
* `actions_catalog.json` — Catalogue des 325 actions PC.
* `android_app/` — Projet Android complet (`MainActivity.java` avec `AndroidBridge` haptique, plein écran immersif et découverte LAN native + interface WebView dans `app/src/main/assets/www/`).
* `release/` — Installateur Windows `StreamDeckPerso-Setup.exe` et application `StreamDeckPerso.apk`.
* `HISTORIQUE_PROBLEMES.md` — Journal technique complet des problèmes rencontrés et de leurs correctifs.

---

## Compiler depuis les sources (Développeurs)

### Compagnon Windows
```powershell
python -m venv .venv
.venv\Scripts\pip install -r requirements.txt
.venv\Scripts\pyinstaller.exe StreamDeckPerso.spec --noconfirm
# Compiler ensuite StreamDeckPerso.iss avec Inno Setup 6
```

### Application Android (.apk)
1. Configurez le SDK Android dans `android_app/local.properties` (`sdk.dir=...`).
2. Pour une release signée, créez `android_app/signing.properties` (non suivi par Git) avec `storeFile`, `storePassword`, `keyAlias`, `keyPassword`.
3. Exécutez :
```powershell
cd android_app
gradle assembleRelease
```
