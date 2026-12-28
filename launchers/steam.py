import os
import re
from pathlib import Path
from launchers.base import LauncherAdapter

class SteamAdapter(LauncherAdapter):
    name = "Steam"

    def _steam_root(self):
        candidates = [
            Path(os.environ.get("PROGRAMFILES(X86)", r"C:\Program Files (x86)")) / "Steam",
            Path(os.environ.get("PROGRAMFILES", r"C:\Program Files")) / "Steam",
            Path.home() / "AppData/Local/Steam"
        ]
        return next((p for p in candidates if (p / "steam.exe").exists()), None)

    def detect(self):
        self.root = self._steam_root()
        return self.root is not None

    def scan_games(self):
        if not getattr(self, "root", None) and not self.detect():
            return []
        roots = [self.root]
        vdf = self.root / "steamapps/libraryfolders.vdf"
        if vdf.exists():
            text = vdf.read_text(encoding="utf-8", errors="ignore")
            roots += [Path(p.replace("\\\\\\\\", "\\\\")) for p in re.findall(r'"path"\\s+"([^"]+)"', text)]
        games = []
        for lib in roots:
            apps = lib / "steamapps"
            if not apps.exists():
                continue
            for manifest in apps.glob("appmanifest_*.acf"):
                data = manifest.read_text(encoding="utf-8", errors="ignore")
                appid = re.search(r'"appid"\\s+"(\\d+)"', data)
                name = re.search(r'"name"\\s+"([^"]+)"', data)
                if appid and name:
                    games.append({
                        "name": name.group(1), "source": "steam",
                        "app_id": appid.group(1), "executable": "",
                        "working_directory": "", "startup_args": [],
                        "detected": True
                    })
        return games
