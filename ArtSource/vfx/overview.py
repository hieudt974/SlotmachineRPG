"""Overview pages of raw pixelfx sheets (for choosing effects / time windows).

usage: python overview.py <out_prefix> <id> [<id> ...]     (id = category/name[@variant])
Each row: N evenly spaced frames of one effect, cropped to the union bbox, with time stamps.
"""
import json, os, sys
from PIL import Image, ImageDraw

HERE = os.path.dirname(os.path.abspath(__file__))
RAW = os.path.join(HERE, "raw")


def load_raw(rid, raw=RAW):
    cat, name = rid.split("/")
    d = os.path.join(raw, cat, name)
    base = name.split("@")[0]
    img = Image.open(os.path.join(d, base + ".png")).convert("RGBA")
    with open(os.path.join(d, base + ".json"), encoding="utf-8") as f:
        js = json.load(f)
    frames = []
    for fr in js["frames"]:
        r = fr["frame"]
        frames.append(img.crop((r["x"], r["y"], r["x"] + r["w"], r["y"] + r["h"])))
    m = js["meta"]["pixelfx"]
    return frames, m


def union_bbox(frames, thresh=8):
    box = None
    for f in frames:
        a = f.getchannel("A").point(lambda v: 255 if v > thresh else 0)
        b = a.getbbox()
        if b is None:
            continue
        box = b if box is None else (min(box[0], b[0]), min(box[1], b[1]), max(box[2], b[2]), max(box[3], b[3]))
    return box


def main():
    out = sys.argv[1]
    ids = sys.argv[2:]
    n = 12
    rows = []
    for rid in ids:
        frames, m = load_raw(rid)
        box = union_bbox(frames) or (0, 0, 8, 8)
        idx = [round(i * (len(frames) - 1) / (n - 1)) for i in range(n)]
        cw, ch = box[2] - box[0], box[3] - box[1]
        z = 2 if cw <= 80 and ch <= 80 else 1
        row = Image.new("RGBA", (n * (cw * z + 2), ch * z + 12), (24, 20, 37, 255))
        d = ImageDraw.Draw(row)
        for k, i in enumerate(idx):
            fr = frames[i].crop(box)
            if z > 1:
                fr = fr.resize((cw * z, ch * z), Image.NEAREST)
            row.alpha_composite(fr, (k * (cw * z + 2), 12))
            d.text((k * (cw * z + 2) + 1, 0), "%d %.2fs" % (i, i / m["fps"]), fill=(200, 200, 200, 255))
            d.line([(k * (cw * z + 2) - 1, 0), (k * (cw * z + 2) - 1, row.height)], fill=(60, 60, 80, 255))
        label = "%s  frames=%d fps=%s loop=%s bbox=%dx%d at (%d,%d) pivot=%s size=%s" % (
            rid, len(frames), m["fps"], m["loop"], cw, ch, box[0], box[1], m["pivot"], m["frameSize"])
        rows.append((label, row))
    W = max(r.width for _, r in rows)
    W = max(W, 700)
    H = sum(r.height + 14 for _, r in rows)
    page = Image.new("RGBA", (W, H), (10, 10, 16, 255))
    d = ImageDraw.Draw(page)
    y = 0
    for label, r in rows:
        d.text((2, y + 1), label, fill=(255, 230, 120, 255))
        page.alpha_composite(r, (0, y + 14))
        y += r.height + 14
    page.save(out)
    print(out, page.size)


if __name__ == "__main__":
    main()
