#!/bin/bash
# shot.sh <outdir> <style:seconds> ... : 1080 x 1920 stills through headless Edge, all at once, again if the page was not ready
cd "$(dirname "$0")"; mkdir -p "$1"; O=$(cygpath -m "$(realpath "$1")"); shift; U="file:///$(cygpath -m "$(realpath ..)")/battle_pixel_demo.html"
E="/c/Program Files (x86)/Microsoft/Edge/Application/msedge.exe"
one(){ for n in 1 2 3 4 5; do "$E" --headless=new --disable-gpu --hide-scrollbars --user-data-dir="$(cygpath -m "$(mktemp -d)")" --window-size=1080,1920 --force-device-scale-factor=1 --virtual-time-budget=6000 --screenshot="$O/$1_$2.png" "$U?view=$1&t=$2" >/dev/null 2>&1; [ "$(stat -c%s "$O/$1_$2.png")" -gt 30000 ] && return; done; echo "blank: $1_$2"; }
for s in "$@"; do one "${s%%:*}" "${s##*:}" & done; wait
