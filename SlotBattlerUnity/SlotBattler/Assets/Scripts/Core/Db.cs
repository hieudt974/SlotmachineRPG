using System;
using System.Collections.Generic;
using UnityEngine;

namespace SB
{
    public enum Role { Tanker, Attacker, Support }
    /// The type column of enemies.csv. Decides the size, the place in the wave and which scale of wave_scale.csv counts.
    /// Object: stands on the field, does nothing and does not have to be destroyed to win.
    public enum EnemyType { Normal, Elite, Boss, RaidBoss, Object }
    public enum WaveType { Normal, Elite, Boss }
    public enum Rarity { Common, Uncommon, Rare, Legendary }

    /// One of the two skills offered at an evolution. Active skills run on their own cooldown, the others are always on.
    public class SkillDef
    {
        public string id, name, desc;
        public float cd;                          // seconds, 0 = passive / changed attack
        public bool Active => cd > 0;
        public string Kind => Active ? "ACTIVE  " + cd.ToString("0.#") + "s" : kind;
        public string kind = "PASSIVE";
    }

    public class HeroDef
    {
        public string id, name, title, blurb;
        public string art;                        // sheet name without the form suffix
        public Role role;
        public bool melee;
        public float atk, hp, amr, aspd, range, moveSpd;
        public string proj;                       // projectile of the basic attack (ranged heroes)
        public string[] forms;                    // names of the 4 forms
        public string traitName, traitDesc;       // what makes the hero different from level 1 on
        public int unlock;                        // joins after this many cleared camps (0 = from the start)
        public HeroDef Trait(string name, string desc) { traitName = name; traitDesc = desc; return this; }
        public HeroDef After(int camps) { unlock = camps; return this; }
        public SkillDef[][] skills;               // [evolution 0..2][choice 0..1]
        public string Sprite(int form) => art + "_f" + Mathf.Clamp(form, 1, Db.MaxForm);
        public string sprite => art + "_f1";
    }

    public class EnemyDef
    {
        public string id, name, sprite;
        // ---- enemies.csv (StatConfig.ApplyUnits): the base stats, the same in every camp and wave. The code has no numbers for them, these are neutral ----
        public string group = "";     // faction / biome
        public EnemyType type;
        public float atk, hp = 1f, amr, aspd = 50f, speed = 2f, range = 1.25f, skillCd;
        public float ccRes = 1f;      // share of stuns, slows and knockbacks it takes
        public float spawnShieldPct;  // A1
        public float knockbackChance; // D1
        public float thorns;          // share of melee basic damage thrown back
        public float dodge;           // chance that a basic attack passes through
        public float splash;          // radius of its projectile
        // ---- the rest is written in Db.Build ----
        public bool melee;
        public string role;           // Melee, Brute, Ranged, Assassin, Swarmer
        public string skill;          // enemy skill id (see EnemySkills)
        public float scale = 1f;
        public string hitFx = "hit_spark";
        public string proj = "arrow_thorn"; public float projArc;
        // what the monster is good at: every trait has heroes that answer it
        public bool flying;           // melee heroes deal half damage
        public bool armored;          // basic attacks deal half damage, skills and poison go through
        public bool runner;           // ignores the heroes and runs for the wall
        public bool bomber;           // blows up next to the first hero it meets
        public bool pack;             // gets faster each time another monster falls
        public string splitInto;      // leaves two of these behind
        public bool IsBoss => type == EnemyType.Boss || type == EnemyType.RaidBoss;
        public bool IsBig => type == EnemyType.Elite || IsBoss;

        /// (icon, name, what it does) of every trait, for the campaign page and the enemy sheet.
        public List<string[]> Traits()
        {
            var l = new List<string[]>();
            if (flying) l.Add(new[] { "tr_fly", "Flying", "Melee heroes deal half damage to it." });
            if (armored) l.Add(new[] { "tr_armor", "Armored", "Basic attacks deal half damage. Skills, fire and poison go through." });
            if (thorns > 0) l.Add(new[] { "tr_thorns", "Thorns", "Throws " + Mathf.RoundToInt(thorns * 100) + "% of melee damage back." });
            if (dodge > 0) l.Add(new[] { "tr_dodge", "Ghostly", Mathf.RoundToInt(dodge * 100) + "% of basic attacks pass through it." });
            if (runner) l.Add(new[] { "tr_run", "Runner", "Ignores your heroes and runs for the wall." });
            if (bomber) l.Add(new[] { "tr_bomb", "Bomber", "Blows up next to the first hero it meets." });
            if (pack) l.Add(new[] { "tr_pack", "Pack", "Gets faster each time another monster falls." });
            if (splitInto != null) l.Add(new[] { "tr_split", "Splitter", "Breaks into two small ones when it dies." });
            if (spawnShieldPct > 0) l.Add(new[] { "tr_armor", "Shielded", "Arrives with a shield." });
            if (splash > 0) l.Add(new[] { "tr_bomb", "Splash", "Its shots hit everyone around the target." });
            string sk = SkillText(skill);
            if (sk != null) l.Add(new[] { IsBoss ? "skull_boss" : "skull_elite", "Skill", sk });
            return l;
        }

        static string SkillText(string s)
        {
            switch (s)
            {
                case "stomp": case "boss_stomp": return "Stomps the ground: damage and stun all around.";
                case "thrust": case "boss_thrust": return "Charges a line and throws heroes back.";
                case "boss_charge": return "Runs down a lane and scatters everyone in it.";
                case "sweep": case "boss_sweep": return "Sweeps a wide arc and knocks heroes away.";
                case "heavy_bolt": return "Aims a heavy bolt at the hero furthest away.";
                case "heal_slam": return "Slams the ground and heals.";
                case "blink": case "boss_blink": return "Jumps onto your weakest hero.";
                case "boss_breath": return "Breathes fire in a cone: five hits, and it keeps burning.";
                case "wail": return "Wails: heroes around move and attack 40% slower.";
                case "barrage": return "Throws three bombs at random heroes.";
                case "shaman": return "Heals and shields the other monsters.";
                case "boss_howl": return "Howls: the pack gets faster and two wolves join.";
                case "boss_raid": return "Throws five daggers, vanishes and calls two Looters.";
                case "boss_quake": return "Shakes the ground while boulders fall on your heroes.";
                default: return null;
            }
        }
    }

    public class CampDef
    {
        public int index;             // 1-based
        public string name, theme;
        public int waves;
        public string[] slots;        // normal enemy ids A..E
        public string[] elites;       // elite ids in block order
        public string boss;           // may be null
        public int recCp;
        public string rule, ruleName, ruleDesc;   // what is special about the map (null = nothing)
        public string tip;            // who does well here
        public int totalGold;
        // stat multipliers of this camp (campaigns.csv)
        public float enemyHp = 1f, enemyAtk = 1f, enemyAmr = 1f, heroHp = 1f, heroAtk = 1f, heroAmr = 1f;
        /// The groups of every wave (waves.csv, edited with Tools/balance). null = the built-in templates (Db.Waves8/10/15).
        public List<List<List<EnemyDef>>> plan;
        /// What the base stats are multiplied with in every wave (wave_scale.csv).
        public List<WaveScale> scales = new List<WaveScale>();
        /// Waves whose first spins are helped (spin_rules.csv), by wave.
        public Dictionary<int, SpinRule> spinRules = new Dictionary<int, SpinRule>();
        public WaveScale ScaleOf(int wave) => wave >= 1 && wave <= scales.Count ? scales[wave - 1] : WaveScale.None;
    }

