using System;
using System.Collections.Generic;
using System.Globalization;
using System.IO;
using UnityEngine;

namespace SB
{
    /// Stats of heroes and monsters, hero levels and stars, the waves of the camps with their scaling and the battle rules, read from the CSV files in
    /// Assets/Resources/Config (guide: STATS_CONFIG.md next to Assets).
    /// Heroes and camps have fallback numbers in Db.cs for a missing row or an empty / broken cell. Monsters, scales, levels, stars and battle rules have none:
    /// what is missing is reported and gets a neutral value, so that the game still runs.
    public static class StatConfig
    {
        /// Folder of the CSV files for the headless tools (Tools/dev), which have no Resources. null in the game.
        public static string HeadlessDir;
        /// What is wrong in the files (also logged as warnings).
        public static readonly List<string> Problems = new List<string>();

        internal static void ApplyUnits()
        {
            Problems.Clear();
            var seen = new HashSet<string>();
            foreach (var r in Read("heroes"))
            {
                string id = r.Text("id");
                if (!Db.IsHero(id)) { r.Problem("unknown hero id '" + id + "'"); continue; }
                if (!seen.Add(id)) r.Problem("'" + id + "' is listed twice, the last row counts");
                var h = Db.Hero(id);
                r.Num("hp", ref h.hp, 1f); r.Num("atk", ref h.atk); r.Num("armor", ref h.amr);
                r.Num("atk_speed", ref h.aspd, 1f); r.Num("range", ref h.range); r.Num("move_speed", ref h.moveSpd);
            }
            foreach (var h in Db.Heroes) if (!seen.Contains(h.id)) Report("heroes.csv: no row for " + h.id);
            seen.Clear();
            // summons.csv: hp, atk and armor are multiples of the owner's stats; the last three columns are only for the skeletons of Morrow
            float cd = 8f; int perCast = 2, max = 3;
            foreach (var r in Read("summons"))
            {
                string id = r.Text("id");
                if (!Db.Summons.TryGetValue(id, out var d)) { r.Problem("unknown summon id '" + id + "'"); continue; }
                if (!seen.Add(id)) r.Problem("'" + id + "' is listed twice, the last row counts");
                r.Num("hp", ref d.hp, 0.01f, 100f); r.Num("atk", ref d.atk, 0f, 100f); r.Num("armor", ref d.amr, 0f, 100f);
                r.Num("atk_speed", ref d.aspd); r.Num("range", ref d.range); r.Num("move_speed", ref d.moveSpd);
                if (id == "S_SKEL") { r.Need("cooldown", ref cd, 0.5f, 1000f); r.Whole("per_cast", ref perCast, 1, 10); r.Whole("max", ref max, 1, 20); }
            }
            foreach (var id in Db.Summons.Keys) if (!seen.Contains(id)) Report("summons.csv: no row for " + id);
            Db.SetGravecall(cd, perCast, max);
            seen.Clear();
            foreach (var r in Read("enemies"))
            {
                string id = r.Text("id");
                if (!Db.Enemies.TryGetValue(id, out var e)) { r.Problem("unknown monster id '" + id + "'"); continue; }
                if (!seen.Add(id)) r.Problem("'" + id + "' is listed twice, the last row counts");
                e.group = r.Text("group");
                if (!TryType(r.Text("type"), out e.type)) r.Problem("type '" + r.Text("type") + "' must be " + string.Join(", ", TypeNames));
                r.Need("hp", ref e.hp, 1f, 1e7f); r.Need("atk", ref e.atk, 0f, 1e7f); r.Need("armor", ref e.amr, 0f, 1e7f);
                r.Need("atk_speed", ref e.aspd, 1f, 1e7f); r.Need("range", ref e.range, 0f, 1e7f); r.Need("move_speed", ref e.speed, 0f, 1e7f);
                if (e.skill != null) r.Need("skill_cd", ref e.skillCd, 0.5f, 1e7f);
                // empty = the monster does not have it
                e.spawnShieldPct = e.knockbackChance = e.thorns = e.dodge = e.splash = 0f; e.ccRes = 1f;
                r.Num("start_shield", ref e.spawnShieldPct); r.Num("knockback", ref e.knockbackChance, 0f, 1f);
                r.Num("thorns", ref e.thorns); r.Num("dodge", ref e.dodge, 0f, 1f);
                r.Num("cc_taken", ref e.ccRes, 0f, 1f); r.Num("splash", ref e.splash, 0f, 10f);
            }
            foreach (var id in Db.Enemies.Keys) if (!seen.Contains(id)) Report("enemies.csv: no row for " + id);
            Db.HitBoxes.Clear(); Db.Staffs.Clear();
            foreach (var r in Read("hitboxes"))
            {
                float y = 0.8f, hit = 0.7f;
                r.Need("center_y", ref y, 0f, 10f); r.Need("radius", ref hit, 0.05f, 10f);
                Db.HitBoxes[r.Text("id")] = new Vector2(y, hit);
                float sx = -99f, sy = 0f; r.Num("staff_x", ref sx, -10f, 10f); r.Num("staff_y", ref sy, 0f, 10f);      // empty = no staff
                if (sx > -99f) Db.Staffs[r.Text("id")] = new Vector2(sx, sy);
            }
            foreach (var e in Db.Enemies.Values) if (!Db.HitBoxes.ContainsKey(e.sprite)) Report("hitboxes.csv: no row for " + e.sprite);
            foreach (var d in Db.Summons.Values) if (!Db.HitBoxes.ContainsKey(d.art)) Report("hitboxes.csv: no row for " + d.art);
            foreach (var h in Db.Heroes) for (int f = 1; f <= Db.MaxForm; f++) if (!Db.HitBoxes.ContainsKey(h.Sprite(f))) Report("hitboxes.csv: no row for " + h.Sprite(f));
        }

