"""Windows icon extraction helpers used when applying a sync plan."""
from __future__ import annotations

import json
import os
from pathlib import Path
import shutil
import subprocess
import tempfile


def extract_icons(jobs, *, script_path: Path | None = None) -> None:
    """Extract PNG icons through the repository's PowerShell helper."""
    if not jobs:
        return
    helper = script_path or Path(__file__).resolve().parent.parent / "icons.ps1"
    with tempfile.TemporaryDirectory() as temporary:
        listing = Path(temporary) / "jobs.json"
        listing.write_text(json.dumps(jobs), encoding="utf-8")
        try:
            subprocess.run(
                ["powershell", "-NoProfile", "-ExecutionPolicy", "Bypass", "-File", str(helper)],
                env={**os.environ, "ICON_JOBS": str(listing)},
                timeout=300,
                check=True,
            )
        except (OSError, subprocess.SubprocessError) as exc:
            print("icon extraction failed:", exc)


def prepare_plan_icons(config_folder: Path, plan, discovered) -> None:
    """Copy/extract icons for planned additions before the config is replaced."""
    sources = {(app.title, app.path): app.icon_source for app in discovered}
    icon_folder = config_folder / "icons"
    icon_folder.mkdir(parents=True, exist_ok=True)
    jobs = []

    for entry in plan.additions:
        source = sources.get((entry["title"], entry["path"]))
        if source is None or not source.is_file():
            continue
        extension = ".jpg" if source.suffix.casefold() == ".jpg" else ".png"
        destination = (icon_folder / f"item_{entry['id']}{extension}").resolve()
        if extension == ".jpg":
            shutil.copy2(source, destination)
            entry["icon"] = str(destination)
        else:
            jobs.append({"src": str(source), "out": str(destination), "entry": entry})

    if jobs:
        extract_icons([{"src": job["src"], "out": job["out"]} for job in jobs])
        for job in jobs:
            if Path(job["out"]).is_file():
                job["entry"]["icon"] = job["out"]
