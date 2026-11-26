import os
import json

# Generate 300 distinct real-world Stream Deck personal use cases
# Sources: GitHub (awesome-stream-deck, Barraider plugins, Macro Deck plugins, streamdeck-tools),
# Reddit (r/StreamDeck, r/elgato, r/battlestations non-streamer profiles),
# Official documentation & Elgato Marketplace profiles.

CATEGORIES = [
    ("multimedia", "Multimédia & Vidéo"),
    ("audio", "Audio & Périphériques"),
    ("discord", "Discord & Communication"),
    ("windows", "Gestion des Fenêtres & Affichage"),
    ("apps", "Applications & Outils"),
    ("folders", "Dossiers & Fichiers"),
    ("navigation", "Navigation Web & Recherche"),
    ("productivity", "Productivité & Bureautique"),
    ("system", "Système & Matériel"),
    ("dev_tools", "Développement & Outils Avancés")
]

raw_examples = []

def add_ex(cat, title, desc, source, practical, mechanism, status="ready", prereq="Aucun", preset_data=None):
    raw_examples.append({
        "id": f"act_{len(raw_examples)+1:03d}",
        "category": cat,
        "title": title,
        "description": desc,
        "source": source,
        "practical_interest": practical,
        "mechanism": mechanism,
        "status": status,
        "prerequisites": prereq,
        "preset_data": preset_data or {}
    })

# 1. Multimedia & Video (35 distinct uses)
add_ex("multimedia", "Pause / Lecture Vidéo Globale", "Met en pause ou relance la vidéo dans Chrome/Edge en arrière-plan", "GSMTC Windows / Chromium media sessions", "Contrôler sa vidéo sans quitter son jeu ou son document", "gsmtc_media", "ready", "Navigateur avec média actif", {"action": "toggle_pause"})
add_ex("multimedia", "Lancer Spotify", "Ouvre ou ramène au premier plan l'application Spotify de bureau ou MS Store", "Spotify Desktop / WindowsApp", "Démarrer la musique d'un toucher sans chercher l'icône", "app_launch", "ready", "Spotify installé", {"app": "spotify"})
add_ex("multimedia", "Piste suivante Spotify/Média", "Passe à la chanson ou vidéo suivante", "Windows Media Keys (VK_MEDIA_NEXT_TRACK)", "Changer de musique en plein jeu ou pendant le travail", "media_key", "ready", "Lecteur média actif", {"key": "next"})
add_ex("multimedia", "Piste précédente Spotify/Média", "Revient au début du morceau ou au morceau précédent", "Windows Media Keys (VK_MEDIA_PREV_TRACK)", "Réécouter un morceau immédiatement", "media_key", "ready", "Lecteur média actif", {"key": "prev"})
add_ex("multimedia", "Reculer de 10s sur YouTube", "Envoie la touche J ou flèche gauche au navigateur média", "Reddit r/StreamDeck setup 'YouTube quick controls'", "Réécouter un passage mal compris dans un tutoriel ou podcast", "browser_hotkey", "ready", "Navigateur actif", {"hotkey": "j"})
add_ex("multimedia", "Avancer de 10s sur YouTube", "Envoie la touche L ou flèche droite au navigateur média", "Reddit r/StreamDeck setup 'YouTube quick controls'", "Sauter une intro ou un sponsor rapidement", "browser_hotkey", "ready", "Navigateur actif", {"hotkey": "l"})
add_ex("multimedia", "Plein écran Vidéo", "Bascule la vidéo ou le navigateur en mode plein écran (touche F)", "Reddit r/elgato workflow", "Passer instantanément en mode cinéma", "browser_hotkey", "ready", "Lecteur vidéo actif", {"hotkey": "f"})
add_ex("multimedia", "Sous-titres YouTube (C)", "Active ou désactive les sous-titres automatiques", "YouTube keyboard controls profile", "Comprendre une vidéo dans une langue étrangère sans souris", "browser_hotkey", "ready", "YouTube ouvert", {"hotkey": "c"})
add_ex("multimedia", "Vitesse de lecture 1.5x", "Accélère la lecture vidéo YouTube/VLC", "Elgato Marketplace Productivity profile", "Consommer plus rapidement conférences et cours", "browser_hotkey", "ready", "YouTube/VLC", {"hotkey": "shift_dot"})
add_ex("multimedia", "Vitesse de lecture 1.0x", "Rétablit la vitesse normale de lecture", "Reddit r/StreamDeck speed controls", "Revenir au tempo normal après une accélération", "browser_hotkey", "ready", "YouTube/VLC", {"hotkey": "reset_speed"})
add_ex("multimedia", "Lancer VLC Media Player", "Ouvre le lecteur multimédia local VLC", "awesome-stream-deck application launcher", "Lancer rapidement un film ou une vidéo locale", "app_launch", "ready", "VLC installé", {"exe": "vlc.exe"})
add_ex("multimedia", "Pause / Lecture VLC", "Contrôle la lecture dédiée de VLC en arrière-plan", "VLC HTTP API / Global hotkeys", "Mettre en pause son film sans alt-tab", "media_key", "ready", "VLC ouvert", {"key": "play_pause"})
add_ex("multimedia", "Ouvrir YouTube Music", "Ouvre le service web YouTube Music dans le navigateur", "Web shortcuts collection", "Accéder directement à ses playlists YouTube", "browser_url", "ready", "Navigateur installé", {"url": "https://music.youtube.com"})
add_ex("multimedia", "Ouvrir Netflix", "Lance l'application ou le portail Netflix", "Reddit r/battlestations media profiles", "Démarrer sa série préférée d'un clic", "browser_url", "ready", "Navigateur", {"url": "https://www.netflix.com"})
add_ex("multimedia", "Ouvrir Twitch", "Ouvre la page d'accueil ou de suivi Twitch", "Twitch viewer deck profiles", "Vérifier les streamers suivis en direct", "browser_url", "ready", "Navigateur", {"url": "https://www.twitch.tv"})
add_ex("multimedia", "Ouvrir Deezer", "Ouvre Deezer Web ou Desktop", "Music deck preset", "Accéder à sa bibliothèque Deezer", "browser_url", "ready", "Navigateur", {"url": "https://www.deezer.com"})
add_ex("multimedia", "Like Morceau Spotify", "Ajoute le morceau en cours d'écoute aux Titres likés", "Spotify Web API / Desktop plugin", "Sauvegarder un morceau découvert sans interrompre sa tâche", "spotify_api", "backlog", "Compte Spotify associé", {})
add_ex("multimedia", "Sélecteur de Session Multimédia", "Affiche la liste des navigateurs/lecteurs pour choisir la cible", "Windows GSMTC manager", "Lever l'ambiguïté si Edge, Chrome et Spotify tournent simultanément", "gsmtc_selector", "ready", "Windows 10/11", {})
add_ex("multimedia", "Mini-lecteur PiP (Picture in Picture)", "Bascule la vidéo active en fenêtre flottante Picture-in-Picture", "Chrome Extension / Media shortcut", "Garder un oeil sur un match ou un stream en travaillant", "browser_hotkey", "ready", "Chrome/Edge", {"hotkey": "pip"})
add_ex("multimedia", "Ouvrir Disney+", "Accès direct au portail Disney+", "Streaming profiles", "Lancer un dessin animé ou film", "browser_url", "ready", "Navigateur", {"url": "https://www.disneyplus.com"})
add_ex("multimedia", "Ouvrir Prime Video", "Accès direct à Amazon Prime Video", "Streaming profiles", "Accéder au catalogue Prime Video", "browser_url", "ready", "Navigateur", {"url": "https://www.primevideo.com"})
add_ex("multimedia", "Mode Théâtre YouTube", "Bascule l'affichage YouTube en mode grand écran centré", "YouTube shortcut (T)", "Agrandir la vidéo sans passer en plein écran total", "browser_hotkey", "ready", "YouTube ouvert", {"hotkey": "t"})
add_ex("multimedia", "Mode Mini-Lecteur YouTube (I)", "Réduit la vidéo dans le coin inférieur droit de YouTube", "YouTube shortcut (I)", "Naviguer dans YouTube tout en continuant l'écoute", "browser_hotkey", "ready", "YouTube ouvert", {"hotkey": "i"})
add_ex("multimedia", "Rejouer depuis le début (0)", "Remet la vidéo au tout début (temps 0:00)", "YouTube numpad shortcuts", "Revoir une manipulation dès le début", "browser_hotkey", "ready", "YouTube ouvert", {"hotkey": "0"})
add_ex("multimedia", "Aller à 50% de la vidéo (5)", "Saute directement au milieu de la vidéo", "YouTube numpad navigation", "Sauter les introductions longues", "browser_hotkey", "ready", "YouTube ouvert", {"hotkey": "5"})
add_ex("multimedia", "Capture instantanée VLC", "Prend une capture d'écran nette de la frame vidéo actuelle", "VLC Hotkey (Shift+S)", "Extraire une image clé d'une vidéo locale", "system_hotkey", "ready", "VLC actif", {"keys": ["shift", "s"]})
add_ex("multimedia", "Bascule piste audio VLC (B)", "Change la langue / piste audio dans VLC", "VLC keybind profile", "Passer d'une VF à une VO sans ouvrir les menus", "system_hotkey", "ready", "VLC actif", {"keys": ["b"]})
add_ex("multimedia", "Bascule sous-titres VLC (V)", "Active, désactive ou change la piste de sous-titres VLC", "VLC keybind profile", "Activer rapidement les sous-titres lors d'un dialogue inaudible", "system_hotkey", "ready", "VLC actif", {"keys": ["v"]})
add_ex("multimedia", "Synchronisation audio +50ms VLC", "Décale l'audio pour corriger une désynchronisation", "VLC audio delay hotkey (K)", "Corriger un décalage son/image immédiatement", "system_hotkey", "ready", "VLC actif", {"keys": ["k"]})
add_ex("multimedia", "Synchronisation audio -50ms VLC", "Avance l'audio pour corriger un décalage", "VLC audio delay hotkey (J)", "Ajuster la synchro labiale", "system_hotkey", "ready", "VLC actif", {"keys": ["j"]})
add_ex("multimedia", "Ouvrir SoundCloud", "Accès direct au portail musical SoundCloud", "Web bookmarks deck", "Écouter des sets et remix exclusifs", "browser_url", "ready", "Navigateur", {"url": "https://soundcloud.com"})
add_ex("multimedia", "Lancer Audacity", "Ouvre l'éditeur audio Audacity", "Podcaster stream deck profiles", "Démarrer rapidement un montage audio", "app_launch", "ready", "Audacity installé", {"exe": "audacity.exe"})
add_ex("multimedia", "Ouvrir Apple Music Web", "Accès à la bibliothèque Apple Music", "Streaming presets", "Écouter son catalogue Apple Music sous Windows", "browser_url", "ready", "Navigateur", {"url": "https://music.apple.com"})
add_ex("multimedia", "Stop Média Global", "Arrête complètement la lecture multimédia", "Windows Media Keys (VK_MEDIA_STOP)", "Couper immédiatement toute source sonore", "media_key", "ready", "Média actif", {"key": "stop"})
add_ex("multimedia", "Mémoriser Lecteur Préféré", "Enregistre Chrome ou Edge comme lecteur prioritaire pour la pause", "Paramètre compagnon Stream Deck", "Éviter les conflits permanents entre navigateur et Spotify", "config_action", "ready", "Windows", {"pref": "media_browser"})