        /// The words of the type column, in the order of EnemyType.
        public static readonly string[] TypeNames = { "NORMAL", "ELITE", "BOSS", "RAID_BOSS", "OBJECT" };
        public static bool TryType(string s, out EnemyType t)
        {
            int i = Array.IndexOf(TypeNames, s.Trim().ToUpperInvariant().Replace(' ', '_'));
            t = (EnemyType)Mathf.Max(0, i); return i >= 0;
        }

        /// levels.csv: the total XP of every level, as many levels as rows. level_rules.csv: one number per row.
        /// The code has no numbers for these: what is missing or broken is reported and gets a neutral value, so that the game still runs.
        internal static void ApplyLevels()
        {
            var rows = new SortedDictionary<int, Row>();
            foreach (var r in Read("levels"))
            {
                if (!int.TryParse(r.Text("level"), out int l) || l < 1) { r.Problem("level '" + r.Text("level") + "' is not a number from 1"); continue; }
                if (rows.ContainsKey(l)) r.Problem("level " + l + " is listed twice, the last row counts");
                rows[l] = r;
            }
            var xp = new List<int>(); int last = 0;
            foreach (var r in rows)
            {
                if (r.Key != xp.Count + 1) Report("levels.csv: no row for level " + (xp.Count + 1) + ", the later ones move up");
                int v = last + 1;      // every level needs more than the one before
                r.Value.Whole("xp", ref v, last + 1, MaxXp);
                xp.Add(last = v);
            }
            if (xp.Count < Db.MaxForm) Report("levels.csv needs at least " + Db.MaxForm + " levels");
            while (xp.Count < Db.MaxForm) xp.Add(++last);
            Db.LevelXp = xp.ToArray();

            var rules = new Rules("level_rules"); Row Rule(string key) => rules.Take(key);
            int bonus = 0; Rule("same_hero_bonus")?.Whole("value", ref bonus, 0, MaxXp); Db.SameHeroBonus = bonus;
            float per = 0f; Rule("stat_per_level")?.Need("value", ref per, 0f, MaxGrowth); Db.StatPerLevel = per;
            var evolve = new int[Db.MaxForm - 1]; var mult = new float[Db.MaxForm + 1]; mult[1] = 1f; int from = 1;
            for (int f = 2; f <= Db.MaxForm; f++)
            {
                int to = xp.Count - (Db.MaxForm - f), at = Mathf.Clamp((f - 1) * xp.Count / Db.MaxForm + 1, from + 1, to);      // each later form needs a level of its own
                Rule("evolve_level_" + f)?.Whole("value", ref at, from + 1, to);
                evolve[f - 2] = from = at;
                mult[f] = mult[f - 1]; Rule("evolve_stat_" + f)?.Need("value", ref mult[f], 0.01f, MaxMult);
            }
            Db.EvolveLevel = evolve; Db.FormMult = mult;
            rules.Done();
        }

