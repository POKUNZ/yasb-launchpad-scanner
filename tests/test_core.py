import json
from pathlib import Path

import pytest

from launchpad_scanner.core import (
    ConfigError, DiscoveredApp, apply_plan, load_apps, normalize_title, plan_sync,
)


def test_normalize_title_ignores_case_and_punctuation():
    assert normalize_title("Foo: The Game™") == normalize_title("foo the game")


def test_plan_skips_duplicate_path_and_title():
    existing = [{"title": "Existing Game", "path": "steam://old"}]
    found = [
        DiscoveredApp("Existing Game", "steam://new"),
        DiscoveredApp("Another Game", "steam://old"),
        DiscoveredApp("Fresh Game", "steam://fresh", group="Games"),
    ]
    plan = plan_sync(existing, found, first_id=100)
    assert [item["title"] for item in plan.additions] == ["Fresh Game"]
    assert len(plan.duplicates) == 2
    assert plan.additions[0]["id"] == 100


def test_missing_config_is_empty(tmp_path: Path):
    assert load_apps(tmp_path / "missing.json") == []


def test_malformed_config_fails_closed(tmp_path: Path):
    path = tmp_path / "apps.json"
    path.write_text("{not json", encoding="utf-8")
    with pytest.raises(ConfigError):
        load_apps(path)
    assert path.read_text(encoding="utf-8") == "{not json"


def test_apply_plan_creates_backup_and_preserves_existing(tmp_path: Path):
    path = tmp_path / "launchpad" / "apps.json"
    path.parent.mkdir()
    original = [{"title": "Keep me", "path": "app://keep"}]
    path.write_text(json.dumps(original), encoding="utf-8")
    plan = plan_sync(original, [DiscoveredApp("New app", "app://new")], first_id=42)

    result = apply_plan(path, original, plan)

    assert result.backup_path is not None and result.backup_path.is_file()
    assert json.loads(result.backup_path.read_text(encoding="utf-8")) == original
    saved = json.loads(path.read_text(encoding="utf-8"))
    assert [item["title"] for item in saved] == ["Keep me", "New app"]
    assert result.written_count == 2


def test_plan_does_not_write_config(tmp_path: Path):
    path = tmp_path / "apps.json"
    plan_sync([], [DiscoveredApp("New app", "app://new")])
    assert not path.exists()
