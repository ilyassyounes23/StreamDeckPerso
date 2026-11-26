import os
import pythoncom
from pycaw.pycaw import AudioUtilities, IAudioEndpointVolume

class AudioController:
    """
    Contrôleur audio officiel Windows utilisant l'API CoreAudio (via pycaw).
    Permet de lire et régler avec précision le volume principal et la sourdine (Mute),
    sans simuler de frappes clavier aveugles.
    """
    def __init__(self):
        pass

    def _get_volume_endpoint(self):
        pythoncom.CoInitialize()
        device = AudioUtilities.GetSpeakers()
        if not device:
            raise RuntimeError("Aucun périphérique audio de sortie (Speakers) détecté sous Windows.")
        return device, device.EndpointVolume

    def get_audio_status(self):
        try:
            device, endpoint = self._get_volume_endpoint()
            device_name = getattr(device, "FriendlyName", "Périphérique audio Windows")
            scalar = endpoint.GetMasterVolumeLevelScalar()
            vol_pct = round(scalar * 100)
            is_muted = bool(endpoint.GetMute())
            return {
                "success": True,
                "device": device_name,
                "volume": vol_pct,
                "muted": is_muted
            }
        except Exception as e:
            return {
                "success": False,
                "error": str(e)
            }
        finally:
            pythoncom.CoUninitialize()

    def change_volume(self, delta_pct: int):
        """
        Ajuste le volume principal de +/- delta_pct (ex: +5 ou -5).
        Retourne le volume exact avant et après.
        """
        try:
            device, endpoint = self._get_volume_endpoint()
            device_name = getattr(device, "FriendlyName", "Haut-parleurs")
            scalar_before = endpoint.GetMasterVolumeLevelScalar()
            vol_before = round(scalar_before * 100)

            # Calcul du nouveau niveau (clamped 0.0 .. 1.0)
            new_scalar = max(0.0, min(1.0, scalar_before + (delta_pct / 100.0)))
            endpoint.SetMasterVolumeLevelScalar(new_scalar, None)
            
            # Lecture du volume réel après changement
            scalar_after = endpoint.GetMasterVolumeLevelScalar()
            vol_after = round(scalar_after * 100)
            is_muted = bool(endpoint.GetMute())

            # Si le son était coupé et qu'on augmente le volume, réactiver le son
            if is_muted and delta_pct > 0:
                endpoint.SetMute(0, None)
                is_muted = False

            sign = "+" if delta_pct > 0 else ""
            return {
                "success": True,
                "action": "volume_change",
                "device": device_name,
                "vol_before": vol_before,
                "vol_after": vol_after,
                "volume": vol_after,
                "muted": is_muted,
                "message": f"Volume : {vol_after}% ({sign}{delta_pct}%)"
            }
        except Exception as e:
            return {
                "success": False,
                "error": str(e),
                "message": f"Erreur réglage volume : {e}"
            }
        finally:
            pythoncom.CoUninitialize()

    def toggle_mute(self):
        """
        Bascule l'état muet / non-muet du son général Windows.
        """
        try:
            device, endpoint = self._get_volume_endpoint()
            device_name = getattr(device, "FriendlyName", "Haut-parleurs")
            was_muted = bool(endpoint.GetMute())
            new_muted = not was_muted
            endpoint.SetMute(int(new_muted), None)

            current_scalar = endpoint.GetMasterVolumeLevelScalar()
            vol_pct = round(current_scalar * 100)

            status_str = "Son coupé (Muet)" if new_muted else f"Son rétabli ({vol_pct}%)"
            return {
                "success": True,
                "action": "mute_toggle",
                "device": device_name,
                "muted": new_muted,
                "volume": vol_pct,
                "message": status_str,
                "label": "Son Muet" if new_muted else "Son Actif"
            }
        except Exception as e:
            return {
                "success": False,
                "error": str(e),
                "message": f"Erreur sourdine audio : {e}"
            }
        finally:
            pythoncom.CoUninitialize()
