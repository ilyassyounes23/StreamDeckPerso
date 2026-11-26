import os
import struct
import json
import time

def test_discord_ipc():
    pipe_path = r'\\.\pipe\discord-ipc-0'
    if not os.path.exists(pipe_path):
        print("Discord pipe 0 does not exist.")
        return
    print("Testing connection to Discord IPC pipe...")
    try:
        with open(pipe_path, 'r+b', buffering=0) as f:
            # Opcode 0 = Handshake: {"v": 1, "client_id": "..."}
            # We can use a standard public Discord application ID or our custom ID
            client_id = "1172836239824683058" # example public client ID or custom
            payload = json.dumps({"v": 1, "client_id": client_id}).encode('utf-8')
            msg = struct.pack('<II', 0, len(payload)) + payload
            f.write(msg)
            
            # Read response
            header = f.read(8)
            if header and len(header) == 8:
                op, length = struct.unpack('<II', header)
                data = f.read(length)
                resp = json.loads(data.decode('utf-8'))
                print("Discord IPC Handshake response:", resp.get("cmd"), resp.get("evt"))
            else:
                print("No header returned from Discord IPC.")
    except Exception as e:
        print("Discord IPC exception:", e)

if __name__ == '__main__':
    test_discord_ipc()
