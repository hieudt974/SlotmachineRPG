using System;
using System.Collections;
using System.Collections.Generic;
using System.Diagnostics;
using System.Globalization;
using System.IO;
using System.Net;
using System.Text;
using SB;
using UnityEngine;

/// Balance dashboard (start with Tools/balance/start.cmd). Serves the page and writes what is edited there to Assets/Resources/Config/*.csv.
/// It is compiled together with the game scripts, so positions and stats come from the real BattleSim and cannot drift from the game.
public static class BalanceServer
{
    const int RestartCode = 42;      // start.ps1 compiles again and starts over
    static readonly string[] Files = { "campaigns", "enemies", "heroes", "levels", "level_rules", "waves", "wave_scale", "battle_rules" };
    static string ui, art, config, scripts, unityTemp;
    static DateTime built;
    static string loaded = "";
    static readonly HashSet<string> busy = new HashSet<string>();      // files another program held when we last tried to write

    class Refused : Exception { public readonly int code; public Refused(int code, string msg) : base(msg) { this.code = code; } }

    public static int Main(string[] a)
    {
        string root = a[0]; int port = int.Parse(a[1]); bool open = Array.IndexOf(a, "open") >= 0;
        string proj = Path.Combine(root, "SlotBattlerUnity/SlotBattler");
        ui = Path.GetFullPath(Path.Combine(root, "Tools/balance/ui"));
        art = Path.GetFullPath(Path.Combine(proj, "Assets/Resources/Art"));
        scripts = Path.Combine(proj, "Assets/Scripts"); unityTemp = Path.Combine(proj, "Temp");
        config = Path.GetFullPath(a.Length > 2 && a[2] != "open" ? a[2] : Path.Combine(proj, "Assets/Resources/Config"));
        built = File.GetLastWriteTimeUtc(typeof(Db).Assembly.Location);
        CultureInfo.DefaultThreadCurrentCulture = System.Threading.Thread.CurrentThread.CurrentCulture = CultureInfo.InvariantCulture;
        StatConfig.HeadlessDir = config; Save.persist = false; Sfx.mute = true;
        Refresh();
        if (!File.Exists(Csv("waves"))) { WriteWaves(0, null); Refresh(); Console.WriteLine("waves.csv written from the templates in Db.cs"); }

        var http = new HttpListener();
        http.Prefixes.Add("http://localhost:" + port + "/"); http.Prefixes.Add("http://127.0.0.1:" + port + "/");
        http.Start();
        string url = "http://localhost:" + port + "/";
        Console.WriteLine("Balance dashboard: " + url + "   config: " + config);
        if (open) try { Process.Start(new ProcessStartInfo("cmd", "/c start " + url) { UseShellExecute = false, CreateNoWindow = true }); } catch (Exception e) { Console.WriteLine(e.Message); }
        while (true)
        {
            var c = http.GetContext(); bool restart = false;
            try { restart = Handle(c); }
            catch (Refused e) { Try(() => Send(c, e.code, "text/plain; charset=utf-8", Encoding.UTF8.GetBytes(e.Message))); }
            catch (Exception e) { Console.WriteLine(e); Try(() => Send(c, 500, "text/plain; charset=utf-8", Encoding.UTF8.GetBytes(e.GetType().Name + ": " + e.Message))); }
            if (restart) { http.Stop(); return RestartCode; }
        }
    }
    static void Try(Action a) { try { a(); } catch (Exception) { /* the page went away */ } }

