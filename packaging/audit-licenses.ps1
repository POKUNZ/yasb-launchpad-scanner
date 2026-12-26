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
$LicenseJson = Join-Path $ReportDir "python-package-licenses.json"
pip-licenses --format=json --with-urls --output-file $LicenseJson
pip-licenses --format=markdown --with-urls --output-file (Join-Path $ReportDir "python-package-licenses.md")

$AllLicenses = Get-Content -Raw $LicenseJson | ConvertFrom-Json
$RuntimeLicenses = @($AllLicenses | Where-Object {
    $_.Name -in @("PySide6_Essentials", "shiboken6")
})
$RuntimeLicenses | ConvertTo-Json -Depth 5 | Set-Content -Encoding utf8 (Join-Path $ReportDir "runtime-package-licenses.json")
if ($RuntimeLicenses.Count -ne 2) {
    throw "Expected PySide6_Essentials and shiboken6 runtime license metadata; found $($RuntimeLicenses.Count) entries."
}
$UnexpectedPackages = @($AllLicenses | Where-Object {
    $_.Name -in @("PySide6", "PySide6_Addons", "PySide6_WebEngine", "PySide6_Pdf")
})
if ($UnexpectedPackages.Count -gt 0) {
    throw "Unexpected optional PySide6 wheel(s) installed: $($UnexpectedPackages.Name -join ', '). Use PySide6-Essentials only."
}

$DistDir = Join-Path $Root "dist\YASBLaunchpadScanner"
if (-not (Test-Path $DistDir)) {
    throw "PyInstaller output was not found at $DistDir. Build the application before running this audit."
}

Write-Host "Inventoring files included in the frozen application..."
$Files = @(Get-ChildItem -LiteralPath $DistDir -Recurse -File | ForEach-Object {
    [PSCustomObject]@{
        RelativePath = $_.FullName.Substring($DistDir.Length + 1)
        Length = $_.Length
    }
})
$Files | Sort-Object RelativePath | Export-Csv -NoTypeInformation -Encoding utf8 (Join-Path $ReportDir "bundled-files.csv")

# Match license directories separately from license/notice filenames. The
# directory expression accepts a path separator after "licenses", so files
# such as licenses\README.md are included in the report.
$LicensePattern = '(?i)(^|[\\/])licenses?([\\/]|$)|(^|[\\/])(license|licence|copying|copyright|notice|third-party-notices)([._-]|$)|\.(license|notice|copyright)(\.|$)'
$LicenseFiles = @($Files | Where-Object { $_.RelativePath -match $LicensePattern })
$LicenseFiles | Sort-Object RelativePath | Export-Csv -NoTypeInformation -Encoding utf8 (Join-Path $ReportDir "bundled-license-files.csv")

$QtPattern = '(?i)(PySide6|shiboken|Qt6|[/\\]plugins[/\\]|platforms[/\\])'
$QtFiles = @($Files | Where-Object { $_.RelativePath -match $QtPattern })
$QtFiles | Sort-Object RelativePath | Export-Csv -NoTypeInformation -Encoding utf8 (Join-Path $ReportDir "qt-bundled-files.csv")

$QtNativeFiles = @($QtFiles | Where-Object {
    $_.RelativePath -match '(?i)\.(dll|pyd|exe)
$RequiredQtFiles = @(
    "_internal\PySide6\Qt6Core.dll",
    "_internal\PySide6\Qt6Gui.dll",
    "_internal\PySide6\Qt6Widgets.dll",
    "_internal\PySide6\plugins\platforms\qwindows.dll"
)
foreach ($RequiredQt in $RequiredQtFiles) {
    if ($RequiredQt -notin $BundledPaths) {
        throw "Expected Qt runtime component is missing from the frozen application: $RequiredQt"
    }
}

$RequiredNotices = @(
    "_internal\LICENSE",
    "_internal\THIRD-PARTY-NOTICES.md",
    "_internal\licenses\README.md",
    "_internal\licenses\LGPL-3.0-only.txt",
    "_internal\licenses\GPL-3.0-only.txt"
)
foreach ($Required in $RequiredNotices) {
    $Path = Join-Path $DistDir $Required
    if (-not (Test-Path -LiteralPath $Path)) {
        throw "Required license notice is missing from the frozen application: $Required"
    }
}

# These components are not intended to be used by the application. If they
# appear in the frozen output, stop and review PyInstaller collection behavior.
$UnexpectedPatterns = '(?i)(WebEngine|Qt6Pdf|QtPdf|Qt3D|QtCharts|QtDataVisualization|QtMultimedia|QtQuick|QtQml|QtDesigner|[/\\]qml[/\\]|[/\\]designer[/\\])'
$UnexpectedQt = @($QtFiles | Where-Object { $_.RelativePath -match $UnexpectedPatterns })
if ($UnexpectedQt.Count -gt 0) {
    $UnexpectedQt | Select-Object -First 50 | Format-Table -AutoSize | Out-String | Write-Host
    throw "Unexpected optional Qt components were bundled. Review qt-bundled-files.csv before distribution."
}

@"
# Windows license audit snapshot

Generated from the exact Windows build environment for this workflow run.

- pip-freeze.txt and pip-inspect.json: complete resolved build environment.
- python-package-licenses.json and .md: all installed package license metadata, including build/test tooling.
- runtime-package-licenses.json: PySide6 Essentials and Shiboken runtime package metadata.
- bundled-files.csv: files collected into the PyInstaller output.
- bundled-license-files.csv: likely license/notice files found in that output.
- qt-bundled-files.csv: Qt/PySide/Shiboken-related files found in that output.
- qt-native-binaries.csv: native Qt/PySide DLL, PYD, and EXE files found in that output.\n- native-binaries.csv: version metadata and SHA-256 hashes for every bundled DLL, PYD, and EXE, including non-Qt dependencies.

The workflow checks that required notice files are present and selected unused Qt modules are absent. This is an inventory/release gate, not a legal compliance determination. Package metadata can be incomplete, and all native bundled components still require human review.
"@ | Set-Content -Encoding utf8 (Join-Path $ReportDir "README.md")

Write-Host "License audit snapshot created at $ReportDir"

})
$QtNativeFiles | Sort-Object RelativePath | Export-Csv -NoTypeInformation -Encoding utf8 (Join-Path $ReportDir "qt-native-binaries.csv")

