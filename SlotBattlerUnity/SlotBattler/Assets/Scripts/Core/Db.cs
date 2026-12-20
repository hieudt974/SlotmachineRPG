using System;
using System.Collections.Generic;
using UnityEngine;

namespace SB
{
    public enum Role { Tanker, Attacker, Support }
    public enum EnemyType { Normal, Elite, Boss }
    public enum WaveType { Normal, Elite, Boss }
    public enum Rarity { Common, Uncommon, Rare, Legendary }

    public class HeroDef
    {
        public string id, name, sprite;
        public int diamondValue;      // 1500 = common pool, 6000 = rare pool
        public Role role;
        public bool melee;
        public float atk, hp, amr, aspd, range, skillCd, moveSpd;
        public string skillName, skillDesc, star1Desc;
        public bool IsRare => diamondValue >= 6000;
    }

    public class EnemyDef
    {
        public string id, name, sprite;
        public EnemyType type;
        public bool melee;
        public string role;           // Melee, Brute, Ranged, Assassin, Swarmer
        public float atk, hp, amr, aspd, speed, range, skillCd, ccRes = 1f;
        public string skill;          // enemy skill id (see EnemySkills)
        public float spawnShieldPct;  // A1
        public float knockbackChance; // D1
        public float scale = 1f;
        public float weight;          // level-design weight, computed
    }

    public class CampDef
    {
        public int index;             // 1-based
        public string name, theme;
        public int waves;
        public string[] slots;        // normal enemy ids A..E
        public string[] elites;       // elite ids in block order
        public string boss;           // may be null
        public float coef;            // camp stat coefficient
        public int recCp;
        public int totalGold;
    }

    public class CardDef
    {
        public string id, name, desc, art;
        public Rarity rarity;
        public int maxPick = 1;
    }

    /// Static game data transcribed from the GDD workbook ([SM] Slot Machine Master.xlsx).
    public static class Db
    {
        // ---------------- Tier (Hero Design, section 6) ----------------
        public const int MaxTier = 7;
        public static readonly string[] TierName = { "", "Recruit", "Squire", "Knight I", "Knight II", "Commander I", "Commander II", "Warlord" };
        public static readonly float[] TierCoef = { 0, 1f, 2.5f, 5.8f, 12.3f, 25f, 57f, 121f };
        /// Selling a hero gives back half a base spin, doubled per tier.
        public static int SellPrice(int tier) => 50 * (1 << (tier - 1));
        /// A freshly summoned hero only has its basic attack: merging unlocks the skill, then the passive.
        public const int SkillTier = 2, PassiveTier = 3;
        /// Higher tiers are drawn bigger so they stand out from fresh recruits.
        public static float TierScale(int tier) => 1f + 0.12f * (tier - 1);

        // ---------------- Slot machine config (GDD update: marginal spin price, flat weights, pity) ----------------
        /// The n-th paid spin of a wave costs 100 + 50(n - 1) Gold; the price is back to 100 on the next wave.
        public const int SpinCostBase = 100, SpinCostStep = 50;
        public static int SpinCostAt(int paidSpinsThisWave) => SpinCostBase + SpinCostStep * paidSpinsThisWave;
        /// Every cell shows one of the 5 heroes with the same chance (20% each), then turns into a Joker with this chance.
        public const float JokerChance = 0.015f;
        public const int NudgePerWave = 1, GoldenCrestRefunds = 2;
        /// Gold of a wave: base, + a win bonus, + up to 20 for a fast battle, + up to 10 for keeping the heroes alive.
        public const int WaveGoldBase = 400, WaveGoldWin = 100, WaveGoldSpeedMax = 20, WaveGoldKeepMax = 10;
        public const float SpeedBonusFullTime = 15f, SpeedBonusZeroTime = 45f;
        /// Essence (card rerolls): 1 per cleared wave, +3 at wave 5, +5 at wave 10.
        public const int EssencePerWave = 1, RerollCost = 1;
        public static int EssenceMilestone(int wave) => wave == 5 ? 3 : wave == 10 ? 5 : 0;
        /// Heroes on the field. At the limit the slot machine is closed until a merge or a sale frees a place.
        public const int UnitLimit = 5;
        public const float FirstReelStop = 0.2f, ReelStopInterval = 0.1f, AnticipationDelay = 0.25f;

