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
                    run.wave = w; run.hearts = 1000000;
                    var sim = new BattleSim(run); int fromTheRoad = 0; var marching = new List<Unit>();
                    sim.onSpawn = u =>
                    {
                        if (u.isHero) return;
                        fromTheRoad++;
                        float head = u.IsBoss ? 5.1f : u.IsBig ? 2.8f : 2.3f;      // tallest sheet of each class
                        if (u.IsBig && u.pos.y > Db.SpawnY(u.enemy)) { Check("spawn: elites and bosses come from above the top edge of the screen", u.pos.y >= Db.ViewEdge); marching.Add(u); return; }
                        Check("spawn: the whole body is on the screen, under the top bar", u.pos.y + head <= Db.ViewTop + 0.05f && Math.Abs(u.pos.x) <= Db.FieldHalfW);
                    };
                    int guard = 0; bool inside = true;
                    while (!sim.finished && guard++ < 6000)
                    {
                        sim.Step(0.05f);
                        for (int i = marching.Count - 1; i >= 0; i--)
                        {
                            var u = marching[i];
                            if (u.Marching && !u.dead) { Check("spawn: elites and bosses do not fight on the way down", u.state != UState.Attack && u.casting == null); continue; }
                            Check("spawn: elites and bosses reach their line with the whole body on the screen", u.dead || u.pos.y + (u.IsBoss ? 5.1f : 2.8f) <= Db.ViewTop + 0.05f);
                            marching.RemoveAt(i);
                        }
                        foreach (var u in sim.enemies) if (!u.dead && Math.Abs(u.pos.x) > (u.IsBoss ? Db.BossHalfW : u.IsBig ? Db.EliteHalfW : Db.FieldHalfW) + 0.01f) inside = false;
                    }
                    Check("battle: nobody is cut off by the side of the screen", inside);
                    Check("battle: always ends", sim.finished);
                    if (strong || w < c.waves) Check("spawn: every group arrives", sim.GroupsOut == groups.Count && fromTheRoad >= count && sim.killed + sim.leaked == sim.totalEnemies);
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
            var run = NewRun("H_BOW", 4); run.deckSave[0].level = 40; run.hearts = 1000000;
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
        run = NewRun("H_KNIGHT", 6); run.hearts = 1000000; sim = new BattleSim(run); float at = -1f; sim.onSuddenDeath = () => at = sim.time;
        sim.heroes[0].maxHp = sim.heroes[0].hp = 1e9f; sim.heroes[0].baseAtk = 0f; sim.onSpawn = u => { u.maxHp = u.hp = 1e9f; };
        for (int i = 0; i < 6000 && !sim.finished; i++) sim.Step(0.05f);
        Check("sudden death: starts at suddenDeathTime, and the battle ends", Math.Abs(at - R.suddenDeathTime) < 0.1f && sim.finished && sim.time < R.suddenDeathTime + R.suddenDeathRushAfter + 30f);
    }

    /// A lost wave costs one heart, however many monsters reach the wall. The run ends with the last heart, and the last wave has to be won.
    static void Hearts()
    {
        BattleSim Fight(RunState r, bool strong)
        {
            var s = new BattleSim(r);
            foreach (var h in s.heroes) if (strong) { h.maxHp = h.hp = 1e9f; h.baseAtk = 1e7f; } else { h.maxHp = h.hp = 1f; h.baseAtk = 0f; }
            for (int i = 0; i < 6000 && !s.finished; i++) s.Step(0.05f);
            return s;
        }
        var run = NewRun("H_KNIGHT", 21);
        Check("hearts: a run starts with the hearts of battle_rules.csv", run.hearts == Db.Rules.hearts && run.maxHearts == 3);
        run.BeginWave(); run.wave = 3; int beats = 0;
        var sim = new BattleSim(run); sim.onWallHit = heart => { if (heart) beats++; };
        foreach (var h in sim.heroes) { h.maxHp = h.hp = 1f; h.baseAtk = 0f; }
        for (int i = 0; i < 6000 && !sim.finished; i++) sim.Step(0.05f);
        Check("hearts: a lost wave costs one heart, however many monsters reach the wall", sim.finished && sim.overrun && !sim.won && sim.leaked > 1 && beats == 1 && run.hearts == 2);
        run.WinBattle(sim.time); run.NextWave();
        Check("hearts: the run goes on with the next wave", run.wave == 4 && run.wavesCleared == 3);
        sim = Fight(run, true);
        Check("hearts: a won wave costs nothing", sim.won && !sim.overrun && sim.leaked == 0 && run.hearts == 2);

        run.wave = run.camp.waves; run.wavesCleared = run.wave - 1; sim = Fight(run, false);
        Check("hearts: losing the last wave loses the run at once, with a heart left", sim.finished && !sim.won && sim.overrun && sim.leaked < sim.totalEnemies && run.hearts == 1 && run.Lost(sim.overrun));
        run.wave = 3; sim = Fight(run, false);
        Check("hearts: the last heart ends the battle at once", sim.finished && !sim.won && run.hearts == 0 && sim.leaked < sim.totalEnemies);
        run.wave = run.camp.waves; run.hearts = 1; sim = Fight(run, true); run.WinBattle(sim.time);
        Check("hearts: the last wave won clears the camp", sim.won && !run.Lost(sim.overrun) && run.wavesCleared == run.camp.waves);
    }

    /// Heroes run at the monsters the moment these appear, on a normal and on a tall screen, and do not stop on the way before the fight or the line.
    static void Charge()
    {
        for (int camp = 1; camp <= 7; camp++) foreach (float entry in new[] { 0f, 4f })
        {
            var run = new RunState(Db.Camp(camp), new List<string> { "H_KNIGHT", "H_AXE", "H_BLADE", "H_BOW", "H_HEAL" }, camp); for (int i = 0; i < 5; i++) run.PlaceNew(i, 5);
            var sim = new BattleSim(run, false, entry); float dt = 1f / 60f, first = -1f; bool late = false, stop = false, over = false;
            var met = new HashSet<Unit>();
            sim.onSpawn = u => { if (!u.isHero && first < 0f) first = sim.time; };
            while (sim.time < 4f && !sim.finished)
            {
                sim.Step(dt); if (first < 0f) continue;
                foreach (var h in sim.heroes)
                {
                    if (h.dead || h.summon) continue;
                    bool fights = h.foe != null || h.state == UState.Attack || h.state == UState.Skill || h.HardCc || h.kbT > 0 || h.waits;
                    if (h.pos.y > Db.EngageY + 0.05f && !fights && h.state == UState.Move && h.goesFor == null) over = true;
                    if (fights || h.pos.y >= Db.EngageY - 0.4f) met.Add(h);
                    if (met.Contains(h) || sim.AliveEnemies == 0) continue;      // nobody left to run at until the next group
                    bool runs = h.state == UState.Move;
                    if (!runs) { if (sim.time - first < 0.1f) late |= sim.time - first > 2.5f * dt; else stop = true; }
                }
            }
            Check("charge: heroes set out as soon as the first monster appears", first >= 0f && !late && sim.heroes.Count >= 5);
            Check("charge: they do not stop on the way", !stop && met.Count >= 3);      // the bog of camp 2 slows them
            Check("charge: nobody runs past the line at monsters that are still marching in", !over);
        }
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
            Db.Reload(); float first = Db.Camp(1).ScaleOf(1).hpScaleMon;
            Check("config files: the four scales count, a wave too many is reported", Try("wave_scale", t => System.Text.RegularExpressions.Regex.Replace(t, "(?m)^1,2,[^\r\n]*", "1,2,1.5,1.6,2.5,2.6") + "1,99,1,1,1,1\n") == 1
                && Db.Camp(1).ScaleOf(2).hpScaleMon == 1.5f && Db.Camp(1).ScaleOf(2).atkScaleMon == 1.6f && Db.Camp(1).ScaleOf(2).hpScaleBoss == 2.5f && Db.Camp(1).ScaleOf(2).atkScaleBoss == 2.6f && Db.Camp(1).ScaleOf(1).hpScaleMon == first);
            Check("config files: a scale that is empty or 0 HP is reported", Try("wave_scale", t => System.Text.RegularExpressions.Regex.Replace(t, "(?m)^1,2,[^\r\n]*", "1,2,0,,1,1")) == 2);
            Check("config files: missing battle rules are reported, battles still end", Try("battle_rules", t => null) == 8 && Db.Rules.suddenDeathTime > 0f && Db.Rules.hearts >= 1);
            Check("config files: missing slot rules are reported, the reels still turn", Try("slot_rules", t => null) == 8 && Db.Slot.maskNeed >= 1 && Db.Slot.maskChance == 0f);
            Check("config files: the slot rules count, a bar of 0 is reported", Try("slot_rules", t => t.Replace("maskChance,0.08", "maskChance,0.2").Replace("maskNeed,10", "maskNeed,0")) == 1 && Db.Slot.maskChance == 0.2f && Db.Slot.maskNeed >= 1);
            Check("config files: a missing spin rule file is reported, no spin is helped", Try("spin_rules", t => null) == 1 && Db.Camp(1).spinRules.Count == 0);
            Check("config files: a spin rule with more hits than spins or an unknown wave is reported", Try("spin_rules", t => t.Replace("1,1,3,3,", "1,1,3,4,") + "1,99,3,1,0,\n") == 2 && Db.Camp(1).spinRules.Count == 1);
            Check("config files: a missing star file is reported, stars still cost Shards", Try("stars", t => null) == 1 + Db.MaxStar && Db.EvolveSoul(1) == 1 && Db.StarMult(5) == 1f);
            Check("config files: the stars count, a star for 0 Shards is reported", Try("stars", t => System.Text.RegularExpressions.Regex.Replace(System.Text.RegularExpressions.Regex.Replace(t, "(?m)^1,[^\r\n]*", "1,0.3,9"), "(?m)^2,[^\r\n]*", "2,0.2,0")) == 1
                && Db.EvolveSoul(1) == 9 && Db.EvolveSoul(2) == 1 && Math.Abs(Db.StarMult(1) - 1.3f) < 0.001f && Math.Abs(Db.StarMult(2) - 1.5f) < 0.001f && Db.StarMult(0) == 1f);
            Check("config files: the skeleton row sets Gravecall and its text", Try("summons", t => System.Text.RegularExpressions.Regex.Replace(t, "(?m)^S_SKEL,[^\r\n]*", "S_SKEL,Skeleton,0.3,0.5,0.5,70,1.2,3,6,1,4")) == 0 && Db.Summons["S_SKEL"].hp == 0.3f && Db.Gravecall.cd == 6f && Db.SkeletonsPerCast == 1 && Db.SkeletonsMax == 4 && Db.Hero("H_NECRO").traitDesc.Contains("1 skeleton every 6s, up to 4"));
            Check("config files: a missing shop file is reported, the shop is empty", Try("shop", t => null) == 1 && Db.ShopPacks.Count == 0);
            Check("config files: a pack of an unknown type, without an amount or one too many is reported", Try("shop", t => t.Replace("diamond,550,", "ruby,550,").Replace("gold,2000,", "gold,,") + "gold,1,$1,0\n") == 3 && Db.ShopPacks.Count == 11);
            Check("config files: the battle rules count", Try("battle_rules", t => t.Replace("suddenDeathTime,70", "suddenDeathTime,41").Replace("IgnoreCC,1", "IgnoreCC,0").Replace("hearts,3", "hearts,4")) == 0 && Db.Rules.hearts == 4 && Db.Rules.suddenDeathTime == 41f && !Db.Rules.suddenDeathIgnoreCC);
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

        // whole battles: a bomber dies on contact, a stump leaves two sprouts, the dead rise for Morrow
        RunState run; BattleSim sim;
        foreach (var id in new[] { "mon_fort_sapper", "mon_band_looter" })
        {   // out of the corner: it goes for the hero, not for the wall
            run = NewRun("H_KNIGHT", 8); sim = new BattleSim(run, true); var bomb = sim.SpawnTest(Db.Enemy(id), new UnityEngine.Vector2(4.5f, 9f)); bomb.baseHp = bomb.maxHp = bomb.hp = 1e7f; float before = sim.heroes[0].hp;
            for (int i = 0; i < 400 && !bomb.dead; i++) sim.Step(0.05f);
            Check("trait: a bomber blows itself up next to a hero (" + id + ")", bomb.dead && sim.killed == 1 && sim.leaked == 0 && sim.heroes[0].hp < before);
        }
        run = NewRun("H_NECRO", 9); sim = new BattleSim(run, true); sim.Step(0.05f);
        Check("summon: Morrow starts alone", sim.heroes.Count == 1);
        for (int k = 0; k < 3; k++) { var st = sim.SpawnTest(Db.Enemy("mon_howl_stump"), new UnityEngine.Vector2(k, 9f)); st.spawnT = 0; sim.Damage(sim.heroes[0], st, 1e8f, DmgKind.True); }
        sim.Step(0.05f); int sprouts = 0; foreach (var e in sim.enemies) if (e.enemy.id == "mon_howl_sprout") sprouts++;
        Check("trait: a stump breaks into two sprouts", sprouts == 6);
        Check("summon: dead monsters do not rise on their own", sim.heroes.Count == 1);
        {
            int Bones() { int n = 0; foreach (var h in sim.heroes) if (h.summon && !h.dead && h.hero.id == "S_SKEL") n++; return n; }
            foreach (var e in sim.enemies) if (!e.dead) { e.baseAtk = 0f; e.baseHp = e.maxHp = e.hp = 1e7f; }
            for (int i = 0; i < 200 && Bones() == 0; i++) sim.Step(0.05f);
            Check("summon: Gravecall raises skeletons as soon as there is a fight", Bones() == Db.SkeletonsPerCast && sim.AliveHeroes == 1 && sim.HeroCount == 1);
            var bone = sim.heroes.Find(h => h.summon); Check("summon: a skeleton has its share of Morrow's HP", UnityEngine.Mathf.Abs(bone.maxHp - Db.Summons["S_SKEL"].hp * sim.heroes[0].maxHp) < 0.5f);
            foreach (var h in sim.heroes.ToArray()) if (h.summon) sim.Damage(null, h, 1e8f, DmgKind.True);
            int early = 0; for (float t = 0; t < Db.Gravecall.cd - 1f; t += 0.05f) { sim.Step(0.05f); early = Math.Max(early, Bones()); }
            for (int i = 0; i < 60; i++) sim.Step(0.05f);
            Check("summon: the next skeletons come after the cooldown", early == 0 && Bones() == Db.SkeletonsPerCast);
            for (float t = 0; t < Db.Gravecall.cd * 3f; t += 0.05f) sim.Step(0.05f);
            Check("summon: never more skeletons than the limit", Bones() == Db.SkeletonsMax);
        }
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
        foreach (var f in new[] { "heroes", "summons", "enemies", "campaigns", "waves", "wave_scale", "battle_rules", "slot_rules", "spin_rules", "stars", "shop", "hitboxes" }) System.IO.File.Copy(real + "/" + f + ".csv", dir + "/" + f + ".csv");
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
                && Db.SameHeroBonus == 2 && Db.Form(5) == 3 && Db.Form(6) == 4 && Math.Abs(Db.UnitMult(6) - 1.5f * 1.5f * 1.5f * 1.5f * 1.5f * 1.3f) < 0.001f);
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
            Check("cards: Rewind Clock takes 25 gold off one spin", before - rw.gold == Db.SpinCostAt(n) - 25 && rw.SpinCost == Db.SpinCostAt(n + 1));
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
                bool ok = hit.Exists(h => h.cone == v.cone && Math.Abs(h.r - v.r) < 0.02f && (h.c - v.c).magnitude < 0.02f && Math.Abs(h.t - v.t - (v.key == "sun_zone" ? BattleSim.SunHit : 0f)) < 0.05f);      // the light of Sunfall gathers before it lands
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
        var line = new[] { Foe(0, 7), Foe(0, 8.5f), Foe(0, Db.FieldTop) }; var beside = Foe(1.6f, 9);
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

    /// Hits are tested with the circle on the middle of the body (Config/hitboxes.csv): an area hits whom it touches, a shot lands where the circles meet.
    static void HitCircles()
    {
        foreach (var d in Db.Enemies.Values)
        {
            var sim = new BattleSim(NewRun("H_MAGE", 1), true); var h = sim.heroes[0]; h.pos = new UnityEngine.Vector2(-3, 5); h.atkTimer = 0; h.moveSpd = 0; h.range = 9;
            var e = sim.SpawnTest(d, new UnityEngine.Vector2(2, 5)); e.spawnT = 0; e.atkTimer = e.skillTimer = -99; e.moveSpd = 0; e.maxHp = e.hp = 1e7f; e.kbT = 0;
            Check("hit circle: covers the body (" + d.id + ")", e.hit > 0.3f && e.hitY > 0.2f && e.Center.y - e.hit > e.pos.y - 0.6f);
            Projectile shot = null; float met = -1f;
            sim.onProjectile = p => { if (p.src != h || shot != null) return; shot = p; var hit = p.onHit; p.onHit = q => { met = UnityEngine.Vector2.Distance(q.pos, e.Center); hit(q); }; };
            for (int i = 0; i < 200 && met < 0; i++) sim.Step(0.02f);
            Check("hit circle: a shot lands on the edge of the body (" + d.id + ")", shot != null && met >= 0 && met <= e.hit + shot.radius + 0.01f && met >= e.hit * 0.7f);
        }
    }

    /// Shadowstep: gone at once, smoke at the target after 0.35 s, there after another 0.15 s, then the blow. Nobody can hit her on the way.
    static void Shadowstep()
    {
        var sim = new BattleSim(NewRun("H_BLADE", 1), true); var h = sim.heroes[0]; h.pos = new UnityEngine.Vector2(-3, 4); h.atkTimer = 99;
        SkillDef def = null; foreach (var pair in h.hero.skills) foreach (var k in pair) if (k.id == "shadowstep") def = k;
        h.actives.Add(new SkillInst { def = def, timer = 99 });
        var e = sim.SpawnTest(Db.Enemy("mon_thorn_goblin"), new UnityEngine.Vector2(2, 4)); e.spawnT = 0; e.atkTimer = 99; e.moveSpd = 0; e.maxHp = e.hp = 1e6f;
        var smoke = new List<float>(); float back = -1, blow = -1, start = -1; bool safe = true;
        sim.onVfx = (key, c, k) => { if (key == "shadow_smoke") smoke.Add(sim.time); };
        sim.onDamage = (t, x, k) => { if (t == e && k == DmgKind.Skill && blow < 0) blow = sim.time; };
        for (int i = 0; i < 150; i++)
        {
            sim.Step(0.01f);
            if (h.away) { if (start < 0) start = sim.time; safe &= !h.Targetable; } else if (start >= 0 && back < 0) back = sim.time;
        }
        Check("shadowstep: smoke where she leaves, 0.35s later smoke where she arrives", smoke.Count == 2 && Math.Abs(smoke[0] - start) < 0.02f && Math.Abs(smoke[1] - start - 0.35f) < 0.03f);
        Check("shadowstep: she stands there 0.15s later and strikes", Math.Abs(back - start - 0.5f) < 0.03f && blow > back && blow < back + 0.2f && UnityEngine.Vector2.Distance(h.pos, e.pos) < 2f);
        Check("shadowstep: nobody can aim at her on the way", safe);
    }

    /// Whirlwind: three blows within the spin, standing still. Earthsplitter: the pose of the blow stays a quarter of a second longer.
    static void AxePoses()
    {
        foreach (var id in new[] { "whirlwind", "earthsplitter" })
        {
            var sim = new BattleSim(NewRun("H_AXE", 1), true); var h = sim.heroes[0]; h.pos = new UnityEngine.Vector2(0, 5); h.atkTimer = 99;
            SkillDef def = null; foreach (var pair in h.hero.skills) foreach (var k in pair) if (k.id == id) def = k;
            h.actives.Add(new SkillInst { def = def, timer = 99 });
            var e = sim.SpawnTest(Db.Enemy("mon_rock_boulderback"), new UnityEngine.Vector2(1.6f, 5)); e.spawnT = 0; e.atkTimer = 99; e.moveSpd = 0; e.maxHp = e.hp = 1e6f;
            int hits = 0; float first = -1, end = -1; var poses = new HashSet<int>(); bool still = true;
            sim.onDamage = (t, x, k) => { if (t != e || k != DmgKind.Skill) return; hits++; if (first < 0) first = sim.time; };
            for (int i = 0; i < 150; i++) { sim.Step(0.01f); if (h.PoseFrame >= 0) { poses.Add(h.PoseFrame); still &= h.pos.x == 0 && h.pos.y == 5; } if (h.animAttackT > 0) end = sim.time; }
            if (id == "whirlwind") Check("whirlwind: three turns of six pictures, three blows, on the spot", hits == 3 && poses.Count == 18 && still);
            else Check("earthsplitter: back to idle 0.25s later than a plain swing", hits == 1 && Math.Abs(end - first - 0.25f - 0.35f * 2f / 3f) < 0.05f);
        }
    }

    /// A hero with one skill or perk and some monsters that stand still and do nothing.
    static int dice;      // other numbers for the same stage
    static (BattleSim sim, Unit h, Unit[] foes) Stage(string hero, string skill, params (float x, float y)[] at)
    {
        var run = NewRun(hero, 1); for (int i = 0; i < dice; i++) run.rng.Next(); var sim = new BattleSim(run, true); var h = sim.heroes[0]; h.pos = new UnityEngine.Vector2(0, 3); h.moveSpd = 0; h.range = 9; h.maxHp = h.hp = 1e7f;
        foreach (var pair in h.hero.skills) foreach (var k in pair) if (k.id == skill) { if (k.Active) { h.actives.Add(new SkillInst { def = k, timer = 99 }); h.atkTimer = 1e6f; } else h.perks.Add(k.id); }
        var l = new List<Unit>();
        foreach (var (x, y) in at) { var e = sim.SpawnTest(Db.Enemy("mon_thorn_goblin"), new UnityEngine.Vector2(x, y)); e.spawnT = 0; e.atkTimer = 1e6f; e.moveSpd = 0; e.baseAmr = 0; e.maxHp = e.hp = 1e6f; l.Add(e); }
        return (sim, h, l.ToArray());
    }

    /// Ricochet Gale, Chain Spark, Arcane Focus and the splash of Pip's orbs: who is hit, in which order and how hard.
    static void Bouncing()
    {
        string Order(string hero, string perk, float seconds, out float[] share, out List<float> times, params (float, float)[] at)
        {
            var (sim, h, foes) = Stage(hero, perk, at); h.atkTimer = 0; var s = new System.Text.StringBuilder(); var d = new List<float>(); var ts = new List<float>();
            sim.onDamage = (t, x, k) => { int i = Array.IndexOf(foes, t); if (i < 0) return; s.Append((char)('A' + i)); d.Add(x / h.Atk); ts.Add(sim.time); h.atkTimer = 1e6f; };
            for (float t = 0; t < seconds; t += 0.01f) sim.Step(0.01f);
            share = d.ToArray(); times = ts; return s.ToString();
        }
        bool Near(float a, float b) => Math.Abs(a - b) < 0.02f;
        Check("ricochet: three enemies are hit once each", Order("H_BOW", "ricochet", 2f, out var q, out _, (0, 5), (2, 6), (4, 7)) == "ABC" && Near(q[0], 1f) && Near(q[1], 0.65f) && Near(q[2], 0.65f));
        Check("ricochet: with two it comes back to the first one", Order("H_BOW", "ricochet", 2f, out q, out _, (0, 5), (2, 6)) == "ABA");
        Check("ricochet: a lone enemy is hit once", Order("H_BOW", "ricochet", 2f, out q, out _, (0, 5)) == "A");
        Check("chain spark: jumps one after the other", Order("H_MAGE", "chain_spark", 2f, out q, out var when, (0, 5), (2, 6), (4, 7), (-2, 9)) == "ABC" && Near(q[0], 1f) && Near(q[2], 0.55f) && Near(when[1] - when[0], 0.2f) && Near(when[2] - when[1], 0.2f));
        Check("pip: the splash is 25% of the damage", Order("H_MAGE", "", 2f, out q, out _, (0, 5), (0.9f, 5)) == "AB" && Near(q[0], 1f) && Near(q[1], 0.25f));

        foreach (var perks in new[] { "", "chain_spark" })
        {
            var (sim, h, foes) = Stage("H_MAGE", "arcane_focus", (0, 5)); if (perks != "") h.perks.Add(perks);
            var shots = new List<string>(); int swings = 0; bool one = true;
            sim.onAttack = u => { if (u != h) return; one &= swings == shots.Count; swings++; };
            sim.onProjectile = p => shots.Add(p.sprite + (p.scale > 1.3f ? "!" : ""));
            sim.onZone = z => { if (z.vfx == "chain_bolt") shots.Add("bolt"); };
            var big = new List<int>(); sim.onAreaVfx = (key, c, r) => { if (key == "blast_arcane") big.Add(swings); };
            for (float t = 0; t < 18f; t += 0.01f) sim.Step(0.01f);
            Check("arcane focus: one shot per attack, the 4th is the big orb" + (perks == "" ? "" : " (with Chain Spark)"), one && swings >= 8 && big.Count >= 2 && big[0] == 4 && big[1] == 8);
        }
    }

    /// Skills with a clip that goes on: the hero stands there for the whole time, and the damage comes when the picture shows it.
    static void Casting()
    {
        foreach (var (hero, id, clip, busy, first, hits) in new[] { ("H_KNIGHT", "sunfall", "", 0.86f, 0.24f + 0.35f, 1), ("H_BLADE", "phantom_legion", "dance", 1.54f, 0.22f, 8), ("H_BOW", "arrow_rain", "", 0.66f, 0f, 0), ("H_HOOK", "kraken", "seaCall", 2.5f, 0.5f, 5), ("H_MAGE", "meteor_storm", "cast", 2.15f, 0.6f, 7), ("H_MAGE", "astral_beam", "cast", 2.45f, 0.45f, 21) })
        {
            var (sim, h, foes) = Stage(hero, id, (1f, 5)); var e = foes[0]; int n = 0, off = 0; float start = -1, end = -1, blow = -1, sum = 0;
            sim.onSkill = u => { if (u == h && start < 0) { start = sim.time; h.actives.Clear(); } };
            sim.onDamage = (t, x, k) => { if (t != e) return; n++; sum += x / h.Atk; if (blow < 0) blow = sim.time; };
            var pos = h.pos;
            for (float t = 0; t < 5f; t += 0.01f)
            {
                sim.Step(0.01f); bool on = clip != "" ? h.channel == clip : h.PoseFrame >= 0;
                if (on) { end = sim.time; if (h.pos != pos) off++; }
            }
            Check("casting " + id + ": the clip runs for " + busy + "s on the spot", start >= 0 && Math.Abs(end - start - busy) < 0.06f && off == 0);
            if (hits > 0) Check("casting " + id + ": " + hits + " hits, the first after " + first + "s", n == hits && Math.Abs(blow - start - first) < 0.12f);
        }
        // 15 arrows in 3 volleys, each hurts one enemy for 45%: a boss catches far more of them than a goblin, and the middle one is always hit
        float[] got = new float[2]; bool single = true, quota = true; int least = 99;
        for (int round = 0; round < 40; round++)
            for (int big = 0; big < 2; big++)
            {
                dice = round; var (sim, h, foes) = Stage("H_BOW", "arrow_rain", (1f, 6), (2.2f, 6.6f), (0f, 7f)); var e = foes[0]; int n = 0, now = 0; var at = new List<float>(); dice = 0;
                if (big == 1) { e.spriteId = "mon_thorn_boar"; e.SetHitbox(); foes[1].pos = new UnityEngine.Vector2(-5, 11f); foes[2].pos = new UnityEngine.Vector2(5, 11f); }
                sim.onSkill = u => { if (u == h) h.actives.Clear(); };
                sim.onProjectile = p => { if (p.speed != 40f) return; at.Add(sim.time); var f = p.onHit; p.onHit = q => { now = 0; f(q); single &= now <= 1; }; };
                sim.onDamage = (t, x, k) => { now++; quota &= Math.Abs(x / h.Atk - 0.45f) < 0.01f; if (t == e) n++; };
                for (float t = 0; t < 3f; t += 0.01f) sim.Step(0.01f);
                quota &= at.Count == 15 && at[4] - at[0] < 0.2f && at[5] - at[4] > 0.15f && at[10] - at[9] > 0.15f; got[big] += n / 40f; least = Math.Min(least, n);
            }
        Console.WriteLine("ok   (arrows that hit a goblin in the middle: " + got[0] + ", a boss: " + got[1] + ", at least " + least + ")");
        Check("arrow rain: 15 arrows in 3 volleys of 5, 45% ATK each", quota);
        Check("arrow rain: an arrow hurts one enemy only", single);
        Check("arrow rain: a boss catches more arrows than a goblin", least > 0 && got[1] > got[0] * 2f);
        // the beam leaves the orb of the staff, goes through everybody up to the edge of the field and hurts nobody who is not in it yet
        var (s2, m, f2) = Stage("H_MAGE", "astral_beam", (1f, 7), (1f, Db.FieldTop - 0.4f), (1f, Db.FieldTop + 1.3f)); m.spriteId = "hero_mage_f4"; Zone beam = null; s2.onZone = z => { if (z.kind == ZoneKind.Beam) beam = z; };
        f2[2].spawnT = 0; for (float t = 0; t < 3f; t += 0.01f) s2.Step(0.01f);
        Check("astral beam: starts at the staff", beam != null && UnityEngine.Vector2.Distance(beam.pos, m.Staff) < 0.02f && Math.Abs(m.Staff.x - m.pos.x) > 0.5f);
        Check("astral beam: reaches to the edge of the field", f2[0].hp < 1e6f && f2[1].hp < 1e6f && f2[2].hp == 1e6f);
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
                var t = foe ? h : e; seen = true; ok &= UnityEngine.Vector2.Distance(c, t.Center) < t.hit + 0.6f;      // where the shot met the body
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
            var aim = (e.Center - h.Center).normalized;
            sim.onAimedVfx = (key, pos, dir) => {
                if (key != "shield_bash") return;
                waves++;
                Check("bash: wave starts at contact", h.BashFrame == Unit.Bash.hit && pos == h.Center && dir == aim);
            };
            for (int i = 0; i < 61; i++)
            {
                sim.Step(0.01f);
                if (h.BashFrame == Unit.Bash.hit && landed < 0) landed = i * 0.01f;
                if (h.BashFrame < 0) continue;
                poses |= 1 << h.BashFrame;
                Check("bash: stationary", h.pos.x == 0 && h.pos.y == 5 && h.facing == facing);
                Check("bash: contact damage and stun", h.BashFrame >= Unit.Bash.hit ? e.hp < 10000 && e.stunT > 0 : e.hp == 10000 && waves == 0);
            }
            Check("bash: the blow lands after 0.32s", Math.Abs(landed - 0.32f) < 0.025f);
            Check("bash: all poses and one hit", poses == (1 << Unit.Bash.until.Length) - 1 && waves == 1);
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

        // the new symbol on top is given: 0 to 4 = a hero
        SlotStep Push(SlotMachine m, int col, int top) { m.script = new SlotScript(); m.script.symbols.Enqueue(top); return m.Nudge(col)[0]; }

        var slot = Board(0, 0, 2,  1, 0, 0,  0, 0, 2);
        Check("repay: a nudge makes row 2, column 2 pays with it", Lines(Push(slot, 0, 0)) == "1,4");
        Check("repay: the hint sees that row 2 can pay again", slot.hintValid && slot.hintIndex == 0);
        Check("repay: the same hero sliding into row 2 pays it again, column 2 does not", Lines(Push(slot, 0, 3)) == "4");
        Check("repay: paid cells are dimmed", slot.marked[3] && slot.marked[4] && slot.marked[5] && !slot.marked[6]);
        Check("repay: a push elsewhere leaves the paid column alone", Lines(Push(slot, 0, 3)) == "" && slot.marked[1] && slot.marked[7]);

        slot = Board(0, 1, 2,  0, 2, 1,  0, 1, 2);
        Push(slot, 1, 3);
        Check("repay: a full column pushed with another hero on top does not pay", Lines(Push(slot, 0, 4)) == "");
        slot = Board(0, 1, 2,  0, 2, 1,  0, 1, 2);
        Push(slot, 1, 3);
        Check("repay: a full column with a new symbol of the same hero on top pays again", Lines(Push(slot, 0, 0)) == "0");
    }

    static RunState CardRun(string cards, int camp = 3)
    {
        var run = new RunState(Db.Camp(camp), new List<string>(Db.StarterDeck), 1);
        foreach (var id in cards.Split(new[] { ' ' }, StringSplitOptions.RemoveEmptyEntries)) run.cards.Add(new CardInst { def = Db.Card(id) });
        run.wave = 2; run.BeginWave(); run.gold = 100000; run.nudgeCharges = 0;
        return run;
    }
    /// spin_rules.csv: camp 1 wave 1 = 3 spins, 3 hits, 1 hero each; camp 2 wave 1 = at least 2 hits in 3 spins. With and without the tutorial.
    static void SpinRules()
    {
        const int Runs = 20000;
        foreach (int camp in new[] { 1, 2, 3 })
        {
            int low = 99, most = 0, fewest = 99, all3 = 0, masks = 0; var kinds = new HashSet<int>(); var lines = new HashSet<int>();
            for (int seed = 0; seed < Runs; seed++)
            {
                var run = new RunState(Db.Camp(camp), new List<string>(Db.StarterDeck), seed) { tutorial = camp == 1 && seed % 2 == 0 }; run.BeginWave();
                int hits = 0;
                for (int k = 0; k < 3; k++)
                {
                    if (run.tutorial && k < 2) run.slot.forceNext = SlotForce.Hit;
                    var steps = run.slot.Spin(); int n = Total(steps); if (n == 0) continue;
                    hits++; most = Math.Max(most, n); fewest = Math.Min(fewest, n);
                    foreach (var st in steps) foreach (var h in st.hits) { kinds.Add(h.hero); lines.Add(h.line); }
                }
                low = Math.Min(low, hits); if (hits == 3) all3++; masks += run.masks;
            }
            if (camp == 1) Check("spin rules: camp 1 wave 1, 3 spins hit 3 times with exactly 1 hero each", low == 3 && most == 1 && fewest == 1);
            if (camp == 1) Check("spin rules: all heroes, lines and masks still come up", kinds.Count == 5 && lines.Count == 8 && masks > 0);
            if (camp == 2) Check("spin rules: camp 2 wave 1, at least 2 of 3 spins hit (3 of 3 in " + 100 * all3 / Runs + "%)", low == 2 && all3 > 0 && most > 1);
            if (camp == 3) Check("spin rules: camp 3 wave 1 is left to chance", low < 2);
        }
    }
    static int Total(List<SlotStep> steps) { int n = 0; foreach (var s in steps) foreach (var h in s.hits) n += h.count; return n; }
    static List<SlotStep> Spin(RunState run, params int[] b) { run.slot.forcedBoard = (int[])b.Clone(); return run.slot.Spin(); }
    static readonly int[] Row0 = { 0, 0, 0, 1, 2, 3, 2, 4, 1 }, Row4 = { 4, 4, 4, 1, 2, 3, 2, 0, 1 }, NoLine = { 0, 1, 2, 3, 4, 0, 1, 2, 3 };

    /// Crooked Fang: one swap per wave, by itself, only when it makes a line.
    static void Fang()
    {
        var run = CardRun("slot_crooked_fang"); int[] one = { 0, 1, 0, 3, 0, 2, 4, 2, 1 };
        Check("fang: kept when no swap makes a line", Spin(run, NoLine).Count == 1 && !run.fangUsed);
        var st = Spin(run, one);
        Check("fang: swaps a cell with the center into a line", st.Count == 2 && st[1].card == "slot_crooked_fang" && st[1].hits.Count == 1 && run.fangUsed);
        Check("fang: only once per wave", Spin(run, one).Count == 1);
        run.wave = 3; run.BeginWave(); run.nudgeCharges = 0; run.gold = 100000;
        Check("fang: back in the next wave", Spin(run, one).Count == 2);
    }

    static void ManualNudge()
    {
        int[] push = { 1, 2, 3, 3, 4, 0, 0, 0, 1 };      // the right column one down makes the bottom row, whatever comes in on top
        var run = CardRun(""); run.nudgeCharges = 1;
        Check("nudge: the machine never pushes by itself", Spin(run, push).Count == 1 && run.nudgeCharges == 1 && run.slot.hintValid);
        var lit = run.slot.HintCells(); bool three = true; for (int i = 0; i < 9; i++) three &= lit[i] == (i == 5 || i == 6 || i == 7);
        Check("nudge: the hint lights the three symbols of the coming line where they lie now", three);
        Check("nudge: the push of the player pays and counts as a hit", Total(run.slot.Nudge(2)) == 1 && run.hitsThisWave == 1);
        run.wave++; run.BeginWave(); bool waits = run.slot.hasBoard && run.nudgeCharges == 1 && !run.NudgeReady; Spin(run, push);
        Check("nudge: waits for the first spin of a new wave", waits && run.NudgeReady);
        Check("nudge: no hint for a symbol that would have to come back on top", Spin(run, 0, 1, 0, 3, 4, 2, 2, 0, 1).Count == 1 && !run.slot.hintValid);
        bool near = true;
        for (int seed = 0; seed < 500; seed++)
        {
            var lesson = new RunState(Db.Camp(1), new List<string>(Db.StarterDeck), seed) { tutorial = true }; lesson.wave = 2; lesson.BeginWave();
            lesson.slot.forceNext = SlotForce.NudgeBoard; var made = lesson.slot.Spin();
            near &= Total(made) == 0 && lesson.slot.hintValid && Total(lesson.slot.Nudge(lesson.slot.hintIndex)) > 0;
        }
        Check("nudge: the board of the lesson misses, and the push of the hinted column always pays", near);
        run = CardRun("slot_magic_lamp"); run.nudgeCharges = 1; var st = Spin(run, push);
        Check("cards: Magic Lamp nudges once per wave for free", st.Count == 2 && st[1].card == "slot_magic_lamp" && run.nudgeCharges == 1 && Spin(run, push).Count == 1);
        run = CardRun("slot_powder_keg"); run.nudgeCharges = 1;
        Check("cards: Powder Keg waits while the player can nudge into a line", Spin(run, push).Count == 1 && !run.kegUsed);
        run.nudgeCharges = 0; Check("cards: Powder Keg goes off when no Nudge is left", Spin(run, push)[1].kind == StepKind.Bomb && run.kegUsed);
        run = CardRun("slot_double_ledger"); Spin(run, push);
        Check("ledger: works for the Nudge of the first winning spin", run.slot.Nudge(2).Exists(s => s.kind == StepKind.Cascade));
        run = CardRun("slot_double_ledger"); Spin(run, Row0); Spin(run, push);
        Check("ledger: not for the Nudge of a later spin", run.slot.Nudge(2).Count == 1);
    }

    static void NewCards()
    {
        // economy
        int Income(string cards) { var r = CardRun(cards); r.gold = 1000; r.WinBattle(100f); r.wave = 3; r.BeginWave(); return r.gold - 1000; }
        int plain = Income("");
        Check("cards: Echo Mirror pays 50 gold each wave", Income("slot_echo_mirror") == plain + 50);
        Check("cards: Spare Battery pays 20% of the unspent gold", Income("slot_spare_battery") == plain + 200);
        var run = CardRun("slot_chalice"); Spin(run, Row0); Spin(run, NoLine);
        Check("cards: a miss does not empty the Chalice", run.chalice == 100);
        run = CardRun("slot_rewind_clock"); int full = run.SpinCost; Spin(run, NoLine); int one = Db.SpinCostAt(1) - run.SpinCost; Spin(run, NoLine);
        Check("cards: Rewind Clock takes 25 gold off after every miss", full == 100 && one == 25 && Db.SpinCostAt(2) - run.SpinCost == 25);
        Check("cards: free spins of Rebound Axis and Golden Crest", CardRun("slot_rebound_axis").freeSpins == 1 && CardRun("slot_golden_crest").freeSpins == 2 && CardRun("slot_rebound_axis slot_golden_crest").freeSpins == 3);
        run = CardRun("slot_bounty"); for (int i = 0; i < 4; i++) run.PlaceNew(i);
        run.Sell(run.units[0]); run.Sell(run.units[0]);
        Check("cards: Bounty gives one free spin per wave", run.freeSpins == 1);

        // once per wave
        run = CardRun("slot_echo_lantern"); run.lastHitHero = 0;
        Check("cards: Echo Lantern once per wave", Total(Spin(run, Row0)) == 2 && Total(Spin(run, Row0)) == 1);
        int[] four = { 0, 0, 0, 1, 0, 2, 2, 4, 1 };
        run = CardRun("slot_resonant_anvil"); Check("cards: Resonant Anvil once per wave", Total(Spin(run, four)) == 2 && Total(Spin(run, four)) == 1);
        int[] ends = { 0, 1, 0, 3, 4, 2, 2, 1, 4 };
        run = CardRun("slot_copycap"); Check("cards: Copycap once per wave", Total(Spin(run, ends)) == 1 && Total(Spin(run, ends)) == 0);
        run = CardRun("slot_powder_keg"); var st = Spin(run, NoLine);
        Check("cards: the bomb of Powder Keg goes off after a miss, once per wave", st.Count >= 2 && st[1].kind == StepKind.Bomb && run.bombCharges == 1 && Spin(run, NoLine).Count == 1);

        // Royal Stamp: +10 points for the hero of this wave, on top of Old Crown
        bool Odds(string cards, int crown, int stamp, params float[] want)
        {
            var r = CardRun(cards); r.favoredHero = crown; r.stampedHero = stamp; var w = r.slot.HeroChances(); bool ok = true;
            for (int h = 0; h < 5; h++) ok &= Math.Abs(w[h] - want[h]) < 1e-5f;
            return ok;
        }
        Check("cards: Royal Stamp gives its hero 10 points, taken evenly from the others", Odds("slot_ban_stamp", -1, 1, .175f, .3f, .175f, .175f, .175f)
            && Odds("slot_ban_stamp", -1, -1, .2f, .2f, .2f, .2f, .2f) && Odds("", -1, 1, .2f, .2f, .2f, .2f, .2f));
        Check("cards: Royal Stamp and Old Crown add up", Odds("slot_ban_stamp slot_old_crown", 1, 1, .1625f, .35f, .1625f, .1625f, .1625f)
            && Odds("slot_ban_stamp slot_old_crown", 0, 1, .225f, .2875f, .1625f, .1625f, .1625f));
        run = CardRun("slot_ban_stamp"); run.stampedHero = 2; run.wave++; run.BeginWave(); Check("cards: Royal Stamp is picked again every wave", run.stampedHero == -1);

        // Double Ledger: the first spin of the wave that wins; Grand Ledger: every one
        bool Drops(List<SlotStep> l) => l.Exists(s => s.kind == StepKind.Cascade);
        run = CardRun("slot_double_ledger");
        Check("ledger: a miss does not use it up, the first winning spin drops, the next one does not", !Drops(Spin(run, NoLine)) && Drops(Spin(run, Row0)) && !Drops(Spin(run, Row0)));
        run = CardRun("slot_grand_ledger"); Check("ledger: the better one drops on every winning spin", Drops(Spin(run, Row0)) && Drops(Spin(run, Row0)));
        int bombs = 0, sameSpin = 0, later = 0;
        for (int seed = 0; seed < 300; seed++)
        {   // a Bomb that hits: on the spin that won first it drops too, on a later one it does not
            run = CardRun("slot_double_ledger"); run.rng = new System.Random(seed); var slot = run.slot;
            Spin(run, seed % 2 == 0 ? NoLine : Row0);
            if (seed % 4 == 3) Spin(run, NoLine);
            var b = slot.Bomb(slot.board[4]);
            if (b[0].hits.Count == 0) { Check("ledger: a Bomb without a line does not drop", b.Count == 1); continue; }
            bombs++;
            if (seed % 4 == 3) { if (Drops(b)) later++; } else if (!Drops(b)) sameSpin++;
        }
        Check("ledger: works for the Bomb of the first winning spin, not for a later one", bombs > 20 && sameSpin == 0 && later == 0);

        // heroes
        run = CardRun("slot_royal_contract"); run.contractHero = 4;
        Check("cards: Royal Contract gives +2 to the first line of its hero", Total(Spin(run, Row0)) == 1 && Total(Spin(run, Row4)) == 3 && Total(Spin(run, Row4)) == 1);
        Check("cards: Militia +1 level each", Spin(CardRun("slot_militia"), Row0)[0].hits[0].level == 2 && Spin(CardRun("slot_militia slot_militia"), Row0)[0].hits[0].level == 3);
        run = CardRun("slot_militia slot_golden_lever"); run.leverLines = 4; Check("cards: Militia +1 level on golden lines too", Spin(run, Row0)[0].hits[0].level == 4);
        run = CardRun("slot_golden_lever"); string levels = "";
        for (int i = 0; i < 11; i++) { Spin(run, NoLine); if (i == 6) { run.wave++; run.BeginWave(); } levels += Spin(run, Row0)[0].hits[0].level; }
        Check("cards: Golden Lever, every 5th line, misses do not count and a new wave does not reset it", levels == "11113111131");
        run = CardRun("slot_golden_lever"); run.leverLines = 3; var gl = Spin(run, 0, 0, 0, 1, 1, 1, 4, 4, 4)[0].hits;
        Check("cards: Golden Lever, only one of three lines is golden", gl.Count == 3 && gl[0].level == 1 && gl[1].level == 3 && gl[2].level == 1 && run.leverLines == 1);
        Check("cards: Rally Horn and Lone Champion change the limit", CardRun("").unitLimit == 6 && CardRun("slot_rally_horn slot_rally_horn").unitLimit == 8 && CardRun("slot_lone_champion").unitLimit == 4 && CardRun("slot_lone_champion slot_rally_horn").unitLimit == 5);
        int Fed(string cards, int kind, int times) { var r = CardRun(cards); var t = r.PlaceNew(0); for (int i = 0; i < times; i++) { var v = r.PlaceNew(kind); int say = r.XpAfter(v, t); r.Absorb(v, t); Check("cards: the preview of a sacrifice is right", say == t.xp); } return t.xp - 1; }
        Check("cards: Blood Oath makes the twin bonus 2", Fed("", 0, 4) == 4 * (1 + Db.SameHeroBonus) && Fed("slot_blood_oath", 0, 4) == 4 * (2 + Db.SameHeroBonus) && Fed("slot_blood_oath", 1, 4) == 4);
        Check("cards: Lone Champion pays exactly half more", Fed("slot_lone_champion", 1, 4) == 6 && Fed("slot_lone_champion", 1, 5) == 7 && Fed("slot_lone_champion", 0, 4) == 6 * (1 + Db.SameHeroBonus));
    }

    /// No limit of cards; copies and upgrades.
    /// Masks make no line and fill the bar, a full bar puts the Joker into the centre for some spins. He shows up nowhere else.
    static void JokerBar()
    {
        const int M = SlotMachine.Mask, J = SlotMachine.Joker, C = SlotMachine.Center; int need = Db.Slot.maskNeed;
        int[] three = { M, M, M, 0, J, 1, 2, 3, 2 }, one = { 0, 1, 2, 3, 4, 0, 1, 2, M };
        var run = CardRun(""); var st = Spin(run, three);
        Check("joker bar: masks make no line, not even with a Joker", Total(st) == 0 && !SlotMachine.AnyLine(new[] { M, J, M, M, J, M, 0, M, 1 }) && !SlotMachine.Anticipation(new[] { M, M, 0, 1, 2, 0, 3, 4, 0 }));
        Check("joker bar: every mask counts", run.masks == 3 && st[0].masks.Count == 3);
        run.slot.Nudge(0); run.slot.Nudge(2);
        Check("joker bar: a mask counts once, also after a Nudge", run.masks == 3);
        run.wave++; run.BeginWave(); Check("joker bar: the masks stay for the next wave", run.masks == 3);

        run = CardRun(""); run.masks = need - 1; st = Spin(run, one); var last = st[st.Count - 1];
        Check("joker bar: a full bar sends the Joker into the centre", last.kind == StepKind.Joker && last.held && last.board[C] == J && run.slot.JokerHeld && run.masks == 0);
        Check("joker bar: he holds the middle column, no hint for it", !run.slot.CanPush(1) && run.slot.CanPush(0) && !run.slot.CanBomb(J) && !(run.slot.hintValid && run.slot.hintIndex == 1));
        run.wave++; run.BeginWave(); int stay = 0; bool here = true; while (run.slot.JokerHeld && stay < 50) { stay++; st = run.slot.Spin(); here &= st[0].held && st[0].board[C] == J; }
        Check("joker bar: he stays for jokerSpins spins, also in the next wave, then he leaves", here && stay == Db.Slot.jokerSpins && stay == 3);
        st = run.slot.Spin(); Check("joker bar: the spin after that turns the centre again", !st[0].held && st[0].board[C] != J);
        run = CardRun(""); run.masks = need - 1; st = Spin(run, 0, 1, 2, 3, 4, 0, 1, M, 0);
        Check("joker bar: a line he makes where he lands pays at once and saves the spin", Total(st) == 1 && run.hitsThisWave == 1 && run.slot.missStreak == 0);

        run = CardRun("slot_joker_seed"); Check("joker bar: Joker Seed", run.slot.MaskNeed == need - Db.Slot.jokerSeedLess);
        run = CardRun("slot_torn_note"); Spin(run, NoLine); int first = run.masks; Spin(run, NoLine); int second = run.masks; run.wave++; run.BeginWave(); Spin(run, Row0); int third = run.masks; Spin(run, NoLine);
        Check("joker bar: Torn Note, the first miss of each wave", first == Db.Slot.tornNoteMasks && second == first && third == first && run.masks == 2 * first);
        run = CardRun("slot_wildcard"); Spin(run, NoLine); Spin(run, NoLine); Check("joker bar: Wildcard, the first spin of each wave", run.masks == Db.Slot.wildcardMasks);
        run = CardRun("slot_black_note"); run.masks = need - 1; Spin(run, one); int held = 0; while (run.slot.JokerHeld && held < 50) { held++; run.slot.Spin(); run.masks = 0; }
        Check("joker bar: Black Note, he stays longer", held == Db.Slot.jokerSpins + Db.Slot.blackNoteSpins);
        run = CardRun("slot_copycap"); Check("joker bar: Copycap does not copy masks", Spin(run, M, 1, M, 2, 3, 0, 4, 0, 1).Count == 1);
        run = CardRun("slot_powder_keg"); run.slot.script = null; st = Spin(run, M, M, M, 0, 1, 2, 3, 0, 4); Check("joker bar: Powder Keg leaves the masks alone", st.Count >= 2 && !st[1].gone[0] && st[1].gone[3]);

        var lesson = new RunState(Db.Camp(1), new List<string>(Db.StarterDeck), 3) { tutorial = true }; lesson.BeginWave(); int early = 0;
        for (int i = 0; i < 300; i++) foreach (int s in lesson.slot.RollBoard()) if (s == M) early++;
        lesson.wave = 3; int late = 0; for (int i = 0; i < 3000; i++) foreach (int s in lesson.slot.RollBoard()) if (s == M) late++;
        Check("joker bar: no masks in the first two waves of the tutorial", early == 0);
        Check("joker bar: masks show up as often as slot_rules.csv says", Math.Abs(late / 27000f - Db.Slot.maskChance) < 0.006f);
        int jokers = 0; for (int i = 0; i < 3000; i++) foreach (int s in lesson.slot.RollBoard()) if (s == J) jokers++;
        lesson.slot.jokerSpins = 1; int small = 0; for (int i = 0; i < 3000; i++) foreach (int s in lesson.slot.RollBoard()) if (s == M) small++;
        Check("joker bar: a spin never rolls the Joker himself", jokers == 0); Check("joker bar: no masks while he holds the centre", small == 0);

        // many spins with every tool and random cards: the bar never loses or invents a mask, he never leaves his cell
        var ids = new List<string>(); foreach (var c in Db.Cards) ids.Add(c.id);
        bool sum = true, sits = true, stays = true, hint = true, alone = true, only = true;
        for (int seed = 0; seed < 400; seed++)
        {
            var rnd = new Random(seed); string cards = ""; for (int i = 0; i < seed % 7; i++) cards += ids[rnd.Next(ids.Count)] + " ";
            run = CardRun(cards); run.rng = new Random(seed); int bar = 0;
            for (int i = 0; i < 60; i++)
            {
                run.gold = 100000; run.units.Clear(); if (i % 5 == 0) { run.wave = 2 + i / 5; run.BeginWave(); }
                bool before = run.slot.JokerHeld; int what = i == 0 ? 0 : rnd.Next(5), col = rnd.Next(3), sym = run.slot.board[rnd.Next(9)];
                if (what == 1 && !run.slot.CanPush(col) || what == 2 && !run.slot.CanBomb(sym)) continue;
                var steps = what == 1 ? run.slot.Nudge(col) : what == 2 ? run.slot.Bomb(sym) : run.slot.Spin();
                foreach (var s in steps)
                {
                    bar += s.masks.Count + s.extra; if (s.kind == StepKind.Joker) bar -= run.slot.MaskNeed;
                    if (s.held && s.board[C] != J) sits = false;
                    if (s.held && s.masks.Count > 0) alone = false;
                    int js = 0; foreach (int x in s.board) if (x == J) js++; if (js > 1) only = false;
                    if (s.held && s.gone != null && s.gone[C]) sits = false;
                }
                if (before && !steps[0].held) stays = false;
                if (bar != run.masks || bar < 0) sum = false;
                if (run.slot.JokerHeld && run.slot.hintValid && run.slot.hintIndex == 1) hint = false;
            }
        }
        Check("joker bar: no mask is lost or counted twice", sum); Check("joker bar: he sits in the centre as long as he is held", sits); Check("joker bar: he never leaves before the spin", stays); Check("joker bar: no hint for his column", hint);
        Check("joker bar: no new masks around him, whatever the cards and tools do", alone); Check("joker bar: never two Jokers", only);
    }

    static void Slots()
    {
        var run = CardRun(""); run.GainEssence(500); int n = 0;
        foreach (var c in Db.Cards) if (c.upgrades == null) { Check("cards: no limit of cards", run.BuyCard(c)); n++; }
        Check("cards: no limit of cards", run.cards.Count == n);
        run = CardRun("slot_double_ledger slot_x2"); run.GainEssence(100);
        var grand = Db.Card("slot_grand_ledger");
        Check("cards: Grand Ledger takes the place of Double Ledger", run.BuyCard(grand) && run.cards.Count == 2 && run.cards[0].def == grand && !run.Has("slot_double_ledger"));

        bool without = false, with = false, back = false, third = false, second = false, twice = false;
        var none = CardRun(""); var owner = CardRun("slot_double_ledger slot_rally_horn slot_militia"); var has = CardRun("slot_grand_ledger slot_rally_horn slot_rally_horn slot_militia slot_militia slot_x2");
        for (int i = 0; i < 1500; i++)
        {
            foreach (var c in none.RollCards(false)) without |= c == grand;
            foreach (var c in owner.RollCards(false)) { with |= c == grand; second |= c.id == "slot_rally_horn"; }
            foreach (var c in has.RollCards(false)) { back |= c.id == "slot_double_ledger"; third |= c.maxPick == 2; twice |= c.id == "slot_x2"; }
        }
        Check("offer: Grand Ledger only for the owner of Double Ledger, which does not come back", !without && with && !back);
        Check("offer: cards that can be owned twice come twice, never three times", second && !third && !twice);
    }

    /// Four-Leaf Clover: +2 heroes for every line of the first win through it, then it is gone until the next wave.
    static void Clover()
    {
        var run = new RunState(Db.Camp(1), new List<string>(Db.StarterDeck), 1); run.cards.Add(new CardInst { def = Db.Card("slot_clover") });
        run.wave = 1; run.BeginWave(); run.gold = 100000;
        int Total(List<LineHit> hits) { int n = 0; foreach (var h in hits) n += h.count; return n; }
        List<LineHit> Spin(params int[] b) { run.slot.forcedBoard = b; return run.slot.Spin()[0].hits; }
        run.cloverCell = 0;
        Check("clover: a line beside it leaves it alone", Total(Spin(1, 2, 3, 4, 0, 2, 3, 3, 3)) == 1 && run.cloverCell == 0);
        var hits = Spin(0, 0, 0, 0, 1, 2, 0, 3, 4);
        Check("clover: two lines through it at once, both get +2", hits.Count == 2 && Total(hits) == 6 && run.cloverCell == -1);
        Check("clover: used up for the rest of the wave", Total(Spin(1, 1, 1, 0, 2, 3, 2, 4, 0)) == 1);
        run.wave = 2; run.BeginWave();
        Check("clover: a new one in the next wave", run.cloverCell >= 0);
    }

    public static int Main()
    {
        StatConfig.HeadlessDir = "../../../SlotBattlerUnity/SlotBattler/Assets/Resources/Config";      // the tools run in Tools/dev/build
        Save.persist = false; Sfx.mute = true; Save.Load();
        int fresh = 0; bool IsNew(int top, int old) => top != old;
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
                int[] price = { 100, 150, 200, 250, 350, 450, 600, 800, 1000, 1200, 1400 };
                for (int n = 0; n < price.Length; n++) Check("gold: the price of every spin of a wave, +200 past the end of the list", Db.SpinCostAt(n) == price[n]);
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
            Check("nudge: 1 per wave", run.nudgeCharges == 1);
            int pushed = 0;
            for (int k = 0; k < 2; k++)
            {
                var steps = slot.Spin(); run.PlaceHits(steps[0].hits);
                foreach (var s in steps) if (s.kind == StepKind.Nudge) pushed++;
            }
            Check("nudge: a spin does not use it", pushed == 0 && run.nudgeCharges == 1);

            var a = (int[])slot.board.Clone();
            bool sure = slot.hintValid; int col = sure ? slot.hintIndex : seed % 3; slot.jokerSpins = 0;
            var st = slot.Push(col);
            bool ok = true;
            for (int i = 0; i < 9; i++) ok &= i == col ? st.board[i] >= 0 && st.board[i] != SlotMachine.Joker : st.board[i] == (i % 3 == col ? a[i - 3] : a[i]);
            Check("nudge: only that column moves, 1 cell down, a new symbol on top", ok);
            Check("nudge: a hinted push always pays", !sure || st.hits.Count > 0);
            if (IsNew(st.board[col], a[6 + col])) fresh++;

            a = (int[])slot.board.Clone();
            int sym = a[seed % 9];
            st = slot.Bomb(sym)[0];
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
        Check("nudge: the symbol on top is random, not the one from the bottom", Math.Abs(fresh / 3000f - 0.8f) < 0.05f);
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
        Fang(); Clover(); ManualNudge(); NewCards(); JokerBar(); SpinRules(); Slots();
        Traits();
        ShieldBash();
        PowerShot(); ShotAreas(); HitCircles(); Shadowstep(); AxePoses(); Bouncing(); Casting(); Breath();
        Areas();
        Waves();
        Types();
        SuddenDeath(); Hearts();
        Crowd(); Charge();
        BrokenLevels();
        BrokenConfig();
        SlotCases();
        Joining();
        Essence();
        foreach (var k in n) Console.WriteLine((bad.ContainsKey(k.Key) ? "FAIL " + bad[k.Key] + "/" : "ok   ") + k.Value + "  " + k.Key);
        return fails > 0 ? 1 : 0;
    }
}
