using System;
using System.Globalization;
using SB;
public static class BotMain
{
    /// HP and ATK of a camp's monsters x k, on top of campaigns.csv.
    static readonly System.Collections.Generic.Dictionary<int, float[]> fromFile = new System.Collections.Generic.Dictionary<int, float[]>();
    static void Mult(int camp, float k)
    {
        var c = Db.Camp(camp);
        if (!fromFile.TryGetValue(camp, out var f)) fromFile[camp] = f = new[] { c.enemyHp, c.enemyAtk };
        c.enemyHp = f[0] * k; c.enemyAtk = f[1] * k;
    }
    public static int Main(string[] a)
    {
        StatConfig.HeadlessDir = "../../../SlotBattlerUnity/SlotBattler/Assets/Resources/Config";
        Save.persist = false; Sfx.mute = true;
        int runs = 30; string tune = null; bool journey = false, upgrade = true, stars = true; int star = 0; string levels = null; string camps = null; float skill = 1f; System.Collections.Generic.List<string> deck;
        foreach (var s in a)
        {
            int eq = s.IndexOf('=');
            if (eq < 0) { runs = int.Parse(s); continue; }
            string k = s.Substring(0, eq), v = s.Substring(eq + 1);
            if (k == "journey") { journey = v == "1"; continue; }
            if (k == "upgrade") { upgrade = v == "1"; continue; }
            if (k == "stars") { stars = v == "1"; continue; }
            if (k == "star") { star = int.Parse(v); continue; }
            if (k == "levels") { levels = v; continue; }
            if (k == "camps") { camps = v; continue; }
            if (k == "skill") { skill = float.Parse(v, CultureInfo.InvariantCulture); continue; }
            if (k == "focus") { BalanceBot.Focus = float.Parse(v, CultureInfo.InvariantCulture); continue; }
            if (k == "prices") { Db.CardPrices = Array.ConvertAll(v.Split(','), int.Parse); continue; }
            if (k == "income") { var q = v.Split(','); Db.EssencePerWave = int.Parse(q[0]); Db.EssenceElite = int.Parse(q[1]); continue; }
            if (k == "reroll") { Db.RerollCostBase = int.Parse(v); continue; }
            if (k == "rerolls") { BalanceBot.Rerolls = v == "1"; continue; }
            if (k == "wanted") { BalanceBot.Wanted = int.Parse(v); continue; }
            if (k == "deck") { deck = new System.Collections.Generic.List<string>(); foreach (var n in v.Split('+')) foreach (var h in Db.Heroes) if (h.name.StartsWith(n, StringComparison.OrdinalIgnoreCase)) deck.Add(h.id); BalanceBot.DefaultDeck = deck; continue; }
            if (k == "tune") { tune = v; continue; }
            if (k == "mult") { var q = v.Split(','); for (int i = 0; i < q.Length; i++) Mult(i + 1, float.Parse(q[i], CultureInfo.InvariantCulture)); continue; }
            var f = typeof(Balance).GetField(k);
            if (f == null) { Console.WriteLine("unknown " + k); return 1; }
            if (f.FieldType == typeof(bool)) f.SetValue(null, v == "1" || v == "true");
            else f.SetValue(null, float.Parse(v, CultureInfo.InvariantCulture));
        }
        int[] lv = Db.RecRank;
        if (levels != null) { var p = levels.Split(','); lv = new int[p.Length]; for (int i = 0; i < p.Length; i++) lv[i] = int.Parse(p[i]); }
        if (journey) { Console.Write(BalanceBot.JourneyReport(runs, skill, upgrade, stars)); return 0; }
        if (tune != null)
        {
            var tg = tune.Split(',');
            for (int c = 1; c <= 7; c++)
            {
                if (camps != null && camps.IndexOf((char)('0' + c)) < 0) continue;
                float target = float.Parse(tg[Math.Min(c - 1, tg.Length - 1)], CultureInfo.InvariantCulture);
                float lo = 0.1f, hi = 12f;
                for (int it = 0; it < 9; it++)
                {
                    float mid = (lo + hi) / 2f; Mult(c, mid);
                    int wins = 0;
                    for (int i = 0; i < runs; i++) if (BalanceBot.Play(c, lv[Math.Min(c - 1, lv.Length - 1)], star, 5000 + i * 7919 + c * 31 + it * 101, null, skill).won) wins++;
                    if (wins / (float)runs > target) lo = mid; else hi = mid;
                }
                float best = (float)Math.Round((lo + hi) / 2f, 2); Mult(c, best);
                Console.WriteLine("camp " + c + " mult " + best.ToString(CultureInfo.InvariantCulture));
            }
        }
        for (int c = 1; c <= 7; c++)
        {
            if (camps != null && camps.IndexOf((char)('0' + c)) < 0) continue;
            Console.Write(BalanceBot.Line(c, lv[Math.Min(c - 1, lv.Length - 1)], star, runs, skill));
        }
        return 0;
    }
}
