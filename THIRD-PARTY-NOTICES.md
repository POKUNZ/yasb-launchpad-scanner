# Third-Party Notices

YASB Launchpad Scanner includes and/or is built with third-party software. This notice supplements the individual license texts and does not replace them.

The root `LICENSE` (MIT) applies only to original project code and documentation. It does not relicense any third-party component.

## Runtime components in the Windows GUI build

| Component | Version in the audited build | Purpose | License route |
|---|---:|---|---|
| Qt for Python — PySide6 Essentials | 6.12.1 | Python bindings for the Qt modules imported by the GUI | The project intends to use the LGPLv3 option available for the community distribution. |
| Shiboken6 | 6.12.1 | Runtime support for PySide6 | LGPLv3 option, subject to the exact upstream component terms. |
| Qt 6 libraries and required plugins | 6.12.1 | GUI framework and Windows platform integration | Component-specific Qt licensing applies. The actual modules, plugins, and bundled native dependencies must be inventoried for every release. |
| Microsoft Visual C++ runtime DLLs | 14.42.34438.0 and 14.44.35211.0 detected | Native runtime support for compiled components | Redistributable only when the exact files are unmodified, sourced from an authorized Visual Studio REDIST location/package, and distributed under applicable Microsoft terms. The audit metadata does not prove provenance or the publisher's redistribution eligibility. |
| OpenSSL | `libcrypto-3.dll` 3.0.16; `libcrypto-3-x64.dll` and `libssl-3-x64.dll` 3.5.9 | Cryptographic libraries used by bundled runtime components | Apache License 2.0. The license text is included as `licenses/Apache-2.0.txt`. |
| Universal CRT and API-set forwarders | 43 Microsoft Windows OS DLLs detected, including `ucrtbase.dll`; ProductVersion 10.0.26100.1742 | C runtime support for native binaries | Local deployment is supported but not recommended. Microsoft says local UCRT deployment should use the Windows SDK `Redist/ucrt/DLLs` files; the audit metadata does not prove that these copies came from that source. Windows 10/11 use the OS-managed UCRT regardless of app-local copies. Verify origin and target-OS behavior before release. |
| Mesa llvmpipe (`opengl32sw.dll`) | Present; version metadata unavailable | Qt software OpenGL fallback | Qt's attribution identifies Mesa llvmpipe and lists MIT and Boost Software License 1.0 terms. Notices are included in `licenses/MESA-LLVMPipe-NOTICE.md` and `licenses/BSL-1.0.txt`. |

The GUI uses the Essentials distribution rather than the full PySide6 meta-package. The build is configured to collect imported Qt modules rather than every PySide6 submodule. This is intended to avoid bundling unrelated Addons, WebEngine, PDF, Designer, and QML components. The Windows audit workflow checks the actual frozen output; its report, not this declaration, is the evidence of what a particular build contains.

The most recently reviewed Windows audit snapshot detected native Qt runtime files for QtCore, QtGui, QtWidgets, QtNetwork, and QtSvg, plus plugin families for Windows platforms, image formats, icon engines, TLS backends, network information, styles, and generic integration. It also detected Microsoft Visual C++ runtime DLLs and `opengl32sw.dll`. This is an observed bundle inventory, not a declaration that every detected plugin is required at runtime or that every file has identical licensing. Review the exact `qt-bundled-files.csv` and `qt-native-binaries.csv` artifacts for each build, then verify the upstream license and notice for every shipped module, plugin, and native dependency.

## OpenSSL

The Windows audit detected the following OpenSSL native libraries: `libcrypto-3.dll` 3.0.16, `libcrypto-3-x64.dll` 3.5.9, and `libssl-3-x64.dll` 3.5.9. OpenSSL 3.0 and later are distributed under Apache License 2.0. The complete license text is included in `licenses/Apache-2.0.txt`. The audit records file versions and SHA-256 hashes; verify this inventory again for every release.

