from pathlib import Path

from launchpad_scanner import service


def test_discover_apps_uses_separate_groups_for_each_source(monkeypatch, tmp_path: Path):
    monkeypatch.setattr(
        service, "scan_steam",
        lambda root: [("Steam title", "steam://game/1", None)],
    )
    monkeypatch.setattr(
        service, "scan_epic",
        lambda root: [("Epic title", "com.epicgames.launcher://game", None)],
    )
    monkeypatch.setattr(
        service, "scan_start_menu",
        lambda folders, exclude, only: [("Utility", str(tmp_path / "Utility.lnk"), None)],
    )

    found = service.discover_apps(
        steam_dir=tmp_path,
        epic_dir=tmp_path,
        start_menu_folders=[tmp_path],
        include_start_menu=True,
        steam_group="PC Games",
        epic_group="Epic Library",
        apps_group="Utilities",
    )

    groups = {app.title: app.group for app in found}
    assert groups == {
        "Steam title": "PC Games",
        "Epic title": "Epic Library",
        "Utility": "Utilities",
    }


def test_discover_apps_keeps_legacy_game_group_for_steam_and_epic(monkeypatch, tmp_path: Path):
    monkeypatch.setattr(
        service, "scan_steam",
        lambda root: [("Steam title", "steam://game/1", None)],
    )
    monkeypatch.setattr(
        service, "scan_epic",
        lambda root: [("Epic title", "com.epicgames.launcher://game", None)],
    )

    found = service.discover_apps(
        steam_dir=tmp_path,
        epic_dir=tmp_path,
        game_group="My Games",
    )

    assert {app.group for app in found} == {"My Games"}


def test_discover_apps_uses_installed_metadata_for_start_menu_grouping(monkeypatch, tmp_path: Path):
    monkeypatch.setattr(service, "scan_steam", lambda root: [])
    monkeypatch.setattr(service, "scan_epic", lambda root: [])
    monkeypatch.setattr(
        service, "scan_start_menu",
        lambda folders, exclude, only: [
            ("A Browser Shortcut", str(tmp_path / "A Browser Shortcut.lnk"), None)
        ],
    )
    monkeypatch.setattr(
        service, "read_installed_app_metadata",
        lambda: [{
            "display_name": "A Browser Shortcut",
            "publisher": "Mozilla",
            "display_icon": r"C:\Program Files\Mozilla Firefox\firefox.exe,0",
        }],
    )

    found = service.discover_apps(
        start_menu_folders=[tmp_path],
        include_start_menu=True,
    )

    assert len(found) == 1
    assert found[0].group == "Browsers"
