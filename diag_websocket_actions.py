import asyncio
import json
import websockets
import os

async def test_websocket_actions():
    cfg_path = os.path.expandvars(r"%APPDATA%\StreamDeckPerso\config.json")
    with open(cfg_path, 'r', encoding='utf-8') as f:
        cfg = json.load(f)
    secret = cfg.get("server_secret", "")

    uri = "ws://127.0.0.1:8765/ws"
    print(f"Connecting to {uri}...")
    async with websockets.connect(uri) as ws:
        # Auth
        await ws.send(json.dumps({"type": "auth", "secret": secret, "device_id": "diag_test"}))
        auth_resp = json.loads(await ws.recv())
        print("Auth response:", auth_resp)

        # 1. Test Pause Video
        print("\n--- TEST 1: Pause Video ---")
        req1 = {
            "type": "action",
            "action_id": "act_001",
            "action_data": {"mechanism": "gsmtc_media"},
            "req_id": "req_1",
            "timestamp": 0
        }
        await ws.send(json.dumps(req1))
        # Wait for response
        for _ in range(5):
            msg = json.loads(await ws.recv())
            if msg.get("type") == "action_result" and msg.get("req_id") == "req_1":
                print("Result 1 (Pause Video):", msg)
                break

        # 2. Test Show Desktop
        print("\n--- TEST 2: Afficher le Bureau (as sent by app: act_106) ---")
        req2 = {
            "type": "action",
            "action_id": "act_106",
            "action_data": {"mechanism": "system_hotkey", "preset_data": {"keys": ["win", "d"]}},
            "req_id": "req_2",
            "timestamp": 0
        }
        await ws.send(json.dumps(req2))
        for _ in range(5):
            msg = json.loads(await ws.recv())
            if msg.get("type") == "action_result" and msg.get("req_id") == "req_2":
                print("Result 2 (Afficher le Bureau):", msg)
                break

        # 3. Test Catalog Action: act_181 (Calculatrice)
        print("\n--- TEST 3: Catalog Action act_181 (Calculatrice) ---")
        req3 = {
            "type": "action",
            "action_id": "act_181",
            "action_data": {"mechanism": "app_launch", "preset_data": {"exe": "calc.exe"}},
            "req_id": "req_3",
            "timestamp": 0
        }
        await ws.send(json.dumps(req3))
        for _ in range(5):
            msg = json.loads(await ws.recv())
            if msg.get("type") == "action_result" and msg.get("req_id") == "req_3":
                print("Result 3 (Calculatrice):", msg)
                break

        # 4. Test Catalog Action as sent by card.onclick:
        # In app.js: onclick="app.triggerAction('', )"
        # The whole item is passed as actionData!
        print("\n--- TEST 4: Catalog Action as sent by card in app.js ---")
        # Load item act_036 from catalog
        with open('actions_catalog.json', 'r', encoding='utf-8') as f:
            cat = json.load(f)
        item_036 = next((x for x in cat if x['id'] == 'act_036'), None)
        print("Item 036 payload:", item_036)
        req4 = {
            "type": "action",
            "action_id": item_036['id'],
            "action_data": item_036,
            "req_id": "req_4",
            "timestamp": 0
        }
        await ws.send(json.dumps(req4))
        for _ in range(5):
            msg = json.loads(await ws.recv())
            if msg.get("type") == "action_result" and msg.get("req_id") == "req_4":
                print("Result 4 (Volume mute):", msg)
                break

asyncio.run(test_websocket_actions())