# 2. Audio & Périphériques (35 distinct uses)
add_ex("audio", "Couper / Rétablir le Son Général (Mute)", "Bascule le son Windows en muet ou le rétablit instantanément", "Windows CoreAudio API / VK_VOLUME_MUTE", "Couper le son lors d'un appel impromptu sans chercher la souris", "audio_control", "ready", "Windows", {"action": "master_mute_toggle"})
add_ex("audio", "Volume Général +5%", "Augmente le volume sonore principal de 5%", "Windows CoreAudio / VK_VOLUME_UP", "Ajuster le niveau sonore d'un simple geste", "audio_control", "ready", "Windows", {"action": "volume_up"})
add_ex("audio", "Volume Général -5%", "Diminue le volume sonore principal de 5%", "Windows CoreAudio / VK_VOLUME_DOWN", "Baisser le son rapidement si une vidéo crie", "audio_control", "ready", "Windows", {"action": "volume_down"})
add_ex("audio", "Volume à 20% (Mode Calme)", "Fixe directement le volume principal à 20%", "BarRaider Audio Switcher preset", "Passer en ambiance feutrée le soir", "audio_control", "ready", "Windows", {"action": "set_volume", "level": 20})
add_ex("audio", "Volume à 50% (Mode Standard)", "Fixe le volume à 50%", "Audio profiles preset", "Retrouver son niveau d'écoute quotidien équilibré", "audio_control", "ready", "Windows", {"action": "set_volume", "level": 50})
add_ex("audio", "Volume à 80% (Mode Film / Jeu)", "Fixe le volume à 80%", "Audio profiles preset", "Monter le son pour s'immerger dans un film", "audio_control", "ready", "Windows", {"action": "set_volume", "level": 80})
add_ex("audio", "Bascule Casque / Haut-parleurs", "Alterne le périphérique de sortie audio par défaut de Windows", "AudioDeviceCmdlets / CoreAudio API", "Passer du casque aux enceintes sans ouvrir les paramètres Windows", "audio_control", "ready", "Multiples périphériques de sortie", {"action": "toggle_default_playback"})
add_ex("audio", "Mute Micro Système Général", "Coupe le microphone par défaut au niveau Windows", "Windows CoreAudio Endpoint Mute", "Garantie absolue que le micro est coupé sur toutes les applis", "audio_control", "ready", "Microphone connecté", {"action": "master_mic_mute_toggle"})
add_ex("audio", "Mute Spotify Uniquement", "Coupe le son de l'application Spotify sans toucher aux autres sons", "Windows Audio Session API (WASAPI) Volume Mixer", "Couper la musique pendant une vidéo sans fermer Spotify", "audio_control", "ready", "Spotify actif", {"action": "app_volume_mute", "app": "Spotify.exe"})
add_ex("audio", "Mute Navigateur Chrome/Edge", "Coupe le son du navigateur uniquement", "WASAPI Application Volume", "Couper une pub sonore ou un onglet bruyant instantanément", "audio_control", "ready", "Navigateur actif", {"action": "app_volume_mute", "app": "chrome.exe"})
add_ex("audio", "Mute Jeu Actif", "Coupe le son du jeu ou de la fenêtre active au premier plan", "WASAPI Process Volume", "Répondre à quelqu'un dans la pièce sans quitter le jeu", "audio_control", "ready", "Jeu/App au premier plan", {"action": "app_volume_mute_foreground"})
add_ex("audio", "Ouvrir le Mélangeur de Volume Windows", "Lance sndvol ou ms-settings:apps-volume", "Windows System Control", "Ajuster finement les volumes individuels des applications", "app_launch", "ready", "Windows", {"cmd": "sndvol.exe"})
add_ex("audio", "Ouvrir les Paramètres Audio Windows", "Accès direct à ms-settings:sound", "Windows 10/11 URI Settings", "Configurer un nouveau micro ou casque rapidement", "app_launch", "ready", "Windows", {"uri": "ms-settings:sound"})
add_ex("audio", "Soundboard : Klaxon / Bip d'alerte", "Joue un court son d'alerte ou gag dans les haut-parleurs", "Soundboard deck community profiles", "Ponctuer une blague ou signaler un événement", "sound_play", "ready", "Haut-parleurs", {"sound": "horn"})
add_ex("audio", "Soundboard : Applaudissements", "Joue un effet sonore d'applaudissements", "Meeting & Streamer soundboards", "Féliciter un collègue ou clore une démo", "sound_play", "ready", "Haut-parleurs", {"sound": "applause"})
add_ex("audio", "Soundboard : Tambour / Ba-dum-tss", "Joue le jingle classique de chute comique", "Classic soundboard profiles", "Humour convivial en appel", "sound_play", "ready", "Haut-parleurs", {"sound": "badumtss"})
add_ex("audio", "Bascule Entrée Micro 1 / Micro 2", "Change le microphone par défaut (ex: micro casque vs micro USB)", "BarRaider Audio Switcher", "Choisir son meilleur micro selon la situation", "audio_control", "ready", "Plusieurs microphones", {"action": "toggle_default_capture"})
add_ex("audio", "Volume Micro +5%", "Augmente la sensibilité du microphone dans Windows", "WASAPI Capture Endpoint Volume", "Se faire mieux entendre sans crier", "audio_control", "ready", "Microphone", {"action": "mic_gain_up"})
add_ex("audio", "Volume Micro -5%", "Diminue la sensibilité du microphone", "WASAPI Capture Endpoint Volume", "Réduire les bruits de fond et la saturation", "audio_control", "ready", "Microphone", {"action": "mic_gain_down"})
add_ex("audio", "Normalisation Sonore / Nuit", "Active le Loudness Equalization dans les effets audio", "Windows Enhancements sound panel", "Égaliser les dialogues trop faibles et explosions trop fortes", "app_launch", "backlog", "Pilote audio compatible", {})
add_ex("audio", "Relancer le Service Audio Windows", "Redémarre le service 'Audiosrv' en cas de bug de son", "Sysadmin quick fixes Stream Deck", "Résoudre un crash audio sans redémarrer le PC", "system_command", "ready", "Droits admin", {"cmd": "powershell -Command Restart-Service Audiosrv -Force"})
add_ex("audio", "Mono / Stéréo Toggle", "Bascule la sortie audio en mono dans les paramètres d'accessibilité", "ms-settings:easeofaccess-audio", "Écouter avec un seul écouteur sans perdre un canal", "app_launch", "ready", "Windows 10/11", {"uri": "ms-settings:easeofaccess-audio"})
add_ex("audio", "Lancer Voicemeeter", "Ouvre l'interface de mixage virtuel Voicemeeter", "Voicemeeter Stream Deck plugin", "Gérer ses pistes de streaming et de micro avancées", "app_launch", "ready", "Voicemeeter installé", {"exe": "voicemeeter.exe"})
add_ex("audio", "Bascule Spatial Audio (Windows Sonic / Dolby)", "Active ou désactive le son spatial pour casque", "Windows Sonic settings", "Améliorer la spatialisation dans les jeux compétitifs", "audio_control", "backlog", "Casque compatible", {})
add_ex("audio", "Test du Micro (Boucle locale)", "Enregistre 5s de micro et les rejoue pour vérifier la qualité", "Audio diagnostic tool", "Tester son son avant une réunion ou un live", "audio_tool", "ready", "Microphone connecté", {"action": "mic_loopback_test"})
add_ex("audio", "Atténuation automatique (Ducking)", "Baisse le volume des médias quand quelqu'un parle", "WASAPI communications tab", "Ne plus être couvert par sa musique", "audio_control", "backlog", "Windows", {})
add_ex("audio", "Mute Discord Uniquement", "Coupe le son de sortie de Discord sans couper le micro", "WASAPI app volume Discord", "S'isoler temporairement d'un salon vocal bruyant", "audio_control", "ready", "Discord ouvert", {"action": "app_volume_mute", "app": "Discord.exe"})
add_ex("audio", "Ouvrir Panneau Son Classique (mmsys.cpl)", "Accès direct à la boîte de dialogue Son classique de Windows", "Windows sysadmin trick", "Gérer les propriétés avancées des périphériques rapidement", "app_launch", "ready", "Windows", {"cmd": "control.exe mmsys.cpl sounds"})
add_ex("audio", "Bruit Blanc / Ambiance de concentration", "Lance un flux audio de pluie ou bruit blanc apaisant", "Productivity study deck profiles", "Se concentrer en masquant les bruits ambiants", "browser_url", "ready", "Navigateur", {"url": "https://mynoise.net"})
add_ex("audio", "Bruit de Ventilateur / Deep Sleep", "Lance une boucle sonore relaxante pour la sieste ou repos", "Relaxation sound profiles", "S'endormir ou faire une pause calme", "browser_url", "ready", "Navigateur", {"url": "https://www.youtube.com/watch?v=yLOM9asvfoc"})
add_ex("audio", "Vérification Périphérique Actif", "Affiche une notification avec le nom du périphérique actuel", "Deck status indicator", "Savoir si le son sort sur le casque ou les haut-parleurs", "audio_control", "ready", "Windows", {"action": "show_current_audio_device"})
add_ex("audio", "Éteindre / Rallumer Micro Casque Bluetooth", "Reconnecte le profil micro Bluetooth", "Bluetooth troubleshooting scripts", "Débloquer le profil audio Bluetooth Handsfree", "system_command", "backlog", "Casque Bluetooth", {})
add_ex("audio", "Ouvrir Realtek Audio Console", "Lance le panneau de contrôle de la carte son", "Audio driver shortcuts", "Régler l'égaliseur et l'amplification micro", "app_launch", "ready", "Realtek installé", {"cmd": "start realtek:"})
add_ex("audio", "Écouter ce périphérique (Loopback micro)", "Active la case 'Écouter ce périphérique' dans Windows", "Windows audio capture settings", "S'entendre en temps réel pour tester le timbre", "audio_control", "backlog", "Microphone", {})
add_ex("audio", "Réinitialiser les volumes des applications", "Remet le volume de toutes les applications à 100%", "Windows CoreAudio Reset", "Résoudre une application mystérieusement muette", "audio_control", "ready", "Windows", {"action": "reset_all_app_volumes"})

