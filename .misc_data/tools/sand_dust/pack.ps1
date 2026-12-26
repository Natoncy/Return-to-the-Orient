# Packs gamedata.xml + rd3d.data of one island into its .a7m (in .misc_data and in the mod). Usage: pack.ps1 colony02_l_01 <temp folder>
param([string]$Island,[string]$Work)
$ErrorActionPreference='Stop'
$mod=(Get-Item -LiteralPath $PSScriptRoot).Parent.Parent.Parent.FullName
$src=Join-Path $mod ".misc_data\data\sessions\islands\pool\orient\$Island"
New-Item -ItemType Directory -Force $Work | Out-Null
Copy-Item -LiteralPath "$src\gamedata.xml","$src\rd3d.data" -Destination $Work -Force
$r='C:\tools\FileDBReader'
$p=Start-Process "$r\FileDBReader.exe" -ArgumentList "compress -f `"$Work\gamedata.xml`" -o data -c 2 -y -i `"$r\FileFormats\Island_Gamedata_V2.xml`"" -WorkingDirectory $Work -Wait -PassThru -WindowStyle Hidden
"compress exit $($p.ExitCode)"
$p=Start-Process 'C:\tools\RdaConsole.exe' -ArgumentList "pack -v 2 -f gamedata.data rd3d.data -o $Island.a7m -y -n" -WorkingDirectory $Work -Wait -PassThru -WindowStyle Hidden
"pack exit $($p.ExitCode)"
if($p.ExitCode -ne 0 -or -not (Test-Path "$Work\$Island.a7m")){ throw 'pack failed' }
for($k=1;;$k++){   # another program may have the island open for a moment
  try{
    Copy-Item "$Work\$Island.a7m","$Work\gamedata.data" -Destination $src -Force
    Copy-Item "$Work\$Island.a7m" -Destination "$mod\data\sessions\islands\pool\orient\$Island" -Force
    break
  }catch{ if($k -ge 6){ throw }; Start-Sleep 2 }
}
Get-ChildItem $Work | Select-Object Name,Length | Format-Table -AutoSize
