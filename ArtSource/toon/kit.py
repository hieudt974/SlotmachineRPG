"""Drawing kit of the toon style: flat colour, one shade crescent, thick tinted outline. Everything is SVG text.

render(cells) turns many small drawings into PIL images in a few headless Chrome runs (cells share big pages).
"""
import colorsys, math, os, pathlib, random, shutil, subprocess, time, zlib
from concurrent.futures import ThreadPoolExecutor
from PIL import Image

HERE = pathlib.Path(__file__).resolve().parent
ROOT = HERE.parent.parent
ART = ROOT / "SlotBattlerUnity/SlotBattler/Assets/Resources/Art"
TMP = HERE / "_tmp"
CHROME = r"C:\Program Files\Google\Chrome\Application\chrome.exe"
K = 3                      # texels per logical pixel, the same number as Art.K in the game

INK = "#1b1420"
STEEL, STEEL_D, STEEL_L, STEEL_S = "#c3d2e4", "#38445e", "#e4edf7", "#9fb3cd"
GOLD, GOLD_D, GOLD_L = "#ffc23d", "#6b3a10", "#ffe173"
WOOD, WOOD_D = "#a3633a", "#4a2415"
SKIN, SKIN2, SOCK = "#ffcf9c", "#d9945c", "#a85a3c"
RED, RED_D = "#e8343c", "#5e1016"
BLUE, BLUE_D = "#3f7fe0", "#1d3568"
GREEN, GREEN_D = "#5cb544", "#14432b"
PURPLE, PURPLE_D = "#7a4bc2", "#241038"
CREAM, CREAM_D = "#fff0cf", "#6e5236"
BONE, BONE_D = "#fff3d8", "#5a4636"


# ------------------------------------------------------------------ colour
def hx(c):
    if len(c) == 4: c = "#" + "".join(q * 2 for q in c[1:])
    return tuple(int(c[i:i + 2], 16) / 255 for i in (1, 3, 5))
def rgb(r): return "#%02x%02x%02x" % tuple(int(round(max(0, min(1, x)) * 255)) for x in r)
def dark(c, k=.72, hue=0.0, sat=1.08):
    h, s, v = colorsys.rgb_to_hsv(*hx(c))
    return rgb(colorsys.hsv_to_rgb((h + hue) % 1, min(1, s * sat), min(1, v * k)))
def mix(a, b, t):
    A, B = hx(a), hx(b); return rgb([A[i] * (1 - t) + B[i] * t for i in range(3)])
def lite(c, t=.35): return mix(c, "#fffbe6", t)
def line(c): return dark(c, .33, 0, 1.15)


# ------------------------------------------------------------------ paths
def f1(v): return f"{v:.1f}"
def P(*pts): return "M" + " L".join(f"{x:.1f},{y:.1f}" for x, y in pts) + "Z"
def C(*pts, t=.5):
    """closed smooth curve through the points"""
    n = len(pts); d = f"M{pts[0][0]:.1f},{pts[0][1]:.1f}"; k = t / 3
    for i in range(n):
        p0, p1, p2, p3 = pts[i - 1], pts[i], pts[(i + 1) % n], pts[(i + 2) % n]
        d += (f" C{p1[0] + (p2[0] - p0[0]) * k:.1f},{p1[1] + (p2[1] - p0[1]) * k:.1f}"
              f" {p2[0] - (p3[0] - p1[0]) * k:.1f},{p2[1] - (p3[1] - p1[1]) * k:.1f} {p2[0]:.1f},{p2[1]:.1f}")
    return d + "Z"
def E(cx, cy, rx, ry=None):
    ry = rx if ry is None else ry
    return f"M{cx - rx:.1f},{cy:.1f} A{rx:.1f},{ry:.1f} 0 1 1 {cx + rx:.1f},{cy:.1f} A{rx:.1f},{ry:.1f} 0 1 1 {cx - rx:.1f},{cy:.1f}Z"
def R(x, y, w, h, r=6):
    r = max(0, min(r, w / 2, h / 2))
    return (f"M{x + r:.1f},{y:.1f} H{x + w - r:.1f} Q{x + w:.1f},{y:.1f} {x + w:.1f},{y + r:.1f} V{y + h - r:.1f} Q{x + w:.1f},{y + h:.1f} {x + w - r:.1f},{y + h:.1f}"
            f" H{x + r:.1f} Q{x:.1f},{y + h:.1f} {x:.1f},{y + h - r:.1f} V{y + r:.1f} Q{x:.1f},{y:.1f} {x + r:.1f},{y:.1f}Z")
