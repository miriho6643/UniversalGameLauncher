import os
import shutil
import subprocess
from pathlib import Path

KNOWN = {
    "Steam": [
        Path(os.environ.get("PROGRAMFILES(X86)", r"C:\Program Files (x86)")) / "Steam/steam.exe"
    ],
    "Epic Games": [
        Path(os.environ.get("PROGRAMFILES(X86)", r"C:\Program Files (x86)")) / "Epic Games/Launcher/Portal/Binaries/Win64/EpicGamesLauncher.exe"
    ],
    "GOG Galaxy": [
        Path(os.environ.get("PROGRAMFILES(X86)", r"C:\Program Files (x86)")) / "GOG Galaxy/GalaxyClient.exe"
    ],
    "EA app": [
        Path(os.environ.get("PROGRAMFILES(X86)", r"C:\Program Files (x86)")) / "Electronic Arts/EA Desktop/EA Desktop/EADesktop.exe"
    ],
    "Ubisoft Connect": [
        Path(os.environ.get("PROGRAMFILES(X86)", r"C:\Program Files (x86)")) / " Ubisoft/Ubisoft Game Launcher/UbisoftConnect.exe"
    ],
}

def detect_launchers():
    result = []
    for name, paths in KNOWN.items():
        found = next((str(p) for p in paths if p.exists()), None)
        if found:
            result.append({"name": name, "path": found, "detected": True})

    powershell = shutil.which("powershell.exe") or shutil.which("powershell")
    if powershell:
        check = subprocess.run(
            [powershell, "-NoProfile", "-NonInteractive", "-Command",
             "(Get-AppxPackage -ErrorAction SilentlyContinue | "
             "Where-Object Name -In @('Microsoft.GamingApp','Microsoft.XboxApp','Microsoft.XboxGamingOverlay','Microsoft.XboxIdentityProvider') | "
             "Select-Object -First 1) -ne $null"],
            capture_output=True,
            text=True,
        )
        if check.returncode == 0 and check.stdout.strip().lower() == "true":
            result.append({"name": "Xbox", "path": "Microsoft Store App", "detected": True})
    return result
