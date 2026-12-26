$ErrorActionPreference = "Stop"
$Root = Split-Path -Parent $PSScriptRoot
Set-Location $Root

Write-Host "Installing build dependencies..."
python -m pip install --upgrade pip
python -m pip install -r requirements-build.txt

Write-Host "Building desktop application..."
python -m PyInstaller --clean --noconfirm YASBLaunchpadScanner.spec

Write-Host "Auditing the exact frozen application bundle..."
& (Join-Path $PSScriptRoot "audit-licenses.ps1")

# Keep local builds aligned with the GitHub Actions release gate. This flag
# must only be set after the documented clean-Windows LGPL replacement test
# has passed and the evidence report has been completed.
if ($env:QT_LGPL_REPLACEMENT_TEST_PASSED -ne "true") {
    throw "Installer build blocked: complete packaging/LGPL-REPLACEMENT-TEST.md, record Status: PASS in packaging/release-evidence/LGPL-REPLACEMENT-TEST-REPORT.md, then set QT_LGPL_REPLACEMENT_TEST_PASSED=true."
}
$ReportPath = Join-Path $Root "packaging/release-evidence/LGPL-REPLACEMENT-TEST-REPORT.md"
if (-not (Test-Path -LiteralPath $ReportPath)) {
    throw "Installer build blocked: the LGPL replacement test report is missing."
}
$Report = Get-Content -LiteralPath $ReportPath -Raw
if (-not $Report.Contains("Status: PASS")) {
    throw "Installer build blocked: the LGPL replacement test report is not marked Status: PASS."
}

Write-Host "Preparing and verifying the exact Qt corresponding-source archives..."
& (Join-Path $PSScriptRoot "prepare-qt-source-bundle.ps1")

$Iscc = Get-Command ISCC.exe -ErrorAction SilentlyContinue
if (-not $Iscc) {
    $Candidates = @(
        "${env:ProgramFiles(x86)}\Inno Setup 6\ISCC.exe",
        "$env:ProgramFiles\Inno Setup 6\ISCC.exe"
    )
    $IsccPath = $Candidates | Where-Object { Test-Path $_ } | Select-Object -First 1
} else {
    $IsccPath = $Iscc.Source
}
if (-not $IsccPath) {
    throw "Inno Setup 6 was not found. Install it from https://jrsoftware.org/isinfo.php and run this script again."
}
$Version = if ($env:APP_VERSION) { $env:APP_VERSION } else { "0.1.0" }
New-Item -ItemType Directory -Force -Path "release" | Out-Null
& $IsccPath "/DMyAppVersion=$Version" "packaging/installer.iss"
if ($LASTEXITCODE -ne 0) { throw "Inno Setup failed with exit code $LASTEXITCODE" }
Write-Host "Installer created at: $Root\release\YASB-Launchpad-Scanner-Setup.exe"