def star(n, r, q, a0=-90, cx=0, cy=0):
    return P(*[(cx + math.cos(math.radians(a0 + i * 180 / n)) * (r if i % 2 == 0 else q), cy + math.sin(math.radians(a0 + i * 180 / n)) * (r if i % 2 == 0 else q)) for i in range(2 * n)])
def ngon(n, r, ry=None, a0=0, cx=0, cy=0):
    ry = r if ry is None else ry
    return [(cx + math.cos(math.radians(a0) + i * 2 * math.pi / n) * r, cy + math.sin(math.radians(a0) + i * 2 * math.pi / n) * ry) for i in range(n)]
def cloud(rx, ry, n, cx=0, cy=0, bump=.6):
    p = ngon(n, rx, ry, 0, cx, cy); d = f"M{p[0][0]:.1f},{p[0][1]:.1f}"
    for i in range(n):
        q = p[(i + 1) % n]; r = math.dist(p[i], q) * bump; d += f" A{r:.1f},{r:.1f} 0 0 1 {q[0]:.1f},{q[1]:.1f}"
    return d + "Z"
def gear(r, n=8):
    return P(*[(math.cos((i + o) * 2 * math.pi / n) * q, math.sin((i + o) * 2 * math.pi / n) * q) for i in range(n) for o, q in ((-.3, r * .74), (-.2, r), (.2, r), (.3, r * .74))])


# ------------------------------------------------------------------ shapes
def g(s, x=0, y=0, sc=1, rot=0, flip=False, op=None, sy=None):
    sx = -sc if flip else sc; sy = sc if sy is None else sy
    o = f' opacity="{op:.2f}"' if op is not None else ""
    return f'<g transform="translate({x:.1f} {y:.1f}) rotate({rot:.1f}) scale({sx:.3f} {sy:.3f})"{o}>{s}</g>'
def around(s, x, y, rot=0, sx=1, sy=1): return f'<g transform="translate({x:.1f} {y:.1f}) rotate({rot:.1f}) scale({sx:.3f} {sy:.3f}) translate({-x:.1f} {-y:.1f})">{s}</g>'
def F(d, fill, op=None): return f'<path d="{d}" fill="{fill}"' + (f' opacity="{op:.2f}"' if op is not None else "") + "/>"
def L(d, col=INK, sw=6, op=None): return f'<path d="{d}" fill="none" stroke="{col}" stroke-width="{sw:.1f}" stroke-linecap="round" stroke-linejoin="round"' + (f' opacity="{op:.2f}"' if op is not None else "") + "/>"
def clip(d, s):
    i = "c%08x" % (zlib.crc32(d.encode()) & 0xffffffff)
    return f'<clipPath id="{i}"><path d="{d}"/></clipPath><g clip-path="url(#{i})">{s}</g>'
def S(d, fill, st=None, sw=7, off=(-8, -9), shade=None, inner="", k=.8):
    """one flat colour, one shade crescent, tinted outline; inner is clipped to the shape"""
    st = st or line(fill); sh = shade or dark(fill, k, -.012)
    body = f'<path d="{d}" fill="{sh}"/><path d="{d}" fill="{fill}" transform="translate({off[0]} {off[1]})"/>{inner}'
    return clip(d, body) + (L(d, st, sw) if sw else "")
def union(ds, fill, st=None, sw=8, off=(-8, -9), shade=None, inner="", k=.8):
    """several shapes as ONE piece: a single outline around all of them, no seams where they meet (a tuft and its hat, ears and a head, hair and beard)"""
    st = st or line(fill); sh = shade or dark(fill, k, -.012); i = "u%08x" % (zlib.crc32("".join(ds).encode()) & 0xffffffff)
    return ("".join(L(d, st, sw * 1.5) for d in ds) + f'<clipPath id="{i}">' + "".join(f'<path d="{d}"/>' for d in ds) + f'</clipPath><g clip-path="url(#{i})">'
            + "".join(F(d, sh) for d in ds) + f'<g transform="translate({off[0]} {off[1]})">' + "".join(F(d, fill) for d in ds) + f"</g>{inner}</g>")
def turned(pts, x, y, a):
    """points turned around (x, y) by a degrees"""
    c, s = math.cos(math.radians(a)), math.sin(math.radians(a)); return [(x + (q - x) * c - (r - y) * s, y + (q - x) * s + (r - y) * c) for q, r in pts]
