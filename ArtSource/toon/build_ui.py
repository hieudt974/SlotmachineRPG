"""UI kit, icons, skill tiles, slot cards, slot machine, gacha machine, home atlas.
python build_ui.py [ui,icons,home,shop,meta] [name,name]      the names keep only the files with one of them in their path
    sizes are logical pixels (3 canvas units), files hold K texels per logical pixel
"""
import json, sys
import icons as Q
import shop_art
from kit import *
from weapons import *
from heroes import crown

flt = sys.argv[2].split(",") if len(sys.argv) > 2 else None
part = set(sys.argv[1].split(",")) if len(sys.argv) > 1 else {"ui", "icons", "home", "shop", "meta"}
OUT = []                                      # (svg in texels, w, h, path)
NAVY, NAVY2, WELL, LINE = "#4a55a4", "#6a77cc", "#2b3166", "#1a1c3c"
def add(path, w, h, svg, k=K): OUT.append((g(svg, 0, 0, k), round(w * k), round(h * k), path))
def both(name, w, h, svg, dirs=("UI/", "UI/Field/")):
    for d in dirs: add(f"{d}{name}.png", w, h, svg)
def rr(x, y, w, h, r, c): return F(R(x, y, w, h, r), c)
RAR = dict(common=("#9aa3bd", "#5b6480"), uncommon=("#4aa6f2", "#1b5e9e"), rare=("#b05cf0", "#6a22a0"), legendary=("#ffb52e", "#b8600c"), epic=("#b05cf0", "#6a22a0"))


# ------------------------------------------------------------------ frames, 48 x 48 with a border of 12
def button(c, w=48, h=48, r=10): return rr(0, 0, w, h, r, INK) + rr(2.6, 2.6, w - 5.2, h - 5.2, r - 2.4, dark(c, .66)) + rr(2.6, 2.6, w - 5.2, h - 9.6, r - 2.4, c) + rr(5.4, 4.8, w - 10.8, 3, 1.5, lite(c, .6))
def panel(c, edge, w=48, h=48, r=10, lip=None, o=LINE): return rr(0, 0, w, h, r, o) + rr(2.4, 2.4, w - 4.8, h - 4.8, r - 2, edge) + rr(4.4, 4.4, w - 8.8, h - 8.8, r - 3.6, c) + (rr(4.4, h - 8.4, w - 8.8, 4, 1.6, lip) if lip else "")
def ribbon(c, w=254, h=46):
    tail = S(P((3, 14), (40, 14), (40, 44), (3, 44), (15, 29)), dark(c, .72), INK, 2.6, (0, 0)); return tail + g(tail, w, 0, 1, 0, True) + S(P((24, 36), (40, 44), (40, 36)), dark(c, .45), INK, 2.2, (0, 0)) + g(S(P((24, 36), (40, 44), (40, 36)), dark(c, .45), INK, 2.2, (0, 0)), w, 0, 1, 0, True) + rr(22, 1, w - 44, 37, 8, INK) + rr(24.6, 3.6, w - 49.2, 31.8, 6, dark(c, .7)) + rr(24.6, 3.6, w - 49.2, 27.5, 6, c) + rr(30, 6, w - 60, 2.6, 1.3, lite(c, .55))
def lever(down):
    base = rr(5, 48, 34, 58, 9, INK) + rr(7.6, 50.6, 28.8, 52.8, 7, "#7f8fc0") + rr(7.6, 50.6, 28.8, 46, 7, "#a3b2de") + rr(16.5, 57, 11, 36, 5.5, INK) + "".join(F(E(x, y, 1.7), "#4a5684") for x in (11.6, 32.4) for y in (55, 98))
    y0, y1 = 75, 98 if down else 15; ball = S(E(22, y1, 11.5), "#ff4a4a", RED_D, 2.8, (-2, -2.6)) + F(E(18, y1 - 4.4, 3, 2.3), "#fff", .85)
    return base + L(f"M22,{y0} V{y1}", INK, 9) + L(f"M22,{y0} V{y1}", "#dfe7f5", 4.4) + ball
