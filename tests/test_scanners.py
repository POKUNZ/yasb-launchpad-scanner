import json
from pathlib import Path

from launchpad_scanner.scanners.epic import scan_epic
from launchpad_scanner.scanners.start_menu import scan_start_menu
from launchpad_scanner.scanners.steam import scan_steam, vdf_values


def test_vdf_values_parses_quoted_values_and_escaped_paths():
    text = '"path" "D:\\\\SteamLibrary"\n"appid" "12345"'
    assert vdf_values(text, "path") == [r"D:\SteamLibrary"]
    assert vdf_values(text, "appid") == ["12345"]


def test_scan_steam_reads_library_manifest(tmp_path: Path):
    steam = tmp_path / "Steam"
    steamapps = steam / "steamapps"
    steamapps.mkdir(parents=True)
    (steamapps / "appmanifest_123.acf").write_text(
        '"AppState" { "appid" "123" "name" "Example Game" }',
        encoding="utf-8",
    )
    results = list(scan_steam(steam))
    assert results == [("Example Game", "steam://rungameid/123", None)]


def test_scan_epic_skips_non_game_and_dlc(tmp_path: Path):
    valid = {
        "AppCategories": ["games"],
        "AppName": "ExampleGame",
        "MainGameAppName": "ExampleGame",
        "CatalogNamespace": "namespace",
        "CatalogItemId": "catalog-id",
        "DisplayName": "Example Epic Game",
        "InstallLocation": str(tmp_path / "not-installed"),
        "LaunchExecutable": "game.exe",
    }
    (tmp_path / "valid.item").write_text(json.dumps(valid), encoding="utf-8")
    dlc = dict(valid, AppName="ExampleDLC")
    (tmp_path / "dlc.item").write_text(json.dumps(dlc), encoding="utf-8")
    other = dict(valid, AppCategories=["applications"], AppName="Other", MainGameAppName="Other")
    (tmp_path / "other.item").write_text(json.dumps(other), encoding="utf-8")

    results = list(scan_epic(tmp_path))
    assert len(results) == 1
    assert results[0][0] == "Example Epic Game"
    assert results[0][1].startswith("com.epicgames.launcher://apps/")
    assert results[0][2] is None


def test_scan_start_menu_filters_junk_excludes_and_only(tmp_path: Path):
    (tmp_path / "Discord.lnk").touch()
    (tmp_path / "Steam.lnk").touch()
    (tmp_path / "Uninstall Game.lnk").touch()
    (tmp_path / "Notepad.lnk").touch()

    results = list(scan_start_menu([tmp_path], exclude=["steam"], only=["discord", "notepad"]))
    assert [item[0] for item in results] == ["Discord", "Notepad"]
