# Native Dependency Release Review

Status: NOT RUN

This report records the release-specific review of every native binary in the Windows installer candidate. It must be completed against the exact commit and audit artifact intended for release.

## Build evidence

- Project commit:
- Windows audit workflow run:
- Audit artifact:
- Candidate installer SHA-256:
- Windows target versions tested:

## Microsoft Visual C++ runtime prerequisite

- Confirmed no app-local `MSVCP140*.dll`, `VCRUNTIME140*.dll`, or `CONCRT140.dll` files are present in the candidate:
- Microsoft Visual C++ x64 Redistributable version detected on clean test machine before setup:
- Official Microsoft download used if the runtime was missing:
- UAC/elevation and installation result:
- Registry version after installation:
- Application startup and scanner smoke test after installation:

The installer checks for version 14.44.35211.0 or newer and downloads the official Microsoft x64 package directly from Microsoft if needed. The project does not host or bundle the Microsoft installer package or app-local VC runtime DLLs. Microsoft states that runtime redistribution is limited to licensed Visual Studio users; the project avoids relying on app-local runtime redistribution.

## Universal CRT and API-set forwarders

- Exact files and source paths reviewed:
- Confirmed source directory (Windows system directory / Windows SDK REDIST / other):
- Deployment choice for Windows 10/11 x64:
- Any app-local files excluded, and evidence that they are unnecessary:
- Clean Windows 10 test result:
- Clean Windows 11 test result:

## Other native dependencies

- OpenSSL DLL versions, source paths, and Apache-2.0 notice verified:
- Mesa llvmpipe / `opengl32sw.dll` source and MIT/BSL notices verified:
- Qt modules and plugins in `qt-native-binaries.csv` reviewed:
- Other native DLL/PYD/EXE entries reviewed:
- Unknown or unmapped source paths resolved:

## Installed notices and corresponding source

- LICENSE and THIRD-PARTY-NOTICES present in installed application:
- Required third-party license texts and notices present:
- Qt 6.12.1 source archive hashes verified:
- PySide6/Shiboken6 6.12.1 source archive hashes verified:
- Corresponding-source manifest reviewed against the actual bundle:

## Final assessment

- Outcome:
- Reviewed by:
- Review date:
- Additional notes:

## Pass criteria

Set `Status: PASS` only when every native binary in the exact release candidate has a known origin and applicable license route; Microsoft runtime redistribution or prerequisite deployment is verified; the UCRT/API-set strategy is supported by clean Windows testing; all required notices are installed; and the corresponding-source package matches the bundled Qt/PySide versions.

If any item is unknown, leave the status as `NOT RUN` or mark it `FAIL`. Do not set the `NATIVE_DEPENDENCY_REVIEW_PASSED` repository variable to `true`.

This is a release evidence checklist, not legal advice.
