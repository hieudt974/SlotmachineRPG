using System;
using System.Collections.Generic;
using SB;
/// Rule checks for the slot machine and the hero field: bash Tools/dev/rules.sh (prints one line per rule, exit code 1 on a failure).
public static class RulesTest
{
    static int fails;
    static readonly Dictionary<string, int> bad = new Dictionary<string, int>(), n = new Dictionary<string, int>();
    static void Check(string rule, bool ok)
    {
        n[rule] = (n.TryGetValue(rule, out int c) ? c : 0) + 1;
        if (!ok) { bad[rule] = (bad.TryGetValue(rule, out int b) ? b : 0) + 1; fails++; }
    }

    /// One hero against one motionless monster; returns the damage of a single hit.
    static float Hit(string hero, string enemy, DmgKind kind, Action<Unit, Unit> prep = null)
    {
        var run = new RunState(Db.Camp(1), new List<string> { hero, "H_KNIGHT", "H_AXE", "H_BLADE", "H_MAGE" }, 5);
        run.wave = 1; run.PlaceNew(0);
        var sim = new BattleSim(run, true);
        var e = sim.SpawnTest(Db.Enemy(enemy), new UnityEngine.Vector2(0, 5));
        e.baseAmr = 0; e.spawnT = 0; e.maxHp = e.hp = 10000f;
        prep?.Invoke(sim.heroes[0], e);
        float hp = e.hp + e.ShieldTotal;
        sim.Damage(sim.heroes[0], e, 100f, kind);
        return hp - e.hp - e.ShieldTotal;
    }
    /// Waves come in groups from the top of the visible field, a strong team is not kept waiting and a weak one falls.
    static void Waves()
    {
        Check("config: the CSV files have no problems", StatConfig.Problems.Count == 0);
        {
            bool exact = true; var rnd = new Random(1);
            foreach (var c in Db.Camps)
            {
                foreach (var k in c.scales) { k.hpScaleMon = 1f + (float)rnd.NextDouble(); k.atkScaleMon = 2f + (float)rnd.NextDouble(); k.hpScaleBoss = 3f + (float)rnd.NextDouble(); k.atkScaleBoss = 4f + (float)rnd.NextDouble(); }
                foreach (var d in Db.Enemies.Values)
                    for (int w = 1; w <= c.waves; w++)
                    {
                        var e = new BattleSim(new RunState(c, new List<string>(Db.StarterDeck), 1) { wave = w }, true).SpawnTest(d, new UnityEngine.Vector2(0, 9f));
                        bool boss = d.type == EnemyType.Elite || d.type == EnemyType.Boss || d.type == EnemyType.RaidBoss; var k = c.scales[w - 1];
                        float hp = d.hp * c.enemyHp * (boss ? k.hpScaleBoss : k.hpScaleMon), atk = d.atk * c.enemyAtk * (boss ? k.atkScaleBoss : k.atkScaleMon);
                        if (Math.Abs(e.maxHp - hp) > 0.001f * hp || Math.Abs(e.Atk - atk) > 0.001f * atk || Math.Abs(e.Amr - d.amr * c.enemyAmr) > 0.01f) exact = false;
                    }
            }
            StatConfig.Reapply();
            Check("battle: a monster has the stats of enemies.csv x campaigns.csv x the scale of its wave", exact);
        }
        foreach (var c in Db.Camps)
        {
            int last = 0;
            for (int w = 1; w <= c.waves; w++)
            {
                var groups = Db.WaveGroups(c, w); int count = 0, big = 0;
                foreach (var g in groups) foreach (var d in g) { count++; if (d.type != EnemyType.Normal) big++; }
                // the first wave of a camp is a warm-up, small on purpose (picked 2026-12-26)
                if (w == 1) Check("waves: the first wave has at least 2 enemies", count >= 2);
                else Check("waves: at least 2 groups and 5 enemies after the first wave", groups.Count >= 2 && count >= 5);
                Check("waves: elites and bosses exactly on their waves", (big > 0) == (Db.TypeOfWave(c, w) != WaveType.Normal));
                if (w == c.waves) Check("waves: the last wave is bigger than the first", count > last * 2);
                if (w == 1) last = count;

                foreach (bool strong in new[] { true, false })
                {
                    var run = new RunState(c, new List<string>(Db.StarterDeck), 7 * w);
                    for (int i = 0; i < 5; i++) { run.deckSave[i] = new HeroSave { id = run.deck[i].id, level = strong ? 60 : 1 }; run.PlaceNew(i, strong ? 20 : 1); }
                    run.wave = w; run.wallHp = 1000000;
                    var sim = new BattleSim(run); int fromTheRoad = 0;
                    sim.onSpawn = u =>
                    {
                        if (u.isHero) return;
                        fromTheRoad++;
                        float head = u.IsBoss ? 5.1f : u.IsBig ? 2.8f : 2.3f;      // tallest sheet of each class
                        Check("spawn: the whole body is on the screen, under the top bar", u.pos.y + head <= Db.ViewTop + 0.05f && Math.Abs(u.pos.x) <= Db.FieldHalfW);
                    };
                    int guard = 0; bool inside = true;
                    while (!sim.finished && guard++ < 6000)
                    {
                        sim.Step(0.05f);
                        foreach (var u in sim.enemies) if (!u.dead && Math.Abs(u.pos.x) > (u.IsBoss ? Db.BossHalfW : u.IsBig ? Db.EliteHalfW : Db.FieldHalfW) + 0.01f) inside = false;
                    }
                    Check("battle: nobody is cut off by the side of the screen", inside);
                    Check("battle: always ends", sim.finished);
                    Check("spawn: every group arrives", sim.GroupsOut == groups.Count && fromTheRoad >= count && sim.killed + sim.leaked == sim.totalEnemies);
                    if (strong) Check("battle: a far stronger team clears a wave within 30s", sim.AliveHeroes >= 4 && sim.time < 30f);
                    else if (w >= 5 && c.index >= 2) Check("battle: a far weaker team is wiped out", sim.AliveHeroes == 0);
                }
            }
        }
    }
    static bool Near(float a, float b) => Math.Abs(a - b) < 0.6f;