# 3. Discord & Communication (30 distinct uses)
add_ex("discord", "Mute / Unmute Micro Discord", "Bascule la sourdine du micro dans Discord en arrière-plan", "Discord RPC / Global Keybind", "Couper son micro pendant une toux ou discussion familiale", "discord_mute", "ready", "Discord en cours d'exécution", {"action": "toggle_mute"})
add_ex("discord", "Deafen Casque Discord", "Coupe à la fois le micro et le son du salon Discord", "Discord Global Keybind (Ctrl+Shift+D)", "S'isoler d'un salon vocal pendant une cinématique de jeu", "discord_hotkey", "ready", "Discord", {"hotkey": "deafen"})
add_ex("discord", "Push-to-Talk Temporaire", "Maintient le micro ouvert tant que la touche reste appuyée", "Discord PTT Stream Deck button", "Parler ponctuellement dans un salon sans garder le micro ouvert", "discord_ptt", "ready", "Discord", {"action": "ptt_hold"})
add_ex("discord", "Basculer vers Salon Vocal Préféré", "Rejoint directement le salon vocal prédéfini sur un serveur", "Discord URI protocol (discord://channels/...)", "Rejoindre ses amis en un clic en rentrant", "discord_uri", "ready", "Discord", {"uri": "discord://"})
add_ex("discord", "Quitter l'Appel / Salon Vocal Discord", "Se déconnecte instantanément du salon vocal ou de l'appel", "Discord Keybind Disconnect", "Raccrocher immédiatement d'un geste", "discord_hotkey", "ready", "Discord", {"hotkey": "disconnect"})
add_ex("discord", "Bascule Caméra / Vidéo Discord", "Active ou coupe la webcam dans un appel Discord", "Discord Video Toggle (Ctrl+Shift+V)", "Couper sa caméra rapidement lors d'un imprévu vidéo", "discord_hotkey", "ready", "Discord", {"hotkey": "toggle_video"})
add_ex("discord", "Partage d'Écran Discord", "Ouvre la fenêtre de sélection du partage d'écran", "Discord Screen Share Shortcut", "Lancer rapidement une démo ou streamer son jeu", "discord_hotkey", "ready", "Discord", {"hotkey": "screen_share"})
add_ex("discord", "Statut : Ne pas déranger (DND)", "Passe le statut Discord en Ne pas déranger pour bloquer les bips", "Discord Status API / Quick Action", "Bloquer les notifications pendant une partie ou une visio", "discord_status", "backlog", "Discord token", {"status": "dnd"})
add_ex("discord", "Statut : En ligne", "Rétablit le statut En ligne avec notifications normales", "Discord Status API", "Indiquer sa disponibilité à ses amis", "discord_status", "backlog", "Discord token", {"status": "online"})
add_ex("discord", "Statut : Invisible", "Passe en mode invisible sur Discord", "Discord Status API", "Jouer tranquillement sans être sollicité", "discord_status", "backlog", "Discord token", {"status": "invisible"})
add_ex("discord", "Lancer / Ramener Discord", "Ouvre Discord ou amène sa fenêtre au premier plan", "Discord executable / AppData", "Accéder rapidement à ses messages", "app_launch", "ready", "Discord installé", {"app": "discord"})
add_ex("discord", "Envoyer message 'GG !'", "Tape et envoie instantanément 'GG !' dans le canal texte actif", "Stream Deck Text macro", "Féliciter ses coéquipiers en fin de partie", "text_snippet", "ready", "Discord actif", {"text": "GG !\n"})
add_ex("discord", "Envoyer message 'AFK 2 min'", "Préviens le salon d'une brève absence", "Gaming quick chats", "Avertir sans lâcher la manette ou la souris longtemps", "text_snippet", "ready", "Discord actif", {"text": "AFK 2 min !\n"})
add_ex("discord", "Envoyer message 'Re !'", "Indique son retour dans le salon de discussion", "Gaming quick chats", "Signaler qu'on est de nouveau prêt", "text_snippet", "ready", "Discord actif", {"text": "Re !\n"})
add_ex("discord", "Teams : Mute / Unmute Micro", "Coupe ou active le micro dans Microsoft Teams (Ctrl+Shift+M)", "Microsoft Teams Shortcuts profile", "Gérer sa prise de parole en télétravail d'un toucher tactile", "system_hotkey", "ready", "Teams actif", {"keys": ["ctrl", "shift", "m"]})
add_ex("discord", "Teams : Caméra Toggle", "Active ou coupe la caméra Teams (Ctrl+Shift+O)", "Teams meeting controls", "Couper sa caméra si un proche entre dans la pièce", "system_hotkey", "ready", "Teams actif", {"keys": ["ctrl", "shift", "o"]})
add_ex("discord", "Teams : Lever la main", "Lève ou baisse la main dans une réunion Teams (Ctrl+Shift+K)", "Teams interaction deck", "Demander la parole poliment sans chercher le bouton à l'écran", "system_hotkey", "ready", "Teams actif", {"keys": ["ctrl", "shift", "k"]})
add_ex("discord", "Teams : Quitter la réunion", "Raccroche l'appel Teams en cours (Ctrl+Shift+H)", "Teams quick hangup", "Quitter la réunion proprement dès la fin", "system_hotkey", "ready", "Teams actif", {"keys": ["ctrl", "shift", "h"]})
add_ex("discord", "Zoom : Mute / Unmute Micro", "Bascule le micro dans Zoom (Alt+A)", "Zoom hotkey profile", "Prendre la parole instantanément sans chercher la fenêtre Zoom", "system_hotkey", "ready", "Zoom actif", {"keys": ["alt", "a"]})
add_ex("discord", "Zoom : Caméra Toggle", "Active ou coupe la caméra Zoom (Alt+V)", "Zoom hotkey profile", "Gestion rapide de la caméra lors d'un appel pro ou cours", "system_hotkey", "ready", "Zoom actif", {"keys": ["alt", "v"]})
add_ex("discord", "Google Meet : Mute Micro", "Coupe le micro dans Google Meet (Ctrl+D)", "Google Meet browser keybinds", "Gérer le micro d'un Meet ouvert dans un onglet", "browser_hotkey", "ready", "Google Meet ouvert", {"hotkey": "ctrl_d"})
add_ex("discord", "Google Meet : Caméra Toggle", "Coupe la caméra dans Google Meet (Ctrl+E)", "Google Meet keybinds", "Gérer la vidéo Meet facilement", "browser_hotkey", "ready", "Google Meet ouvert", {"hotkey": "ctrl_e"})
add_ex("discord", "Slack : Mute Micro en Huddle", "Coupe ou rétablit le micro dans un appel d'équipe Slack", "Slack Huddle shortcuts (Ctrl+Shift+Space)", "Intervenir rapidement dans un échange spontané", "system_hotkey", "ready", "Slack actif", {"keys": ["ctrl", "shift", "space"]})
add_ex("discord", "Ouvrir WhatsApp Web / Desktop", "Lance l'application ou l'onglet WhatsApp", "Messaging shortcuts", "Consulter ses messages personnels", "browser_url", "ready", "Navigateur", {"url": "https://web.whatsapp.com"})
add_ex("discord", "Ouvrir Telegram Web / Desktop", "Lance Telegram", "Messaging shortcuts", "Accéder à ses canaux d'actualités et discussions", "browser_url", "ready", "Navigateur", {"url": "https://web.telegram.org"})
add_ex("discord", "Recherche GIF Discord (Ctrl+G)", "Ouvre le sélecteur de GIF Discord dans le chat", "Discord chat shortcuts", "Trouver et envoyer un mème instantanément", "system_hotkey", "ready", "Discord", {"keys": ["ctrl", "g"]})
add_ex("discord", "Recherche Émoji Discord (Ctrl+E)", "Ouvre la palette d'émojis Discord", "Discord chat shortcuts", "Ajouter une réaction rapidement", "system_hotkey", "ready", "Discord", {"keys": ["ctrl", "e"]})
add_ex("discord", "Épingler / Voir Messages Épinglés", "Affiche la liste des messages importants du salon", "Discord UI navigation", "Retrouver des règles ou infos partagées", "discord_hotkey", "ready", "Discord", {"hotkey": "pins"})
add_ex("discord", "Marquer le serveur comme lu (Shift+Esc)", "Efface les pastilles de notifications non lues", "Discord productivity trick", "Nettoyer son flux sans parcourir 50 salons", "system_hotkey", "ready", "Discord", {"keys": ["shift", "esc"]})
add_ex("discord", "Mode Streamer Discord Toggle", "Active le mode Streamer pour masquer les données perso", "Discord Privacy settings", "Protéger sa vie privée en partage d'écran", "discord_hotkey", "ready", "Discord", {"hotkey": "streamer_mode"})

