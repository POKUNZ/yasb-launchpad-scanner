from pathlib import Path

import sync
from launchpad_scanner.core import DiscoveredApp


def test_cli_preview_does_not_write_config(tmp_path: Path, monkeypatch, capsys):
    monkeypatch.setattr(sync, "discover", lambda args: [
        DiscoveredApp("Preview Game", "steam://preview", group="Games")
    ])

    exit_code = sync.main([
        "--config", str(tmp_path),
        "--steam", str(tmp_path),
        "--epic", str(tmp_path),
    ])

    config = tmp_path / "launchpad" / "apps.json"
    assert exit_code == 0
    assert not config.exists()
    assert "Preview only" in capsys.readouterr().out


def test_cli_write_uses_shared_backup_and_writer(tmp_path: Path, monkeypatch):
    config_folder = tmp_path / "launchpad"
    config_folder.mkdir()
    config = config_folder / "apps.json"
    config.write_text('[{"title": "Existing", "path": "app://existing"}]', encoding="utf-8")
    monkeypatch.setattr(sync, "discover", lambda args: [
        DiscoveredApp("New Game", "steam://new", group="Games")
    ])

    exit_code = sync.main([
        "--config", str(tmp_path),
        "--steam", str(tmp_path),
        "--epic", str(tmp_path),
        "--write",
    ])

    assert exit_code == 0
    assert len(list(config_folder.glob("apps.backup-*.json"))) == 1
    saved = config.read_text(encoding="utf-8")
    assert "Existing" in saved
    assert "New Game" in saved