        // ---------------- Battle config (Battle Logic) ----------------
        public const float WallY = -6.5f, FieldTop = 14f, FieldHalfW = 5.5f;
        public const float EngageY = 7.5f;     // heroes only walk up to enemies that came below this line
        /// Heroes stand anywhere inside this zone (free drag and drop). New heroes land on the row of their role.
        public const float ZoneXMin = -4.7f, ZoneXMax = 4.7f, ZoneYMin = -4.4f, ZoneYMax = 3.2f;
        public static readonly float[] RowY = { 2.3f, -0.65f, -3.6f }; // Tanker, Attacker, Support
        public const float UnitSpacing = 1.5f;
        public const float RadiusNormal = 0.3f, RadiusElite = 0.45f, RadiusBoss = 0.7f;
        public const float AutoSpeedNormal = 25f, AutoSpeedElite = 35f, AutoSpeedMult = 1.3f;
        public const float OvertimeTime = 50f, OvertimeDmgMult = 3f, OvertimeHealMult = 0.05f;
        public const float BatchInterval = 6f, FirstBatchTime = 0.1f, FirstEliteTime = 1.5f, EliteBossTime = 4f;
        public const float SpawnEffectTime = 0.2f;
        public const float DrPerArmor = 0.001f, DrCap = 0.75f, CdrCap = 0.5f;
        public const int WallHp = 1000;
        public const int EnergyPerRun = 5, EnergyMax = 30, EnergyRegenSec = 300;
        public const int MaxCampAvailable = 7;

        // ---------------- Heroes (Heroes DOC) ----------------
        public static readonly List<HeroDef> Heroes = new List<HeroDef>();
        static readonly Dictionary<string, HeroDef> heroById = new Dictionary<string, HeroDef>();
        public static readonly string[] StarterDeck = { "H_FLAGMAN", "H_COMBO", "H_SPLASH", "H_LASERBEAM", "H_RADIANCE" };

        static void H(string id, string name, string sprite, int dv, Role role, bool melee, float atk, float hp, float amr, float aspd, float range, float cd, float move,
            string skillName, string skillDesc, string star1)
        {
            var h = new HeroDef { id = id, name = name, sprite = sprite, diamondValue = dv, role = role, melee = melee, atk = atk, hp = hp, amr = amr, aspd = aspd, range = range, skillCd = cd / 1000f, moveSpd = move, skillName = skillName, skillDesc = skillDesc, star1Desc = star1 };
            Heroes.Add(h); heroById[id] = h;
        }
        public static HeroDef Hero(string id) => heroById.TryGetValue(id, out var h) ? h : Heroes[0];

        // ---------------- Enemies (Enemies List) ----------------
        public static readonly Dictionary<string, EnemyDef> Enemies = new Dictionary<string, EnemyDef>();
        static EnemyDef E(string id, string name, EnemyType type, bool melee, string role, float atk, float hp, float amr, float aspd, float speed, float range, float cd = 0, string skill = null)
        {
            var e = new EnemyDef { id = id, name = name, sprite = id, type = type, melee = melee, role = role, atk = atk, hp = hp, amr = amr, aspd = aspd, speed = speed, range = range, skillCd = cd / 1000f, skill = skill };
            if (type != EnemyType.Normal) e.ccRes = 0.66f;
            Enemies[id] = e;
            return e;
        }
        public static EnemyDef Enemy(string id) => Enemies[id];

        // ---------------- Campaign ----------------
        public static readonly List<CampDef> Camps = new List<CampDef>();
        public static CampDef Camp(int index) => Camps[Mathf.Clamp(index, 1, Camps.Count) - 1];
        public static float WaveCoef(int wave) => Mathf.Pow(1f + Balance.WaveStep * (wave - 1), Balance.WavePow);

