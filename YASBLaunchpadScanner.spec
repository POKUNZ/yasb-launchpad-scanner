from pathlib import Path
import json
import os
import re

# PyInstaller resolves native DLL dependencies against PATH. Exclude unrelated
# Java/JDK directories so their Windows API-set/UCRT DLLs are not copied into
# the application bundle, regardless of which workflow invokes this spec.
_UNSAFE_DLL_SEARCH_PATH = re.compile(r"(?i)(Java_Temurin|\\Java\\|\\jdk[^\\]*\\|\\jre[^\\]*)")
os.environ["PATH"] = os.pathsep.join(
    entry for entry in os.environ.get("PATH", "").split(os.pathsep)
    if not _UNSAFE_DLL_SEARCH_PATH.search(entry)
)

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

# Use Microsoft's centrally installed Visual C++ Redistributable as an
# installer prerequisite instead of copying app-local VC runtime DLLs.
# The Inno Setup bootstrapper downloads the official x64 package from Microsoft
# when a sufficiently recent runtime is not already installed.
VC_RUNTIME_DLLS = {
    "msvcp140.dll",
    "msvcp140_1.dll",
    "msvcp140_2.dll",
    "msvcp140_atomic_wait.dll",
    "msvcp140_codecvt_ids.dll",
    "vcruntime140.dll",
    "vcruntime140_1.dll",
    "vcruntime140_2.dll",
    "concrt140.dll",
}
a.binaries = [
    entry for entry in a.binaries
    if Path(str(entry[0])).name.lower() not in VC_RUNTIME_DLLS
]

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
