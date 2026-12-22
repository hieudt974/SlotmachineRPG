#!/bin/bash
# bash sheet.sh out.png module... : still + attack preview of several modules in one picture
S="C:/Users/trung/AppData/Local/Temp/claude/s/674082157327/scratchpad"; o=$1; shift; l=""
for m in "$@"; do python preview.py $m $S/_$m.png 5 still || exit 1; python preview.py $m $S/_${m}2.png 2 attack; l="$l _$m _${m}2"; done
python - $S/$o $l <<'P'
import sys
from PIL import Image
S=sys.argv[1].rsplit('/',1)[0]+'/'
a=[Image.open(S+n+'.png') for n in sys.argv[2:]]
o=Image.new('RGB',(max(i.width for i in a),sum(i.height for i in a)));y=0
for i in a:o.paste(i,(0,y));y+=i.height
o.save(sys.argv[1])
P
