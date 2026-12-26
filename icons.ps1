# Reads jobs (JSON: src, out) from $env:ICON_JOBS and saves each file's icon as PNG.
Add-Type -AssemblyName System.Drawing
Add-Type -TypeDefinition @"
using System;
using System.Runtime.InteropServices;
public static class WinIcon {
  [DllImport("shell32.dll", CharSet = CharSet.Unicode)]
  public static extern int SHDefExtractIconW(string pszIconFile, int iIndex, uint uFlags, out IntPtr phiconLarge, IntPtr phiconSmall, uint nIconSize);
  [DllImport("user32.dll", CharSet = CharSet.Unicode)]
  public static extern uint PrivateExtractIconsW(string szFileName, int nIconIndex, int cxIcon, int cyIcon, IntPtr[] phicon, uint[] piconid, uint nIcons, uint flags);
  [DllImport("user32.dll")]
  public static extern bool DestroyIcon(IntPtr hIcon);
}
"@
$shell = New-Object -ComObject WScript.Shell
function Save-Icon([IntPtr]$h, [string]$out) {
  $icon = [System.Drawing.Icon]::FromHandle($h)
  $copy = $icon.Clone()
  $bmp = $copy.ToBitmap()
  $bmp.Save($out, [System.Drawing.Imaging.ImageFormat]::Png)
  $w = $bmp.Width
  $bmp.Dispose(); $copy.Dispose(); [void][WinIcon]::DestroyIcon($h)
  return $w
}
function Try-Extract([string]$file, [int]$index, [string]$out) {
  # Prefer a real 256px icon via PrivateExtractIconsW.
  $icons = New-Object IntPtr[] 1
  $ids = New-Object uint32[] 1
  $n = [WinIcon]::PrivateExtractIconsW($file, $index, 256, 256, $icons, $ids, 1, 0)
  if ($n -gt 0 -and $icons[0] -ne [IntPtr]::Zero) { return (Save-Icon $icons[0] $out) }
  $h = [IntPtr]::Zero
  [void][WinIcon]::SHDefExtractIconW($file, $index, 0, [ref]$h, [IntPtr]::Zero, 256)
  if ($h -ne [IntPtr]::Zero) { return (Save-Icon $h $out) }
  return 0
}
foreach ($job in (Get-Content -Raw -Encoding UTF8 $env:ICON_JOBS | ConvertFrom-Json)) {
  try {
    $file = $job.src; $index = 0
    if ($file -like '*.lnk') {
      $l = $shell.CreateShortcut($file)
      $p = $l.IconLocation -split ',(?=-?\d+$)'
      if ($p[0]) { $file = $p[0]; $index = [int]$p[1] }
      elseif ($l.TargetPath) { $file = $l.TargetPath }
      $file = [Environment]::ExpandEnvironmentVariables($file)
    }
    $best = 0
    $best = [Math]::Max($best, (Try-Extract $file $index $job.out))
    # If small or missing, try common fallbacks (index 0, original src).
    if ($best -lt 64) {
      if ($index -ne 0) { $best = [Math]::Max($best, (Try-Extract $file 0 $job.out)) }
      $best = [Math]::Max($best, (Try-Extract $job.src 0 $job.out))
    }
    if ($best -eq 0) {
      $icon = [System.Drawing.Icon]::ExtractAssociatedIcon($job.src)
      $bmp = $icon.ToBitmap()
      $bmp.Save($job.out, [System.Drawing.Imaging.ImageFormat]::Png)
      $bmp.Dispose(); $icon.Dispose()
    }
  } catch { Write-Host "no icon: $($job.src) $($_.Exception.Message)" }
}
