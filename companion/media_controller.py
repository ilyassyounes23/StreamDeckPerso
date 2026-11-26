import asyncio
import os
from winsdk.windows.media.control import (
    GlobalSystemMediaTransportControlsSessionManager as SessionManager,
    GlobalSystemMediaTransportControlsSessionPlaybackStatus as PlaybackStatus
)
from companion.config import load_config, save_config

class MediaController:
    def __init__(self):
        self._manager = None
        self._preferred_browser = load_config().get("preferred_media_browser", "chrome")

    async def _get_manager(self):
        if self._manager is None:
            self._manager = await SessionManager.request_async()
        return self._manager

    async def get_active_sessions_info(self):
        """
        Récupère toutes les sessions multimédia Windows actives (Chrome, Edge, Spotify, VLC, etc.)
        avec leur statut de lecture, titre et artiste.
        """
        try:
            mgr = await self._get_manager()
            sessions = mgr.get_sessions()
            result = []
            for s in sessions:
                source = s.source_app_user_model_id or "Inconnu"
                info = s.get_playback_info()
                status_name = "UNKNOWN"
                if info and info.playback_status:
                    if info.playback_status == PlaybackStatus.PLAYING:
                        status_name = "PLAYING"
                    elif info.playback_status == PlaybackStatus.PAUSED:
                        status_name = "PAUSED"
                    elif info.playback_status == PlaybackStatus.STOPPED:
                        status_name = "STOPPED"

                # Media title & artist
                title = ""
                artist = ""
                try:
                    media_props = await s.try_get_media_properties_async()
                    if media_props:
                        title = media_props.title or ""
                        artist = media_props.artist or ""
                except Exception:
                    pass

                # Clean app name
                clean_app = source
                src_l = source.lower()
                if "chrome" in src_l:
                    clean_app = "Google Chrome"
                elif "edge" in src_l:
                    clean_app = "Microsoft Edge"
                elif "spotify" in src_l:
                    clean_app = "Spotify"
                elif "vlc" in src_l:
                    clean_app = "VLC Media Player"
                elif "firefox" in src_l:
                    clean_app = "Firefox"

                result.append({
                    "raw_id": source,
                    "app_name": clean_app,
                    "status": status_name,
                    "title": title,
                    "artist": artist
                })
            return result
        except Exception as e:
            print(f"[MEDIA] Erreur get_active_sessions_info: {e}")
            return []

    async def toggle_video_pause(self, target_raw_id=None):
        """
        Met en pause ou relance la vidéo dans le navigateur (Chrome ou Edge),
        même si la fenêtre est en arrière-plan.
        Si Spotify et un navigateur jouent en même temps, priorité au navigateur configuré.
        """
        try:
            mgr = await self._get_manager()
            sessions = list(mgr.get_sessions())
            if not sessions:
                return {
                    "success": False,
                    "message": "Aucune session multimédia active détectée sous Windows.",
                    "status": "STOPPED",
                    "label": "Pause vidéo"
                }

            # Filter candidates
            cfg = load_config()
            pref_browser = cfg.get("preferred_media_browser", "chrome").lower()

            target_session = None

            # 1. If explicit target requested
            if target_raw_id:
                for s in sessions:
                    if s.source_app_user_model_id == target_raw_id:
                        target_session = s
                        break

            # 2. Priority: configured browser (Chrome or Edge)
            if not target_session:
                browser_sessions = [s for s in sessions if pref_browser in (s.source_app_user_model_id or "").lower()]
                if browser_sessions:
                    target_session = browser_sessions[0]

            # 3. Fallback to any browser
            if not target_session:
                any_browser = [s for s in sessions if any(b in (s.source_app_user_model_id or "").lower() for b in ["chrome", "msedge", "edge", "firefox"])]
                if any_browser:
                    target_session = any_browser[0]

            # 4. Fallback to current session
            if not target_session:
                target_session = mgr.get_current_session() or sessions[0]

            # Current state before toggle
            playback_info = target_session.get_playback_info()
            was_playing = playback_info and (playback_info.playback_status == PlaybackStatus.PLAYING)

            # Execute toggle
            toggle_ok = await target_session.try_toggle_play_pause_async()
            await asyncio.sleep(0.15) # Wait for status change to propagate

            # Read new status
            new_info = target_session.get_playback_info()
            new_status = "UNKNOWN"
            if new_info and new_info.playback_status:
                if new_info.playback_status == PlaybackStatus.PLAYING:
                    new_status = "PLAYING"
                elif new_info.playback_status == PlaybackStatus.PAUSED:
                    new_status = "PAUSED"
                elif new_info.playback_status == PlaybackStatus.STOPPED:
                    new_status = "STOPPED"
            else:
                # If cannot read new status directly, toggle inferred
                new_status = "PAUSED" if was_playing else "PLAYING"

            media_props = None
            try:
                media_props = await target_session.try_get_media_properties_async()
            except Exception:
                pass
            
            title = media_props.title if media_props else ""
            app_id = target_session.source_app_user_model_id or ""
            app_label = "Chrome" if "chrome" in app_id.lower() else ("Edge" if "edge" in app_id.lower() else "Média")

            label = "Mettre en pause" if new_status == "PLAYING" else "Reprendre la lecture"

            return {
                "success": toggle_ok,
                "status": new_status,
                "label": label,
                "app": app_label,
                "title": title,
                "message": f"{app_label} : {label.lower()}"
            }
        except Exception as e:
            print(f"[MEDIA] Erreur toggle_video_pause: {e}")
            return {
                "success": False,
                "message": f"Erreur contrôle média: {str(e)}",
                "status": "ERROR",
                "label": "Pause vidéo"
            }

    def set_preferred_browser(self, browser_name: str):
        """
        Mémorise le navigateur choisi (chrome ou msedge) pour les contrôles multimédias.
        """
        cfg = load_config()
        cfg["preferred_media_browser"] = browser_name.lower()
        save_config(cfg)
        self._preferred_browser = browser_name.lower()
        return True
