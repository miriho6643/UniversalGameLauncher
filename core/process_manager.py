import os
import shlex
import subprocess
from pathlib import Path

class ProcessManager:
    """Starts direct executables. Launcher-specific URI handling lives in adapters."""

    @staticmethod
    def launch(game):
        exe = game.get("executable", "")
        args = game.get("startup_args", [])
        workdir = game.get("working_directory") or (str(Path(exe).parent) if exe else None)

        if game.get("source") == "steam" and game.get("app_id"):
            uri = f"steam://rungameid/{game['app_id']}"
            os.startfile(uri)
            return

        if game.get("source") == "xbox" and exe.startswith("shell:AppsFolder"):
            os.startfile(exe)
            return

        if not exe:
            raise ValueError("Für dieses Spiel ist keine ausführbare Datei hinterlegt.")
        if not Path(exe).exists():
            raise FileNotFoundError(f"Datei nicht gefunden: {exe}")

        if isinstance(args, str):
            args = shlex.split(args, posix=False)
        subprocess.Popen([exe, *args], cwd=workdir or None)
