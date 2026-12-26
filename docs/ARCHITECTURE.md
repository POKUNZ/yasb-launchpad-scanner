# Architecture Notes

## Project origins and stewardship

YASB Launchpad Scanner was originally created by [POKUNZ](https://github.com/POKUNZ) as an independent community utility for YASB Launchpad users. POKUNZ is the original creator and current repository maintainer. The project is open to community contributions; accepted contributors are credited in the repository's [CONTRIBUTORS.md](../CONTRIBUTORS.md).

The project is unofficial and is not affiliated with, endorsed by, sponsored by, or officially maintained by the YASB developers.

## Current structure

- `sync.py` remains the CLI entry point and delegates to shared modules.
- `launchpad_scanner/core.py` contains config path resolution, safe config loading, title normalization, duplicate-aware planning, and backup-first atomic writing.
- `launchpad_scanner/categorizer.py` applies deterministic, offline application-category rules to Start Menu discoveries, with a configurable fallback group.
- `launchpad_scanner/scanners/steam.py` discovers installed Steam games and library folders.
- `launchpad_scanner/scanners/epic.py` discovers Epic games from launcher manifests.
- `launchpad_scanner/scanners/start_menu.py` discovers Start Menu shortcuts and applies the existing filters.
- `launchpad_scanner/icons.py` invokes the existing PowerShell icon extraction helper and prepares icons for both interfaces.
- `launchpad_scanner/service.py` orchestrates the scanners for both the CLI and GUI.
- `launchpad_scanner/gui/` contains the initial PySide6 desktop shell, background worker, and Fluent-inspired theme.
- `icons.ps1` extracts Windows icons from executable and shortcut files.
- `tests/` contains core, scanner, CLI, syntax, and GUI smoke tests.
- `.github/workflows/tests.yml` runs the test suite on Windows and Linux with Python 3.10–3.12, plus a dedicated Windows PySide6 window-construction smoke test.

## Automatic categorization

Start Menu discoveries are assigned to Browsers, Development, Communication, Media, Productivity, Utilities, or the configurable Other fallback using deterministic product-name and narrow Start Menu folder rules. Steam and Epic discoveries retain their source group defaults. GUI custom group overrides are applied after discovery and therefore take precedence over automatic categories.

## Milestone 1 progress

### Implemented in the development branch

1. Created `feature/core-refactor` so work does not land directly on `main`.
2. Added reusable core primitives:
   - YASB config path resolution;
   - safe loading and validation of `apps.json`;
   - normalized title matching;
   - duplicate-aware, side-effect-free sync planning;
   - backup-first, atomic JSON writing.
3. Split Steam, Epic, and Start Menu discovery into independent scanner modules.
4. Migrated `sync.py` to use the shared core and scanner modules while retaining its existing CLI options.
5. Kept PowerShell icon extraction as a separate best-effort helper.
6. Added automated tests for core planning/writing, scanner parsing/filtering, and CLI preview/write behavior.
7. Added GitHub Actions test jobs for Windows and Linux.
8. Added the shared application discovery service so neither interface needs to own scanner orchestration.
9. Added the first PySide6 GUI shell with Overview, Library Scanner, Backup Manager, and Settings pages. Scanning and applying run in a background worker; the preview supports selecting entries before applying.
10. Added optional GUI dependencies and README launch instructions.
11. Improved the README with CLI and GUI setup instructions, a module overview, development instructions, limitations, and an explicit unofficial-project disclaimer.

### Verification status

The workflow is configured to run on pushes to this feature branch and pull requests to `main`. The current run should be checked before merging. Real Steam/Epic installations and PowerShell icon extraction still require verification on Windows.

## Existing behavior to preserve

- Steam games are discovered from the Steam installation and library folders.
- Epic games are discovered from launcher manifest files.
- Start Menu shortcuts are optional and filtered by the existing exclusion rules.
- Games are processed before Start Menu apps.
- Existing entries are checked by path and normalized title to avoid duplicates.
- Preview-only is the default. Writing requires `--write`.
- Existing `apps.json` is backed up before it is replaced.
- Icon extraction remains a Windows PowerShell operation.

## Safety and compatibility constraints

- Never write configuration during a scan or preview.
- Never replace an existing configuration without a successful backup when one exists.
- Preserve unrelated existing Launchpad entries.
- Do not silently remove entries.
- Treat malformed configuration as an error; do not overwrite it.
- Keep the current CLI available.
- Do not claim YASB 3.x compatibility. The current README documents the tool for YASB 2.x only, with the v2.1.0 format checked using test data.

## GUI direction

The selected direction is a Windows Fluent-inspired desktop interface using PySide6. The initial GUI shell now calls the shared application service and core. Potentially slow scans and writes run in a QThread worker. The first pass includes source selection, preview, selective apply, backup listing/restoration, and configuration-folder access. It still needs a local Windows visual/functional review and iterative polish.
