"""python parts_check.py KING.svg WORKDIR OUT.png   renders every top-level group alone (headless Chrome), lays them out and rebuilds the figure from them"""
import subprocess, sys, xml.etree.ElementTree as ET
from pathlib import Path
from PIL import Image, ImageChops, ImageDraw
CHROME = r"C:\Program Files\Google\Chrome\Application\chrome.exe"
ET.register_namespace("", "http://www.w3.org/2000/svg"); root = ET.parse(sys.argv[1]).getroot(); w, h = int(root.get("width")), int(root.get("height")); T = Path(sys.argv[2]).resolve(); T.mkdir(parents=True, exist_ok=True)
def shot(name, kids):
    r = ET.Element(root.tag, root.attrib); r.extend(kids); f = T / f"{name}.html"; o = T / f"{name}.png"
    f.write_text('<!doctype html><style>*{margin:0;background:transparent}svg{display:block}</style>' + ET.tostring(r, encoding="unicode"), encoding="utf-8")
    subprocess.run([CHROME, "--headless=new", "--disable-gpu", "--hide-scrollbars", "--force-device-scale-factor=1", "--default-background-color=00000000", f"--user-data-dir={T / 'prof'}", f"--window-size={w},{h}", f"--screenshot={o}", f.as_uri()], check=True, capture_output=True, timeout=110)
    return Image.open(o).convert("RGBA")
kids = list(root); whole = shot("whole", kids); back = Image.new("RGBA", (w, h)); S = Image.new("RGB", (4 * 500, (len(kids) + 4) // 4 * 430), "#4a72b0"); d = ImageDraw.Draw(S)
for i, k in enumerate(kids + [None]):
    im = back if k is None else shot(k.get("id"), [k]); n = "REBUILT" if k is None else k.get("id")
    if k is not None: back.alpha_composite(im)
    x, y = i % 4 * 500, i // 4 * 430; t = im.resize((500, round(500 * h / w))); S.paste(t, (x, y), t); d.text((x + 10, y + 10), n, fill="white")
    if k is not None:
        px, py = map(float, k.get("data-pivot").split()); a, b = x + px * 500 / w, y + py * 500 / w; d.ellipse((a - 5, b - 5, a + 5, b + 5), fill="#ff2ad0")
S.save(sys.argv[3]); print("groups", [k.get("id") for k in kids]); print("largest difference rebuilt/whole per channel", [m for _, m in ImageChops.difference(whole, back).getextrema()])
print("size", whole.size, "corner alpha", whole.getpixel((0, 0))[3], "alpha range", whole.getchannel("A").getextrema(), "bbox", whole.getbbox())