        /// stars.csv: what each star of a hero adds to ATK, HP and armour (0.1 = +10% of the stats without stars) and the Shards it costs.
        internal static void ApplyStars()
        {
            var up = new float[Db.MaxStar + 1]; var shards = new int[Db.MaxStar + 1]; var seen = new HashSet<int>();
            foreach (var r in Read("stars"))
            {
                if (!int.TryParse(r.Text("star"), out int s) || s < 1 || s > Db.MaxStar) { r.Problem("star '" + r.Text("star") + "' must be 1 to " + Db.MaxStar); continue; }
                if (!seen.Add(s)) r.Problem("star " + s + " is listed twice, the last row counts");
                shards[s] = 1;
                r.Need("stat_up", ref up[s], 0f, MaxGrowth); r.Whole("shards", ref shards[s], 1, MaxShards);
            }
            var mult = new float[Db.MaxStar + 1]; mult[0] = 1f;
            for (int s = 1; s <= Db.MaxStar; s++)
            {
                if (!seen.Contains(s)) { Report("stars.csv: no row for star " + s); shards[s] = 1; }
                mult[s] = mult[s - 1] + up[s];
            }
            Db.StarMults = mult; Db.StarSoul = shards;
        }
        public const int MaxShards = 10000;

        /// shop.csv: the packs of the Shop in their order on the page. The price is only a text, nothing is paid.
        internal static void ApplyShop()
        {
            var packs = new List<ShopPack>();
            foreach (var r in Read("shop"))
            {
                var p = new ShopPack { type = r.Text("type"), price = r.Text("price"), amount = 1 };
                if (p.type != "diamond" && p.type != "gold") { r.Problem("type '" + p.type + "' must be diamond or gold"); continue; }
                if (packs.FindAll(q => q.type == p.type).Count == ShopPage.PerType) { r.Problem("only " + ShopPage.PerType + " packs of " + p.type + " have a place"); continue; }
                if (p.price == "") r.Problem("price is empty");
                r.Whole("amount", ref p.amount, 1, MaxPack); r.Whole("bonus", ref p.bonus, 0, 999);
                packs.Add(p);
            }
            Db.ShopPacks = packs;
        }
        public const int MaxPack = 9000000;

        /// A file with one number per row: key, value, note.
        class Rules
        {
            readonly string file; readonly Dictionary<string, Row> rows = new Dictionary<string, Row>();
            public Rules(string file)
            {
                this.file = file;
                foreach (var r in Read(file))
                {
                    string key = r.Text("key");
                    if (rows.ContainsKey(key)) r.Problem("'" + key + "' is listed twice, the last row counts");
                    rows[key] = r;
                }
            }
            public Row Take(string key)
            {
                if (!rows.TryGetValue(key, out var r)) { Report(file + ".csv: no row for " + key); return null; }
                rows.Remove(key); return r;
            }
            public void Done() { foreach (var r in rows) r.Value.Problem("unknown key '" + r.Key + "'"); }
        }