- [OpenSSL license information](https://www.openssl.org/source/license.html)

## Mesa llvmpipe software OpenGL fallback

The audited bundle contains `_internal/PySide6/opengl32sw.dll`. Qt 6.12 documents that prebuilt Windows Qt packages ship Mesa llvmpipe under this filename as a software OpenGL fallback. The DLL has no version-resource metadata in the audit, so its exact Mesa build version remains unverified. Qt's llvmpipe attribution includes MIT-licensed components credited to Brian Paul and the Khronos Group, plus a C11 threads emulation component under Boost Software License 1.0. The corresponding notices are included in `licenses/MESA-LLVMPipe-NOTICE.md` and `licenses/BSL-1.0.txt`. Do not remove this DLL solely to reduce the licensing surface: test Qt startup and rendering on systems without a suitable hardware OpenGL driver first.

- [Qt 6.12 Windows graphics acceleration](https://doc.qt.io/qt-6.12/windows-graphics.html)
- [Qt llvmpipe attribution](https://doc.qt.io/qt-6/qt-attribution-llvmpipe.html)

## Microsoft Visual C++ runtime redistribution

The audit found Microsoft Visual C++ runtime files at versions 14.42.34438.0 and 14.44.35211.0. Microsoft permits redistribution of specified runtime files subject to the applicable Visual Studio license terms; individual binaries must be unmodified and come from an authorized redistributable location/package. The file-version metadata alone does not establish that the CI build copied them from a permitted REDIST source or that the publisher has the required license eligibility. Confirm their provenance and eligibility before shipping an installer. If that cannot be established, change packaging to rely on the official Microsoft Visual C++ Redistributable prerequisite rather than silently shipping unverified runtime DLL copies.

- [Visual Studio 2022 redistribution](https://learn.microsoft.com/en-us/visualstudio/releases/2022/redistribution)
- [Microsoft guidance on redistributing Visual C++ files](https://learn.microsoft.com/en-us/cpp/windows/redistributing-visual-cpp-files)

## Universal CRT and API-set forwarders

The native-binary audit detected 43 Microsoft Windows OS DLLs at ProductVersion 10.0.26100.1742, including `ucrtbase.dll` and API-set forwarder DLLs. Microsoft documents app-local UCRT deployment as supported but not recommended; if used, the files should come from the Windows SDK `Redist/ucrt/DLLs` directory and the required set varies by operating system. On Windows 10 and 11, the OS copy is always used even when an app-local copy exists. The current metadata identifies the files as Windows OS components but does not establish that they were sourced from the SDK redistributable directory. Verify provenance and clean-machine behavior; if this app targets Windows 10/11 only, consider excluding unnecessary app-local copies after a clean-machine test.

- [Microsoft Universal CRT deployment guidance](https://learn.microsoft.com/en-us/cpp/windows/universal-crt-deployment)
- [Upgrade to the Universal CRT](https://learn.microsoft.com/en-us/cpp/porting/upgrade-your-code-to-the-universal-crt)

## Qt / PySide6 license information

The Qt for Python community distribution is available under LGPLv3, GPLv2, GPLv3, or a Qt commercial license. This project intends to rely on the LGPLv3 option for the Qt/PySide components it redistributes. This is not a claim that every Qt component is LGPL-licensed: some Qt modules and third-party components have different terms.

- [Qt for Python licensing](https://doc.qt.io/qtforpython-6/licenses.html)
- [Qt licensing for Qt 6.12](https://doc.qt.io/qt-6.12/licensing.html)
- [Qt open-source licensing obligations](https://www.qt.io/development/open-source-lgpl-obligations)
- [Qt for Python package on PyPI](https://pypi.org/project/PySide6-Essentials/)

The full LGPLv3 and GPLv3 license texts are included in the `licenses/` directory. The LGPLv3 text governs the intended LGPL route; the GPLv3 text is included as an additional reference for the upstream licensing alternatives. Inclusion of a license text alone does not satisfy every redistribution obligation.

### User rights and replaceable Qt libraries

The frozen Windows application places Qt runtime libraries in the application's `_internal\\PySide6\\` directory. The application is intended to use dynamically loaded Qt libraries that users can replace with interface-compatible modified versions. Users should close the application before replacing any Qt DLL and retain the original files for recovery.

The release workflow now prepares the exact upstream source archives for the pinned Qt 6.12.1 and Qt for Python (PySide6/Shiboken6) 6.12.1 runtime, verifies their SHA-256 digests, and attaches the archives plus a versioned source notice to tagged GitHub Releases. The source-preparation script and the expected upstream digests are maintained in `packaging/prepare-qt-source-bundle.ps1`. The required clean-machine replacement procedure and evidence template are maintained in `packaging/LGPL-REPLACEMENT-TEST.md` and `packaging/release-evidence/LGPL-REPLACEMENT-TEST-REPORT.md`.

This automated source delivery does not prove that every binary in the bundle has been correctly classified or that the user's replacement rights have been practically verified. Before publishing a binary release, the maintainer must still review the exact component inventory and test the replacement workflow on a clean Windows machine using an interface-compatible modified Qt build. If the bundled Qt/PySide version changes, update the source archives and expected digests before building a release. A link to Qt's upstream source repository by itself is not treated here as proof that this obligation has been met. **Do not publish a bundled installer until the source archives are attached, all third-party notices are reviewed, and the replacement test is complete.**

## Build and development tools

| Component | Use | License / terms | Distribution status |
|---|---|---|---|
| PyInstaller | Freezes the Python application | GPLv2 with a special exception for generated executables; some files use other licenses | Build-time tool; not intentionally redistributed as a standalone component. Its exception does not override licenses of bundled dependencies. |
| pyinstaller-hooks-contrib | PyInstaller hooks | Apache-2.0 and GPLv2 components | Build-time tool; not intentionally redistributed as a standalone component. |
| pytest | Automated tests | MIT | Development-only; not part of the runtime installer. |
| Inno Setup 6 | Creates the Windows setup executable | Inno Setup License and current commercial-use request | Build-time tool; the compiler is not bundled in the application. The project currently targets free, non-commercial community distribution. Re-check the current terms if commercial use or donations/revenue cross the publisher's stated threshold. |

The Inno Setup publisher currently describes a commercial user as a for-profit organization or individual/freelancer using it for for-profit work with annual revenue above USD 5,000, and notes that monetary donations for open-source/freeware count toward that threshold. It also states that each CI machine invoking the compiler counts as a user in a commercial context. See the current [commercial licensing FAQ](https://jrsoftware.org/ishelp/index.php?topic=commerciallicenses).

## Release-by-release checks

For every Windows binary release:

1. Use the exact dependency versions recorded by the Windows audit workflow.
2. Review `python-package-licenses.json`, `runtime-package-licenses.json`, `bundled-files.csv`, `bundled-license-files.csv`, `qt-bundled-files.csv`, `qt-native-binaries.csv`, `pyinstaller-collection-map.json`, and `native-binaries.csv` (including original source paths, collection types, product/version metadata, Authenticode signature status/signer, and SHA-256 hashes for native binaries).
3. Confirm no unused Qt modules, plugins, or optional wheels have entered the bundle.
4. Identify the licenses and notices for every Qt module, plugin, and third-party native library actually shipped. Include the applicable notices and license texts in the installed application.
5. Verify that users can replace the bundled LGPL Qt libraries with interface-compatible builds and run the application with those replacements.
6. Confirm Microsoft Visual C++ runtime DLL provenance and redistribution eligibility; version metadata alone is insufficient.
7. Confirm the Universal CRT and API-set forwarders are either correctly sourced from the Windows SDK redist set or excluded where the supported Windows versions provide them.
8. Attach or otherwise provide the exact corresponding Qt source package (and any modifications) for the release, or establish a legally sufficient written offer and fulfillment process before distribution.
9. Re-check the Inno Setup terms applicable to the exact compiler version and the project's actual use.

The release-specific review evidence is recorded in [NATIVE-DEPENDENCY-REVIEW-REPORT.md](packaging/release-evidence/NATIVE-DEPENDENCY-REVIEW-REPORT.md). The GitHub Release workflow requires that report and the LGPL replacement test report to be marked `Status: PASS` before publishing.\n\nThe automated audit is an inventory and release gate, not a legal opinion or certification. Package metadata can be incomplete. If any component's license or the LGPL replacement/source obligations are unclear, do not distribute the installer until reviewed by someone qualified to assess open-source licensing.

This document is informational and is not legal advice.