    /// Scaling of one wave (a row of wave_scale.csv): Mon for normal monsters (and objects), Boss for elites, bosses and raid bosses.
    public class WaveScale
    {
        public static readonly WaveScale None = new WaveScale();
        public float hpScaleMon = 1f, atkScaleMon = 1f, hpScaleBoss = 1f, atkScaleBoss = 1f;
        public float Hp(EnemyDef d) => d.IsBig ? hpScaleBoss : hpScaleMon;
        public float Atk(EnemyDef d) => d.IsBig ? atkScaleBoss : atkScaleMon;
    }

    /// A row of spin_rules.csv: at least minHits of the first spins of the wave hit, and a hit summons at most maxUnits heroes (0 = no limit).
    public class SpinRule { public int spins = 1, minHits, maxUnits; }

    /// slot_rules.csv: how often masks show up, what fills the Joker's bar and how long he stays. Neutral here: no mask.
    public class SlotRules
    {
        public float maskChance;                        // per cell
        public int maskNeed = 10, jokerSpins = 3, jokerSeedLess, tornNoteMasks, blackNoteSpins, wildcardMasks;
    }

    /// battle_rules.csv: the hearts of a run and Sudden Death, against battles that drag on. The code has no numbers for it: these are neutral and only make sure that a battle ends.
    public class BattleRules
    {
        public float suddenDeathTime = 60f, suddenDeathDmgMult = 1f, suddenDeathShieldCut, suddenDeathHealCut, suddenDeathRushAfter = 30f;
        public bool suddenDeathIgnoreCC;
        public int hearts = 1;                          // lost waves a run can take
    }

    public class CardDef
    {
        public string id, name, desc, art;
        public Rarity rarity;
        public int maxPick = 1;                   // how many copies one run can hold
        public string upgrades;                   // id of the card it is the better version of: offered only to its owner, and takes its place
    }

    /// Static game data transcribed from the GDD workbook ([SM] Slot Machine Master.xlsx).
    public static class Db
    {
        // ---------------- Unit levels and evolution ----------------
        /// A summoned hero is level 1 and worth the XP of level 1. Absorbing a hero takes over all of its XP (+ SameHeroBonus when it is
        /// the same hero), so nothing is ever lost by feeding. At the levels of EvolveLevel a hero evolves: new look, a stat jump and a choice of 1 of 2 skills.
        /// All numbers come from levels.csv and level_rules.csv (StatConfig.ApplyLevels), edited with Tools/balance. There are none in the code.
        public const int MaxForm = 4;
        public static int MaxLevel => LevelXp.Length;
        public static int SameHeroBonus { get; internal set; }
        /// Levels at which form 2, 3 and 4 begin.
        public static int[] EvolveLevel { get; internal set; }
        /// Growth per level on top of the level before (0.1 = +10%, so low levels add little and high levels a lot), and the stat multiplier of form 1, 2, 3, 4 (index 0 is not used).
        public static float StatPerLevel { get; internal set; }
        public static float[] FormMult { get; internal set; }
        public static int Form(int unitLevel) { int f = 1; foreach (int l in EvolveLevel) if (unitLevel >= l) f++; return f; }
        /// Total XP of level 1, 2, 3 and so on, always rising. As many levels as levels.csv has rows.
        public static int[] LevelXp { get; internal set; }
        public static int XpFor(int unitLevel) => LevelXp[Mathf.Clamp(unitLevel, 1, MaxLevel) - 1];
        public static int LevelOf(int xp) { int l = 1; while (l < MaxLevel && xp >= XpFor(l + 1)) l++; return l; }
        /// Progress to the next level, 0..1 (1 at the cap).
        public static float LevelProgress(int xp) { int l = LevelOf(xp); return l >= MaxLevel ? 1f : (xp - XpFor(l)) / (float)(XpFor(l + 1) - XpFor(l)); }
        public static float UnitMult(int unitLevel) => Mathf.Pow(1f + StatPerLevel, unitLevel - 1) * FormMult[Form(unitLevel)];
        public static int SellPrice(int unitLevel) => 40 + 30 * unitLevel;

        // ---------------- Slot machine config (GDD update: marginal spin price, flat weights, pity) ----------------
        /// The first paid spin of a wave costs 100 Gold and each one after it 50 more, from the 6th on 100 more: 100, 150, 200, 250, 300, 400, 500...
        /// The price is back to 100 on the next wave.
        public const int SpinCostBase = 100, SpinCostStep = 50, SpinCostLateStep = 100, SpinCostLateFrom = 6;
        public static int SpinCostAt(int paidSpinsThisWave) =>
            SpinCostBase + SpinCostStep * paidSpinsThisWave + (SpinCostLateStep - SpinCostStep) * Mathf.Max(0, paidSpinsThisWave + 2 - SpinCostLateFrom);
        /// Jokers, masks and the Joker's bar: slot_rules.csv. Every other cell shows one of the 5 heroes with the same chance.
        public static SlotRules Slot = new SlotRules();
        /// Free tools: every wave comes with one Nudge (a column one step down) and one Bomb (blows up a symbol).
        public const int NudgePerWave = 1, BombPerWave = 1;
        /// The Bomb (and the card that needs it) is locked in the camps before this one.
        public const int BombUnlockCamp = 3;
        public static bool NeedsBomb(CardDef c) => c.id == "slot_powder_keg";
        /// Gold of the first wave: exactly enough for this many paid spins (100 + 150 + 200 = 450).
        public const int StartSpins = 3, StartGold = StartSpins * SpinCostBase + StartSpins * (StartSpins - 1) / 2 * SpinCostStep;
        /// Gold of every later wave: base, + a win bonus, + up to 20 for a fast battle (all of it up to 20 s, nothing from 60 s on).
        public const int WaveGoldBase = 400, WaveGoldWin = 100, WaveGoldSpeedMax = 20;
        public const float SpeedBonusFullTime = 20f, SpeedBonusZeroTime = 60f;
        /// Essence buys the cards of an offer and rerolls it: a fixed income per cleared wave, more for an elite wave,
        /// nothing for the last one (no cards follow it).
        public static int EssencePerWave = 4, EssenceElite = 3;
        public static int EssenceOf(CampDef c, int wave) =>
            wave >= c.waves ? 0 : EssencePerWave + (TypeOfWave(c, wave) == WaveType.Elite ? EssenceElite : 0);
        /// Price of a card by rarity: Common, Uncommon, Rare, Legendary.
        public static int[] CardPrices = { 2, 3, 5, 8 };
        public static int CardPrice(CardDef c) => CardPrices[(int)c.rarity];
        /// The first reroll of an offer costs the base price, every further one of the same offer 1 more; the next offer starts over.
        public static int RerollCostBase = 1;
        public const int RerollCostStep = 1;
        public static int RerollCostAt(int rerollsThisOffer) => RerollCostBase + RerollCostStep * rerollsThisOffer;
        /// Heroes on the field. At the limit the slot machine is closed until an absorb or a sale frees a place.
        public const int UnitLimit = 6;
        public const float FirstReelStop = 0.2f, ReelStopInterval = 0.1f, AnticipationDelay = 0.25f;