# 4. Windows & Display (35 distinct uses)
add_ex("windows", "Afficher le Bureau (Show Desktop)", "Minimise toutes les fenêtres ou les restaure (Win+D)", "Windows Shell API", "Accéder instantanément aux fichiers posés sur le bureau", "system_hotkey", "ready", "Windows", {"keys": ["win", "d"]})
add_ex("windows", "Snap Fenêtre à Gauche", "Ancre la fenêtre active sur la moitié gauche de l'écran (Win+Left)", "Windows Aero Snap", "Organiser un double écran ou un écran partagé en une seconde", "system_hotkey", "ready", "Windows", {"keys": ["win", "left"]})
add_ex("windows", "Snap Fenêtre à Droite", "Ancre la fenêtre active sur la moitié droite (Win+Right)", "Windows Aero Snap", "Placer le document de référence à côté de son travail", "system_hotkey", "ready", "Windows", {"keys": ["win", "right"]})
add_ex("windows", "Maximiser la Fenêtre", "Agrandit la fenêtre active en plein écran (Win+Up)", "Windows Window Management", "Étendre son espace de travail sans viser la petite case en haut", "system_hotkey", "ready", "Windows", {"keys": ["win", "up"]})
add_ex("windows", "Réduire la Fenêtre", "Minimise la fenêtre en cours d'utilisation (Win+Down)", "Windows Window Management", "Dégager rapidement la vue", "system_hotkey", "ready", "Windows", {"keys": ["win", "down"]})
add_ex("windows", "Déplacer Fenêtre vers Écran Suivant", "Envoie la fenêtre vers le moniteur 2 (Win+Shift+Right)", "Multi-monitor productivity setup", "Basculer une fenêtre de l'écran principal à l'écran secondaire", "system_hotkey", "ready", "Configuration multi-écrans", {"keys": ["win", "shift", "right"]})
add_ex("windows", "Fermer la Fenêtre Active (Alt+F4)", "Ferme proprement le programme ou l'onglet en cours", "Windows Standard Shortcut", "Fermer un logiciel sans utiliser la souris", "system_hotkey", "ready", "Windows", {"keys": ["alt", "f4"]})
add_ex("windows", "Fenêtre Toujours au Premier Plan (Always On Top)", "Verrouille la fenêtre active par-dessus toutes les autres", "PowerToys Awake / Always on Top (Win+Ctrl+T)", "Garder une calculatrice ou une vidéo visible pendant la saisie", "system_hotkey", "ready", "PowerToys installé ou script Win32", {"keys": ["win", "ctrl", "t"]})
add_ex("windows", "Bureau Virtuel Suivant", "Bascule vers l'espace de travail virtuel suivant (Win+Ctrl+Right)", "Windows Virtual Desktops", "Séparer travail personnel, jeux et développement", "system_hotkey", "ready", "Windows 10/11", {"keys": ["win", "ctrl", "right"]})
add_ex("windows", "Bureau Virtuel Précédent", "Revient au bureau virtuel précédent (Win+Ctrl+Left)", "Windows Virtual Desktops", "Revenir à son bureau principal d'un geste", "system_hotkey", "ready", "Windows 10/11", {"keys": ["win", "ctrl", "left"]})
add_ex("windows", "Créer un Nouveau Bureau Virtuel", "Crée un nouvel espace de travail propre (Win+Ctrl+D)", "Windows Virtual Desktops", "Ouvrir un espace neuf pour un nouveau projet", "system_hotkey", "ready", "Windows 10/11", {"keys": ["win", "ctrl", "d"]})
add_ex("windows", "Fermer le Bureau Virtuel Actuel", "Supprime l'espace virtuel et rapatrie les fenêtres (Win+Ctrl+F4)", "Windows Virtual Desktops", "Nettoyer ses bureaux après une session", "system_hotkey", "ready", "Windows 10/11", {"keys": ["win", "ctrl", "f4"]})
add_ex("windows", "Affichage des Tâches (Task View)", "Ouvre la vue globale de toutes les fenêtres ouvertes (Win+Tab)", "Windows Timeline / Task View", "Repérer visuellement une fenêtre perdue", "system_hotkey", "ready", "Windows 10/11", {"keys": ["win", "tab"]})
add_ex("windows", "Bascule Application Suivante (Alt+Tab)", "Envoie un Alt+Tab pour basculer vers la dernière application", "Windows Alt-Tab Switcher", "Alterner instantanément entre deux fenêtres clés", "system_hotkey", "ready", "Windows", {"keys": ["alt", "tab"]})
add_ex("windows", "Verrouiller la Session Windows", "Verrouille l'ordinateur immédiatement (Win+L)", "Security Best Practices", "Protéger sa session en quittant son bureau", "system_hotkey", "ready", "Windows", {"keys": ["win", "l"]})
add_ex("windows", "Mode Nuit / Éclairage Nocturne Toggle", "Active ou désactive le filtre anti-lumière bleue de Windows", "Windows Night Light / Action Center", "Soulager la fatigue oculaire en fin de journée", "system_command", "ready", "Windows 10/11", {"cmd": "powershell -Command Start-Process ms-settings:nightlight"})
add_ex("windows", "Bascule Thème Sombre / Clair Windows", "Alterne le thème d'affichage de Windows entre Dark et Light", "Windows Personalization Registry switch", "Adapter la luminosité de l'interface à l'éclairage de la pièce", "system_command", "ready", "Windows 10/11", {"action": "toggle_windows_theme"})
add_ex("windows", "Bascule Mode Affichage Écran (Win+P)", "Ouvre le menu Projection (Dupliquer, Étendre, Écran PC seul)", "Windows Projection Menu", "Préparer rapidement une présentation sur TV ou vidéo-projecteur", "system_hotkey", "ready", "Windows", {"keys": ["win", "p"]})
add_ex("windows", "Ouvrir le Centre de Notifications", "Déploie le volet latéral des notifications Windows (Win+N)", "Windows Action Center", "Lire ses alertes récentes d'un clic", "system_hotkey", "ready", "Windows 11", {"keys": ["win", "n"]})
add_ex("windows", "Ouvrir les Paramètres Rapides (Win+A)", "Ouvre le panneau Wi-Fi, Bluetooth, Luminosité et Son", "Windows 11 Quick Settings", "Régler la luminosité ou le Bluetooth rapidement", "system_hotkey", "ready", "Windows 11", {"keys": ["win", "a"]})
add_ex("windows", "Inverser Couleurs Écran (Loupe Invert)", "Active le contraste élevé ou inversion pour lecture nocturne", "Windows Accessibility (Ctrl+Win+I)", "Lire des documents PDF avec fond noir", "system_hotkey", "ready", "Windows Loupe activée", {"keys": ["ctrl", "win", "i"]})
add_ex("windows", "Zoom Avant Écran (Win + Plus)", "Active la loupe Windows et zoome sur le curseur", "Windows Magnifier", "Lire un texte minuscule ou inspecter des pixels", "system_hotkey", "ready", "Windows", {"keys": ["win", "add"]})
add_ex("windows", "Zoom Arrière Écran (Win + Moins)", "Dézoome la loupe Windows", "Windows Magnifier", "Revenir à la vue standard", "system_hotkey", "ready", "Windows", {"keys": ["win", "subtract"]})
add_ex("windows", "Fermer la Loupe Windows (Win + Echap)", "Désactive complètement la loupe d'accessibilité", "Windows Magnifier exit", "Quitter le mode loupe instantanément", "system_hotkey", "ready", "Windows", {"keys": ["win", "esc"]})
add_ex("windows", "Secouer pour Réduire (Aero Shake)", "Minimise toutes les fenêtres sauf la fenêtre active (Win+Home)", "Windows Aero Shake shortcut", "Éliminer le désordre visuel d'un coup pour se concentrer", "system_hotkey", "ready", "Windows", {"keys": ["win", "home"]})
add_ex("windows", "Aligner en Quart Supérieur Gauche", "Place la fenêtre dans le coin supérieur gauche (Win+Left puis Win+Up)", "Windows Snap Grid", "Disposer 4 fenêtres en mosaïque parfaite", "system_hotkey", "ready", "Windows", {"action": "snap_top_left"})
add_ex("windows", "Aligner en Quart Supérieur Droit", "Place la fenêtre dans le coin supérieur droit", "Windows Snap Grid", "Organisation multitâche sur grand écran", "system_hotkey", "ready", "Windows", {"action": "snap_top_right"})
add_ex("windows", "Aligner en Quart Inférieur Gauche", "Place la fenêtre dans le coin inférieur gauche", "Windows Snap Grid", "Surveillance d'un terminal ou d'un chat", "system_hotkey", "ready", "Windows", {"action": "snap_bottom_left"})
add_ex("windows", "Aligner en Quart Inférieur Droit", "Place la fenêtre dans le coin inférieur droit", "Windows Snap Grid", "Afficher une jauge ou un moniteur dans un coin", "system_hotkey", "ready", "Windows", {"action": "snap_bottom_right"})
add_ex("windows", "Éteindre les Écrans (Veille Écrans)", "Met les moniteurs en veille immédiate sans éteindre le PC", "SendMessage(HWND_BROADCAST, WM_SYSCOMMAND, SC_MONITORPOWER, 2)", "Économiser l'énergie et la dalle OLED en s'absentant", "system_command", "ready", "Windows", {"action": "turn_off_monitors"})
add_ex("windows", "Mode Jeu Windows Toggle", "Ouvre la page des paramètres du Mode Jeu", "ms-settings:gaming-gamemode", "Vérifier que les performances maximales sont allouées au jeu", "app_launch", "ready", "Windows 10/11", {"uri": "ms-settings:gaming-gamemode"})
add_ex("windows", "Ouvrir le Panneau Emojis / Symboles", "Déploie la boîte de dialogue d'émojis et symboles (Win+.)", "Windows Emoji Picker", "Insérer un smiley ou caractère spécial sans chercher le code ASCII", "system_hotkey", "ready", "Windows 10/11", {"keys": ["win", "period"]})
add_ex("windows", "Historique du Presse-Papier (Win+V)", "Affiche la liste des derniers textes et images copiés", "Windows Cloud Clipboard", "Récupérer un lien ou texte copié il y a 10 minutes", "system_hotkey", "ready", "Windows 10/11 avec historique activé", {"keys": ["win", "v"]})
add_ex("windows", "Vider le Presse-Papier", "Efface l'historique et le contenu actuel du presse-papier", "PowerShell Clear-Clipboard", "Effacer des mots de passe ou données sensibles copiés", "system_command", "ready", "Windows", {"cmd": "powershell -Command Clear-Clipboard"})
add_ex("windows", "Centrer la Fenêtre Active", "Recentrer la fenêtre au milieu de l'écran principal", "Windows Win32 MoveWindow script", "Replacer une fenêtre désaxée ou cachée", "system_command", "ready", "Windows", {"action": "center_active_window"})

