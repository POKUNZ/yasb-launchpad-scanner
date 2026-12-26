# Third-Party Notices

This file records the third-party software used to develop and build YASB Launchpad Scanner. It supplements, and does not replace, the license texts and notices shipped by each upstream project.

The MIT License in the repository root applies only to original project code and documentation. It does not relicense third-party software.

## Runtime dependencies

| Component | How it is used | Upstream licensing | Distribution notes |
|---|---|---|---|
| PySide6 | Desktop GUI bindings for Qt 6 | LGPLv3, GPLv3, or Qt commercial licensing options (see upstream terms) | The PySide6 wheel brings related packages such as PySide6-Essentials, PySide6-Addons, and Shiboken6. A frozen build may also contain Qt libraries, plugins, and other components. Audit the actual output of each release build. |
| Qt 6 libraries and plugins | GUI framework loaded by the PySide6 application | Depends on the specific Qt module/component; LGPL/GPL/commercial and third-party notices may apply | If distributing under the LGPL option, satisfy the applicable LGPL obligations, provide required license texts/notices, and preserve users' rights to replace or relink the LGPL components as required. Verify the PyInstaller layout rather than assuming it is compliant. |
| Shiboken6 | Runtime support used by the Qt for Python bindings | Distributed as part of the Qt for Python licensing model; see upstream license materials | Include the applicable notices for the version and files actually shipped. |

## Build and development tools

| Component | How it is used | Upstream licensing | Distribution notes |
|---|---|---|---|
| PyInstaller | Freezes the Python application for Windows distribution | GPLv2 with a special exception for generated executables; some files are Apache-2.0 | PyInstaller's documented exception permits distributing generated executables under the application's chosen license, subject to dependency licenses. PyInstaller itself is a build-time tool and is not intentionally shipped as a separate component. |
| pytest | Runs the automated test suite | MIT | Development-only dependency; not included in the application installer. |
| Inno Setup 6 | Produces the Windows setup executable | Inno Setup License | External build prerequisite, not a Python dependency and not bundled as a separate application component. Review the current upstream terms, especially if the project or its distribution becomes commercial. |

## Project dependency declarations

- `requirements-gui.txt`: PySide6.
- `requirements-build.txt`: GUI requirements plus PyInstaller.
- `requirements-dev.txt`: pytest.
- `packaging/build-windows.ps1`: installs build requirements and invokes Inno Setup 6.
- `YASBLaunchpadScanner.spec`: collects PySide6 modules and their required binaries/data into the frozen application.

## Important release checks

This is an initial source-declaration audit, not a certification of a particular installer. The requirements currently use version ranges rather than a fully locked dependency set, so the exact transitive package versions and license files can change between builds.

Before publishing a Windows installer:

1. Build the installer from a clean Windows environment and record the exact resolved Python packages and versions (including transitive dependencies).
2. Inspect the PyInstaller `dist/YASBLaunchpadScanner` output and enumerate every bundled DLL, Qt plugin, Python package, and license/notice file.
3. Confirm the licensing route used for PySide6/Qt. If relying on LGPLv3, review the LGPLv3 requirements for the actual frozen layout, including delivery of the license text and notices and the user's ability to modify/replace the LGPL-covered components as required. Do not assume that merely including a notice is sufficient.
4. Include the applicable upstream Qt/PySide6/Shiboken and other third-party license texts/notices for the components actually shipped. The repository now bundles the LGPLv3 and GPLv3 license texts as a baseline; this does not replace the need to identify and include component-specific notices for the actual Qt modules/plugins shipped. Qt's third-party license list says only components used by the application need to be acknowledged.
5. Re-check the Inno Setup license applicable to the exact compiler version used for the release.
6. Update this file when dependencies, versions, bundled modules, or packaging behavior change.

## Upstream references

- [Qt for Python licensing](https://doc.qt.io/qtforpython-6/licenses.html)
- [Qt for Python project licensing](https://doc.qt.io/qtforpython-6/)
- [Qt LGPL/GPL obligations](https://www.qt.io/development/open-source-lgpl-obligations)
- [PyInstaller license and generated-executable exception](https://www.pyinstaller.org/en/stable/license.html)
- [Inno Setup license and usage information](https://jrsoftware.org/inno-setup)

This document is informational and is not legal advice. If the project is distributed commercially or the LGPL compliance of the frozen application is uncertain, obtain qualified legal review before release.