def cell(c, edge): return rr(.8, .8, 46.4, 46.4, 7, dark(c, .62)) + rr(2.2, 2.2, 43.6, 43.6, 6, edge) + rr(3.8, 3.8, 40.4, 38.6, 5, c) + F(E(24, 23, 15.5), lite(c, .5), .75)
def corners(c, o, ticks=False):
    d = "M3,14 V8 Q3,3 8,3 H14 M34,3 H40 Q45,3 45,8 V14 M45,34 V40 Q45,45 40,45 H34 M14,45 H8 Q3,45 3,40 V34"; t = "M24,3 V8 M24,45 V40 M3,24 H8 M45,24 H40" if ticks else ""
    return L(d + t, o, 5.6) + L(d + t, c, 3.2)

if "ui" in part:
    for n, c in dict(btn_blue="#3f9bf5", btn_green="#5bc93f", btn_grey="#7c86ab", btn_red="#f0504a", btn_yellow="#ffb52e").items(): both(n, 48, 48, button(c))
    # the slot panel (take E2 of battlehud_lab.py): the Bomb's button, the nudge arrows' plates, a round count, soft light behind the machine; shade of the top bar and the dark plate of the hearts on the gate
    add("UI/Field/btn_tool.png", 48, 48, button(NAVY2)); add("UI/Field/btn_flat.png", 48, 48, rr(0, 0, 48, 48, 8, "#ffffff"))
    for n, c in (("badge_num", "#f0504a"), ("badge_off", "#7c86ab")): add(f"UI/Field/{n}.png", 18, 18, F(E(9, 9, 8.9), INK) + F(E(9, 9, 7.3), c))
    add("UI/Field/slot_glow.png", 64, 64, '<radialGradient id="slotglow"><stop offset="0" stop-color="#7d5fd6"/><stop offset="1" stop-color="#7d5fd6" stop-opacity="0"/></radialGradient><circle cx="32" cy="32" r="32" fill="url(#slotglow)"/>')
    add("UI/Field/top_shade.png", 4, 48, '<linearGradient id="topshade" x2="0" y2="1"><stop offset="0" stop-color="#fff"/><stop offset="1" stop-color="#fff" stop-opacity="0"/></linearGradient><rect width="4" height="48" fill="url(#topshade)"/>')
    # boss alert: a white horned head on a dark diamond with a red rim, and the plain diamond that spreads behind it (tinted in the game)
    def dia(r): return P((0, -r), (r, 0), (0, r), (-r, 0))
    horn = "M-41,0 C-60,-14 -64,-40 -49,-60 C-49,-42 -38,-32 -16,-31Z"; head = "M0,-35 C28,-35 45,-17 45,4 C45,21 34,28 25,31 C20,39 10,40 0,40 C-10,40 -20,39 -25,31 C-34,28 -45,21 -45,4 C-45,-17 -28,-35 0,-35Z"; eye = P((-31, -9), (-7, 5), (-12, 15), (-25, 14))
    devil = "".join(g(L(horn, INK, 11), 0, 0, 1, 0, f) for f in (False, True)) + L(head, INK, 11) + "".join(g(F(horn, "#ffffff"), 0, 0, 1, 0, f) for f in (False, True)) + F(head, "#ffffff") + "".join(g(F(eye, INK) + L(eye, INK, 3), 0, 0, 1, 0, f) for f in (False, True))
    add("UI/Field/boss_alert.png", 152, 152, g(L(dia(65), INK, 14) + L(dia(65), RED, 8) + F(dia(62), "#3a1226") + L(dia(53), "#5e1a30", 2) + g(devil, 0, 5, .92), 76, 76)); add("UI/Field/boss_ring.png", 152, 152, g(L(dia(65), "#ffffff", 5), 76, 76))
    add("UI/Field/gate_plate.png", 32, 32, F(E(16, 16, 15.8), "#ffffff"))
    both("panel_dark", 48, 48, panel(NAVY, NAVY2)); both("panel_inset", 48, 48, panel(WELL, "#1f2347", r=9, lip="#363d7c")); both("panel_wood", 48, 48, panel("#7a4fd0", "#9a72ea", lip="#6640b4")); both("panel_parchment", 48, 48, panel("#fff4dc", "#ffffff", lip="#ecd6ab"))
    both("tooltip", 48, 48, panel("#fff4dc" if False else "#343b78", "#6a77cc", r=9)); both("tab_off", 48, 48, panel("#39418a", "#4a55a4", r=9)); both("tab_on", 48, 48, panel("#6f7ee8", "#a5b2ff", r=9, lip="#5a68c8")); both("skill_row", 48, 48, panel(NAVY, "#8f9bf0", lip="#3f4990"))
    both("bar_bg", 24, 24, rr(0, 0, 24, 24, 7, INK) + rr(1.8, 1.8, 20.4, 20.4, 5.4, "#3a3f6c")); both("bar_fill_white", 16, 16, rr(0, 0, 16, 16, 4.6, "#d6d6dc") + rr(0, 0, 16, 11, 4.6, "#ffffff"), ("UI/",))
    both("ring_white", 48, 48, L(R(3, 3, 42, 42, 9), INK, 5.6) + L(R(3, 3, 42, 42, 9), "#ffffff", 3.2), ("UI/",))
    both("round_white", 24, 24, rr(0, 0, 24, 24, 6, "#ffffff"), ("UI/",))
    both("badge_red", 16, 16, F(E(8, 8, 7.8), INK) + F(E(8, 8, 6.4), "#ff3b3b") + L("M8,5 V8.6", "#fff", 2.3) + F(E(8, 11.6, 1.25), "#fff"))
    # level bar of the hero popup in a run (RunUnitUI.LevelBar), in canvas units: line of 848 x 36, stops with a radius of 46, tag with the XP
    lv = lambda n, w, h, svg: add(f"UI/level_{n}.png", w, h, svg, 1)
    lv("track", 864, 52, rr(0, 0, 864, 52, 26, INK) + rr(8, 8, 848, 36, 18, WELL)); lv("fill", 848, 36, clip(R(0, 0, 848, 36, 18), rr(0, 0, 848, 36, 0, "#5bc93f") + rr(0, 26.5, 848, 9.5, 0, "#3a9a30") + rr(8, 6, 832, 6.5, 3, "#a5f07a")))
    lv("mask", 140, 140, F(R(1, 2, 138, 92, 0), "#fff") + F(E(70, 94, 43), "#fff"))                 # a face is free above the middle of its stop and inside the ring below
    crn = lambda on: g(S(P((-40, 26), (-46, -22), (-20, 0), (0, -36), (20, 0), (46, -22), (40, 26)), GOLD if on else "#7c86ab", GOLD_D if on else INK, 9, (-4, -6)), 54, 56, .64)
    for n, c, b in (("done", "#ffc23d", "#7a4fd0"), ("next", "#ffffff", "#3f9bf5"), ("later", "#7c86ab", "#39418a")):
        d = F(E(54, 57, 53), INK) + F(E(54, 54, 47), c); q = d + F(E(54, 54, 40), b); lv("stop_" + n, 108, 112, q)
        lv("rim_" + n, 108, 112, f'<clipPath id="lvrim{n}"><path d="M0,54 H14 A40,40 0 0 0 94,54 H108 V112 H0Z"/></clipPath><g clip-path="url(#lvrim{n})">{d}</g>')      # the lower half of the ring once more, over the face
        if n != "next": lv("max_" + n, 108, 112, q + crn(n == "done"))
    for n, c in (("tag", "#fff4dc"), ("tagmax", "#ffb52e")):
        lv(n, 48, 52, rr(0, 0, 48, 52, 16, INK) + rr(6, 6, 36, 40, 11, c)); lv(n + "_tail", 40, 32, F(P((4, 8), (36, 8), (20, 31)), INK) + F(P((10, 0), (30, 0), (30, 4), (20, 19), (10, 4)), c))
    # the bubble over a tapped stop with its two skills (stopskill_lab.py, take A): plate, tail, ring of the skill that is explained, tick of the one the hero has
    lv("bubble", 96, 96, rr(0, 0, 96, 96, 34, INK) + rr(8, 8, 80, 80, 27, "#fff4dc")); lv("bubble_tail", 60, 40, F(P((4.7, 6), (55.3, 6), (30, 38)), INK) + F(P((13.4, 0), (46.6, 0), (46.6, 4), (30, 25), (13.4, 4)), "#fff4dc"))      # lies 12 over the plate, whose rim is 8: the ink must start inside the rim (y 4 to 12)
    lv("pick", 96, 96, rr(0, 0, 96, 96, 34, "#ffb52e")); lv("tick", 48, 48, F(E(24, 24, 23.5), INK) + F(E(24, 24, 17.5), "#5bc93f") + g(L("M-7,0 L-2,6 L8,-6", "#fff", 5), 24, 24, 1.25))
    # the tail of the frame "tooltip" (RunFlow.CardTip), in canvas units: the lower edge of the frame is at y 16, its rim (7.2) and its light line (6) run on around the tail
    tt = P((6, 0), (36, 30), (66, 0))
    add("UI/tooltip_tail.png", 72, 48, clip(R(0, 12, 72, 36, 0), L(tt, LINE, 26.4)) + clip(R(0, 5, 72, 43, 0), L(tt, NAVY2, 12) + F(tt, NAVY2)) + F(tt, "#343b78"), 1)
    for n in ("common", "rare", "epic", "legendary"):
        c = dict(common="#9aa3bd", rare="#4aa6f2", epic="#b05cf0", legendary="#ffb52e")[n]; both("card_" + n, 48, 48, panel(NAVY, c, lip="#3f4990"))
    for n in ("common", "uncommon", "rare", "legendary"):
        c, d = RAR[n]; f = "UI/Field/offer_"
        add(f + n + ".png", 48, 48, panel("#fff4dc", c, lip="#ecd6ab")); add(f + f"col_{n}.png", 48, 48, F("M9,0 H48 V48 H9 Q0,48 0,39 V9 Q0,0 9,0Z", c) + F("M42,0 H45 V48 H42Z", dark(c, .75)) + F("M45,0 H48 V48 H45Z", LINE))
        add(f + f"tag_{n}.png", 48, 48, button(c, r=9)); add(f + f"tile_{n}.png", 48, 48, panel(WELL, c, r=10)); add(f + f"gem_{n}.png", 11, 11, S(P((5.5, .9), (10.1, 5.5), (5.5, 10.1), (.9, 5.5)), c, d, 1.3, (-.8, -1)) + F(E(4.1, 4.1, .9), "#fff"))
    add("UI/Field/offer_gem_none.png", 11, 11, S(P((5.5, .9), (10.1, 5.5), (5.5, 10.1), (.9, 5.5)), "#e3d3ae", "#b8a47c", 1.3, (0, 0)))
    add("UI/Field/victory.png", 254, 46, ribbon("#ffa92e")); add("UI/Field/defeat.png", 254, 46, ribbon("#7c86ab")); add("UI/Field/wave_pin.png", 12, 12, F(E(6, 6, 5.8), INK) + F(E(6, 6, 4.4), "#c9c9d2") + F(E(5.7, 5.4, 3.7), "#fff"))
    # guide: the Jester and his balloon
    add("UI/Field/guide_bubble.png", 48, 48, rr(0, 0, 48, 48, 13, INK) + rr(2.6, 2.6, 42.8, 42.8, 11, "#dcd6ee") + rr(2.6, 2.6, 42.8, 39.4, 11, "#fffdf8")); add("UI/Field/guide_tail.png", 20, 18, F(P((8, 0), (20, 0), (0, 18)), INK) + F(P((10.4, -1), (17.6, -1), (4.4, 12.6)), "#fffdf8"))
    add("UI/Field/guide_ticks.png", 28, 24, "".join(L(d, INK, 5.6) + L(d, GOLD, 2.8) for d in ("M4,19 L12,22", "M7,7 L16,15", "M20,3 L22,12")))
    for n, e, t in (("", "n", False), ("_blink", "blink", False), ("_talk", "n", True)): add(f"UI/Field/guide_joker{n}.png", 76, 72, g(Q.JOKERFACE(e, t), 38, 44, .37))
    # slot machine
    both("slot_cell", 48, 48, cell("#fff0cf", "#ffffff")); both("slot_cell_bomb", 48, 48, cell("#ff9a80", "#ffd0c0")); both("slot_cell_hit", 48, 48, cell("#ffe15a", "#fffbd8"))
    both("slot_joker", 48, 48, g(Q.JOKERFACE(), 24, 30, .235)); both("slot_arrow", 24, 20, S(P((8, 1.6), (16, 1.6), (16, 7), (22, 7), (12, 18.4), (2, 7), (8, 7)), "#fff", INK, 2.6, (0, -1.6), "#c9d6f2"), ("UI/", "UI/Field/")); add("UI/slot_bomb.png", 24, 24, g(Q.I["bomb"], 12, 12, .23))
    for n, c, o, t in (("swap", "#5affc8", "#0f5a4a", False), ("target", "#ff5f5a", RED_D, True), ("win", "#ffd23f", GOLD_D, False)): add(f"UI/Field/slot_{n}.png", 48, 48, corners(c, o, t))
    both("slot_lever_up", 44, 110, lever(False)); both("slot_lever_down", 44, 110, lever(True))
    # a slim frame in canvas units: 576 x 612, the window of 480 x 480 at (48, 84). It has no bulbs: RunController.Lamps draws them while the Joker shows off
    def box(k, c, dy=0): return F(R(48 - k, 84 - k + dy, 480 + 2 * k, 480 + 2 * k, 26 + k * .55), c)
    rim = R(19, 55, 538, 538, 42); hole = R(48, 84, 480, 480, 26)
    frame = box(36, INK) + box(29, "#ff7a6a") + clip(rim, box(29, "#d23a44", 6) + rr(19, 585, 538, 20, 0, "#a8283a")) + box(12, GOLD_D) + box(10, GOLD) + box(5, INK)
    frame = f'<clipPath id="slotwin"><path clip-rule="evenodd" d="M0,0 H576 V612 H0Z {hole}"/></clipPath><g clip-path="url(#slotwin)">{frame}</g>' + g(S(star(5, 34, 16), GOLD, GOLD_D, 7, (-4, -6)), 288, 44)
    both("slot_frame", 192, 204, g(frame, 0, 0, 1 / 3))
