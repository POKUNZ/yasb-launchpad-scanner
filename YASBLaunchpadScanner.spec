from pathlib import Path
import json

ROOT = Path(SPECPATH)
a = Analysis(
    [str(ROOT / "run_gui.py")],
    pathex=[str(ROOT)],
    binaries=[],
    datas=[
        (str(ROOT / "icons.ps1"), "."),
        (str(ROOT / "LICENSE"), "."),
        (str(ROOT / "THIRD-PARTY-NOTICES.md"), "."),
        (str(ROOT / "licenses" / "README.md"), "licenses"),
        (str(ROOT / "licenses" / "LGPL-3.0-only.txt"), "licenses"),
        (str(ROOT / "licenses" / "GPL-3.0-only.txt"), "licenses"),
        (str(ROOT / "licenses" / "Apache-2.0.txt"), "licenses"),
        (str(ROOT / "licenses" / "BSL-1.0.txt"), "licenses"),
        (str(ROOT / "licenses" / "MESA-LLVMPipe-NOTICE.md"), "licenses"),
    ],
    # PyInstaller's PySide6 hooks collect modules reached by static imports.
    # Do not collect every PySide6 submodule: that pulls in unused Qt modules,
    # plugins, and QML trees, increasing the redistribution/licensing surface.
    hiddenimports=[],
    hookspath=[],
    hooksconfig={},
    runtime_hooks=[],
    excludes=["tkinter", "unittest"],
    noarchive=False,
)

# Preserve the original source path for every file PyInstaller collects.
# This lets the Windows license audit distinguish files sourced from the
# Python installation, PySide6 wheels, Windows system directories, etc.
CollectionMap = [
    {
        "destination": str(destination),
        "source": str(source),
        "type": str(typecode),
    }
    for destination, source, typecode in list(a.binaries) + list(a.datas)
]
CollectionMapPath = ROOT / "license-audit" / "pyinstaller-collection-map.json"
CollectionMapPath.parent.mkdir(parents=True, exist_ok=True)
CollectionMapPath.write_text(
    json.dumps(CollectionMap, indent=2),
    encoding="utf-8",
)

pyz = PYZ(a.pure)
exe = EXE(
    pyz, a.scripts, [], exclude_binaries=True,
    name="YASB Launchpad Scanner", debug=False,
    bootloader_ignore_signals=False, strip=False, upx=False,
    console=False, disable_windowed_traceback=False,
)
coll = COLLECT(
    exe, a.binaries, a.datas, strip=False, upx=False,
    name="YASBLaunchpadScanner",
)
