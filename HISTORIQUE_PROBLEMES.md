# Historique des Problèmes Rencontrés & Correctifs (`StreamDeckPerso`)

Ce document recense de manière chronologique et technique l'ensemble des problèmes rencontrés lors du développement et du déploiement réel sur PC Windows + téléphone Android, ainsi que la cause racine exacte et le correctif mis en place pour chacun.

---

## 1. Statut bloqué sur « Connexion… » & Catalogue vide (v1.2.1 → v1.2.3)

* **Symptôme :** L'application mobile affichait indéfiniment « Connexion… » alors que le compagnon indiquait « Serveur actif », ou se connectait avec un catalogue de 0 actions sans message d'erreur clair.
* **Causes racines :**
  1. **Détection réseau faussée :** Les cartes réseau virtuelles Windows (WSL `vEthernet`, Hyper-V, Bluetooth, APIPA `169.254.x.x`) prenaient parfois le pas sur l'interface Ethernet/Wi-Fi réelle (`192.168.1.5`).
  2. **Absence de timeout WebSocket explicite :** En cas d'échec réseau ou d'IP erronée, l'état restait bloqué sur `Connexion…` et les tentatives de reconnexion se chevauchaient.
  3. **Écrasement des champs de réglages :** Lors de la frappe manuelle de l'IP/PIN dans les réglages, les mises à jour de statut écrasaient les champs en cours de saisie.
  4. **Incompatibilité de champs WebSocket (`id` vs `action_id`) :** Selon la version de l'APK, certains messages envoyaient `id`/`data` au lieu de `action_id`/`action_data`.
* **Correctifs :**
  * `companion/network_detector.py` : Filtrage natif via `psutil` excluant `VIRTUAL_KEYWORDS` (`wsl`, `vethernet`, `docker`, `hyper-v`, `bluetooth`, etc.) et priorisant Ethernet/Wi-Fi privés (`192.168.*`, `10.*`), sans lancer de fenêtre PowerShell.
  * `android_app/app/src/main/assets/www/app.js` : Ajout d'un mécanisme `connectionEpoch` anti-rebond, timeout explicite de 5 s affichant la raison exacte (`PC inaccessible`, `Code refusé`, etc.), protection `isSettingsDirty` pendant la saisie, fallback local vers `actions_catalog.json` (325 actions), et auto-découverte LAN via `GET /api/info`.
  * `companion/server.py` : Support tolérant des clés `action_id or id` et `action_data or data`, plus validation fluide du PIN `1234` et du secret 32 caractères.

---

## 2. Bouton « Micro Discord » : double activation, absence de raccourci et coupure vidéo sur Chrome

* **Symptôme :**
  1. Sans raccourci configuré au départ, le bouton Discord ne coupait pas le micro dans Discord en arrière-plan.
  2. Après un premier essai, un appui déclenchait le raccourci **deux fois** (annulant la bascule : coupé puis immédiatement réactivé).
  3. L'envoi de `Ctrl+Shift+M` (ancien raccourci par défaut) perturbait le navigateur Google Chrome pendant le visionnage d'une série et interférait avec la lecture multimédia.
* **Causes racines :**
  1. Discord ne possède pas de raccourci global actif par défaut sans configuration ou détection du KeybindStore.
  2. Double déclenchement matériel / rebond d'événement WebSocket en moins de 350 ms.
  3. `Ctrl+Maj+M` est intercepté dans Chrome (outil DevTools / raccourcis navigateur) ou entre en conflit avec l'onglet actif.
* **Correctifs (`companion/discord_controller.py` & `app.js`) :**
  * Basculement sur un raccourci dédié non conflictuel (**`Ctrl + Maj + F12`**) avec sécurité explicite bloquant tout envoi de `Ctrl+Shift+M` (`VK_CONTROL, VK_SHIFT, VK_M`).
  * Lecture dynamique du LevelDB Discord (`%APPDATA%\discord\Local Storage\leveldb`) pour repérer `TOGGLE_MUTE`.
  * Envoi matériel bas niveau (`keybd_event` avec scan codes et maintien de 60 ms) rattaché au bureau interactif `Default`, couplé à un double anti-rebond (**350 ms** côté mobile + **400 ms** côté serveur).
  * Isolation totale de Discord par rapport au contrôle vidéo Chrome/Edge (`companion/media_controller.py` via Windows GSMTC `winsdk`).

