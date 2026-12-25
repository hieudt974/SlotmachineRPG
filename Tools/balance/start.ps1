# Balance dashboard: compiles the game scripts with the page's server and runs it under Unity's bundled Mono. Unity does not have to be open.
# Usage: double-click start.cmd, or: powershell -File Tools\balance\start.ps1 [-NoOpen] [-Port 8790] [-Config other\folder]
param([switch]$NoOpen, [int]$Port = 8790, [string]$Config = "")
$here = Split-Path -Parent $MyInvocation.MyCommand.Path
$root = (Resolve-Path "$here\..\..").Path
$proj = "$root\SlotBattlerUnity\SlotBattler"
$out = "$here\build"
$url = "http://localhost:$Port/"
try { if ((Invoke-WebRequest "${url}api/ping" -UseBasicParsing -TimeoutSec 2).Content -match 'slotbattler-balance') { "Already running: $url"; if (-not $NoOpen) { Start-Process $url }; exit 0 } } catch {}
$ver = ((Get-Content "$proj\ProjectSettings\ProjectVersion.txt" -TotalCount 1) -split ':')[1].Trim()
$U = if ($env:UNITY_DATA) { $env:UNITY_DATA } else { "C:\Program Files\Unity\Hub\Editor\$ver\Editor\Data" }
if (-not (Test-Path "$U\MonoBleedingEdge\bin\mono.exe")) { "Unity $ver not found at $U. Set UNITY_DATA to its Editor\Data folder."; exit 1 }
New-Item -ItemType Directory -Force $out | Out-Null
$api = "$U\UnityReferenceAssemblies\unity-4.8-api"
$env:MONO_PATH = "$U\Managed\UnityEngine"

function Invoke-Csc([string]$name, [string[]]$lines) {
    $rsp = "$out\$name.rsp"
    [IO.File]::WriteAllLines($rsp, [string[]](@('-nologo', '-nostdlib+', '-langversion:9.0', '-optimize+', '-nowarn:CS0649,CS0414,CS0169,CS0618') + $lines))
    $log = & "$U\NetCoreRuntime\dotnet.exe" "$U\DotNetSdkRoslyn\csc.dll" "@$rsp"
    if ($LASTEXITCODE -ne 0) { $log | Select-String ': error' | Select-Object -First 20 | ForEach-Object { Write-Host $_ -ForegroundColor Red }; return $false }
    return $true
}

$open = -not $NoOpen
do {
    Write-Host "Compiling..."
    $refs = @("$api\Facades\netstandard.dll", "$api\mscorlib.dll", "$api\System.dll", "$api\System.Core.dll") | ForEach-Object { "-r:`"$_`"" }
    $unity = Get-ChildItem "$U\Managed\UnityEngine\*.dll" | ForEach-Object { "-r:`"$($_.FullName)`"" }
    $src = Get-ChildItem "$proj\Assets\Scripts" -Recurse -Filter *.cs | ForEach-Object { "`"$($_.FullName)`"" }
    $ok = Invoke-Csc 'game' (@('-target:library', '-define:UNITY_6000_0_OR_NEWER;UNITY_EDITOR', "-out:`"$out\game.dll`"", "-r:`"$proj\Library\ScriptAssemblies\UnityEngine.UI.dll`"") + $refs + $unity + $src)
    if ($ok) { $ok = Invoke-Csc 'server' (@('-target:exe', "-out:`"$out\server.exe`"", "-r:`"$out\game.dll`"", "-r:`"$U\Managed\UnityEngine\UnityEngine.CoreModule.dll`"") + $refs + "`"$here\Server.cs`"") }
    if (-not $ok) {
        if (-not (Test-Path "$out\server.exe")) { "The game scripts do not compile, see the errors above."; exit 1 }
        Write-Host "The game scripts do not compile: running the last build." -ForegroundColor Yellow
    }
    $a = @($root, "$Port"); if ($Config) { $a += (Resolve-Path $Config).Path }; if ($open) { $a += 'open' }
    & "$U\MonoBleedingEdge\bin\mono.exe" "$out\server.exe" @a
    $open = $false      # after a restart the page is already there
} while ($LASTEXITCODE -eq 42)
exit $LASTEXITCODE