def T(x, y, s, size, fill="#fff", rot=0, st=INK, sw=None, anchor="middle", drop=True, skew=0, sp=0):
    sw = size * .24 if sw is None else sw
    a = f'text-anchor="{anchor}" font-family="ToonFont" font-weight="900" font-size="{size}" letter-spacing="{sp}" stroke-linejoin="round"'
    o = f'<text {a} y="{size * .09:.1f}" fill="{st}" stroke="{st}" stroke-width="{sw}">{s}</text>' if drop else ""
    return f'<g transform="translate({x} {y}) rotate({rot}) skewX({skew})">{o}<text {a} fill="{fill}" stroke="{st}" stroke-width="{sw}" paint-order="stroke">{s}</text></g>'
def glow(x, y, r, col, a=.24): return F(E(x, y, r), col, a) + F(E(x, y, r * .7), col, a * 1.3)
def spark(x, y, r, col="#fff", st=None): return g(S(star(4, r, r * .34), col, st, 5, (0, 0)) if st else F(star(4, r, r * .34), col), x, y)
def shine(d): return F(d, "#ffffff", .55)


# ------------------------------------------------------------------ rendering
def _font_css():
    f = HERE / "font/ToonFont-Black.ttf"
    return f"@font-face{{font-family:ToonFont;src:url('{f.as_uri()}');font-weight:900}}" if f.exists() else ""
def _shot(job):
    n, w, h, body, out = job
    html, prof = TMP / f"{n}.html", TMP / f"prof_{n}"
    svg = f'<svg xmlns="http://www.w3.org/2000/svg" width="{w}" height="{h}" viewBox="0 0 {w} {h}">{body}</svg>'
    html.write_text(f'<!doctype html><meta charset="utf8"><style>{_font_css()}*{{margin:0;background:transparent}}svg{{display:block}}</style>{svg}', encoding="utf8")
    subprocess.run([CHROME, "--headless=new", "--disable-gpu", "--hide-scrollbars", "--force-device-scale-factor=1", "--default-background-color=00000000", "--allow-file-access-from-files",
                    f"--user-data-dir={prof}", f"--window-size={w},{h}", f"--screenshot={out}", html.as_uri()], check=True, capture_output=True, timeout=110)
    im = Image.open(out).convert("RGBA"); im.load()
    out.unlink(); html.unlink(); shutil.rmtree(prof, ignore_errors=True)
    return im

def render(cells, page=4096, workers=5):
    """cells: list of (svg, w, h) in pixels, the drawing's origin at the cell's top left. Returns RGBA images in order."""
    TMP.mkdir(exist_ok=True)
    order = sorted(range(len(cells)), key=lambda i: -cells[i][2])
    pages, cur, x, y, row = [], [], 0, 0, 0
    for i in order:
        w, h = math.ceil(cells[i][1]), math.ceil(cells[i][2])
        if x + w > page and x: x, y, row = 0, y + row, 0
        if y + h > page and cur: pages.append(cur); cur, x, y, row = [], 0, 0, 0
        cur.append((i, x, y, w, h)); x += w; row = max(row, h)
    if cur: pages.append(cur)
    jobs = []; tag = "p%d_%d" % (os.getpid(), random.randrange(1 << 30))
    for n, pg in enumerate(pages):
        W, H = max(x + w for _, x, _, w, _ in pg), max(y + h for _, _, y, _, h in pg)
        body = "".join(f'<svg x="{x}" y="{y}" width="{w}" height="{h}" overflow="hidden">{cells[i][0]}</svg>' for i, x, y, w, h in pg)
        jobs.append((f"{tag}_{n}", max(W, 500), max(H, 200), body, TMP / f"{tag}_{n}.png"))
    out = [None] * len(cells)
    with ThreadPoolExecutor(workers) as ex:
        for pg, im in zip(pages, ex.map(_shot, jobs)):
            for i, x, y, w, h in pg: out[i] = im.crop((x, y, x + w, y + h))
    return out

