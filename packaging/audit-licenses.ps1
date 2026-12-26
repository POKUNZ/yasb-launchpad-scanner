$ErrorActionPreference = "Stop"
$Root = Split-Path -Parent $PSScriptRoot
Set-Location $Root

$ReportDir = Join-Path $Root "license-audit"
New-Item -ItemType Directory -Force -Path $ReportDir | Out-Null

Write-Host "Recording resolved Python package metadata..."
python -m pip freeze --all | Set-Content -Encoding utf8 (Join-Path $ReportDir "pip-freeze.txt")
python -m pip inspect --local | Set-Content -Encoding utf8 (Join-Path $ReportDir "pip-inspect.json")

Write-Host "Recording package license metadata..."
python -m pip install pip-licenses
python -m piplicenses --format=json --with-urls --output-file (Join-Path $ReportDir "python-package-licenses.json")
python -m piplicenses --format=markdown --with-urls --output-file (Join-Path $ReportDir "python-package-licenses.md")

$DistDir = Join-Path $Root "dist\YASBLaunchpadScanner"
if (-not (Test-Path $DistDir)) {
    throw "PyInstaller output was not found at $DistDir. Build the application before running this audit."
}

Write-Host "Inventoring files included in the frozen application..."
$Files = Get-ChildItem -LiteralPath $DistDir -Recurse -File | ForEach-Object {
    [PSCustomObject]@{
        RelativePath = $_.FullName.Substring($DistDir.Length + 1)
        Length = $_.Length
    }
}
$Files | Sort-Object RelativePath | Export-Csv -NoTypeInformation -Encoding utf8 (Join-Path $ReportDir "bundled-files.csv")

$LicenseFiles = $Files | Where-Object {
    $_.RelativePath -match '(?i)(^|[\\/])(licenses?|copyright|copying|notice)([._-]|$)|\.(license|notice|copyright)(\.|$)'
}
$LicenseFiles | Sort-Object RelativePath | Export-Csv -NoTypeInformation -Encoding utf8 (Join-Path $ReportDir "bundled-license-files.csv")

$QtFiles = $Files | Where-Object {
    $_.RelativePath -match '(?i)(PySide6|shiboken|Qt6|/plugins/|platforms/)'
}
$QtFiles | Sort-Object RelativePath | Export-Csv -NoTypeInformation -Encoding utf8 (Join-Path $ReportDir "qt-bundled-files.csv")

@"
# Windows license audit snapshot

Generated from the exact Windows build environment for this workflow run.

- `pip-freeze.txt` and `pip-inspect.json`: resolved Python environment.
- `python-package-licenses.json` and `.md`: package license metadata reported by pip-licenses.
- `bundled-files.csv`: files collected into the PyInstaller output.
- `bundled-license-files.csv`: likely license/notice files found in that output.
- `qt-bundled-files.csv`: Qt/PySide/Shiboken-related files found in that output.

This is an inventory for human review, not a legal compliance determination. Package metadata can be incomplete or inaccurate, and native bundled components must be checked against their upstream notices.
"@ | Set-Content -Encoding utf8 (Join-Path $ReportDir "README.md")

Write-Host "License audit snapshot created at $ReportDir"
