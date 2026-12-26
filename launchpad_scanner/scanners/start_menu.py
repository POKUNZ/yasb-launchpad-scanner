"""Windows Start Menu shortcut discovery."""
from __future__ import annotations

import os
from pathlib import Path
import re

JUNK = re.compile(
    r"uninstall|read ?me|\\bhelp\\b|\\bmanuals?\\b|documentation|license|release notes|website"
    r"|microsoft edge|administrative tools|odbc data sources|\\bmsys2\\b|module docs?"
    r"|python .*manuals?|install additional tools|command prompt|developer powershell"
    r"|x64 native tools|x86 native tools|debuggable package manager"
    r"|windows software development kit|windows powershell|powershell ise"
    r"|registry editor|performance monitor|resource monitor|system configuration"
    r"|system information|task scheduler|\\bservices\\b|steps recorder"
    r"|recovery\\s*drive|remote desktop connection|component services|computer management"
    r"|defragment and optimize drives|disk cleanup|memory diagnostics?|iscsi initiator|event viewer"
    r"|windows defender firewall|windows media player|on-screen keyboard|character map"
    r"|math input panel|windows fax|voice\\s*access|\\bwsl\\b|windows tools"
    r"|user guide\\b|getting started\\b|sample\\b|release information|configuraci[oó]n"
    r"|htdocs folder",
    re.I,
)


def default_start_menu_folders() -> list[Path]:
    """Return the all-users and current-user Start Menu Programs directories."""
    defaults = (("PROGRAMDATA", r"C:\\ProgramData"),
                ("APPDATA", str(Path.home() / "AppData/Roaming")))
    return [Path(os.environ.get(variable, fallback)) / "Microsoft/Windows/Start Menu/Programs"
            for variable, fallback in defaults]


def scan_start_menu(folders=None, exclude=None, only=None):
    """Yield (title, shortcut path, shortcut file) after the legacy filters."""
    folders = default_start_menu_folders() if folders is None else [Path(p) for p in folders]
    exclude = [value.casefold() for value in (exclude or [])]
    only = [value.casefold() for value in (only or [])]
    for folder in folders:
        if not folder.is_dir():
            continue
        for shortcut in folder.rglob("*.lnk"):
            name = shortcut.stem
            try:
                relative = str(shortcut.relative_to(folder))
            except ValueError:
                relative = str(shortcut)
            if JUNK.search(name) or JUNK.search(relative):
                continue
            if any(value in name.casefold() for value in exclude):
                continue
            if only and not any(value in name.casefold() for value in only):
                continue
            yield name, str(shortcut), shortcut
