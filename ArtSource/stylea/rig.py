"""Moves the approved part stacks. A unit is a list of (map, x, y[, outline]) parts from back to front; RIG gives every part a role:

B body: feet step, the rows above the hips breathe     H fixed to the head     T fixed to the torso     G fixed to the ground
C plume, tail, hair: bends away from its joint         D cape: swings below its top edge                L R wings, joint on the inner side
W weapon, turns around the grip     F front hand, follows the grip     O off hand or shield     K bow string (redrawn)
E near arm, A far arm: punch, swipe, slam      N small things that float around     S glints

Attack frames: 0 is the wind-up the game holds while a skill is cast, 1 the top of the swing, 2 the contact (Unit.StrikeAt), 3 follow-through, 4 5 recovery.
"""
import math
from PIL import Image
from pal import C, OUT, rows, compose

# id: roles, attack, colours of the smear or glow (dark, mid, light), options
RIG = {
 'hero_knight_f1': ('CBOW', 'slash', 'ghw'), 'hero_knight_f2': ('CBOW', 'slash', 'ghw'), 'hero_knight_f3': ('DCBOW', 'slash', 'ylw'), 'hero_knight_f4': ('LRCBOWSSSSS', 'slash', 'ylw'),
 'hero_axe_f1': ('BOW', 'heavy', 'ghw'), 'hero_axe_f2': ('HHBOW', 'heavy', 'ghw'), 'hero_axe_f3': ('DBOW', 'heavy', 'ghw'), 'hero_axe_f4': ('DHHBOWSSSSS', 'heavy', 'oyl'),
 'hero_blade_f1': ('CBOW', 'slash', 'Vvw'), 'hero_blade_f2': ('CCBOW', 'slash', 'xAw'), 'hero_blade_f3': ('CBW', 'slash', 'xAw'), 'hero_blade_f4': ('CHBW', 'slash', 'puU'),
 'hero_bow_f1': ('CCBWK', 'bow', 'fFw'), 'hero_bow_f2': ('CCTBWK', 'bow', 'fFw'), 'hero_bow_f3': ('CHBWKF', 'bow', 'yFw'), 'hero_bow_f4': ('LRCHHBWKFSSSSS', 'bow', 'xAw'),
 'hero_mage_f1': ('BOW', 'cast', 'Ttw'), 'hero_mage_f2': ('BOW', 'cast', 'Ttw'), 'hero_mage_f3': ('BOW', 'cast', 'puw'), 'hero_mage_f4': ('TBTNNWNSSSSS', 'cast', 'taw'),
 'hero_hook_f1': ('CBOW', 'thrust', 'ghw'), 'hero_hook_f2': ('BHOW', 'thrust', 'ghw'), 'hero_hook_f3': ('CCBOW', 'heavy', 'ghw'), 'hero_hook_f4': ('HTBOWSSSSS', 'thrust', 'Yyl'),
 'hero_necro_f1': ('BOW', 'cast', 'Jjw'), 'hero_necro_f2': ('HHCBOW', 'cast', 'Jjw'), 'hero_necro_f3': ('HDBOW', 'cast', 'JjH'), 'hero_necro_f4': ('HHDBOWSSSSS', 'slash', 'JjH'),
 'hero_tink_f1': ('CBOW', 'slash', 'ghw'), 'hero_tink_f2': ('CBOW', 'slash', 'ghw'), 'hero_tink_f3': ('CBW', 'slash', 'ghw'), 'hero_tink_f4': ('TBOWSSSSS', 'slash', 'Yyl'),
 'hero_heal_f1': ('BOW', 'cast', 'yll'), 'hero_heal_f2': ('CCBOW', 'cast', 'tll'), 'hero_heal_f3': ('HCBOW', 'cast', 'oyl'), 'hero_heal_f4': ('RLRLRLHCBOWSSSSS', 'cast', 'taw'),
 'hero_luck_f1': ('BOW', 'flick', 'xAw'), 'hero_luck_f2': ('BOW', 'flick', 'xAw'), 'hero_luck_f3': ('BOW', 'flick', 'yAw'), 'hero_luck_f4': ('CCDBNNWNSSSSS', 'cast', 'ryl'),
 'mon_thorn_goblin': ('CCCBW', 'slash', 'ghw'), 'mon_thorn_archer': ('CHBWK', 'bow', 'fFw'), 'mon_thorn_sentry': ('HBOW', 'thrust', 'ghw'), 'mon_thorn_briar': ('B', 'lunge', 'Rrq'),
 'mon_thorn_shroom': ('BHHWF', 'heavy', 'dfF'), 'mon_thorn_boar': ('DBW', 'heavy', 'nmi'),
 'mon_mire_tadling': ('B', 'lunge', 'Jja'), 'mon_mire_shellback': ('THBW', 'slash', 'nmi'), 'mon_mire_dartfly': ('LBW', 'gun', 'fFw'), 'mon_mire_eel': ('CHBW', 'thrust', 'Yyl'),
 'mon_mire_hexer': ('DHBW', 'cast', 'dfF'), 'mon_mire_gnash': ('CCBW', 'heavy', 'ghw'),
 'mon_sand_scarab': ('B', 'lunge', 'Yyl'), 'mon_sand_cactling': ('HBAE', 'punch', 'Rrq'), 'mon_sand_jackal': ('HBW', 'thrust', 'Yyl'), 'mon_sand_mummy': ('CBW', 'throw', 'rql'),
 'mon_sand_golem': ('BHAE', 'slam', 'mil'), 'mon_sand_scorpion': ('ABHE', 'sting', 'Yyl', dict(top=(4, 5))), 'mon_sand_tyrant': ('HBNW', 'cast', 'oyl'),
 'mon_rock_miner': ('CHHBW', 'heavy', 'ghw'), 'mon_rock_blaster': ('CBHWF', 'throw', 'oyl'), 'mon_rock_boulderback': ('BH', 'lunge', 'nmi'), 'mon_rock_bat': ('LRB', 'lunge', 'puU'),
 'mon_rock_geode': ('HTTBAE', 'slam', 'puU'), 'mon_rock_foreman': ('CTHBWF', 'drill', 'ghw'), 'mon_rock_cinderjaw': ('BH', 'bite', 'royl'[1:], dict(top=(3, 5))),
 'mon_howl_wolf': ('CB', 'lunge', 'ghw'), 'mon_howl_owl': ('LRB', 'gust', 'nmi'), 'mon_howl_stump': ('HHBAE', 'punch', 'Ttw'), 'mon_howl_sprout': ('HB', 'lunge', 'dfF'), 'mon_howl_wisp': ('BNN', 'lunge', 'Tta'),
 'mon_howl_banshee': ('CABHHHE', 'wail', 'puU'), 'mon_howl_werewolf': ('ABEHH', 'claw', 'ghw', dict(tail=2)), 'mon_howl_moonfang': ('ABEHHH', 'claw', 'KQw', dict(tail=2)),
 'mon_band_cutthroat': ('CCBW', 'slash', 'ghw'), 'mon_band_crossbow': ('CCBW', 'gun', 'puw'), 'mon_band_barrel': ('CBOW', 'slash', 'nmi'), 'mon_band_looter': ('TBHT', 'lunge', 'Yyl', dict(tail=1)),
 'mon_band_powder': ('CBHHHOWOF', 'throw', 'oyl'), 'mon_band_duelist': ('BCHW', 'slash', 'xAw', dict(tail=1)), 'mon_band_raven': ('TBHH', 'gust', 'puU', dict(wings=(15, 6))),
 'mon_fort_guard': ('HHBOWF', 'thrust', 'ghw', dict(flat=1)), 'mon_fort_thrower': ('BHWF', 'throw', '45h'), 'mon_fort_hammer': ('HHBOW', 'heavy', 'bct'), 'mon_fort_sapper': ('TB', 'lunge', 'oyl'),
 'mon_fort_shaman': ('HHTBOW', 'cast', 'bcw'), 'mon_fort_king': ('DWBFOTTTHH', 'heavy', 'bca'),
 'sum_turret': ('GBWW', 'gun', 'oyl'), 'sum_flamer': ('GCBWW', 'gun', 'royl'[1:]), 'sum_barricade': ('HHHHB', 'lunge', 'nmi'), 'sum_titan': ('TNNBAE', 'slam', 'Yyl'),
 'sum_skeleton': ('BW', 'slash', 'JjH'), 'sum_colossus': ('HHBOFW', 'heavy', 'JjH'), 'sum_tentacle': ('BG', 'whip', 'puU'),
}
BIG = {'mon_thorn_shroom', 'mon_thorn_boar', 'mon_mire_hexer', 'mon_mire_gnash', 'mon_sand_golem', 'mon_sand_scorpion', 'mon_sand_tyrant', 'mon_rock_geode', 'mon_rock_foreman', 'mon_rock_cinderjaw',
       'mon_howl_banshee', 'mon_howl_werewolf', 'mon_howl_moonfang', 'mon_band_powder', 'mon_band_duelist', 'mon_band_raven', 'mon_fort_shaman', 'mon_fort_king'}
