using System;
using System.Collections.Generic;
using UnityEngine;

namespace SB
{
    public enum Role { Tanker, Attacker, Support }
    public enum EnemyType { Normal, Elite, Boss }
    public enum WaveType { Normal, Elite, Boss }
    public enum Rarity { Rare, Epic, Legendary }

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

    public class WaveBudget { public WaveType type; public float budget; public float[] pct; }

    public class CardDef
    {
        public string id, name, desc;
        public Rarity rarity;
        public bool isDefault = true, oneTime;
        public int maxPick = 1;
    }

    /// Static game data transcribed from the GDD workbook ([SM] Slot Machine Master.xlsx).
    public static class Db
    {
        // ---------------- Tier (Hero Design, section 6) ----------------
        public const int MaxTier = 7;
        public static readonly string[] TierName = { "", "Recruit", "Squire", "Knight I", "Knight II", "Commander I", "Commander II", "Warlord" };
        public static readonly float[] TierCoef = { 0, 1f, 2.5f, 5.8f, 12.3f, 25f, 57f, 121f };
        public static int SellPrice(int tier) => 3 * (1 << (tier - 1));

        // ---------------- Slot machine config (Slot Machine Logic) ----------------
        public const int SpinCost = 3;
        /// Spin outcomes are drawn from a shuffled bag instead of independent rolls, so luck evens out:
        /// every bag of 10 spins holds exactly these outcomes (6 hits / 4 misses).
        /// 1 = one line, 2 = two lines (may upgrade to 3), -1 = nudge board, -2 = hold board, -3 = plain miss.
        public static readonly int[] SpinBag = { 1, 1, 1, 1, 1, 2, -1, -1, -2, -3 };
        public const float TripleLineRate = 0.2f;   // chance a two-line outcome becomes three lines
        public const int PityMissCount = 2;         // never more than 2 misses in a row
        public const float LineSameHeroRate = 0.3f;
        public const float HeroSymbolWeight = 100f, JokerWeight = 10f;
        public const float PairBonusStep = 0.5f, PairBonusMax = 3f;
        public const int DroughtStart = 4, DroughtForce = 8;
        public const float DroughtStep = 0.25f, DroughtMax = 2f;
        public const int HoldPerWave = 1;
        public const float FirstReelStop = 0.2f, ReelStopInterval = 0.1f, AnticipationDelay = 0.25f;

        // ---------------- Battle config (Battle Logic) ----------------
        public const float WallY = -6.5f, FieldTop = 14f, FieldHalfW = 5.5f;
        public const float EngageY = 7.5f;     // heroes only walk up to enemies that came below this line
        public static readonly float[] GridX = { -2.5f, 0f, 2.5f };
        public static readonly float[] GridY = { 2.3f, -0.65f, -3.6f }; // Front, Middle, Back
        public const float BenchY = -5.45f;
        public const int FieldSlots = 9, BenchSlots = 8;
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
        public static float WaveCoef(int wave) => Mathf.Pow(1.3f, wave - 1);

        // ~5 spins per wave (spin cost 3) now that spins hit ~60% of the time
        static readonly int[] GemNormal = { 9, 13, 13, 13, 26, 13, 13, 13, 13, 26, 13, 13, 13, 13, 26, 13, 13, 13, 13, 26 };
        static readonly int[] Gem8 = { 9, 13, 26, 39, 26, 26, 26, 39 };
        public static int WaveGems(CampDef c, int wave) => c.waves == 8 ? Gem8[Mathf.Clamp(wave - 1, 0, 7)] : GemNormal[Mathf.Clamp(wave - 1, 0, 19)];

        /// Gold(w) = ROUND(2T(w+n) / (n(3n+1))), the last wave takes the remainder.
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

        // ---------------- Level Design budgets ----------------
        static WaveBudget B(WaveType t, float budget, params float[] pct) => new WaveBudget { type = t, budget = budget, pct = pct };
        static readonly WaveBudget[] Budget8 =
        {
            B(WaveType.Normal, 7, 100), B(WaveType.Normal, 9.5f, 100), B(WaveType.Normal, 17, 60, 40), B(WaveType.Elite, 14, 60, 40),
            B(WaveType.Normal, 41, 43, 30, 27), B(WaveType.Normal, 50, 43, 30, 27), B(WaveType.Normal, 65, 43, 30, 27), B(WaveType.Boss, 46, 43, 30, 27),
        };
        static readonly WaveBudget[] Budget15 =
        {
            B(WaveType.Normal, 7, 100), B(WaveType.Normal, 9.5f, 100), B(WaveType.Normal, 9.5f, 100), B(WaveType.Normal, 12, 55, 45), B(WaveType.Elite, 11.5f, 55, 45),
            B(WaveType.Normal, 28.5f, 46, 28, 26), B(WaveType.Normal, 38, 46, 28, 26), B(WaveType.Normal, 36, 46, 28, 26), B(WaveType.Normal, 37.5f, 46, 28, 26), B(WaveType.Elite, 35, 46, 28, 26),
            B(WaveType.Normal, 50, 34, 26, 23, 17), B(WaveType.Normal, 60.5f, 34, 26, 23, 17), B(WaveType.Normal, 60, 34, 26, 23, 17), B(WaveType.Normal, 64.5f, 34, 26, 23, 17), B(WaveType.Boss, 53, 34, 26, 23, 17),
        };
        public static WaveBudget Budget(CampDef c, int wave) => c.waves == 8 ? Budget8[wave - 1] : Budget15[Mathf.Clamp(wave - 1, 0, 14)];