if "icons" in part:
    for n, s in Q.I.items():
        size = dict(chest_closed=40, chest_open=40, hand=40, key_summon=40, shard=40, bag=40, patrol=32).get(n, 28); v = g(s, 50, 50, .93)
        if n.startswith("flag_"): add(f"Icons/Field/{n}.png", 20, 24, g(s, 10, 12.4, .225)); continue
        for d in (("Icons/Field/",) if n.startswith("kind_") else ("Icons/", "Icons/Field/")): add(f"{d}{n}.png", size, size, g(g(Q.I["key_summon"], 50, 50, .93) if (d, n) == ("Icons/Field/", "bag") else v, 0, 0, size / 100))      # the camp skin shows a key where the others show a purse
    for n in Q.HC: add(f"Icons/shard_{n[2:].lower()}.png", 40, 40, g(Q.SHARD(n[2:].lower()), 20, 20, .385))
    own = Q.skill_owner()
    for n, f in Q.SK.items():
        s = g(clip(R(-49, -49, 98, 98, 20), Q.tile(Q.HC[own[n]]) + g(f(), 0, 0, .82)) + L(R(-46, -46, 92, 92, 17), INK, 7), 20, 20, .4)
        for d in ("Skills/", "Skills/Field/"): add(f"{d}{n}.png", 40, 40, s)
    for n, f in Q.CD.items():
        s = f()
        if n == "slot_greedy_tail": s = g(__import__("foes").foxtail(Q.rig_pose()), 61.5, 35.5, .84) + g(Q.I["gold"], 7.5, 27.5, .42)      # tail and coin together sit in the middle
        for d in ("Cards/", "Cards/Field/"): add(f"{d}{n}.png", 40, 40, g(s, 20, 20, .37))
        if n != "card_generic": add(f"Cards/Field/small_{n}.png", 20, 20, g(s, 10, 10, .185), 6)