FLY = {'mon_mire_dartfly': 5, 'mon_sand_tyrant': 5, 'mon_rock_bat': 7, 'mon_howl_owl': 5, 'mon_howl_wisp': 3, 'mon_howl_banshee': 4, 'mon_band_raven': 3, 'hero_blade_f4': 3, 'hero_mage_f4': 3, 'hero_heal_f4': 2}
SKIN = 'sSM78092123'

# per frame: dx, lift (whole unit), squash (upper body down), then weapon angle, x, y; off hand x, y; arms x, y; head x
Z6 = [0] * 6
ATK = {
 'slash':  dict(dx=[-1, -2, 4, 4, 2, 0], sq=[1, 0, 1, 1, 0, 0], a=[-28, -48, 72, 98, 48, 12], wx=[-1, -1, 1, 1, 1, 0], wy=[-2, -6, -2, 0, 1, 0], ox=[1, 2, -2, -2, -1, 0]),
 'heavy':  dict(dx=[-1, -3, 4, 4, 2, 0], lift=[0, 3, 0, 0, 0, 0], sq=[1, 0, 2, 2, 1, 0], a=[-22, -44, 78, 100, 50, 12], wx=[-1, -1, 1, 1, 1, 0], wy=[-2, -6, -2, 0, 1, 0], ox=[1, 1, -1, -1, 0, 0], oy=[0, -1, 1, 1, 0, 0]),
 'thrust': dict(dx=[-2, -3, 4, 4, 2, 0], sq=[1, 1, 1, 0, 0, 0], a=[55, 78, 90, 90, 55, 14], wx=[-3, -5, 2, 3, 1, 0], wy=[0, 0, 0, 0, 0, 0], ox=[1, 1, -2, -2, -1, 0]),
 'cast':   dict(dx=[-1, -1, 2, 2, 1, 0], sq=[1, 0, 1, 1, 0, 0], a=[-10, -14, 26, 30, 14, 4], wx=[0, 0, 1, 1, 1, 0], wy=[-1, -4, -1, 0, 0, 0], ox=[0, -1, 1, 1, 0, 0], oy=[-1, -4, -1, 0, 0, 0]),
 'flick':  dict(dx=[-1, -2, 3, 3, 1, 0], sq=[1, 0, 1, 0, 0, 0], a=[-30, -50, 40, 55, 25, 6], wx=[-1, -2, 2, 2, 1, 0], wy=[-1, -3, -1, 0, 0, 0], ox=[1, 1, -1, -1, 0, 0]),
 'throw':  dict(dx=[-1, -3, 3, 4, 2, 0], sq=[1, 0, 2, 1, 0, 0], a=[-16, -30, 34, 44, 18, 0], wx=[-2, -4, 4, 4, 2, 0], wy=[-1, -2, 0, 2, 1, 0], ox=[0, 1, -1, -1, 0, 0]),
 'bow':    dict(dx=[0, -1, -1, -1, 0, 0], sq=[1, 1, 0, 0, 1, 0], wx=[1, 2, 1, 1, 0, 0], a=[0, 0, 0, 0, 0, 0]),
 'gun':    dict(dx=[-1, -2, -2, -1, 0, 0], sq=[1, 1, 0, 0, 0, 0], a=[0, -4, 0, 0, 0, 0], wx=[0, 1, -3, -2, -1, 0]),
 'drill':  dict(dx=[-2, -3, 4, 5, 2, 0], sq=[1, 2, 1, 0, 1, 0], a=[-10, -14, 0, 4, 0, 0], wx=[-2, -3, 3, 4, 1, 0], ox=[0] * 6),
 'lunge':  dict(dx=[-2, -4, 6, 5, 2, 0], lift=[0, 2, 2, 0, 0, 0], sq=[1, 0, 0, 1, 1, 0], hx=[-1, 0, 1, 1, 0, 0], a=Z6),
 'bite':   dict(dx=[-2, -4, 5, 5, 2, 0], sq=[1, 1, 0, 1, 0, 0], hx=[-2, -2, 4, 3, 1, 0], hy=[1, -3, 1, 2, 1, 0], a=Z6),
 'sting':  dict(dx=[-1, -3, 4, 4, 2, 0], sq=[1, 0, 1, 1, 0, 0], ex=[-2, -3, 3, 2, 1, 0], ax=[1, 2, 3, 2, 1, 0], ey=[0, -2, 0, 0, 0, 0], a=Z6),
 'punch':  dict(dx=[-1, -3, 4, 4, 2, 0], sq=[1, 1, 0, 0, 0, 0], ex=[-3, -5, 6, 6, 2, 0], ey=[0, -1, -1, 0, 0, 0], ax=[1, 2, -1, -1, 0, 0], a=Z6),
 'slam':   dict(dx=[0, -1, 2, 2, 1, 0], lift=[0, 3, 0, 0, 0, 0], sq=[1, 0, 2, 2, 1, 0], ex=[0, 0, 1, 1, 0, 0], ey=[-3, -7, -1, -1, 0, 0], ax=[0, 0, -1, -1, 0, 0], ay=[-3, -7, -1, -1, 0, 0], a=Z6),
 'claw':   dict(dx=[-2, -4, 6, 6, 3, 0], sq=[1, 2, 0, 1, 1, 0], ex=[-3, -4, 7, 9, 3, 0], ey=[-2, -6, -2, 3, 1, 0], ax=[-2, -3, 2, 1, 1, 0], ay=[-1, -4, 1, 2, 1, 0], hx=[-1, -1, 2, 1, 0, 0], a=Z6),
 'wail':   dict(dx=[-1, -2, 1, 2, 1, 0], sq=[1, 0, 1, 0, 0, 0], ex=[0, 1, 3, 3, 1, 0], ey=[-2, -5, -2, -1, 0, 0], ax=[0, 0, 2, 2, 1, 0], ay=[-3, -7, -4, -3, -1, 0], hx=[-1, -1, 1, 1, 0, 0], a=Z6),
 'gust':   dict(dx=[-1, -3, 3, 3, 1, 0], lift=[1, 3, 0, 0, 0, 0], sq=[0, 0, 0, 0, 0, 0], hx=[-1, -1, 2, 1, 0, 0], a=Z6),
 'whip':   dict(dx=Z6, sq=[1, 0, 1, 1, 0, 0], a=Z6),
}