        /// Number of spawn turns: MIN(ROUNDUP(wave / wavesPerStep), maxTurns).
        public static int SpawnTurns(CampDef c, int wave)
        {
            int per = c.waves == 8 ? 2 : 5, max = c.waves == 8 ? 4 : 2;
            return Mathf.Min(Mathf.CeilToInt(wave / (float)per), max);
        }

        // ---------------- Roguelike cards (Wave Roguelike) ----------------
        public static readonly List<CardDef> Cards = new List<CardDef>();
        static readonly Dictionary<string, CardDef> cardById = new Dictionary<string, CardDef>();
        static void C(string id, string name, Rarity r, string desc, int maxPick = 1, bool oneTime = false, bool isDefault = true)
        {
            var c = new CardDef { id = id, name = name, rarity = r, desc = desc, maxPick = maxPick, oneTime = oneTime, isDefault = isDefault };
            Cards.Add(c); cardById[id] = c;
        }
        public static CardDef Card(string id) => cardById.TryGetValue(id, out var c) ? c : null;
        public const float RareRate = 0.84f, EpicRate = 0.15f, LegendaryRate = 0.01f, RarityUpRate = 0.10f;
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
            E("mon_boss_spear", "Boss Spearman", EnemyType.Boss, true, "Brute", 56.5f, 11340, 708.8f, 50, 2.5f, 4f, 4500, "boss_thrust").scale = 1.3f;
            E("mon_boss_knockback", "Boss Sweeping Warrior", EnemyType.Boss, true, "Brute", 56.5f, 11340, 708.8f, 50, 2f, 3.5f, 7500, "boss_sweep").scale = 1.3f;
            E("mon_boss_thief", "Boss Assassin", EnemyType.Boss, true, "Assassin", 39.4f, 10206, 637.9f, 75, 2f, 3.5f, 8500, "boss_blink").scale = 1.3f;
            E("mon_boss_giant", "Boss Giant", EnemyType.Boss, true, "Brute", 56.5f, 11340, 708.8f, 50, 2f, 3.5f, 8000, "boss_stomp").scale = 1.3f;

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

