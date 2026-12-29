# Compress a patched gamedata.xml and rd3d.xml, mirror the island (mirror_island.py), pack it into the .a7m and install it.
#   powershell -File pack.ps1 -Work <folder with gamedata.xml + rd3d.xml> -ModRoot <mod root> -Interpreter <copy of island_gamedata_2021.xml>
# Installs to .misc_data/data/sessions/islands/pool/orient/colony02_storyisland_01 (sources) and
# data/sessions/islands/pool/orient/colony02_storyisland_01 (.a7m, .a7me, .a7minfo, _gamedata).
# -Work gets mir\ (the mirrored files). -Reuse keeps the mirrored terrain of the last run when only objects changed.
# out/symmetry.json comes from build_all.sh; run that first.
# RdaConsole crashes when its output is captured, so it runs hidden in its own console; its working folder must
# not be the mod folder ("[Addon]" is a wildcard), hence the scratch -Work folder.
param(
    [Parameter(Mandatory = $true)][string]$Work,
    [Parameter(Mandatory = $true)][string]$ModRoot,
    [Parameter(Mandatory = $true)][string]$Interpreter,   # island_gamedata_2021.xml of this folder, copied to a path without brackets
    [Parameter(Mandatory = $true)][string]$GuidMap,       # map_all.json of build_all.sh
    [switch]$Reuse,
    [string]$Vanilla = 'D:\anno_data\1800\data\dlc06\sessions\islands\pool\colony02_storyisland_01'
)
$name = 'colony02_storyisland_01'
& 'C:\tools\FileDBReader\FileDBReader.exe' compress -f "$Work\gamedata.xml" -o data -c 2 -i $Interpreter -y | Select-Object -Last 1
& 'C:\tools\FileDBReader\FileDBReader.exe' compress -f "$Work\rd3d.xml" -o data -c 2 -i 'C:\tools\FileDBReader\FileFormats\Island_RD3D.xml' -y | Select-Object -Last 1
$tool = Join-Path $ModRoot '.misc_data\tools\kidusi_orient'
$mir = "$Work\mir"
$pyArgs = @("$tool\mirror_island.py", $Work, $Vanilla, $mir, "$tool\out\symmetry.json", $GuidMap)
if ($Reuse) { $pyArgs += '--reuse' }
& python $pyArgs
if ($LASTEXITCODE -ne 0) { throw 'mirror_island.py failed' }
$Unmirrored = $Work
$Work = $mir
# readable copies of the mirrored documents
& 'C:\tools\FileDBReader\FileDBReader.exe' decompress -f "$Work\gamedata.data" -i $Interpreter -y | Select-Object -Last 1
& 'C:\tools\FileDBReader\FileDBReader.exe' decompress -f "$Work\rd3d.data" -i 'C:\tools\FileDBReader\FileFormats\Island_RD3D.xml' -y | Select-Object -Last 1
$proc = Start-Process -FilePath 'C:\tools\RdaConsole.exe' -ArgumentList @('pack', '-v', '2', '-f', "`"$Work\gamedata.data`"", "`"$Work\rd3d.data`"", '-o', "`"$Work\$name.a7m`"", '-y', '-n') -Wait -PassThru -WindowStyle Hidden
if ($proc.ExitCode -ne 0) { throw "RdaConsole pack failed ($($proc.ExitCode))" }
$src = Join-Path $ModRoot ".misc_data\data\sessions\islands\pool\orient\$name"
$dst = Join-Path $ModRoot "data\sessions\islands\pool\orient\$name"
New-Item -ItemType Directory -Force -Path $src | Out-Null
New-Item -ItemType Directory -Force -Path $dst | Out-Null
foreach ($f in 'gamedata.xml', 'gamedata.data', 'rd3d.data', "$name.a7m") { Copy-Item -LiteralPath "$Work\$f" -Destination (Join-Path $src $f) -Force }
if (Test-Path -LiteralPath "$Work\rd3d.xml") { Copy-Item -LiteralPath "$Work\rd3d.xml" -Destination (Join-Path $src 'rd3d.xml') -Force }
Copy-Item -LiteralPath "$Vanilla\$name.a7me" -Destination $src -Force
Copy-Item -LiteralPath "$Vanilla\$name.a7me" -Destination $dst -Force
Copy-Item -LiteralPath "$Work\$name.a7minfo" -Destination $src -Force
Copy-Item -LiteralPath "$Work\$name.a7minfo" -Destination $dst -Force
Copy-Item -LiteralPath "$Work\$name.a7m" -Destination (Join-Path $dst "$name.a7m") -Force
# page files are renamed by the mirror: replace the folder as a whole
$gd = Join-Path $dst '_gamedata'
if (-not $Reuse) {   # with -Reuse the terrain files are the installed ones already
if (Test-Path -LiteralPath $gd) { Remove-Item -LiteralPath $gd -Recurse -Force -Confirm:$false }
Copy-Item -LiteralPath "$Work\_gamedata" -Destination $gd -Recurse -Force
}
"installed $name.a7m ({0:N0} bytes)" -f (Get-Item -LiteralPath (Join-Path $dst "$name.a7m")).Length