    // ---------------- http ----------------
    static bool Handle(HttpListenerContext c)
    {
        string path = Uri.UnescapeDataString(c.Request.Url.AbsolutePath);
        if (c.Request.HttpMethod == "POST")
        {
            // another web page cannot send this header without asking, so only the dashboard can write
            if (c.Request.Headers["X-Balance"] != "1") throw new Refused(403, "Only the dashboard may write.");
            string body; using (var r = new StreamReader(c.Request.InputStream, Encoding.UTF8)) body = r.ReadToEnd();
            var f = Form(body); int camp = Int(f, "view", 1);
            Refresh();
            if (path == "/api/cell") SetCell(f);
            else if (path == "/api/waves") SetWaves(f);
            else if (path == "/api/levels") SetLevels(f);
            else if (path == "/api/restart") { Send(c, 200, "text/plain", new byte[0]); return true; }
            else throw new Refused(404, "Unknown request.");
            Refresh();
            SendJson(c, State(camp));
            return false;
        }
        if (path == "/api/ping") Send(c, 200, "text/plain", Encoding.UTF8.GetBytes("slotbattler-balance"));
        else if (path == "/api/state") { Refresh(); SendJson(c, State(int.TryParse(c.Request.QueryString["camp"], out int n) ? n : 1)); }
        else if (path == "/api/status") { Refresh(); SendJson(c, Status()); }
        else if (path.StartsWith("/art/")) SendFile(c, art, path.Substring(5), "max-age=30");
        else SendFile(c, ui, path == "/" ? "index.html" : path.Substring(1), "no-store");
        return false;
    }

    static Dictionary<string, string> Form(string body)
    {
        var d = new Dictionary<string, string>();
        foreach (var kv in body.Split('&'))
        {
            int eq = kv.IndexOf('=');
            if (eq > 0) d[kv.Substring(0, eq)] = Uri.UnescapeDataString(kv.Substring(eq + 1).Replace('+', ' '));
        }
        return d;
    }
    static string Get(Dictionary<string, string> f, string k) => f.TryGetValue(k, out var v) ? v : throw new Refused(400, "Missing " + k);
    static int Int(Dictionary<string, string> f, string k, int or) => f.TryGetValue(k, out var v) && int.TryParse(v, out int n) ? n : or;

    static void SendFile(HttpListenerContext c, string dir, string rel, string cache)
    {
        string p = Path.GetFullPath(Path.Combine(dir, rel)), type;
        switch (Path.GetExtension(p).ToLowerInvariant())
        {
            case ".html": type = "text/html; charset=utf-8"; break;
            case ".js": type = "text/javascript; charset=utf-8"; break;
            case ".css": type = "text/css; charset=utf-8"; break;
            case ".json": type = "application/json"; break;
            case ".png": type = "image/png"; break;
            case ".ttf": type = "font/ttf"; break;
            default: throw new Refused(404, "Not found.");
        }
        if (!p.StartsWith(dir + Path.DirectorySeparatorChar, StringComparison.OrdinalIgnoreCase) || !File.Exists(p)) throw new Refused(404, "Not found.");
        c.Response.Headers["Cache-Control"] = cache;
        Send(c, 200, type, File.ReadAllBytes(p));
    }
    static void SendJson(HttpListenerContext c, object o)
    {
        var sb = new StringBuilder(); Json(sb, o);
        c.Response.Headers["Cache-Control"] = "no-store";
        Send(c, 200, "application/json; charset=utf-8", Encoding.UTF8.GetBytes(sb.ToString()));
    }
    static void Send(HttpListenerContext c, int code, string type, byte[] data)
    {
        c.Response.StatusCode = code; c.Response.ContentType = type; c.Response.ContentLength64 = data.Length;
        c.Response.OutputStream.Write(data, 0, data.Length); c.Response.OutputStream.Close();
    }

    static void Json(StringBuilder sb, object o)
    {
        if (o == null) sb.Append("null");
        else if (o is string s)
        {
            sb.Append('"');
            foreach (char ch in s)
                if (ch == '"' || ch == '\\') sb.Append('\\').Append(ch);
                else if (ch < ' ') sb.Append("\\u").Append(((int)ch).ToString("x4"));
                else sb.Append(ch);
            sb.Append('"');
        }
        else if (o is bool b) sb.Append(b ? "true" : "false");
        else if (o is float f) sb.Append(Num(f));
        else if (o is int || o is long) sb.Append(o);
        else if (o is IDictionary d) { sb.Append('{'); bool first = true; foreach (DictionaryEntry e in d) { if (!first) sb.Append(','); first = false; Json(sb, e.Key); sb.Append(':'); Json(sb, e.Value); } sb.Append('}'); }
        else { sb.Append('['); bool first = true; foreach (var e in (IEnumerable)o) { if (!first) sb.Append(','); first = false; Json(sb, e); } sb.Append(']'); }
    }
    static string Num(float v) => ((double)v).ToString("0.####", CultureInfo.InvariantCulture);

