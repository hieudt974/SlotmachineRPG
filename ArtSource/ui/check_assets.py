"""Verify every contracted UI/Icon/Card/Bg file exists with the stated size. Run: python check_assets.py"""
import os, sys
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from PIL import Image
from pxlib import ART

S = {}
def add(folder, names, size):
    for n in names.replace(',', ' ').split():
        S[(folder, n)] = size

add('UI', 'panel_dark panel_parchment panel_wood panel_inset btn_green btn_blue btn_red btn_yellow btn_grey tab_on tab_off slot_cell slot_cell_hit field_slot tooltip slot_joker', (24, 24))
add('UI', 'bar_bg', (8, 8)); add('UI', 'bar_fill_white', (4, 4)); add('UI', 'bench_slot', (20, 20))
add('UI', 'card_rare card_epic card_legendary', (32, 44)); add('UI', 'badge_red', (10, 10))
add('UI', 'slot_frame', (120, 112)); add('UI', 'slot_lever_up slot_lever_down', (24, 64))
add('UI', 'slot_lock', (16, 16)); add('UI', 'slot_arrow', (12, 12)); add('UI', 'slot_line', (8, 4))
add('Icons', 'gold diamond energy gem token_upgrade token_break key_summon medal_tanker medal_attacker medal_support soul '
    'role_tanker role_attacker role_support lock check clock gift scroll calendar skull skull_elite skull_boss speed1 speed2 '
    'pause gear home helmet bag swords heart wall arrow_up plus close refresh info mail', (16, 16))
add('Icons', 'star_silver star_gold star_plat', (8, 8))
add('Icons', 'chest_closed chest_open hand patrol', (24, 24))
add('Cards', 'rlt_war_drum rlt_swift_gauntlets rlt_hearty_stew rlt_iron_buckler rlt_field_promotion rlt_whetstone rlt_ration_pack '
    'rlt_drill_manual rlt_fallen_banner rlt_brawler_knuckles rlt_arcane_tome rlt_saint_relic rlt_healing_spring rlt_avenger_horn '
    'rlt_sundial rlt_squire_oath rlt_storm_charm rlt_mana_crystal rlt_lucky_purse rlt_boulder_trap rlt_bulwark_plate '
    'rlt_headhunter_mark rlt_loaded_dice rlt_war_paint rlt_martyr_charm rlt_untouched_quiver rlt_war_chest rlt_laurel_wreath '
    'rlt_guardian_mantle rlt_siege_pick rlt_focus_prism rlt_shard_crimson rlt_shard_azure rlt_shard_verdant rlt_shard_violet '
    'rlt_four_shard_crown rlt_campfire_pact rlt_opportunist_blade rlt_royal_decree rlt_golden_lever rlt_bloodthirst_blade '
    'rlt_champion_cape rlt_patience_candle rlt_starfall_altar rlt_last_stand_sigil rlt_chain_of_command card_generic', (20, 20))
add('Bg', 'bg_meadow bg_desert bg_darkwood bg_home', (216, 480)); add('Bg', 'wall', (216, 40)); add('Bg', 'bg_slot', (216, 240))

bad = 0
per = {}
for (folder, n), size in S.items():
    p = os.path.join(ART, folder, n + '.png')
    if not os.path.exists(p):
        print('MISSING', folder, n); bad += 1; continue
    im = Image.open(p)
    if im.size != size or im.mode != 'RGBA':
        print('BAD', folder, n, im.size, im.mode, 'expected', size); bad += 1
    per[folder] = per.get(folder, 0) + 1
# slot_frame window contract: nine transparent 28px holes inside x=14..104, y=12..102
import numpy as np
a = np.asarray(Image.open(os.path.join(ART, 'UI', 'slot_frame.png')))
for r in range(3):
    for c in range(3):
        x, y = 15 + c * 30, 13 + r * 30
        if a[y:y + 28, x:x + 28, 3].max() != 0:
            print('BAD slot_frame hole', r, c); bad += 1
if (a[:, :, 3] == 0).sum() != 9 * 28 * 28 + 4 * 1:
    print('note: slot_frame transparent px =', int((a[:, :, 3] == 0).sum()))
extra = []
for folder in ('UI', 'Icons', 'Cards', 'Bg'):
    for f in os.listdir(os.path.join(ART, folder)):
        if f.endswith('.png') and (folder, f[:-4]) not in S:
            extra.append(folder + '/' + f)
print('checked', len(S), 'files;', per, '; problems:', bad, '; extra pngs:', extra)