        /// battle_rules.csv: the hearts of a run and Sudden Death. A run keeps the hearts and a battle that is running keeps the rules it began with.
        internal static void ApplyRules()
        {
            var b = new BattleRules(); var rules = new Rules("battle_rules"); int cc = 0;
            rules.Take("hearts")?.Whole("value", ref b.hearts, 1, MaxHearts);
            rules.Take("suddenDeathTime")?.Need("value", ref b.suddenDeathTime, 0f, MaxRuleTime);
            rules.Take("suddenDeathDmgMult")?.Need("value", ref b.suddenDeathDmgMult, 0f, MaxMult);
            rules.Take("suddenDeathShieldCut")?.Need("value", ref b.suddenDeathShieldCut, 0f, 1f);
            rules.Take("suddenDeathHealCut")?.Need("value", ref b.suddenDeathHealCut, 0f, 1f);
            rules.Take("suddenDeathIgnoreCC")?.Whole("value", ref cc, 0, 1); b.suddenDeathIgnoreCC = cc == 1;
            rules.Take("suddenDeathRushAfter")?.Need("value", ref b.suddenDeathRushAfter, 0f, MaxRuleTime);
            rules.Done();
            Db.Rules = b;
        }
        /// slot_rules.csv: Jokers, masks and the cards that work on the Joker's bar.
        internal static void ApplySlot()
        {
            var s = new SlotRules(); var rules = new Rules("slot_rules");
            rules.Take("maskChance")?.Need("value", ref s.maskChance, 0f, 0.5f);
            rules.Take("maskNeed")?.Whole("value", ref s.maskNeed, 1, MaxMasks);
            rules.Take("jokerSpins")?.Whole("value", ref s.jokerSpins, 1, 20);
            rules.Take("jokerSeedLess")?.Whole("value", ref s.jokerSeedLess, 0, MaxMasks);
            rules.Take("tornNoteMasks")?.Whole("value", ref s.tornNoteMasks, 0, MaxMasks);
            rules.Take("blackNoteSpins")?.Whole("value", ref s.blackNoteSpins, 0, 20);
            rules.Take("wildcardMasks")?.Whole("value", ref s.wildcardMasks, 0, MaxMasks);
            rules.Done();
            Db.Slot = s;
        }
        /// spin_rules.csv: one row per wave whose first spins are helped. All other waves are left to chance and pity.
        internal static void ApplySpins()
        {
            foreach (var c in Db.Camps) c.spinRules = new Dictionary<int, SpinRule>();
            foreach (var r in Read("spin_rules"))
            {
                if (!int.TryParse(r.Text("camp"), out int c) || c < 1 || c > Db.Camps.Count) { r.Problem("unknown camp '" + r.Text("camp") + "'"); continue; }
                var camp = Db.Camps[c - 1];
                if (!int.TryParse(r.Text("wave"), out int w) || w < 1 || w > camp.waves) { r.Problem("camp " + c + " has no wave '" + r.Text("wave") + "'"); continue; }
                if (camp.spinRules.ContainsKey(w)) r.Problem("camp " + c + " wave " + w + " is listed twice, the last row counts");
                var s = new SpinRule();
                r.Whole("spins", ref s.spins, 1, 20); r.Whole("min_hits", ref s.minHits, 0, s.spins); r.Whole("max_units", ref s.maxUnits, 0, 8);
                camp.spinRules[w] = s;
            }
        }
        public const int MaxMasks = 20;
        public const int MaxHearts = 5;      // as many as the gate has room for
        public const float MaxRuleTime = 600f;
        public const int MaxXp = 100000;
        public const float MaxMult = 1000f;
        /// Growth per level is compounded: more than +100% a level would run out of numbers.
        public const float MaxGrowth = 1f;

        internal static void ApplyCamps()
        {
            var seen = new HashSet<int>();
            foreach (var r in Read("campaigns"))
            {
                if (!int.TryParse(r.Text("camp"), out int i) || i < 1 || i > Db.Camps.Count) { r.Problem("unknown camp '" + r.Text("camp") + "'"); continue; }
                if (!seen.Add(i)) r.Problem("camp " + i + " is listed twice, the last row counts");
                var c = Db.Camps[i - 1];
                r.Num("enemy_hp", ref c.enemyHp, 0.01f); r.Num("enemy_atk", ref c.enemyAtk); r.Num("enemy_armor", ref c.enemyAmr);
                r.Num("hero_hp", ref c.heroHp, 0.01f); r.Num("hero_atk", ref c.heroAtk); r.Num("hero_armor", ref c.heroAmr);
            }
            foreach (var c in Db.Camps) if (!seen.Contains(c.index)) Report("campaigns.csv: no row for camp " + c.index);
        }

