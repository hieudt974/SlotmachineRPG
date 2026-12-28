#!/bin/bash
# New accounts that play camp 1 to 7 in order: a lost run pays its rewards, the heroes are ranked up and starred up, and they try again (about 5 s).
# Shows tries per camp, the rank they arrive and win at, and the waves reached by try, for a new, an average and a good player.
# Usage: bash Tools/dev/journey.sh [accounts=60] [upgrade=0 = never upgrades a hero] [stars=0 = ranks only] [Balance fields, mult=...]
HERE="$(cd "$(dirname "$0")" && pwd -W 2>/dev/null || pwd)"
M="${UNITY_DATA:-C:/Program Files/Unity/Hub/Editor/6000.0.85f2/Editor/Data}/MonoBleedingEdge/bin/mono.exe"
R=${1:-60}; shift
bash "$HERE/bot.sh" 1 camps=1 > "$HERE/build/p_check.txt" || { cat "$HERE/build/p_check.txt"; exit 1; }
cd "$HERE/build" || exit 1
for p in "new 0.3 0.3" "average 0.5 0.6" "good 0.8 1"; do
  read -r n sk fo <<< "$p"
  "$M" bot.exe "$R" journey=1 skill=$sk focus=$fo "$@" > "j_$n.txt" 2>/dev/null &
done; wait
for n in new average good; do echo "== $n player"; cat "j_$n.txt"; done