    // ---------------- state ----------------
    static string Csv(string name) => Path.Combine(config, name + ".csv");
    static string Stamp(string name) { var i = new FileInfo(Csv(name)); return i.Exists ? i.LastWriteTimeUtc.Ticks + "-" + i.Length : "none"; }

    /// Reads the files again when somebody changed them.
    static void Refresh()
    {
        string now = ""; foreach (var f in Files) now += Stamp(f) + ";";
        if (now == loaded) return;
        Db.Reload(); loaded = now;
    }

    /// Another program (LibreOffice, Excel) keeps the file for itself. Null = free.
    static string LockedBy(string name)
    {
        string mark = Path.Combine(config, ".~lock." + name + ".csv#"); bool office = File.Exists(mark);
        if (!office && !busy.Contains(name) || !File.Exists(Csv(name))) return null;
        try { using (new FileStream(Csv(name), FileMode.Open, FileAccess.Write, FileShare.ReadWrite | FileShare.Delete)) { } busy.Remove(name); return null; }
        catch (Exception e) when (e is IOException || e is UnauthorizedAccessException) { busy.Add(name); return office ? "LibreOffice" : "Excel hoặc chương trình khác"; }
    }

    static Dictionary<string, object> Status()
    {
        var locks = new Dictionary<string, object>();
        foreach (var f in Files) { var by = LockedBy(f); if (by != null) locks[f] = by; }
        bool stale = false;
        foreach (var f in Directory.GetFiles(scripts, "*.cs", SearchOption.AllDirectories)) if (File.GetLastWriteTimeUtc(f) > built) { stale = true; break; }
        return new Dictionary<string, object> { { "v", loaded }, { "locks", locks }, { "stale", stale }, { "problems", StatConfig.Problems }, { "unity", Unity() } };
    }

    /// off = the editor is closed, old = it has not compiled ConfigWatch.cs yet, wait = it has not taken the last change yet, ok / play = it has.
    static string Unity()
    {
        if (!File.Exists(Path.Combine(unityTemp, "UnityLockfile"))) return "off";
        string ack = Path.Combine(unityTemp, "sb_config_loaded.txt");
        if (!File.Exists(ack)) return "old";
        try
        {
            var p = File.ReadAllText(ack).Split(' '); long last = 0;
            foreach (var f in Files) if (File.Exists(Csv(f))) last = Math.Max(last, File.GetLastWriteTimeUtc(Csv(f)).Ticks);
            return p.Length < 2 || !long.TryParse(p[0], out long seen) || seen < last ? "wait" : p[1].Trim() == "play" ? "play" : "ok";
        }
        catch (IOException) { return "wait"; }
    }

    static int HomeOf(string id)
    {
        foreach (var c in Db.Camps) if (Array.IndexOf(c.slots, id) >= 0 || Array.IndexOf(c.elites, id) >= 0 || c.boss == id) return c.index;
        foreach (var e in Db.Enemies.Values) if (e.splitInto == id) return HomeOf(e.id);
        return 0;
    }

    static object State(int camp)
    {
        var s = Status(); var c = Db.Camp(camp);
        s["waves"] = Stamp("waves"); s["scales"] = Stamp("wave_scale");
        var b = Db.Rules;
        s["rules"] = new Dictionary<string, object> { { "suddenDeathTime", b.suddenDeathTime }, { "suddenDeathDmgMult", b.suddenDeathDmgMult }, { "suddenDeathShieldCut", b.suddenDeathShieldCut },
            { "suddenDeathHealCut", b.suddenDeathHealCut }, { "suddenDeathIgnoreCC", b.suddenDeathIgnoreCC ? 1 : 0 }, { "suddenDeathRushAfter", b.suddenDeathRushAfter } };
        s["field"] = new Dictionary<string, object> { { "wall", Db.WallY }, { "bottom", -8.6f }, { "top", Db.ViewTop }, { "spawn", Db.FieldTop } };
        var camps = new List<object>();
        foreach (var k in Db.Camps) camps.Add(new Dictionary<string, object> { { "i", k.index }, { "name", k.name }, { "theme", k.theme }, { "waves", k.waves } });
        s["camps"] = camps;
        var enemies = new List<object>();
        foreach (var e in Db.Enemies.Values)
            enemies.Add(new Dictionary<string, object>
            {
                { "id", e.id }, { "name", e.name }, { "type", StatConfig.TypeNames[(int)e.type] }, { "group", e.group }, { "melee", e.melee }, { "home", HomeOf(e.id) }, { "skill", e.skill != null }, { "traits", e.Traits() },
                { "base", new Dictionary<string, object> { { "hp", e.hp }, { "atk", e.atk }, { "armor", e.amr }, { "atk_speed", e.aspd }, { "range", e.range }, { "move_speed", e.speed }, { "skill_cd", e.skillCd },
                    { "start_shield", e.spawnShieldPct }, { "knockback", e.knockbackChance }, { "thorns", e.thorns }, { "dodge", e.dodge }, { "cc_taken", e.ccRes }, { "splash", e.splash } } },
            });
        s["enemies"] = enemies;
        s["camp"] = Camp(c);
        s["levels"] = Levels();
        return s;
    }

