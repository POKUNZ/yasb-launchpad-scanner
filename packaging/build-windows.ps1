param(
    [switch]$RequireReleaseGate
)

$ErrorActionPreference = "Stop"
$Root = Split-Path -Parent $PSScriptRoot
Set-Location $Root

Write-Host "Installing build dependencies..."
python -m pip install --upgrade pip
python -m pip install -r requirements-build.txt

Write-Host "Building desktop application..."
# PyInstaller resolves native DLL dependencies using PATH. Do not let unrelated
# Java/JDK directories contribute Windows API-set or UCRT DLLs to this bundle.
$OriginalPath = $env:PATH
try {
    $env:PATH = (($env:PATH -split ';') | Where-Object {
        $_ -notmatch '(?i)(\\Java\\|\\jdk[^\\]*\\|\\jre[^\\]*\\|Java_Temurin)'
    }) -join ';'
    python -m PyInstaller --clean --noconfirm YASBLaunchpadScanner.spec
    if ($LASTEXITCODE -ne 0) { throw "PyInstaller failed with exit code $LASTEXITCODE" }
} finally {
    $env:PATH = $OriginalPath
}

Write-Host "Auditing the exact frozen application bundle..."
& (Join-Path $PSScriptRoot "audit-licenses.ps1")

Write-Host "Preparing and verifying the exact Qt corresponding-source archives..."
& (Join-Path $PSScriptRoot "prepare-qt-source-bundle.ps1")

if ($RequireReleaseGate) {
    # This flag must only be set after the documented clean-Windows LGPL
    # replacement test has passed and the evidence report is complete.
    if ($env:QT_LGPL_REPLACEMENT_TEST_PASSED -ne "true") {
        throw "Release build blocked: set QT_LGPL_REPLACEMENT_TEST_PASSED=true only after the documented test has passed."
    }
    $ReportPath = Join-Path $Root "packaging/release-evidence/LGPL-REPLACEMENT-TEST-REPORT.md"
    if (-not (Test-Path -LiteralPath $ReportPath)) {
        throw "Release build blocked: the LGPL replacement test report is missing."
    }
    $Report = Get-Content -LiteralPath $ReportPath -Raw
    if (-not $Report.Contains("Status: PASS")) {
        throw "Release build blocked: the LGPL replacement test report is not marked Status: PASS."
    }
    if ($env:NATIVE_DEPENDENCY_REVIEW_PASSED -ne "true") {
        throw "Release build blocked: set NATIVE_DEPENDENCY_REVIEW_PASSED=true only after the native dependency review has passed."
    }
    $NativeReportPath = Join-Path $Root "packaging/release-evidence/NATIVE-DEPENDENCY-REVIEW-REPORT.md"
    if (-not (Test-Path -LiteralPath $NativeReportPath)) {
        throw "Release build blocked: the native dependency review report is missing."
    }
    $NativeReport = Get-Content -LiteralPath $NativeReportPath -Raw
    if (-not $NativeReport.Contains("Status: PASS")) {
        throw "Release build blocked: the native dependency review report is not marked Status: PASS."
    }
} else {
    Write-Warning "This is a test candidate only. Do not distribute it as a public release until the LGPL replacement test and all release reviews pass."
}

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
$Version = if ($env:APP_VERSION) { $env:APP_VERSION } else { "0.1.0-candidate" }
New-Item -ItemType Directory -Force -Path "release" | Out-Null
& $IsccPath "/DMyAppVersion=$Version" "packaging/installer.iss"
if ($LASTEXITCODE -ne 0) { throw "Inno Setup failed with exit code $LASTEXITCODE" }
Write-Host "Installer created at: $Root\release\YASB-Launchpad-Scanner-Setup.exe"