---

## 3. Bouton « Bureau » (`act_101`) inopérant

* **Symptôme :** Appuyer sur la touche « Bureau » (`Win + D`) sur le téléphone ne minimisait ni ne restaurait les fenêtres sur Windows.
* **Cause racine :** Les événements clavier envoyés depuis un processus en tâche de fond ou sans attachement explicite au bureau actif (`Default`) ni scan codes corrects pour la touche `LWIN` étaient ignorés par Explorer Windows.
* **Correctif (`companion/action_dispatcher.py` → `toggle_desktop`) :** Attachement préalable du thread à `user32.OpenDesktopW("Default", ...)` puis simulation directe `VK_LWIN` (`0x5B`) + `VK_D` (`0x44`) avec leurs scan codes matériels et relâchement propre (`KEYEVENTF_KEYUP`).

---

## 4. L'exécutable `StreamDeckPerso.exe` se lançait sans ouvrir le serveur (`Port 8765` fermé)

* **Symptôme :** En lançant manuellement `StreamDeckPerso.exe` sur le PC et en appuyant sur « Connecter » sur le téléphone, la connexion restait bloquée sur « Connexion… », alors que tout fonctionnait quand le serveur était lancé en ligne de commande via `python main_companion.py`.
* **Causes racines :**
  1. Le binaire PyInstaller est compilé avec `console=False` (`StreamDeckPerso.spec`) pour ne pas afficher de terminal noir. Sous Windows GUI sans console, `sys.stdout` et `sys.stderr` valent **`None`**.
  2. Au démarrage d'Uvicorn, son formateur de logs par défaut appelle `sys.stdout.isatty()`, provoquant un crash immédiat `AttributeError: 'NoneType' object has no attribute 'isatty'` intercepté dans la boucle `except Exception: time.sleep(2.0)` de `run_uvicorn_server`. Le port `8765` ne s'ouvrait donc jamais !
  3. Dans `companion/tray_app.py`, l'import `socket` manquait pour la fonction `update_server_status()`.
  4. Le binaire `.exe` et l'installateur de `release/` n'avaient pas été recompilés par PyInstaller après certains correctifs Python.
* **Correctifs :**
  * `main_companion.py` : Redirection sécurisée de `sys.stdout` / `sys.stderr` vers `%APPDATA%\StreamDeckPerso\companion.log` (ou `_NullStream` avec `isatty() -> False`) lorsqu'ils valent `None`, et passage explicite de `use_colors=False, log_config=None` à `uvicorn.Config`.
  * `companion/tray_app.py` : Ajout de `import socket`.
  * Recompilation complète PyInstaller (`StreamDeckPerso.spec`) + Inno Setup (`StreamDeckPerso.iss`) + vérification directe de l'écoute `0.0.0.0:8765` par `StreamDeckPerso.exe`.

---

## 5. Erreur Spotify « The Spotify application is not responding. » (PC & Stream Deck)

* **Symptôme :** En lançant Spotify depuis le PC ou depuis la touche Spotify du téléphone, une fenêtre modale Windows bloquante apparaissait : *"The Spotify application is not responding."*
* **Causes racines :**
  1. Lorsqu'un processus compagnon tournant en tâche de fond lançait `Spotify.exe` via `os.startfile(...)`, Windows démarrait Spotify sans station de fenêtre interactive (`hdesk=0`). Spotify tournait sans fenêtre GUI tout en verrouillant son mutex d'instance unique.
  2. Tout lancement ultérieur (clic sur le raccourci ou appui téléphone) envoyait un message IPC à l'instance fantôme sans interface, expirait au bout de 5 secondes et affichait *"The Spotify application is not responding."*
  3. L'accélération matérielle GPU double-carte (Intel UHD + GTX 1650) aggravait les blocages CEF au démarrage.
