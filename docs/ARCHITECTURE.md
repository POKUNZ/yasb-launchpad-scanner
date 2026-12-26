# Architecture Notes

## Current structure

- `sync.py` is the existing CLI entry point and currently contains the legacy discovery and write workflow.
- `launchpad_scanner/core.py` now contains reusable, UI-independent configuration loading, title normalization, duplicate planning, and safe apply/write helpers.
- `tests/test_core.py` covers the new core helpers.
- `icons.ps1` extracts Windows icons from executable and shortcut files.
- `requirements-dev.txt` declares the test dependency.

## Milestone 1 progress

### Completed in the development branch

1. Created the `feature/core-refactor` branch so work does not land directly on `main`.
2. Added the initial architecture plan.
3. Added reusable core primitives:
   - YASB config path resolution;
   - safe loading and validation of `apps.json`;
   - normalized title matching;
   - duplicate-aware, side-effect-free sync planning;
   - backup-first, atomic JSON writing.
4. Added automated tests for the core behavior.
5. Improved the README with a friendly PowerShell quick start, development instructions, limitations, an explicit unofficial-project disclaimer, and a note that public visibility is not itself an open-source license.

### Still to do

1. Move Steam, Epic, and Start Menu discovery into dedicated scanner modules.
2. Migrate the existing CLI to use the shared core without changing its arguments or behavior.
3. Add tests for scanner parsing/filtering and CLI preview behavior.
4. Verify the test suite and Windows-specific behavior on a real Windows machine.
5. Begin the PySide6 Fluent-inspired GUI only after the shared core and CLI migration are stable.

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
- Treat malformed JSON as an error; do not overwrite it.
- Keep the current CLI available.
- Do not claim YASB 3.x compatibility. The current README documents the tool for YASB 2.x only, with the v2.1.0 format checked using fake data.

## GUI direction

The selected direction is a Windows Fluent-inspired desktop interface using PySide6. The GUI will call the shared application layer; it must not duplicate scanner or file-writing logic. Potentially slow scans will run away from the UI thread. The first GUI milestone should provide scan, review/selection, and explicit apply actions.
