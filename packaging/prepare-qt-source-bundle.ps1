$ErrorActionPreference = "Stop"
$Root = Split-Path -Parent $PSScriptRoot
Set-Location $Root

$ExpectedRuntimeVersion = "6.12.1"
$RequirementLines = @(Get-Content -LiteralPath (Join-Path $Root "requirements-gui.txt") | Where-Object {
    $_ -match '^\s*PySide6-Essentials=='
})
if ($RequirementLines.Count -ne 1 -or $RequirementLines[0].Trim() -ne "PySide6-Essentials==$ExpectedRuntimeVersion") {
    throw "Qt source bundle version mismatch. requirements-gui.txt must pin PySide6-Essentials==$ExpectedRuntimeVersion."
}

$RuntimeMetadataPath = Join-Path $Root "license-audit\runtime-package-licenses.json"
if (-not (Test-Path -LiteralPath $RuntimeMetadataPath)) {
    throw "Runtime license metadata is missing. Run packaging/audit-licenses.ps1 before preparing corresponding source."
}
$RuntimeMetadata = @(Get-Content -LiteralPath $RuntimeMetadataPath -Raw | ConvertFrom-Json)
foreach ($PackageName in @("PySide6_Essentials", "shiboken6")) {
    $Package = @($RuntimeMetadata | Where-Object { $_.Name -eq $PackageName })
    if ($Package.Count -ne 1 -or $Package[0].Version -ne $ExpectedRuntimeVersion) {
        throw "Expected $PackageName $ExpectedRuntimeVersion in the audited runtime metadata before source delivery."
    }
}

$ReleaseDir = Join-Path $Root "release"
New-Item -ItemType Directory -Force -Path $ReleaseDir | Out-Null

# SHA-256 digests are published by the official Qt download server's mirror
# metadata. These archives match the pinned PySide6/Shiboken6 runtime.
$Sources = @(
    @{
        Name = "qt-everywhere-src-6.12.1.tar.xz"
        Url = "https://download.qt.io/official_releases/qt/6.12/6.12.1/single/qt-everywhere-src-6.12.1.tar.xz"
        Sha256 = "cedb7a6dd4aec5d1c9d03df46028a523c9a274869528a6f3041667f47d14966f"
        Project = "Qt 6.12.1"
    },
    @{
        Name = "pyside-setup-everywhere-src-6.12.1.tar.xz"
        Url = "https://download.qt.io/official_releases/QtForPython/pyside6/PySide6-6.12.1-src/pyside-setup-everywhere-src-6.12.1.tar.xz"
        Sha256 = "0aa1cc6fccad1a3d326c01a793597d2c7cc9c81a9da2c2dd37e5d0bab04f2300"
        Project = "Qt for Python (PySide6 and Shiboken6) 6.12.1"
    }
)

foreach ($Source in $Sources) {
    $Destination = Join-Path $ReleaseDir $Source.Name

    if (Test-Path -LiteralPath $Destination) {
        $ExistingHash = (Get-FileHash -LiteralPath $Destination -Algorithm SHA256).Hash.ToLowerInvariant()
        if ($ExistingHash -ne $Source.Sha256) {
            Remove-Item -LiteralPath $Destination -Force
        }
    }

    if (-not (Test-Path -LiteralPath $Destination)) {
        Write-Host "Downloading $($Source.Project)..."
        Invoke-WebRequest -Uri $Source.Url -OutFile $Destination
    }

    $ActualHash = (Get-FileHash -LiteralPath $Destination -Algorithm SHA256).Hash.ToLowerInvariant()
    if ($ActualHash -ne $Source.Sha256) {
        throw "SHA-256 verification failed for $($Source.Name). Expected $($Source.Sha256), got $ActualHash."
    }

    Write-Host "Verified $($Source.Name): $ActualHash"
}

$Notice = @"
# Qt Corresponding Source — YASB Launchpad Scanner

This release includes the following unmodified upstream source archives for the Qt runtime components bundled with this Windows build:

| Component | Version | Archive | SHA-256 |
|---|---|---|---|
| Qt | 6.12.1 | qt-everywhere-src-6.12.1.tar.xz | cedb7a6dd4aec5d1c9d03df46028a523c9a274869528a6f3041667f47d14966f |
| Qt for Python (PySide6 and Shiboken6) | 6.12.1 | pyside-setup-everywhere-src-6.12.1.tar.xz | 0aa1cc6fccad1a3d326c01a793597d2c7cc9c81a9da2c2dd37e5d0bab04f2300 |

The archives are obtained from the official Qt download servers and are checked against the SHA-256 digests published by Qt. They correspond to the Qt/PySide6 6.12.1 runtime version pinned by this project and confirmed by the Windows runtime package audit.

The application uses the LGPLv3 licensing option for components where that option applies. Qt modules and third-party components can have different licenses; consult THIRD-PARTY-NOTICES.md and the license files distributed with the source archives.

These source archives are provided for the corresponding-source requirements associated with the Qt components in this release. They do not replace the user's rights under the applicable licenses, the notices shipped with the installer, or the separate requirement to verify that users can replace the dynamically linked Qt libraries with compatible modified versions.

Official source locations:
- https://download.qt.io/official_releases/qt/6.12/6.12.1/single/
- https://download.qt.io/official_releases/QtForPython/pyside6/PySide6-6.12.1-src/
"@
$Notice | Set-Content -LiteralPath (Join-Path $ReleaseDir "QT-CORRESPONDING-SOURCE.md") -Encoding utf8
Write-Host "Qt corresponding source archives and manifest are ready in $ReleaseDir"