        /// Camp reward (meta gold) of a wave: Gold(w) = ROUND(2T(w+n) / (n(3n+1))), the last wave takes the remainder.
        public static int WaveGold(CampDef c, int wave)
        {
            int n = c.waves; float T = c.totalGold;
            if (wave < n) return Mathf.RoundToInt(2f * T * (wave + n) / (n * (3f * n + 1)));
            int sum = 0;
            for (int w = 1; w < n; w++) sum += Mathf.RoundToInt(2f * T * (w + n) / (n * (3f * n + 1)));
            return Mathf.Max(0, c.totalGold - sum);
        }

        public static WaveType TypeOfWave(CampDef c, int wave)
        {
            if (wave == c.waves) return c.boss != null ? WaveType.Boss : WaveType.Elite;
            if (c.waves == 8) return wave == 4 ? WaveType.Elite : WaveType.Normal;
            return wave % 5 == 0 ? WaveType.Elite : WaveType.Normal;
        }

        /// Which elite id appears on this wave (block order).
        public static string EliteOfWave(CampDef c, int wave)
        {
            int block = c.waves == 8 ? 0 : (wave - 1) / 5;
            return c.elites[Mathf.Clamp(block, 0, c.elites.Length - 1)];
        }

        // ---------------- Level Design (few enemies per wave, one letter = one enemy of camp slot A..D) ----------------
        // Elite / boss waves add their elite or boss on top of the escort listed here.
        static readonly string[] Waves8 = { "A", "AAA", "AABB", "AB", "AABBC", "AABBCC", "AAABBBCC", "ABC" };
        static readonly string[] Waves10 = { "A", "AAA", "AAB", "AABB", "AA", "AABBC", "AAABBC", "AABBCC", "AAABBCC", "ABC" };
        static readonly string[] Waves15 =
        {
            "A", "AAA", "AAB", "AABB", "AA", "AABBC", "AABCC", "AABBCC", "AABBCCD", "ABC",
            "AABBCDD", "AABBCCDD", "AAABBCCDD", "AAABBBCCDD", "ABCD",
        };
        /// Normal enemies of a wave, in spawn order.
        public static List<EnemyDef> WaveEnemies(CampDef c, int wave)
        {
            var tpl = c.waves == 8 ? Waves8 : c.waves == 10 ? Waves10 : Waves15;
            string s = tpl[Mathf.Clamp(wave - 1, 0, tpl.Length - 1)];
            var list = new List<EnemyDef>();
            foreach (char ch in s) list.Add(Enemy(c.slots[Mathf.Min(ch - 'A', c.slots.Length - 1)]));
            return list;
        }

        // ---------------- Roguelike cards (Wave Roguelike) ----------------
        public static readonly List<CardDef> Cards = new List<CardDef>();
        static readonly Dictionary<string, CardDef> cardById = new Dictionary<string, CardDef>();
        static void C(string id, string name, Rarity r, string desc, string art = null)
        {
            var c = new CardDef { id = id, name = name, rarity = r, desc = desc, art = art ?? id };
            Cards.Add(c); cardById[id] = c;
        }
        public static CardDef Card(string id) => cardById.TryGetValue(id, out var c) ? c : null;
        /// Chance of each card of an offer: Common, Uncommon, Rare, Legendary.
        public static readonly float[] RarityRate = { 0.55f, 0.30f, 0.13f, 0.02f };
        public const int LegendaryPity = 10;

        // ---------------- Hero upgrade (Hero Design) ----------------
        public static float LevelMult(int level) => 1f + 0.32f * (level - 1);
        public static float StarMult(int star) => 1f + 0.2f * star;
        public static int LevelGold(int level) => Mathf.Max(200, 1000 * (level - 10));
        public static int LevelToken(int level) => Mathf.Max(1, Mathf.RoundToInt(level * level / 28f));
        public static bool NeedsBreakthrough(int level) => level % 10 == 9;
        public static int BreakthroughCost(int level)
        {
            int i = level / 10; // 9 -> 0
            int[] t = { 10, 20, 30, 40, 50, 60, 80, 100, 120, 150 };
            return t[Mathf.Clamp(i, 0, 9)];
        }
        public const int MaxStar = 16;
        static readonly int[] StarCap = { 40, 50, 50, 50, 50, 50, 60, 60, 70, 70, 70, 80, 80, 90, 90, 90, 100 };
        static readonly int[] StarSoul = { 0, 1, 0, 1, 0, 2, 3, 0, 4, 0, 5, 5, 6, 7, 8, 9, 10 };
        static readonly int[] StarMedal = { 0, 0, 10, 0, 15, 0, 0, 30, 0, 60, 0, 90, 120, 150, 180, 200, 250 };
        public static int LevelCap(int star) => StarCap[Mathf.Clamp(star, 0, 16)];
        /// Cost to go from star-1 to star.
        public static int EvolveSoul(int toStar) => StarSoul[Mathf.Clamp(toStar, 0, 16)];
        public static int EvolveMedal(int toStar) => StarMedal[Mathf.Clamp(toStar, 0, 16)];

