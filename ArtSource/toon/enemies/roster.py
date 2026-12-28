"""The 40 monsters and elites that show the drawings of 2026-12-29 in the game: which figure, which clip, which size.

The entry of foes.py stays the base: scale, big, gait, attack clip, shadow. Here only what the new figure adds.
`radius`: the hit circle in tiles the game was balanced with (hitboxes.csv of 2026-12-28). `fit` sizes the figure so that its body
keeps this circle (`look`: drawn smaller or larger than that), and build_units.py writes this very radius: new pictures never change the balance. Bosses are not here: boss7.py and bosses.py.
"""
import json
import math
import pathlib

from rig import Pose, idle, attack
from . import band, fort, howl, mire, rock, sand, thorn
from .ekit import CUR

RADIUS = dict(thorn_goblin=0.79, thorn_archer=0.69, thorn_sentry=0.72, thorn_briar=0.62, thorn_shroom=1.08,
          mire_eel=0.72, mire_dartfly=0.6, mire_shellback=0.59, mire_tadling=0.59, mire_hexer=1.15,
          sand_cactling=0.68, sand_mummy=0.61, sand_jackal=0.66, sand_scarab=0.55, sand_golem=0.89,
          sand_scorpion=0.94, rock_miner=0.64, rock_blaster=0.61, rock_boulderback=0.65, rock_bat=0.46,
          rock_foreman=1.04, rock_geode=1.01, howl_wolf=0.56, howl_owl=0.89, howl_stump=0.77,
          howl_sprout=0.55, howl_wisp=0.66, howl_banshee=1.06, howl_werewolf=1.11, band_cutthroat=0.62,
          band_crossbow=0.66, band_barrel=0.65, band_looter=0.64, band_powder=1.21, band_duelist=0.89,
          fort_guard=0.74, fort_thrower=0.64, fort_hammer=0.78, fort_sapper=0.7, fort_shaman=1.22)

LINE = 6.4               # outline in units of the rig, that of the heroes is 7 to 8
_FIT = pathlib.Path(__file__).with_name("fit.json")
FIT = json.loads(_FIT.read_text()) if _FIT.exists() else {}      # height + width of the bodies, measured by fit.py


# ------------------------------------------------------------------ clips of their own: 6 frames, the blow on the third
def _mk(rows):
    return lambda: [Pose(clip="attack", t=i / 6, **r) for i, r in enumerate(rows)]


# the left hand draws the string back, lets go, comes home
DRAW = _mk([dict(sx=1.04, sy=.96, lean=-3, R=(8, -8, 0), L=(66, -18, 0), lag=4, eye="mad"), dict(x=-4, sx=1.07, sy=.94, lean=-6, R=(14, -10, 0), L=(56, -18, 0), lag=8, eye="mad"),
            dict(x=-9, y=-3, sx=.95, sy=1.07, lean=-9, R=(10, -12, -8), L=(20, -22, 0), lag=-12, eye="wow", smear=1), dict(x=-7, sx=.97, sy=1.04, lean=-6, R=(8, -8, -5), L=(8, -12, 0), lag=-8, eye="wow"),
            dict(x=-3, sx=1.03, sy=.97, lean=-2, R=(4, -3, 0), lag=5), dict(lag=2)])
# the crossbow comes down to the target, kicks and goes up again
AIM = _mk([dict(sx=1.05, sy=.95, lean=-3, R=(-6, -4, 48), L=(6, -4, 0), lag=4, eye="mad"), dict(x=-3, sx=1.07, sy=.94, lean=-5, R=(-2, -8, 76), L=(10, -10, 0), lag=7, eye="mad"),
           dict(x=-12, y=-3, sx=.95, sy=1.07, lean=-11, R=(-16, -12, 64), L=(2, -8, 0), lag=-14, eye="wow", smear=1), dict(x=-9, sx=.98, sy=1.03, lean=-7, R=(-10, -10, 70), L=(2, -6, 0), lag=-8, eye="wow"),
           dict(x=-3, sx=1.03, sy=.97, lean=-2, R=(-4, -4, 40), lag=5), dict(R=(0, 0, 10), lag=2)])
# both hands throw what they hold over the head
LOB = _mk([dict(sx=1.1, sy=.88, lean=-4, R=(-2, 10, 0), L=(-2, 10, 0), lag=6, eye="mad"), dict(x=-9, y=-6, sx=.93, sy=1.1, lean=-13, R=(-12, -10, 0), L=(-12, -10, 0), lag=12, eye="mad"),
           dict(x=14, sx=1.1, sy=.92, lean=15, R=(24, 4, 18), L=(18, 2, 18), lag=-16, eye="wow", smear=1, fR=(10, 0, 0)), dict(x=13, sx=1.07, sy=.94, lean=11, R=(20, 16, 24), L=(14, 12, 20), lag=-8, eye="wow", fR=(10, 0, 0)),
           dict(x=6, lean=4, R=(8, 8, 10), L=(6, 8, 8), lag=5, fR=(5, 0, 0)), dict(lag=3)])