        /// waves.csv: one row per group, "mon_a*3 + mon_b" in the column units. A camp without rows keeps the templates of Db.cs.
        internal static void ApplyWaves()
        {
            var camps = new Dictionary<int, SortedDictionary<int, SortedDictionary<int, List<EnemyDef>>>>();
            foreach (var r in Read("waves"))
            {
                if (!int.TryParse(r.Text("camp"), out int c) || c < 1 || c > Db.Camps.Count) { r.Problem("unknown camp '" + r.Text("camp") + "'"); continue; }
                if (!int.TryParse(r.Text("wave"), out int w) || w < 1) { r.Problem("wave '" + r.Text("wave") + "' is not a number from 1"); continue; }
                if (!int.TryParse(r.Text("turn"), out int t) || t < 1) { r.Problem("turn '" + r.Text("turn") + "' is not a number from 1"); continue; }
                var g = new List<EnemyDef>();
                foreach (var part in r.Text("units").Split('+'))
                {
                    string id = part.Trim(); int n = 1, star = id.IndexOf('*');
                    if (id == "") continue;
                    if (star >= 0) { if (!int.TryParse(id.Substring(star + 1).Trim(), out n) || n < 1 || n > 50) { r.Problem("'" + id + "': the count must be 1 to 50"); continue; } id = id.Substring(0, star).Trim(); }
                    if (!Db.Enemies.TryGetValue(id, out var e)) { r.Problem("unknown monster id '" + id + "'"); continue; }
                    for (int i = 0; i < n; i++) g.Add(e);
                }
                if (g.Count == 0) { r.Problem("no monsters in this turn"); continue; }
                if (!camps.TryGetValue(c, out var waves)) camps[c] = waves = new SortedDictionary<int, SortedDictionary<int, List<EnemyDef>>>();
                if (!waves.TryGetValue(w, out var turns)) waves[w] = turns = new SortedDictionary<int, List<EnemyDef>>();
                if (turns.ContainsKey(t)) r.Problem("camp " + c + " wave " + w + " turn " + t + " is listed twice, the last row counts");
                turns[t] = g;
            }
            foreach (var c in Db.Camps)
            {
                if (!camps.TryGetValue(c.index, out var waves)) { Report("waves.csv: no row for camp " + c.index); continue; }
                var plan = new List<List<List<EnemyDef>>>();
                foreach (var w in waves)
                {
                    if (w.Key != plan.Count + 1) Report("waves.csv: camp " + c.index + " has no wave " + (plan.Count + 1) + ", the later ones move up");
                    plan.Add(new List<List<EnemyDef>>(w.Value.Values));
                }
                c.plan = plan; c.waves = plan.Count;
            }
        }

        /// wave_scale.csv: one row per wave of waves.csv with the four multipliers of that wave.
        internal static void ApplyScales()
        {
            var seen = new HashSet<string>();
            foreach (var c in Db.Camps) { c.scales = new List<WaveScale>(); for (int w = 0; w < c.waves; w++) c.scales.Add(new WaveScale()); }
            foreach (var r in Read("wave_scale"))
            {
                if (!int.TryParse(r.Text("camp"), out int c) || c < 1 || c > Db.Camps.Count) { r.Problem("unknown camp '" + r.Text("camp") + "'"); continue; }
                var scales = Db.Camps[c - 1].scales;
                if (!int.TryParse(r.Text("wave"), out int w) || w < 1 || w > scales.Count) { r.Problem("camp " + c + " has no wave '" + r.Text("wave") + "'"); continue; }
                if (!seen.Add(c + "/" + w)) r.Problem("camp " + c + " wave " + w + " is listed twice, the last row counts");
                var s = scales[w - 1];
                r.Need("hpScaleMon", ref s.hpScaleMon, MinHpScale, MaxMult); r.Need("atkScaleMon", ref s.atkScaleMon, 0f, MaxMult);
                r.Need("hpScaleBoss", ref s.hpScaleBoss, MinHpScale, MaxMult); r.Need("atkScaleBoss", ref s.atkScaleBoss, 0f, MaxMult);
            }
            foreach (var c in Db.Camps) for (int w = 1; w <= c.waves; w++) if (!seen.Contains(c.index + "/" + w)) Report("wave_scale.csv: no row for camp " + c.index + " wave " + w);
        }
        public const float MinHpScale = 0.01f;

