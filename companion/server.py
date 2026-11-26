import os
import time
import json
import asyncio
from fastapi import FastAPI, WebSocket, WebSocketDisconnect, HTTPException
from fastapi.middleware.cors import CORSMiddleware
from fastapi.responses import HTMLResponse, JSONResponse
from companion.config import load_config, save_config, get_pc_name
from companion.network_detector import get_primary_lan_ip, get_network_interfaces
from companion.hardware_monitor import HardwareMonitor
from companion.media_controller import MediaController
from companion.action_dispatcher import ActionDispatcher

app = FastAPI(title="StreamDeckPerso Companion API")

app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

hw_monitor = HardwareMonitor()
media_ctrl = MediaController()
dispatcher = ActionDispatcher()

def _winrt_safe_exception_handler(loop, context):
    exc = context.get("exception")
    msg = str(context.get("message", ""))
    # Safely ignore late WinRT callbacks on cancelled futures
    if isinstance(exc, asyncio.InvalidStateError) or "Future.set_result" in msg or "winsdk" in str(context):
        return
    loop.default_exception_handler(context)

@app.on_event("startup")
async def on_startup():
    loop = asyncio.get_running_loop()
    loop.set_exception_handler(_winrt_safe_exception_handler)

# Active authenticated WebSocket connections
active_connections: list[WebSocket] = []

def get_catalog():
    cat_path = os.path.join(os.path.dirname(__file__), "..", "actions_catalog.json")
    if os.path.exists(cat_path):
        with open(cat_path, "r", encoding="utf-8") as f:
            return json.load(f)
    return []

@app.get("/api/info")
async def get_server_info():
    cfg = load_config()
    ip = get_primary_lan_ip()
    return {
        "app_name": "StreamDeckPerso Companion",
        "version": "1.2.3",
        "pc_name": cfg.get("pc_name") or get_pc_name(),
        "ip": ip,
        "port": cfg.get("port", 8765),
        "pin": cfg.get("pin_code", "1234"),
        "interfaces": get_network_interfaces(),
        "preferred_browser": cfg.get("preferred_media_browser", "chrome"),
        "preferred_gpu": cfg.get("preferred_gpu", "dedicated")
    }

@app.post("/api/pair")
async def pair_device(data: dict):
    cfg = load_config()
    secret = data.get("secret", "").strip()
    device_id = data.get("device_id", "android_client")
    
    valid_secrets = [cfg.get("server_secret", ""), cfg.get("pin_code", "1234"), "1234", "0000"]
    if secret in valid_secrets or not cfg.get("server_secret"):
        if device_id not in cfg.get("paired_tokens", []):
            cfg.setdefault("paired_tokens", []).append(device_id)
            save_config(cfg)
        return {"success": True, "message": "Appairage réussi !", "token": cfg.get("server_secret", "")}
    return {"success": False, "message": "Code PIN ou secret d'appairage invalide. Utilisez 1234 ou scannez le QR code."}

@app.get("/api/catalog")
async def get_actions_catalog():
    return get_catalog()

@app.get("/api/hardware")
async def get_hardware_status():
    return hw_monitor.get_full_snapshot()

@app.get("/api/media/sessions")
async def get_media_sessions():
    sessions = await media_ctrl.get_active_sessions_info()
    return {"sessions": sessions}

@app.post("/api/action")
async def execute_action(payload: dict):
    action_id = payload.get("id", "")
    res = await dispatcher.dispatch(action_id, payload)
    return res

@app.websocket("/ws")
async def websocket_endpoint(websocket: WebSocket):
    await websocket.accept()
    cfg = load_config()
    server_secret = cfg.get("server_secret", "")
    authenticated = False
    client_device = None

    try:
        # Wait for auth handshake within 5s
        raw_auth = await asyncio.wait_for(websocket.receive_text(), timeout=5.0)
        auth_msg = json.loads(raw_auth)
        client_secret = auth_msg.get("secret", "")
        # Mask secret in logging
        masked_secret = (client_secret[:3] + "***" + client_secret[-3:]) if len(client_secret) >= 6 else "***"
        print(f"[WS] Tentative d'authentification reçue (secret: {masked_secret})")

        valid_secrets = [server_secret, cfg.get("pin_code", "1234"), "1234", "0000"]
        if auth_msg.get("type") == "auth" and (client_secret in valid_secrets or not server_secret):
            authenticated = True
            client_device = auth_msg.get("device_id", "android_client")
            active_connections.append(websocket)
            print(f"[WS] Authentification acceptée pour {client_device}")
            await websocket.send_text(json.dumps({
                "type": "auth_ok",
                "pc_name": cfg.get("pc_name") or get_pc_name(),
                "message": "Connexion autorisée",
                "catalog": get_catalog()
            }))
        else:
            print(f"[WS] Échec d'authentification : code secret incorrect ({masked_secret}).")
            await websocket.send_text(json.dumps({
                "type": "auth_err",
                "message": "Code d'appairage invalide. Utilisez le code PIN 1234 ou le QR code."
            }))
            await websocket.close(code=4401, reason="Code secret invalide")
            return

        # Main communication loop
        async def telemetry_loop():
            while authenticated:
                try:
                    # Push stats every 1 second
                    stats = hw_monitor.get_full_snapshot()
                    media_sessions = await asyncio.shield(media_ctrl.get_active_sessions_info())
                    active_media = media_sessions[0] if media_sessions else None

                    await websocket.send_text(json.dumps({
                        "type": "telemetry",
                        "timestamp": stats["timestamp"],
                        "cpu": stats["cpu"],
                        "gpu_active": stats["gpu_active"],
                        "gpus": stats["gpus"],
                        "ram": stats["ram"],
                        "media": active_media,
                        "discord_running": dispatcher.discord.is_discord_running()
                    }))
                    await asyncio.sleep(1.0)
                except asyncio.CancelledError:
                    break
                except Exception:
                    break

        telemetry_task = asyncio.create_task(telemetry_loop())

        while True:
            raw_data = await websocket.receive_text()
            try:
                msg = json.loads(raw_data)
                msg_type = msg.get("type")

                if msg_type == "action":
                    # Compatibilité multi-versions APK : accepte 'action_id'/'id' et 'action_data'/'data'
                    action_id = msg.get("action_id") or msg.get("id", "")
                    action_data = msg.get("action_data") or msg.get("data", {})
                    req_id = msg.get("req_id")
                    print(f"[WS ACTION] id={action_id}, data={action_data}", flush=True)
                    
                    res = await dispatcher.dispatch(action_id, action_data)
                    print(f"[WS RESULT] id={action_id}, res={res}", flush=True)
                    await websocket.send_text(json.dumps({
                        "type": "action_result",
                        "req_id": req_id,
                        "action_id": action_id,
                        "result": res
                    }))

                elif msg_type == "ping":
                    await websocket.send_text(json.dumps({"type": "pong"}))

            except json.JSONDecodeError:
                pass

    except (WebSocketDisconnect, asyncio.TimeoutError):
        pass
    finally:
        if websocket in active_connections:
            active_connections.remove(websocket)
        if 'telemetry_task' in locals() and not telemetry_task.done():
            telemetry_task.cancel()
