#!/bin/bash
# shot.sh <outdir> <view:t> ... : 1080 x 1920 stills through headless Edge, all at once
cd "$(dirname "$0")"; O=$1; shift; mkdir -p "$O"; O=$(cygpath -m "$(realpath "$O")"); U="file:///$(cygpath -m "$(realpath ..)")/battle_styles_demo.html"
E="/c/Program Files (x86)/Microsoft/Edge/Application/msedge.exe"
for s in "$@"; do v=${s%%:*}; t=${s##*:}; P=$(mktemp -d); "$E" --headless=new --disable-gpu --hide-scrollbars --user-data-dir="$(cygpath -m "$P")" --window-size=1080,1920 --force-device-scale-factor=1 --virtual-time-budget=2500 --screenshot="$O/${v}_$t.png" "$U?view=$v&t=$t" >/dev/null 2>&1 & done; wait; ls "$O"
