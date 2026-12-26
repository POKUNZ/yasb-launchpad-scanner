"""Best-effort Windows uninstall-registry metadata for Start Menu shortcuts.

This is enrichment only: registry entries never become Launchpad apps by
themselves, and a missing/mismatched entry does not block discovery.
"""
from __future__ import annotations

import re
from typing import Iterable


def normalize_app_name(value: str) -> str:
    """Normalize display names conservatively for exact metadata matching."""
    text = str(value or "").casefold().replace("&", " and ")
    text = re.sub(r"\s*\((?:x64|x86|64-bit|32-bit|arm64)\)\s*$", " ", text)
    text = re.sub(r"\b(?:x64|x86|64-bit|32-bit|arm64)\b", " ", text)
    return re.sub(r"[^a-z0-9]+", "", text)


def read_installed_app_metadata() -> list[dict[str, str]]:
    """Read display metadata from standard per-user and machine uninstall keys."""
    try:
        import winreg
    except ImportError:
        return []

    uninstall_key = r"SOFTWARE\Microsoft\Windows\CurrentVersion\Uninstall"
    roots = (winreg.HKEY_CURRENT_USER, winreg.HKEY_LOCAL_MACHINE)
    views = (getattr(winreg, "KEY_WOW64_64KEY", 0), getattr(winreg, "KEY_WOW64_32KEY", 0))
    access = winreg.KEY_READ
    records: list[dict[str, str]] = []
    seen: set[tuple[str, str]] = set()

    for root in roots:
        for view in views:
            try:
                parent = winreg.OpenKey(root, uninstall_key, 0, access | view)
            except OSError:
                continue
            try:
                count = winreg.QueryInfoKey(parent)[0]
                for index in range(count):
                    try:
                        subkey_name = winreg.EnumKey(parent, index)
                        with winreg.OpenKey(parent, subkey_name) as subkey:
                            values: dict[str, str] = {}
                            for field in (
                                "DisplayName", "Publisher", "InstallLocation",
                                "DisplayIcon", "DisplayVersion",
                            ):
                                try:
                                    value = winreg.QueryValueEx(subkey, field)[0]
                                except OSError:
                                    continue
                                if isinstance(value, str) and value.strip():
                                    values[field] = value.strip()
                        display_name = values.get("DisplayName", "")
                        if not display_name:
                            continue
                        normalized = normalize_app_name(display_name)
                        identity = (normalized, values.get("Publisher", "").casefold())
                        if not normalized or identity in seen:
                            continue
                        seen.add(identity)
                        records.append({
                            "display_name": display_name,
                            "publisher": values.get("Publisher", ""),
                            "install_location": values.get("InstallLocation", ""),
                            "display_icon": values.get("DisplayIcon", ""),
                            "display_version": values.get("DisplayVersion", ""),
                        })
                    except OSError:
                        continue
            finally:
                winreg.CloseKey(parent)
    return records


def match_installed_app_metadata(
    title: str, records: Iterable[dict[str, str]]
) -> dict[str, str]:
    """Return metadata only for an exact normalized display-name match."""
    wanted = normalize_app_name(title)
    if not wanted:
        return {}
    matches = [
        record for record in records
        if normalize_app_name(record.get("display_name", "")) == wanted
    ]
    if not matches:
        return {}
    # Prefer the record with the most useful enrichment fields.
    return max(
        matches,
        key=lambda record: sum(bool(record.get(key)) for key in (
            "publisher", "install_location", "display_icon", "display_version"
        )),
    )
