"""Epic Games Launcher manifest discovery."""
from __future__ import annotations

import json
from pathlib import Path

DEFAULT_MANIFESTS = Path(r"C:\\ProgramData\\Epic\\EpicGamesLauncher\\Data\\Manifests")


def scan_epic(manifests: Path | str | None = None):
    """Yield (title, launcher URI, optional executable path) for Epic games."""
    root = Path(manifests) if manifests is not None else DEFAULT_MANIFESTS
    if not root.is_dir():
        return
    for item in sorted(root.glob("*.item")):
        try:
            data = json.loads(item.read_text(encoding="utf-8-sig"))
            if "games" not in data.get("AppCategories", []):
                continue
            if data["AppName"] != data.get("MainGameAppName", data["AppName"]):
                continue  # DLC or a child component
            uri = (
                f"com.epicgames.launcher://apps/{data['CatalogNamespace']}%3A"
                f"{data['CatalogItemId']}%3A{data['AppName']}?action=launch&silent=true"
            )
            executable = Path(data.get("InstallLocation", "")) / data.get("LaunchExecutable", "")
            yield data["DisplayName"], uri, executable if executable.is_file() else None
        except (ValueError, KeyError, OSError, TypeError) as exc:
            # A single stale manifest should not stop discovery of other games.
            print(f"skip {item.name}: {exc}")
