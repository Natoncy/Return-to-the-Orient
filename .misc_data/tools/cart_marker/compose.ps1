# Contact sheets with captions from out/report.json -> out/sheets/<group>_NN.png
# usage: powershell -File compose.ps1 [-Status move,stuck,none] [-Cols 2] [-Name review] [-Party own|third|all]
# -Party: own = this mod's buildings, third = third-party shared submods
param([string[]]$Status = @('move'), [int]$Cols = 2, [string]$Name = 'move', [int]$CellW = 880, [int]$ImgH = 400, [int]$Rows = 4, [string[]]$Ids = @(), [string]$Party = 'own')
Add-Type -AssemblyName System.Drawing
$Status = @($Status | ForEach-Object { $_ -split ',' }); $Ids = @($Ids | ForEach-Object { $_ -split ',' } | Where-Object { $_ })
$here = Split-Path -Parent $MyInvocation.MyCommand.Path
$out = Join-Path $here 'out'; $sheets = Join-Path $out 'sheets'
[System.IO.Directory]::CreateDirectory($sheets) | Out-Null
$data = Get-Content -Raw -LiteralPath (Join-Path $out 'report.json') | ConvertFrom-Json
$sel = @($data | Where-Object { (($Ids.Count -eq 0 -and $Status -contains $_.status) -or ($Ids -contains $_.id)) -and ($Party -eq 'all' -or ($Party -eq 'third') -eq [bool]$_.thirdParty) })
$head = 28; $legend = 'red box = cart at the current marker   green box = suggested marker   red fill = cart runs into the model or a prop   dashed = footprint   grid = tiles   +x right, +z up'
$capH = 62; $cellH = $ImgH + $capH + 10; $per = $Cols * $Rows
$f1 = New-Object System.Drawing.Font('Segoe UI', 13, [System.Drawing.FontStyle]::Bold, [System.Drawing.GraphicsUnit]::Pixel)
$f2 = New-Object System.Drawing.Font('Consolas', 12, [System.Drawing.FontStyle]::Regular, [System.Drawing.GraphicsUnit]::Pixel)
$fmt = { param($m) if ($m) { '({0}, {1})' -f $m.p[0], $m.p[1] } else { '-' } }
$pct = { param($v) '{0:0}%' -f ($v * 100) }
for ($s = 0; $s * $per -lt $sel.Count; $s++) {
  $chunk = @($sel | Select-Object -Skip ($s * $per) -First $per)
  $nr = [math]::Ceiling($chunk.Count / $Cols)
  $bmp = New-Object System.Drawing.Bitmap(($Cols * $CellW), ($nr * $cellH + $head))
  $g = [System.Drawing.Graphics]::FromImage($bmp)
  $g.Clear([System.Drawing.Color]::FromArgb(32, 32, 36))
  $g.InterpolationMode = 'HighQualityBicubic'; $g.TextRenderingHint = 'ClearTypeGridFit'
  $g.DrawString($legend, $f2, [System.Drawing.Brushes]::Gainsboro, 6, 7)
  for ($i = 0; $i -lt $chunk.Count; $i++) {
    $r = $chunk[$i]; $x = ($i % $Cols) * $CellW; $y = [math]::Floor($i / $Cols) * $cellH + $head
    $col = switch ($r.status) { 'ok' { [System.Drawing.Brushes]::LightGreen } 'move' { [System.Drawing.Brushes]::Orange } default { [System.Drawing.Brushes]::Salmon } }
    $nm = ($r.names -join ' / '); if ($nm.Length -gt 62) { $nm = $nm.Substring(0, 60) + '...' }
    $g.DrawString(('{0}   [{1}]' -f $nm, $r.id), $f1, [System.Drawing.Brushes]::White, ($x + 6), ($y + 4))
    $l2 = if ($r.cur) { 'now {0}  clip {1}  kerb {2}  roof {3}' -f (& $fmt $r.cur), (& $pct $r.cur.clip), (& $pct $r.cur.low), (& $pct $r.cur.cover) } else { 'no transporter_spawn' }
    $g.DrawString(('{0}: {1}' -f $r.status.ToUpper(), $l2), $f2, $col, ($x + 6), ($y + 24))
    if ($r.sug) { $g.DrawString(('suggest {0}  clip {1}  kerb {2}  roof {3}' -f (& $fmt $r.sug), (& $pct $r.sug.clip), (& $pct $r.sug.low), (& $pct $r.sug.cover)), $f2, [System.Drawing.Brushes]::LightGreen, ($x + 6), ($y + 41)) }
    elseif ($r.why) { $g.DrawString($r.why, $f2, [System.Drawing.Brushes]::Silver, ($x + 6), ($y + 41)) }
    $img = [System.Drawing.Image]::FromFile((Join-Path $out $r.png))
    $k = [math]::Min(($CellW - 12) / $img.Width, $ImgH / $img.Height); if ($k -gt 1) { $k = 1 }
    $g.DrawImage($img, [int]($x + 6), [int]($y + $capH), [int]($img.Width * $k), [int]($img.Height * $k))
    $img.Dispose()
  }
  $g.Dispose()
  $file = Join-Path $sheets ('{0}_{1:00}.png' -f $Name, ($s + 1))
  $bmp.Save($file, [System.Drawing.Imaging.ImageFormat]::Png); $bmp.Dispose()
  Write-Output $file
}