        // ---------------- Battle config (Battle Logic) ----------------
        public const float WallY = -6.5f, FieldTop = 10f, FieldHalfW = 5.5f, EliteHalfW = 4.8f, BossHalfW = 3.1f;
        /// The lowest line the top bar covers on a 9:16 screen in battle.
        public const float ViewTop = 13.5f;
        /// The top edge of a 9:16 screen in battle. Elites and bosses come in from EdgeGap above it, so not even the ring at their feet shows.
        public const float ViewEdge = 15.4f, EdgeGap = 0.6f;
        /// How fast elites and bosses walk from there down to their line (SpawnY), in tiles per second. Nobody waits long for them.
        public const float BigMarchSpeed = 5f;
        /// Where an enemy enters (elites and bosses: where they start to fight). The camera shows 24 tiles on a 9:16 screen and the HUD covers the top two, so the feet are
        /// placed low enough for the whole body and its bar to be seen: the drawn bosses are up to 5 tiles tall.
        public static float SpawnY(EnemyDef d) => d.IsBoss ? FieldTop - 2.8f : d.IsBig ? FieldTop - 0.6f : d.type == EnemyType.Object ? ObjectY : FieldTop;
        /// Objects stand here from the start, well below the line of EngageY.
        public const float ObjectY = 6f;
        public const float DiveY = 5f;         // Shadowstep waits until an enemy is this deep (or has stopped to fight)
        public const float EngageY = FieldTop - 2.7f;     // heroes charge as soon as monsters appear, but stop at this line and let those still above it come (higher = the fight is closer to the spawn line)
        public const float MarchY = EngageY - 1f;      // a turret does not count enemies above this line as out of its reach: they are still marching in
        /// Heroes stand anywhere inside this zone (free drag and drop). New heroes land on the row of their role.
        public const float ZoneXMin = -4.7f, ZoneXMax = 4.7f, ZoneYMin = -4.4f, ZoneYMax = 3.2f;
        public static readonly float[] RowY = { 2.3f, -0.65f, -3.6f }; // Tanker, Attacker, Support
        public const float UnitSpacing = 1.5f;
        /// Hit circle of every unit sheet: height of its middle above the feet and radius, in tiles (Config/hitboxes.csv). RadiusNormal.. are only for the reach of plain attacks.
        public static readonly Dictionary<string, Vector2> HitBoxes = new Dictionary<string, Vector2>();
        /// Where the orb of a staff is while its hero keeps a spell going, seen from the feet, looking to the right (hitboxes.csv too).
        public static readonly Dictionary<string, Vector2> Staffs = new Dictionary<string, Vector2>();
        public const float RadiusNormal = 0.3f, RadiusElite = 0.45f, RadiusBoss = 0.7f;
        /// Half width kept free for the drawn body, so neighbours do not cover each other (the radius above is for hits).
        public const float BodySmall = 0.6f, BodyHero = 0.75f, BodyNormal = 0.85f, BodyElite = 1.05f, BodyBoss = 1.3f;
        public const float AutoSpeedNormal = 35f, AutoSpeedElite = 45f, AutoSpeedMult = 1.3f;
        public static BattleRules Rules { get; internal set; } = new BattleRules();
        public const float FirstGroupTime = 0.1f, GroupMinGap = 1f;
        /// The next group of a wave comes after this long, or as soon as only this share of the last one is left. Later waves press harder.
        public static float GroupInterval(int wave) => Mathf.Max(5f, 8.5f - 0.25f * wave);
        public static float GroupNextAt(int wave) => 0.3f + 0.02f * wave;
        public const float SpawnEffectTime = 0.2f;
        public const float DrPerArmor = 0.001f, DrCap = 0.5f, CdrCap = 0.5f;
        public const int EnergyPerRun = 5, EnergyMax = 30, EnergyRegenSec = 300;
        public const int MaxCampAvailable = 7;
        /// Hero rank a camp is made for: shown as its recommended power, and what the balance is checked with.
        public static readonly int[] RecRank = { 1, 2, 4, 6, 8, 10, 11 };

        // ---------------- Heroes (Heroes DOC) ----------------
        public static readonly List<HeroDef> Heroes = new List<HeroDef>();
        static readonly Dictionary<string, HeroDef> heroById = new Dictionary<string, HeroDef>();
        public static readonly List<string> StarterDeck = new List<string>();

        static HeroDef H(string id, string name, string title, string art, Role role, bool melee, float atk, float hp, float amr, float aspd, float range, float move, string proj, string blurb, string[] forms, params SkillDef[] sk)
        {
            var h = new HeroDef
            {
                id = id, name = name, title = title, art = art, role = role, melee = melee, atk = atk, hp = hp, amr = amr, aspd = aspd, range = range, moveSpd = move,
                proj = proj, blurb = blurb, forms = forms, skills = new[] { new[] { sk[0], sk[1] }, new[] { sk[2], sk[3] }, new[] { sk[4], sk[5] } },
            };
            Heroes.Add(h); heroById[id] = h;
            return h;
        }
        static SkillDef Act(string id, string name, float cd, string desc) => new SkillDef { id = id, name = name, cd = cd, desc = desc };
        static SkillDef Pas(string id, string name, string desc) => new SkillDef { id = id, name = name, desc = desc };
        static SkillDef Atk(string id, string name, string desc) => new SkillDef { id = id, name = name, desc = desc, kind = "ATTACK" };
        public static HeroDef Hero(string id) => id != null && heroById.TryGetValue(id, out var h) ? h : Heroes[0];
        public static bool IsHero(string id) => id != null && heroById.ContainsKey(id);

        /// Morrow's innate skill: raises skeletons on a cooldown. Its numbers: the S_SKEL row of summons.csv (StatConfig.ApplyUnits).
        public static SkillDef Gravecall { get; private set; }
        public static int SkeletonsPerCast { get; private set; }
        public static int SkeletonsMax { get; private set; }
        internal static void SetGravecall(float cd, int perCast, int max)
        {
            SkeletonsPerCast = perCast; SkeletonsMax = max;
            Gravecall = Act("gravecall", "Gravecall", cd, "Raises " + perCast + (perCast == 1 ? " skeleton" : " skeletons") + " every " + cd.ToString("0.#", System.Globalization.CultureInfo.InvariantCulture) + "s, up to " + max + " at once.");
            Hero("H_NECRO").Trait(Gravecall.name, Gravecall.desc);
        }

        /// Things heroes build or raise in battle. atk / hp / amr are multiples of their owner's stats. Fallbacks: summons.csv overrides them (StatConfig).
        public static readonly Dictionary<string, HeroDef> Summons = new Dictionary<string, HeroDef>();
        static void S(string id, string name, string art, bool melee, float atk, float hp, float amr, float aspd, float range, float move, string proj = null) =>
            Summons[id] = new HeroDef { id = id, name = name, art = art, role = Role.Attacker, melee = melee, atk = atk, hp = hp, amr = amr, aspd = aspd, range = range, moveSpd = move, proj = proj };

