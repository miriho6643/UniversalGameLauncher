import json
from pathlib import Path
from launchers.base import LauncherAdapter

class EpicAdapter(LauncherAdapter):
    name = "Epic Games"

    def _manifest_dir(self):
        return Path(os.environ.get("PROGRAMDATA", r"C:\ProgramData")) / "Epic/EpicGamesLauncher/Data/Manifests"

    def detect(self):
        import os
        self.root = Path(os.environ.get("PROGRAMDATA", r"C:\ProgramData")) / "Epic/EpicGamesLauncher/Data/Manifests"
        return self.root.exists()

    def scan_games(self):
        if not self.detect():
            return []
        games = []
        for file in self.root.glob("*.item"):
            try:
                item = json.loads(file.read_text(encoding="utf-8"))
                name = item.get("DisplayName") or item.get("AppName")
                exe = item.get("LaunchExecutable", "")
                install = item.get("InstallLocation", "")
                if name:
                    full_exe = str(Path(install) / exe) if install and exe else ""
                    games.append({
                        "name": name, "source": "epic",
                        "app_id": item.get("AppName", ""),
                        "executable": full_exe,
                        "working_directory": install,
                        "startup_args": item.get("LaunchCommand", "").split(),
                        "detected": True
                    })
            except (OSError, json.JSONDecodeError):
                continue
        return games
