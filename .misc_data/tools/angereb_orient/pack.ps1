# Compress a patched gamedata.xml, pack it with the vanilla rd3d.data into the island .a7m and install it.
#   powershell -File pack.ps1 -Work <folder with gamedata.xml + rd3d.data> [-ModRoot <mod root>]
# Installs to .misc_data/data/sessions/islands/pool/orient/colony02_storyisland_02 (sources) and
# data/sessions/islands/pool/orient/colony02_storyisland_02 (.a7m, .a7me, .a7minfo, _gamedata from vanilla).
# RdaConsole crashes when its output is captured, so it runs hidden in its own console; its working folder must
# not be the mod folder ("[Addon]" is a wildcard), hence the scratch -Work folder.
param(
    [Parameter(Mandatory = $true)][string]$Work,
    [Parameter(Mandatory = $true)][string]$ModRoot,
    [string]$Vanilla = 'D:\anno_data\1800\data\dlc06\sessions\islands\pool\colony02_storyisland_02'
)
$name = 'colony02_storyisland_02'
& 'C:\tools\FileDBReader\FileDBReader.exe' compress -f "$Work\gamedata.xml" -o data -c 2 -i 'C:\tools\FileDBReader\FileFormats\Island_Gamedata_V2.xml' -y | Select-Object -Last 1
$proc = Start-Process -FilePath 'C:\tools\RdaConsole.exe' -ArgumentList @('pack', '-v', '2', '-f', "`"$Work\gamedata.data`"", "`"$Work\rd3d.data`"", '-o', "`"$Work\$name.a7m`"", '-y', '-n') -Wait -PassThru -WindowStyle Hidden
if ($proc.ExitCode -ne 0) { throw "RdaConsole pack failed ($($proc.ExitCode))" }
$src = Join-Path $ModRoot ".misc_data\data\sessions\islands\pool\orient\$name"
$dst = Join-Path $ModRoot "data\sessions\islands\pool\orient\$name"
New-Item -ItemType Directory -Force -Path $src | Out-Null
New-Item -ItemType Directory -Force -Path $dst | Out-Null
foreach ($f in 'gamedata.xml', 'gamedata.data', 'rd3d.data', "$name.a7m") { Copy-Item -LiteralPath "$Work\$f" -Destination (Join-Path $src $f) -Force }
if (Test-Path -LiteralPath "$Work\rd3d.xml") { Copy-Item -LiteralPath "$Work\rd3d.xml" -Destination (Join-Path $src 'rd3d.xml') -Force }
foreach ($e in '.a7me', '.a7minfo') {
    Copy-Item -LiteralPath "$Vanilla\$name$e" -Destination (Join-Path $src "$name$e") -Force
    Copy-Item -LiteralPath "$Vanilla\$name$e" -Destination (Join-Path $dst "$name$e") -Force
}
Copy-Item -LiteralPath "$Work\$name.a7m" -Destination (Join-Path $dst "$name.a7m") -Force
if (-not (Test-Path -LiteralPath (Join-Path $dst '_gamedata'))) { Copy-Item -LiteralPath "$Vanilla\_gamedata" -Destination (Join-Path $dst '_gamedata') -Recurse -Force }
"installed $name.a7m ({0:N0} bytes)" -f (Get-Item -LiteralPath (Join-Path $dst "$name.a7m")).Length
