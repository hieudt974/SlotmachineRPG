"""Single-shot Slot Battler image adapter. No network without --execute."""
import argparse
import base64
import http.client
import io
import json
import os
from pathlib import Path
import re
import sys
import uuid
import warnings

from PIL import Image

ROOT = Path(__file__).resolve().parents[2]
ART = ROOT / "ArtDirection"
REF = ART / "References"
DRAFTS = ART / "Drafts"
R1 = REF / "R1_Style_Battle.webp"
R2 = REF / "R2_Boss_Croc_Latest.png"
R3 = REF / "R3_Negative_TooDetailed.png"
warnings.simplefilter("error", Image.DecompressionBombWarning)


def local(name, extensions, limit):
    raw = Path(name)
    if raw.anchor.startswith("\\") or ":" in str(raw)[len(raw.drive):]:
        raise ValueError
    p = ROOT / raw
    if not p.is_relative_to(ROOT) or ".." in p.parts:
        raise ValueError
    p = p.resolve(strict=True)
    if (not p.is_relative_to(ROOT) or p.suffix.lower() not in extensions
            or not p.is_file() or not 0 < p.stat().st_size <= limit):
        raise ValueError
    return p


def reference(name):
    types = {".png": "PNG", ".webp": "WEBP", ".jpg": "JPEG", ".jpeg": "JPEG"}
    p = local(name, types, 12_000_000)
    if p.name.lower().startswith("r3_") or p.samefile(R3):
        raise ValueError
    data = p.read_bytes()
    if data == R3.read_bytes():
        raise ValueError
    with Image.open(io.BytesIO(data), formats=[types[p.suffix.lower()]]) as im:
        if im.width * im.height > 25_000_000 or getattr(im, "is_animated", False):
            raise ValueError
        im.load()
        mime = Image.MIME[im.format]
    return p.name, "data:" + mime + ";base64," + base64.b64encode(data).decode()


def prepare(a):
    prompt = local(a.prompt, {".txt", ".md"}, 120000).read_text("utf-8-sig").strip()
    if not prompt or "\0" in prompt:
        raise ValueError
    roles = []
    if a.text_only:
        if a.edit or a.identity or a.camera:
            raise ValueError
    else:
        if a.edit:
            roles.append((a.edit, "edit this draft only, preserve everything outside the requested changes"))
        roles.extend([(R1, "style and gameplay readability only, never copy UI or characters"),
                      (R2, "simplicity benchmark only, do not transfer crocodile identity")])
        if a.camera:
            roles.append((a.camera, "camera and ground plane only"))
        if a.identity:
            roles.append((a.identity, "character identity only"))
    payload = dict(model="gpt-image-2.6-" + ("flare" if a.draft else "sunburst"),
                   quality="low" if a.draft else "medium", n=1, size="1024x1024",
                   background="transparent", output_format="png")
    labels, images, names = [], [], []
    for i, (path, role) in enumerate(roles, 1):
        name, url = reference(path)
        labels.append(f"Image {i}: {role}.")
        names.append(name)
        images.append({"image_url": url})
    if images:
        payload.update(images=images, store=False)
    payload["prompt"] = "\n".join(labels + [prompt])
    if len(payload["prompt"]) > 32000:
        raise ValueError
    endpoint = "/v1/images/" + ("edits" if images else "generations")
    body = json.dumps(payload, ensure_ascii=False).encode()
    if len(body) > 48_000_000:
        raise ValueError
    print(json.dumps(dict(endpoint=endpoint, refs=names, execute=a.execute,
                          **{k: v for k, v in payload.items() if k not in ("images", "prompt")})))
    return endpoint, body


def send(endpoint, body, key):
    conn = http.client.HTTPSConnection("api.openai.com", timeout=300)
    try:
        conn.request("POST", endpoint, body, {"Content-Type": "application/json",
                                             "Authorization": "Bearer " + key})
        r = conn.getresponse()
        rid = r.getheader("x-request-id") or ""
        print("HTTP", r.status, "request_id", rid if re.fullmatch(r"[\w-]{1,128}", rid) else "-")
        if r.status != 200:
            raise RuntimeError
        result = json.loads(r.read(48_000_000))
        usage = result.get("usage") or {}
        print("usage", {k: usage[k] for k in ("input_tokens", "output_tokens", "total_tokens")
                        if type(usage.get(k)) is int})
        return base64.b64decode(result["data"][0]["b64_json"], validate=True)
    finally:
        conn.close()


def save(data, dest):
    with Image.open(io.BytesIO(data), formats=["PNG"]) as im:
        if im.size != (1024, 1024) or im.is_animated:
            raise ValueError
        im.verify()
    with Image.open(io.BytesIO(data)) as im:
        lo, hi = im.convert("RGBA").getchannel("A").getextrema()
    if dest.parent.resolve() != DRAFTS or dest.suffix != ".png":
        raise ValueError
    with dest.open("xb") as f:
        f.write(data)
    print("Saved", dest.relative_to(ROOT), "alpha_min/max", lo, hi,
          "mixed visible/transparent" if lo < 255 and hi > 0 else "WARNING: check background/content")


def main(argv=None):
    parser = argparse.ArgumentParser(allow_abbrev=False)
    parser.add_argument("--prompt", required=True, help="Project-relative UTF-8 .txt or .md")
    for flag in ("camera", "identity", "edit"):
        parser.add_argument("--" + flag, metavar="IMAGE")
    for flag in ("text-only", "draft", "execute"):
        parser.add_argument("--" + flag, action="store_true")
    a = parser.parse_args(argv)
    try:
        endpoint, body = prepare(a)
        if not a.execute:
            print("Dry run only. No network or output file.")
            return 0
        key = os.environ.get("OPENAI_API_KEY", "").strip()
        if not key:
            print("Missing OPENAI_API_KEY. See ArtDirection/README.md and restart Claude Code.")
            return 2
        if DRAFTS.resolve() != DRAFTS:
            raise ValueError
        DRAFTS.mkdir(exist_ok=True)
        dest = DRAFTS / (uuid.uuid4().hex + ".png")
        if dest.exists():
            raise FileExistsError
    except Exception:
        print("Invalid input or draft path. Check project paths, file types, limits and flags.")
        return 2
    try:
        save(send(endpoint, body, key), dest)
        return 0
    except Exception:
        print("Request or PNG save failed. Billing may have occurred. No retry. Check usage first.")
        return 1


if __name__ == "__main__":
    sys.exit(main())