# lunge with open claws that snap shut on the hit
SNAP = _mk([dict(x=-10, sx=1.12, sy=.86, lean=-6, R=(12, 4, 14), L=(-12, 4, -14), lag=8, eye="mad"), dict(x=-16, sx=1.16, sy=.82, lean=-9, R=(20, -8, 26), L=(-20, -8, -26), lag=12, eye="mad", mouth=.7),
            dict(x=32, y=-12, sx=1.12, sy=.95, lean=11, R=(-16, 12, -26), L=(22, 12, 26), lag=-18, eye="mad", mouth=1), dict(x=30, y=-4, sx=1.04, sy=1, lean=8, R=(-14, 10, -22), L=(18, 10, 22), lag=-8, eye="mad", mouth=.5),
            dict(x=13, sx=1.05, sy=.95, lean=2, R=(2, 2, 4), L=(-2, 2, -4), lag=6), dict(x=3, sx=.98, sy=1.02, lag=3)])

# He faces the player, so a weapon is raised beside the head, never across the face
SLASH = _mk([dict(x=-7, sx=1.1, sy=.88, lean=-8, R=(6, -14, -4), L=(6, -2, 0), lag=8, eye="mad"), dict(x=-9, y=-7, sx=.93, sy=1.11, lean=-12, R=(10, -52, -26), L=(8, -8, 0), lag=14, eye="mad", mouth=.5),
             dict(x=20, sx=1.13, sy=.9, lean=14, R=(22, 12, 80), L=(-10, -6, 0), lag=-18, eye="mad", mouth=1, smear=.95, fR=(12, 0, 0)), dict(x=22, sx=1.1, sy=.92, lean=12, R=(18, 18, 98), L=(-10, -4, 0), lag=-10, eye="mad", mouth=1, smear=.5, fR=(12, 0, 0)),
             dict(x=11, sx=1.02, sy=.98, lean=6, R=(12, 8, 60), L=(-4, -2, 0), lag=6, fR=(6, 0, 0)), dict(x=2, sx=.98, sy=1.02, lean=-1, R=(2, 0, 16), lag=5)])
THROW = _mk([dict(x=-6, sx=1.08, sy=.9, lean=-8, R=(8, -8, -6), L=(8, -6, 0), lag=8, eye="mad"), dict(x=-9, y=-6, sx=.93, sy=1.1, lean=-14, R=(10, -46, -22), L=(12, -10, 0), lag=14, eye="mad", mouth=.5),
             dict(x=15, sx=1.1, sy=.93, lean=16, R=(28, -10, 40), L=(-10, 0, 0), lag=-18, eye="wow", mouth=1, smear=1, fR=(10, 0, 0)), dict(x=15, sx=1.07, sy=.94, lean=13, R=(22, 8, 50), L=(-8, 0, 0), lag=-8, eye="wow", mouth=.8, smear=.4, fR=(10, 0, 0)),
             dict(x=7, lean=5, R=(8, 4, 20), lag=5, fR=(5, 0, 0)), dict(lag=3, R=(0, 0, 4))])
SLAM = _mk([dict(sx=1.12, sy=.86, R=(6, -10, 6), L=(-6, -10, -6), lag=5, eye="mad"), dict(y=-16, sx=.92, sy=1.13, lean=-3, R=(16, -92, -12), L=(-16, -92, 12), lag=10, eye="mad", mouth=.6),
            dict(x=5, sx=1.2, sy=.8, lean=4, R=(8, 24, 14), L=(-8, 24, -14), lag=-14, eye="mad", mouth=1, smear=.95), dict(x=5, sx=1.15, sy=.86, lean=3, R=(8, 20, 12), L=(-8, 20, -12), lag=-7, eye="mad", mouth=1, smear=.4),
            dict(x=3, sx=.97, sy=1.04, lean=1, R=(4, 2, 4), L=(-4, 2, -4), lag=5), dict(lag=3)])