    /// The type column: raid bosses are bosses, objects stand still and are not needed for the win.
    static void Types()
    {
        var goblin = Db.Enemy("mon_thorn_goblin"); var camp = Db.Camp(1); var plan = camp.plan;
        try
        {
            goblin.type = EnemyType.Object;
            camp.plan = new List<List<List<EnemyDef>>> { new List<List<EnemyDef>> { new List<EnemyDef> { goblin, goblin, Db.Enemy("mon_thorn_archer") }, new List<EnemyDef> { goblin, Db.Enemy("mon_thorn_archer") } } };
            var run = NewRun("H_BOW", 4); run.deckSave[0].level = 40; run.wallHp = 1000000;
            var sim = new BattleSim(run); bool still = true; var from = new Dictionary<Unit, UnityEngine.Vector2>();
            sim.onSpawn = u => { if (!u.isHero && u.IsObject) { from[u] = u.pos; u.maxHp = u.hp = 1e7f; } };
            for (int i = 0; i < 6000 && !sim.finished; i++) { sim.Step(0.05f); foreach (var o in from) still &= o.Key.pos == o.Value; }
            Check("types: a wave is won with its objects still standing", sim.finished && sim.won && sim.totalEnemies == 2 && sim.killed == 2 && from.Count == 3 && Db.TypeOfWave(camp, 1) == WaveType.Normal);
            Check("types: objects never move and count in no wave type", still);
            goblin.type = EnemyType.RaidBoss;
            Check("types: a raid boss makes a boss wave and is a boss in battle", Db.TypeOfWave(camp, 1) == WaveType.Boss && new BattleSim(NewRun("H_BOW", 4), true).SpawnTest(goblin, new UnityEngine.Vector2(0, 9f)).IsBoss);
        }
        finally { camp.plan = plan; StatConfig.Reapply(); }
        Check("types: every monster has its type and group from enemies.csv", goblin.type == EnemyType.Normal && new List<EnemyDef>(Db.Enemies.Values).TrueForAll(e => e.group != ""));
    }

    /// Sudden Death: more damage, hardly any shields and heals, no crowd control, for both sides and for what is already on the field.
    static void SuddenDeath()
    {
        var R = Db.Rules; float keepS = 1f - R.suddenDeathShieldCut, keepH = 1f - R.suddenDeathHealCut;
        var run = NewRun("H_KNIGHT", 5); var sim = new BattleSim(run, true); var h = sim.heroes[0]; h.baseAmr = 0;
        var e = sim.SpawnTest(Db.Enemy("mon_thorn_goblin"), new UnityEngine.Vector2(0, 5)); e.baseAmr = 0; e.spawnT = 0;
        foreach (var u in new[] { h, e }) { u.maxHp = u.hp = 10000f; sim.Shield(null, u, 100f, -1f); sim.Stun(u, 5f); sim.Slow(u, 0.5f, 5f); }
        Check("sudden death: crowd control works before it", h.HardCc && e.HardCc && h.slowT > 0 && e.slowT > 0);
        sim.StartSuddenDeath();
        Check("sudden death: running stuns and slows end on both sides", !h.HardCc && !e.HardCc && h.slowT <= 0 && e.slowT <= 0);
        Check("sudden death: standing shields shrink", Near(h.ShieldTotal, 100f * keepS) && Near(e.ShieldTotal, 100f * keepS));
        foreach (var u in new[] { h, e })
        {
            sim.Stun(u, 5f); sim.Freeze(u, 5f); sim.Slow(u, 0.5f, 5f); sim.Knockback(u, UnityEngine.Vector2.up, 2f, 0.3f);
            Check("sudden death: no new crowd control on either side", !u.HardCc && !u.Frozen && u.slowT <= 0 && u.kbT <= 0);
            u.shields.Clear(); sim.Shield(null, u, 1000f, -1f);
            Check("sudden death: new shields are cut", Near(u.ShieldTotal, 1000f * keepS));
            u.shields.Clear(); sim.Damage(null, u, 100f, DmgKind.Skill);
            Check("sudden death: damage is multiplied on both sides", Near(10000f - u.hp, 100f * R.suddenDeathDmgMult));
            float hp = u.hp = 5000f; sim.Heal(null, u, 1000f);
            Check("sudden death: heals are cut", Near(u.hp - hp, 1000f * keepH));
        }
        var late = sim.SpawnTest(Db.Enemy("mon_mire_shellback"), new UnityEngine.Vector2(2, 9));
        Check("sudden death: monsters that come later bring small shields", Near(late.ShieldTotal, late.maxHp * late.enemy.spawnShieldPct * 0.5f * keepS));

        // a battle nobody can win: it starts at suddenDeathTime and ends
        run = NewRun("H_KNIGHT", 6); run.wallHp = 1000000; sim = new BattleSim(run); float at = -1f; sim.onSuddenDeath = () => at = sim.time;
        sim.heroes[0].maxHp = sim.heroes[0].hp = 1e9f; sim.heroes[0].baseAtk = 0f; sim.onSpawn = u => { u.maxHp = u.hp = 1e9f; };
        for (int i = 0; i < 6000 && !sim.finished; i++) sim.Step(0.05f);
        Check("sudden death: starts at suddenDeathTime, and the battle ends", Math.Abs(at - R.suddenDeathTime) < 0.1f && sim.finished && sim.time < R.suddenDeathTime + R.suddenDeathRushAfter + 30f);
    }

    /// Many more heroes than fit around one target: they fill the ring around it, the rest waits, and nobody is thrown back and forth.
    static void Crowd()
    {
        // a whole boss wave with 17 melee heroes
        for (int seed = 1; seed <= 4; seed++)
        {
            var run = NewRun("H_BOW", seed); run.wave = 10;
            for (int i = 0; i < 17; i++) run.PlaceNew(1 + i % 3, 3);
            var sim = new BattleSim(run); float dt = 1f / 60f, seconds = 0f, top = 0f; int shakes = 0;
            var last = new Dictionary<Unit, UnityEngine.Vector2>(); var way = new Dictionary<Unit, UnityEngine.Vector2>(); var turns = new Dictionary<Unit, List<float>>();
            while (!sim.finished && sim.time < 60f)
            {
                sim.Step(dt);
                foreach (var team in new[] { sim.heroes, sim.enemies })
                    foreach (var u in team)
                    {
                        if (u.dead || u.spawnT > 0 || u.kbT > 0 || u.airT > 0 || u.casting != null || u.stealthT > 0) { last.Remove(u); way.Remove(u); continue; }
                        if (u.IsBoss && u.entered) top = Math.Max(top, u.pos.y);
                        seconds += dt;
                        if (last.TryGetValue(u, out var p))
                        {
                            var v = (u.pos - p) / dt;
                            if (v.magnitude > 0.25f)
                            {
                                if (way.TryGetValue(u, out var w) && UnityEngine.Vector2.Dot(v, w) < 0f)
                                {   // three turns within 0.6 seconds are seen as shaking
                                    if (!turns.TryGetValue(u, out var l)) turns[u] = l = new List<float>();
                                    l.RemoveAll(x => x < sim.time - 0.6f); l.Add(sim.time);
                                    if (l.Count >= 3) { shakes++; l.Clear(); }
                                }
                                way[u] = v;
                            }
                            else way.Remove(u);
                        }
                        last[u] = u.pos;
                    }
            }
            Check("crowd: units do not shake when there is no room (less than once a minute each)", shakes / (seconds / 60f) < 1f);
            Check("crowd: a boss is not shoved up under the top bar", top <= Db.SpawnY(Db.Enemy(run.camp.boss)) + 0.05f);
        }
        // one big monster that does not fall
        var r = NewRun("H_KNIGHT", 7); for (int i = 0; i < 16; i++) r.PlaceNew(1 + i % 3, 1);
        var s = new BattleSim(r, true); var big = s.SpawnTest(Db.Enemy("mon_thorn_shroom"), new UnityEngine.Vector2(0, 5f)); big.maxHp = big.hp = 1e9f; big.moveSpd = 0f; big.baseAtk = 0f; big.skillCdBase = 0f;
        for (int i = 0; i < 900; i++) s.Step(1f / 60f);
        int fight = 0, wait = 0, both = 0; float close = 9f;
        foreach (var u in s.heroes)
        {
            if (u.foe == big) fight++; else if (u.waits) wait++;
            foreach (var o in s.heroes) if (o != u && u.foe == big && o.foe == big) { both++; close = Math.Min(close, UnityEngine.Vector2.Distance(o.pos, u.pos)); }
        }
        Check("crowd: at least 10 melee heroes get at one elite (" + fight + " fight, " + wait + " wait)", fight >= 10 && fight + wait == 17);
        Check("crowd: those who fight side by side can be told apart", both > 0 && close > 0.6f);
    }