        /// Editor, while the game runs: put the numbers of the changed files into the loaded definitions. Units on the field keep theirs, the next wave has the new ones.
        public static void Reapply() { ApplyUnits(); ApplyLevels(); ApplyStars(); ApplyShop(); ApplyCamps(); ApplyWaves(); ApplyScales(); ApplyRules(); ApplySlot(); ApplySpins(); Db.CampGold(); }

        static void Report(string s)
        {
            Problems.Add(s);
            if (HeadlessDir != null) Console.WriteLine("Config: " + s); else Debug.LogWarning("Config: " + s);
        }

        // ---------------- CSV ----------------
        class Row
        {
            public string file; public int line; public bool commaDecimals;
            public string[] cells; public Dictionary<string, int> cols;
            public void Problem(string s) => Report(file + ".csv line " + line + ": " + s);
            public string Text(string col) => cols.TryGetValue(col, out int i) && i < cells.Length ? cells[i] : "";
            /// Leaves the value alone when the cell is empty, not a number or out of range.
            public void Num(string col, ref float v, float min = 0f, float max = 1e7f)
            {
                string s = Text(col);
                if (s == "") return;
                if (commaDecimals) s = s.Replace(',', '.');
                if (!float.TryParse(s, NumberStyles.Float, CultureInfo.InvariantCulture, out float x)) Problem(col + " '" + s + "' is not a number");
                else if (!(x >= min && x <= max)) Problem(col + " " + s + " must be between " + min.ToString(CultureInfo.InvariantCulture) + " and " + max.ToString(CultureInfo.InvariantCulture));
                else v = x;
            }
            /// The same for a cell that must not be empty.
            public void Need(string col, ref float v, float min, float max) { if (Text(col) == "") Problem(col + " is empty"); else Num(col, ref v, min, max); }
            public void Whole(string col, ref int v, int min, int max)
            {
                float x = v; Need(col, ref x, min, max);
                if (x != Mathf.Floor(x)) Problem(col + " " + Text(col) + " must be a whole number"); else v = (int)x;
            }
        }

        static string Load(string name)
        {
            if (HeadlessDir != null) { string p = Path.Combine(HeadlessDir, name + ".csv"); if (!File.Exists(p)) return null;
                using (var f = new FileStream(p, FileMode.Open, FileAccess.Read, FileShare.ReadWrite))      // the file may be open in Excel
                using (var r = new StreamReader(f)) return r.ReadToEnd(); }
            var ta = Resources.Load<TextAsset>("Config/" + name);
            return ta ? ta.text : null;
        }

        /// Excel saves with ',' or, where the comma is the decimal sign, with ';' between the cells: both work.
        static List<Row> Read(string name)
        {
            var rows = new List<Row>();
            string text = Load(name);
            if (text == null) { Report(name + ".csv is missing"); return rows; }
            var lines = text.TrimStart('\uFEFF').Replace("\r\n", "\n").Replace('\r', '\n').Split('\n');
            Dictionary<string, int> cols = null; char sep = ',';
            for (int i = 0; i < lines.Length; i++)
            {
                if (lines[i].Trim(' ', ',', ';', '\t') == "") continue;
                if (cols == null)
                {
                    sep = lines[i].IndexOf(';') >= 0 ? ';' : lines[i].IndexOf('\t') >= 0 ? '\t' : ',';
                    cols = new Dictionary<string, int>(StringComparer.OrdinalIgnoreCase);
                    var head = Cells(lines[i], sep);
                    for (int k = 0; k < head.Length; k++) cols[head[k]] = k;
                    continue;
                }
                rows.Add(new Row { file = name, line = i + 1, commaDecimals = sep != ',', cells = Cells(lines[i], sep), cols = cols });
            }
            return rows;
        }

        static string[] Cells(string line, char sep)
        {
            var res = new List<string>(); var cur = new System.Text.StringBuilder(); bool quoted = false;
            foreach (char ch in line)
            {
                if (ch == '"') quoted = !quoted;
                else if (ch == sep && !quoted) { res.Add(cur.ToString().Trim()); cur.Length = 0; }
                else cur.Append(ch);
            }
            res.Add(cur.ToString().Trim());
            return res.ToArray();
        }
    }
}
