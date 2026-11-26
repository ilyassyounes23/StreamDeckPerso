import os
import sys
import urllib.request
import zipfile
import subprocess
import shutil

SDK_DIR = os.path.expandvars(r"%LOCALAPPDATA%\Android\Sdk")
CMDLINE_URL = "https://dl.google.com/android/repository/commandlinetools-win-11076708_latest.zip"
ZIP_PATH = os.path.join(SDK_DIR, "cmdline-tools.zip")

def log(msg):
    print(f"[SDK-SETUP] {msg}", flush=True)

def setup_sdk():
    os.makedirs(SDK_DIR, exist_ok=True)
    latest_dir = os.path.join(SDK_DIR, "cmdline-tools", "latest")
    
    if not os.path.exists(os.path.join(latest_dir, "bin", "sdkmanager.bat")):
        log(f"Downloading Android Command Line Tools from {CMDLINE_URL}...")
        urllib.request.urlretrieve(CMDLINE_URL, ZIP_PATH)
        log("Extracting cmdline-tools...")
        with zipfile.ZipFile(ZIP_PATH, 'r') as zip_ref:
            zip_ref.extractall(SDK_DIR)
        
        # Google extracts into SDK_DIR/cmdline-tools/...
        # SDK manager expects it in SDK_DIR/cmdline-tools/latest/
        extracted_tools = os.path.join(SDK_DIR, "cmdline-tools")
        temp_dir = os.path.join(SDK_DIR, "cmdline-tools-temp")
        if os.path.exists(latest_dir):
            shutil.rmtree(latest_dir)
        
        # If extracted directly inside cmdline-tools
        inner_bin = os.path.join(extracted_tools, "bin")
        if os.path.exists(inner_bin):
            os.rename(extracted_tools, temp_dir)
            os.makedirs(extracted_tools, exist_ok=True)
            os.rename(temp_dir, latest_dir)
        
        if os.path.exists(ZIP_PATH):
            os.remove(ZIP_PATH)
        log("cmdline-tools extracted to " + latest_dir)

    sdkmanager = os.path.join(latest_dir, "bin", "sdkmanager.bat")
    if not os.path.exists(sdkmanager):
        log(f"Error: {sdkmanager} not found!")
        sys.exit(1)

    log("Accepting licenses and installing platform-tools, build-tools;34.0.0, platforms;android-34...")
    # Accept licenses
    cmd_lic = f'echo y | "{sdkmanager}" --licenses'
    subprocess.run(cmd_lic, shell=True, env=dict(os.environ, ANDROID_HOME=SDK_DIR))

    # Install packages
    cmd_inst = f'echo y | "{sdkmanager}" "platform-tools" "build-tools;34.0.0" "platforms;android-34"'
    subprocess.run(cmd_inst, shell=True, env=dict(os.environ, ANDROID_HOME=SDK_DIR))
    log("Android SDK setup completed successfully!")

if __name__ == "__main__":
    setup_sdk()