        // ---------------- Enemies (Enemies List) ----------------
        public static readonly Dictionary<string, EnemyDef> Enemies = new Dictionary<string, EnemyDef>();
        static EnemyDef E(string id, string name, bool melee, string role, string skill = null)
        {
            var e = new EnemyDef { id = id, name = name, sprite = id, melee = melee, role = role, skill = skill };
            e.hitFx = id.Substring(0, id.LastIndexOf('_') + 1) + "hit";
            Enemies[id] = e;
            return e;
        }
        static void Shot(EnemyDef e, string proj, float arc = 0f) { e.proj = proj; e.projArc = arc; }
        public static EnemyDef Enemy(string id) => Enemies[id];

        // ---------------- Campaign ----------------
        public static readonly List<CampDef> Camps = new List<CampDef>();
        public static CampDef Camp(int index) => Camps[Mathf.Clamp(index, 1, Camps.Count) - 1];

        /// Camp reward (meta gold) of a wave: Gold(w) = ROUND(2T(w+n) / (n(3n+1))), the last wave takes the remainder.
        public static int WaveGold(CampDef c, int wave)
        {
            int n = c.waves; float T = c.totalGold;
            if (wave < n) return Mathf.RoundToInt(2f * T * (wave + n) / (n * (3f * n + 1)));
            int sum = 0;
            for (int w = 1; w < n; w++) sum += Mathf.RoundToInt(2f * T * (w + n) / (n * (3f * n + 1)));
            return Mathf.Max(0, c.totalGold - sum);
        }

