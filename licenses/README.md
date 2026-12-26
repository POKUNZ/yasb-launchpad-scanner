# Third-party license information

YASB Launchpad Scanner's original code is MIT-licensed. That MIT license does not apply to bundled Qt/PySide components.

## Qt notice

The Windows GUI uses Qt for Python (PySide6 Essentials) and the Qt 6 libraries. The project intends to redistribute the community Qt components under their LGPLv3 terms where those terms apply. Some Qt components can carry different licenses, so the exact bundled component inventory and upstream notices must be checked for each release.

**This application uses the Qt framework under an open-source license.** A copy of the LGPLv3 text is provided as `LGPL-3.0-only.txt`. See the repository's `THIRD-PARTY-NOTICES.md` for the component list, upstream references, and release compliance notes.

## Replacing Qt libraries

The frozen Windows build keeps Qt runtime DLLs under `_internal\\PySide6\\` beside the application executable. Close the application before replacing any Qt DLL. A modified replacement must be interface-compatible with the bundled Qt version. Keep a backup of the original files so the application can be restored if the replacement is incompatible.

## Corresponding source

The maintainer must provide the complete corresponding source for the Qt libraries actually shipped, including modifications, or a legally sufficient written offer under the applicable LGPL terms. The release process is not complete until this source-delivery mechanism is in place and the replacement procedure has been tested. Do not treat the presence of this notice or an upstream source URL alone as proof of compliance.

For the exact version and fulfillment method associated with a published binary, use the corresponding GitHub Release's source-code notice and attachments.

## Additional bundled native components

The current Windows audit also detects OpenSSL and Qt's Mesa llvmpipe software OpenGL fallback. Their notices and license texts are supplied as:

- `Apache-2.0.txt` — OpenSSL 3.x.
- `MESA-LLVMPipe-NOTICE.md` — Mesa llvmpipe and Khronos attribution included with Qt's Windows software OpenGL fallback.
- `BSL-1.0.txt` — Boost Software License 1.0, including the C11 threads emulation attribution.

The installer does not intentionally bundle app-local Microsoft Visual C++ runtime DLLs. If the required x64 runtime (14.44.35211.0 or newer) is not already installed, setup downloads the official Microsoft Redistributable directly from Microsoft and installs it with user approval. Internet access is needed only when the runtime is missing. See `THIRD-PARTY-NOTICES.md` for the deployment rationale.
