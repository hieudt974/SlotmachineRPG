"""Second round of homenav_lab.py: bar B with buttons C, a black transparent shadow behind Rewards and Patrol, buttons and heroes higher.
python homenav2_lab.py OUTDIR      the scene comes from home_scene.py, currencies and title from real screenshots"""
import sys, pathlib
from PIL import Image, ImageDraw, ImageFont
from concurrent.futures import ThreadPoolExecutor
from kit import *
import home_scene as SC
from homenav_lab import SH, W, X, rr, icon, txt, dot, fight, back, nav_b
TOP = 1200; UP = 38                                          # the buttons go up by this
def hero_up(h): return round(max(UP + 10, 78 - (h - 1570) * 30 / 480))      # the heroes a little more on a short screen, where they stood right on the buttons
def black(d, op): return F(d, "#000000", op)
def shade1(): return black(R(X - 196, 1386, 392, 106, 53), .42)      # one capsule for both, as in the reference
def shade2():      # a soft patch under each
    return '<radialGradient id="soft"><stop offset="0" stop-opacity=".5"/><stop offset=".55" stop-opacity=".36"/><stop offset="1" stop-opacity="0"/></radialGradient>' + "".join(f'<path d="{E(x, 1438, 104, 66)}" fill="url(#soft)"/>' for x in (X - 94, X + 94))
def btns(st, shade):
    s = shade() + black(R(X - 170, 1530, 340, 168, 50), .22) + (black(R(880, 1542, 172, 148, 44), .22) if st.get("back") else "")
    for x, i, t in ((X - 94, "chest_closed", "Rewards"), (X + 94, "patrol", "Patrol")): s += icon(i, x, 1394, 112) + txt(x, 1460, t, 35)
    return g(s + (dot(X - 40, 1360) if st.get("rewards") else "") + fight(st["fight"], X - 170, 1518, 340, 168, 58) + back(st, 1530, 148), 0, -UP)
K5 = ["hero_knight_f1", "hero_axe_f1", "hero_blade_f1"]
SHOTS = dict(s1920=("shots_foefix_run/165_home_final.png", "bg_redrock", K5 + ["hero_hook_f1", "hero_necro_f1"], 60, dict(fight="BATTLE", on=2, dots=(1,))),
             s2400=("shots_home_form1/024_home2400_campaign.png", "bg_darkwood", K5 + ["hero_bow_f1", "hero_mage_f1"], 60, dict(fight="BATTLE", on=2, dots=(0, 1, 2, 3), rewards=True)),
             replay=("shots_pipviews/029_view2400_camp4.png", "bg_redrock", K5 + ["hero_bow_f1", "hero_mage_f1"], 330, dict(fight="REPLAY", on=2, dots=(0, 1, 2, 3), rewards=True, back="Camp 7")))
def scene(k):
    f, theme, ids, way, _ = SHOTS[k]; now = Image.open(SH / f).convert("RGB"); h = now.height - 350; im = SC.party(SC.march(SC.vista(theme, now.height, h), theme, h, way, 24), ids, h, hero_up(h))
    for b in ((0, 0, W, 470), (0, 465, 150, 600), (930, 465, W, 600)): im.paste(now.crop(b), b)
    return now, im
if __name__ == "__main__":
    OUT = pathlib.Path(sys.argv[1]); OUT.mkdir(parents=True, exist_ok=True); TAKES = [("B1", "Nền đen trong suốt liền một dải", shade1), ("B2", "Bóng đen mềm riêng dưới từng nút", shade2)]
    with ThreadPoolExecutor(3) as ex: sc = dict(zip(SHOTS, ex.map(scene, SHOTS)))
    jobs = [(k, n) for k, *_ in TAKES for n in SHOTS]; fn = {k: f for k, _, f in TAKES}; full = {}
    for (k, n), im in zip(jobs, render([(g(btns(SHOTS[n][4], fn[k]) + nav_b(SHOTS[n][4]), 0, -TOP), W, 1920 - TOP) for k, n in jobs])):
        o = sc[n][1].convert("RGBA"); o.alpha_composite(im, (0, o.height - 1920 + TOP)); full[k, n] = o.convert("RGB"); full[k, n].save(OUT / f"home_{k}_{n.lstrip('s')}.png")
    vn = lambda n: ImageFont.truetype("C:/Windows/Fonts/segoeuib.ttf", n); heads = [("Đang có", "")] + [(k, t) for k, t, _ in TAKES]
    def head(d, x, y, k, t): d.text((x, y), k, "#ffd76e", vn(44)); d.text((x + d.textlength(k, vn(44)) + 18, y + 14), t, "#c9d0f5", vn(28))
    def sheet(name, ims, w):
        h = round(w * ims[0].height / ims[0].width); o = Image.new("RGB", (3 * (w + 40) + 40, h + 150), "#20233f"); d = ImageDraw.Draw(o)
        for i, q in enumerate(ims): head(d, 40 + i * (w + 40), 30, *heads[i]); o.paste(q.resize((w, h), Image.LANCZOS), (40 + i * (w + 40), 110))
        o.save(OUT / name)
    for n in SHOTS: sheet(f"compare_{n.lstrip('s')}.png", [sc[n][0]] + [full[k, n] for k, *_ in TAKES], 660)
    sheet("closeup.png", [q.crop((0, 900, W, 1920)) for q in [sc["s1920"][0]] + [full[k, "s1920"] for k, *_ in TAKES]], 1000)
