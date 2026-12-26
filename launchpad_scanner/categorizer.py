"""Deterministic, offline categorization for discovered Start Menu applications."""
from __future__ import annotations
import re
from pathlib import PurePath

FALLBACK_GROUP = "Other"

_CATEGORY_RULES = (
    ("Browsers", ("google chrome", "chrome", "mozilla firefox", "firefox", "brave browser", "brave", "microsoft edge", "edge", "opera gx", "opera", "vivaldi", "arc browser", "waterfox", "tor browser", "zen browser", "floorp", "chromium")),
    ("Development", ("visual studio code", "vs code", "visual studio", "jetbrains", "pycharm", "intellij idea", "webstorm", "rider", "android studio", "eclipse ide", "github desktop", "gitkraken", "sourcetree", "cursor", "windsurf", "zed", "docker desktop", "postman", "insomnia", "node.js", "python", "anaconda", "wireshark", "windows terminal", "arduino ide", "unity hub", "unreal engine", "git")),
    ("Communication", ("microsoft teams", "discord", "telegram", "whatsapp", "slack", "zoom", "signal", "skype", "element", "thunderbird", "teams")),
    ("Media", ("spotify", "vlc media player", "vlc", "obs studio", "obs", "audacity", "foobar2000", "musicbee", "itunes", "plex", "jellyfin", "mpv", "kdenlive", "davinci resolve", "handbrake", "capcut", "affinity photo", "affinity designer", "affinity publisher", "paint.net", "gimp", "krita", "blender")),
    ("Productivity", ("microsoft word", "word", "microsoft excel", "excel", "microsoft powerpoint", "powerpoint", "microsoft outlook", "outlook", "onenote", "notion", "obsidian", "todoist", "evernote", "libreoffice", "onlyoffice", "adobe acrobat", "acrobat reader", "foxit pdf", "calibre", "kindle", "microsoft 365", "google drive", "dropbox", "onedrive")),
    ("Utilities", ("7-zip", "winrar", "peazip", "everything", "microsoft powertoys", "powertoys", "rufus", "windirstat", "wiztree", "revo uninstaller", "bulk crap uninstaller", "process explorer", "autoruns", "crystaldiskinfo", "crystaldiskmark", "cpu-z", "gpu-z", "hwinfo", "sharex", "greenshot", "ditto", "fences")),
)

def _contains_product(text: str, product: str) -> bool:
    escaped = r"\s+".join(re.escape(part) for part in product.casefold().split())
    if " " not in product:
        # Single-word brands are ambiguous (for example, "word" or "edge").
        # Only accept them at the start of a shortcut title.
        return re.search(rf"^{escaped}(?!\w)", text, re.IGNORECASE) is not None
    return re.search(rf"(?<!\w){escaped}(?!\w)", text, re.IGNORECASE) is not None
def categorize_app(
    title: str,
    path: str = "",
    *,
    fallback: str = FALLBACK_GROUP,
    metadata: dict[str, str] | None = None,
) -> str:
    """Categorize using title, Start Menu folders, and optional installed-app metadata.

    Metadata is enrichment only. Missing metadata leaves the existing
    deterministic title/folder rules in control.
    """
    title_text = str(title or "").casefold().replace("_", " ")
    path_text = str(path or "").replace(chr(92), "/").casefold().replace("_", " ")
    metadata = metadata or {}
    signals = [title_text]
    for key in ("display_name", "install_location", "display_icon", "publisher"):
        value = str(metadata.get(key, "") or "").casefold().replace("_", " ")
        if value:
            signals.append(value)

    # DisplayIcon commonly contains an executable path followed by ",0".
    icon_path = str(metadata.get("display_icon", "") or "").strip().strip('"').split(",", 1)[0]
    if icon_path:
        executable = PurePath(icon_path.replace("\\\\", "/")).stem.casefold()
        if executable:
            signals.append(executable.replace("_", " "))

    for category, products in _CATEGORY_RULES:
        if any(_contains_product(signal, product) for signal in signals for product in products):
            return category
    folders = {part.strip() for part in PurePath(path_text).parts[:-1]}
    hints = {
        "Browsers": {"browsers", "web browsers"},
        "Development": {"development", "developer tools", "programming"},
        "Communication": {"communication", "communications", "messaging"},
        "Media": {"media", "multimedia", "video", "music"},
        "Productivity": {"productivity", "office"},
        "Utilities": {"utilities", "system tools"},
    }
    for category, names in hints.items():
        if folders.intersection(names):
            return category
    return str(fallback or FALLBACK_GROUP).strip() or FALLBACK_GROUP
