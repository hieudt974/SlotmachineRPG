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
        e.baseAmr = 0; e.spawnT = 0;
        prep?.Invoke(sim.heroes[0], e);
        float hp = e.hp + e.ShieldTotal;
        sim.Damage(sim.heroes[0], e, 100f, kind);
        return hp - e.hp - e.ShieldTotal;
    }
    static bool Near(float a, float b) => Math.Abs(a - b) < 0.6f;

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

    public static int Main()
    {
        Save.persist = false; Sfx.mute = true; Save.Load();
        for (int seed = 0; seed < 3000; seed++)
        {
            var run = new RunState(Db.Camp(1), new List<string>(Db.StarterDeck), seed);
            run.wave = 1; run.BeginWave();
            var slot = run.slot;
            Check("bomb: 1 free per wave", run.bombCharges == 1);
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
                Check("absorb: takes over the XP (+1 for a twin)", t.xp == Math.Min(Db.XpFor(Db.MaxLevel), xp + v.xp + (same ? 1 : 0)));
                Check("absorb: reports an evolution", ev == (t.Form > f));
                forms = t.Form;
            }
            Check("evolve: one skill pick per new form", t.picks.Count == 0 && t.NeedsPick == (forms > 1));
            int picks = 0; while (t.NeedsPick) { var o = run.PickOptions(t); Check("evolve: 2 different skills to choose from", o.Length == 2 && o[0].id != o[1].id); run.Pick(t, seed % 2); picks++; }
            Check("evolve: picks = form - 1", picks == t.Form - 1 && run.SkillsOf(t).Count == picks);
        }
        foreach (var m in new[] { new[] { 5, 4 }, new[] { 10, 8 }, new[] { 15, 15 }, new[] { 20, 25 } })
        {
            var tr = new RunState(Db.Camp(1), new List<string>(Db.StarterDeck), 1); var hero = tr.PlaceNew(0); int fed = 0;
            while (hero.level < m[0]) { tr.Absorb(tr.PlaceNew(0), hero); fed++; }
            Check("levels: level " + m[0] + " takes " + m[1] + " twins", fed == m[1] && hero.level == m[0]);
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
            Check("levels: forms change at 5, 10, 15", Db.Form(l) == (l >= 15 ? 4 : l >= 10 ? 3 : l >= 5 ? 2 : 1));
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
        Traits();
        Joining();
        Essence();
        foreach (var k in n) Console.WriteLine((bad.ContainsKey(k.Key) ? "FAIL " + bad[k.Key] + "/" : "ok   ") + k.Value + "  " + k.Key);
        return fails > 0 ? 1 : 0;
    }
}
