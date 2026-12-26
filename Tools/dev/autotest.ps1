# Automated play-through with screenshots. Mirrors the Unity project (so it also works while the editor has the
# real project open), runs it in batch mode and lets Assets/Scripts/Dev/AutoPlay.cs play with the real buttons.
# Usage: (-From 2 skips the tutorial and starts at camp 2, -Quick jumps to the elite and boss waves)
#        powershell -File Tools\dev\autotest.ps1 -Camps 2      -> screenshots + autoplay.log in Tools\dev\shots
#        powershell -File Tools\dev\autotest.ps1 -Scene SlotTest -Out shots_slot  -> every kind of spin in the slot test scene
#        powershell -File Tools\dev\autotest.ps1 -Scene SlotTest -Cases all  -> every case and control of the slot card test (about 90 s)
#                                                 -Cases "Twin Cherries": only the cases with this in their title, picture by picture
#        powershell -File Tools\dev\autotest.ps1 -Scene CutInTest -Out shots_cutinlab  -> four moments of every evolution cut-in and the controls of its test screen (1 min)
#        powershell -File Tools\dev\autotest.ps1 -Scene BattleTest  -> scripted check of every hero / enemy in the battle test scene
param([int]$Camps = 2, [int]$From = 1, [switch]$Wide, [switch]$Quick, [string]$Scene = "", [string]$Cases = "", [string]$Out = "shots", [string]$Unity = "C:\Program Files\Unity\Hub\Editor\6000.0.85f2\Editor\Unity.exe")
$here = Split-Path -Parent $MyInvocation.MyCommand.Path
$src = Join-Path $here "..\..\SlotBattlerUnity\SlotBattler"
$dst = Join-Path $here "mirror\SlotBattler"
New-Item -ItemType Directory -Force $dst | Out-Null
foreach ($d in 'Assets','Packages','ProjectSettings') { robocopy "$src\$d" "$dst\$d" /MIR /NFL /NDL /NJH /NJS /NP | Out-Null }
$shots = Join-Path $here $Out
if (Test-Path $shots) { Remove-Item -Recurse -Force $shots }
$env:SB_AUTOPLAY = $shots; $env:SB_AUTOPLAY_CAMPS = "$Camps"; $env:SB_AUTOPLAY_FROM = "$From"; $env:SB_AUTOPLAY_WIDE = $(if ($Wide) { "1" } else { "0" }); $env:SB_AUTOPLAY_SCENE = $Scene; $env:SB_AUTOPLAY_CASES = $Cases; $env:SB_AUTOPLAY_QUICK = $(if ($Quick) { "1" } else { "0" })
$p = Start-Process -FilePath $Unity -ArgumentList @('-batchmode','-projectPath',"`"$dst`"",'-executeMethod','SB.EditorTools.AutoTest.Run','-logFile',"`"$here\unity_auto.log`"") -PassThru -Wait
"exit code: $($p.ExitCode)"
if (Test-Path "$shots\autoplay.log") { Get-Content "$shots\autoplay.log" -Tail 40 } else { "no autoplay log"; Get-Content "$here\unity_auto.log" -Tail 40 }
exit $p.ExitCode
