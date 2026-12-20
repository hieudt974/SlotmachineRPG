using System.Collections.Generic;
using System.Text;
using UnityEngine;

namespace SB
{
    /// Headless "average player" that plays whole camps with the real rules (slot, board, battle, cards).
    /// Used to tune the numbers; no Unity objects are touched.
    public static class BalanceBot
    {
        public class Result
        {
            public bool won; public int waves; public int wallHp; public float battleTime; public int heroDeaths; public int pieces, maxTier;
            public float[] waveTime; public int[] waveWall;
            public int spins, hitSpins, heroes, nudgeHeroes, maxMiss, natural, pity, card, sold;
        }

        /// Cards the bot likes best, strongest first; any other card is taken as it comes.
        static readonly string[] Prefer =
        {
            "slot_wildcard", "slot_golden_lever", "slot_clover", "slot_golden_crest", "slot_crooked_fang", "slot_magic_lamp", "slot_copycap",
            "slot_ban_stamp", "slot_gold_tooth", "slot_double_ledger", "slot_rebound_axis", "slot_black_note", "slot_joker_seed",
        };

        public static Result Play(int campIndex, int level, int star, int seed, List<string> deck = null, float skill = 1f)
        {
            var camp = Db.Camp(campIndex);
            var run = new RunState(camp, deck ?? new List<string>(Db.StarterDeck), seed);
            for (int i = 0; i < 5; i++) run.deckSave[i] = new HeroSave { id = run.deck[i].id, level = level, star = star };
            var res = new Result { waveTime = new float[camp.waves], waveWall = new int[camp.waves] };
            run.BeginWave();
            while (true)
            {
                Ready(run, skill);
                var sim = new BattleSim(run);
                int guard = 0;
                while (!sim.finished && guard++ < 4000) sim.Step(0.05f);
                res.battleTime += sim.time;
                res.waveTime[run.wave - 1] = sim.time; res.waveWall[run.wave - 1] = run.wallHp;
                foreach (var h in sim.heroes) if (h.dead) res.heroDeaths++;
                int alive = sim.AliveHeroes;
                sim.ApplyEndOfWave();
                if (run.wallHp <= 0 || !sim.finished) break;
                run.WinBattle(sim.time, alive, sim.heroes.Count);
                if (run.wave >= camp.waves) { res.won = true; break; }
                var offer = run.RollCards(run.WaveKind != WaveType.Normal);
                if (offer.Count > 0)
                {
                    CardDef pick = offer[0];
                    int best = 999;
                    foreach (var c in offer) { int k = System.Array.IndexOf(Prefer, c.id); if (k >= 0 && k < best) { best = k; pick = c; } }
                    run.TakeCard(pick);
                    if (pick.id == "slot_old_crown") run.favoredHero = StrongestHero(run);
                }
                run.wave++;
                run.BeginWave();
            }
            res.waves = run.wavesCleared; res.wallHp = run.wallHp;
            res.spins = run.totalSpins; res.hitSpins = run.slot.statHitSpins; res.maxMiss = run.slot.statMaxMissStreak;
            res.natural = run.slot.statNatural; res.pity = run.slot.statPity; res.card = run.slot.statCard;
            res.heroes = statHeroes; res.nudgeHeroes = statNudge; res.sold = statSold; statHeroes = statNudge = statSold = 0;
            foreach (var p in run.units) { res.pieces++; res.maxTier = Mathf.Max(res.maxTier, p.tier); }
            return res;
        }

        static int statHeroes, statNudge, statSold;

        static void Place(RunState run, List<LineHit> hits, bool nudge = false)
        {
            int n = run.PlaceHits(hits).Count;
            statHeroes += n; if (nudge) statNudge += n;
        }

        /// An average player: merges every pair, nudges into a line when one is a nudge away, uses Crooked Fang,
        /// spins while the gold lasts, and sells its weakest hero when the field is full with nothing to merge.
        static void Ready(RunState run, float skill)
        {
            int guard = 0;
            var slot = run.slot;
            if (run.Has("slot_ban_stamp")) run.bannedHero = WeakestHero(run);
            MergeAll(run);
            while (guard++ < 200)
            {
                if (slot.hasBoard && run.Rand() < skill)
                {
                    if (run.fangReady)
                    {
                        int cell = slot.FangHint();
                        if (cell >= 0) { Place(run, slot.Fang(cell).hits); MergeAll(run); continue; }
                    }
                    if (slot.hintValid && run.nudgeCharges > 0)
                    {
                        run.nudgeCharges--;
                        Place(run, slot.Nudge(slot.hintIsRow, slot.hintIndex, slot.hintDir).hits, true);
                        MergeAll(run); continue;
                    }
                }
                if (run.AtLimit)
                {
                    // nothing to merge: sell the weakest hero if that buys another spin
                    if (run.units.Count < 2 || run.gold + Db.SellPrice(1) < run.SpinCost || run.Rand() >= skill) break;
                    var weak = run.units[0];
                    foreach (var p in run.units) if (p.tier < weak.tier) weak = p;
                    if (weak.tier > 1 && run.wave > 3) break;      // an all-merged field is worth more than one more spin
                    run.Sell(weak); statSold++;
                }
                if (!run.CanAffordSpin) break;
                foreach (var st in slot.Spin()) Place(run, st.hits);
                MergeAll(run);
            }
        }

