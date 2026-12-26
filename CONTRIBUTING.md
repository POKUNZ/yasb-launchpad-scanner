# Contributing

Thanks for your interest in improving YASB Launchpad Scanner!

This is an unofficial community project and is not affiliated with, endorsed by, sponsored by, or officially maintained by the YASB developers.

## Before you start

- Search existing issues and pull requests before starting work.
- For substantial features or behavior changes, open an issue first so the approach can be discussed.
- Keep changes focused and compatible with the project's stated Windows and YASB support targets.
- Do not include personal configuration files, credentials, game-library manifests, or other private data in commits or screenshots.

## Development setup

Use Python 3.10 or newer.

```powershell
git clone https://github.com/POKUNZ/yasb-launchpad-scanner.git
cd yasb-launchpad-scanner
python -m pip install -r requirements-dev.txt
python -m pip install -r requirements-gui.txt
python -m pytest
```

For GUI work, run:

```powershell
python -m launchpad_scanner.gui
```

## Pull request guidelines

1. Create a branch for your change.
2. Make the smallest practical change that solves the problem.
3. Add or update tests when behavior changes.
4. Run `python -m pytest` and report the result in your pull request.
5. Describe the motivation, implementation, screenshots (for UI changes), and any known limitations.
6. Keep documentation and examples in sync with the code.

Pull requests are reviewed before merging. Opening a pull request does not guarantee acceptance.

## Reporting bugs

When opening an issue, include:

- A clear description of the problem.
- Steps to reproduce it.
- Expected and actual behavior.
- Relevant error messages or logs.
- Windows version and YASB version, when relevant.

Remove usernames, personal paths, tokens, and other private information before sharing logs.

## License

No open-source license has been selected for this repository yet. Do not assume that public visibility grants permission to reuse, redistribute, or modify the code. The project owner should add a license before advertising the project as open source or accepting contributions under an explicit open-source license.
