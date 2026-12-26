# yasb-launchpad-scanner

Adds your installed Steam and Epic games to the YASB Launchpad.
**Unofficial**, not affiliated with YASB.

## Requirements
Windows, Python 3.10+, YASB 2.x (tested against the v2.1.0 source format, with fake data only).

## Usage
    python sync.py            # preview
    python sync.py --write    # save (apps.json is backed up first)

Add `--apps` to include Start Menu apps (group "Apps", Store apps not covered); skip some with `--exclude Name1 Name2`.

Games go into the "Games" group; change it with `--group`.

## Limits
- Icons are best effort; some entries may have none.
- Does not remove uninstalled games.
- Not for YASB 3.0, whose Launchpad reads the Windows Start menu instead.

## Options
- `--apps --only Word Zoom`: add only Start Menu apps whose name matches.
- `--apps` skips most Windows system tools and documentation.