            // Roguelike cards (name_vi / desc_vi from the GDD)
            C("rlt_war_drum", "War Drum", Rarity.Rare, "+10% ATK for the whole team", 99);
            C("rlt_swift_gauntlets", "Swift Gloves", Rarity.Rare, "+15% attack speed for the whole team", 99);
            C("rlt_hearty_stew", "Hearty Stew", Rarity.Rare, "+10% max HP for the whole team", 99);
            C("rlt_iron_buckler", "Small Iron Shield", Rarity.Rare, "+5% damage reduction for the whole team", 99);
            C("rlt_field_promotion", "Field Promotion", Rarity.Epic, "1 random hero below Warlord gains 1 Tier", 2, true);
            C("rlt_whetstone", "Whetstone", Rarity.Epic, "+7% ATK for the whole team after each wave (max 35%)");
            C("rlt_ration_pack", "Field Rations", Rarity.Epic, "+7% max HP for the whole team after each wave (max 35%)");
            C("rlt_drill_manual", "Training Manual", Rarity.Epic, "+10% attack speed for the whole team after each wave (max 50%)");
            C("rlt_fallen_banner", "Martyr's Flag", Rarity.Epic, "Whenever a hero falls, the team gains +15% ATK and max HP until the wave ends");
            C("rlt_brawler_knuckles", "Iron Fist", Rarity.Epic, "+30% basic attack damage for the whole team");
            C("rlt_arcane_tome", "Arcane Tome", Rarity.Epic, "+40% skill damage for the whole team");
            C("rlt_saint_relic", "Holy Relic", Rarity.Epic, "+60% healing and shields created by the whole team");
            C("rlt_healing_spring", "Spring of Renewal", Rarity.Epic, "Every 5s, the team heals 6% max HP");
            C("rlt_avenger_horn", "Horn of Vengeance", Rarity.Epic, "First time a hero falls in a wave: the team heals 20% max HP and gains +30% attack speed");
            C("rlt_sundial", "Sundial", Rarity.Epic, "At the start of each wave, the team's skills are 50% charged");
            C("rlt_squire_oath", "Recruit's Oath", Rarity.Epic, "While the lowest-tier hero on the field is alive, the team gains +40% move and attack speed");
            C("rlt_storm_charm", "Storm Charm", Rarity.Epic, "Every 10s, the team gains +80% attack speed for 5s");
            C("rlt_mana_crystal", "Haste Crystal", Rarity.Epic, "Every 10s, charges 40% of skill cooldown for the whole team");
            C("rlt_lucky_purse", "Lucky Purse", Rarity.Epic, "+25% Gems gained");
            C("rlt_boulder_trap", "Boulder Trap", Rarity.Epic, "Periodically rolls a boulder down the field, knocking enemies back");
            C("rlt_bulwark_plate", "Bulwark Armor", Rarity.Epic, "+50% max HP for Tanker heroes");
            C("rlt_headhunter_mark", "Headhunter's Mark", Rarity.Epic, "After each wave, the hero with the most kills permanently gains +10% ATK and +3% move speed");
            C("rlt_loaded_dice", "Loaded Dice", Rarity.Epic, "The next 2 spins are guaranteed to hit at least 1 line", 2, true);
            C("rlt_war_paint", "War Paint", Rarity.Epic, "+20% ATK and max HP for Attacker heroes");
            C("rlt_martyr_charm", "Martyr's Charm", Rarity.Epic, "When a hero falls, it deals area damage equal to 150% of its max HP to nearby enemies");
            C("rlt_untouched_quiver", "Full Quiver", Rarity.Epic, "Ranged heroes gain +35% ATK until they are first hit in a wave");
            C("rlt_war_chest", "Trophy Chest", Rarity.Epic, "For each Roguelike card owned: +2% ATK and max HP for the whole team");
            C("rlt_laurel_wreath", "Laurel Wreath", Rarity.Epic, "For each wave won: +2% ATK and max HP for the whole team");
            C("rlt_guardian_mantle", "Guardian Cloak", Rarity.Epic, "Ranged heroes gain a shield equal to 200% ATK the first time they are hit in a wave");
            C("rlt_siege_pick", "Siege Pick", Rarity.Epic, "Hitting a shielded enemy: +50% damage for 4s");
            C("rlt_focus_prism", "Focus Prism", Rarity.Epic, "-25% cooldown for Support heroes");
            C("rlt_shard_crimson", "Red Gem Shard", Rarity.Epic, "+20% ATK for the whole team. Collect all 4 gem shards to form the Four-Gem Crown");
            C("rlt_shard_azure", "Blue Gem Shard", Rarity.Epic, "+20% max HP for the whole team. Collect all 4 gem shards to form the Four-Gem Crown");
            C("rlt_shard_verdant", "Green Gem Shard", Rarity.Epic, "+30% attack speed for the whole team. Collect all 4 gem shards to form the Four-Gem Crown");
            C("rlt_shard_violet", "Purple Gem Shard", Rarity.Epic, "-10% cooldown for the whole team. Collect all 4 gem shards to form the Four-Gem Crown");
            C("rlt_four_shard_crown", "Four-Gem Crown", Rarity.Legendary, "+50% ATK and max HP, -30% cooldown, +100% attack speed for the whole team", 1, false, false);
            C("rlt_campfire_pact", "Campfire Pact", Rarity.Epic, "+20% ATK and max HP for the whole team, reduced by 5% each time a hero falls");
            C("rlt_opportunist_blade", "Opportunist's Knife", Rarity.Epic, "+30% damage to enemies with a debuff");
            C("rlt_royal_decree", "Royal Decree", Rarity.Legendary, "1 random hero below Commander II gains 2 Tiers", 2, true);
            C("rlt_golden_lever", "Golden Lever", Rarity.Legendary, "+2 free spins each wave, +25% battle gold gained");
            C("rlt_bloodthirst_blade", "Bloodthirsty Blade", Rarity.Legendary, "On each kill, that hero gains +10% ATK and attack speed (max 100%)");
            C("rlt_champion_cape", "Champion's Cape", Rarity.Legendary, "Each wave, the highest-Tier hero on the field gains +200% ATK and max HP");
            C("rlt_patience_candle", "Candle of Patience", Rarity.Legendary, "After the first 15s of a wave, the team gains +100% ATK and max HP");
            C("rlt_starfall_altar", "Starfall Altar", Rarity.Legendary, "Periodically drops meteors on enemies");
            C("rlt_last_stand_sigil", "Last Stand Seal", Rarity.Legendary, "Last hero standing: +60% damage reduction, +200% attack speed, -60% cooldown");
            C("rlt_chain_of_command", "Commander's Pendant", Rarity.Legendary, "Team gains +ATK and max HP = 3% × total Tiers of heroes on the field");
        }
    }
}