        /// What comes in the wave decides: a boss makes it a boss wave, an elite an elite wave.
        public static WaveType TypeOfWave(CampDef c, int wave)
        {
            if (c.plan != null)
            {
                var t = WaveType.Normal;
                foreach (var g in c.plan[Mathf.Clamp(wave, 1, c.plan.Count) - 1])
                    foreach (var e in g)
                        if (e.IsBoss) return WaveType.Boss;
                        else if (e.type == EnemyType.Elite) t = WaveType.Elite;
                return t;
            }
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

        // ---------------- Level Design (one letter = one enemy of camp slot A..D, | = the next group of the wave) ----------------
        // Slots: A = melee, B = ranged, C = tough, D = swarm; X = the elite or the boss of the wave.
        static readonly string[] Waves8 =
        {
            "AAA|AAB", "AAB|DDD|AAB", "AABB|DDD|CAA", "AAA|XDD|AAB", "AABB|CAA|DDDA|AAB",
            "AACB|DDDD|AABB|CAA", "AACBB|DDDDA|CCAB|AABB", "AABB|DDDA|XAB|CAAB|DDDD",
        };
        static readonly string[] Waves10 =
        {
            "AA|AAA", "AAA|AAAA", "AAB|AAA|AAB", "DDDD|AAB|DDDA", "AAA|XDD|AAB",
            "AABB|CAA|DDDDA", "DDDDD|AABB|CAAB", "AACB|DDDDA|AABB|CAA", "DDDDDA|AACB|CAABB|DDDDA", "AABB|DDDDA|XAB|CAAB|DDDD",
        };
        static readonly string[] Waves15 =
        {
            "AA|AAA", "AAA|AAAA", "AAB|AAA|AAB", "DDDD|AAB|DDDA", "AAA|XDD|AAB",
            "AABB|CAA|DDDDA", "DDDDD|AABB|CAAB", "AACB|DDDDA|AABB|CAA", "DDDDDA|AACB|CAABB|DDDDA", "AABB|DDDDA|XAB|CAAB",
            "AACBB|DDDDDA|CCAB|AABB", "DDDDDDA|AACBB|CCABB|AAAB", "AAABB|CCABB|DDDDDDA|AACBB|AAA", "DDDDDDA|CCAABB|AAABB|DDDDDDA|CCABB", "AABB|DDDDDA|XAB|CCAB|DDDDDA|AABB",
        };
        /// The groups of a wave, in the order they arrive. They come one after the other (see BattleSim.TickGroups).
        public static List<List<EnemyDef>> WaveGroups(CampDef c, int wave)
        {
            if (c.plan != null) return c.plan[Mathf.Clamp(wave, 1, c.plan.Count) - 1];
            var tpl = c.waves == 8 ? Waves8 : c.waves == 10 ? Waves10 : Waves15;
            var res = new List<List<EnemyDef>>();
            foreach (string g in tpl[Mathf.Clamp(wave - 1, 0, tpl.Length - 1)].Split('|'))
            {
                var list = new List<EnemyDef>();
                foreach (char ch in g) list.Add(Enemy(ch == 'X' ? (TypeOfWave(c, wave) == WaveType.Boss ? c.boss : EliteOfWave(c, wave)) : c.slots[Mathf.Min(ch - 'A', c.slots.Length - 1)]));
                res.Add(list);
            }
            return res;
        }

        /// Every monster that comes in the waves of this camp: normal ones, elites, bosses, the camp's own before guests from other camps.
        public static List<string> Roster(CampDef c)
        {
            var own = new List<string>(c.slots); own.AddRange(c.elites); if (c.boss != null) own.Add(c.boss);
            if (c.plan == null) return own;
            var seen = new List<string>();
            for (int w = 1; w <= c.waves; w++) foreach (var g in WaveGroups(c, w)) foreach (var e in g) if (!seen.Contains(e.id)) seen.Add(e.id);
            var res = new List<string>();
            foreach (EnemyType t in new[] { EnemyType.Normal, EnemyType.Elite, EnemyType.Boss, EnemyType.RaidBoss, EnemyType.Object })
            {
                foreach (var id in own) if (Enemy(id).type == t && seen.Contains(id)) res.Add(id);
                foreach (var id in seen) if (Enemy(id).type == t && !own.Contains(id)) res.Add(id);
            }
            return res;
        }

        /// Meta gold of a camp: Gold(c) = Gold(c-1) + 3 * waves.
        internal static void CampGold()
        {
            int gold = 600;
            foreach (var c in Camps) { if (c.index > 1) gold += 3 * c.waves; c.totalGold = gold; }
        }

        // ---------------- Roguelike cards (Wave Roguelike) ----------------
        public static readonly List<CardDef> Cards = new List<CardDef>();
        static readonly Dictionary<string, CardDef> cardById = new Dictionary<string, CardDef>();
        static CardDef C(string id, string name, Rarity r, string desc, string art = null)
        {
            var c = new CardDef { id = id, name = name, rarity = r, desc = desc, art = art ?? id };
            Cards.Add(c); cardById[id] = c;
            return c;
        }
        public static CardDef Card(string id) => cardById.TryGetValue(id, out var c) ? c : null;
        /// Chance of each card of an offer: Common, Uncommon, Rare, Legendary.
        public static readonly float[] RarityRate = { 0.55f, 0.30f, 0.13f, 0.02f };
        public const int LegendaryPity = 10;

        // ---------------- Hero upgrade (Hero Design) ----------------
        public static float LevelMult(int level) => 1f + 0.32f * (level - 1);
        /// ATK, HP and armour of 0, 1, 2 and so on stars: stars.csv (StatConfig.ApplyStars).
        public static float StarMult(int star) => StarMults[Mathf.Clamp(star, 0, MaxStar)];
        public static float[] StarMults { get; internal set; }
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
        /// The packs of the Shop, in the order of shop.csv.
        public static List<ShopPack> ShopPacks { get; internal set; }
        /// Shards that lead to each star (index 0 is not used): stars.csv.
        public static int[] StarSoul { get; internal set; }
        // every star costs Shards; the sheet asks for medals only at stars 2, 4, 7 and 9 (10, 15, 30, 60), here they start at 11
        static readonly int[] StarMedal = { 0, 0, 0, 0, 0, 0, 0, 0, 0, 0, 0, 90, 120, 150, 180, 200, 250 };
        public static int LevelCap(int star) => StarCap[Mathf.Clamp(star, 0, 16)];
        /// Cost to go from star-1 to star.
        public static int EvolveSoul(int toStar) => StarSoul[Mathf.Clamp(toStar, 0, 16)];
        public static int EvolveMedal(int toStar) => StarMedal[Mathf.Clamp(toStar, 0, 16)];

        /// CP Hero = 120 * m_level * m_rank * (0.3 f_atk + 0.3 f_hp + S f_skill) with neutral secondary stats.
        public static int HeroCp(int level, int star)
        {
            float s = 0.4f;
            return Mathf.RoundToInt(120f * LevelMult(level) * StarMult(star) * (0.3f + 0.3f + s));
        }

        static Db() { Build(); }

        /// Editor: build everything again after the CSV files changed.
        public static void Reload()
        {
            Heroes.Clear(); heroById.Clear(); StarterDeck.Clear(); Summons.Clear(); Enemies.Clear(); Camps.Clear(); Cards.Clear(); cardById.Clear();
            Build();
        }

        /// The stats of heroes written here are fallbacks: Assets/Resources/Config/heroes.csv overrides them (StatConfig). Monsters have no stats here, only in enemies.csv.
        static void Build()
        {
            // id, name, title, sheet, role, melee, atk, hp, amr, aspd, range, move, projectile
            H("H_KNIGHT", "Rowan", "the Shield", "hero_knight", Role.Tanker, true, 78, 640, 38f, 60, 1.25f, 3f, null,
                "Holds the line and keeps the others standing.", new[] { "Squire", "Iron Knight", "Royal Guardian", "Dawn Paladin" },
                Act("shield_bash", "Shield Bash", 5f, "Slams the shield into the target and everyone beside it: 180% ATK and a 1.2s stun."),
                Pas("iron_skin", "Iron Skin", "Takes 25% less damage and throws 30% of melee damage back at the attacker."),
                Act("guardian_banner", "Guardian Banner", 8f, "Plants a banner: nearby allies get a shield worth 15% of Rowan's max HP and +15% ATK for 4s."),
                Atk("cleave", "Cleave", "Sword swings now cut a wide arc and hit every enemy in front."),
                Act("sunfall", "Sunfall", 9f, "Calls down the sun: 260% ATK to enemies in a large area, and heals nearby allies for 12% of Rowan's max HP."),
                Pas("undying", "Undying", "Once per battle, a deadly hit instead leaves Rowan at 50% HP and burns nearby enemies for 250% ATK."))
                .Trait("Taunt", "Nearby enemies go for Rowan first.");
            H("H_AXE", "Brunn", "the Axe", "hero_axe", Role.Attacker, true, 112, 470, 27f, 55, 1.35f, 2.9f, null,
                "Jumps into the crowd and swings until it is gone.", new[] { "Woodcutter", "Raider", "Bear Chief", "Storm Jarl" },
                Act("whirlwind", "Whirlwind", 4.5f, "Spins three times, each spin dealing 70% ATK to all enemies around."),
                Pas("bloodlust", "Bloodlust", "Each hit gives +6% attack speed (up to 10 times) and heals for 10% of the damage dealt."),
                Act("earthsplitter", "Earthsplitter", 6f, "Splits the ground in a line: 230% ATK, and enemies on it are stunned for 0.8s."),
                Atk("twin_axes", "Twin Axes", "Every attack strikes twice, the second hit deals 65% damage."),
                Pas("jarl_rage", "Jarl's Rage", "The lower his HP the harder he hits: up to +100% ATK. Attacks heal for 15% of the damage dealt."),
                Act("meteor_axe", "Meteor Axe", 9f, "Leaps onto the biggest group of enemies: 330% ATK in a large area and a 1.2s stun."))
                .Trait("Crowd Fighter", "+8% ATK for every enemy close to him, up to +40%.");
            H("H_BLADE", "Nyx", "the Blade", "hero_blade", Role.Attacker, true, 104, 400, 23f, 85, 1.3f, 3.6f, null,
                "Fast, fragile, and always behind the weakest enemy.", new[] { "Cutpurse", "Duelist", "Shadow Stalker", "Void Reaper" },
                Act("shadowstep", "Shadowstep", 5f, "Appears behind the weakest enemy for 240% ATK, then cannot be targeted for 1.2s."),
                Pas("deadly_precision", "Deadly Precision", "Every hit has a 25% chance to deal 250% damage."),
                Atk("fan_of_knives", "Fan of Knives", "Every 3rd attack also throws a fan of 5 knives that go through every enemy in their path, 60% ATK each."),
                Pas("venom", "Venom", "Hits poison the target for 5s: 14% ATK per second, up to 5 stacks."),
                Pas("execute", "Execute", "Kills enemies below 20% HP outright (elites and bosses below 8%). Each kill refreshes half of the cooldowns."),
                Act("phantom_legion", "Phantom Legion", 8f, "Phantoms strike 8 times at random enemies, 100% ATK each."))
                .Trait("Backstab", "+35% damage to enemies that are busy with somebody else.");
            H("H_BOW", "Fern", "the Bow", "hero_bow", Role.Attacker, false, 104, 350, 20f, 65, 6.2f, 2.5f, "arrow",
                "Picks enemies off from the back row.", new[] { "Hunter", "Ranger", "Leaf Marksman", "Sylvan Queen" },
                Act("multishot", "Multishot", 4.5f, "Fires 5 arrows spread over the closest enemies, 100% ATK each."),
                Act("power_shot", "Power Shot", 5f, "A heavy arrow that goes through every enemy in its path for 280% ATK."),
                Atk("frost_arrows", "Frost Arrows", "Arrows slow by 35% for 2s and deal +20% damage to slowed enemies."),
                Pas("eagle_eye", "Eagle Eye", "+2.5 range, and up to +45% damage the farther away the target is."),
                Act("arrow_rain", "Arrow Rain", 8f, "3 volleys of 5 arrows rain on an area. Each arrow deals 45% ATK to the enemy it hits: big ones catch more of them."),
                Atk("ricochet", "Ricochet Gale", "Arrows bounce twice for 65% damage: to new enemies first, back to the first one when nobody else is left."))
                .Trait("Hawk Eye", "+40% damage to flying and ranged enemies.");
            H("H_MAGE", "Pip", "the Mage", "hero_mage", Role.Support, false, 128, 350, 20f, 48, 5.8f, 2.4f, "orb_arcane",
                "Slow to cast, but the whole field feels it.", new[] { "Apprentice", "Wizard", "Archmage", "Astral Sage" },
                Act("fireball", "Fireball", 5f, "Explodes for 210% ATK in an area and burns for 25% ATK per second for 3s."),
                Atk("chain_spark", "Chain Spark", "Attacks turn into lightning that jumps to 2 more enemies for 55% damage."),
                Act("frost_nova", "Frost Nova", 7f, "Freezes a large area for 1.5s and deals 150% ATK."),
                Pas("arcane_focus", "Arcane Focus", "Skills recharge 30% faster and deal +25% damage. Every 4th attack is an orb that explodes for 120% ATK."),
                Act("meteor_storm", "Meteor Storm", 9f, "Drops 7 meteors on random enemies, 140% ATK each in an area."),
                Act("astral_beam", "Astral Beam", 8f, "Fires a beam for 2s that deals 30% ATK every 0.1s to everything in it."))
                .Trait("Arcane Splash", "His orbs burst: everyone next to the target takes 25% of the damage.");

            H("H_HOOK", "Bo", "the Harpoon", "hero_hook", Role.Attacker, false, 98, 560, 28f, 55, 3.4f, 2.7f, "harpoon",
                "Decides where the fight happens: hooks, pulls, holds.", new[] { "Deckhand", "Harpooner", "Sea Captain", "Kraken Lord" },
                Act("reel_in", "Reel In", 5f, "Harpoons the enemy furthest away and yanks it next to him: 200% ATK and a 1.5s stun."),
                Pas("barbed", "Barbed Hook", "Hooked enemies bleed for 12% ATK per second (up to 4 stacks) and take 15% more damage for 4s."),
                Act("tidal_wave", "Tidal Wave", 8f, "A wave throws back everyone nearby: 160% ATK, then 40% slower for 3s."),
                Atk("anchor_smash", "Anchor Smash", "Every 3rd attack the anchor lands on the target: 180% ATK around it and a 1s stun."),
                Act("kraken", "Kraken", 10f, "Tentacles hold everyone in a large area for 2.5s: 60% ATK five times."),
                Pas("captains_orders", "Captain's Orders", "The whole team deals 30% more damage to stunned and slowed enemies."))
                .Trait("Drag", "Each hit pulls the target closer and brings flying enemies down for 3s.").After(1);
            H("H_NECRO", "Morrow", "the Grave", "hero_necro", Role.Support, false, 84, 380, 20f, 55, 5.2f, 2.3f, "skull_bolt",
                "The more monsters fall, the bigger his army.", new[] { "Gravedigger", "Bone Caller", "Lich", "Death King" },
                Pas("raise_dead", "Thick Bones", "Skeletons have twice as much HP."),
                Atk("soul_curse", "Soul Curse", "His bolts curse: the target takes 25% more damage for 4s, and always rises as a skeleton when it dies."),
                Act("corpse_blast", "Corpse Blast", 7f, "All of his skeletons burst: 220% ATK around each of them."),
                Pas("grave_guard", "Grave Guard", "Skeletons get +100% HP and +60% ATK, and he can keep 2 more of them."),
                Act("bone_colossus", "Bone Colossus", 16f, "Raises a giant of bones that sweeps through whole groups. It fights until it falls."),
                Pas("endless_army", "Endless Army", "Every monster that dies rises for him. +3 skeletons at once."))
                .Trait("Gravecall", "").After(2);      // the text comes with the numbers of summons.csv: SetGravecall
            H("H_TINK", "Otto", "the Tinker", "hero_tink", Role.Support, false, 80, 400, 24f, 60, 4.6f, 2.3f, "gear",
                "Never fights alone: he brings the guns.", new[] { "Scrapper", "Engineer", "Steam Baron", "Clockwork King" },
                Pas("flame_turret", "Flame Turret", "His turrets spit fire: short range, but they burn everyone in front of them."),
                Pas("twin_turrets", "Twin Turrets", "He keeps 2 turrets running."),
                Act("barricade", "Barricade", 9f, "Builds a spiked wall that enemies attack first. It throws 30% of melee damage back."),
                Pas("overclock", "Overclock", "Turrets fire 60% faster."),
                Act("titan", "Clockwork Titan", 16f, "Builds a walking machine that smashes groups for 14s."),
                Pas("scrap_bombs", "Scrap Bombs", "A broken turret explodes for 300% ATK and is rebuilt after 2s."))
                .Trait("Turret", "Sets up a turret ahead of him. A broken one is rebuilt after 8s.").After(3);
            H("H_HEAL", "Mira", "the Light", "hero_heal", Role.Support, false, 92, 390, 22f, 60, 5.4f, 2.4f, "orb_holy",
                "Keeps everyone standing, and hits back when they are.", new[] { "Acolyte", "Priestess", "High Oracle", "Seraph" },
                Act("sanctuary", "Sanctuary", 8f, "Blesses the ground for 4s: allies in it heal 40% ATK twice a second."),
                Pas("overflow", "Overflow", "Healing above full HP becomes a shield, up to 25% of max HP."),
                Act("purify", "Purify", 7f, "Frees the team from stuns, slows and poison, keeps them off for 3s and cuts damage taken by 20%."),
                Atk("chain_light", "Chain of Light", "Her light jumps to 2 more wounded allies for 60%."),
                Pas("second_dawn", "Second Dawn", "The first hero to fall in each battle gets up again with 60% HP."),
                Act("judgement", "Judgement", 9f, "Light strikes every enemy for 170% ATK and heals the whole team for 80% ATK."))
                .Trait("Mending Light", "Heals the most wounded ally for 100% ATK. Attacks only when nobody is hurt.").After(4);
            H("H_LUCK", "Jinx", "the Gambler", "hero_luck", Role.Attacker, false, 107, 370, 20f, 70, 5.4f, 2.6f, "card",
                "Lives off luck, gold and other people's skills.", new[] { "Hustler", "Card Sharp", "High Roller", "Fortune King" },
                Act("dice_roll", "Dice Roll", 5f, "Throws a die: 60% ATK in an area for every pip. A 6 also stuns for 1.2s."),
                Pas("pickpocket", "Pickpocket", "Every monster your team kills drops 8 gold for the next spins (up to 80 a wave)."),
                Atk("full_house", "Full House", "Every 4th throw is a royal card: it hits 3 enemies at full luck."),
                Act("wild_card", "Wild Card", 9f, "Readies all skills of your strongest other hero, who also attacks 30% faster for 5s."),
                Act("jackpot", "Jackpot", 10f, "Spins 3 reels: swords hit all enemies, hearts heal the team, stars stun. Three of a kind count triple."),
                Pas("high_roller", "High Roller", "+1% damage for every 10 gold you still hold, up to +60%."))
                .Trait("Lucky Draw", "Each card deals between 50% and 200% damage.").After(5);
            foreach (var h in Heroes) if (h.unlock == 0) StarterDeck.Add(h.id);

            S("S_TURRET", "Turret", "sum_turret", false, 0.53f, 0.85f, 1f, 85, 5.8f, 0f, "shell");
            S("S_FLAMER", "Flame Turret", "sum_flamer", false, 0.36f, 1.05f, 1.2f, 130, 2.7f, 0f);
            S("S_WALL", "Barricade", "sum_barricade", true, 0f, 1.8f, 2f, 0, 0f, 0f);
            S("S_TITAN", "Clockwork Titan", "sum_titan", true, 1.4f, 2.6f, 2f, 55, 1.7f, 2.6f);
            S("S_SKEL", "Skeleton", "sum_skeleton", true, 0.5f, 0.2f, 0.5f, 70, 1.2f, 3f);
            S("S_COLOSSUS", "Bone Colossus", "sum_colossus", true, 1.5f, 2.4f, 1.5f, 50, 1.7f, 2.4f);
            S("S_TENTACLE", "Tentacle", "sum_tentacle", true, 0f, 1f, 1f, 0, 0f, 0f);

            // id, name, type, melee, role, atk, hp, amr, aspd, speed, range, cd(ms), skill
            // Camp 1: Redthorn Glade
            E("mon_thorn_goblin", "Thorn Goblin", true, "Melee");
            E("mon_thorn_archer", "Thorn Archer", false, "Ranged");
            E("mon_thorn_sentry", "Thorn Sentry", true, "Melee");
            E("mon_thorn_briar", "Briarling", true, "Swarmer");
            E("mon_thorn_shroom", "Elder Shroom", true, "Brute", "heal_slam");
            E("mon_thorn_boar", "Redthorn Boar", true, "Brute", "boss_charge");
            // Camp 2: Glowmire
            E("mon_mire_tadling", "Tadling", true, "Swarmer");
            E("mon_mire_shellback", "Shellback", true, "Melee");
            Shot(E("mon_mire_dartfly", "Dartfly", false, "Ranged"), "stinger");
            Enemies["mon_mire_dartfly"].flying = true;
            E("mon_mire_eel", "Eel Lancer", true, "Melee");
            Shot(E("mon_mire_hexer", "Mire Hexer", false, "Ranged", "heavy_bolt"), "orb_poison");
            E("mon_mire_gnash", "Gnash the Maw", true, "Brute", "boss_sweep");
            // Camp 3: Sunken Sands
            E("mon_sand_scarab", "Scarab", true, "Swarmer").armored = true;
            E("mon_sand_cactling", "Cactling", true, "Melee");
            E("mon_sand_jackal", "Jackal Spear", true, "Melee");
            Shot(E("mon_sand_mummy", "Pot Mummy", false, "Ranged"), "pot", 1.6f);
            E("mon_sand_golem", "Ruin Golem", true, "Brute", "stomp");
            E("mon_sand_scorpion", "Dune Scorpion", true, "Assassin", "blink");
            Shot(E("mon_sand_tyrant", "Sun Tyrant", false, "Brute", "boss_stomp"), "orb_sun");

            // Camp 4: Red Rock Hills (armour and explosives in a narrow canyon)
            E("mon_rock_miner", "Kobold Miner", true, "Melee");
            Shot(E("mon_rock_blaster", "Kobold Blaster", false, "Ranged"), "dynamite", 1.8f);
            E("mon_rock_boulderback", "Boulderback", true, "Brute").armored = true;
            E("mon_rock_bat", "Ember Bat", true, "Swarmer").flying = true;
            E("mon_rock_geode", "Geode Golem", true, "Brute", "stomp").armored = true;
            E("mon_rock_foreman", "Drill Foreman", true, "Brute", "thrust");
            E("mon_rock_cinderjaw", "Cinderjaw", true, "Brute", "boss_breath");
            // Camp 5: Howling Woods (a pack that speeds up, and ghosts)
            E("mon_howl_wolf", "Dire Wolf", true, "Melee").pack = true;
            var ow = E("mon_howl_owl", "Owl Witch", false, "Ranged"); Shot(ow, "feather"); ow.flying = true;
            E("mon_howl_stump", "Hollow Stump", true, "Brute").splitInto = "mon_howl_sprout";
            E("mon_howl_sprout", "Sprout", true, "Swarmer");
            E("mon_howl_wisp", "Wisp", true, "Swarmer");
            Shot(E("mon_howl_banshee", "Banshee", false, "Ranged", "wail"), "feather");
            E("mon_howl_werewolf", "Werewolf", true, "Assassin", "blink").pack = true;
            E("mon_howl_moonfang", "Moonfang", true, "Brute", "boss_howl").pack = true;
            // Camp 6: Bandit Hideout (runners, snipers and a queen of thieves)
            E("mon_band_cutthroat", "Cutthroat", true, "Melee");
            Shot(E("mon_band_crossbow", "Crossbow Fox", false, "Ranged"), "bolt");
            E("mon_band_barrel", "Barrel Brute", true, "Brute");
            E("mon_band_looter", "Looter", true, "Swarmer").runner = true;
            Shot(E("mon_band_powder", "Powder Baron", false, "Ranged", "barrage"), "bomb", 1.8f);
            E("mon_band_duelist", "Blade Dancer", true, "Assassin", "sweep");
            Shot(E("mon_band_raven", "Raven Queen", false, "Assassin", "boss_raid"), "knife");
            // Camp 7: Giant's Fortress (heavy hitters and living bombs)
            E("mon_fort_guard", "Gate Guard", true, "Melee").armored = true;
            Shot(E("mon_fort_thrower", "Rock Thrower", false, "Ranged"), "boulder", 2.4f);
            E("mon_fort_hammer", "Hammer Ogre", true, "Brute");
            E("mon_fort_sapper", "Sapper", true, "Swarmer").bomber = true;
            Shot(E("mon_fort_shaman", "Rune Shaman", false, "Ranged", "shaman"), "orb_ice");
            E("mon_fort_king", "King Gorrum", true, "Brute", "boss_quake");

            StatConfig.ApplyUnits();
            StatConfig.ApplyLevels();
            StatConfig.ApplyStars();
            StatConfig.ApplyShop();

            // Campaign (Enemies Campaign Arrange + Campaign Design).
            // The recommended power on screen is what the balance is tuned for: a team of rank RecRank.
            void AddCamp(string name, string theme, int waves, string[] slots, string[] elites, string boss)
            {
                int idx = Camps.Count + 1;
                Camps.Add(new CampDef
                {
                    index = idx, name = name, theme = theme, waves = waves, slots = slots, elites = elites, boss = boss,
                    recCp = HeroCp(RecRank[idx - 1], 0)
                });
            }
            void Rule(int camp, string id, string name, string desc, string tip) { var c = Camps[camp - 1]; c.rule = id; c.ruleName = name; c.ruleDesc = desc; c.tip = tip; }
            AddCamp("Redthorn Glade", "bg_meadow", 10, new[] { "mon_thorn_goblin", "mon_thorn_archer", "mon_thorn_sentry", "mon_thorn_briar" }, new[] { "mon_thorn_shroom" }, "mon_thorn_boar");
            AddCamp("Glowmire", "bg_mire", 10, new[] { "mon_mire_eel", "mon_mire_dartfly", "mon_mire_shellback", "mon_mire_tadling" }, new[] { "mon_mire_hexer" }, "mon_mire_gnash");
            AddCamp("Sunken Sands", "bg_desert", 15, new[] { "mon_sand_cactling", "mon_sand_mummy", "mon_sand_jackal", "mon_sand_scarab" }, new[] { "mon_sand_golem", "mon_sand_scorpion" }, "mon_sand_tyrant");
            AddCamp("Red Rock Hills", "bg_redrock", 15, new[] { "mon_rock_miner", "mon_rock_blaster", "mon_rock_boulderback", "mon_rock_bat" }, new[] { "mon_rock_foreman", "mon_rock_geode" }, "mon_rock_cinderjaw");
            AddCamp("Howling Woods", "bg_darkwood", 15, new[] { "mon_howl_wolf", "mon_howl_owl", "mon_howl_stump", "mon_howl_wisp" }, new[] { "mon_howl_banshee", "mon_howl_werewolf" }, "mon_howl_moonfang");
            AddCamp("Bandit Hideout", "bg_hideout", 15, new[] { "mon_band_cutthroat", "mon_band_crossbow", "mon_band_barrel", "mon_band_looter" }, new[] { "mon_band_powder", "mon_band_duelist" }, "mon_band_raven");
            AddCamp("Giant's Fortress", "bg_fortress", 10, new[] { "mon_fort_guard", "mon_fort_thrower", "mon_fort_hammer", "mon_fort_sapper" }, new[] { "mon_fort_shaman" }, "mon_fort_king");
            StatConfig.ApplyCamps();
            StatConfig.ApplyWaves();
            StatConfig.ApplyScales();
            StatConfig.ApplyRules();
            StatConfig.ApplySlot(); StatConfig.ApplySpins();
            CampGold();
            Rule(1, null, null, null, "A good place to learn. Any team works.");
            Rule(2, "bog", "Deep Mud", "Everyone walks 25% slower.", "Ranged heroes shine. Fern and Bo handle the flying Dartflies.");
            Rule(3, "heat", "Scorching Heat", "Healing is 30% weaker. Fire and poison deal 30% more damage.", "Pip burns, Nyx poisons. Keep melee heroes off the Cactlings.");
            Rule(4, "canyon", "Narrow Canyon", "Monsters come in one tight column.", "Area skills hit everybody: Pip, Brunn, or a turret from Otto.");
            Rule(5, "night", "Dark Night", "Ranged heroes see 1.2 tiles less far.", "Skills never miss the Wisps. Strong melee heroes hold the line.");
            Rule(6, "ambush", "Ambush", "Every 3rd bandit jumps out in the middle of the field.", "Bo and skeletons stop the Looters before they reach the wall.");
            Rule(7, "siege", "Siege", "Every 9s a boulder comes down on one of your heroes.", "Spread out, bring Mira, and let summons take the bombs.");

            // Roguelike cards: every card acts on the slot machine, the run economy or the XP and room of the heroes, none buffs their stats directly.
            C("slot_twisted_bell", "Twisted Bell", Rarity.Common, "If the first spin each wave misses, respin for free");
            C("slot_double_ledger", "Double Ledger", Rarity.Common, "First hit each wave: lines clear and new symbols drop until you miss");
            C("slot_ban_stamp", "Royal Stamp", Rarity.Rare, "Each wave, pick a hero: its symbol gets +10% chance");
            C("slot_x2", "X2", Rarity.Common, "Pay 100 extra gold: your next spin summons double");
            C("slot_echo_mirror", "Echo Mirror", Rarity.Common, "+50 gold each wave");
            C("slot_greedy_tail", "Greedy Tail", Rarity.Common, "If the 3rd spin each wave misses, respin for free, up to 2 times");
            C("slot_old_crown", "Old Crown", Rarity.Common, "Pick a hero: its symbol gets +5% chance");
            C("slot_spare_battery", "Spare Battery", Rarity.Common, "Each wave, earn 20% of your unspent gold");
            C("slot_twin_cherries", "Twin Cherries", Rarity.Uncommon, "If the first spin each wave misses, column 1 is copied onto column 3");
            C("slot_joker_seed", "Joker Seed", Rarity.Uncommon, "The Joker bar needs 3 fewer masks");
            C("slot_torn_note", "Torn Note", Rarity.Uncommon, "First miss each wave: +1 Joker mask");
            C("slot_rewind_clock", "Rewind Clock", Rarity.Uncommon, "After a miss, the next spin costs 25 gold less");
            C("slot_copycap", "Copycap", Rarity.Uncommon, "Once per wave, on a miss: a row with matching ends becomes a line");
            C("slot_echo_lantern", "Echo Lantern", Rarity.Uncommon, "Once per wave: hit the same hero twice in a row for +1 hero");
            C("slot_witch_torch", "Witch's Torch", Rarity.Uncommon, "First hit each wave: all cells outside the line respin");
            C("slot_chalice", "Chalice of Greed", Rarity.Uncommon, "Each spin that hits saves 100 gold (max 300), paid after the battle");
            C("slot_gold_tooth", "Gold Tooth", Rarity.Uncommon, "First hit each wave: +1 free spin");
            C("slot_black_note", "Black Note", Rarity.Rare, "The Joker stays 2 more spins");
            C("slot_resonant_anvil", "Resonant Anvil", Rarity.Rare, "Once per wave: hit a hero that fills 4+ cells for +1 hero");
            C("slot_crooked_fang", "Crooked Fang", Rarity.Rare, "Once per wave, on a miss: swaps a cell with the center if that makes a line");
            C("slot_magic_lamp", "Magic Lamp", Rarity.Rare, "Once per wave, on a miss: a free Nudge if that makes a line");
            C("slot_clover", "Four-Leaf Clover", Rarity.Rare, "Each wave, a clover marks a cell. First hit through it: +2 heroes per line");
            C("slot_rebound_axis", "Rebound Axis", Rarity.Rare, "+1 free spin each wave");
            C("slot_powder_keg", "Powder Keg", Rarity.Rare, "Once per wave, on a miss: a free Bomb hits the most common symbol");
            C("slot_wildcard", "Wildcard", Rarity.Legendary, "First spin each wave: +1 Joker mask. Joker lines give +1 hero");
            C("slot_golden_lever", "Golden Lever", Rarity.Legendary, "Every 5th spin summons level 3 heroes");
            C("slot_golden_crest", "Golden Crest", Rarity.Legendary, "+2 free spins each wave");
            // cards that steer the build: which hero grows, many heroes or a few strong ones
            C("slot_grand_ledger", "Grand Ledger", Rarity.Rare, "Every hit: lines clear and new symbols drop until you miss").upgrades = "slot_double_ledger";
            C("slot_bounty", "Bounty", Rarity.Common, "First hero sold each wave: +1 free spin");
            C("slot_blood_oath", "Blood Oath", Rarity.Uncommon, "Same-hero sacrifices give +1 extra XP");
            C("slot_rally_horn", "Rally Horn", Rarity.Uncommon, "Field limit: +1 hero").maxPick = 2;
            C("slot_royal_contract", "Royal Contract", Rarity.Rare, "Pick a hero: its first line each wave summons 2 more");
            C("slot_lone_champion", "Lone Champion", Rarity.Rare, "Field limit: -2 heroes. Sacrifices give +50% XP");
            C("slot_militia", "Militia", Rarity.Legendary, "New heroes start 1 level higher").maxPick = 2;
        }
    }
}