# 5. Screenshots & Visual Tools (25 distinct uses)
add_ex("screenshots", "Capture de Zone (Outil Capture Windows)", "Lance la sélection rectangulaire vers le presse-papier (Win+Shift+S)", "Windows Snipping Tool", "Partager rapidement un extrait d'écran dans un chat ou doc", "system_hotkey", "ready", "Windows 10/11", {"keys": ["win", "shift", "s"]})
add_ex("screenshots", "Capture Écran Complet Directe", "Enregistre tout l'écran dans le dossier Images\\Captures d'écran (Win+PrtScn)", "Windows Native Screenshot", "Archiver une preuve ou un résultat sans passer par Paint", "system_hotkey", "ready", "Windows", {"keys": ["win", "snapshot"]})
add_ex("screenshots", "Capture Fenêtre Active vers Presse-Papier", "Copie uniquement la fenêtre courante sans les bords (Alt+PrtScn)", "Windows Standard Shortcut", "Partager une boîte de dialogue propre sans montrer son bureau", "system_hotkey", "ready", "Windows", {"keys": ["alt", "snapshot"]})
add_ex("screenshots", "Pipette / Sélecteur de Couleur (PowerToys Color Picker)", "Active la pipette pour prélever le code HEX sous le curseur (Win+Shift+C)", "Microsoft PowerToys Color Picker", "Copier le code couleur exact d'un site ou design", "system_hotkey", "ready", "PowerToys installé", {"keys": ["win", "shift", "c"]})
add_ex("screenshots", "OCR Texte depuis l'Écran (Text Extractor)", "Permet de surligner une image pour en extraire le texte (Win+Shift+T)", "PowerToys Text Extractor", "Copier du texte impossible à sélectionner (vidéo, image, PDF scanné)", "system_hotkey", "ready", "PowerToys installé", {"keys": ["win", "shift", "t"]})
add_ex("screenshots", "Enregistrer un GIF / Clip Écran", "Ouvre l'outil de capture en mode enregistrement vidéo", "Snipping Tool Video mode (Win+Shift+R)", "Créer un court tutoriel ou montrer un bug animé", "system_hotkey", "ready", "Windows 11 Snipping Tool", {"keys": ["win", "shift", "r"]})
add_ex("screenshots", "Ouvrir Paint", "Lance Paint pour retoucher rapidement une image", "Windows System App", "Rogner, annoter ou dessiner une flèche sur une image", "app_launch", "ready", "Windows", {"exe": "mspaint.exe"})
add_ex("screenshots", "Ouvrir Paint 3D", "Lance Paint 3D", "Windows App", "Créer des modèles ou détourer facilement", "app_launch", "ready", "Paint 3D installé", {"cmd": "start ms-paint:"})
add_ex("screenshots", "Règle d'Écran (PowerToys Screen Ruler)", "Affiche une règle pour mesurer la taille en pixels d'un élément (Win+Shift+M)", "PowerToys Screen Ruler", "Vérifier l'alignement et les dimensions en développement web", "system_hotkey", "ready", "PowerToys installé", {"keys": ["win", "shift", "m"]})
add_ex("screenshots", "Ouvrir le Dossier Captures d'Écran", "Ouvre directement C:\\Users\\...\\Pictures\\Screenshots", "Windows Shell Folder", "Retrouver immédiatement ses captures enregistrées", "folder_launch", "ready", "Windows", {"path": os.path.expandvars(r"%USERPROFILE%\Pictures\Screenshots")})
add_ex("screenshots", "Lancer ShareX", "Ouvre le logiciel de capture avancée ShareX", "ShareX Stream Deck integration", "Accéder aux flux de capture et d'upload personnalisés", "app_launch", "ready", "ShareX installé", {"exe": "ShareX.exe"})
add_ex("screenshots", "Lancer Photoshop", "Ouvre Adobe Photoshop", "Creative profile", "Démarrer son projet de retouche graphique", "app_launch", "ready", "Photoshop installé", {"exe": "Photoshop.exe"})
add_ex("screenshots", "Lancer GIMP", "Ouvre le logiciel libre de retouche GIMP", "Open-source creative deck", "Retouche photo libre", "app_launch", "ready", "GIMP installé", {"exe": "gimp-2.10.exe"})
add_ex("screenshots", "Lancer Blender", "Ouvre Blender 3D", "3D artist stream deck", "Création et rendu 3D", "app_launch", "ready", "Blender installé", {"exe": "blender.exe"})
add_ex("screenshots", "Lancer DaVinci Resolve", "Ouvre le logiciel de montage DaVinci Resolve", "Video editing deck", "Montage vidéo professionnel", "app_launch", "ready", "DaVinci Resolve installé", {"exe": "Resolve.exe"})
add_ex("screenshots", "Lancer OBS Studio", "Ouvre le logiciel de streaming et capture OBS", "OBS Studio deck", "Préparer un enregistrement local ou un stream", "app_launch", "ready", "OBS installé", {"exe": "obs64.exe"})
add_ex("screenshots", "Enregistrer les 30 Dernières Secondes (Xbox Game Bar)", "Sauvegarde un replay instantané du jeu (Win+Alt+G)", "Xbox Game Bar Replay", "Capturer une action mémorable ou un exploit de jeu", "system_hotkey", "ready", "Xbox Game Bar actif", {"keys": ["win", "alt", "g"]})
add_ex("screenshots", "Démarrer / Arrêter Enregistrement Jeu (Win+Alt+R)", "Lance l'enregistrement continu de la fenêtre de jeu", "Xbox Game Bar Record", "Enregistrer une session de jeu complète", "system_hotkey", "ready", "Xbox Game Bar", {"keys": ["win", "alt", "r"]})
add_ex("screenshots", "Ouvrir Galerie Photos Windows", "Lance l'application Photos de Windows", "Windows Photos App", "Parcourir ses albums récents", "app_launch", "ready", "Windows", {"cmd": "start ms-photos:"})
add_ex("screenshots", "Flouter les Données Confidentielles (Annoter)", "Ouvre la dernière capture dans l'Outil Capture pour caviarder", "Snipping Tool redact tool", "Masquer une adresse email ou numéro avant envoi", "app_launch", "ready", "Windows 11", {"cmd": "start ms-screenclip:"})
add_ex("screenshots", "Nettoyer Captures d'Écran Temporaires", "Supprime les captures automatiques datant de plus de 7 jours", "PowerShell cleanup script", "Libérer de l'espace disque sans tri manuel", "system_command", "ready", "Windows", {"action": "clean_temp_screenshots"})
add_ex("screenshots", "Copier Dimensions Écran Actuel", "Copie la résolution d'écran actuelle dans le presse-papier", "Screen info utility", "Utile pour le design responsive et jeux vidéo", "system_command", "ready", "Windows", {"action": "copy_resolution"})
add_ex("screenshots", "Afficher Pointeur Souris (Localiser Souris)", "Secoue la souris ou fait clignoter un cercle jaune (Ctrl tapé 2 fois)", "PowerToys Mouse Utilities", "Retrouver sa souris sur un setup à 3 écrans 4K", "system_hotkey", "ready", "PowerToys Mouse Highlighter", {"keys": ["ctrl", "ctrl"]})
add_ex("screenshots", "Dessin Rapide à l'Écran (Epic Pen / Screen Draw)", "Ouvre l'outil de surlignage par-dessus les fenêtres", "Presentation tool deck", "Entourer un élément lors d'une présentation ou réunion", "app_launch", "ready", "Outil d'annotation", {"cmd": "epicpen.exe"})
add_ex("screenshots", "Inverser Sens Webcam (Mirroir)", "Bascule l'effet miroir de la caméra de prévisualisation", "Camera control deck", "Corriger la lisibilité d'un texte présenté face caméra", "system_command", "backlog", "Caméra active", {})

# 6. Applications & Presets (40 distinct uses)
apps_list = [
    ("Navigateur Google Chrome", "Lance ou ramène Google Chrome au premier plan", "chrome.exe", "ready"),
    ("Navigateur Microsoft Edge", "Lance Microsoft Edge", "msedge.exe", "ready"),
    ("Navigateur Mozilla Firefox", "Lance Mozilla Firefox", "firefox.exe", "ready"),
    ("Navigateur Brave", "Lance Brave Browser", "brave.exe", "ready"),
    ("Gestionnaire des Tâches", "Ouvre le Gestionnaire des tâches (Ctrl+Shift+Esc)", "taskmgr.exe", "ready"),
    ("Terminal Windows (PowerShell)", "Ouvre le Terminal Windows moderne", "wt.exe", "ready"),
    ("Invite de Commandes (CMD)", "Ouvre l'invite de commandes classique", "cmd.exe", "ready"),
    ("Calculatrice Windows", "Lance la calculatrice de bureau", "calc.exe", "ready"),
    ("Bloc-Notes (Notepad)", "Ouvre un nouveau document texte vierge", "notepad.exe", "ready"),
    ("Visual Studio Code", "Ouvre l'éditeur de code VS Code", "code", "ready"),
    ("Steam", "Lance le client de jeux Steam", "steam.exe", "ready"),
    ("Epic Games Launcher", "Ouvre le lanceur Epic Games", "EpicGamesLauncher.exe", "ready"),
    ("Explorateur de Fichiers", "Ouvre une nouvelle fenêtre de l'Explorateur (Win+E)", "explorer.exe", "ready"),
    ("Paramètres Windows", "Ouvre les Paramètres du système (Win+I)", "ms-settings:", "ready"),
    ("Panneau de Configuration", "Accède à l'ancien Panneau de configuration", "control.exe", "ready"),
    ("Notion Desktop", "Ouvre l'espace de travail Notion", "Notion.exe", "ready"),
    ("Obsidian", "Ouvre le carnet de notes Obsidian", "Obsidian.exe", "ready"),
    ("Microsoft Word", "Ouvre un document Microsoft Word", "winword.exe", "ready"),
    ("Microsoft Excel", "Ouvre une feuille de calcul Microsoft Excel", "excel.exe", "ready"),
    ("Microsoft PowerPoint", "Ouvre une présentation PowerPoint", "powerpnt.exe", "ready"),
    ("OneNote", "Ouvre le bloc-notes OneNote", "onenote.exe", "ready"),
    ("Adobe Acrobat Reader", "Ouvre le lecteur de PDF Acrobat", "AcroRd32.exe", "ready"),
    ("7-Zip File Manager", "Ouvre le gestionnaire d'archives 7-Zip", "7zFM.exe", "ready"),
    ("Everything (Recherche Fichiers)", "Ouvre le moteur de recherche ultra-rapide Everything", "Everything.exe", "ready"),
    ("TreeSize Free", "Lance l'analyseur d'espace disque TreeSize", "TreeSizeFree.exe", "ready"),
    ("GeForce Experience / NVIDIA App", "Ouvre le panneau de contrôle de la carte graphique NVIDIA", "NVIDIA GeForce Experience.exe", "ready"),
    ("HWiNFO / Monitoring Matériel", "Lance la sonde de capteurs de températures et voltages", "HWiNFO64.exe", "ready"),
    ("CrystalDiskInfo", "Vérifie la santé des disques durs et SSD", "DiskInfo64.exe", "ready"),
    ("Docker Desktop", "Lance l'environnement de conteneurs Docker", "Docker Desktop.exe", "ready"),
    ("Postman", "Ouvre l'outil de test d'APIs Postman", "Postman.exe", "ready"),
    ("GitKraken / GUI Git", "Ouvre le client graphique Git", "gitkraken.exe", "ready"),
    ("DBeaver / Gestionnaire BDD", "Ouvre le client universel de bases de données", "dbeaver.exe", "ready"),
    ("Bitwarden / Gestionnaire Mots de Passe", "Ouvre le coffre-fort Bitwarden", "Bitwarden.exe", "ready"),
    ("Transmission / Client Torrent", "Ouvre le client de téléchargement", "transmission-qt.exe", "ready"),
    ("Calibre (Livres Numériques)", "Ouvre la bibliothèque d'ebooks Calibre", "calibre.exe", "ready"),
    ("Slack Desktop", "Lance la messagerie professionnelle Slack", "slack.exe", "ready"),
    ("Zoom Workplace", "Lance le client de visioconférence Zoom", "Zoom.exe", "ready"),
    ("Signal Desktop", "Ouvre la messagerie chiffrée Signal", "Signal.exe", "ready"),
    ("Caprine / Messenger", "Ouvre le client de discussion Messenger", "Caprine.exe", "ready"),
    ("Thunderbird / Client Email", "Ouvre le client de messagerie Thunderbird", "thunderbird.exe", "ready")
]

