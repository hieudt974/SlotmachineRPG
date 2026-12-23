"""python build.py: packs core, styles and page into ../battle_pixel_demo.html (one file, opens offline)."""
import base64, io, pathlib
from PIL import Image
here = pathlib.Path(__file__).resolve().parent
root = here.parents[2]
b64 = lambda b: base64.b64encode(b).decode()
buf = io.BytesIO()
Image.open(here / "now.png").convert("RGB").save(buf, "JPEG", quality=88)
js = "\n".join((here / f).read_text("utf-8") for f in ("core.js", "fx.js", "s1_8bit.js", "s2_chibi.js", "s3_slim.js", "main.js"))
page = (here / "page.html").read_text("utf-8")
page = page.replace("__FONT__", b64((root / "Pixelta.ttf").read_bytes())).replace("__NOW__", "data:image/jpeg;base64," + b64(buf.getvalue())).replace("__STAGE__", "data:image/png;base64," + b64((here / "stage_1080.png").read_bytes())).replace("__BAG__", "data:image/png;base64," + b64((here / "bag.png").read_bytes())).replace("__JS__", js)
(here.parent / "battle_pixel_demo.html").write_text(page, "utf-8")
print(len(page) // 1024, "KB")
