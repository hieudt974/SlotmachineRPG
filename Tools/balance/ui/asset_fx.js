'use strict';
// Which effects, projectiles and sounds belong to which attack or skill, for the page "Asset". Read by hand from BattleSim.cs, BattleSkills.cs and
// BattleTraits.cs, so keep it in step with them: `node Tools/balance/check_fx.js` compares the two.

/// v: Art/Vfx, p: Art/Props, s: Audio, u: a summon, c: drawn by code, without a file. @hit, @proj, @self: of the monster itself.
const FX = {
  hero: {      // [basic attack, trait]
    H_KNIGHT: ['v:hit_spark s:hit_melee', ''],
    H_AXE: ['v:hit_spark s:hit_melee', ''],
    H_BLADE: ['v:hit_spark s:hit_melee', ''],
    H_BOW: ['p:arrow p:arrow_leaf v:hit_spark s:hit_arrow', ''],
    H_MAGE: ['p:orb_arcane s:hit_arrow', 'v:blast_arcane_s'],
    H_HOOK: ['p:harpoon v:hit_spark s:hit_melee', ''],
    H_NECRO: ['p:skull_bolt v:hit_spark s:hit_arrow', 'v:magic_circle u:S_SKEL'],
    H_TINK: ['p:gear v:hit_spark s:hit_arrow', 'u:S_TURRET v:smoke_poof s:shield'],
    H_HEAL: ['p:orb_holy v:hit_spark s:hit_arrow', 'v:heal c:Tia_sáng_vàng_nối_tới_đồng_đội s:heal'],
    H_LUCK: ['p:card v:hit_spark s:hit_arrow', 'v:crit_hit'],
  },
  skill: {     // what is missing here has no effect of its own
    shield_bash: 'v:shield_bash v:stun_stars s:hit_heavy', guardian_banner: 'v:banner_ring v:buff_up v:shield_up s:shield', cleave: 'v:cut_steel s:hit_melee',
    sunfall: 'v:sun_ray v:sun_zone v:heal s:skill_cast s:explosion', undying: 'v:blast_holy s:shield',
    whirlwind: 'v:axe_whirl v:hit_spark s:hit_melee', earthsplitter: 'v:ground_slam v:earth_spike v:stun_stars s:hit_heavy', twin_axes: 'v:hit_spark', meteor_axe: 'p:telegraph_circle v:ground_slam v:blast_l s:explosion',
    shadowstep: 'v:shadow_smoke v:hit_spark s:skill_cast s:hit_heavy', deadly_precision: 'v:crit_hit', fan_of_knives: 'p:knife p:knife_venom v:hit_spark', venom: 'v:poison_status',
    phantom_legion: 'v:cast_circle c:Bóng_của_Nyx_ra_đòn v:shadow_cut s:skill_cast s:hit_melee',
    multishot: 'p:arrow p:arrow_leaf p:arrow_frost v:hit_spark s:skill_cast s:hit_arrow', power_shot: 'v:power_aim v:power_muzzle p:arrow_power p:arrow_power_mid p:arrow_power_long v:power_hit s:skill_cast s:hit_arrow s:hit_heavy',
    frost_arrows: 'p:arrow_frost v:slow_status', arrow_rain: 'p:telegraph_circle p:arrow_leaf p:arrow_frost v:hit_spark v:smoke_poof s:skill_cast s:hit_arrow', ricochet: 'p:arrow_leaf p:arrow_frost v:hit_spark s:hit_arrow',
    fireball: 'p:fireball v:blast_m v:burn_status s:skill_cast s:explosion', chain_spark: 'c:Tia_sét_nhảy_giữa_các_quái v:chain_bolt v:chain_bolt_s v:chain_hit s:lightning', frost_nova: 'v:ice_burst v:frost_ground v:freeze_status v:slow_status s:ice',
    arcane_focus: 'p:orb_arcane v:blast_arcane', meteor_storm: 'v:cast_circle p:fireball v:blast_s s:skill_cast s:explosion', astral_beam: 'v:cast_circle v:beam_arcane v:beam_head s:skill_cast',
    reel_in: 'p:harpoon c:Dây_kéo_màu_vàng v:crit_hit v:stun_stars s:hit_heavy', barbed: 'v:bleed_status', tidal_wave: 'v:tide_ring v:slow_status s:skill_cast', anchor_smash: 'v:ground_slam v:stun_stars s:hit_heavy',
    kraken: 'v:sea_circle v:whirlpool u:S_TENTACLE v:water_splash v:stun_stars s:skill_cast s:hit_melee',
    raise_dead: 'v:magic_circle u:S_SKEL s:skill_cast', soul_curse: 'v:curse_status', corpse_blast: 'v:blast_bone s:explosion', bone_colossus: 'v:magic_circle u:S_COLOSSUS s:skill_cast', endless_army: 'v:magic_circle u:S_SKEL',
    flame_turret: 'u:S_FLAMER v:flame_cone v:burn_status', twin_turrets: 'u:S_TURRET', barricade: 'v:ground_slam u:S_WALL s:shield', titan: 'v:ground_slam u:S_TITAN s:hit_heavy', scrap_bombs: 'v:blast_m s:explosion',
    sanctuary: 'p:telegraph_circle v:heal s:heal', purify: 'v:shield_up s:shield', chain_light: 'c:Tia_sáng_vàng_nối_tới_đồng_đội v:heal s:heal', second_dawn: 'v:star_fall v:summon_beam s:shield', judgement: 'v:summon_beam v:heal s:lightning',
    dice_roll: 'p:die v:blast_m v:stun_stars s:explosion', pickpocket: 'v:coin_burst', full_house: 'p:card_royal v:crit_hit s:hit_arrow', wild_card: 'v:buff_up s:skill_cast', jackpot: 'v:coin_burst v:hit_slash v:heal v:stun_stars s:skill_cast',
  },
  summon: {
    S_TURRET: 'p:shell v:hit_spark s:hit_arrow', S_FLAMER: 'v:flame_cone v:burn_status s:explosion', S_WALL: '', S_TITAN: 'v:cut_brass s:hit_melee', S_SKEL: 'v:hit_spark s:hit_melee', S_COLOSSUS: 'v:cut_bone s:hit_melee', S_TENTACLE: '',
  },
  blow: {      // plain attack of the bosses that fight up close
    mon_thorn_boar: 'v:quake_dust s:hit_heavy', mon_fort_king: 'v:quake_ice s:hit_heavy', mon_mire_gnash: 'v:cut_anchor s:hit_heavy', mon_rock_cinderjaw: 'v:cut_fire s:hit_heavy', mon_howl_moonfang: 'v:cut_moon s:hit_heavy',
  },
  foe: {       // skills of elites and bosses
    heal_slam: ['Heal Slam', 'p:telegraph_circle v:@self v:heal s:hit_heavy'], stomp: ['Stomp', 'p:telegraph_circle v:@self v:stun_stars s:hit_heavy'], boss_stomp: ['Stomp', 'p:telegraph_circle v:@self v:stun_stars s:hit_heavy'],
    thrust: ['Thrust', 'c:Vạch_báo_chiêu v:@self s:hit_heavy'], boss_charge: ['Charge', 'c:Vạch_báo_chiêu v:@self v:crit_hit s:hit_heavy'], sweep: ['Sweep', 'p:telegraph_circle v:@self s:hit_heavy'], boss_sweep: ['Sweep', 'p:telegraph_circle v:anchor_spin s:hit_heavy'],
    heavy_bolt: ['Heavy Bolt', 'c:Vạch_báo_chiêu p:@proj v:@self s:hit_heavy'], blink: ['Blink', 'p:telegraph_circle v:smoke_poof v:@self s:hit_heavy'],
    boss_breath: ['Fire Breath', 'p:telegraph_cone v:@self v:burn_status s:explosion'], wail: ['Wail', 'p:telegraph_circle v:@self v:slow_status s:lightning'], barrage: ['Barrage', 'p:telegraph_circle p:@proj v:ground_slam v:@self s:explosion'],
    shaman: ['Rune Shield', 'v:magic_circle v:@self v:shield_up s:shield'], boss_howl: ['Howl', 'v:@self s:skill_cast'], boss_raid: ['Raid', 'p:@proj v:@hit v:@self s:hit_arrow'],
    boss_quake: ['Quake', 'p:telegraph_circle v:@self p:mon_fort_king v:ground_slam v:blast_s v:stun_stars s:hit_heavy s:explosion'],
  },
  common: [
    ['Trạng thái trên người', 'Vòng lặp đè lên unit khi đang dính hiệu ứng.', 'v:poison_status v:burn_status v:bleed_status v:freeze_status v:slow_status v:curse_status v:stun_stars'],
    ['Ra sân và chết', 'Quái, lính triệu hồi xuất hiện hoặc gục.', 'v:smoke_poof s:enemy_die s:hero_die s:battle_start'],
    ['Quái chạm tường', '', 'v:explosion_small s:wall_hit'],
    ['Quái theo bầy được tăng tốc', 'Khi một con khác chết.', 'v:buff_up'],
    ['Đá rơi của camp 7', 'Luật Siege.', 'p:telegraph_circle p:boulder v:ground_slam v:blast_s s:explosion'],
    ['Ghép và lên cấp hero', '', 'v:merge_burst v:level_up s:hero_spawn s:merge s:level_up'],
    ['Ngoài trận', 'Slot, summon, màn thưởng.', 'v:explosion_big v:confetti'],
  ],
};
if (typeof module !== 'undefined') module.exports = { FX };