    /// What every level costs in fresh heroes and what it gives, counted with the game's own absorb rule.
    static object Levels()
    {
        var run = new RunState(Db.Camp(1), new List<string>(Db.StarterDeck), 1);
        List<int> Fed(int deckIdx)
        {
            var hero = new HeroPiece(); var fresh = new HeroPiece { deckIdx = deckIdx }; var l = new List<int>(); int n = 0;
            for (int level = 1; level <= Db.MaxLevel; level++) { while (hero.level < level) { hero.xp = run.XpAfter(fresh, hero); n++; } l.Add(n); }
            return l;
        }
        var stats = new List<float>(); var forms = new List<int>();
        for (int l = 1; l <= Db.MaxLevel; l++) { stats.Add(Db.UnitMult(l)); forms.Add(Db.Form(l)); }
        var rules = new Dictionary<string, object> { { "same_hero_bonus", Db.SameHeroBonus }, { "stat_per_level", Db.StatPerLevel } };
        for (int f = 2; f <= Db.MaxForm; f++) { rules["evolve_level_" + f] = Db.EvolveLevel[f - 2]; rules["evolve_stat_" + f] = Db.FormMult[f]; }
        return new Dictionary<string, object>
        {
            { "stamp", Stamp("levels") }, { "xp", Db.LevelXp }, { "same", Fed(0) }, { "other", Fed(1) }, { "stats", stats }, { "forms", forms }, { "rules", rules }, { "most", MaxLevels },
        };
    }
    const int MaxLevels = 50;

    static object Camp(CampDef c)
    {
        var real = new Dictionary<string, Dictionary<string, object>>();
        foreach (var id in Db.Enemies.Keys) real[id] = new Dictionary<string, object> { { "hp", new List<float>() }, { "atk", new List<float>() }, { "shield", new List<float>() } };
        var waves = new List<object>();
        for (int w = 1; w <= c.waves; w++)
        {
            var sim = new BattleSim(new RunState(c, new List<string>(Db.StarterDeck), 1) { wave = w });
            var spawns = new List<object>();
            foreach (var g in sim.Plan)
            {
                var l = new List<object>();
                foreach (var e in g) l.Add(new Dictionary<string, object> { { "id", e.def.id }, { "row", e.row }, { "x", e.slotX }, { "ambush", e.ambush } });
                spawns.Add(l);
            }
            var turns = new List<object>(); var wall = new Dictionary<string, object>();
            foreach (var g in Db.WaveGroups(c, w))
            {
                turns.Add(Runs(g).ConvertAll(r => (object)new object[] { r.Key, r.Value }));
                foreach (var d in g) wall[d.id] = 0f;
            }
            foreach (var d in Db.Enemies.Values)
            {
                var u = sim.SpawnTest(d, Vector2.zero); var r = real[d.id];
                ((List<float>)r["hp"]).Add(u.maxHp); ((List<float>)r["atk"]).Add(u.Atk); ((List<float>)r["shield"]).Add(u.ShieldTotal);
                if (wall.ContainsKey(d.id)) wall[d.id] = u.wallDamage;
                if (w > 1) continue;
                r["armor"] = Mathf.Round(u.Amr); r["cut"] = Mathf.Min(Db.DrCap, u.Amr * Db.DrPerArmor); r["interval"] = u.AttackInterval; r["move"] = u.MoveSpeed; r["range"] = u.range; r["cd"] = u.HasSkill ? u.SkillCd : 0f;
            }
            waves.Add(new Dictionary<string, object>
            {
                { "type", Db.TypeOfWave(c, w).ToString() }, { "scale", Four(c.ScaleOf(w)) }, { "turns", turns }, { "spawns", spawns }, { "wall", wall },
                { "gap", Db.GroupInterval(w) }, { "nextAt", Db.GroupNextAt(w) }, { "minGap", Db.GroupMinGap }, { "gold", Db.WaveGold(c, w) }, { "essence", Db.EssenceOf(c, w) },
            });
        }
        return new Dictionary<string, object>
        {
            { "i", c.index }, { "name", c.name }, { "theme", c.theme }, { "rule", c.ruleName }, { "ruleDesc", c.ruleDesc }, { "tip", c.tip }, { "rank", Db.RecRank[c.index - 1] },
            { "mult", new Dictionary<string, object> { { "enemy_hp", c.enemyHp }, { "enemy_atk", c.enemyAtk }, { "enemy_armor", c.enemyAmr }, { "hero_hp", c.heroHp }, { "hero_atk", c.heroAtk }, { "hero_armor", c.heroAmr } } },
            { "waves", waves }, { "real", real },
        };
    }

