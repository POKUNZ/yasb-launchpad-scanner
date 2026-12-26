"""Add installed Steam/Epic games to the YASB 2.x Launchpad (unofficial)."""
from __future__ import annotations

import argparse
from pathlib import Path

from launchpad_scanner.core import (
    ConfigError,
    apply_plan,
    launchpad_file,
    load_apps,
    normalize_title,
    plan_sync,
)
from launchpad_scanner.icons import prepare_plan_icons
from launchpad_scanner.scanners.epic import DEFAULT_MANIFESTS
from launchpad_scanner.scanners.start_menu import default_start_menu_folders
from launchpad_scanner.scanners.steam import steam_root
from launchpad_scanner.service import discover_apps


def build_parser() -> argparse.ArgumentParser:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--write", action="store_true", help="save changes (default: preview only)")
    parser.add_argument("--group", default="Games", help="Legacy default group for Steam and Epic games")
    parser.add_argument("--steam-group", default=None, help="Launchpad group for Steam games")
    parser.add_argument("--epic-group", default=None, help="Launchpad group for Epic games")
    parser.add_argument("--apps-group", default="Other", help="Fallback group for unrecognized Start Menu apps")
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


def discover(args):
    """Compatibility wrapper around the shared discovery service."""
    return discover_apps(
        steam_dir=args.steam,
        epic_dir=args.epic,
        start_menu_folders=args.start_menu,
        include_start_menu=args.apps,
        game_group=args.group,
        steam_group=args.steam_group,
        epic_group=args.epic_group,
        apps_group=args.apps_group,
        only=args.only,
        exclude=args.exclude,
    )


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
        prepare_plan_icons(config_path.parent, plan, discovered)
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