for name, desc, target, stat in apps_list:
    add_ex("apps", f"Lancer {name}", desc, "User application launchers catalog", f"Lancer {name} d'un appui direct sans chercher dans le menu Démarrer", "app_launch", stat, "Application installée", {"target": target})

# 7. Folders & Quick Access (25 distinct uses)
folders_list = [
    ("Téléchargements", r"%USERPROFILE%\Downloads", "Retrouver immédiatement le dernier fichier téléchargé"),
    ("Documents", r"%USERPROFILE%\Documents", "Accéder à ses documents de travail"),
    ("Bureau (Desktop)", r"%USERPROFILE%\Desktop", "Consulter les fichiers déposés sur le bureau"),
    ("Images (Pictures)", r"%USERPROFILE%\Pictures", "Accéder à ses photos et illustrations"),
    ("Musique", r"%USERPROFILE%\Music", "Ouvrir sa bibliothèque musicale locale"),
    ("Vidéos", r"%USERPROFILE%\Videos", "Accéder aux captures vidéo et films"),
    ("Dossier Personnel (Home)", r"%USERPROFILE%", "Accéder à la racine de son profil utilisateur"),
    ("Disque Local C:\\", r"C:\\", "Explorer la racine du système"),
    ("Disque Données D:\\", r"D:\\", "Explorer le second disque de stockage"),
    ("Corbeille", r"shell:RecycleBinFolder", "Vérifier ou restaurer un fichier supprimé"),
    ("Dossier Démarrage (Startup)", r"%APPDATA%\Microsoft\Windows\Start Menu\Programs\Startup", "Gérer les programmes qui démarrent avec Windows"),
    ("Dossier Fichiers Temporaires (Temp)", r"%TEMP%", "Inspecter ou purger les fichiers temporaires"),
    ("AppData Roaming", r"%APPDATA%", "Accéder aux configurations d'applications"),
    ("AppData Local", r"%LOCALAPPDATA%", "Accéder aux données locales des logiciels"),
    ("Dossier Projets / Code", r"D:\StreamDeckPerso", "Accéder directement au dossier du projet actuel"),
    ("Dossier GitHub / Repos", r"%USERPROFILE%\source\repos", "Ouvrir son répertoire de projets de programmation"),
    ("Dossier Captures d'Écran", r"%USERPROFILE%\Pictures\Screenshots", "Accéder aux captures récentes"),
    ("Dossier Captures OBS / Vidéos", r"%USERPROFILE%\Videos\Captures", "Retrouver ses enregistrements de jeu ou cours"),
    ("Réseau Local (Voisinage Réseau)", r"shell:NetworkPlacesFolder", "Accéder aux partages NAS et autres PC de la maison"),
    ("Dossier Imprimantes", r"shell:PrintersFolder", "Gérer la file d'attente des impressions"),
    ("Dossier Polices Windows (Fonts)", r"C:\Windows\Fonts", "Installer ou vérifier une police typographique"),
    ("Dossier Outils d'Administration", r"shell:Administrative Tools", "Accéder aux consoles MMC et services"),
    ("Dossier Google Drive / Cloud", r"%USERPROFILE%\Google Drive", "Accéder aux documents synchronisés dans le Cloud"),
    ("Dossier OneDrive", r"%USERPROFILE%\OneDrive", "Accéder aux fichiers stockés sur OneDrive"),
    ("Dossier Dropbox", r"%USERPROFILE%\Dropbox", "Accéder aux partages Dropbox")
]

for name, path, practical in folders_list:
    add_ex("folders", f"Dossier {name}", f"Ouvre le dossier {name} dans l'Explorateur de fichiers", "File management shortcuts", practical, "folder_launch", "ready", "Dossier existant", {"path": path})

# 8. Web Navigation & Bookmarks (30 distinct uses)
web_list = [
    ("Recherche Google", "https://www.google.com", "Lancer une recherche d'information rapide"),
    ("ChatGPT", "https://chatgpt.com", "Poser une question ou demander de l'aide à l'IA"),
    ("Claude AI", "https://claude.ai", "Accéder à l'interface d'assistance Claude"),
    ("GitHub", "https://github.com", "Consulter ses dépôts, issues et pull requests"),
    ("Gmail", "https://mail.google.com", "Vérifier ses nouveaux courriers électroniques"),
    ("Google Calendar (Agenda)", "https://calendar.google.com", "Consulter ses rendez-vous du jour"),
    ("Google Maps", "https://maps.google.com", "Calculer un itinéraire ou vérifier le trafic"),
    ("Google Traduction", "https://translate.google.com", "Traduire un texte ou document en quelques secondes"),
    ("DeepL Traducteur", "https://www.deepl.com", "Traductions professionnelles de haute qualité"),
    ("Wikipedia France", "https://fr.wikipedia.org", "Vérifier une référence encyclopédique"),
    ("Reddit Accueil", "https://www.reddit.com", "Consulter les discussions de ses communautés favorites"),
    ("Twitter / X", "https://x.com", "Suivre l'actualité en temps réel"),
    ("LinkedIn", "https://www.linkedin.com", "Consulter son réseau professionnel et opportunités"),
    ("Météo France", "https://meteofrance.com", "Connaître les prévisions météo du jour"),
    ("Amazon France", "https://www.amazon.fr", "Suivre une livraison ou commander un article"),
    ("Leboncoin", "https://www.leboncoin.fr", "Parcourir les petites annonces locales"),
    ("Speedtest (Test de Débit)", "https://www.speedtest.net", "Mesurer le débit et la latence de sa connexion Wi-Fi/Fibre"),
    ("Canva", "https://www.canva.com", "Créer un visuel ou une miniature rapidement"),
    ("Stack Overflow", "https://stackoverflow.com", "Trouver la solution à une erreur de code"),
    ("DuckDuckGo", "https://duckduckgo.com", "Effectuer une recherche web respectueuse de la vie privée"),
    ("Proton Mail", "https://mail.proton.me", "Accéder à sa messagerie chiffrée"),
    ("Twitch Browse", "https://www.twitch.tv/directory", "Découvrir de nouveaux lives et catégories de jeux"),
    ("Trello", "https://trello.com", "Gérer son tableau de tâches en méthode Kanban"),
    ("Figma Web", "https://www.figma.com", "Travailler sur ses maquettes d'interface"),
    ("Traducteur Reverso", "https://www.reverso.net", "Vérifier la conjugaison ou la grammaire"),
    ("Courrier Outlook Web", "https://outlook.live.com", "Consulter sa boîte mail Microsoft personnelle"),
    ("Docker Hub", "https://hub.docker.com", "Rechercher des images officielles de conteneurs"),
    ("Package Tracker (Suivi Colis)", "https://parcelsapp.com", "Suivre tous ses colis en transit sur une seule page"),
    ("Convertisseur Monnaies / XE", "https://www.xe.com", "Convertir devises et taux de change"),
    ("Horloge Mondiale / TimeAndDate", "https://www.timeanddate.com/worldclock/", "Vérifier l'heure chez des collaborateurs à l'étranger")
]

for name, url, practical in web_list:
    add_ex("navigation", f"Ouvrir {name}", f"Ouvre le site {name} dans le navigateur par défaut", "Personal bookmarks deck", practical, "browser_url", "ready", "Navigateur", {"url": url})

