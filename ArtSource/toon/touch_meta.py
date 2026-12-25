"""Makes Unity import the art again after a change of Assets/Editor/ArtImport.cs: writes a new stamp into the .meta of every picture in Art."""
import re, sys, time
from kit import ART
stamp = sys.argv[1] if len(sys.argv) > 1 else time.strftime("toon%Y%m%d%H%M"); n = 0
for m in ART.rglob("*.png.meta"):
    s = m.read_text(encoding="utf8"); t = re.sub(r"(?m)^  userData:.*$", f"  userData: {stamp}", s)
    if t != s: m.write_text(t, encoding="utf8", newline="\n"); n += 1
print(n, "metas stamped", stamp)