W = "#ffffff"
UNITS = {
    "thorn_goblin": dict(draw=thorn.goblin, atk=SLASH, trail=(120, 330, W)),
    "thorn_archer": dict(draw=thorn.archer, atk=DRAW, shot=("arrow",)),
    "thorn_sentry": dict(draw=thorn.sentry),
    "thorn_briar": dict(draw=thorn.briar),
    "thorn_shroom": dict(draw=thorn.shroom),
    "mire_eel": dict(draw=mire.eel),
    "mire_dartfly": dict(draw=mire.dartfly, flap=16),
    "mire_shellback": dict(draw=mire.shellback, atk=SLASH, trail=(120, 330, W)),
    "mire_tadling": dict(draw=mire.tadling),
    "mire_hexer": dict(draw=mire.hexer),
    "sand_cactling": dict(draw=sand.cactling),
    "sand_mummy": dict(draw=sand.mummy, atk=LOB, shot=("weapon_pot",), look=.82, top=128),
    "sand_jackal": dict(draw=sand.jackal),
    "sand_scarab": dict(draw=sand.scarab),
    "sand_golem": dict(draw=sand.golem, atk=SLAM),
    "sand_scorpion": dict(draw=sand.scorpion, atk=SNAP, taillag=-1.1, look=.88),
    "rock_miner": dict(draw=rock.miner, atk=SLASH, trail=(150, 360, W)),
    "rock_blaster": dict(draw=rock.blaster, atk=THROW, shot=("weapon_dynamite",)),
    "rock_boulderback": dict(draw=rock.boulderback),
    "rock_bat": dict(draw=rock.bat, flap=24),
    "rock_foreman": dict(draw=rock.foreman, atk="thrust", hold="weapon_drill"),
    "rock_geode": dict(draw=rock.geode, atk=SLAM),
    "howl_wolf": dict(draw=howl.wolf),
    "howl_owl": dict(draw=howl.owl, flap=22, look=.92),
    "howl_stump": dict(draw=howl.stump),
    "howl_sprout": dict(draw=howl.sprout),
    "howl_wisp": dict(draw=howl.wisp),
    "howl_banshee": dict(draw=howl.banshee),
    "howl_werewolf": dict(draw=howl.werewolf, look=.93),
    "band_cutthroat": dict(draw=band.cutthroat, atk=SLASH, trail=(130, 380, W)),
    "band_crossbow": dict(draw=band.crossbow, atk=AIM),
    "band_barrel": dict(draw=band.barrel, atk=SLASH, trail=(150, 360, W)),
    "band_looter": dict(draw=band.looter, atk=SLASH, trail=(100, 230, W)),
    "band_powder": dict(draw=band.powder, atk=THROW, shot=("bomb_R",)),
    "band_duelist": dict(draw=band.duelist),
    "fort_guard": dict(draw=fort.guard),
    "fort_thrower": dict(draw=fort.thrower, atk=THROW, shot=("weapon_boulder",)),
    "fort_hammer": dict(draw=fort.hammer, atk=SLASH, trail=(170, 400, W)),
    "fort_sapper": dict(draw=fort.sapper, atk="bite"),
    "fort_shaman": dict(draw=fort.shaman),
}


def _rest(cfg):
    """places of all layers in the concept pose"""
    if "at" not in cfg:
        CUR.p, CUR.th, CUR.cfg, CUR.bare = None, 1, cfg, False
        f = cfg["draw"]()
        cfg["at"], cfg["ink"] = {q["name"]: q["at"] for q in f.parts}, f.ink
    return cfg["at"]


def figure(cfg, pose, size, bare=False):
    """one frame in concept pixels; size = units of the rig per concept pixel"""
    CUR.at = _rest(cfg)
    CUR.p, CUR.u, CUR.cfg, CUR.bare, CUR.th = pose, 1 / size, cfg, bare, min(1.75, max(1, LINE / (19 * size)))
    s = cfg["draw"]().body()
    CUR.p = None
    return s


def install(H):
    """replaces the drawings of these units in foes.H, everything the game counts with stays"""
    for name, cfg in UNITS.items():
        old = H[name]
        scale = old.get("scale", 1)
        size = RADIUS[name] * 500 / (scale * FIT[name]) * cfg.get("look", 1) if name in FIT else .25
        shw = old.get("shw", 54 * old.get("size", (1, 1))[0])
        u = {k: old[k] for k in ("scale", "big", "heavy", "atk", "gait", "force") if k in old}
        if old.get("gait") == "fly":
            u["fly"] = 1                                  # only for the bobbing: the height is in the drawing
        u.update(R="x", shw=shw, cfg=cfg, fig=size, hit=RADIUS[name])
        if "top" in cfg:
            u["top"] = cfg["top"]                         # the life bar sits above what he lifts
        if "atk" in cfg:
            u["atk"] = cfg["atk"]

        def full(p, me, cfg=cfg, size=size, shw=shw):
            k = 1 - min(.35, -p.y / 160) if p.y < 0 else 1
            sh = "" if me.get("noshadow") else f'<ellipse cx="0" cy="0" rx="{shw * k:.1f}" ry="{14 * k:.1f}" fill="#1d2a38" opacity=".26"/>'
            return sh + f'<g transform="scale({size:.4f})">{figure(cfg, p, size, "R" not in me)}</g>'
        u["full"] = full
        H[name] = u