def pad4(im):
    """block compression needs sides that divide by 4"""
    w, h = -(-im.width // 4) * 4, -(-im.height // 4) * 4
    if (w, h) == im.size: return im
    o = Image.new("RGBA", (w, h)); o.paste(im, (0, 0)); return o
def save(im, path):
    """an open Unity editor locks a file while it imports it: write next to it, then swap, and try again for a while"""
    path = pathlib.Path(path); path.parent.mkdir(parents=True, exist_ok=True); tmp = TMP / f"{os.getpid()}_{path.name}"; TMP.mkdir(exist_ok=True); im.save(tmp, format="PNG", compress_level=6)
    for i in range(60):
        try: shutil.copyfile(tmp, path); break
        except OSError:
            if i == 59: raise
            time.sleep(.5)
    tmp.unlink()

def contact(ims, cols, w, h, out, bg=(134, 186, 88), names=None):
    from PIL import ImageDraw
    rows = -(-len(ims) // cols); o = Image.new("RGB", (cols * w, rows * h), bg); d = ImageDraw.Draw(o)
    for i, im in enumerate(ims):
        s = min(w / im.width, h / im.height, 1); q = im.resize((max(1, int(im.width * s)), max(1, int(im.height * s))), Image.LANCZOS) if s < 1 else im
        x, y = i % cols * w, i // cols * h; o.paste(q, (x + (w - q.width) // 2, y + (h - q.height) // 2), q)
        if names: d.text((x + 3, y + 1), names[i], fill="white")
    o.save(out)


def pack(frames, maxw=2048, pad=2, margin=0):
    """Trims frames that share one cell and packs them tight, equal frames once. margin: empty texels kept around each. Returns the sheet and 6 ints per frame:
    x, y, w, h in the sheet (y from the top) and where that part sits in the cell (ox, oy)."""
    seen, uniq, ref = {}, [], []
    for im in frames:
        b = im.getchannel("A").point(lambda a: 255 if a > 2 else 0).getbbox() or (0, 0, 1, 1); b = (max(0, b[0] - margin), max(0, b[1] - margin), min(im.width, b[2] + margin), min(im.height, b[3] + margin)); c = im.crop(b); k = (c.size, c.tobytes())
        k = hash(k)
        if k not in seen: seen[k] = len(uniq); uniq.append((c, b))
        ref.append((seen[k], b))
    order = sorted(range(len(uniq)), key=lambda i: -uniq[i][0].height); area = sum((c.width + pad) * (c.height + pad) for c, _ in uniq); width = max(uniq[i][0].width + 2 * pad for i in order); W = min(maxw, max(width, int((area * 1.12) ** .5)))
    pos, x, y, row, right = {}, pad, pad, 0, 0
    for i in order:
        w, h = uniq[i][0].size
        if x + w + pad > W and x > pad: x, y, row = pad, y + row + pad, 0
        pos[i] = (x, y); x += w + pad; row = max(row, h); right = max(right, x)
    sheet = Image.new("RGBA", (-(-right // 4) * 4, -(-(y + row + pad) // 4) * 4))
    for i, (px, py) in pos.items(): sheet.paste(uniq[i][0], (px, py))
    r = []
    for i, b in ref: c = uniq[i][0]; r += [*pos[i], c.width, c.height, b[0], b[1]]
    return sheet, r


def render_tight(groups, workers=4, probe=.14):
    """groups: dicts with svgs (origin at 0, 0), k (pixels per unit) and reach (left, up, right, down in units). A small pass finds what each
    group really covers, the large one draws only that. Adds ims and at = (x, y) of the origin inside every image of the group."""
    q = [(g(s, r[0] * u["k"] * probe, r[1] * u["k"] * probe, u["k"] * probe), (r[0] + r[2]) * u["k"] * probe, (r[1] + r[3]) * u["k"] * probe) for u in groups for r in (u["reach"],) for s in u["svgs"]]
    small = render(q, page=3000, workers=workers); n = 0; cells = []
    for u in groups:
        bs = [im.getchannel("A").getbbox() for im in small[n:n + len(u["svgs"])]]; w0, h0 = small[n].size; n += len(u["svgs"]); bs = [b for b in bs if b]
        x0, y0, x1, y1 = min(b[0] for b in bs), min(b[1] for b in bs), max(b[2] for b in bs), max(b[3] for b in bs); assert x0 > 0 and y0 > 0 and x1 < w0 and y1 < h0, ("cut off", u.get("name"), (x0, y0, x1, y1), (w0, h0))
        ox, oy = u["reach"][0] * u["k"] * probe, u["reach"][1] * u["k"] * probe; L0, T0, R0, B0 = (math.ceil((v + 1.5) / probe) for v in (ox - x0, oy - y0, x1 - ox, y1 - oy)); u["at"] = (L0, T0); cells += [(g(s, L0, T0, u["k"]), L0 + R0, T0 + B0) for s in u["svgs"]]
    big = render(cells, page=3000, workers=workers); n = 0
    for u in groups: u["ims"] = big[n:n + len(u["svgs"])]; n += len(u["svgs"])
