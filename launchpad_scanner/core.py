"""UI-independent Launchpad configuration and sync planning helpers.

These functions are intentionally side-effect free until ``apply_plan`` is called.
They can be used by both the CLI and the future PySide6 GUI.
"""
from __future__ import annotations

from dataclasses import dataclass, field
from datetime import datetime
import json
import os
from pathlib import Path
import shutil
import tempfile
from typing import Any, Iterable, Mapping


class ConfigError(ValueError):
    """Raised when the YASB Launchpad configuration cannot be read safely."""


@dataclass(frozen=True)
class DiscoveredApp:
    title: str
    path: str
    icon_source: Path | None = None
    group: str = "Games"


@dataclass
class SyncPlan:
    additions: list[dict[str, Any]] = field(default_factory=list)
    duplicates: list[DiscoveredApp] = field(default_factory=list)
    existing_count: int = 0

    @property
    def addition_count(self) -> int:
        return len(self.additions)


@dataclass(frozen=True)
class ApplyResult:
    config_path: Path
    backup_path: Path | None
    written_count: int


def default_config_dir() -> Path:
    """Return the YASB config directory, honoring YASB_CONFIG_HOME."""
    override = os.environ.get("YASB_CONFIG_HOME")
    return Path(override).expanduser() if override else Path.home() / ".config" / "yasb"


def launchpad_file(config_dir: Path | str | None = None) -> Path:
    """Return the Launchpad apps.json path for a YASB config directory."""
    root = Path(config_dir).expanduser() if config_dir is not None else default_config_dir()
    return root / "launchpad" / "apps.json"


def load_apps(path: Path | str) -> list[dict[str, Any]]:
    """Load existing entries. Missing files mean an empty Launchpad; invalid data fails closed."""
    config_path = Path(path)
    if not config_path.exists():
        return []
    try:
        raw = json.loads(config_path.read_text(encoding="utf-8-sig"))
    except (OSError, UnicodeError, json.JSONDecodeError) as exc:
        raise ConfigError(f"Cannot read Launchpad config safely: {config_path}: {exc}") from exc
    if not isinstance(raw, list) or any(not isinstance(item, dict) for item in raw):
        raise ConfigError(f"Expected a JSON array of app objects: {config_path}")
    return raw


def normalize_title(title: str) -> str:
    """Normalize a title for duplicate checks (case and punctuation insensitive)."""
    import re
    return re.sub(r"[\W_]+", "", title.replace("\u2122", "")).casefold()


def plan_sync(existing: Iterable[Mapping[str, Any]], discovered: Iterable[DiscoveredApp],
              *, first_id: int | None = None) -> SyncPlan:
    """Build additions and duplicate information without touching the filesystem."""
    current = [dict(item) for item in existing]
    known_paths = {str(item.get("path", "")) for item in current}
    known_titles = {normalize_title(str(item.get("title", ""))) for item in current}
    if first_id is None:
        import time
        first_id = int(time.time() * 1000)
    plan = SyncPlan(existing_count=len(current))
    for app in discovered:
        title_key = normalize_title(app.title)
        if app.path in known_paths or title_key in known_titles:
            plan.duplicates.append(app)
            continue
        known_paths.add(app.path)
        known_titles.add(title_key)
        plan.additions.append({
            "title": app.title,
            "path": app.path,
            "icon": "",
            "id": first_id + len(plan.additions),
            "group": app.group,
        })
    return plan


def apply_plan(path: Path | str, existing: Iterable[Mapping[str, Any]], plan: SyncPlan,
               *, backup: bool = True) -> ApplyResult:
    """Back up then atomically write the merged Launchpad configuration.

    The caller must explicitly invoke this function; scanning and planning never write.
    A backup is required before replacing an existing file unless ``backup=False`` is
    deliberately selected by the caller.
    """
    target = Path(path)
    target.parent.mkdir(parents=True, exist_ok=True)
    previous = [dict(item) for item in existing]
    backup_path: Path | None = None
    if target.is_file() and backup:
        stamp = datetime.now().strftime("%Y%m%d-%H%M%S-%f")
        backup_path = target.with_name(f"apps.backup-{stamp}.json")
        shutil.copy2(target, backup_path)
    payload = json.dumps(previous + plan.additions, indent=2, ensure_ascii=False)
    temp_name: str | None = None
    try:
        with tempfile.NamedTemporaryFile("w", encoding="utf-8", newline="\n",
                                         dir=target.parent, suffix=".tmp", delete=False) as stream:
            temp_name = stream.name
            stream.write(payload)
            stream.flush()
            os.fsync(stream.fileno())
        os.replace(temp_name, target)
    except Exception:
        if temp_name and os.path.exists(temp_name):
            os.unlink(temp_name)
        raise
    return ApplyResult(target, backup_path, len(previous) + len(plan.additions))