    /// Missing or broken cells of the monster, scale and rule files are reported, and the game still runs.
    static void BrokenConfig()
    {
        string real = StatConfig.HeadlessDir, dir = System.IO.Path.Combine(System.IO.Path.GetTempPath(), "sb_rules_" + Guid.NewGuid().ToString("N"));
        System.IO.Directory.CreateDirectory(dir);
        foreach (var f in System.IO.Directory.GetFiles(real, "*.csv")) System.IO.File.Copy(f, System.IO.Path.Combine(dir, System.IO.Path.GetFileName(f)));
        var con = Console.Out; Console.SetOut(System.IO.TextWriter.Null); StatConfig.HeadlessDir = dir;
        int Try(string file, Func<string, string> change)
        {
            string p = System.IO.Path.Combine(dir, file + ".csv"), old = System.IO.File.ReadAllText(p), now = change(old);
            if (now == null) System.IO.File.Delete(p); else System.IO.File.WriteAllText(p, now);
            Db.Reload(); int n = StatConfig.Problems.Count; System.IO.File.WriteAllText(p, old); return now == old ? -1 : n;
        }
        try
        {
            int waves = 0; foreach (var c in Db.Camps) waves += c.waves;
            Check("config files: a clean copy has no problems", Try("heroes", t => t + " ") == 0);
            Check("config files: an unknown monster type is reported", Try("enemies", t => t.Replace(",ELITE,3000", ",MINIBOSS,3000")) == 1);
            Check("config files: a monster without HP is reported", Try("enemies", t => t.Replace("Thorn Goblin,NORMAL,300,", "Thorn Goblin,NORMAL,,")) == 1 && Db.Enemy("mon_thorn_goblin").hp == 1f);
            Check("config files: type names work in any case", Try("enemies", t => t.Replace("BOSS,20000", "raid boss,20000")) == 0 && Db.Enemy("mon_thorn_boar").type == EnemyType.RaidBoss);
            Check("config files: a missing scale file is reported, every wave stays at 1", Try("wave_scale", t => null) == 1 + waves && Db.Camp(3).ScaleOf(5).hpScaleMon == 1f);
            Check("config files: the four scales count, a wave too many is reported", Try("wave_scale", t => System.Text.RegularExpressions.Regex.Replace(t, "(?m)^1,2,[^\r\n]*", "1,2,1.5,1.6,2.5,2.6") + "1,99,1,1,1,1\n") == 1
                && Db.Camp(1).ScaleOf(2).hpScaleMon == 1.5f && Db.Camp(1).ScaleOf(2).atkScaleMon == 1.6f && Db.Camp(1).ScaleOf(2).hpScaleBoss == 2.5f && Db.Camp(1).ScaleOf(2).atkScaleBoss == 2.6f && Db.Camp(1).ScaleOf(1).hpScaleMon == 1f);
            Check("config files: a scale that is empty or 0 HP is reported", Try("wave_scale", t => System.Text.RegularExpressions.Regex.Replace(t, "(?m)^1,2,[^\r\n]*", "1,2,0,,1,1")) == 2);
            Check("config files: missing battle rules are reported, battles still end", Try("battle_rules", t => null) == 7 && Db.Rules.suddenDeathTime > 0f);
            Check("config files: the battle rules count", Try("battle_rules", t => t.Replace("suddenDeathTime,70", "suddenDeathTime,41").Replace("IgnoreCC,1", "IgnoreCC,0")) == 0 && Db.Rules.suddenDeathTime == 41f && !Db.Rules.suddenDeathIgnoreCC);
        }
        finally { StatConfig.HeadlessDir = real; Db.Reload(); Console.SetOut(con); System.IO.Directory.Delete(dir, true); }
        Check("config: the CSV files have no problems", StatConfig.Problems.Count == 0);
    }

