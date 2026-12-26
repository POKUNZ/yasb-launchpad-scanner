"""Add installed Steam/Epic games to the YASB 2.x Launchpad (unofficial)."""
from __future__ import annotations

import argparse
import os
from pathlib import Path
import shutil

from launchpad_scanner.core import (
    ConfigError,
    DiscoveredApp,
    apply_plan,
    launchpad_file,
    load_apps,
    normalize_title,
    plan_sync,
)
from launchpad_scanner.icons import extract_icons
from launchpad_scanner.scanners.epic import DEFAULT_MANIFESTS, scan_epic
from launchpad_scanner.scanners.start_menu import default_start_menu_folders, scan_start_menu
from launchpad_scanner.scanners.steam import scan_steam, steam_root


def build_parser() -> argparse.ArgumentParser:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--write", action="store_true", help="save changes (default: preview only)")
    parser.add_argument("--group", default="Games", help="Launchpad group for Steam and Epic games")
    parser.add_argument("--config", type=Path, default=None, help="YASB config directory")
    parser.add_argument("--steam", type=Path, default=steam_root(), help="Steam installation directory")
    parser.add_argument("--epic", type=Path, default=DEFAULT_MANIFESTS, help="Epic manifest directory")
    parser.add_argument("--apps", action="store_true", help="also add Start Menu apps")
    parser.add_argument(
        "--only", nargs="+", default=[],
        help="only add Start Menu apps whose name contains one of these (case-insensitive); games are not affected",
    )
    parser.add_argument("--exclude", nargs="*", default=[], help="Start Menu app names to skip")
    parser.add_argument(
        "--start-menu", type=Path, nargs="*", default=default_start_menu_folders(),
        help="Start Menu Programs folders to scan",
    )
    return parser


def discover(args) -> list[DiscoveredApp]:
    """Run enabled scanners and return normalized records in stable name order."""
    games = [
        DiscoveredApp(title, path, icon if icon else None, args.group)
        for title, path, icon in [*scan_steam(args.steam), *scan_epic(args.epic)]
    ]
    games.sort(key=lambda app: app.title.casefold())

    if not args.apps:
        return games

    # Games are deliberately first: a same-named Start Menu shortcut is a duplicate.
    apps = [
        DiscoveredApp(title, path, icon, "Apps")
        for title, path, icon in scan_start_menu(args.start_menu, args.exclude, args.only)
    ]
    apps.sort(key=lambda app: app.title.casefold())
    return games + apps


def prepare_icons(config_folder: Path, plan, discovered: list[DiscoveredApp]) -> None:
    """Copy Steam JPGs and extract other icons before the config file is replaced."""
    sources = {(app.title, app.path): app.icon_source for app in discovered}
    icon_folder = config_folder / "icons"
    icon_folder.mkdir(parents=True, exist_ok=True)
    jobs = []

    for entry in plan.additions:
        source = sources.get((entry["title"], entry["path"]))
        if source is None or not source.is_file():
            continue
        extension = ".jpg" if source.suffix.casefold() == ".jpg" else ".png"
        destination = (icon_folder / f"item_{entry['id']}{extension}").resolve()
        if extension == ".jpg":
            shutil.copy2(source, destination)
            entry["icon"] = str(destination)
        else:
            jobs.append({"src": str(source), "out": str(destination), "entry": entry})

    if jobs:
        extract_icons([{"src": job["src"], "out": job["out"]} for job in jobs])
        for job in jobs:
            if Path(job["out"]).is_file():
                job["entry"]["icon"] = job["out"]


def main(argv: list[str] | None = None) -> int:
    args = build_parser().parse_args(argv)
    config_path = launchpad_file(args.config)
    try:
        existing = load_apps(config_path)
    except ConfigError as exc:
        print(f"Error: {exc}")
        return 2

    discovered = discover(args)
    plan = plan_sync(existing, discovered)

    for entry in plan.additions:
        print("+", entry["title"])
    print(f"{plan.addition_count} new item(s)")

    if not plan.additions:
        return 0
    if not args.write:
        print("Preview only. Run again with --write to save.")
        return 0

    try:
        prepare_icons(config_path.parent, plan, discovered)
        result = apply_plan(config_path, existing, plan)
    except OSError as exc:
        print(f"Error while saving Launchpad config: {exc}")
        return 1

    if result.backup_path:
        print("Backup:", result.backup_path)
    print("Saved", result.config_path)
    return 0


# Backwards-friendly helper alias for scripts that imported the old function.
key = normalize_title


if __name__ == "__main__":
    raise SystemExit(main())
