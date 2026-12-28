#!/bin/bash
# Headless balance bot: compiles the game scripts and plays whole camps under Unity's bundled Mono (a few seconds).
# Usage: bash Tools/dev/bot.sh [runs] [skill=0.7] [focus=1] [levels=1,2,4,6,8,10,11 (default: Db.RecRank)] [star=0] [camps=123] [HeroArmorPow=0.5] [mult=1.2,1,... = monster HP and ATK per camp, on top of campaigns.csv] [tune=0.97,0.9,... = finds the mult for these win rates]
HERE="$(cd "$(dirname "$0")" && pwd -W 2>/dev/null || pwd)"
U="${UNITY_DATA:-C:/Program Files/Unity/Hub/Editor/6000.0.85f2/Editor/Data}"
B="$HERE/build"
out=$(bash "$HERE/compile.sh"); if [ -n "$out" ]; then echo "$out"; exit 1; fi
[ -f "$B/UnityEngine.CoreModule.dll" ] || cp "$U/Managed/UnityEngine/"*.dll "$HERE/../../SlotBattlerUnity/SlotBattler/Library/ScriptAssemblies/UnityEngine.UI.dll" "$B/"
"$U/NetCoreRuntime/dotnet.exe" "$U/DotNetSdkRoslyn/csc.dll" -nologo -nostdlib+ -target:exe "-out:$B/bot.exe" "-r:$U/UnityReferenceAssemblies/unity-4.8-api/mscorlib.dll" "-r:$U/UnityReferenceAssemblies/unity-4.8-api/System.dll" "-r:$U/UnityReferenceAssemblies/unity-4.8-api/Facades/netstandard.dll" "-r:$B/game.dll" "-r:$B/UnityEngine.CoreModule.dll" "$HERE/BotMain.cs" 2>&1 | head -5
cd "$B" && "$U/MonoBleedingEdge/bin/mono.exe" bot.exe "$@" 2>&1 | head -80
