# yasb-launchpad-scanner

A small Windows utility that discovers installed Steam and Epic games and prepares entries for the YASB Launchpad. Optional Start Menu app discovery is also available.

> **Unofficial community project.** This tool is not affiliated with, endorsed by, sponsored by, or officially maintained by the YASB developers. YASB is a separate project; all product names and trademarks belong to their respective owners.

## Requirements

- Windows 10/11
- Python 3.10+
- YASB 2.x (the Launchpad format was checked against the v2.1.0 source format using test data)

## Quick start

1. Download or clone this repository.
2. Open PowerShell in the project folder.
3. Run a preview first:

   \`\`\`powershell
   python sync.py
   \`\`\`

4. If the preview looks right, apply the changes:

   \`\`\`powershell
   python sync.py --write
   \`\`\`

The tool backs up an existing \`apps.json\` before replacing it. Preview mode does not write to your YASB configuration.

## Optional Start Menu apps

Include Start Menu shortcuts in addition to games:

\`\`\`powershell
python sync.py --apps
python sync.py --apps --only Discord Steam
python sync.py --apps --exclude UnwantedApp AnotherApp
\`\`\`

Games are placed in the \`Games\` group by default. Change that group with \`--group "My Games"\`.

## Development

Install the development dependency and run the tests:

\`\`\`powershell
python -m pip install -r requirements-dev.txt
python -m pytest
\`\`\`

Project modules:

- \`launchpad_scanner/core.py\` — configuration loading, duplicate detection, preview planning, and safe writing.
- \`launchpad_scanner/scanners/\` — Steam, Epic, and Start Menu discovery.
- \`launchpad_scanner/icons.py\` — best-effort Windows icon extraction bridge.
- \`sync.py\` — command-line interface that uses the shared modules.

The desktop interface is available as an optional PySide6 application. Install its dependency and launch it with:

```powershell
python -m pip install -r requirements-gui.txt
python -m launchpad_scanner.gui
```

The GUI uses the same application core rather than implementing a second scanner. The CLI remains available with the commands shown above.

## Current limitations

- Icon extraction is best effort; some entries may have no icon.
- The scanner adds entries; it does not remove games that have been uninstalled.
- Store apps are not currently included by Start Menu shortcut discovery.
- This project currently targets YASB 2.x. It does not claim compatibility with YASB 3.x.

## Safety

- Scanning and previewing should not modify \`apps.json\`.
- Existing entries are preserved.
- Malformed configuration data must fail safely rather than being overwritten.
- Review the preview before using \`--write\`.

## License

No open-source license has been selected yet. Until a license is added, the repository being public does not automatically grant permission to redistribute or modify the code.
