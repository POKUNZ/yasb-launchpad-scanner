"""Application-level discovery orchestration shared by the CLI and GUI."""
from __future__ import annotations

from pathlib import Path

from .core import DiscoveredApp
from .scanners.epic import scan_epic
from .scanners.start_menu import scan_start_menu
from .scanners.steam import scan_steam


def discover_apps(
    *,
    steam_dir: Path | str | None = None,
    epic_dir: Path | str | None = None,
    start_menu_folders=None,
    include_start_menu: bool = False,
    game_group: str = "Games",
    only=None,
    exclude=None,
) -> list[DiscoveredApp]:
    """Discover games and optionally Start Menu apps in deterministic source order.

    Games are returned first so duplicate resolution consistently favors launcher
    entries over a same-named Start Menu shortcut.
    """
    games = [
        DiscoveredApp(title, path, icon if icon else None, game_group)
        for title, path, icon in [*scan_steam(steam_dir), *scan_epic(epic_dir)]
    ]
    games.sort(key=lambda app: app.title.casefold())
    if not include_start_menu:
        return games

    shortcuts = [
        DiscoveredApp(title, path, icon, "Apps")
        for title, path, icon in scan_start_menu(start_menu_folders, exclude, only)
    ]
    shortcuts.sort(key=lambda app: app.title.casefold())
    return games + shortcuts
