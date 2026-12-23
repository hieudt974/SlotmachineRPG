"""python build_evo.py: ../rowan_evolution_demo.html (one file, opens offline)."""
import base64, pathlib
here = pathlib.Path(__file__).resolve().parent
b64 = lambda p: base64.b64encode(p.read_bytes()).decode()
js = "\n".join((here / f).read_text("utf-8") for f in ("core.js", "fx.js", "s1_8bit.js", "rowan_forms.js"))
js += "\nconst S2=S1,S3=S1;\n" + (here / "main.js").read_text("utf-8") + (here / "evo_main.js").read_text("utf-8")
page = (here / "evo.html").read_text("utf-8").replace("__FONT__", b64(here.parents[2] / "Pixelta.ttf")).replace("__JS__", js)
for k, f in (("__STAGE__", "stage_1080.png"), ("__BAG__", "bag.png"), ("__ROWAN__", "rowan_now.png")):
    page = page.replace(k, "data:image/png;base64," + b64(here / f))
(here.parent / "rowan_evolution_demo.html").write_text(page, "utf-8")
