# LGPL Qt Library Replacement Test

This test is a release gate for the Windows installer. It must be performed on a clean Windows 10/11 x64 machine using the exact release candidate installer.

## Purpose

Demonstrate that the distributed application dynamically loads its Qt libraries from the installed application directory and can run with an interface-compatible modified Qt library, as required by the LGPL route selected for the Qt components.

A successful build or a replacement with an unmodified DLL is not sufficient evidence.

## Test procedure

1. Build a test-candidate installer from the exact commit intended for release. Run the `Build Windows installer` GitHub Actions workflow manually (`workflow_dispatch`) and download the `YASB-Launchpad-Scanner-Release-Candidate` artifact, or use `packaging/build-windows.ps1` locally. Manual candidate builds are allowed before this test; they do not publish a GitHub Release.
2. Install it on a clean Windows x64 machine. Record the Windows edition/build, installer SHA-256, and the Qt/PySide versions from the matching license-audit report.
3. Obtain and verify the matching Qt 6.12.1 and Qt for Python 6.12.1 source archives using `packaging/prepare-qt-source-bundle.ps1`.
4. Set up the supported Microsoft C++ build environment and build the Qt 6.12.1 shared libraries from the corresponding source. Use a build configuration compatible with the distributed Qt binaries (architecture, release/debug mode, compiler ABI, and relevant configure options).
5. Make a small, identifiable, non-ABI-changing modification to QtCore and rebuild the QtCore DLL. Do not change exported interfaces or class layouts.
6. Close YASB Launchpad Scanner. Back up the installed `_internal\PySide6\Qt6Core.dll` outside the application directory.
7. Replace that DLL with the modified, interface-compatible QtCore DLL. Do not replace unrelated files.
8. Launch the installed application. Verify that it starts, opens the main GUI, scans available sources, and can navigate the main views without Qt loader errors or crashes. Capture evidence that the modified DLL was loaded from the application directory.
9. Restore the original DLL and confirm the unmodified installation launches normally.
10. Record the exact build details, hashes, test results, and evidence references in [LGPL Replacement Test Report](release-evidence/LGPL-REPLACEMENT-TEST-REPORT.md).

## Pass criteria

- The replacement DLL was built from the exact corresponding Qt source version.
- The replacement preserves the binary interface expected by the bundled PySide6 bindings and other Qt libraries.
- The application successfully loads the modified DLL from its installed library directory and passes the smoke checks.
- The original installation can be restored.
- The report is complete and marked `Status: PASS`.

If any step cannot be completed, mark the report `Status: NOT RUN` or `Status: FAIL`. Do not set the `QT_LGPL_REPLACEMENT_TEST_PASSED` repository variable to `true`, and do not publish the installer.

This document is a technical test procedure, not legal advice. Confirm the final distribution arrangement against the applicable license text and obtain qualified legal review if needed.
