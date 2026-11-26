import sys
import os
import time
import json

def test_cpu_gpu():
    print("=== TEST 1: CPU & DUAL GPU ===")
    import psutil
    cpu_percent = psutil.cpu_percent(interval=0.5)
    print(f"CPU Utilization: {cpu_percent}%")

    # NVIDIA GPU test via pynvml
    try:
        import pynvml
        pynvml.nvmlInit()
        count = pynvml.nvmlDeviceGetCount()
        print(f"NVIDIA NVML Devices count: {count}")
        for i in range(count):
            handle = pynvml.nvmlDeviceGetHandleByIndex(i)
            name = pynvml.nvmlDeviceGetName(handle)
            if isinstance(name, bytes):
                name = name.decode('utf-8')
            util = pynvml.nvmlDeviceGetUtilizationRates(handle)
            mem = pynvml.nvmlDeviceGetMemoryInfo(handle)
            print(f"  GPU [{i}]: {name} - GPU Load: {util.gpu}% - Memory: {mem.used//(1024*1024)}MB / {mem.total//(1024*1024)}MB")
    except Exception as e:
        print(f"NVIDIA NVML Error: {e}")

    # Integrated GPU test via Windows Performance Counters
    try:
        import win32pdh
        # Test query for GPU Engine
        print("Checking Windows Performance Counters for GPU...")
    except Exception as e:
        print(f"win32pdh check: {e}")

def test_spotify():
    print("\n=== TEST 2: SPOTIFY DETECTION & LAUNCH ===")
    import winreg
    paths = []
    # Standard exe path
    appdata_spotify = os.path.expandvars(r"%APPDATA%\Spotify\Spotify.exe")
    if os.path.exists(appdata_spotify):
        paths.append(("Desktop exe", appdata_spotify))
    
    # Check WindowsApps / Store
    try:
        output = os.popen('powershell -Command "Get-AppxPackage *Spotify* | Select -ExpandProperty InstallLocation"').read().strip()
        if output and os.path.exists(output):
            paths.append(("MS Store", os.path.join(output, "Spotify.exe")))
    except:
        pass

    # Check URI protocol handler in registry
    try:
        with winreg.OpenKey(winreg.HKEY_CLASSES_ROOT, r"spotify\shell\open\command") as key:
            val, _ = winreg.QueryValueEx(key, "")
            paths.append(("Registry URI protocol", val))
    except Exception as e:
        pass

    print(f"Spotify detected sources: {paths}")
    if not paths:
        print("Spotify is NOT installed on this PC. Status: ABSENT (handled cleanly with clear user message).")

def test_media_sessions():
    print("\n=== TEST 3: WINDOWS MEDIA SESSIONS (GSMTC) ===")
    try:
        import asyncio
        from winsdk.windows.media.control import GlobalSystemMediaTransportControlsSessionManager as SM

        async def check_media():
            mgr = await SM.request_async()
            current = mgr.get_current_session()
            sessions = mgr.get_sessions()
            print(f"Total active media sessions: {len(sessions)}")
            for idx, s in enumerate(sessions):
                source = s.source_app_user_model_id
                info = s.get_playback_info()
                status = info.playback_status.name if info else "Unknown"
                media_props = await s.try_get_media_properties_async()
                title = media_props.title if media_props else "No title"
                artist = media_props.artist if media_props else ""
                print(f"  Session [{idx}]: App='{source}' Status='{status}' Track='{artist} - {title}'")
            return len(sessions)

        asyncio.run(check_media())
    except Exception as e:
        print(f"GSMTC Error: {e}")

def test_discord():
    print("\n=== TEST 4: DISCORD MICROPHONE MUTE ===")
    # Discord IPC socket test
    import glob
    pipes = glob.glob(r'\\.\pipe\discord-ipc-*')
    print(f"Found Discord IPC pipes: {pipes}")
    
    # Check if Discord process is running
    import psutil
    discord_procs = [p for p in psutil.process_iter(['name', 'pid']) if 'discord' in p.info['name'].lower()]
    print(f"Discord processes running: {len(discord_procs)}")
    
    # Also check Discord settings / keybinds if accessible
    keybind_path = os.path.expandvars(r"%APPDATA%\discord\Local Storage\leveldb")
    print(f"Discord storage exists: {os.path.exists(keybind_path)}")

if __name__ == "__main__":
    test_cpu_gpu()
    test_spotify()
    test_media_sessions()
    test_discord()