    static void Traits()
    {
        Check("trait: flying takes half from melee", Near(Hit("H_KNIGHT", "mon_rock_bat", DmgKind.Basic), 50) && Near(Hit("H_HOOK", "mon_rock_bat", DmgKind.Basic), 100));
        Check("trait: a hooked flyer takes full melee damage", Near(Hit("H_KNIGHT", "mon_rock_bat", DmgKind.Basic, (h, e) => e.groundT = 2f), 100));
        Check("trait: armour halves basic attacks only", Near(Hit("H_KNIGHT", "mon_rock_boulderback", DmgKind.Basic), 50) && Near(Hit("H_KNIGHT", "mon_rock_boulderback", DmgKind.Skill), 100));
        Check("trait: Fern +40% against flying and ranged", Near(Hit("H_BOW", "mon_rock_bat", DmgKind.Basic), 140) && Near(Hit("H_BOW", "mon_thorn_archer", DmgKind.Basic), 140) && Near(Hit("H_BOW", "mon_thorn_goblin", DmgKind.Basic), 100));
        int miss = 0;
        {
            var r = NewRun("H_BLADE", 3); var sm = new BattleSim(r, true); var g = sm.SpawnTest(Db.Enemy("mon_howl_wisp"), new UnityEngine.Vector2(0, 5)); g.spawnT = 0; g.hp = 1e7f;
            for (int i = 0; i < 400; i++) { float hp = g.hp; sm.Damage(sm.heroes[0], g, 50f, DmgKind.Basic); if (hp - g.hp < 1f) miss++; }
        }
        Check("trait: ghosts dodge about 40% of basic attacks", miss > 120 && miss < 200);

        // whole battles: a runner reaches the wall, a bomber dies on contact, a stump leaves two sprouts, the dead rise for Morrow
        var run = NewRun("H_HOOK", 7);
        var sim = new BattleSim(run, true); var rat = sim.SpawnTest(Db.Enemy("mon_band_looter"), new UnityEngine.Vector2(4.5f, 9f)); rat.baseHp = rat.maxHp = rat.hp = 1e7f;
        for (int i = 0; i < 400 && !rat.dead; i++) sim.Step(0.05f);
        Check("trait: a runner goes for the wall", rat.dead && sim.leaked == 1);
        run = NewRun("H_KNIGHT", 8); sim = new BattleSim(run, true); var bomb = sim.SpawnTest(Db.Enemy("mon_fort_sapper"), new UnityEngine.Vector2(0, 7f)); bomb.baseHp = bomb.maxHp = bomb.hp = 1e7f; float before = sim.heroes[0].hp;
        for (int i = 0; i < 300 && !bomb.dead; i++) sim.Step(0.05f);
        Check("trait: a bomber blows itself up", bomb.dead && sim.killed == 1 && sim.heroes[0].hp < before);
        run = NewRun("H_NECRO", 9); sim = new BattleSim(run, true); sim.Step(0.05f);
        Check("summon: Morrow starts with a skeleton", sim.heroes.Count == 2 && sim.AliveHeroes == 1 && sim.HeroCount == 1);
        for (int k = 0; k < 3; k++) { var st = sim.SpawnTest(Db.Enemy("mon_howl_stump"), new UnityEngine.Vector2(k, 9f)); st.spawnT = 0; sim.Damage(sim.heroes[0], st, 1e8f, DmgKind.True); }
        sim.Step(0.05f); int sprouts = 0; foreach (var e in sim.enemies) if (e.enemy.id == "mon_howl_sprout") sprouts++;
        Check("trait: a stump breaks into two sprouts", sprouts == 6);
        Check("summon: the third dead monster rises", sim.heroes.Count == 3);
        run = NewRun("H_TINK", 10); sim = new BattleSim(run, true); sim.Step(0.05f); var tur = sim.heroes[1]; tur.spawnT = 0; sim.Damage(null, tur, 1e8f, DmgKind.True);
        int gone = 0; foreach (var h in sim.heroes) if (h.summon && !h.dead) gone++;
        for (int i = 0; i < 170; i++) sim.Step(0.05f);
        int back = 0; foreach (var h in sim.heroes) if (h.summon && !h.dead) back++;
        Check("summon: Otto rebuilds his turret after 8s", gone == 0 && back == 1);
        run = NewRun("H_HEAL", 11); run.PlaceNew(1); sim = new BattleSim(run, true); var foe = sim.SpawnTest(Db.Enemy("mon_thorn_goblin"), new UnityEngine.Vector2(0, 12f)); foe.moveSpd = 0; sim.heroes[1].hp = 10f;
        for (int i = 0; i < 80; i++) sim.Step(0.05f);
        Check("trait: Mira heals the wounded", sim.heroes[1].hp > 50f);
    }
    static RunState NewRun(string hero, int seed) { var r = new RunState(Db.Camp(1), new List<string> { hero, "H_KNIGHT", "H_AXE", "H_BLADE", "H_MAGE" }, seed); r.wave = 1; r.PlaceNew(0); if (hero == "H_KNIGHT") r.deck[0] = Db.Hero(hero); return r; }
    /// Heroes join with cleared camps, at the rank of the team; the team always holds 5 different heroes.
    /// Missing and broken level files are reported, and the game still gets levels it can run with.
    static void BrokenLevels()
    {
        string real = StatConfig.HeadlessDir, dir = System.IO.Path.Combine(System.IO.Path.GetTempPath(), "sb_rules_" + Guid.NewGuid().ToString("N"));
        System.IO.Directory.CreateDirectory(dir);
        foreach (var f in new[] { "heroes", "enemies", "campaigns", "waves", "wave_scale", "battle_rules" }) System.IO.File.Copy(real + "/" + f + ".csv", dir + "/" + f + ".csv");
        var con = Console.Out; Console.SetOut(System.IO.TextWriter.Null); StatConfig.HeadlessDir = dir;
        bool Try(string levels, string rules)
        {
            if (levels != null) System.IO.File.WriteAllText(dir + "/levels.csv", levels);
            if (rules != null) System.IO.File.WriteAllText(dir + "/level_rules.csv", rules);
            StatConfig.Reapply();
            bool ok = Db.MaxLevel >= Db.MaxForm && Db.LevelXp[0] >= 1 && Db.SameHeroBonus >= 0 && Db.StatPerLevel >= 0f && Db.EvolveLevel[0] > 1 && Db.EvolveLevel[2] <= Db.MaxLevel;
            for (int l = 2; l <= Db.MaxLevel; l++) ok &= Db.XpFor(l) > Db.XpFor(l - 1);
            for (int i = 1; i < 3; i++) ok &= Db.EvolveLevel[i] > Db.EvolveLevel[i - 1];
            for (int f = 1; f <= Db.MaxForm; f++) ok &= Db.FormMult[f] > 0f;
            return ok;
        }
        const string Rules = "key,value\nsame_hero_bonus,2\nstat_per_level,0.5\nevolve_level_2,2\nevolve_level_3,4\nevolve_level_4,6\nevolve_stat_2,1.1\nevolve_stat_3,1.2\nevolve_stat_4,1.3\n";
        try
        {
            Check("level files: both missing is reported, levels still work", Try(null, null) && StatConfig.Problems.Count > 0);
            Check("level files: the numbers of the files count", Try("level,xp\n1,2\n2,5\n3,6\n4,9\n5,12\n6,20\n", Rules) && StatConfig.Problems.Count == 0 && Db.MaxLevel == 6 && Db.XpFor(6) == 20
                && Db.SameHeroBonus == 2 && Db.Form(5) == 3 && Db.Form(6) == 4 && Math.Abs(Db.UnitMult(6) - 3.5f * 1.3f) < 0.001f);
            Check("level files: ; between the cells and decimal commas work", Try("level;xp\n1;2\n2;5\n3;6\n4;9\n5;12\n6;20\n", Rules.Replace(',', ';').Replace("0.5", "0,5")) && StatConfig.Problems.Count == 0 && Db.StatPerLevel == 0.5f);
            Check("level files: XP that falls, is empty or is no number is reported", Try("level,xp\n1,2\n2,1\n3,\n4,abc\n5,12.5\n6,20\n", Rules) && StatConfig.Problems.Count == 4 && Db.XpFor(6) == 20);
            Check("level files: a gap and a double row are reported", Try("level,xp\n1,1\n2,2\n2,3\n4,5\n5,6\n6,7\n7,8\n", Rules) && StatConfig.Problems.Count >= 2 && Db.XpFor(2) == 3 && Db.MaxLevel == 6);
            Check("level files: evolving in the wrong order or past the cap is reported", Try("level,xp\n1,1\n2,2\n3,3\n4,4\n5,5\n", Rules) && StatConfig.Problems.Count == 1);
            Check("level files: a missing and an unknown rule are reported", Try("level,xp\n1,1\n2,2\n3,3\n4,4\n5,5\n6,6\n", Rules.Replace("same_hero_bonus", "twin_bonus")) && StatConfig.Problems.Count == 2 && Db.SameHeroBonus == 0);
        }
        finally { StatConfig.HeadlessDir = real; StatConfig.Reapply(); Console.SetOut(con); System.IO.Directory.Delete(dir, true); }
        Check("config: the CSV files have no problems", StatConfig.Problems.Count == 0);
    }

