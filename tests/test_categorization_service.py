from pathlib import Path

from launchpad_scanner import service


def test_start_menu_apps_receive_automatic_categories(monkeypatch, tmp_path: Path):
    monkeypatch.setattr(service, "scan_steam", lambda root: [])
    monkeypatch.setattr(service, "scan_epic", lambda root: [])
    monkeypatch.setattr(
        service, "scan_start_menu",
        lambda folders, exclude, only: [
            ("Discord", str(tmp_path / "Discord.lnk"), None),
            ("An Unknown App", str(tmp_path / "Unknown.lnk"), None),
        ],
    )

    found = service.discover_apps(
        start_menu_folders=[tmp_path],
        include_start_menu=True,
    )

    assert {app.title: app.group for app in found} == {
        "Discord": "Communication",
        "An Unknown App": "Other",
    }


def test_steam_and_epic_keep_source_groups_when_start_menu_categorization_is_enabled(monkeypatch, tmp_path: Path):
    monkeypatch.setattr(service, "scan_steam", lambda root: [("Discord Game", "steam://game/1", None)])
    monkeypatch.setattr(service, "scan_epic", lambda root: [("Spotify Game", "com.epicgames.launcher://game", None)])
    monkeypatch.setattr(service, "scan_start_menu", lambda folders, exclude, only: [
        ("Discord", str(tmp_path / "Discord.lnk"), None),
    ])

    found = service.discover_apps(
        steam_dir=tmp_path,
        epic_dir=tmp_path,
        start_menu_folders=[tmp_path],
        include_start_menu=True,
        steam_group="Steam Library",
        epic_group="Epic Library",
    )

    groups = {app.title: app.group for app in found}
    assert groups == {
        "Discord Game": "Steam Library",
        "Spotify Game": "Epic Library",
        "Discord": "Communication",
    }