def cells(part):
    t, ox, oy = part[:3]
    return {(x + ox, y + oy): c for y, r in enumerate(rows(t)) for x, c in enumerate(r) if c not in '. '}
def box(px): xs = [x for x, _ in px]; ys = [y for _, y in px]; return min(xs), min(ys), max(xs), max(ys)
def move(px, dx, dy): return {(x + dx, y + dy): c for (x, y), c in px.items()} if dx or dy else px

def turn(px, deg, cx, cy):
    """Rotates a map around (cx, cy), clockwise. Three Scale2x passes first, so edges stay clean (the RotSprite idea)."""
    if not deg: return px
    x0, y0, x1, y1 = box(px); x0 -= 1; y0 -= 1; w, h = x1 - x0 + 2, y1 - y0 + 2
    g = [[px.get((x + x0, y + y0), '.') for x in range(w)] for y in range(h)]
    for _ in range(3):
        H, W = len(g), len(g[0]); o = [[None] * (W * 2) for _ in range(H * 2)]
        for y in range(H):
            for x in range(W):
                p = g[y][x]; a = g[y - 1][x] if y else p; d = g[y + 1][x] if y < H - 1 else p; c = g[y][x - 1] if x else p; b = g[y][x + 1] if x < W - 1 else p
                e = [p] * 4
                if a != d and c != b: e = [c if c == a else p, b if a == b else p, c if c == d else p, b if d == b else p]
                o[y * 2][x * 2], o[y * 2][x * 2 + 1], o[y * 2 + 1][x * 2], o[y * 2 + 1][x * 2 + 1] = e
        g = o
    r = math.radians(deg); co, si = math.cos(r), math.sin(r); R = int(math.hypot(w, h)) + 2 + int(max(abs(cx - x0), abs(cy - y0), abs(cx - x1), abs(cy - y1)))
    out = {}
    for y in range(int(cy) - R, int(cy) + R + 1):
        for x in range(int(cx) - R, int(cx) + R + 1):
            n = {}
            for q in (-.25, .25):
                for p in (-.25, .25):
                    ux, uy = x + p - cx, y + q - cy; sx, sy = cx + ux * co + uy * si, cy - ux * si + uy * co
                    i, j = int((sx - x0 + .5) * 8), int((sy - y0 + .5) * 8)
                    c = g[j][i] if 0 <= j < len(g) and 0 <= i < len(g[0]) else '.'; n[c] = n.get(c, 0) + 1
            c = max(n, key=lambda k: (n[k], k != '.'))
            if c != '.': out[(x, y)] = c
    return out