    static void Joining()
    {
        Save.Load();
        Check("joining: a new game has the 5 starters", Save.D.heroes.Count == 5 && Save.D.deck.Count == 5);
        foreach (var h in Save.D.heroes) h.level = 4;
        Save.D.campCleared = 2; Save.SyncHeroes();
        Check("joining: two camps cleared = two more heroes at the rank of the team", Save.D.heroes.Count == 7 && Save.GetHero("H_HOOK").level == 4 && Save.GetHero("H_NECRO").level == 4 && Save.GetHero("H_TINK") == null);
        Meta.SwapTeam("H_AXE", "H_HOOK");
        Check("team: swap puts the new hero in the same place", Save.D.deck.Count == 5 && Meta.InTeam("H_HOOK") && !Meta.InTeam("H_AXE"));
        Meta.SwapTeam("H_BLADE", "H_HOOK"); Meta.SwapTeam("H_BLADE", "H_LUCK");
        Check("team: no doubles, no heroes you do not own", Save.D.deck.Count == 5 && Meta.InTeam("H_BLADE") && !Meta.InTeam("H_LUCK"));
        Meta.DebugUnlockAll();
        Check("debug: unlock all brings all 10 heroes", Save.D.heroes.Count == 10);
        Save.Load();
    }

    /// Essence: income per wave and the rising price of a reroll.
    static void Essence()
    {
        foreach (var c in Db.Camps)
            for (int w = 1; w <= c.waves; w++)
                Check("essence: 4 per wave, 7 for an elite wave, none for the last", Db.EssenceOf(c, w) == (w == c.waves ? 0 : Db.TypeOfWave(c, w) == WaveType.Elite ? 7 : 4));
        var run = new RunState(Db.Camp(3), new List<string>(Db.StarterDeck), 7);
        run.RollCards(false);
        Check("essence: no reroll without Essence", !run.CanReroll);
        run.GainEssence(5);
        run.Reroll(false); Check("essence: the first reroll costs 1", run.essence == 4 && run.RerollCost == 2);
        run.Reroll(false); Check("essence: the second one costs 2", run.essence == 2 && run.RerollCost == 3 && !run.CanReroll);
        run.RollCards(false); Check("essence: a new offer starts at 1 again", run.RerollCost == 1);
        for (int n = 0; n < 5; n++)
        {
            var rw = new RunState(Db.Camp(3), new List<string>(Db.StarterDeck), 7) { gold = 9999, paidSpinsThisWave = n, spinDiscount = 25 };
            int before = rw.gold; rw.PaySpin();
            Check("cards: Rewind Clock takes 25 gold off one spin", before - rw.gold == 75 + 50 * n && rw.SpinCost == Db.SpinCostAt(n + 1));
        }
        int[] price = { 2, 3, 5, 8 };
        foreach (var c in Db.Cards)
        {
            var r = new RunState(Db.Camp(3), new List<string>(Db.StarterDeck), 7);
            int p = price[(int)c.rarity];
            r.GainEssence(p - 1);
            Check("cards: too little Essence buys nothing and costs nothing", !r.BuyCard(c) && !r.Has(c.id) && r.essence == p - 1);
            r.GainEssence(1);
            Check("cards: 2 / 3 / 5 / 8 Essence by rarity", r.BuyCard(c) && r.Has(c.id) && r.essence == 0);
        }
    }

    /// What the player sees of an area is what it hits: every area effect has a damage (or healing) area with the same middle and size.
    static void Areas()
    {
        var used = new HashSet<string>();
        void Watch(string who, BattleSim sim, float seconds)
        {
            var seen = new List<(string key, bool cone, UnityEngine.Vector2 c, float r, float t)>(); var hit = new List<(bool cone, UnityEngine.Vector2 c, float r, float t)>();
            sim.onAreaVfx = (k, c, r) => seen.Add((k, false, c, r, sim.time));
            sim.onConeVfx = (k, c, d, r) => seen.Add((k, true, c, r, sim.time));
            sim.onDamageArea = (shape, c, d, r, x) => hit.Add((shape == BattleSim.AreaShape.Cone, c, r, sim.time));
            sim.onSupportArea = (c, r) => hit.Add((false, c, r, sim.time));
            for (float t = 0; t < seconds; t += 0.02f)
            {
                foreach (var team in new[] { sim.heroes, sim.enemies }) foreach (var u in team) if (!u.dead && !u.summon) u.hp = Math.Max(u.hp, u.maxHp * 0.9f);
                sim.Step(0.02f);
            }
            foreach (var v in seen)
            {
                bool ok = hit.Exists(h => h.cone == v.cone && Math.Abs(h.r - v.r) < 0.02f && (h.c - v.c).magnitude < 0.02f && Math.Abs(h.t - v.t) < 0.05f);
                Check("areas: an effect covers exactly what it hits", ok); used.Add(v.key);
                if (!ok) Console.WriteLine("FAIL area " + who + ": " + v.key + " r " + v.r);
            }
        }
        foreach (var h in Db.Heroes)
            for (int k = -1; k < h.skills.Length * 2; k++)
            {
                var run = NewRun(h.id, 3); var sim = new BattleSim(run, true); var u = sim.heroes[0]; u.pos = new UnityEngine.Vector2(0, 5); u.maxHp = u.hp = 1e7f;
                if (k >= 0) { var def = h.skills[k / 2][k % 2]; if (def.Active) u.actives.Add(new SkillInst { def = def, timer = 99 }); else u.perks.Add(def.id); }
                for (int i = 0; i < 4; i++) { var e = sim.SpawnTest(Db.Enemy("mon_thorn_goblin"), new UnityEngine.Vector2(i - 1.5f, 6.5f + i % 2)); e.spawnT = 0; e.maxHp = e.hp = 1e7f; e.moveSpd = 0; }
                Watch(h.id + " " + k, sim, 7f);
            }
        foreach (var d in Db.Enemies.Values)
        {
            var run = NewRun("H_KNIGHT", 3); run.PlaceNew(1); var sim = new BattleSim(run, true);
            foreach (var u in sim.heroes) u.maxHp = u.hp = 1e7f;
            var e = sim.SpawnTest(d, new UnityEngine.Vector2(0, sim.heroes[0].pos.y + 4)); e.spawnT = 0; e.maxHp = e.hp = 1e7f;
            Watch(d.id, sim, 12f);
        }
        foreach (var key in new[] { "blast_m", "blast_l", "blast_arcane", "blast_arcane_s", "tide_ring", "banner_ring", "cut_bone", "cut_brass", "quake_dust", "quake_ice", "cut_anchor", "cut_fire", "cut_moon", "anchor_spin", "mon_howl_banshee", "mon_rock_blaster", "mon_band_powder", "mon_fort_thrower" })
            Check("areas: " + key + " is seen in battle", used.Contains(key));
    }