    static float[] Four(WaveScale s) => new[] { s.hpScaleMon, s.atkScaleMon, s.hpScaleBoss, s.atkScaleBoss };

    // ---------------- writing ----------------
    /// Same limits as StatConfig, so nothing is written that the game would throw away.
    static void SetCell(Dictionary<string, string> f)
    {
        string file = Get(f, "file"), id = Get(f, "id"), col = Get(f, "col"), keyCol;
        float min = 0f, max = 1e7f; bool whole = false; string name = col, word = null;      // word: the cell holds text, not a number
        if (file == "enemies")
        {
            if (!Db.Enemies.TryGetValue(id, out var e)) throw new Refused(400, "Không có quái " + id);
            keyCol = "id";
            if (col == "type") word = StatConfig.TryType(Get(f, "value"), out var t) ? StatConfig.TypeNames[(int)t] : throw new Refused(400, "Loại quái phải là " + string.Join(", ", StatConfig.TypeNames));
            else if (col == "group")
            {
                word = Get(f, "value").Trim();
                if (word == "" || word.Length > 24 || !Array.TrueForAll(word.ToCharArray(), ch => char.IsLetterOrDigit(ch) || ch == '_' || ch == '-' || ch == ' ')) throw new Refused(400, "Phe chỉ gồm chữ, số, dấu cách, - và _, tối đa 24 ký tự.");
            }
            else if (col == "hp" || col == "atk_speed") min = 1f; else if (col == "skill_cd" && e.skill != null) min = 0.5f; else if (col == "knockback" || col == "dodge" || col == "cc_taken") max = 1f; else if (col == "splash") max = 10f;
        }
        else if (file == "campaigns") { keyCol = "camp"; if (col == "enemy_hp" || col == "hero_hp") min = 0.01f; }
        else if (file == "level_rules")
        {
            keyCol = "key"; int form = id[id.Length - 1] - '0';
            if (id == "same_hero_bonus") { max = StatConfig.MaxXp; whole = true; name = "XP thưởng khi trùng loại"; }
            else if (id == "stat_per_level") { max = StatConfig.MaxMult; name = "HP, ATK cộng thêm mỗi level"; }
            else if (form < 2 || form > Db.MaxForm) throw new Refused(400, "Không có luật " + id);
            else if (id == "evolve_stat_" + form) { min = 0.01f; max = StatConfig.MaxMult; name = "Hệ số HP, ATK của dạng " + form; }
            else if (id == "evolve_level_" + form) { min = form > 2 ? Db.EvolveLevel[form - 3] + 1 : 2; max = form < Db.MaxForm ? Db.EvolveLevel[form - 1] - 1 : Db.MaxLevel; whole = true; name = "Level lên dạng " + form; }
            else throw new Refused(400, "Không có luật " + id);
        }
        else if (file == "battle_rules")
        {
            keyCol = "key";
            switch (id)
            {
                case "suddenDeathTime": name = "Thời điểm bắt đầu Sudden Death"; max = StatConfig.MaxRuleTime; break;
                case "suddenDeathRushAfter": name = "Thời gian tới lúc quái tràn xuống tường"; max = StatConfig.MaxRuleTime; break;
                case "suddenDeathDmgMult": name = "Hệ số sát thương"; max = StatConfig.MaxMult; break;
                case "suddenDeathShieldCut": name = "Phần khiên bị giảm"; max = 1f; break;
                case "suddenDeathHealCut": name = "Phần hồi máu bị giảm"; max = 1f; break;
                case "suddenDeathIgnoreCC": name = "Bỏ qua khống chế"; max = 1f; whole = true; break;
                default: throw new Refused(400, "Không có luật " + id);
            }
        }
        else throw new Refused(400, "Unknown file.");
        float v = 0f;
        if (word == null && (!float.TryParse(Get(f, "value"), NumberStyles.Float, CultureInfo.InvariantCulture, out v) || !(v >= min && v <= max)))
            throw new Refused(400, name + " phải là số từ " + Num(min) + " đến " + Num(max));
        if (whole && v != Mathf.Floor(v)) throw new Refused(400, name + " phải là số nguyên.");

        string text = ReadAll(file), nl = text.Contains("\r\n") ? "\r\n" : "\n";
        var lines = text.Replace("\r\n", "\n").Split('\n'); List<string> head = null; char sep = ','; int at = -1;
        for (int i = 0; i < lines.Length; i++)
        {
            string line = lines[i].TrimStart('\uFEFF');
            if (line.Trim(' ', ',', ';', '\t') == "") continue;
            if (head == null) { sep = Separator(line); head = Cells(line, sep).ConvertAll(h => h.Trim(' ', '"').ToLowerInvariant()); continue; }
            var cells = Cells(line, sep); int k = head.IndexOf(keyCol);
            if (k >= 0 && k < cells.Count && cells[k].Trim(' ', '"') == id) at = i;      // the last row counts, as in the game
        }
        int x = head == null ? -1 : head.IndexOf(col);
        if (x < 0) throw new Refused(400, file + ".csv không có cột " + col);
        if (at < 0) throw new Refused(400, file + ".csv không có dòng " + id);
        var row = Cells(lines[at], sep);
        while (row.Count <= x) row.Add("");
        row[x] = word ?? Cell(v, sep);
        lines[at] = string.Join(sep.ToString(), row.ToArray());
        WriteAll(file, string.Join(nl, lines));
    }