def bend(px, amp, side, top=False):
    """Tail, hair or wing: the far end moves by amp pixels, the joint stays. side -1: the joint is at the right edge, 1: at the left.
    top: the piece hangs from its upper edge and swings sideways."""
    if not amp: return px
    x0, y0, x1, y1 = box(px); out = {}
    L = max(1, (y1 - y0) if top else (x1 - x0))
    for (x, y), c in px.items():
        u = (y - y0) / L if top else ((x1 - x) if side < 0 else (x - x0)) / L
        k = round(amp * u ** 1.3); out[(x + k, y) if top else (x, y + k)] = c
    return out

ARM = {'mon_sand_cactling': 'f', 'mon_thorn_sentry': 'd', 'hero_necro_f3': 'p', 'hero_necro_f4': 'Z', 'hero_axe_f1': 'd', 'hero_axe_f2': 'n', 'hero_axe_f3': 'n'}     # sleeve colours that cannot be read off the body
class Unit:
    def __init__(s, uid, parts):
        s.uid = uid; r = RIG[uid]; s.kind, s.hue = r[1], r[2]; s.opt = r[3] if len(r) > 3 else {}
        s.parts = [(role, cells(p), len(p) < 4 or p[3]) for role, p in zip(r[0], parts) if p[0].strip('. \n')] if len(r[0]) >= len(parts) else None
        assert s.parts is not None, (uid, len(parts))
        b = next(p for p in parts if r[0][parts.index(p)] == 'B')
        s.body = cells(b); x0, y0, x1, y1 = box(s.body); w = len(rows(b[0])[0]); w = max(map(len, rows(b[0])))
        s.cx = b[1] + (w - 1) / 2; s.bx = (x0, y0, x1, y1); s.fly = FLY.get(uid, 0)
        s.ground = max(box(c)[3] for _, c, _ in s.parts) + 1     # row of the lowest outline
        if s.opt.get('tail') or s.opt.get('top'):    # welded tails: the middle of the feet is the middle of the unit
            f = [x for (x, y) in s.body if y >= y1 - 1]; s.cx = (min(f) + max(f)) / 2
        elif max(box(c)[2] - box(c)[0] for ro, c, _ in s.parts if ro in 'BHT') > x1 - x0 + 8: s.cx = sum(box(s.body)[::2]) / 2
        # hips and feet
        s.legs = []; n = 0
        if not s.fly and s.kind != 'whip':
            for y in range(y1, y0 + 2, -1):
                if len(s.runs(y)) < 2 or n >= 4: break
                n += 1
        s.hip = y1 - n + 1
        if n:
            for a, b_ in s.runs(y1): s.legs.append((a + b_) / 2)
        s.big = uid in BIG
        g = [c for ro, c, _ in s.parts if ro == 'W']
        s.grip = (0, 0); s.tip = (0, 0)
        if g:
            w = g[-1] if s.kind == 'gun' else g[0]; wb = box(w); skin = [q for q, c in w.items() if c in SKIN and q[1] > wb[1] + (wb[3] - wb[1]) * .35]
            f = [c for ro, c, _ in s.parts if ro == 'F']
            if f and s.kind != 'bow': fb = box(f[0]); s.grip = ((fb[0] + fb[2]) / 2, (fb[1] + fb[3]) / 2) if s.kind != 'throw' else (sum(wb[::2]) / 2, wb[3] + 4)
            elif skin and s.kind != 'throw': s.grip = (sum(q[0] for q in skin) / len(skin), sum(q[1] for q in skin) / len(skin))
            else: s.grip = (sum(wb[::2]) / 2, wb[1] + (wb[3] - wb[1]) * .8)
            if uid in ('hero_necro_f4', 'hero_blade_f4'): y = round(wb[1] + (wb[3] - wb[1]) * .62); r_ = [q[0] for q in w if q[1] == y]; s.grip = (sum(r_) / len(r_), y)
            horizontal = s.kind in ('gun', 'drill') or s.opt.get('flat') or uid == 'mon_band_duelist'
            if horizontal: s.grip = (wb[0] + 1, (wb[1] + wb[3]) / 2) if uid != 'mon_band_duelist' else (wb[0] + 2, wb[3] - 2); s.tip = (wb[2] + 1, wb[1] if uid == 'mon_band_duelist' else (wb[1] + wb[3]) / 2)
            else:
                far = max(w, key=lambda q: math.hypot(q[0] - s.grip[0], q[1] - s.grip[1]) - (8 if q[1] > s.grip[1] else 0)) if s.kind in ('slash', 'heavy') else (sum(wb[::2]) / 2, wb[1] + 2)
                s.tip = far
            s.flatw = horizontal
        else: s.flatw = False
    def runs(s, y):
        xs = sorted(x for (x, q) in s.body if q == y); out = []
        for x in xs:
            if out and x - out[-1][1] <= 1: out[-1][1] = x
            else: out.append([x, x])
        return out

    def torso(s, d, legs):
        """The body with its upper part moved down by d rows (up when negative); legs: per foot (dx, lift)."""
        x0, y0, x1, y1 = s.bx; cut = min(s.hip - 1, y1 - 1); px = {}
        feet = {q: c for q, c in s.body.items() if s.legs and q[1] >= s.hip}
        for (x, y), c in feet.items():
            i = min(range(len(s.legs)), key=lambda k: abs(s.legs[k] - x)); dx, li = legs[i] if legs else (0, 0)
            px[(x + dx, y - li)] = c
        up = {q: c for q, c in s.body.items() if q not in feet}
        for q, c in up.items():
            if q[1] >= cut: px[q] = c
        if d < 0:
            for k in range(-d):
                for (x, y), c in up.items():
                    if y == cut - 1: px[(x, y - k)] = c
        for (x, y), c in up.items():
            if y < cut: px[(x, y + d)] = c
        return px

    def frame(s, clip, i):
        """-> list of (cells, outlined), back to front, plus the free pixels of smears and glows"""
        u = s.uid; sn = [0, 1, 1, 0, -1, -1][i]; cs = [1, 1, 0, -1, -1, 0][i]; atk = clip == 'attack'; walk = clip == 'walk'
        dx = lift = d = hx = hy = 0; a = wx = wy = ox = oy = ex = ey = ax = ay = 0; sway = 0; legs = None; flap = 0; glint = i
        solo = len(s.parts) == 1 or all(r in 'BHT' for r, _, _ in s.parts)
        m = 1.35 if s.big else 1; A = ATK[s.kind]; g = lambda k, big=True: round(A.get(k, Z6)[i] * (m if big else 1))
        if atk:
            dx, lift, d, a = g('dx'), g('lift'), g('sq'), A['a'][i]
            wx, wy, ox, oy, ex, ey, ax, ay, hx, hy = (g(k) for k in ('wx', 'wy', 'ox', 'oy', 'ex', 'ey', 'ax', 'ay', 'hx', 'hy'))
            sway = [1, 2, -3, -2, 1, 0][i]; flap = [-3, -5, 4, 5, 1, 0][i]
            if s.flatw and s.kind not in ('gun', 'drill'): a = [-12, -20, 22, 30, 12, 0][i] if u == 'mon_band_duelist' else 0; wx = [-2, -4, 3, 4, 2, 0][i]; wy = 0
            if s.legs: legs = [(dx + (0 if abs(dx) < 3 else (-1 if n < len(s.legs) / 2 else 1) * (1 if dx > 0 else 0)), 0) for n in range(len(s.legs))]
        elif walk:
            if s.fly: lift = [0, 1, 2, 2, 1, 0][i]; dx = 0; sway = [1, 2, 1, 0, 1, 0][i]; hx = 1 if solo else 0
            elif s.legs:
                d = [0, -1, 0, 0, -1, 0][i]; q = [(2, 0), (0, 0), (-1, 0), (-2, 0), (-1, 1), (1, 1)] if s.bx[2] - s.bx[0] > 17 else [(1, 0), (0, 0), (-1, 0), (-1, 0), (0, 1), (1, 1)]
                k = len(s.legs); legs = [q[(i + 3 * ((n if k > 2 else 1 - n) % 2)) % 6] for n in range(k)]; sway = [0, 1, 1, 0, -1, 0][i] + 1; hx = [0, 0, 0, 1, 1, 1][i] if solo and k > 2 else 0
            else: lift = [0, 1, 3, 2, 0, 0][i]; d = [1, 0, -1, 0, 1, 2][i]; sway = [0, -1, -1, 1, 1, 0][i]
            wx = [1, 0, 0, -1, 0, 0][i]; wy = [0, 0, -1, 0, 0, -1][i]; ox = -wx; oy = [0, -1, 0, 0, 0, -1][i]; ex, ey, ax, ay = [2, 1, -1, -2, -1, 1][i], 0, [-2, -1, 1, 2, 1, -1][i], 0; a = [4, 0, -4, -4, 0, 4][i] if s.kind in ('slash', 'heavy', 'cast') else 0
            flap = [-2, -3, 1, 4, 3, 0][i]
        else:
            if s.fly: lift = [0, 1, 1, 0, -1, -1][i]; d = [0, 0, 0, 1, 0, 0][i] if not solo else 0
            else: d = [0, 0, 1, 1, 1, 0][i]
            if solo and not s.fly: hx = [0, 0, 0, 1, 0, 0][i]; d = [0, -1, 0, 1, 1, 0][i]
            wy = [0, 0, -1, 0, 0, 1][i]; oy = [1, 0, -1, -1, 0, 1][i]; sway = [0, 1, 1, 0, -1, -1][i]; ey, ay = wy, oy; hy = [0, 0, 0, 0, 1, 0][i] if not solo else 0      # the body breathes, the weapon follows a frame late, the other hand two
            flap = [0, -1, -2, -1, 1, 1][i]; a = [0, 0, 4, 4, 0, -4][i] if u == 'mon_fort_thrower' else 0
        out = []; free = {}; H = -lift - s.fly; gx, gy = s.grip
        W = lambda: (dx + wx, H + d + wy)
        if atk and s.kind in ('slash', 'heavy', 'thrust', 'cast'):      # a hammer head lands on the ground, not under it
            low = max([q[1] for r, px, _ in s.parts if r == 'W' for q in turn(px, a, *s.grip)] or [-99]) + H + d + wy; wy -= max(0, low - s.ground)
        parts = s.parts
        if atk and i < 2 and s.kind in ('slash', 'heavy') and not any(r == 'F' for r, _, _ in parts): parts = [p for p in parts if p[0] == 'W'] + [p for p in parts if p[0] != 'W']   # raised behind the head
        for role, px, line in parts:
            if role == 'W' and atk: s.arm(out, dx, H + d, dx + wx, H + d + wy)
            if role == 'G': out.append((px, line)); continue
            if role == 'B':
                q = s.torso(d, [(l[0] - dx, l[1]) for l in legs] if legs else None); q = s.special(q, clip, i, sway, flap, d)
                if solo and hx: q = {(x + (hx if y < (s.bx[1] + s.bx[3]) / 2 else 0), y): c for (x, y), c in sorted(q.items(), key=lambda t: t[0][1])}
                out.append((move(q, dx, H), line))
            elif role in 'HT': k = role == 'H'; out.append((move(px, dx + hx * k, H + d + hy * k), line))
            elif role in 'CD':
                b = box(px); sw = max(-1, min(1, sway)) if min(b[2] - b[0], b[3] - b[1]) < 7 else sway; side = -1 if (b[0] + b[2]) / 2 < s.cx else 1
                out.append((move(bend(px, sw * (-1 if role == 'D' else (1 if side < 0 else -1)), side, role == 'D'), dx, H + d + (0 if role == 'C' or b[3] < s.bx[3] - 1 else -d)), line))
            elif role in 'LR': out.append((move(bend(px, flap, -1 if role == 'L' else 1), dx, H + d), line))
            elif role == 'O': out.append((move(px, dx + ox, H + d + oy), line))
            elif role == 'E' and s.kind == 'punch':
                b = box(px); c = ARM.get(s.uid) or s.body[max((q for q in s.body if q[1] == (b[1] + b[3]) // 2), key=lambda q: q[0])]; a0 = s.bx[2] - 2 + dx; q = {(x, (b[1] + b[3]) // 2 + H + d + k): c for x in range(int(a0), b[0] + dx + ex + 1) for k in (0, 1)}
                if atk and len(q) > 6: out.append((q, True))
                out.append((move(px, dx + ex, H + d + ey), line))
            elif role == 'E': out.append((move(px, dx + ex, H + d + ey), line))
            elif role == 'A': out.append((move(px, dx + ax, H + d + ay), line))
            elif role == 'N': k = [0, 1, 1, 0, -1, -1][(i + (box(px)[0] & 3)) % 6]; out.append((move(px, dx, H + k + (0 if not atk else -(i in (1, 2)))), line))
            elif role == 'S':
                n = box(px)[0] + box(px)[1] * 2
                if (i + n) % 3: out.append((move(px, dx, H - (i + n) % 3 + 1), line))
            elif role == 'F':
                if s.kind == 'bow': k = [3, 5, 1, 0, 0, 0][i] if atk else 0; out.append((move(px, dx - k + 2, H + d), line))
                elif s.kind == 'throw' and u == 'mon_fort_thrower': out.append((move(turn(px, a, *s.shoulder(px)), dx, H + d), line))
                elif s.kind == 'throw': out.append((move(px, dx, H + d), line))
                else: out.append((move(px, *W()), line))
            elif role == 'W':
                if s.kind == 'throw' and atk and i in (2, 3, 4): continue
                piv = s.grip
                if u == 'mon_fort_thrower': f = [c for r, c, _ in s.parts if r == 'F'][0]; out.append((move(turn(px, a, *s.shoulder(f)), dx, H + d), line)); continue
                out.append((move(turn(px, a, *piv), *W()), line))
                if atk: s.effects(free, i, a, dx + wx, H + d + wy)
            elif role == 'K': s.string(out, px, atk, i, dx + wx, H + d + wy, line)
        if atk and s.kind in ('lunge', 'bite', 'sting', 'punch', 'claw', 'slam', 'wail', 'gust', 'whip'): s.strike(free, i, dx, H)
        return out, free
    def arm(s, out, bx, by, wx, wy):
        """a sleeve from the body to the grip, so a stretched weapon never floats"""
        if s.kind in ('bow', 'throw', 'gun', 'drill') or (any(r == 'F' for r, _, _ in s.parts) and not s.flatw): return
        x0, y0, x1, y1 = s.bx; y = min(s.hip - 2, round(s.grip[1])); row = [x for (x, q) in s.body if q == y]
        if not row: return
        a = (max(row) - 1 + bx, y + by); b = (s.grip[0] + wx, s.grip[1] + wy); c = s.body.get((max(row) - 1, y)); c = ARM.get(s.uid) or (s.body[(max(row), y)] if c in 'k' else c); q = {}
        if b[0] - a[0] < 2 and abs(b[1] - a[1]) < 3: return
        for t in range(25):
            x, z = round(a[0] + (b[0] - a[0]) * t / 24), round(a[1] + (b[1] - a[1]) * t / 24); q[(x, z)] = c; q[(x, z + 1)] = c
        out.append((q, True))
    def shoulder(s, px): b = box(px); return (b[0] + 1, b[3] - 1)

    def special(s, q, clip, i, sway, flap, d):
        """tails and wings that are welded to the body"""
        x0, y0, x1, y1 = s.bx; o = s.opt
        if o.get('tail'):     # everything left of the feet
            f = min(s.legs) - 2 if s.legs else x0; L = max(1, f - x0)
            if s.uid == 'mon_band_duelist': f = s.cx - 6; L = f - x0
            am = sway if clip != 'idle' else [0, 1, 1, 0, -1, -1][i]
            q = {((x, y + round(am * ((f - x) / L) ** 1.2)) if x < f and y > y0 + (3 if s.big else 0) else (x, y)): c for (x, y), c in q.items()}
        if o.get('top'):      # a tail that stands up behind the body, upper rows swing
            w, h = o['top']; am = [0, 0, 1, 1, 1, 0][i] if clip == 'idle' else [0, 1, 1, 0, -1, -1][i] if clip == 'walk' else ([-2, -3, 7, 6, 3, 0] if s.kind == 'sting' else [-1, -1, -2, -1, 0, 0])[i]
            yb = y0 + (y1 - y0) * .62; q = {((x + round(am * ((yb - y) / (yb - y0)) ** 1.3), y) if y < yb and (x < s.cx or s.kind == 'sting') and not (s.kind != 'sting' and x > x0 + 9) else (x, y)): c for (x, y), c in q.items()}
        if o.get('wings'):
            w, _ = o['wings']; q = {((x, y + round(flap * max(0, abs(x - s.cx) - 5) / w)) if abs(x - s.cx) > 5 else (x, y)): c for (x, y), c in q.items()}
        if s.kind == 'whip':
            am = {'idle': [0, 1, 2, 1, 0, -1], 'walk': [0, 1, 2, 2, 1, 0], 'attack': [-2, -4, 6, 7, 3, 0]}[clip][i]; h = y1 - y0
            q = {(x + round(am * ((y1 - y) / h) ** 1.6), y + (round(3 * ((y1 - y) / h) ** 3) if clip == 'attack' and i in (2, 3) else 0)): c for (x, y), c in q.items()}
        return q

    def at(s, a, q=None):
        q = q or s.tip; r = math.radians(a); x, y = q[0] - s.grip[0], q[1] - s.grip[1]
        return s.grip[0] + x * math.cos(r) - y * math.sin(r), s.grip[1] + x * math.sin(r) + y * math.cos(r)
    def string(s, out, px, atk, i, dx, dy, line):
        b = box(px); c = next(iter(px.values())); x, m = b[0], (b[1] + b[3]) // 2; p = [3, 5, 0, 0, 0, 0][i] if atk else 0; q = {}
        if atk and i == 2: q = {(x + (1 if abs(y - m) < 3 else 0), y): c for y in range(b[1], b[3] + 1)}
        else:
            for y in range(b[1], b[3] + 1): q[(x - round(p * (1 - abs(y - m) / max(1, (b[3] - b[1]) / 2 + .5))), y)] = c
        out.append((move(q, dx, dy), line))
        if p:
            h = s.hue; ar = {(x - p + k, m): 'm' for k in range(p + 5)}; ar.update({(x - p, m - 1): h[0], (x - p, m + 1): h[0], (x - p + 1, m - 1): h[0], (x - p + 1, m + 1): h[0], (x + 5, m - 1): 'h', (x + 5, m): 'w', (x + 5, m + 1): 'h', (x + 6, m): 'w'})
            out.append((move(ar, dx, dy), True))
    def star(s, free, x, y, r, cols):
        x, y = round(x), round(y)
        for k in range(r, -1, -1):
            c = cols[2] if k <= r * .4 else cols[1] if k <= r * .75 else cols[0]
            for dx, dy in ((k, 0), (-k, 0), (0, k), (0, -k)): free[(x + dx, y + dy)] = c
        if r > 2:
            for dx, dy in ((1, 1), (-1, 1), (1, -1), (-1, -1)): free[(x + dx, y + dy)] = cols[1]
    def effects(s, free, i, a, dx, dy):
        h = s.hue; k = s.kind; gx, gy = s.grip[0] + dx, s.grip[1] + dy
        if k in ('slash', 'heavy') and i in (2, 3):
            R = max(6, math.hypot(s.tip[0] - s.grip[0], s.tip[1] - s.grip[1])) + 1; b = math.degrees(math.atan2(s.tip[1] - s.grip[1], s.tip[0] - s.grip[0]))
            hi = b + a; lo = hi - (118 if i == 2 else 62); th = (R * .42 if i == 2 else R * .2)
            n = int(R * 4)
            for col, f in ((h[0], 1), (h[1], .72), (h[2], .4)):
                for j in range(n + 1):
                    t = j / n; an = math.radians(lo + (hi - lo) * t); w = th * f * math.sin(math.pi * min(1, .1 + t * .72)) if i == 2 else th * f * t
                    for z in range(int(w * 2) + 1): free[(round(gx + math.cos(an) * (R - z / 2)), round(gy + math.sin(an) * (R - z / 2)))] = col
        elif k in ('thrust', 'drill') and i in (2, 3):
            x, y = s.at(a); x += dx; y += dy
            if i == 2: s.star(free, x + 2, y, 3, h)
            for q, l in ((-3, 5), (3, 5)):
                for z in range(l if i == 2 else 3): free[(round(x - 3 - z), round(y + q))] = h[1 if z < 2 else 0]
        elif k == 'cast':
            x, y = s.at(a); x += dx; y += dy; r = [1, 3, 5, 2, 0, 0][i] + (1 if s.big and i < 3 else 0)
            if r > 0: s.star(free, x, y, r, h)
            if i in (2, 3):
                for j in range(6): an = j * 1.047 + .4; q = 6 if i == 2 else 8; free[(round(x + math.cos(an) * q), round(y + math.sin(an) * q))] = h[2 if j % 2 else 1]
        elif k == 'gun' and i in (2, 3): x, y = s.at(0); s.star(free, x + dx + 2, y + dy, 4 if i == 2 else 1, h)
        elif k == 'flick' and i in (2, 3):
            for j in range(3): x = gx + 5 + j * 3 - (i - 2) * 2; free[(round(x), round(gy - 4 + j * 3))] = h[j % 3]; free[(round(x) - 1, round(gy - 4 + j * 3))] = h[0]
    def strike(s, free, i, dx, H):
        h = s.hue; x0, y0, x1, y1 = s.bx; k = s.kind; R = max(box(c)[2] for r, c, _ in s.parts if r in 'BHE') + dx; cy = (y0 + y1) / 2 + H; big = s.big
        if k in ('lunge', 'bite') and i == 2:
            for q in (-3, 0, 3):
                for z in range(4): free[(round(min(box(c)[0] for r, c, _ in s.parts) + dx - 3 - z - abs(q) // 2), round(cy + q))] = h[1 if z < 2 else 0]
        if k in ('punch', 'sting', 'bite') and i == 2: s.star(free, R + (7 if k == 'punch' else 3), cy + (0 if k != 'sting' else 7), 4 if not big else 5, h)
        if k == 'claw' and i in (2, 3):
            L = 13
            for n in range(3):
                for t in range(L if i == 2 else 7):
                    u = t / (L - 1); w = 1 if 2 < t < 10 and i == 2 else 0; x = R + 4 - n * 3 + 3 * math.sin(math.pi * u) - (0 if i == 2 else 1); y = cy - 7 + u * 13 + n + (0 if i == 2 else 5)
                    for z in range(w + 1): free[(round(x - z), round(y))] = h[2 if z == 0 else 1]
        if k == 'slam' and i in (2, 3):
            w = (x1 - x0) / 2 + (7 if i == 2 else 10)
            for sd in (-1, 1):
                for q, (px, py) in enumerate(((0, 0), (1, 0), (2, 0), (1, -1), (0, -1)) if i == 2 else ((0, -1), (2, -2), (1, 0))): free[(round(s.cx + dx + sd * (w + px)), round(y1 - py * -1 - (1 if i == 2 else 2)))] = h[q % 3]
        if k == 'wail' and i in (1, 2, 3):
            r = [0, 4, 8, 12][i]
            for t in range(-9, 10): an = t / 9 * .75; free[(round(s.cx + dx + 7 + r * math.cos(an)), round(y0 + H - 3 + r * math.sin(an)))] = h[2 if i == 2 else 1]
        if k == 'gust' and i in (2, 3):
            for q in range(3):
                for z in range(5 - abs(q - 1)): free[(round(R + 2 + z + (i - 2) * 3), round(cy - 4 + q * 4))] = h[min(2, z // 2)]

def draw(frame, size, org):
    """cells -> image; every outlined part gets its own black line, as in pal.compose"""
    parts, free = frame; im = Image.new('RGBA', size); P = im.load(); W, Hh = size
    def put(x, y, c):
        x += org[0]; y += org[1]
        if 0 <= x < W and 0 <= y < Hh: P[x, y] = c
        else: raise ValueError('outside the canvas')
    for px, line in parts:
        if line:
            for (x, y) in px:
                for q in ((x + 1, y), (x - 1, y), (x, y + 1), (x, y - 1)):
                    if q not in px: put(*q, OUT)
        for (x, y), c in px.items(): put(x, y, C[c])
    for (x, y), c in free.items(): put(x, y, C[c])
    return im
