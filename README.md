# YASB Launchpad Scanner

A Windows companion utility for **YASB Launchpad** that automatically discovers installed applications, organizes them into Launchpad groups, and safely syncs selected entries to your Launchpad configuration.

## Project Credits

**Originally created and maintained by [POKUNZ](https://github.com/POKUNZ).**

YASB Launchpad Scanner is an independent community project created to make application discovery and Launchpad organization easier for YASB users. The project welcomes community contributions, improvements, and independent forks.

> **Unofficial community project.** This project is not affiliated with, endorsed by, sponsored by, or officially maintained by the YASB developers. YASB is a separate project, and all product names and trademarks belong to their respective owners.

## Why I Built This

It started with a small inconvenience in my daily workflow.

I've been using **YASB** to customize my Windows desktop and keep things clean and minimal by hiding application icons from the taskbar. However, I still wanted a convenient way to access my applications without having to search for them through Windows every time.

That's when I started using **YASB Launchpad**.

But there was one problem: Launchpad started out empty.

However, setting up Launchpad meant adding applications manually, one by one. That quickly became tedious, especially when dealing with a large number of installed applications.

So I thought: *Why not automate this?*

That's how **YASB Launchpad Scanner** was born.

I built this tool to scan installed applications, identify them, and organize them into categories so that adding applications to Launchpad becomes much less of a chore.

Instead of spending time manually adding and organizing applications, you can let the scanner do most of the work.

**And that's basically the whole purpose of this app.**

## Before you start

> [!IMPORTANT]
> **You need YASB installed, and the Launchpad widget must be available and configured in YASB.** This scanner does not install YASB, install the Launchpad widget, or add the widget to your bar. It only prepares the app entries that the Launchpad widget reads.
>
> If YASB or its Launchpad widget is missing, this tool cannot give you a working Launchpad on your desktop. Set up YASB and enable/configure its Launchpad widget first, then use this scanner to populate it.

### Requirements

- Windows 10 or Windows 11 (64-bit).
- [YASB](https://github.com/amnweb/yasb) installed, with the **Launchpad widget configured**.
- YASB 2.x. The generated `apps.json` structure was checked against the YASB v2.1.0 source format using test data.
- Steam and/or Epic Games installed for game discovery. Start Menu scanning is optional.
- Python 3.10+ is needed only when running from source or contributing to development.

## Download and install

### Source code (Available now)

The source code is publicly available. You can clone the repository or download its ZIP and run the application by following the [Run from source](#run-from-source) instructions below.

Running from source requires Python 3.10+ and the project dependencies. The original project code and documentation are licensed under MIT; third-party dependencies retain their own licenses. See [License](#license) and [Third-Party Notices](THIRD-PARTY-NOTICES.md) for details.

### Windows installer (Release candidate tested; public release pending)

A standalone Windows installer candidate has now been built, installed, and launched successfully in a manual test. The application opened and ran on the test machine. However, this candidate is **not yet approved for public distribution**: the remaining clean-Windows, native-dependency, and LGPL release checks must still be completed.

A manual smoke test of the current installer candidate has also been completed on the maintainer's Windows machine: installation succeeded, the application launched and ran, and the uninstaller completed successfully. The expected per-user installation directory was then checked under `%LOCALAPPDATA%\\Programs` and the application folder was absent. This does not replace clean-Windows testing or the release-specific dependency and LGPL checks. Start Menu/Desktop shortcut cleanup and preservation of user data have not yet been separately verified.

The main items still blocking the installer release are:

- **Qt LGPL replacement test:** We need to verify on a clean Windows machine that a user can replace the bundled Qt libraries with a compatible modified build. The test procedure and evidence report are prepared, but the test has not been run yet.
- **Native dependency review:** The exact native binaries, their origins, license obligations, and deployment choices still need a release-specific review. This includes validating the Microsoft Visual C++ Redistributable prerequisite and the Universal CRT/API-set files on clean Windows 10 and 11 systems.
- **Clean-Windows installer validation:** The installer candidate has successfully installed and launched on the test machine. The Microsoft Visual C++ Redistributable prerequisite path, including its download/UAC flow when the runtime is missing, still needs verification on a clean Windows environment.
- **Release materials:** The matching Qt/PySide6 source archives and all third-party notices must be checked against the exact candidate build.

These checks are documented in the [LGPL replacement test procedure](packaging/LGPL-REPLACEMENT-TEST.md), the [LGPL test report](packaging/release-evidence/LGPL-REPLACEMENT-TEST-REPORT.md), and the [native dependency review report](packaging/release-evidence/NATIVE-DEPENDENCY-REVIEW-REPORT.md). The reports remain marked **NOT RUN** until the required testing and review have actually been completed.

Once all release requirements are complete, the installer will be published on the [GitHub Releases](https://github.com/POKUNZ/yasb-launchpad-scanner/releases) page.

**Code-signing note:** The current Windows installer is not digitally signed with an Authenticode certificate. Windows may therefore show an `Unknown publisher` or SmartScreen reputation warning. This is expected for the current unsigned candidate; users should download it only from this project's official GitHub Releases page and review the source code if they prefer to build it themselves. Code signing may be considered for a future release.

**In short:** The application source is available now, and an installer candidate has been tested successfully. The public installer release remains on hold until its licensing, native-dependency, and clean-Windows validation requirements are complete.

## How it works

YASB Launchpad Scanner is designed to handle the repetitive work of building and maintaining a Launchpad library. Instead of manually adding entries one by one in the Launchpad widget, use the scanner to discover installed software, organize the results, review them, and sync the entries you want.

### Automatic discovery

- Finds installed Steam games.
- Finds installed Epic Games titles.
- Optionally discovers apps through Windows Start Menu shortcuts.
- Keeps discovery separate from applying changes, so you can review everything first.

### Automatic grouping and customization

Steam and Epic games are assigned to `Games` by default. Start Menu apps are automatically categorized using an offline, rule-based engine: `Browsers`, `Development`, `Communication`, `Media`, `Productivity`, or `Utilities`. On Windows, the scanner can also enrich a shortcut with matching uninstall-registry metadata, including its display name, publisher, install location, and executable path. Metadata is matched conservatively by normalized display name and is used only to improve categorization; it never creates extra app entries. Apps that still do not match a known rule use the `Other` fallback group. You can edit an individual app group or bulk-assign a custom group to checked apps; those choices are remembered between scans and take priority over automatic categorization. The GUI also provides grouping recovery controls to reset checked apps to their automatic groups, clear all saved per-app overrides, or restore the default source groups. These actions change Scanner preferences only and do not modify the Launchpad `apps.json`. The fallback group for unrecognized Start Menu apps can also be customized.

### Safe synchronization

- Shows a preview before changing your Launchpad entries.
- Detects likely duplicates so existing entries are not added again.
- Lets you select which discovered apps to add.
- Creates a backup before replacing an existing `apps.json`.
- Offers backup listing and restore in the desktop GUI.
- Preserves existing Launchpad entries rather than replacing your library with scan results.

## Run from source

### 1. Download the project

Clone the repository:

~~~powershell
git clone https://github.com/POKUNZ/yasb-launchpad-scanner.git
cd yasb-launchpad-scanner
~~~

Or download the ZIP from GitHub and extract it.

### 2. Desktop GUI

Install the GUI dependencies:

~~~powershell
python -m pip install -r requirements-gui.txt
~~~

Launch the application:

~~~powershell
python -m launchpad_scanner.gui
~~~

The GUI includes:

- **Overview** — a quick introduction to the scanner.
- **Library Scanner** — choose Steam, Epic Games, and optional Start Menu sources; scan and review discovered apps before applying.
- **Backups** — view available backups and restore a previous `apps.json`.
- **Settings** — choose Light, Dark, or Catppuccin appearance and open your YASB configuration folder.

Scanning is read-only. Review the results and select the entries you want before applying changes.

## Command-line usage

The CLI is useful if you prefer PowerShell or want to run a quick scan without opening the GUI.

Preview discovered games first:

~~~powershell
python sync.py
~~~

If the preview looks correct, write the entries to your YASB Launchpad configuration:

~~~powershell
python sync.py --write
~~~

### Include Start Menu apps

Start Menu discovery is optional:

~~~powershell
python sync.py --apps
~~~

Filter the apps included:

~~~powershell
python sync.py --apps --only Discord Steam
python sync.py --apps --exclude UnwantedApp AnotherApp
~~~

Each scan source can use its own Launchpad group. Defaults are `Games` for Steam, `Games` for Epic Games, and `Other` for unrecognized Start Menu entries. Recognized Start Menu apps are automatically categorized. You can customize the fallback groups independently:

~~~powershell
python sync.py --steam-group "Steam Games" --epic-group "Epic Games" --apps-group "Utilities"
~~~

The legacy `--group` option remains available as a shared default for Steam and Epic games. Run `python sync.py --help` to see all available options.

## Where are the Launchpad entries saved?

By default, the scanner uses your YASB configuration directory:

~~~text
%USERPROFILE%\\.config\\yasb\\launchpad\\apps.json
~~~

The scanner updates the `apps.json` file read by the YASB Launchpad widget. It does **not** create or enable the widget itself. If your YASB configuration uses a custom directory, set the `YASB_CONFIG_HOME` environment variable before launching the scanner.

After applying changes, open or refresh your YASB Launchpad as needed to see the new entries.

## Safety notes

- Scanning and previewing do not modify `apps.json`.
- Applying changes preserves existing entries and adds the selected new entries.
- If an `apps.json` already exists, a timestamped backup is created before it is replaced.
- Invalid or malformed configuration data is rejected rather than overwritten.
- Review the preview before applying changes. You remain in control of what gets added.

## Current Limitations

- **Icon extraction is best effort.** Some discovered applications may not have an available icon.
- **No automatic removal of uninstalled applications.** The scanner currently focuses on discovering and adding selected entries. It does not automatically remove Launchpad entries for games or applications that have been uninstalled.
- **Automatic categorization is rule-based.** The scanner uses maintained product-name rules, Start Menu folder names, and available Windows uninstall-registry metadata to determine application categories. It works offline and does not use AI or cloud-based recognition.
- **Registry metadata is enrichment only.** Installed-app metadata is matched against existing Start Menu shortcuts using normalized display names. Registry entries do not independently create application entries, and unmatched applications may fall back to `Other`.
- **Start Menu discovery relies on shortcuts.** Applications without discoverable Start Menu shortcuts, including some Microsoft Store applications, may not be detected.
- **YASB compatibility.** The project currently targets YASB 2.x. Compatibility with YASB 3.x has not been verified.

## Project roadmap

### Milestone 1 — Core Scanner (Completed)
- [x] Automatic discovery from Steam, Epic Games, and optional Windows Start Menu shortcuts.
- [x] Safe preview, duplicate detection, backups, and explicit Launchpad synchronization.
- [x] Desktop GUI, CLI, grouping controls, and recovery options.

### Milestone 2 — Smart Detection (Completed)
- [x] Expand application recognition rules.
- [x] Improve categorization with Start Menu folder and Windows installed-app metadata.
- [x] Use executable metadata as an additional detection signal.
- [x] Keep unknown or unmatched applications in the configurable `Other` fallback group.
- [x] Add automated coverage for metadata matching and categorization.

### Milestone 3 — Public Binary Release (In Progress)
- [ ] Complete the release-specific review of bundled Qt modules, plugins, and native dependencies.
- [x] Generate a native-binary inventory with file versions and SHA-256 hashes for the Windows build.
- [x] Document the detected OpenSSL and Mesa llvmpipe components and include their license notices in the frozen application.
- [ ] Verify that no app-local Microsoft Visual C++ runtime DLLs are bundled, and test the official Microsoft Visual C++ Redistributable prerequisite on a clean Windows machine.
- [ ] Review any bundled Universal CRT/API-set forwarders, confirm their source paths, and validate the Windows 10/11 deployment strategy on clean systems in the [native dependency review report](packaging/release-evidence/NATIVE-DEPENDENCY-REVIEW-REPORT.md).
- [x] Automate retrieval and SHA-256 verification of the exact Qt 6.12.1 and Qt for Python (PySide6/Shiboken6) 6.12.1 source archives for tagged releases.
- [ ] Review the corresponding-source package and all third-party notices for the exact release build.
- [ ] Verify on a clean Windows machine that users can replace the bundled Qt libraries with compatible modified builds, following the [LGPL replacement test procedure](packaging/LGPL-REPLACEMENT-TEST.md) and recording the result in the [test report](packaging/release-evidence/LGPL-REPLACEMENT-TEST-REPORT.md).
- [ ] Verify that the uninstaller removes its Start Menu and optional Desktop shortcuts.
- [ ] Verify that uninstall does not remove or alter YASB configuration or other user data.
- [ ] Complete the clean-Windows installer and Microsoft Visual C++ Redistributable prerequisite validation.
- [ ] Finalize and publish the Windows installer and release assets.

The source repository is public and contributions are welcome. Milestone 3 is intentionally left for future work and community contributions, especially licensing review, Windows testing, documentation, and release preparation. **No public Windows installer is available until its release requirements are complete.**

## Contributing

Contributions, bug reports, documentation improvements, and feature suggestions are welcome. If you would like to help:

1. Check the existing [issues](https://github.com/POKUNZ/yasb-launchpad-scanner/issues) first, or open one to discuss a substantial change.
2. Fork the repository and create a focused branch for your change.
3. Follow the development setup below and run the test suite.
4. Open a [Pull Request](https://github.com/POKUNZ/yasb-launchpad-scanner/pulls) against `feature/core-refactor` for review. Explain what changed, why it is useful, and how you tested it.

Small, focused pull requests are easier to review. Please avoid unrelated formatting changes, include tests for bug fixes or new behavior where practical, and keep the unofficial-project disclaimer intact.

## Development

Install development dependencies and run the test suite:

~~~powershell
python -m pip install -r requirements-dev.txt
python -m pytest
~~~

### Build the Windows installer

To create an installer candidate for testing, install Inno Setup 6 and run:

~~~powershell
powershell -ExecutionPolicy Bypass -File packaging/build-windows.ps1
~~~

This builds the frozen application, audits the exact bundled files, prepares the matching Qt source archives, and creates a test-candidate installer in the `release` folder. A candidate is for verification only and must not be distributed publicly. The installer does not bundle app-local VC++ runtime DLLs; if a compatible Microsoft Visual C++ x64 runtime is missing, setup requests UAC approval and downloads the official package directly from Microsoft, so internet access and elevation are needed only in that case.

The same candidate can be built from GitHub Actions using **Actions → Build Windows installer → Run workflow**. A manual run uploads the installer and audit/source artifacts for testing; it does not publish a GitHub Release.

Before a release-gated build, both reviews must actually pass: complete `packaging/release-evidence/LGPL-REPLACEMENT-TEST-REPORT.md` and [the native dependency review report](packaging/release-evidence/NATIVE-DEPENDENCY-REVIEW-REPORT.md), each with the exact line `Status: PASS`. For a locally release-gated build, set both environment flags and pass `-RequireReleaseGate`:

~~~powershell
$env:QT_LGPL_REPLACEMENT_TEST_PASSED = "true"
$env:NATIVE_DEPENDENCY_REVIEW_PASSED = "true"
powershell -ExecutionPolicy Bypass -File packaging/build-windows.ps1 -RequireReleaseGate
~~~

The environment flag is an administrative safeguard, not a substitute for the documented test or a legal review. Tagged GitHub Releases are published only after both reports and both repository variables pass the release gate.

### Project structure

- `launchpad_scanner/core.py` — configuration loading, duplicate detection, preview planning, and safe writing.
- `launchpad_scanner/service.py` — shared discovery orchestration for the GUI and CLI.
- `launchpad_scanner/metadata.py` — read-only Windows installed-app metadata used to improve Start Menu categorization.
- `launchpad_scanner/scanners/` — Steam, Epic, and Start Menu discovery.
- `launchpad_scanner/icons.py` — best-effort Windows icon extraction and preparation.
- `launchpad_scanner/gui/` — optional PySide6 desktop interface.
- `packaging/` — Inno Setup installer definition and local build script.
- `sync.py` — command-line interface.

## License

This project's original code and documentation are licensed under the [MIT License](LICENSE), copyright (c) 2026 POKUNZ. MIT does not relicense third-party dependencies or bundled components.

The desktop GUI uses Qt for Python (PySide6 Essentials) and Qt 6. Their applicable upstream licenses and user rights are documented in [THIRD-PARTY-NOTICES.md](THIRD-PARTY-NOTICES.md) and the [license information](licenses/README.md). The project intends to use the LGPLv3 licensing option for Qt components where that license applies.

**Binary distribution is not release-ready until the exact Qt components and third-party notices have been audited, users' Qt library replacement rights have been verified, and the corresponding Qt source delivery method required by the applicable license is in place.** The Windows license-audit workflow is a release gate and inventory, not a legal certification.