    /// xp: the total XP of level 1, 2, 3 and so on.
    static void SetLevels(Dictionary<string, string> f)
    {
        if (Get(f, "base") != Stamp("levels")) throw new Refused(409, "levels.csv vừa bị sửa ở chỗ khác, đã tải lại bản mới. Hãy sửa lại bước vừa rồi.");
        var xp = new List<int>();
        foreach (var s in Get(f, "xp").Split(','))
        {
            int last = xp.Count > 0 ? xp[xp.Count - 1] : 0;
            if (!int.TryParse(s, NumberStyles.None, CultureInfo.InvariantCulture, out int v)) throw new Refused(400, "XP của level " + (xp.Count + 1) + " phải là số nguyên.");
            if (v <= last) throw new Refused(400, xp.Count == 0 ? "XP của level 1 phải từ 1 trở lên." : "Level " + (xp.Count + 1) + " phải cần nhiều hơn level " + xp.Count + " (" + last + " XP).");
            if (v > StatConfig.MaxXp) throw new Refused(400, "Tối đa " + StatConfig.MaxXp + " XP.");
            xp.Add(v);
        }
        int evolve = Db.EvolveLevel[Db.EvolveLevel.Length - 1];
        if (xp.Count < evolve) throw new Refused(400, "Hero tiến hóa lần cuối ở level " + evolve + ", nên phải có ít nhất " + evolve + " level.");
        if (xp.Count > MaxLevels) throw new Refused(400, "Tối đa " + MaxLevels + " level.");
        char sep = ','; string nl = "\n";
        if (File.Exists(Csv("levels"))) { string old = ReadAll("levels"); sep = Separator(old.Split('\n')[0]); if (old.Contains("\r\n")) nl = "\r\n"; }
        var sb = new StringBuilder("level" + sep + "xp" + nl);
        for (int l = 1; l <= xp.Count; l++) sb.Append(l).Append(sep).Append(xp[l - 1]).Append(nl);
        WriteAll("levels", sb.ToString());
    }