        /// CP Hero = 120 * m_level * m_rank * (0.3 f_atk + 0.3 f_hp + S f_skill) with neutral secondary stats.
        public static int HeroCp(int level, int star)
        {
            float s = star >= 1 ? 0.52f : 0.4f;
            return Mathf.RoundToInt(120f * LevelMult(level) * StarMult(star) * (0.3f + 0.3f + s));
        }

        static Db() { Build(); }

        static void Build()
        {
            // id, name, sprite, value, role, melee, atk, hp, amr, aspd, range, cd(ms), move
            H("H_FLAGMAN", "Banner Guard", "hero_banner_guard", 1500, Role.Tanker, true, 75, 550, 34.4f, 75, 1.25f, 8500, 3f,
                "Guardian Banner", "Shields self for 20% of max HP and nearby allies for 10% of own max HP, for 3s.", "Starts each battle with 50% cooldown charged.");
            H("H_COMBO", "Whirl Axe", "hero_whirl_axe", 1500, Role.Attacker, true, 118, 442, 27.6f, 50, 1.25f, 3500, 2.75f,
                "Whirling Axe", "Spins the axe, dealing 150% ATK to enemies around.", "+25% spin radius.");
            H("H_SPLASH", "Blastcap", "hero_blastcap", 1500, Role.Attacker, false, 150, 409, 25.6f, 50, 6f, 5000, 2.5f,
                "Bomb Toss", "Throws a bomb dealing 200% ATK to all enemies in the blast.", "+25% blast radius.");
            H("H_LASERBEAM", "Prism Caster", "hero_prism_caster", 1500, Role.Attacker, false, 150, 450, 28.1f, 50, 6.5f, 6000, 2.25f,
                "Scorching Beam", "Charges, then fires a beam for 2s, dealing 20% ATK every 0.1s to all enemies in it.", "+25% beam radius.");
            H("H_RADIANCE", "Dawn Mystic", "hero_dawn_mystic", 1500, Role.Support, false, 94, 436, 27.3f, 50, 5f, 6000, 2.75f,
                "Sunlight", "Calls sunlight for 4s: every 0.5s deals 30% ATK to enemies and heals allies in the area for 20% ATK.", "+2s sunlight duration.");
            H("H_SLOW", "Frost Matron", "hero_frost_matron", 1500, Role.Support, false, 99, 357, 22.3f, 50, 6.5f, 7500, 2.5f,
                "Ice Orb", "Fires an ice orb that shatters into shards, each dealing 200% damage and stunning for 1.2s.", "Enemies hit by the skill are slowed by 50% for 3s.");
            H("H_DEVOURER", "Gulp Ooze", "hero_gulp_ooze", 1500, Role.Tanker, true, 67, 495, 30.9f, 50, 1.25f, 6000, 3f,
                "Devour", "Swallows 1 enemy and heals 5% max HP (Elite/Boss: deals 200% damage). Each cast: +1% max HP.", "Heals 2.5% max HP every 5s.");
            H("H_ASSASSIN", "Veilknife", "hero_veilknife", 1500, Role.Attacker, true, 112, 375, 23.4f, 75, 1.5f, 5500, 3f,
                "Assassinate", "Dashes to the enemy with the lowest max HP, instantly deals 200% ATK, then stealths for 1.5s.", "+50% ATK while in stealth.");
            H("H_SPLASHPOTION", "Vial Tosser", "hero_vial_tosser", 1500, Role.Support, false, 105, 417, 26.1f, 50, 5f, 6000, 2.75f,
                "Potion Toss", "Throws a potion healing the 2 lowest-HP allies for 100% ATK, then deals 100% ATK to enemies nearby.", "Healed allies recover an extra 10% ATK per second for 3s.");
            H("H_ZEUS", "Storm Colossus", "hero_storm_colossus", 6000, Role.Attacker, false, 144, 393, 24.6f, 50, 6f, 6000, 2.5f,
                "Thunder Strike", "Strikes random enemies with lightning 3 times, each dealing 80% ATK in an area.", "+20% ATK for 5s after a kill.");
            H("H_POSEIDON", "Tidebreaker", "hero_tidebreaker", 6000, Role.Tanker, true, 64, 603, 37.7f, 50, 1.25f, 7000, 3f,
                "Raging Wave", "Summons a wave that knocks enemies back, dealing 250% ATK.", "The wave pushes farther and slows by 50% for 3s.");
            H("H_MISSILE", "Spark Sage", "hero_spark_sage", 6000, Role.Attacker, false, 151, 374, 23.4f, 50, 5.5f, 5500, 2.5f,
                "Spark Shower", "Fires 10 sparks, each dealing 40% ATK (repeat hits on the same target deal 50%).", "Each cast: +6% spark damage (up to 4 times).");

            // id, name, type, melee, role, atk, hp, amr, aspd, speed, range, cd(ms), skill
            E("mon_melee_basic", "Soldier", EnemyType.Normal, true, "Melee", 19.5f, 375, 23.4f, 50, 2f, 1.25f);
            E("mon_melee_shield", "Shield Soldier", EnemyType.Normal, true, "Melee", 39f, 469, 29.3f, 50, 2.5f, 1.25f).spawnShieldPct = 1f;
            E("mon_melee_spear", "Spear Soldier", EnemyType.Normal, true, "Melee", 17.5f, 375, 23.4f, 50, 1.75f, 2f).knockbackChance = 0.1f;
            E("mon_ranger_bow", "Archer", EnemyType.Normal, false, "Ranged", 19.5f, 281, 17.6f, 50, 1.75f, 4f);
            E("mon_wolf_basic", "Wolf", EnemyType.Normal, true, "Swarmer", 9.7f, 188, 11.8f, 100, 4f, 1.25f);
            E("mon_thief_dagger", "Dagger Thief", EnemyType.Normal, true, "Assassin", 19.5f, 263, 16.4f, 50, 3f, 1.25f);
            E("mon_elite_giant", "Elite Giant", EnemyType.Elite, true, "Brute", 43.8f, 6773, 423.3f, 50, 2f, 1.25f, 7500, "stomp");
            E("mon_elite_spear", "Elite Spearman", EnemyType.Elite, true, "Brute", 43.8f, 6773, 423.3f, 50, 2.5f, 3f, 4500, "thrust");
            E("mon_elite_crossbow", "Elite Crossbowman", EnemyType.Elite, false, "Ranged", 36f, 6773, 423.3f, 75, 2f, 6.25f, 4500, "heavy_bolt");
            E("mon_elite_knockback", "Elite Sweeping Warrior", EnemyType.Elite, true, "Brute", 43.8f, 6773, 423.3f, 50, 2f, 1.25f, 6000, "sweep");
            E("mon_elite_shield1", "Elite Healing Shield", EnemyType.Elite, true, "Brute", 34.1f, 7875, 492.2f, 50, 2.5f, 1.25f, 8000, "heal_slam");
            E("mon_elite_thief", "Elite Assassin", EnemyType.Elite, true, "Assassin", 35.1f, 6095, 380.9f, 75, 2f, 1.25f, 9500, "blink");
            E("mon_boss_spear", "Boss Spearman", EnemyType.Boss, true, "Brute", 56.5f, 11340, 708.8f, 50, 2.5f, 4f, 4500, "boss_thrust").scale = 1.95f;
            E("mon_boss_knockback", "Boss Sweeping Warrior", EnemyType.Boss, true, "Brute", 56.5f, 11340, 708.8f, 50, 2f, 3.5f, 7500, "boss_sweep").scale = 1.95f;
            E("mon_boss_thief", "Boss Assassin", EnemyType.Boss, true, "Assassin", 39.4f, 10206, 637.9f, 75, 2f, 3.5f, 8500, "boss_blink").scale = 1.95f;
            E("mon_boss_giant", "Boss Giant", EnemyType.Boss, true, "Brute", 56.5f, 11340, 708.8f, 50, 2f, 3.5f, 8000, "boss_stomp").scale = 1.95f;

            // Level-design weight = SQRT(EHP rel * DPS rel) * K role * K mechanic, relative to mon_melee_basic.
            var basic = Enemies["mon_melee_basic"];
            float baseDps = basic.atk * basic.aspd;
            foreach (var e in Enemies.Values)
            {
                if (e.type != EnemyType.Normal) { e.weight = e.type == EnemyType.Elite ? 6.4f : 9.2f; continue; }
                float ehp = e.hp / basic.hp * (1f + e.spawnShieldPct);
                float dps = Mathf.Max(0.5f, e.atk * e.aspd / baseDps);
                float k = e.role == "Ranged" ? 2f : e.role == "Assassin" ? 1.5f : e.role == "Swarmer" ? 0.9f : e.role == "Brute" ? 1.2f : 1f;
                if (e.knockbackChance > 0) k *= 1.05f;
                e.weight = Mathf.Sqrt(ehp * dps) * Mathf.Min(2.5f, k);
            }

            // Campaign (Enemies Campaign Arrange + Campaign Design). Rec CP -> coef = ROUND(RecCP*6/11/100, 2)
            int[] rec = { 165, 169, 172, 174, 184, 204, 237 };
            int gold = 600;
            void AddCamp(string name, string theme, int waves, string[] slots, string[] elites, string boss)
            {
                int idx = Camps.Count + 1;
                if (idx > 1) gold += 3 * waves; // Gold(c) = Gold(c-1) + K * waves, K = 3
                Camps.Add(new CampDef
                {
                    index = idx, name = name, theme = theme, waves = waves, slots = slots, elites = elites, boss = boss,
                    recCp = rec[idx - 1], coef = Mathf.Round(rec[idx - 1] * 6f / 11f) / 100f, totalGold = gold
                });
            }
            AddCamp("Border Meadow", "bg_meadow", 10, new[] { "mon_melee_basic", "mon_melee_spear", "mon_melee_shield" }, new[] { "mon_elite_spear", "mon_elite_giant" }, null);
            AddCamp("Greenwood Edge", "bg_meadow", 10, new[] { "mon_melee_shield", "mon_ranger_bow", "mon_melee_spear" }, new[] { "mon_elite_knockback", "mon_elite_crossbow" }, null);
            AddCamp("Sand Canyon", "bg_desert", 15, new[] { "mon_melee_spear", "mon_ranger_bow", "mon_melee_shield", "mon_melee_basic" }, new[] { "mon_elite_spear", "mon_elite_crossbow" }, "mon_boss_spear");
            AddCamp("Red Rock Hills", "bg_desert", 15, new[] { "mon_melee_shield", "mon_ranger_bow", "mon_melee_basic", "mon_melee_spear" }, new[] { "mon_elite_giant", "mon_elite_knockback" }, "mon_boss_knockback");
            AddCamp("Howling Woods", "bg_darkwood", 15, new[] { "mon_melee_basic", "mon_ranger_bow", "mon_wolf_basic", "mon_melee_spear" }, new[] { "mon_elite_crossbow", "mon_elite_shield1" }, "mon_boss_spear");
            AddCamp("Bandit Hideout", "bg_darkwood", 15, new[] { "mon_melee_spear", "mon_wolf_basic", "mon_ranger_bow", "mon_thief_dagger" }, new[] { "mon_elite_spear", "mon_elite_thief" }, "mon_boss_thief");
            AddCamp("Giant's Fortress", "bg_darkwood", 8, new[] { "mon_melee_basic", "mon_ranger_bow", "mon_wolf_basic" }, new[] { "mon_elite_giant" }, "mon_boss_giant");

            // Roguelike cards: every card acts on the slot machine or the run economy, none buffs heroes directly.
            C("slot_twisted_bell", "Twisted Bell", Rarity.Common, "If the first spin of a wave misses, the reels spin again once for free", "rlt_loaded_dice");
            C("slot_double_ledger", "Double Ledger", Rarity.Common, "Once per spin: the cells of a winning line are cleared and new symbols drop in", "rlt_chain_reaction");
            C("slot_ban_stamp", "Ban Stamp", Rarity.Common, "Each wave, ban 1 hero from the reels", "rlt_narrow_reels");
            C("slot_x2", "X2", Rarity.Common, "Before a spin, pay 200 extra gold: every line of that spin summons twice", "rlt_jackpot_engine");
            C("slot_echo_mirror", "Echo Mirror", Rarity.Common, "A miss that shows 4 or more of the same hero gives 1 Essence", "rlt_reel_resonance");
            C("slot_greedy_tail", "Greedy Tail", Rarity.Common, "If the 3rd spin of a wave misses, the reels spin again for free, up to 2 times", "rlt_oiled_gears");
            C("slot_old_crown", "Old Crown", Rarity.Common, "Pick a hero: its symbol shows up 5% more often", "rlt_favored_hero");
            C("slot_spare_battery", "Spare Battery", Rarity.Common, "A Nudge that makes no line comes back after your next spin", "rlt_spare_pin");
            C("slot_twin_cherries", "Twin Cherries", Rarity.Uncommon, "If the first spin of a wave misses, the first column is copied onto the last one", "rlt_crossroads");
            C("slot_joker_seed", "Joker Seed", Rarity.Uncommon, "Every cell has +1.5% chance to be a Joker", "rlt_lucky_joker");
            C("slot_torn_note", "Torn Note", Rarity.Uncommon, "Every 6th spin shows at least 1 Joker", "rlt_lucky_joker");
            C("slot_rewind_clock", "Rewind Clock", Rarity.Uncommon, "After a miss, the next spin costs 25 gold less", "rlt_sundial");
            C("slot_copycap", "Copycap", Rarity.Uncommon, "After a miss, if a row starts and ends with the same symbol, its middle cell is replaced to match", "rlt_gilded_pin");
            C("slot_echo_lantern", "Echo Lantern", Rarity.Uncommon, "Hitting the same hero as your previous hit summons 1 more", "rlt_storm_charm");
            C("slot_witch_torch", "Witch's Torch", Rarity.Uncommon, "The first hit of a wave spins the cells outside the line again (Jokers stay)", "rlt_patience_candle");
            C("slot_chalice", "Chalice of Greed", Rarity.Uncommon, "Each spin that hits stores 100 gold (max 300), paid when the wave is won. A miss empties it", "rlt_piggy_bank");
            C("slot_gold_tooth", "Gold Tooth", Rarity.Uncommon, "The first hit of a wave makes your next spin free", "rlt_consolation_prize");
            C("slot_black_note", "Black Note", Rarity.Rare, "The first spin of each wave shows at least 1 Joker", "rlt_wild_heart");
            C("slot_resonant_anvil", "Resonant Anvil", Rarity.Rare, "Hitting a hero that shows on 4 or more cells summons 1 more", "rlt_whetstone");
            C("slot_crooked_fang", "Crooked Fang", Rarity.Rare, "After a miss, tap a cell to swap it with the center", "rlt_heart_lock");
            C("slot_magic_lamp", "Magic Lamp", Rarity.Rare, "Once per wave, after a miss: if one Nudge would make a line, it happens for free", "rlt_steady_hand");
            C("slot_clover", "Four-Leaf Clover", Rarity.Rare, "Each wave a cell holds a clover: lines through it summon 2 more", "rlt_center_stage");
            C("slot_rebound_axis", "Rebound Axis", Rarity.Rare, "+1 Nudge each wave", "rlt_precision_reels");
            C("slot_wildcard", "Wildcard", Rarity.Legendary, "Every cell has +2% chance to be a Joker. Lines made with a Joker summon 1 more", "rlt_wild_heart");
            C("slot_golden_lever", "Golden Lever", Rarity.Legendary, "Every 5th spin is golden: its heroes arrive 1 Tier higher", "rlt_golden_lever");
            C("slot_golden_crest", "Golden Crest", Rarity.Legendary, "A Nudge that makes a line costs no charge (twice per wave)", "rlt_master_locksmith");
        }
    }
}