        static int WeakestHero(RunState run)
        {
            var n = new int[5];
            foreach (var p in run.units) n[p.deckIdx] += 1 << (p.tier - 1);
            int w = 0; for (int h = 1; h < 5; h++) if (n[h] < n[w]) w = h;
            return w;
        }

        static int StrongestHero(RunState run)
        {
            var n = new int[5];
            foreach (var p in run.units) n[p.deckIdx] += 1 << (p.tier - 1);
            int w = 0; for (int h = 1; h < 5; h++) if (n[h] > n[w]) w = h;
            return w;
        }

        /// Merge every pair.
        static void MergeAll(RunState run)
        {
            bool again = true; int guard = 0;
            while (again && guard++ < 100)
            {
                again = false;
                foreach (var p in run.units)
                {
                    var o = run.MergePartner(p);
                    if (o == null) continue;
                    run.Merge(p, o); again = true; break;
                }
            }
        }

        public static string Report(int runs = 40, int[] levels = null)
        {
            levels = levels ?? new[] { 1, 2, 3, 4, 5, 6, 7 };
            var sb = new StringBuilder();
            for (int camp = 1; camp <= Db.Camps.Count; camp++)
            {
                int lv = levels[Mathf.Min(camp - 1, levels.Length - 1)];
                sb.Append(Line(camp, lv, 0, runs));
            }
            return sb.ToString();
        }

        public static string Line(int camp, int lv, int star, int runs, float skill = 1f)
        {
            var c = Db.Camp(camp);
            float spins = 0, hitSpins = 0, heroes = 0, nh = 0, nat = 0, pity = 0, card = 0, sold = 0; int maxMiss = 0;
            int wins = 0; float waves = 0, wall = 0, deaths = 0, time = 0, pieces = 0, tier = 0;
            var wt = new float[c.waves]; var ww = new float[c.waves]; var cnt = new int[c.waves];
            for (int i = 0; i < runs; i++)
            {
                var r = Play(camp, lv, star, 1000 + i * 7919 + camp * 31, null, skill);
                if (r.won) wins++;
                spins += r.spins; hitSpins += r.hitSpins; heroes += r.heroes; nh += r.nudgeHeroes; maxMiss = Mathf.Max(maxMiss, r.maxMiss); nat += r.natural; pity += r.pity; card += r.card; sold += r.sold;
                waves += r.waves; wall += r.wallHp; deaths += r.heroDeaths; time += r.battleTime; pieces += r.pieces; tier += r.maxTier;
                for (int w = 0; w < c.waves; w++) if (r.waveTime[w] > 0) { wt[w] += r.waveTime[w]; ww[w] += r.waveWall[w]; cnt[w]++; }
            }
            var sb = new StringBuilder();
            sb.AppendFormat("camp {0} lv{1} s{2} skill {3:0.0}: win {4,3}%  waves {5:0.0}/{6}  wall {7:0}  deaths {8:0.0}  pieces {9:0.0} maxTier {10:0.0}\n",
                camp, lv, star, skill, wins * 100 / runs, waves / runs, c.waves, wall / runs, deaths / runs, pieces / runs, tier / runs);
            float wv = Mathf.Max(1f, waves + (runs - wins));   // waves played (cleared + the lost one)
            sb.AppendFormat("    slot: spins/wave {0:0.0}  hit% {1:0}  heroes/wave {2:0.00} (nudge {3:0.00})  heroes/spin {4:0.00}  worst miss streak {5}\n",
                spins / wv, 100f * hitSpins / Mathf.Max(1f, spins), heroes / wv, nh / wv, heroes / Mathf.Max(1f, spins), maxMiss);
            sb.AppendFormat("    hits: natural {0:0}%  pity {1:0}%  card {2:0}% of spins   sold/run {3:0.0}\n",
                100f * nat / Mathf.Max(1f, spins), 100f * pity / Mathf.Max(1f, spins), 100f * card / Mathf.Max(1f, spins), sold / runs);
            sb.Append("    t/wall per wave:");
            for (int w = 0; w < c.waves; w++) if (cnt[w] > 0) sb.AppendFormat(" {0:0}s/{1:0}", wt[w] / cnt[w], ww[w] / cnt[w]);
            sb.Append("\n");
            return sb.ToString();
        }
    }
}