Write-Host "Recording version metadata and hashes for every bundled native binary..."
$NativeExtensions = @(".dll", ".pyd", ".exe")
$NativeFiles = @(Get-ChildItem -LiteralPath $DistDir -Recurse -File | Where-Object {
    $_.Extension.ToLowerInvariant() -in $NativeExtensions
} | ForEach-Object {
    $VersionInfo = [System.Diagnostics.FileVersionInfo]::GetVersionInfo($_.FullName)
    $Hash = (Get-FileHash -LiteralPath $_.FullName -Algorithm SHA256).Hash.ToLowerInvariant()
    [PSCustomObject]@{
        RelativePath = $_.FullName.Substring($DistDir.Length + 1)
        Length = $_.Length
        CompanyName = $VersionInfo.CompanyName
        ProductName = $VersionInfo.ProductName
        ProductVersion = $VersionInfo.ProductVersion
        FileVersion = $VersionInfo.FileVersion
        SHA256 = $Hash
    }
})
$NativeFiles | Sort-Object RelativePath | Export-Csv -NoTypeInformation -Encoding utf8 (Join-Path $ReportDir "native-binaries.csv")

$BundledPaths = @($Files | ForEach-Object { $_.RelativePath })
$RequiredQtFiles = @(
    "_internal\PySide6\Qt6Core.dll",
    "_internal\PySide6\Qt6Gui.dll",
    "_internal\PySide6\Qt6Widgets.dll",
    "_internal\PySide6\plugins\platforms\qwindows.dll"
)
foreach ($RequiredQt in $RequiredQtFiles) {
    if ($RequiredQt -notin $BundledPaths) {
        throw "Expected Qt runtime component is missing from the frozen application: $RequiredQt"
    }
}

$RequiredNotices = @(
    "_internal\LICENSE",
    "_internal\THIRD-PARTY-NOTICES.md",
    "_internal\licenses\README.md",
    "_internal\licenses\LGPL-3.0-only.txt",
    "_internal\licenses\GPL-3.0-only.txt"
)
foreach ($Required in $RequiredNotices) {
    $Path = Join-Path $DistDir $Required
    if (-not (Test-Path -LiteralPath $Path)) {
        throw "Required license notice is missing from the frozen application: $Required"
    }
}

# These components are not intended to be used by the application. If they
# appear in the frozen output, stop and review PyInstaller collection behavior.
$UnexpectedPatterns = '(?i)(WebEngine|Qt6Pdf|QtPdf|Qt3D|QtCharts|QtDataVisualization|QtMultimedia|QtQuick|QtQml|QtDesigner|[/\\]qml[/\\]|[/\\]designer[/\\])'
$UnexpectedQt = @($QtFiles | Where-Object { $_.RelativePath -match $UnexpectedPatterns })
if ($UnexpectedQt.Count -gt 0) {
    $UnexpectedQt | Select-Object -First 50 | Format-Table -AutoSize | Out-String | Write-Host
    throw "Unexpected optional Qt components were bundled. Review qt-bundled-files.csv before distribution."
}

@"
# Windows license audit snapshot

Generated from the exact Windows build environment for this workflow run.

- pip-freeze.txt and pip-inspect.json: complete resolved build environment.
- python-package-licenses.json and .md: all installed package license metadata, including build/test tooling.
- runtime-package-licenses.json: PySide6 Essentials and Shiboken runtime package metadata.
- bundled-files.csv: files collected into the PyInstaller output.
- bundled-license-files.csv: likely license/notice files found in that output.
- qt-bundled-files.csv: Qt/PySide/Shiboken-related files found in that output.
- qt-native-binaries.csv: native Qt/PySide DLL, PYD, and EXE files found in that output.

The workflow checks that required notice files are present and selected unused Qt modules are absent. This is an inventory/release gate, not a legal compliance determination. Package metadata can be incomplete, and all native bundled components still require human review.
"@ | Set-Content -Encoding utf8 (Join-Path $ReportDir "README.md")

Write-Host "License audit snapshot created at $ReportDir"
