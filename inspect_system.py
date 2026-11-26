import os
import sys
import subprocess
import json
import shutil
import socket

def run_ps(cmd):
    try:
        p = subprocess.run(["powershell", "-NoProfile", "-Command", cmd], capture_output=True, text=True, timeout=15)
        return p.stdout.strip()
    except Exception as e:
        return f"Error: {e}"

def main():
    report = {}
    
    # 1. Spotify detection
    spotify_checks = [
        os.path.expandvars(r"%APPDATA%\Spotify\Spotify.exe"),
        os.path.expandvars(r"%LOCALAPPDATA%\Microsoft\WindowsApps\Spotify.exe"),
        os.path.expandvars(r"%PROGRAMFILES%\Spotify\Spotify.exe"),
        os.path.expandvars(r"%PROGRAMFILES(X86)%\Spotify\Spotify.exe")
    ]
    report["spotify_paths"] = [p for p in spotify_checks if os.path.exists(p)]
    # AppX packages
    appx = run_ps("Get-AppxPackage -Name *Spotify* | Select-Object Name, PackageFullName, InstallLocation | ConvertTo-Json")
    report["spotify_appx"] = appx

    # 2. Network interfaces
    net = run_ps("Get-NetIPAddress -AddressFamily IPv4 | Select-Object InterfaceAlias, IPAddress, InterfaceIndex | ConvertTo-Json")
    report["network_ips"] = net
    adapters = run_ps("Get-NetAdapter | Select-Object Name, InterfaceDescription, Status, MacAddress | ConvertTo-Json")
    report["network_adapters"] = adapters

    # 3. Discord detection
    discord_paths = [
        os.path.expandvars(r"%LOCALAPPDATA%\Discord"),
        os.path.expandvars(r"%APPDATA%\discord")
    ]
    report["discord_dirs"] = [p for p in discord_paths if os.path.exists(p)]
    report["discord_running"] = run_ps("(Get-Process -Name Discord -ErrorAction SilentlyContinue).Count")

    # 4. Media sessions / GSMTC check
    # Windows.Media.Control.GlobalSystemMediaTransportControlsSessionManager
    gsm_check = run_ps("""
Add-Type -AssemblyName System.Runtime.WindowsRuntime
$asTaskGeneric = ([System.WindowsRuntimeSystemExtensions].GetMethods() | Where-Object { $_.Name -eq 'AsTask' -and $_.GetParameters().Count -eq 1 -and $_.GetParameters()[0].ParameterType.Name -eq 'IAsyncOperation`1' })[0]
Function Await($WinRtTask, $ResultType) {
    $asTask = $asTaskGeneric.MakeGenericMethod($ResultType)
    $netTask = $asTask.Invoke($null, @($WinRtTask))
    $netTask.Wait(-1) | Out-Null
    $netTask.Result
}
[Windows.Media.Control.GlobalSystemMediaTransportControlsSessionManager, Windows.Media, ContentType=WindowsRuntime] | Out-Null
$manager = Await ([Windows.Media.Control.GlobalSystemMediaTransportControlsSessionManager]::RequestAsync()) ([Windows.Media.Control.GlobalSystemMediaTransportControlsSessionManager])
$sessions = $manager.GetSessions()
$sessions | ForEach-Object { $_.SourceAppId }
""")
    report["media_sessions"] = gsm_check

    # 5. Developer tools
    tools = ["winget", "node", "npm", "javac", "java", "dotnet", "git", "python", "adb", "gradle", "makensis", "iscc"]
    report["tools"] = {t: shutil.which(t) for t in tools}

    # 6. Android SDK detection
    android_locs = [
        os.path.expandvars(r"%LOCALAPPDATA%\Android\Sdk"),
        r"C:\Android\Sdk",
        r"C:\Android",
        os.path.expandvars(r"%USERPROFILE%\Android\Sdk")
    ]
    report["android_sdk_locations"] = [p for p in android_locs if os.path.exists(p)]
    
    print(json.dumps(report, indent=2))

if __name__ == "__main__":
    main()