    /// Fern stands still through the three poses, the arrow leaves after half a second and hurts everyone in its narrow lane once.
    static void PowerShot()
    {
        var run = NewRun("H_BOW", 5); var sim = new BattleSim(run, true); var h = sim.heroes[0]; h.pos = new UnityEngine.Vector2(0, 5);
        SkillDef def = null; foreach (var pair in h.hero.skills) foreach (var k in pair) if (k.id == "power_shot") def = k;
        h.actives.Add(new SkillInst { def = def, timer = 99 }); h.atkTimer = 5;
        Unit Foe(float x, float y) { var e = sim.SpawnTest(Db.Enemy("mon_thorn_goblin"), new UnityEngine.Vector2(x, y)); e.spawnT = 0; e.atkTimer = 99; e.moveSpd = 0; e.maxHp = e.hp = 1e6f; return e; }
        var line = new[] { Foe(0, 8), Foe(0, 9.6f), Foe(0, 11.2f) }; var beside = Foe(1.6f, 9);
        int poses = 0, aim = 0, hits = 0; float left = -1; bool still = true;
        sim.onAimedVfx = (key, c, d) => { if (key == "power_aim") aim++; };
        sim.onVfx = (key, c, k) => { if (key == "power_hit") hits++; };
        sim.onProjectile = q => { if (q.sprite == "arrow_power") left = sim.time; };
        float start = sim.time;
        for (int i = 0; i < 130; i++) { sim.Step(0.01f); if (h.PoseFrame >= 0) { poses |= 1 << h.PoseFrame; still &= h.pos.x == 0 && h.pos.y == 5; } }
        Check("power shot: three poses, standing still, one aim line", poses == 7 && still && aim == 1);
        Check("power shot: the arrow leaves after 0.5s", Math.Abs(left - start - 0.5f) < 0.04f);
        Check("power shot: goes through the whole line once, nobody beside it", hits == 3 && Array.TrueForAll(line, e => e.hp < 1e6f) && beside.hp == 1e6f);
    }

    /// A shot that explodes hurts around the spot where the shot is, not around the feet of its target; Power Shot's lane lies on the arrow.
    static void ShotAreas()
    {
        foreach (var (hero, skill, r) in new[] { ("H_MAGE", "", 1.1f), ("H_MAGE", "fireball", 1.7f), ("H_MAGE", "arcane_focus", 1.4f), ("H_LUCK", "dice_roll", 1.7f), ("H_HOOK", "anchor_smash", 1.5f), ("H_BOW", "power_shot", 0f), ("mon_rock_blaster", "", 1.2f), ("mon_fort_thrower", "", 1.1f) })
        {
            bool foe = hero.StartsWith("mon_");
            var sim = new BattleSim(NewRun(foe ? "H_KNIGHT" : hero, 1), true); var h = sim.heroes[0]; h.pos = new UnityEngine.Vector2(0, 3); h.basicCount = skill == "anchor_smash" ? 2 : 3;
            if (foe) h.moveSpd = 0;
            foreach (var pair in h.hero.skills) foreach (var k in pair) if (k.id == skill) { if (k.Active) { h.actives.Add(new SkillInst { def = k, timer = 99 }); h.atkTimer = 99; } else h.perks.Add(k.id); }
            var e = sim.SpawnTest(Db.Enemy(foe ? hero : "mon_thorn_goblin"), new UnityEngine.Vector2(2.4f, 4)); e.spawnT = 0; if (!foe) { e.atkTimer = 99; e.moveSpd = 0; } e.maxHp = e.hp = h.maxHp = h.hp = 1e7f;
            bool seen = false, ok = true; Projectile arrow = null;
            sim.onProjectile = p => { if (p.sprite == "arrow_power") arrow = p; };
            sim.onDamageArea = (shape, c, d, radius, x) =>
            {
                if (skill == "power_shot") { if (shape == BattleSim.AreaShape.Line) { seen = true; lane = (c, d); } return; }
                if (Math.Abs(radius - r) > 0.01f) return;
                var t = foe ? h : e; seen = true; ok &= UnityEngine.Vector2.Distance(c, t.pos + new UnityEngine.Vector2(0, 0.6f)) < 0.05f;
            };
            for (int i = 0; i < 300 && !seen; i++) sim.Step(0.01f);
            if (skill == "power_shot")
            {
                sim.Step(0.05f); var v = arrow.pos - lane.Item1;
                ok = Math.Abs(v.x * lane.Item2.y - v.y * lane.Item2.x) < 0.01f;
            }
            Check("shots: the area lies on the shot (" + hero + " " + skill + ")", seen && ok);
        }
    }
    static (UnityEngine.Vector2, UnityEngine.Vector2) lane;

    /// Cinderjaw keeps breathing: five hits, 350% ATK in all, and he stands still for it.
    static void Breath()
    {
        var sim = new BattleSim(NewRun("H_KNIGHT", 1), true); var h = sim.heroes[0]; h.pos = new UnityEngine.Vector2(0, 3); h.moveSpd = 0; h.atkTimer = 1e6f; h.maxHp = h.hp = 1e8f; h.baseAmr = 0;
        var u = sim.SpawnTest(Db.Enemy("mon_rock_cinderjaw"), new UnityEngine.Vector2(0, 6)); u.spawnT = 0; u.maxHp = u.hp = 1e8f; u.skillTimer = 99; u.atkTimer = 1e6f;
        int hits = 0; float sum = 0, first = -1, last = 0; bool still = true; Zone fire = null; float end = 0; var at = u.pos;
        sim.onZone = z => { if (z.kind == ZoneKind.Aimed) fire = z; };
        sim.onDamage = (t, d, k) => { if (t != h || k != DmgKind.Skill) return; hits++; sum += d; if (first < 0) first = sim.time; last = sim.time; still &= u.pos == at; };
        for (int i = 0; i < 400; i++) { sim.Step(0.01f); if (fire != null && !fire.done) end = sim.time; }
        Check("breath: five hits over 1.2s", hits == 5 && Math.Abs(last - first - 1.2f) < 0.05f);
        Check("breath: 350% ATK in all", Math.Abs(sum / u.Atk / h.DmgTakenMult - 3.5f) < 0.02f);
        Check("breath: he stands still and the fire outlasts the last hit", still && end > last);
        sim = new BattleSim(NewRun("H_KNIGHT", 1), true); h = sim.heroes[0]; h.pos = new UnityEngine.Vector2(0, 3); h.moveSpd = 0; h.atkTimer = 1e6f; h.maxHp = h.hp = 1e8f;
        u = sim.SpawnTest(Db.Enemy("mon_rock_cinderjaw"), at); u.spawnT = 0; u.skillTimer = 99; hits = 0;
        sim.onDamage = (t, d, k) => { if (t == h && k == DmgKind.Skill && ++hits == 2) sim.Damage(null, u, 1e9f, DmgKind.True); };
        for (int i = 0; i < 400; i++) sim.Step(0.01f);
        Check("breath: the fire dies with him", hits == 2);
    }

