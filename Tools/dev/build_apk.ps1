# Android test build. Mirrors the Unity project (works while the editor has the real project open), then runs
# Assets/Editor/BuildAndroid.cs in batch mode. The SDK / NDK / JDK come from the 6000.0.63f1 Hub install (same NDK r27c).
# Usage: powershell -ExecutionPolicy Bypass -File Tools\dev\build_apk.ps1   -> Builds\SlotBattler.apk at the repo root
param([string]$Unity = "C:\Program Files\Unity\Hub\Editor\6000.0.85f2-x86_64\Editor\Unity.exe",
      [string]$Name = "SlotBattler.apk",      # file name in Builds
      [string]$Tools = "C:\Program Files\Unity\Hub\Editor\6000.0.63f1\Editor\Data\PlaybackEngines\AndroidPlayer")
$here = Split-Path -Parent $MyInvocation.MyCommand.Path
$root = Resolve-Path (Join-Path $here "..\..")
$src = Join-Path $root "SlotBattlerUnity\SlotBattler"
$dst = Join-Path $here "mirror\SlotBattler"
New-Item -ItemType Directory -Force $dst | Out-Null
foreach ($d in 'Assets','Packages','ProjectSettings') { robocopy "$src\$d" "$dst\$d" /MIR /NFL /NDL /NJH /NJS /NP | Out-Null }
$env:SB_APK_OUT = Join-Path $root (Join-Path "Builds" $Name)
$env:SB_ANDROID_SDK = "$Tools\SDK"; $env:SB_ANDROID_NDK = "$Tools\NDK"; $env:SB_ANDROID_JDK = "$Tools\OpenJDK"
$log = Join-Path $here "unity_apk.log"
$p = Start-Process -FilePath $Unity -ArgumentList @('-batchmode','-buildTarget','Android','-projectPath',"`"$dst`"",'-executeMethod','SB.EditorTools.BuildAndroid.Run','-logFile',"`"$log`"") -PassThru -Wait
"exit code: $($p.ExitCode)"
Select-String -Path $log -Pattern 'BuildAndroid:|error CS|Error building|BuildFailedException' | Select-Object -Last 20 | ForEach-Object { $_.Line }
exit $p.ExitCode