if "home" in part:
    # one atlas of 1280 x 1790; HomeUI.cs holds the same grid: 200 px icon cells, 6 in a row, plates below
    names = "energy gold diamond gear calendar skull_boss chest_closed patrol key helmet swords scroll check arrow dot bolt chevron shop".split(); s = ""
    BOLT = P((10, -46), (-30, 6), (-4, 6), (-12, 46), (30, -10), (4, -10))
    sub = dict(shop=shop_art.stall(), chevron=L("M-18,-46 L20,0 L-18,46", INK, 50) + L("M-18,-46 L20,0 L-18,46", "#ffffff", 26), bolt=L(BOLT, INK, 21) + F(BOLT, "#fff27a"), key=Q.I["key_summon"], arrow=g(S(Q.arrow_d(), "#ffffff", INK, 9, (-5, -6), "#c9d6f2"), 0, 0, .92, -90), dot=F(E(0, 0, 40), INK) + F(E(0, 0, 32), "#ff3b3b") + L("M0,-14 V3", "#fff", 11) + F(E(0, 18, 6.5), "#fff"))
    for i, n in enumerate(names): x, y = i % 6 * 200, i // 6 * 200; s += clip(R(x + 1, y + 1, 198, 198, 0), g(sub.get(n) or Q.I[n], x + 100, y + 100, dict(chest_closed=1.76, patrol=1.76, helmet=1.76, gold=1.8, swords=2.4, bolt=1.6, chevron=1.3).get(n, 1.86)))      # nothing may run over into the next cell
    def plate(c, edge, lip, x, w=200, h=200, r=50): return g(rr(0, 0, w, h, r, INK) + rr(9, 9, w - 18, h - 18, r - 8, lip) + rr(9, 9, w - 18, h - 32, r - 8, edge) + rr(16, 16, w - 32, h - 46, r - 14, c), x, 620)
    s += plate("#6f7ee8", "#a5b2ff", "#4a55a4", 10) + plate(NAVY, NAVY2, "#363d7c", 220) + plate("#f0504a", "#ff8a7a", "#a82a34", 430) + plate("#5bc93f", "#a5f07a", "#2f8a2a", 640) + plate("#ffb52e", "#ffe08a", "#d9801a", 850) + plate("#ffb52e", "#ffe08a", "#d9801a", 1060)
    # the floating currencies at (10, 840), 1.5 texels per canvas unit: pill (nine-slice, border 40), round plate of the gear, line beside "CAMP 4"
    s += rr(10, 840, 120, 93, 30, INK) + rr(19, 849, 102, 75, 22, "#262c56") + F(E(210, 900, 60), INK) + F(E(210, 900, 51), "#262c56") + rr(290, 840, 108, 22, 11, INK) + rr(296, 846, 96, 10, 5, "#fff6e0")
    # thick plates of 240 x 240 at (10, 980), take B1 of homenav2_lab.py: BATTLE, the open tab, "Camp 7"; then a white round one, tinted for the shadows
    def fat(c, edge, lip, x, r, low, gloss, y=980):
        r, low = r * 1.5, low * 1.5; return g(rr(0, 0, 240, 240, r, INK) + rr(12, 12, 216, 216, r - 10, lip) + rr(12, 12, 216, 216 - low, r - 10, edge) + rr(21, 21, 198, 198 - low, r - 18, c) + (g(F(E(0, 0, 22, 12), "#fff", .8), 60, 50, 1, -28) + F(E(95, 38, 7.5), "#fff", .8) if gloss else ""), x, y)
    s += fat("#ffb52e", "#ffe08a", "#d9801a", 10, 50, 22, False) + fat("#8a55ea", "#b991ff", "#5a2fae", 270, 40, 18, True) + fat("#ffb52e", "#ffe08a", "#d9801a", 530, 44, 20, True) + rr(790, 980, 160, 160, 79, "#ffffff")
    # RANK UP in the hero detail and any thick button that cannot be used now, at (10, 1230)
    s += fat("#5ccb3f", "#a5f08a", "#33862a", 10, 50, 22, False, 1230) + fat("#8089ab", "#b4bbd6", "#565e80", 270, 50, 22, False, 1230)
    # hero cards (HeroCard.cs), D2 + R1 of heroes5_lab.py and T3a of team2_lab.py, 1.5 texels per canvas unit again. Row at 1490: the signs of the roles and the filter "All";
    # white pieces that are tinted in the game: card, its line, the edge and the tag of a picked card, the disc behind the open filter. Row at 1650: the blue pill, the strip under the stars, the arrow of a loss
    sword = P((0, -56), (11, -42), (11, 10), (-11, 10), (-11, -42)) + P((-27, 16), (27, 16), (27, 27), (-27, 27)) + P((-6, 32), (6, 32), (6, 50), (-6, 50))      # blade, guard and grip apart, so that it stays a sword when small
    sign = dict(t="M0,-40 C14,-30 26,-28 36,-28 V-2 C36,22 18,36 0,44 C-18,36 -36,22 -36,-2 V-28 C-26,-28 -14,-30 0,-40Z", a=sword, s=star(4, 46, 17))
    for i, (n, c) in enumerate(dict(t="#4a94ee", a="#f2b32e", s="#9a62e4", all="#36b0d8").items()):
        k = 62 * 1.16 / 100; q = F(E(0, 0, 62), INK) + F(E(0, 0, 52), dark(c, .72)) + F(E(0, -3.7, 48.4), c)
        if n in sign: q += g(F(sign[n], INK, .35), 0, 4, k, 40 if n == "a" else 0) + g(F(sign[n], "#ffffff") + L(sign[n], "#ffffff", 2 if n == "a" else 6), 0, -1.2, k * .95, 40 if n == "a" else 0)
        s += g(q, 74 + i * 138, 1554)
    s += rr(562, 1490, 112, 112, 36, "#ffffff") + L(R(690, 1496, 100, 100, 33), "#ffffff", 9.5) + L(R(822, 1508, 104, 104, 40), INK, 28.5) + L(R(822, 1508, 104, 104, 40), "#ffffff", 15) + rr(960, 1490, 75, 75, 24, INK) + rr(969, 1499, 57, 57, 16, "#ffffff") + F(E(1112, 1554, 62), "#ffffff")
    s += rr(10, 1650, 160, 120, 57, INK) + rr(22, 1662, 136, 96, 46, "#2a66b8") + rr(22, 1662, 136, 81, 46, "#8cc4ff") + rr(31, 1671, 118, 63, 38, "#4a9af5")
    s += F(P((190, 1665), (472, 1650), (472, 1719), (190, 1719)), "#ffffff") + g(S(Q.arrow_d(), "#ff6b78", "#7a1626", 8, (-6, -7)), 556, 1714, 1.2)
    s += rr(640, 1650, 160, 108, 37, INK) + rr(649, 1659, 142, 90, 30, "#33862a") + rr(649, 1659, 142, 76.5, 30, "#a5f08a") + rr(656.5, 1666.5, 127, 61.5, 24, "#5ccb3f")      # the price of a pack in the Shop
    OUT.append((s, 1280, 1790, "UI/home_atlas.png"))
