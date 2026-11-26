import threading
import time
import urllib.request
import json
import uvicorn
import asyncio
from companion.server import app, dispatcher, hw_monitor

def test_startup():
    print("Testing server startup...")
    server = uvicorn.Server(uvicorn.Config(app, host="127.0.0.1", port=8766, log_level="error"))
    t = threading.Thread(target=server.run, daemon=True)
    t.start()
    time.sleep(1.5)

    # 1. Test /api/info
    with urllib.request.urlopen("http://127.0.0.1:8766/api/info") as resp:
        data = json.loads(resp.read().decode())
        print("GET /api/info:", data.get("pc_name"), "IP:", data.get("ip"))

    # 2. Test /api/hardware
    with urllib.request.urlopen("http://127.0.0.1:8766/api/hardware") as resp:
        hw = json.loads(resp.read().decode())
        print("GET /api/hardware: CPU", hw['cpu']['percent'], "% | GPU Dedicated:", hw['gpu_active']['percent'], "%")

    # 3. Test /api/action - Spotify Launch
    req = urllib.request.Request(
        "http://127.0.0.1:8766/api/action",
        data=json.dumps({"id": "act_002", "action": "spotify_launch"}).encode(),
        headers={"Content-Type": "application/json"}
    )
    with urllib.request.urlopen(req) as resp:
        res = json.loads(resp.read().decode())
        print("POST /api/action (Spotify):", res.get("message"))

    # 4. Test /api/action - Video Pause
    req = urllib.request.Request(
        "http://127.0.0.1:8766/api/action",
        data=json.dumps({"id": "act_001", "mechanism": "gsmtc_media"}).encode(),
        headers={"Content-Type": "application/json"}
    )
    with urllib.request.urlopen(req) as resp:
        res = json.loads(resp.read().decode())
        print("POST /api/action (Video Pause):", res.get("message"), "Status:", res.get("status"))

    # 5. Test /api/action - Discord Mute
    req = urllib.request.Request(
        "http://127.0.0.1:8766/api/action",
        data=json.dumps({"id": "act_071", "action": "discord_mute"}).encode(),
        headers={"Content-Type": "application/json"}
    )
    with urllib.request.urlopen(req) as resp:
        res = json.loads(resp.read().decode())
        print("POST /api/action (Discord Mute):", res.get("message"))

    print("\nALL SERVER ENDPOINTS & CORE ACTIONS RESPONDED SUCCESSFULLY!")
    server.should_exit = True

if __name__ == "__main__":
    test_startup()