# 9. Productivity & Office Snippets (35 distinct uses)
add_ex("productivity", "Coller Email Personnel", "Tape automatiquement son adresse email sans faute de frappe", "Text expander macro", "Remplir les formulaires d'inscription en un éclair", "text_snippet", "ready", "Champ texte actif", {"text": "mon.adresse@email.com"})
add_ex("productivity", "Coller Numéro de Téléphone", "Tape son numéro de mobile", "Text expander macro", "Éviter de chercher ou taper son numéro sur le pavé numérique", "text_snippet", "ready", "Champ texte actif", {"text": "06 00 00 00 00"})
add_ex("productivity", "Insérer Date du Jour (AAAA-MM-JJ)", "Tape la date actuelle au format ISO standard", "Daily journal & documentation macro", "Dater des notes, comptes-rendus ou noms de fichiers", "text_snippet", "ready", "Champ texte actif", {"format": "YYYY-MM-DD"})
add_ex("productivity", "Insérer Heure Actuelle (HH:MM)", "Tape l'horodatage courant", "Log & meeting notes", "Prendre des notes de réunion horodatées", "text_snippet", "ready", "Champ texte actif", {"format": "HH:MM"})
add_ex("productivity", "Formule de Politesse Pro", "Colle : 'Bien cordialement,\\nJe reste à votre disposition.'", "Email templates deck", "Conclure un email professionnel poliment", "text_snippet", "ready", "Client email actif", {"text": "Bien cordialement,\nJe reste à votre disposition pour tout échange complémentaire."})
add_ex("productivity", "Message d'absence brève", "Colle : 'Je suis actuellement indisponible, je reviens vers vous rapidement.'", "Chat quick reply", "Répondre rapidement sans perdre le fil", "text_snippet", "ready", "Messagerie active", {"text": "Bonjour, je suis actuellement en réunion, je reviens vers vous dès que possible."})
add_ex("productivity", "Sélectionner Tout (Ctrl+A)", "Sélectionne tout le contenu de la fenêtre ou du champ", "Standard Windows shortcut", "Sélectionner un long texte sans faire défiler la souris", "system_hotkey", "ready", "Windows", {"keys": ["ctrl", "a"]})
add_ex("productivity", "Copier (Ctrl+C)", "Copie la sélection dans le presse-papier", "Standard Windows shortcut", "Copier d'un simple toucher tactile", "system_hotkey", "ready", "Windows", {"keys": ["ctrl", "c"]})
add_ex("productivity", "Coller (Ctrl+V)", "Colle le contenu du presse-papier", "Standard Windows shortcut", "Coller sans toucher au clavier", "system_hotkey", "ready", "Windows", {"keys": ["ctrl", "v"]})
add_ex("productivity", "Coller Texte Brut (Ctrl+Shift+V)", "Colle sans conserver la mise en forme (police, taille, couleur)", "PowerToys / Modern browsers shortcut", "Éviter les styles indésirables lors de copier-coller", "system_hotkey", "ready", "Windows 11 / Chrome", {"keys": ["ctrl", "shift", "v"]})
add_ex("productivity", "Annuler la dernière action (Ctrl+Z)", "Annule la dernière saisie ou modification", "Standard Windows shortcut", "Récupérer immédiatement d'une fausse manipulation", "system_hotkey", "ready", "Windows", {"keys": ["ctrl", "z"]})
add_ex("productivity", "Rétablir (Ctrl+Y)", "Rétablit l'action annulée", "Standard Windows shortcut", "Remettre en place un élément supprimé par erreur", "system_hotkey", "ready", "Windows", {"keys": ["ctrl", "y"]})
add_ex("productivity", "Sauvegarder le Document (Ctrl+S)", "Enregistre le fichier en cours d'édition", "Standard Windows shortcut", "Sauvegarde réflexe d'un geste tactile pour ne rien perdre", "system_hotkey", "ready", "Logiciel actif", {"keys": ["ctrl", "s"]})
add_ex("productivity", "Imprimer le Document (Ctrl+P)", "Ouvre la boîte d'impression", "Office shortcuts", "Lancer l'impression d'une page ou facture", "system_hotkey", "ready", "Windows", {"keys": ["ctrl", "p"]})
add_ex("productivity", "Rechercher dans la Page (Ctrl+F)", "Ouvre la barre de recherche textuelle", "Standard Windows shortcut", "Trouver un mot clé dans un document ou article", "system_hotkey", "ready", "Windows", {"keys": ["ctrl", "f"]})
add_ex("productivity", "Remplacer du Texte (Ctrl+H)", "Ouvre la boîte Rechercher et Remplacer", "Office / Code shortcut", "Corriger un terme partout dans un fichier", "system_hotkey", "ready", "Éditeur actif", {"keys": ["ctrl", "h"]})
add_ex("productivity", "Minuteur Pomodoro (25 min)", "Démarre un compte à rebours de travail concentré de 25 minutes", "Pomodoro Stream Deck plugin", "Rythmer ses sessions de travail pour éviter la fatigue", "timer_tool", "ready", "Compagnon actif", {"duration": 25})
add_ex("productivity", "Pause Pomodoro (5 min)", "Lance un minuteur de pause brève de 5 minutes", "Pomodoro plugin", "S'accorder une pause café et étirements", "timer_tool", "ready", "Compagnon actif", {"duration": 5})
add_ex("productivity", "Chronomètre Simple", "Démarre ou arrête un chronomètre tactile avec affichage sur le téléphone", "Stopwatch deck utility", "Mesurer le temps passé sur une tâche", "stopwatch_tool", "ready", "Compagnon actif", {})
add_ex("productivity", "Nouvel Onglet Navigateur (Ctrl+T)", "Ouvre un onglet vierge dans le navigateur actif", "Browser navigation shortcuts", "Lancer une nouvelle recherche sans cliquer sur le +", "system_hotkey", "ready", "Navigateur ouvert", {"keys": ["ctrl", "t"]})
add_ex("productivity", "Fermer l'Onglet Actif (Ctrl+W)", "Ferme l'onglet en cours de lecture", "Browser navigation shortcuts", "Fermer un onglet lu sans viser la croix", "system_hotkey", "ready", "Navigateur ouvert", {"keys": ["ctrl", "w"]})
add_ex("productivity", "Rouvrir Onglet Fermé (Ctrl+Shift+T)", "Restaure le dernier onglet fermé par erreur", "Browser navigation shortcuts", "Sauver un onglet fermé par mégarde", "system_hotkey", "ready", "Navigateur ouvert", {"keys": ["ctrl", "shift", "t"]})
add_ex("productivity", "Nouvel Onglet Navigation Privée (Ctrl+Shift+N)", "Ouvre une fenêtre incognito sans historique", "Browser shortcuts", "Tester un site sans cookies ou faire un achat neutre", "system_hotkey", "ready", "Chrome/Edge", {"keys": ["ctrl", "shift", "n"]})
add_ex("productivity", "Actualiser la Page (F5)", "Recharge la page web active", "Browser navigation", "Mettre à jour un tableau de bord ou recharger un formulaire", "system_hotkey", "ready", "Navigateur", {"keys": ["f5"]})
add_ex("productivity", "Forcer l'Actualisation sans Cache (Ctrl+F5)", "Recharge complètement la page en ignorant les fichiers en cache", "Web development shortcuts", "Voir les dernières modifications d'un site en cours de dev", "system_hotkey", "ready", "Navigateur", {"keys": ["ctrl", "f5"]})
add_ex("productivity", "Dupliquer la Ligne Active (Ctrl+D)", "Duplique la ligne de code ou de texte sélectionnée", "VS Code / Notepad++ shortcut", "Copier rapidement une ligne de configuration", "system_hotkey", "ready", "Éditeur de code", {"keys": ["ctrl", "d"]})
add_ex("productivity", "Commenter / Décommenter le Code (Ctrl+/)", "Bascule les commentaires sur les lignes sélectionnées", "Code editor shortcuts", "Désactiver un bloc de code pendant un test", "system_hotkey", "ready", "Éditeur de code", {"keys": ["ctrl", "slash"]})
add_ex("productivity", "Indenter le Code (Tab)", "Ajoute une tabulation ou indentation", "Code formatting", "Réaligner un bloc de texte", "system_hotkey", "ready", "Éditeur", {"keys": ["tab"]})
add_ex("productivity", "Désindenter le Code (Shift+Tab)", "Retire un niveau d'indentation", "Code formatting", "Réajuster la structure du code", "system_hotkey", "ready", "Éditeur", {"keys": ["shift", "tab"]})
add_ex("productivity", "Recherche Globale de Fichiers (Ctrl+P)", "Ouvre la palette de fichiers dans VS Code", "VS Code quick open", "Sauter instantanément d'un fichier à l'autre", "system_hotkey", "ready", "VS Code ouvert", {"keys": ["ctrl", "p"]})
add_ex("productivity", "Ouvrir Terminal Intégré (Ctrl+`)", "Bascule l'affichage du terminal dans l'éditeur", "VS Code terminal toggle", "Lancer des commandes sans changer de fenêtre", "system_hotkey", "ready", "VS Code ouvert", {"keys": ["ctrl", "grave"]})
add_ex("productivity", "Renommer un Fichier / Symbole (F2)", "Active l'édition du nom de fichier ou renommage intelligent de variable", "Windows Explorer / IDE", "Renommer proprement sans double-clic hésitant", "system_hotkey", "ready", "Windows", {"keys": ["f2"]})
add_ex("productivity", "Supprimer Définitivement (Shift+Suppr)", "Supprime sans passer par la Corbeille", "Windows File Management", "Nettoyer de gros dossiers temporaires", "system_hotkey", "ready", "Explorateur de fichiers", {"keys": ["shift", "delete"]})
add_ex("productivity", "Propriétés du Fichier (Alt+Entrée)", "Ouvre la fenêtre des propriétés détaillées du fichier sélectionné", "Windows Explorer shortcut", "Consulter la taille exacte et les autorisations", "system_hotkey", "ready", "Explorateur de fichiers", {"keys": ["alt", "enter"]})
add_ex("productivity", "Bascule Clavier AZERTY / QWERTY (Alt+Shift)", "Change la disposition de langue du clavier Windows", "Windows Input Language Switch", "Corriger un changement intempestif de langue de frappe", "system_hotkey", "ready", "Windows", {"keys": ["alt", "shift"]})

