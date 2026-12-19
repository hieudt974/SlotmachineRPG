"""QA view: every frame of the given game keys (read back from the final sheets + vfx.json), x2 on a dark background.
usage: python strips.py out.png key [key ...]"""
import json, os, sys
from PIL import Image, ImageDraw
HERE = os.path.dirname(os.path.abspath(__file__))
ART = os.path.join(os.path.dirname(os.path.dirname(HERE)), "SlotBattlerUnity", "SlotBattler", "Assets", "Resources", "Art")
items = {i["key"]: i for i in json.load(open(os.path.join(ART, "vfx.json"), encoding="utf-8"))["items"]}
out, keys = sys.argv[1], sys.argv[2:]
Z, MAXW = 2, 2400
rows = []
for k in keys:
    it = items[k]
    sheet = Image.open(os.path.join(ART, "Vfx", it["file"] + ".png")).convert("RGBA")
    fw, fh = it["fw"], it["fh"]
    per = max(1, MAXW // (fw * Z + 2))
    n = it["frames"]
    nr = (n + per - 1) // per
    row = Image.new("RGBA", (min(n, per) * (fw * Z + 2), nr * (fh * Z + 2) + 12), (24, 20, 37, 255))
    d = ImageDraw.Draw(row)
    d.text((2, 0), "%s %dx%d %df @%d %s" % (k, fw, fh, n, it["fps"], "loop" if it["loop"] else "once"), fill=(255, 230, 120, 255))
    for i in range(n):
        c = sheet.crop(((i % it["cols"]) * fw, (i // it["cols"]) * fh, (i % it["cols"]) * fw + fw, (i // it["cols"]) * fh + fh)).resize((fw * Z, fh * Z), Image.NEAREST)
        x, y = (i % per) * (fw * Z + 2), 12 + (i // per) * (fh * Z + 2)
        # a mid-grey checker under every other frame shows how it reads on a lighter ground
        if (i % 2) == 1:
            d.rectangle([x, y, x + fw * Z - 1, y + fh * Z - 1], fill=(92, 110, 84, 255))
        row.alpha_composite(c, (x, y))
    rows.append(row)
W = max(r.width for r in rows); H = sum(r.height + 4 for r in rows)
page = Image.new("RGBA", (W, H), (10, 10, 16, 255))
y = 0
for r in rows:
    page.alpha_composite(r, (0, y)); y += r.height + 4
page.convert("RGB").save(out)
print(out, page.size)
