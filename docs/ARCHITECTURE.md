# Architecture Notes

## Current structure

The project currently has three tracked files:

- `sync.py` contains Steam library discovery, Epic manifest discovery, Start Menu shortcut discovery, duplicate detection, YASB configuration loading/writing, backup creation, CLI argument parsing, and orchestration.
- `icons.ps1` extracts Windows icons from executable and shortcut files. Python invokes it through `extract_icons()`.
- `.gitignore` excludes Python cache and local scratch folders.

The CLI is protected by the `if __name__ == "__main__"` guard, so its functions can already be imported by another Python module without starting the command-line program.

## Existing behavior to preserve

- Steam games are discovered from the Steam installation and library folders.
- Epic games are discovered from launcher manifest files.
- Start Menu shortcuts are optional and filtered by the existing exclusion rules.
- Games are processed before Start Menu apps.
- Existing entries are checked by path and normalized title to avoid duplicates.
- Preview-only is the default. Writing requires `--write`.
- Existing `apps.json` is backed up before it is replaced.
- Icon extraction remains a Windows PowerShell operation.
- Existing CLI arguments and their behavior must remain compatible.

## Refactoring direction

The next implementation step is to separate the current orchestration into importable, UI-independent functions while keeping `sync.py` as the CLI entry point.

Suggested boundaries:

1. **Discovery** — Steam, Epic, and Start Menu scanning. Each scanner should return normalized records rather than printing or modifying YASB files.
2. **Configuration** — locate, load, and validate the Launchpad `apps.json` file.
3. **Planning** — compare discovered records with existing entries and produce a preview of additions and skipped duplicates.
4. **Writing** — create backups, extract/copy icons, and atomically write the updated JSON only after explicit confirmation.
5. **CLI** — parse arguments, call the shared functions, and render results in the terminal.
6. **GUI** — later call the same shared functions; it must not duplicate scanner or file-writing logic.

## GUI direction

The selected direction is a Windows Fluent-inspired desktop interface using PySide6. The GUI should call the shared application layer and run potentially slow scans away from the UI thread. The first GUI milestone should provide scan, review/selection, and explicit apply actions.

## Safety and compatibility constraints

- Never write configuration during a scan or preview.
- Never replace an existing configuration without a successful backup when one exists.
- Preserve unrelated existing Launchpad entries.
- Do not silently remove entries.
- Treat malformed JSON as an error; do not overwrite it.
- Keep the current CLI available.
- Do not claim YASB 3.x compatibility. The current README documents the tool for YASB 2.x only, with the v2.1.0 format checked using fake data.

## Verification plan

Before GUI work, add automated tests for:

- title normalization and duplicate detection;
- parsing and filtering Start Menu shortcuts;
- planning additions without writing files;
- preview mode leaving files unchanged;
- backup creation and safe JSON replacement;
- malformed JSON preventing writes.

Windows-specific Steam/Epic discovery and PowerShell icon extraction still require verification on a real Windows machine.