    static string Cell(float v, char sep) => sep == ',' ? Num(v) : Num(v).Replace('.', ',');

    /// plan: one line per wave, | between the groups, "id*3+id" inside a group. scales: one line per wave, the four numbers of wave_scale.csv.
    /// Only what is sent is written. A wave that moves takes its scale along, so both files change together or not at all.
    static void SetWaves(Dictionary<string, string> f)
    {
        int camp = Int(f, "camp", 0);
        if (camp < 1 || camp > Db.Camps.Count) throw new Refused(400, "Unknown camp.");
        foreach (var file in new[] { "waves", "wave_scale" })
            if (Get(f, file == "waves" ? "base" : "baseScales") != Stamp(file)) throw new Refused(409, file + ".csv vừa bị sửa ở chỗ khác, đã tải lại bản mới. Hãy sửa lại bước vừa rồi.");
        var plan = f.ContainsKey("plan") ? ReadPlan(f) : null;
        var scales = f.ContainsKey("scales") ? ReadScales(f) : null;
        int waves = plan != null ? plan.Count : Db.Camp(camp).waves;
        if ((scales != null ? scales.Count : Db.Camp(camp).waves) != waves) throw new Refused(400, "Mỗi wave cần đúng một dòng scale.");
        if (plan != null && scales != null) { NeedFree("waves"); NeedFree("wave_scale"); }
        if (plan != null) WriteWaves(camp, plan);
        if (scales != null) WriteScales(camp, scales);
    }

    static List<float[]> ReadScales(Dictionary<string, string> f)
    {
        var l = new List<float[]>(); string[] names = { "Scale HP quái", "Scale ATK quái", "Scale HP elite, boss", "Scale ATK elite, boss" };
        foreach (var line in Get(f, "scales").Split('\n'))
        {
            var c = line.Split(','); var v = new float[4];
            if (c.Length != 4) throw new Refused(400, "Mỗi wave cần 4 hệ số.");
            for (int i = 0; i < 4; i++)
            {
                float min = i % 2 == 0 ? StatConfig.MinHpScale : 0f;
                if (!float.TryParse(c[i], NumberStyles.Float, CultureInfo.InvariantCulture, out v[i]) || !(v[i] >= min && v[i] <= StatConfig.MaxMult))
                    throw new Refused(400, names[i] + " của wave " + (l.Count + 1) + " phải là số từ " + Num(min) + " đến " + Num(StatConfig.MaxMult));
            }
            l.Add(v);
        }
        return l;
    }

    static List<List<List<EnemyDef>>> ReadPlan(Dictionary<string, string> f)
    {
        var plan = new List<List<List<EnemyDef>>>();
        foreach (var w in Get(f, "plan").Split('\n'))
        {
            var turns = new List<List<EnemyDef>>();
            foreach (var t in w.Split('|'))
            {
                var g = new List<EnemyDef>();
                foreach (var u in t.Split(','))
                {
                    var p = u.Split('*');
                    if (p.Length != 2 || !Db.Enemies.TryGetValue(p[0], out var e) || !int.TryParse(p[1], out int n) || n < 1 || n > 50) throw new Refused(400, "Không hiểu '" + u + "'");
                    for (int i = 0; i < n; i++) g.Add(e);
                }
                turns.Add(g);
            }
            if (turns.Count > 20) throw new Refused(400, "Tối đa 20 lượt mỗi wave.");
            plan.Add(turns);
        }
        if (plan.Count > 40) throw new Refused(400, "Tối đa 40 wave mỗi camp.");
        return plan;
    }

    static List<KeyValuePair<string, int>> Runs(List<EnemyDef> g)
    {
        var l = new List<KeyValuePair<string, int>>();
        foreach (var e in g)
            if (l.Count > 0 && l[l.Count - 1].Key == e.id) l[l.Count - 1] = new KeyValuePair<string, int>(e.id, l[l.Count - 1].Value + 1);
            else l.Add(new KeyValuePair<string, int>(e.id, 1));
        return l;
    }

