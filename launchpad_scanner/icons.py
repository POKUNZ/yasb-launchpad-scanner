"""Windows icon extraction helpers used when applying a sync plan."""
from __future__ import annotations

import json
import os
from pathlib import Path
import shutil
import subprocess
import tempfile


def extract_icons(jobs, *, script_path: Path | None = None) -> None:
    """Extract PNG icons through the repository's PowerShell helper.

    Each job is a mapping with ``src`` and ``out`` paths. Failures are non-fatal,
    matching the original CLI's best-effort icon behavior.
    """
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
