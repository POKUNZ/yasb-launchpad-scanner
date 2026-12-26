"""Application-level discovery orchestration shared by the CLI and GUI."""
from __future__ import annotations

from pathlib import Path

from .core import DiscoveredApp
from .categorizer import FALLBACK_GROUP, categorize_app
from .scanners.epic import scan_epic
from .scanners.start_menu import scan_start_menu
from .scanners.steam import scan_steam
from .metadata import match_installed_app_metadata, read_installed_app_metadata


def discover_apps(
    *,
    steam_dir: Path | str | None = None,
    epic_dir: Path | str | None = None,
    start_menu_folders=None,
    include_start_menu: bool = False,
    game_group: str = "Games",
    steam_group: str | None = None,
    epic_group: str | None = None,
    apps_group: str = FALLBACK_GROUP,
    only=None,
    exclude=None,
) -> list[DiscoveredApp]:
    """Discover games and optionally Start Menu apps in deterministic source order.

    Games are returned first so duplicate resolution consistently favors launcher
    entries over a same-named Start Menu shortcut.
    """
    steam_group = (steam_group or game_group).strip() or "Games"
    epic_group = (epic_group or game_group).strip() or "Games"
    apps_group = apps_group.strip() or FALLBACK_GROUP
    games = [
        DiscoveredApp(title, path, icon if icon else None, steam_group)
        for title, path, icon in scan_steam(steam_dir)
    ]
    games.extend(
        DiscoveredApp(title, path, icon if icon else None, epic_group)
        for title, path, icon in scan_epic(epic_dir)
    )
    games.sort(key=lambda app: app.title.casefold())
    if not include_start_menu:
        return games

    # Registry metadata enriches matching shortcuts but never creates app entries.
    # Exact normalized-name matching avoids assigning unrelated publisher data.
    installed_metadata = read_installed_app_metadata()
    shortcuts = []
    for title, path, icon in scan_start_menu(start_menu_folders, exclude, only):
        metadata = match_installed_app_metadata(title, installed_metadata)
        group = categorize_app(title, str(path), fallback=apps_group, metadata=metadata)
        shortcuts.append(DiscoveredApp(title, path, icon, group))
    shortcuts.sort(key=lambda app: app.title.casefold())
    return games + shortcuts
