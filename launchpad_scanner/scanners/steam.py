"""Steam library discovery."""
from __future__ import annotations

import re
from pathlib import Path

SKIP_NAMES = ("steamworks common", "proton", "steam linux runtime", "steamvr")


def steam_root() -> Path:
    """Find the Steam install path from the Windows registry, with a common fallback."""
    try:
        import winreg
        with winreg.OpenKey(winreg.HKEY_CURRENT_USER, r"Software\\Valve\\Steam") as key:
            return Path(winreg.QueryValueEx(key, "SteamPath")[0])
    except (ImportError, OSError):
        return Path(r"C:\\Program Files (x86)\\Steam")


def vdf_values(text: str, key: str) -> list[str]:
    """Extract simple quoted Key/Value pairs from Steam's VDF text files."""
    pattern = rf'"{re.escape(key)}"\\s+"((?:\\\\.|[^"\\\\])*)"'
    return [value.replace("\\\\\\\\", "\\\\") for value in re.findall(pattern, text)]


def steam_icon(root: Path, appid: str) -> Path | None:
    cache = root / "appcache" / "librarycache"
    legacy = cache / f"{appid}_icon.jpg"
    if legacy.is_file():
        return legacy
    app_cache = cache / appid
    if app_cache.is_dir():
        return next((path for path in app_cache.glob("*.jpg")
                     if re.fullmatch(r"[0-9a-f]{40}", path.stem)), None)
    return None


def scan_steam(root: Path | str | None = None):
    """Yield (title, launch URI, optional icon path) for installed Steam games."""
    root = Path(root) if root is not None else steam_root()
    libraries = {root}
    library_file = root / "steamapps" / "libraryfolders.vdf"
    if library_file.is_file():
        try:
            content = library_file.read_text(encoding="utf-8", errors="replace")
            libraries.update(Path(value) for value in vdf_values(content, "path"))
        except OSError:
            pass
    for library in sorted(libraries, key=lambda path: str(path).casefold()):
        manifests = library / "steamapps"
        if not manifests.is_dir():
            continue
        for manifest in sorted(manifests.glob("appmanifest_*.acf")):
            try:
                content = manifest.read_text(encoding="utf-8", errors="replace")
            except OSError:
                continue
            appids, names = vdf_values(content, "appid"), vdf_values(content, "name")
            if appids and names and not names[0].casefold().startswith(SKIP_NAMES):
                yield names[0], f"steam://rungameid/{appids[0]}", steam_icon(root, appids[0])