* **Correctifs (`companion/spotify_controller.py`) :**
  * Détection préalable des fenêtres Spotify réelles sur le bureau utilisateur via `user32.OpenDesktopW("Default", ...)` + `EnumDesktopWindows` (avec réinitialisation `SetLastError(0)` pour éviter l'erreur Win32 `122` sous `pywin32` liée à `psutil`).
  * Si des processus Spotify existent sans aucune fenêtre visible (zombies), arrêt propre (`taskkill /F /IM Spotify.exe` avec `CREATE_NO_WINDOW`) avant relance.
  * Lancement garanti dans la session interactive utilisateur (`WinSta0\Default`) via tâche planifiée interactive (`schtasks /create ... /it`, `/run`, puis `/delete` sans fenêtre console).
  * Si Spotify est déjà ouvert, restauration et mise au premier plan propre via `AttachThreadInput` + `SW_RESTORE` + `SetForegroundWindow`.

---

## 6. Clignotements de fenêtres PowerShell sur le bureau

* **Symptôme :** Certaines opérations de diagnostic/lancement pouvaient faire apparaître brièvement une console PowerShell ou CMD.
* **Correctif :** Suppression de tout appel PowerShell visible au profit des API natives Python (`psutil`, `winreg`, `pycaw`, `winsdk`, `pywin32`) et utilisation systématique du flag Win32 `CREATE_NO_WINDOW = 0x08000000` sur chaque `subprocess.run`.

---

## 7. Refonte Ergonomique Mobile v1.3.0 & Mode Plein Écran « Pure Deck »

* **Améliorations apportées :**
  * Passage à une grille matérielle stricte `1:1` (Portrait et Paysage) calculée dynamiquement via `ResizeObserver`.
  * En-tête minimaliste, tiroir d'édition tactile **Bottom Sheet**, profils/pages par swipe horizontal et dossiers imbriqués.
  * Pont natif Android `AndroidBridge` dans `MainActivity.java` pour retour haptique matériel instantané (`HapticFeedbackConstants` / `VibrationEffect`) et bascule plein écran système complète (`WindowInsetsControllerCompat`) avec double protection contre les sorties accidentelles (`2× Quitter` + glissement depuis le bord supérieur).

---

## 8. Portabilité universelle « Prêt à l'emploi sur tout PC & Téléphone » (v1.3.1)

* **Problèmes identifiés pour un utilisateur tiers :**
  1. L'application mobile utilisait par défaut l'IP `192.168.1.5` et ne testait que 7 IP fixes dans `autoDiscoverPC()`.
  2. Le libellé GPU côté mobile forçait `"GeForce GTX 1650"` au lieu du GPU réel du PC, et le GPU intégré renvoyait une valeur fixe (`3.5%`).
  3. Le log d'erreur fatal de `main_companion.py` écrivait vers `d:\StreamDeckPerso\startup_debug.log` (inexistant chez un tiers), `StreamDeckPerso.iss` utilisait des chemins absolus, et un double lancement de l'`.exe` pouvait créer deux processus en conflit sur le port `8765`.
* **Correctifs :**
  * **Découverte LAN zéro-configuration :** Ajout d'un répondeur UDP sur le port `8766` côté Windows (`main_companion.py`) couplé à `AndroidBridge.discoverPcAsync` côté Android (`MainActivity.java`) qui associe broadcast UDP + scan parallèle du sous-réseau Wi-Fi `/24` du téléphone dès le premier lancement (`localStorage` vierge) ou en cas de changement d'IP DHCP.
  * **Télémétrie matérielle universelle :** `HardwareMonitor` lit désormais dynamiquement les cartes Intel / AMD / NVIDIA via le registre Windows et `win32pdh.AddEnglishCounter` (valide dans toutes les langues Windows), et `app.js` affiche le vrai nom de carte envoyé par le compagnon.
  * **Robustesse PC :** Mutex Windows instance unique (`Local\StreamDeckPersoCompanionMutex`), logs centralisés dans `%APPDATA%\StreamDeckPerso`, presse-papiers natif `win32clipboard` (suppression de l'appel `powershell.exe`), et raccourci bureau coché par défaut dans `StreamDeckPerso.iss`.

