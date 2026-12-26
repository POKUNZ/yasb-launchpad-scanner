# Reads jobs (JSON: src, out) from $env:ICON_JOBS and saves each file's icon as PNG.
Add-Type -AssemblyName System.Drawing
Add-Type -Namespace W -Name I -MemberDefinition @'
[DllImport("shell32.dll", CharSet=CharSet.Unicode)]
public static extern int SHDefExtractIconW(string file, int index, uint flags, out IntPtr large, IntPtr small, uint size);
'@
$shell = New-Object -ComObject WScript.Shell
foreach ($job in (Get-Content -Raw -Encoding UTF8 $env:ICON_JOBS | ConvertFrom-Json)) {
  try {
    $file = $job.src; $index = 0
    if ($file -like '*.lnk') {
      $l = $shell.CreateShortcut($file)
      $p = $l.IconLocation -split ',(?=-?\d+$)'
      if ($p[0]) { $file = $p[0]; $index = [int]$p[1] } elseif ($l.TargetPath) { $file = $l.TargetPath }
      $file = [Environment]::ExpandEnvironmentVariables($file)
    }
    $h = [IntPtr]::Zero
    [void][W.I]::SHDefExtractIconW($file, $index, 0, [ref]$h, [IntPtr]::Zero, 256)
    if ($h -ne [IntPtr]::Zero) { $icon = [System.Drawing.Icon]::FromHandle($h) }
    else { $icon = [System.Drawing.Icon]::ExtractAssociatedIcon($job.src) }
    $icon.ToBitmap().Save($job.out, [System.Drawing.Imaging.ImageFormat]::Png)
  } catch { Write-Host "no icon: $($job.src)" }
}
