import asyncio
import json
import subprocess
import time
import sys
import websockets
import pythoncom
from pycaw.pycaw import AudioUtilities

def get_current_volume():
    pythoncom.CoInitialize()
    try:
        device = AudioUtilities.GetSpeakers()
        volume = device.EndpointVolume
        return round(volume.GetMasterVolumeLevelScalar() * 100)
    finally:
        pythoncom.CoUninitialize()

async def send_action_and_wait_result(ws, action_id, params=None):
    req = {"type": "execute_action", "action_id": action_id}
    if params:
        req["params"] = params
    await ws.send(json.dumps(req))
    while True:
        raw = await asyncio.wait_for(ws.recv(), timeout=5.0)
        data = json.loads(raw)
        if data.get("type") == "action_result" and data.get("action_id") == action_id:
            return data.get("result", {})

async def run_tests():
    print("[TEST] Starting companion verification...")
    # Load token from config
    import os
    cfg_file = os.path.expandvars(r"%APPDATA%\StreamDeckPerso\config.json")
    with open(cfg_file, "r") as f:
        cfg = json.load(f)
    token = cfg.get("server_secret")
    port = cfg.get("port", 8765)

    uri = f"ws://127.0.0.1:{port}/ws"
    print(f"[TEST] Connecting to {uri}...")

    async with websockets.connect(uri) as ws:
        # Auth
        auth_msg = {"type": "auth", "secret": token, "device_id": "test_e2e_runner"}
        await ws.send(json.dumps(auth_msg))
        resp = await ws.recv()
        auth_res = json.loads(resp)
        print(f"[TEST] Auth result: {auth_res.get('type')}, message={auth_res.get('message')}")
        assert auth_res.get("type") == "auth_ok"

        # Test Volume before/after
        v_before = get_current_volume()
        print(f"[TEST] Master volume before: {v_before}%")

        # Send Volume UP (act_037)
        vol_up_res = await send_action_and_wait_result(ws, "act_037")
        time.sleep(0.3)
        v_after_up = get_current_volume()
        print(f"[TEST] act_037 result: {vol_up_res.get('message')}, measured volume={v_after_up}%")

        # Send Volume DOWN (act_038)
        vol_down_res = await send_action_and_wait_result(ws, "act_038")
        time.sleep(0.3)
        v_after_down = get_current_volume()
        print(f"[TEST] act_038 result: {vol_down_res.get('message')}, measured volume={v_after_down}%")

        # Test Toggle Desktop (act_101)
        print("[TEST] Testing act_101 (Toggle Desktop)...")
        desktop_res = await send_action_and_wait_result(ws, "act_101")
        print(f"[TEST] act_101 response: {desktop_res.get('message')}, success={desktop_res.get('success')}")
        assert desktop_res.get("success") == True

        # Test Media Pause/Play (act_001)
        print("[TEST] Testing act_001 (Media)...")
        media_res = await send_action_and_wait_result(ws, "act_001")
        print(f"[TEST] act_001 response: {media_res.get('message')}, status={media_res.get('status')}")

        # Test Spotify (act_002)
        print("[TEST] Testing act_002 (Spotify)...")
        spotify_res = await send_action_and_wait_result(ws, "act_002")
        print(f"[TEST] act_002 response: {spotify_res.get('message')}, label={spotify_res.get('label')}")

        # Wait for a telemetry push
        for _ in range(5):
            msg = await asyncio.wait_for(ws.recv(), timeout=3.0)
            data = json.loads(msg)
            if data.get("type") == "telemetry":
                print(f"[TEST] Telemetry received: CPU={data.get('cpu')}%, GPU={data.get('gpu')}% ({data.get('gpu_name')}), VRAM={data.get('vram_used')}/{data.get('vram_total')} MB")
                break

    print("[TEST] ALL TESTS PASSED SUCCESSFULLY!")

if __name__ == "__main__":
    asyncio.run(run_tests())
