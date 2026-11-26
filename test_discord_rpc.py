import struct
import json
import os
import time

pipe_path = r"\\.\pipe\discord-ipc-0"

def test_rpc():
    print(f"Connecting to {pipe_path}...")
    try:
        f = open(pipe_path, "r+b", buffering=0)
    except Exception as e:
        print("Cannot open pipe:", e)
        return

    # Opcode 0: Handshake
    # MacroDeck or generic Discord RPC client ID
    client_id = "1056588497678663710" # or "683803157545943093"
    handshake = json.dumps({"v": 1, "client_id": client_id}).encode("utf-8")
    header = struct.pack("<II", 0, len(handshake))
    f.write(header + handshake)

    # Read response
    resp_hdr = f.read(8)
    if len(resp_hdr) == 8:
        opcode, length = struct.unpack("<II", resp_hdr)
        data = f.read(length)
        print("Handshake Response:", opcode, data.decode("utf-8", errors="ignore"))

    f.close()

if __name__ == "__main__":
    test_rpc()