if "shop" in part:      # 6 packs of diamonds above 6 of gold, 1.5 texels per canvas unit; ShopPage.cs cuts the same grid
    w, h, ox, oy = shop_art.CELL
    OUT.append(("".join(clip(R(i * w * 1.5, j * h * 1.5, w * 1.5, h * 1.5, 0), g(f(), (i * w + ox) * 1.5, (j * h + oy) * 1.5, 1.5)) for j, q in enumerate((shop_art.PD2, shop_art.PG2)) for i, f in enumerate(q)), w * 9, h * 3, "Shop/packs.png"))
if "meta" in part:
    sheets = []; x = y = 0; cells = ""
    for i, n in enumerate(Q.small_names):
        cells += g(Q.I[n], i % 5 * 16 + 8, i // 5 * 16 + 8, .138); sheets.append(dict(name="s/" + n, file="small", fw=14, fh=14, fps=0, loop=False, px=0, py=0, frames=[dict(x=i % 5 * 16 + 1, y=i // 5 * 16 + 1, w=14, h=14, ox=0, oy=0)]))
    add("Meta/small.png", 80, 64, cells)
    # the Jester's machine, 236 x 322: arch of lamps, three reels at (38, 111) 52 x 74 every 54, lamps at y 206, mouth at (118, 256)
    red, rd = "#e23c4a", "#8a1428"
    m = S(R(30, 292, 176, 24, 8), "#5a4ab8", "#1c1540", 3.4, (0, -5)) + S(R(44, 306, 30, 14, 5), GOLD, GOLD_D, 3, (0, -3)) + S(R(162, 306, 30, 14, 5), GOLD, GOLD_D, 3, (0, -3))
    m += S("M14,104 C14,56 60,34 118,34 C176,34 222,56 222,104Z", "#5a3fc0", INK, 4, (0, 0), inner="".join(F(P((118, 110), (118 + 130 * math.cos(a), 110 + 130 * math.sin(a)), (118 + 130 * math.cos(a + .16), 110 + 130 * math.sin(a + .16))), "#7a5fe0") for a in [math.pi + k * .322 for k in range(10)])) + L("M14,104 C14,56 60,34 118,34 C176,34 222,56 222,104", INK, 12) + L("M14,104 C14,56 60,34 118,34 C176,34 222,56 222,104", GOLD, 6.4)
    m += S(R(16, 98, 204, 200, 14), red, INK, 4, (-6, 0), rd, inner=F(R(16, 98, 204, 6, 0), "#ff8a80")) + "".join(S(P((x, y0 - 9), (x + 6, y0), (x, y0 + 9), (x - 6, y0)), c, "#3a1050", 2.2, (-1, -1.4)) for x in (27, 209) for y0, c in ((122, GOLD), (146, "#a66cf0"), (170, GOLD), (194, "#a66cf0"), (218, GOLD), (242, "#a66cf0"), (266, GOLD)))
    m += rr(32, 105, 172, 86, 9, INK) + rr(34.4, 107.4, 167.2, 81.2, 7.4, GOLD) + rr(36, 109, 164, 78, 6, INK) + "".join(rr(38 + 54 * i, 111, 52, 74, 4, "#fff4dc") for i in range(3)) + "".join(S(E(x, y0, 5), GOLD, GOLD_D, 2.4, (-1, -1.4)) for x in (33, 203) for y0 in (106, 190))
    m += rr(36, 197, 164, 18, 9, INK) + rr(38, 199, 160, 14, 7, "#4a1428") + "".join(F(E(46.5 + 16 * k, 206.5, 5), "#2a0a18") + F(E(46.5 + 16 * k, 206.5, 3.8), "#7c3048") for k in range(10))
    m += S(R(42, 226, 26, 54, 7), "#8d9bc8", "#262c48", 3, (0, -4)) + F(E(55, 246, 5), INK) + F(P((52, 246), (58, 246), (60, 262), (50, 262)), INK) + S(R(168, 226, 26, 54, 7), "#8d9bc8", "#262c48", 3, (0, -4), inner="".join(F(R(172, q, 18, 3.4, 1.7), "#4a5684") for q in (236, 245, 254, 263)))
    m += S("M78,284 V244 Q78,222 100,222 H136 Q158,222 158,244 V284Z", GOLD, GOLD_D, 3.4, (0, -4)) + S("M85,278 V247 Q85,229 102,229 H134 Q151,229 151,247 V278Z", "#24123c", INK, 3, (0, 0), inner="".join(F(P((x, 226), (x + 11, 226), (x + 5.5, 239)), "#fff") for x in range(85, 150, 11)) + "".join(F(P((x, 281), (x + 11, 281), (x + 5.5, 270)), "#fff") for x in range(85, 150, 11)))
    m += g(Q.JOKERFACE(), 118, 29, .285)
    add("Meta/gacha_machine.png", 236, 322, m); sheets.append(dict(name="machine", file="gacha_machine", fw=236, fh=322, fps=0, loop=False, px=0, py=0, frames=[dict(x=0, y=0, w=236, h=322, ox=0, oy=0)]))
    (TMP).mkdir(exist_ok=True); (TMP / "meta_ui.json").write_text(json.dumps(sheets))

if flt: OUT = [o for o in OUT if any(f in o[3] for f in flt)]
seen = {}
for s, w, h, p in OUT: seen.setdefault((s, w, h), []).append(p)
ims = render(list(seen), workers=4)
for (key, ps), im in zip(seen.items(), ims):
    for p in ps: save(pad4(im), ART / p)
print(len(OUT), "files,", len(ims), "drawings")
if __name__ == "__main__" and "sheet" in sys.argv:
    contact(ims, 14, 130, 130, sys.argv[-1], (108, 112, 160))