    /// Every case of the slot test (SlotLab) still triggers its cards, and every card has a case.
    static void SlotCases()
    {
        var seen = new HashSet<string>();
        foreach (var c in LabCase.All)
        {
            foreach (var id in c.cards) if (c.cards.Length < 10) seen.Add(id);
            var run = c.NewRun(Db.StarterDeck); string fired = c.Simulate(run);
            Check("slot test: " + c.title + (fired == c.fires ? "" : " fired '" + fired + "'") + (c.heroes < 0 || run.units.Count == c.heroes ? "" : " heroes " + run.units.Count), fired == c.fires && (c.heroes < 0 || run.units.Count == c.heroes));
        }
        foreach (var c in Db.Cards) Check("slot test: every card has a case", seen.Contains(c.id));
    }

    static void ShieldBash()
    {
        foreach (int facing in new[] { -1, 1 })
        {
            var run = new RunState(Db.Camp(1), new List<string> { "H_KNIGHT", "H_AXE", "H_BLADE", "H_MAGE", "H_HEAL" }, 5);
            run.wave = 1; run.PlaceNew(0);
            var sim = new BattleSim(run, true);
            var h = sim.heroes[0];
            h.pos = new UnityEngine.Vector2(0, 5);
            h.actives.Add(new SkillInst { def = h.hero.skills[0][0], timer = 99 });
            h.atkTimer = 0;
            var e = sim.SpawnTest(Db.Enemy("mon_rock_boulderback"), h.pos + new UnityEngine.Vector2(facing, 0));
            e.spawnT = 0; e.atkTimer = 99; e.maxHp = e.hp = 10000;
            int poses = 0, waves = 0; float landed = -1;
            var aim = (e.pos - h.pos).normalized;
            sim.onAimedVfx = (key, pos, dir) => {
                if (key != "shield_bash") return;
                waves++;
                Check("bash: wave starts at contact", h.BashFrame == 2 && pos == h.pos && dir == aim);
            };
            for (int i = 0; i < 61; i++)
            {
                sim.Step(0.01f);
                if (h.BashFrame == 2 && landed < 0) landed = i * 0.01f;
                if (h.BashFrame < 0) continue;
                poses |= 1 << h.BashFrame;
                Check("bash: stationary", h.pos.x == 0 && h.pos.y == 5 && h.facing == facing);
                Check("bash: contact damage and stun", h.BashFrame == 2 ? e.hp < 10000 && e.stunT > 0 : e.hp == 10000 && waves == 0);
            }
            Check("bash: the blow lands after 0.32s", Math.Abs(landed - 0.32f) < 0.025f);
            Check("bash: all poses and one hit", poses == 7 && waves == 1);
            for (int i = 0; i < 6; i++) sim.Step(0.025f);      // the target was pushed back, he takes a step first
            Check("bash: normal swing resumes", !h.Bashing && h.basicCount == 1);
        }
    }

    /// A line pays again when another symbol slid into it, even one of the same hero; the same three symbols never pay twice.
    static void Repay()
    {
        SlotMachine Board(params int[] b)
        {
            var run = new RunState(Db.Camp(1), new List<string>(Db.StarterDeck), 1); run.wave = 1; run.BeginWave();
            run.slot.board = b; run.slot.hasBoard = true;
            return run.slot;
        }
        string Lines(SlotStep st) { var l = new List<string>(); foreach (var h in st.hits) l.Add(h.line.ToString()); return string.Join(",", l.ToArray()); }

        var slot = Board(0, 0, 2,  1, 0, 0,  0, 0, 2);
        Check("repay: a nudge makes row 2, column 2 pays with it", Lines(slot.Nudge(0)) == "1,4");
        Check("repay: the hint sees that row 2 can pay again", slot.hintValid && slot.hintIndex == 0);
        Check("repay: the same hero sliding into row 2 pays it again, column 2 does not", Lines(slot.Nudge(0)) == "4");
        Check("repay: paid cells are dimmed", slot.marked[3] && slot.marked[4] && slot.marked[5] && !slot.marked[6]);
        slot.Nudge(0);
        Check("repay: the same three symbols back on the row do not pay", Lines(slot.Nudge(0)) == "");

        slot = Board(0, 1, 2,  0, 2, 1,  0, 1, 2);
        slot.Nudge(1);
        Check("repay: a full column pushed around does not pay again", Lines(slot.Nudge(0)) == "");
    }

    /// Crooked Fang: one swap per wave, offered again after every miss until it is used, fresh in the next wave.
    static void Fang()
    {
        var run = new RunState(Db.Camp(1), new List<string>(Db.StarterDeck), 1); run.wave = 1; run.BeginWave();
        run.cards.Add(new CardInst { def = Db.Card("slot_crooked_fang") });
        run.gold = 100000;
        void Miss() { run.slot.forcedBoard = new[] { 0, 1, 2, 3, 4, 0, 1, 2, 3 }; run.slot.Spin(); }
        Miss(); Check("fang: ready after a miss", run.fangReady);
        Miss(); Check("fang: still ready after another miss when it was not used", run.fangReady);
        run.slot.Fang(0);
        Check("fang: the cell and the center trade places", run.slot.board[0] == 4 && run.slot.board[4] == 0 && !run.fangReady);
        Miss(); Check("fang: only once per wave", !run.fangReady);
        run.wave = 2; run.BeginWave(); run.gold = 100000;
        Check("fang: not ready before the first miss of a wave", !run.fangReady);
        Miss(); Check("fang: back in the next wave", run.fangReady);
    }

