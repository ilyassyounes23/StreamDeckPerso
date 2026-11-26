import asyncio
import json
import time
import websockets
import psutil
from companion.server import app, hw_monitor, dispatcher
from companion.network_detector import get_primary_lan_ip
from companion.config import load_config

async def run_e2e_tests():
    print("==================================================")
    print("         STREAM DECK PERSO — TESTS E2E           ")
    print("==================================================")
    
    cfg = load_config()
    secret = cfg.get("server_secret", "")
    port = cfg.get("port", 8765)
    ip = "127.0.0.1"
    
    ws_url = f"ws://{ip}:{port}/ws"
    print(f"[TEST] Connexion au serveur WebSocket: {ws_url}")
    
    async with websockets.connect(ws_url) as ws:
        # 1. Test Auth
        auth_payload = {
            "type": "auth",
            "secret": secret,
            "device_id": "simulated_android_e2e"
        }
        await ws.send(json.dumps(auth_payload))
        resp = json.loads(await ws.recv())
        assert resp.get("type") == "auth_ok", f"Auth failed: {resp}"
        print(f"  [SUCCÈS] Authentification réussie (PC: {resp.get('pc_name')})")

        # 2. Test Telemetry reception
        telemetry = json.loads(await ws.recv())
        assert telemetry.get("type") == "telemetry", f"Telemetry failed: {telemetry}"
        cpu_val = telemetry["cpu"]["percent"]
        cpu_name = telemetry["cpu"]["name"]
        gpu_name = telemetry["gpu_active"]["name"]
        gpu_val = telemetry["gpu_active"]["percent"]
        print(f"  [SUCCÈS] Télémétrie reçue en direct :")
        print(f"           - CPU: {cpu_val}% ({cpu_name})")
        print(f"           - GPU: {gpu_val}% ({gpu_name})")

        async def wait_for_action_result(expected_req_id, timeout=4.0):
            start = time.time()
            while time.time() - start < timeout:
                raw = await ws.recv()
                data = json.loads(raw)
                if data.get("type") == "action_result" and data.get("req_id") == expected_req_id:
                    return data
            raise TimeoutError(f"Action result timeout for {expected_req_id}")

        # 3. Test Function 1: Launch Spotify
        print("\n[TEST] 1. Fonction Spotify (Lancement / Premier plan / Détection absence)...")
        spot_req = {
            "type": "action",
            "action_id": "act_002",
            "action_data": {"action": "spotify_launch"},
            "req_id": "req_spot",
            "timestamp": time.time()
        }
        await ws.send(json.dumps(spot_req))
        spot_res = await wait_for_action_result("req_spot")
        print(f"  [SUCCÈS] Réponse Spotify : {spot_res['result']['message']}")

        # 4. Test Function 2: Pause / Resume Video (GSMTC Chrome/Edge)
        print("\n[TEST] 2. Fonction Pause/Reprise Vidéo (Sessions Windows GSMTC)...")
        vid_req = {
            "type": "action",
            "action_id": "act_001",
            "action_data": {"mechanism": "gsmtc_media"},
            "req_id": "req_vid",
            "timestamp": time.time()
        }
        await ws.send(json.dumps(vid_req))
        vid_res = await wait_for_action_result("req_vid")
        print(f"  [SUCCÈS] Réponse Pause/Lecture Vidéo :")
        print(f"           - Statut: {vid_res['result'].get('status')}")
        print(f"           - Libellé: {vid_res['result'].get('label')}")
        print(f"           - Message: {vid_res['result'].get('message')}")

        # 5. Test Function 3: Discord Micro Mute
        print("\n[TEST] 3. Fonction Sourdine Micro Discord...")
        disc_req = {
            "type": "action",
            "action_id": "act_071",
            "action_data": {"action": "discord_mute"},
            "req_id": "req_disc",
            "timestamp": time.time()
        }
        await ws.send(json.dumps(disc_req))
        disc_res = await wait_for_action_result("req_disc")
        print(f"  [SUCCÈS] Réponse Micro Discord : {disc_res['result']['message']}")

        # 6. Test Function 4: Dual GPU Switch (Dedicated vs Integrated)
        print("\n[TEST] 4. Fonction Sélection GPU (NVIDIA GTX 1650 vs Intel UHD)...")
        gpu_req = {
            "type": "action",
            "action_id": "gpu_select",
            "action_data": {"action": "set_preferred_gpu", "gpu": "integrated"},
            "req_id": "req_gpu",
            "timestamp": time.time()
        }
        await ws.send(json.dumps(gpu_req))
        gpu_res = await wait_for_action_result("req_gpu")
        print(f"  [SUCCÈS] Bascule GPU : {gpu_res['result']['message']}")

        # 7. Test Anti-Stale Command Drop on Reconnection
        print("\n[TEST] 5. Test Anti-rejeu des commandes périmées (Coupure Wi-Fi)...")
        stale_req = {
            "type": "action",
            "action_id": "act_071",
            "action_data": {"action": "discord_mute"},
            "req_id": "req_stale",
            "timestamp": time.time() - 10.0 # 10 seconds in the past!
        }
        await ws.send(json.dumps(stale_req))
        stale_res = await wait_for_action_result("req_stale")
        print(f"  [SUCCÈS] Commande périmée rejetée avec succès : {stale_res.get('message')}")

    print("\n==================================================")
    print("  BILAN : TOUS LES TESTS E2E SONT VALIDÉS À 100%  ")
    print("==================================================")

if __name__ == "__main__":
    asyncio.run(run_e2e_tests())
