import asyncio
import json
import os
import sys
import time
import psutil
import urllib.request
import websockets

# Include companion in path
sys.path.insert(0, r"d:\StreamDeckPerso")
from companion.config import load_config

PORT = 8765
BASE_URL = f"http://127.0.0.1:{PORT}"
WS_URL = f"ws://127.0.0.1:{PORT}/ws"

def get_companion_pid():
    for p in psutil.process_iter(['pid', 'name', 'exe']):
        try:
            if p.info['name'] and 'StreamDeckPerso' in p.info['name']:
                return p.info['pid']
        except Exception:
            pass
    return None

def test_http_info():
    req = urllib.request.Request(f"{BASE_URL}/api/info")
    with urllib.request.urlopen(req, timeout=3) as response:
        assert response.status == 200
        data = json.loads(response.read().decode('utf-8'))
        return data

async def connect_and_auth(secret):
    ws = await websockets.connect(WS_URL, close_timeout=2)
    auth_payload = {
        "type": "auth",
        "secret": secret,
        "device_id": "test_e2e_client"
    }
    await ws.send(json.dumps(auth_payload))
    res_str = await asyncio.wait_for(ws.recv(), timeout=3.0)
    res = json.loads(res_str)
    if res.get("type") != "auth_ok":
        raise ValueError(f"Auth failed: {res}")
    return ws

async def run_ws_tests():
    cfg = load_config()
    secret = cfg.get("server_secret", "")

    # 1. Benchmark 20 rapid reconnects with authentication
    reconnect_times = []
    for i in range(20):
        t0 = time.time()
        ws = await connect_and_auth(secret)
        # Send a quick ping
        await ws.send(json.dumps({"type": "ping", "req_id": f"p_{i}"}))
        await ws.close()
        reconnect_times.append(time.time() - t0)

    # 2. Test live actions via authenticated WebSocket
    action_results = {}
    test_actions = [
        ("act_001", "Pause Vidéo (SMTC)"),
        ("act_101", "Afficher le Bureau (Shell.ToggleDesktop)"),
        ("act_002", "Lancer Spotify (Store Execution Alias / Protocol)"),
        ("act_071", "Micro Discord (Global Toggle Controller)"),
        ("act_181", "Action Catalogue (Preset VS Code / Dev)")
    ]

    ws = await connect_and_auth(secret)
    try:
        for act_id, act_label in test_actions:
            req_id = f"test_{act_id}_{int(time.time())}"
            payload = {
                "type": "action",
                "action_id": act_id,
                "req_id": req_id,
                "payload": {"id": act_id}
            }
            await ws.send(json.dumps(payload))
            
            # Read messages until we get our action_result (filter out telemetry)
            got_result = False
            for _ in range(10):
                msg_str = await asyncio.wait_for(ws.recv(), timeout=4.0)
                msg_data = json.loads(msg_str)
                if msg_data.get("type") == "action_result" and msg_data.get("req_id") == req_id:
                    action_results[act_id] = {
                        "label": act_label,
                        "response": msg_data.get("result")
                    }
                    got_result = True
                    break
            if not got_result:
                action_results[act_id] = {
                    "label": act_label,
                    "response": {"error": "Timeout waiting for action_result"}
                }
    finally:
        await ws.close()

    return reconnect_times, action_results

def get_process_metrics(pid):
    if not pid:
        return None
    p = psutil.Process(pid)
    # Sample CPU
    p.cpu_percent(interval=None)
    time.sleep(0.3)
    cpu = p.cpu_percent(interval=None)
    mem_info = p.memory_info()
    return {
        "pid": pid,
        "cpu_percent": cpu,
        "ram_mb": round(mem_info.rss / (1024 * 1024), 2),
        "working_set_mb": round(getattr(mem_info, 'wset', mem_info.rss) / (1024 * 1024), 2),
        "num_threads": p.num_threads(),
        "num_handles": getattr(p, 'num_handles', lambda: 'N/A')()
    }

async def main():
    print("=== 1. HTTP /api/info ===")
    info = test_http_info()
    print(f"App: {info.get('app_name')} v{info.get('version')}")
    print(f"PC: {info.get('pc_name')} | IP: {info.get('ip')}:{info.get('port')}")
    print(f"Interfaces: {len(info.get('interfaces', []))} detected")

    print("\n=== 2. Reconnection Benchmark (20 Reconnects) ===")
    reconnect_times, action_results = await run_ws_tests()
    avg_r = sum(reconnect_times) / len(reconnect_times) * 1000
    min_r = min(reconnect_times) * 1000
    max_r = max(reconnect_times) * 1000
    print(f"Reconnects: 20/20 successful")
    print(f"Latency: Avg={avg_r:.1f}ms, Min={min_r:.1f}ms, Max={max_r:.1f}ms")

    print("\n=== 3. Action Execution Verification ===")
    for act_id, data in action_results.items():
        res = data['response']
        status = "SUCCESS" if res.get("success") else ("PARTIAL" if res.get("status") in ("not_running", "unconfigured") else "FAILURE")
        print(f"[{act_id}] {data['label']}: {status} -> {json.dumps(res, ensure_ascii=False)}")

    print("\n=== 4. Resource Consumption ===")
    pid = get_companion_pid()
    metrics = get_process_metrics(pid)
    print(f"Metrics: {json.dumps(metrics, indent=2)}")

if __name__ == "__main__":
    asyncio.run(main())
