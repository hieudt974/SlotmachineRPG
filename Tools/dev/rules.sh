#!/bin/bash
# Rule checks of the slot machine, absorb and evolution (RulesTest.cs) under Unity's bundled Mono.
# Usage: bash Tools/dev/rules.sh
HERE="$(cd "$(dirname "$0")" && pwd -W 2>/dev/null || pwd)"
U="${UNITY_DATA:-C:/Program Files/Unity/Hub/Editor/6000.0.85f2/Editor/Data}"
B="$HERE/build"
out=$(bash "$HERE/compile.sh"); if [ -n "$out" ]; then echo "$out"; exit 1; fi
[ -f "$B/UnityEngine.CoreModule.dll" ] || cp "$U/Managed/UnityEngine/"*.dll "$HERE/../../SlotBattlerUnity/SlotBattler/Library/ScriptAssemblies/UnityEngine.UI.dll" "$B/"
rm -f "$B/rules.exe"
"$U/NetCoreRuntime/dotnet.exe" "$U/DotNetSdkRoslyn/csc.dll" -nologo -nostdlib+ -target:exe "-out:$B/rules.exe" "-r:$U/UnityReferenceAssemblies/unity-4.8-api/mscorlib.dll" "-r:$U/UnityReferenceAssemblies/unity-4.8-api/System.dll" "-r:$U/UnityReferenceAssemblies/unity-4.8-api/System.Core.dll" "-r:$U/UnityReferenceAssemblies/unity-4.8-api/Facades/netstandard.dll" "-r:$B/game.dll" "-r:$B/UnityEngine.CoreModule.dll" "$HERE/RulesTest.cs" 2>&1 | head -5
cd "$B" && "$U/MonoBleedingEdge/bin/mono.exe" rules.exe "$@" 2>&1 | grep "^ok\|^FAIL\|Exception\|^  at "
