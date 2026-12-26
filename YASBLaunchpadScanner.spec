from pathlib import Path
from PyInstaller.utils.hooks import collect_submodules

ROOT = Path(SPECPATH)
a = Analysis(
    [str(ROOT / "run_gui.py")],
    pathex=[str(ROOT)],
    binaries=[],
    datas=[
        (str(ROOT / "icons.ps1"), "."),
        (str(ROOT / "LICENSE"), "."),
        (str(ROOT / "THIRD-PARTY-NOTICES.md"), "."),
        (str(ROOT / "licenses" / "LGPL-3.0-only.txt"), "licenses"),
        (str(ROOT / "licenses" / "GPL-3.0-only.txt"), "licenses"),
    ],
    hiddenimports=collect_submodules("PySide6"),
    hookspath=[],
    hooksconfig={},
    runtime_hooks=[],
    excludes=["tkinter", "unittest"],
    noarchive=False,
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
