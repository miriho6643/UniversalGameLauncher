import json
import shutil
import subprocess

from launchers.base import LauncherAdapter


class XboxAdapter(LauncherAdapter):
    name = "Xbox"

    def detect(self):
        powershell = shutil.which("powershell.exe") or shutil.which("powershell")
        if not powershell:
            return False
        result = subprocess.run(
            [powershell, "-NoProfile", "-NonInteractive", "-Command",
             "(Get-AppxPackage -ErrorAction SilentlyContinue | "
             "Where-Object Name -In @('Microsoft.GamingApp','Microsoft.XboxApp','Microsoft.XboxGamingOverlay','Microsoft.XboxIdentityProvider') | "
             "Select-Object -First 1) -ne $null"],
            capture_output=True,
            text=True,
        )
        return result.returncode == 0 and result.stdout.strip().lower() == "true"

    def scan_games(self):
        powershell = shutil.which("powershell.exe") or shutil.which("powershell")
        if not powershell:
            return []

        script = r"""
$ErrorActionPreference = 'SilentlyContinue'
$packages = Get-AppxPackage -PackageTypeFilter Main |
    Where-Object { $_.IsFramework -ne $true -and $_.SignatureKind -ne 'System' }
$output = foreach ($package in $packages) {
    try {
        $manifest = $package | Get-AppxPackageManifest
        foreach ($application in @($manifest.Package.Applications.Application)) {
            [PSCustomObject]@{
                PackageName = $package.Name
                FamilyName = $package.PackageFamilyName
                AppId = $application.Id
                DisplayName = $application.DisplayName
            }
        }
    } catch {}
}
$output | ConvertTo-Json -Depth 4 -Compress
"""
        result = subprocess.run(
            [powershell, "-NoProfile", "-NonInteractive", "-Command", script],
            capture_output=True,
            text=True,
        )
        if result.returncode != 0 or not result.stdout.strip():
            return []

        try:
            data = json.loads(result.stdout)
        except json.JSONDecodeError:
            return []
        if isinstance(data, dict):
            data = [data]

        games = []
        for item in data:
            family = item.get("FamilyName", "")
            app_id = item.get("AppId", "")
            if not family or not app_id:
                continue
            package_name = item.get("PackageName", "")
            known_game_names = (
                "minecraft", "forza", "halo", "gears", "seaofthieves", "stateofdecay",
                "grounded", "psychonauts", "trailmakers",
            )
            application_id = app_id.rsplit("!", 1)[-1].lower()
            if application_id != "game" and not any(
                name in package_name.lower() for name in known_game_names
            ):
                continue
            display_name = item.get("DisplayName")
            if not display_name or str(display_name).lower().startswith("ms-resource"):
                display_name = package_name
            if not display_name:
                continue
            games.append({
                "name": display_name,
                "source": "xbox",
                "app_id": f"{family}!{app_id}",
                "executable": f"shell:AppsFolder\\{family}!{app_id}",
                "working_directory": "",
                "startup_args": [],
                "detected": True,
            })
        return games