    public static int Main()
    {
        StatConfig.HeadlessDir = "../../../SlotBattlerUnity/SlotBattler/Assets/Resources/Config";      // the tools run in Tools/dev/build
        Save.persist = false; Sfx.mute = true; Save.Load();
        for (int seed = 0; seed < 3000; seed++)
        {
            var run = new RunState(Db.Camp(1), new List<string>(Db.StarterDeck), seed);
            run.wave = 1; run.BeginWave();
            var slot = run.slot;
            if (seed == 0)
            {
                int paid = 0, left = run.gold;
                while (left >= Db.SpinCostAt(paid)) left -= Db.SpinCostAt(paid++);
                Check("gold: the first wave pays for exactly 3 spins", paid == 3 && left == 0);
            }
            Check("bomb: locked before camp 3", run.bombCharges == 0 && !run.BombUnlocked);
            if (seed < 300)
            {
                var early = new RunState(Db.Camp(1 + seed % 2), new List<string>(Db.StarterDeck), seed);
                bool offered = false;
                for (int i = 0; i < 20; i++) foreach (var card in early.RollCards(i % 2 == 0)) offered |= Db.NeedsBomb(card);
                Check("bomb: its cards are not offered while it is locked", !offered);
                var open = new RunState(Db.Camp(3 + seed % 5), new List<string>(Db.StarterDeck), seed);
                open.BeginWave();
                Check("bomb: 1 free per wave from camp 3 on", open.bombCharges == 1);
            }
            run.PlaceHits(slot.Spin()[0].hits);
            Check("nudge: 1 free per spin", run.nudgeCharges == 1);
            slot.Spin();
            Check("nudge: does not pile up", run.nudgeCharges == 1);

            var a = (int[])slot.board.Clone();
            int col = seed % 3;
            var st = slot.Nudge(col);
            bool ok = true;
            for (int i = 0; i < 9; i++) ok &= st.board[i] == (i % 3 == col ? a[(i + 6) % 9] : a[i]);
            Check("nudge: only that column moves, 1 cell down", ok);

            a = (int[])slot.board.Clone();
            int sym = a[seed % 9];
            st = slot.Bomb(sym);
            ok = true; bool land = true;
            for (int i = 0; i < 9; i++) ok &= st.gone[i] == (a[i] == sym);
            for (int c = 0; c < 3; c++)
            {   // survivors keep their order and end up at the bottom of the column
                var left = new List<int>();
                for (int r = 2; r >= 0; r--) if (a[r * 3 + c] != sym) left.Add(a[r * 3 + c]);
                for (int k = 0; k < left.Count; k++) land &= st.board[(2 - k) * 3 + c] == left[k];
            }
            Check("bomb: exactly the copies of the symbol explode", ok);
            Check("bomb: the others fall to the bottom in order", land);

            // field limit
            run.units.Clear();
            while (run.units.Count < run.unitLimit - 1) run.PlaceNew(seed % 5);
            var many = new List<LineHit> { new LineHit { hero = 0, level = 1, count = 1 }, new LineHit { hero = 1, level = 1, count = 1 }, new LineHit { hero = 2, level = 1, count = 1 } };
            Check("limit: 5/6 may spin", !run.OverLimit);
            run.PlaceNew(seed % 5);
            Check("limit: 6/6 may still spin", run.units.Count == run.unitLimit && !run.OverLimit);
            run.PlaceHits(many);
            Check("limit: a win over the limit still spawns everyone", run.units.Count == run.unitLimit + 3);
            Check("limit: over the limit no spin", run.OverLimit);
            while (run.units.Count > run.unitLimit + 1) run.Sell(run.units[0]);
            Check("limit: 7/6 no spin", run.OverLimit);
            run.Absorb(run.units[1], run.units[2]);
            Check("limit: absorbing back to 6/6 opens the slot again", !run.OverLimit);

            // absorb until the cap
            var t = run.units[0]; int forms = 1;
            while (run.units.Count > 1)
            {
                var v = run.units[1]; v.xp = 1 + seed % 9; int xp = t.xp, cnt = run.units.Count; bool same = v.deckIdx == t.deckIdx;
                if (!run.CanAbsorb(v, t)) break;
                int f = t.Form; bool ev = run.Absorb(v, t);
                Check("absorb: frees a place", run.units.Count == cnt - 1);
                Check("absorb: takes over the XP (+ the bonus for a twin)", t.xp == Math.Min(Db.XpFor(Db.MaxLevel), xp + v.xp + (same ? Db.SameHeroBonus : 0)));
                Check("absorb: reports an evolution", ev == (t.Form > f));
                forms = t.Form;
            }
            Check("evolve: one skill pick per new form", t.picks.Count == 0 && t.NeedsPick == (forms > 1));
            int picks = 0; while (t.NeedsPick) { var o = run.PickOptions(t); Check("evolve: 2 different skills to choose from", o.Length == 2 && o[0].id != o[1].id); run.Pick(t, seed % 2); picks++; }
            Check("evolve: picks = form - 1", picks == t.Form - 1 && run.SkillsOf(t).Count == picks);
        }
        for (int l = 2; l <= Db.MaxLevel; l++)
        {
            var tr = new RunState(Db.Camp(1), new List<string>(Db.StarterDeck), 1); var hero = tr.PlaceNew(0); int fed = 0, twin = Db.XpFor(1) + Db.SameHeroBonus;
            while (hero.level < l) { tr.Absorb(tr.PlaceNew(0), hero); fed++; }
            Check("levels: twins needed follow levels.csv and the twin bonus", fed == (Db.XpFor(l) - Db.XpFor(1) + twin - 1) / twin);
        }
        foreach (var c in new[] { new[] { 7, 2, 0 }, new[] { 2, 7, 1 }, new[] { 4, 4, 1 }, new[] { 1, 1, 1 } })   // level dragged, level dropped on, who stays
        {
            var mr = new RunState(Db.Camp(1), new List<string>(Db.StarterDeck), 1); var two = new[] { mr.PlaceNew(0, c[0]), mr.PlaceNew(1, c[1]) };
            var stay = two[c[2]]; var spot = two[1].pos; int sum = two[0].xp + two[1].xp;
            mr.Merge(two[0], two[1]);
            Check("merge: the higher level hero stays, on a tie the one dropped on", mr.units.Count == 1 && mr.units[0] == stay && stay.xp == sum);
            Check("merge: the survivor stands where it was dropped", stay.pos.x == spot.x && stay.pos.y == spot.y);
        }
        for (int l = 1; l <= Db.MaxLevel; l++)
        {
            Check("levels: forms change at the levels of level_rules.csv", Db.Form(l) == (l >= Db.EvolveLevel[2] ? 4 : l >= Db.EvolveLevel[1] ? 3 : l >= Db.EvolveLevel[0] ? 2 : 1));
            Check("levels: xp table round-trips", Db.LevelOf(Db.XpFor(l)) == l && (l == 1 || Db.LevelOf(Db.XpFor(l) - 1) == l - 1));
        }
        Check("roster: 10 heroes, 5 from the start, one more after each of camps 1-5", Db.Heroes.Count == 10 && Db.StarterDeck.Count == 5);
        for (int i = 5; i < 10; i++) Check("roster: 10 heroes, 5 from the start, one more after each of camps 1-5", Db.Heroes[i].unlock == i - 4);
        var skillIds = new HashSet<string>();
        foreach (var h in Db.Heroes)
        {
            Check("roster: every hero has a trait and 6 skills of its own", !string.IsNullOrEmpty(h.traitDesc) && h.forms.Length == 4);
            foreach (var pair in h.skills) foreach (var k in pair) Check("roster: every hero has a trait and 6 skills of its own", skillIds.Add(k.id));
        }
        var seen = new HashSet<string>();
        foreach (var c in Db.Camps)
        {
            var ids = new List<string>(c.slots); ids.AddRange(c.elites); ids.Add(c.boss);
            foreach (var id in ids) Check("camps: every camp has its own monsters and boss", Db.Enemies.ContainsKey(id) && seen.Add(id));
            Check("camps: boss is a boss", Db.Enemy(c.boss).type == EnemyType.Boss);
        }
        Repay();
        Fang();
        Traits();
        ShieldBash();
        PowerShot(); ShotAreas(); Breath();
        Areas();
        Waves();
        Types();
        SuddenDeath();
        Crowd();
        BrokenLevels();
        BrokenConfig();
        SlotCases();
        Joining();
        Essence();
        foreach (var k in n) Console.WriteLine((bad.ContainsKey(k.Key) ? "FAIL " + bad[k.Key] + "/" : "ok   ") + k.Value + "  " + k.Key);
        return fails > 0 ? 1 : 0;
    }
}
