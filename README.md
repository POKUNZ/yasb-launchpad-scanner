# yasb-launchpad-scanner

A small Windows utility that discovers installed Steam and Epic games and prepares entries for the YASB Launchpad. Optional Start Menu app discovery is also available.

> **Unofficial community project.** This tool is not affiliated with, endorsed by, sponsored by, or officially maintained by the YASB developers. YASB is a separate project; all product names and trademarks belong to their respective owners.

## Requirements

- Windows 10/11
- Python 3.10+
- YASB 2.x (the Launchpad format was checked against the v2.1.0 source format using test data)

## Quick start: CLI

1. Download or clone this repository.
2. Open PowerShell in the project folder.
3. Run a preview first:

   ~~~powershell
   python sync.py
   ~~~

4. If the preview looks right, apply the changes:

   ~~~powershell
   python sync.py --write
   ~~~

The tool backs up an existing `apps.json` before replacing it. Preview mode does not write to your YASB configuration.

## Optional Start Menu apps

Include Start Menu shortcuts in addition to games:

~~~powershell
python sync.py --apps
python sync.py --apps --only Discord Steam
python sync.py --apps --exclude UnwantedApp AnotherApp
~~~

Games are placed in the `Games` group by default. Change that group with `--group "My Games"`.

## Desktop GUI

The Fluent-inspired PySide6 desktop interface is optional. Install and launch it with:

~~~powershell
python -m pip install -r requirements-gui.txt
python -m launchpad_scanner.gui
~~~

The GUI currently includes:
- Overview and source selection.
- Steam, Epic, and optional Start Menu scanning.
- A preview table with duplicate detection and selective apply.
- Backup listing and restore.
- A shortcut to the YASB configuration folder.

The CLI remains available; both interfaces use the same scanner and application core.

## Development

Install the test dependency and run the suite:

~~~powershell
python -m pip install -r requirements-dev.txt
python -m pytest
~~~

Project modules:

- `launchpad_scanner/core.py` — configuration loading, duplicate detection, preview planning, and safe writing.
- `launchpad_scanner/service.py` — application-level discovery orchestration shared by both interfaces.
- `launchpad_scanner/scanners/` — Steam, Epic, and Start Menu discovery.
- `launchpad_scanner/icons.py` — best-effort Windows icon extraction and preparation.
- `launchpad_scanner/gui/` — optional PySide6 desktop interface.
- `sync.py` — command-line interface.

## Current limitations

- Icon extraction is best effort; some entries may have no icon.
- The scanner adds entries; it does not remove games that have been uninstalled.
- Store apps are not currently included by Start Menu shortcut discovery.
- The GUI is an initial implementation and still needs hands-on Windows visual and functional review.
- This project currently targets YASB 2.x. It does not claim compatibility with YASB 3.x.

## Safety

- Scanning and previewing should not modify `apps.json`.
- Existing entries are preserved.
- Malformed configuration data must fail safely rather than being overwritten.
- Review the preview before using `--write`.

## License

No open-source license has been selected yet. Until a license is added, the repository being public does not automatically grant permission to redistribute or modify the code.
