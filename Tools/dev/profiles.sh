#!/bin/bash
# Win rate per camp (1-7) for three kinds of players, about 10 s: bash Tools/dev/profiles.sh [runs=200] [levels=1,2,..] [Balance fields]
HERE="$(cd "$(dirname "$0")" && pwd -W 2>/dev/null || pwd)"
M="${UNITY_DATA:-C:/Program Files/Unity/Hub/Editor/6000.0.85f2/Editor/Data}/MonoBleedingEdge/bin/mono.exe"
R=${1:-200}; shift
bash "$HERE/bot.sh" 1 camps=1 > "$HERE/build/p_check.txt" || { cat "$HERE/build/p_check.txt"; exit 1; }
cd "$HERE/build" || exit 1
for p in "new 0.3 0.3" "average 0.5 0.6" "good 0.8 1"; do
  read -r n sk fo <<< "$p"
  for c in 1 2 3 4 5 6 7; do "$M" bot.exe "$R" skill=$sk focus=$fo camps=$c "$@" > "p_$n$c.txt" & done; wait
  echo "$n: $(cat p_$n?.txt | grep ^camp | sed 's/.*win *\([0-9]*%\).*/\1/' | tr '\n' ' ')"
done