    /// The whole file, with this camp replaced (0 = none).
    static void WriteWaves(int camp, List<List<List<EnemyDef>>> plan)
    {
        char sep = ','; string nl = "\n";
        if (File.Exists(Csv("waves"))) { string old = ReadAll("waves"); sep = Separator(old.Split('\n')[0]); if (old.Contains("\r\n")) nl = "\r\n"; }
        var sb = new StringBuilder("camp,wave,turn,units".Replace(',', sep) + nl);
        foreach (var c in Db.Camps)
            for (int w = 1; w <= (c.index == camp ? plan.Count : c.waves); w++)
            {
                var turns = c.index == camp ? plan[w - 1] : Db.WaveGroups(c, w);
                for (int t = 0; t < turns.Count; t++)
                    sb.Append(c.index).Append(sep).Append(w).Append(sep).Append(t + 1).Append(sep)
                        .Append(string.Join(" + ", Runs(turns[t]).ConvertAll(r => r.Value > 1 ? r.Key + "*" + r.Value : r.Key).ToArray())).Append(nl);
            }
        WriteAll("waves", sb.ToString());
    }

    static void WriteScales(int camp, List<float[]> scales)
    {
        char sep = ','; string nl = "\n";
        if (File.Exists(Csv("wave_scale"))) { string old = ReadAll("wave_scale"); sep = Separator(old.Split('\n')[0]); if (old.Contains("\r\n")) nl = "\r\n"; }
        var sb = new StringBuilder("camp,wave,hpScaleMon,atkScaleMon,hpScaleBoss,atkScaleBoss".Replace(',', sep) + nl);
        foreach (var c in Db.Camps)
            for (int w = 1; w <= (c.index == camp ? scales.Count : c.waves); w++)
            {
                sb.Append(c.index).Append(sep).Append(w);
                foreach (float v in c.index == camp ? scales[w - 1] : Four(c.ScaleOf(w))) sb.Append(sep).Append(Cell(v, sep));
                sb.Append(nl);
            }
        WriteAll("wave_scale", sb.ToString());
    }

    static char Separator(string head) => head.IndexOf(';') >= 0 ? ';' : head.IndexOf('\t') >= 0 ? '\t' : ',';
    /// Raw cells: quotes stay, so untouched cells are written back exactly as they were.
    static List<string> Cells(string line, char sep)
    {
        var res = new List<string>(); int from = 0; bool quoted = false;
        for (int i = 0; i < line.Length; i++)
            if (line[i] == '"') quoted = !quoted;
            else if (line[i] == sep && !quoted) { res.Add(line.Substring(from, i - from)); from = i + 1; }
        res.Add(line.Substring(from));
        return res;
    }
    static string ReadAll(string name)
    {
        using (var s = new FileStream(Csv(name), FileMode.Open, FileAccess.Read, FileShare.ReadWrite | FileShare.Delete))
        using (var r = new StreamReader(s, new UTF8Encoding(false), false)) return r.ReadToEnd();      // a BOM stays part of the text and is written back
    }
    static Refused Held(string name) { busy.Add(name); return new Refused(423, name + ".csv đang mở trong chương trình khác. Đóng file đó rồi sửa lại ở đây."); }
    static void NeedFree(string name)
    {
        if (!File.Exists(Csv(name))) return;
        try { using (new FileStream(Csv(name), FileMode.Open, FileAccess.Write, FileShare.ReadWrite | FileShare.Delete)) { } }
        catch (Exception e) when (e is IOException || e is UnauthorizedAccessException) { throw Held(name); }
    }
    static void WriteAll(string name, string text)
    {
        var data = new UTF8Encoding(false).GetBytes(text);
        try { using (var s = new FileStream(Csv(name), FileMode.OpenOrCreate, FileAccess.Write, FileShare.ReadWrite | FileShare.Delete)) { s.SetLength(0); s.Write(data, 0, data.Length); } }
        catch (Exception e) when (e is IOException || e is UnauthorizedAccessException) { throw Held(name); }
        Console.WriteLine(DateTime.Now.ToString("HH:mm:ss") + "  " + name + ".csv saved");
    }
}
