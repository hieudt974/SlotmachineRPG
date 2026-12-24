using System;
using System.Collections.Generic;
using System.Globalization;
using System.IO;
using UnityEngine;

namespace SB
{
    /// Stats of heroes and monsters, read from the CSV files in Assets/Resources/Config (guide: STATS_CONFIG.md next to Assets).
    /// The numbers written in Db.cs are only the fallback for a missing row or an empty / broken cell.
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
            foreach (var r in Read("enemies"))
            {
                string id = r.Text("id");
                if (!Db.Enemies.TryGetValue(id, out var e)) { r.Problem("unknown monster id '" + id + "'"); continue; }
                if (!seen.Add(id)) r.Problem("'" + id + "' is listed twice, the last row counts");
                r.Num("hp", ref e.hp, 1f); r.Num("atk", ref e.atk); r.Num("armor", ref e.amr);
                r.Num("atk_speed", ref e.aspd, 1f); r.Num("range", ref e.range); r.Num("move_speed", ref e.speed);
                r.Num("skill_cd", ref e.skillCd, e.skill != null ? 0.5f : 0f);
                r.Num("start_shield", ref e.spawnShieldPct); r.Num("knockback", ref e.knockbackChance, 0f, 1f);
                r.Num("thorns", ref e.thorns); r.Num("dodge", ref e.dodge, 0f, 1f);
            }
            foreach (var id in Db.Enemies.Keys) if (!seen.Contains(id)) Report("enemies.csv: no row for " + id);
        }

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
                    cols = new Dictionary<string, int>();
                    var head = Cells(lines[i], sep);
                    for (int k = 0; k < head.Length; k++) cols[head[k].ToLowerInvariant()] = k;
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
