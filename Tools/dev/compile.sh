#!/bin/bash
# Fast compile check of Assets/Scripts (+ Assets/Editor with "editor") using Unity's bundled Roslyn. No editor needed.
# Usage: bash Tools/dev/compile.sh [editor]        (prints nothing when the code compiles)
HERE="$(cd "$(dirname "$0")" && pwd -W 2>/dev/null || pwd)"
U="${UNITY_DATA:-C:/Program Files/Unity/Hub/Editor/6000.0.85f2/Editor/Data}"
P="$HERE/../../SlotBattlerUnity/SlotBattler"
OUT="$HERE/build"; mkdir -p "$OUT"
RSP="$OUT/game.rsp"
{
  echo "-target:library"; echo "-nologo"; echo "-nostdlib+"; echo "-langversion:9.0"; echo "-nowarn:CS0649,CS0414,CS0169,CS0618"
  echo "-define:UNITY_6000_0_OR_NEWER;UNITY_EDITOR"
  echo "-out:\"$OUT/game.dll\""
  for f in "$U/UnityReferenceAssemblies/unity-4.8-api/Facades/"netstandard.dll "$U/UnityReferenceAssemblies/unity-4.8-api/"mscorlib.dll "$U/UnityReferenceAssemblies/unity-4.8-api/"System.dll "$U/UnityReferenceAssemblies/unity-4.8-api/"System.Core.dll; do echo "-r:\"$f\""; done
  for f in "$U/Managed/UnityEngine/"*.dll; do echo "-r:\"$f\""; done
  echo "-r:\"$P/Library/ScriptAssemblies/UnityEngine.UI.dll\""
  if [ "$1" == "editor" ]; then find "$P/Assets/Editor" -name "*.cs" | while read f; do echo "\"$f\""; done; fi
  find "$P/Assets/Scripts" -name "*.cs" | while read f; do echo "\"$f\""; done
} > "$RSP"
"$U/NetCoreRuntime/dotnet.exe" "$U/DotNetSdkRoslyn/csc.dll" "@$RSP" 2>&1 | sed -e 's#.*Assets[\\/]##' | grep -E "error|warning CS(0162|0219|0168)" | sort -u | cut -c1-230 | head -80