# 10. System, Hardware & DevOps (35 distinct uses)
add_ex("system", "Moniteur CPU Direct", "Affiche l'utilisation CPU en direct avec nom du processeur et mini-graphe", "Stream Deck Hardware Monitor (HWiNFO / OpenHardwareMonitor)", "Surveiller les pics de charge et la stabilité du système", "sys_monitor", "ready", "Windows 10/11", {"sensor": "cpu"})
add_ex("system", "Moniteur GPU Dédié (NVIDIA GTX 1650)", "Affiche la charge %, mémoire VRAM et nom de la carte dédiée", "NVML / GPU Monitor", "Surveiller l'effort graphique en jeu ou rendu 3D", "sys_monitor", "ready", "GPU NVIDIA", {"sensor": "gpu_dedicated"})
add_ex("system", "Moniteur GPU Intégré (Intel UHD)", "Affiche l'utilisation du circuit graphique Intel", "Windows DirectX Performance Counters", "Vérifier la charge du décodage vidéo matériel", "sys_monitor", "ready", "Intel UHD Graphics", {"sensor": "gpu_integrated"})
add_ex("system", "Moniteur Mémoire RAM en Direct", "Affiche le pourcentage de RAM utilisée et disponible (Go)", "System Resource Monitor", "Détecter si une application sature la mémoire vive", "sys_monitor", "ready", "Windows", {"sensor": "ram"})
add_ex("system", "Vider la Corbeille Windows", "Vide immédiatement la Corbeille de tous les disques", "PowerShell Clear-RecycleBin -Force", "Récupérer de l'espace disque sans ouvrir la corbeille", "system_command", "ready", "Windows", {"cmd": "powershell -Command Clear-RecycleBin -Force -ErrorAction SilentlyContinue"})
add_ex("system", "Mettre en Veille le PC (Sleep)", "Met l'ordinateur en veille instantanément", "rundll32.exe powrprof.dll,SetSuspendState", "Mettre son PC au repos en partant sans attendre", "system_command", "ready", "Windows", {"action": "sleep"})
add_ex("system", "Redémarrer le PC (avec confirmation)", "Redémarre Windows proprement après confirmation tactile", "Windows Shutdown API (shutdown /r /t 0)", "Relancer le système après une mise à jour", "system_command", "ready", "Windows", {"action": "restart_prompt"})
add_ex("system", "Éteindre le PC (avec confirmation)", "Éteint complètement l'ordinateur après validation", "Windows Shutdown API (shutdown /s /t 0)", "Éteindre sa machine depuis son lit ou en quittant la pièce", "system_command", "ready", "Windows", {"action": "shutdown_prompt"})
add_ex("system", "Tuer le Processus Non Répondant (Kill Task)", "Ferme de force la fenêtre bloquée au premier plan", "taskkill /f /pid via GetForegroundWindow", "Débloquer un jeu ou une application figée sans ouvrir le gestionnaire", "system_command", "ready", "Windows", {"action": "kill_foreground_process"})
add_ex("system", "Redémarrer l'Explorateur Windows (explorer.exe)", "Relance explorer.exe en cas de barre des tâches bloquée", "PowerShell Stop-Process -Name explorer", "Réparer les bugs d'affichage de la barre des tâches instantanément", "system_command", "ready", "Windows", {"cmd": "powershell -Command Stop-Process -Name explorer -Force"})
add_ex("system", "Bascule Wi-Fi Actif / Inactif", "Active ou désactive l'interface réseau Wi-Fi", "NetAdapter PowerShell commands", "Couper les ondes ou forcer la connexion Ethernet", "system_command", "ready", "Droits admin", {"action": "toggle_wifi"})
add_ex("system", "Bascule Bluetooth Actif / Inactif", "Ouvre la page des paramètres Bluetooth pour connexion rapide", "ms-settings:bluetooth", "Appairer ou reconnecter une manette ou écouteurs", "app_launch", "ready", "Windows 10/11", {"uri": "ms-settings:bluetooth"})
add_ex("system", "Vider le Cache DNS (ipconfig /flushdns)", "Nettoie le cache de résolution de noms de domaine", "Windows Networking command", "Résoudre un problème d'accès à un site fraîchement mis à jour", "system_command", "ready", "Windows", {"cmd": "ipconfig /flushdns"})
add_ex("system", "Informations Système Rapides", "Affiche une notification avec la version Windows, uptime et IP locale", "Sysinfo summary", "Vérifier son IP locale ou son temps de fonctionnement", "system_command", "ready", "Windows", {"action": "show_sysinfo"})
add_ex("system", "Générer Rapport Santé Batterie (Laptops)", "Génère et ouvre le rapport officiel powercfg /batteryreport", "Windows Powercfg utility", "Inspecter la capacité résiduelle et l'usure de sa batterie", "system_command", "ready", "Ordinateur portable", {"cmd": "powershell -Command powercfg /batteryreport /output $env:TEMP\\battery.html; Start-Process $env:TEMP\\battery.html"})
add_ex("system", "Mode Performance Maximale (Plan d'Alimentation)", "Active le plan d'énergie Performances optimales", "powercfg /setactive", "Débloquer toute la puissance CPU pour un calcul lourd ou jeu", "system_command", "ready", "Windows", {"action": "set_power_high"})
add_ex("system", "Mode Économie d'Énergie", "Bascule sur le plan d'économie d'énergie", "powercfg /setactive", "Augmenter l'autonomie sur batterie et réduire la chauffe", "system_command", "ready", "Windows", {"action": "set_power_saver"})
add_ex("system", "Git Status Rapide", "Exécute git status dans le dossier du projet et affiche le résultat", "Developer workflow deck", "Vérifier les fichiers modifiés d'un coup d'oeil", "dev_command", "ready", "Git installé", {"cmd": "git status -s"})
add_ex("system", "Git Commit & Push Rapide", "Ouvre la boîte de dialogue pour commiter les changements en cours", "Git workflow", "Sauvegarder son travail sur le serveur distant", "dev_command", "backlog", "Dépôt git configuré", {})
add_ex("system", "Docker : Arrêter tous les Conteneurs", "Stoppe tous les conteneurs Docker en cours d'exécution", "Docker CLI macro", "Libérer immédiatement la RAM et le processeur", "dev_command", "ready", "Docker installé", {"cmd": "docker stop $(docker ps -q)"})
add_ex("system", "Docker : Relancer les Conteneurs", "Relance les services docker compose du dossier", "Docker Compose deck", "Redémarrer son environnement de développement local", "dev_command", "ready", "Docker installé", {"cmd": "docker compose restart"})
add_ex("system", "Docker : Voir les Conteneurs Actifs (docker ps)", "Ouvre un terminal affichant la liste des conteneurs en vie", "Docker CLI", "Vérifier la santé de ses conteneurs locaux", "dev_command", "ready", "Docker", {"cmd": "cmd.exe /k docker ps"})
add_ex("system", "Ouvrir PowerShell Admin", "Ouvre une console PowerShell avec les privilèges administrateur", "Windows Terminal / RunAs", "Effectuer une commande système sans faire clic droit", "system_command", "ready", "Windows", {"cmd": "powershell -Command Start-Process powershell -Verb runAs"})
add_ex("system", "Nettoyage de Disque Windows (cleanmgr)", "Lance l'utilitaire officiel de nettoyage de disque", "cleanmgr.exe", "Purger les fichiers d'anciennes mises à jour Windows", "app_launch", "ready", "Windows", {"cmd": "cleanmgr.exe"})
add_ex("system", "Vérifier Mises à Jour Windows (Windows Update)", "Ouvre la page de recherche des mises à jour Windows", "ms-settings:windowsupdate", "Garder son PC sécurisé et à jour", "app_launch", "ready", "Windows 10/11", {"uri": "ms-settings:windowsupdate"})
add_ex("system", "Lancer Vérificateur des Fichiers Système (sfc /scannow)", "Démarre l'analyse d'intégrité de Windows en console", "Windows SFC utility", "Diagnostiquer et réparer des corruptions système", "system_command", "ready", "Droits admin", {"cmd": "powershell -Command Start-Process cmd -ArgumentList '/k sfc /scannow' -Verb runAs"})
add_ex("system", "Ouvrir Services Windows (services.msc)", "Lance la console de gestion des services d'arrière-plan", "services.msc", "Démarrer ou arrêter manuellement un service Windows", "app_launch", "ready", "Windows", {"cmd": "services.msc"})
add_ex("system", "Ouvrir Observateur d'Événements (eventvwr.msc)", "Ouvre les journaux système et d'applications", "eventvwr.msc", "Comprendre la cause d'un crash récent", "app_launch", "ready", "Windows", {"cmd": "eventvwr.msc"})
add_ex("system", "Ouvrir Éditeur du Registre (regedit)", "Lance regedit avec élévation de privilèges", "regedit.exe", "Consulter ou modifier une clé de configuration avancée", "app_launch", "ready", "Windows", {"cmd": "regedit.exe"})
add_ex("system", "Ouvrir Gestionnaire de Périphériques (devmgmt.msc)", "Affiche la liste du matériel connecté et pilotes", "devmgmt.msc", "Vérifier la reconnaissance d'un périphérique USB ou carte", "app_launch", "ready", "Windows", {"cmd": "devmgmt.msc"})
add_ex("system", "Ouvrir Gestion des Disques (diskmgmt.msc)", "Affiche les partitions et disques durs connectés", "diskmgmt.msc", "Formater ou partitionner une clé USB ou un SSD", "app_launch", "ready", "Windows", {"cmd": "diskmgmt.msc"})
add_ex("system", "Ouvrir Moniteur de Ressources (resmon.exe)", "Ouvre le moniteur détaillé des accès disque, réseau et CPU", "resmon.exe", "Identifier quel processus sature le disque ou le réseau", "app_launch", "ready", "Windows", {"cmd": "resmon.exe"})
add_ex("system", "Sauvegarde Rapide Point de Restauration", "Crée un point de restauration système Windows immédiat", "PowerShell Checkpoint-Computer", "Sécuriser l'état du système avant d'installer un pilote", "system_command", "ready", "Droits admin", {"cmd": "powershell -Command Checkpoint-Computer -Description 'StreamDeckRestorePoint' -RestorePointType 'MODIFY_SETTINGS'"})
add_ex("system", "Activer / Désactiver Touchpad Ordinateur Portable", "Ouvre la page des paramètres du pavé tactile", "ms-settings:devices-touchpad", "Désactiver le touchpad quand on branche une souris", "app_launch", "ready", "Ordinateur portable", {"uri": "ms-settings:devices-touchpad"})
add_ex("system", "Éjecter Clé USB en Toute Sécurité", "Ouvre la liste des périphériques amovibles pour éjection propre", "Windows Safely Remove Hardware", "Éviter la corruption de données sur support USB", "system_command", "ready", "Windows", {"cmd": "rundll32.exe shell32.dll,Control_RunDLL hotplug.dll"})

print(f"Total structured use cases generated: {len(raw_examples)}")
with open(r"d:\StreamDeckPerso\actions_catalog.json", "w", encoding="utf-8") as f:
    json.dump(raw_examples, f, ensure_ascii=False, indent=2)

print("actions_catalog.json written successfully.")
