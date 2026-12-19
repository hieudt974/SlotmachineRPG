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
            public int spins, hitSpins, heroes, nudgeHeroes, maxMiss;
        }

        static readonly string[] Prefer =
        {
            "rlt_four_shard_crown", "rlt_champion_cape", "rlt_royal_decree", "rlt_field_promotion", "rlt_war_drum", "rlt_hearty_stew", "rlt_swift_gauntlets",
            "rlt_whetstone", "rlt_ration_pack", "rlt_drill_manual", "rlt_arcane_tome", "rlt_war_paint", "rlt_healing_spring", "rlt_lucky_purse",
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
                sim.ApplyEndOfWave();
                if (run.WaveKind != WaveType.Normal) run.elitesSeen++;
                if (run.wallHp <= 0 || !sim.finished) break;
                run.wavesCleared = run.wave;
                run.OnWaveCleared();
                if (run.wave >= camp.waves) { res.won = true; break; }
                var offer = run.RollCards(run.WaveKind != WaveType.Normal);
                if (offer.Count > 0)
                {
                    CardDef pick = offer[0];
                    int best = 999;
                    foreach (var c in offer) { int k = System.Array.IndexOf(Prefer, c.id); if (k >= 0 && k < best) { best = k; pick = c; } }
                    run.TakeCard(pick);
                }
                run.wave++;
                run.BeginWave();
            }
            res.waves = run.wavesCleared; res.wallHp = run.wallHp;
            res.spins = run.totalSpins; res.hitSpins = run.slot.statHitSpins; res.maxMiss = run.slot.statMaxMissStreak;
            res.heroes = statHeroes; res.nudgeHeroes = statNudge; statHeroes = statNudge = 0;
            foreach (var p in run.AllPieces()) { res.pieces++; res.maxTier = Mathf.Max(res.maxTier, p.tier); }
            return res;
        }

        static int statHeroes, statNudge;

        static void Ready(RunState run, float skill)
        {
            int guard = 0;
            Arrange(run);
            while (run.gems >= run.SpinCost && guard++ < 200)
            {
                var slot = run.slot;
                // hold a column when a row/diagonal already shows a pair
                if (slot.hasBoard && run.holdsUsed == 0 && slot.holdCol < 0 && run.Rand() < skill)
                {
                    int col = PairColumn(slot);
                    if (col >= 0) slot.holdCol = col;
                }
                var hits = slot.Spin();
                foreach (var h in hits) run.PlaceNew(h.hero);
                statHeroes += hits.Count;
                if (hits.Count == 0 && slot.hintValid && run.NudgeCost <= Mathf.Min(run.gems, 1) && run.Rand() < skill)
                {
                    run.gems -= run.NudgeCost;
                    bool isRow = slot.hintIsRow; int idx = slot.hintIndex, dir = slot.hintDir;
                    foreach (var h in slot.Nudge(isRow, idx, dir)) { run.PlaceNew(h.hero); statHeroes++; statNudge++; }
                }
                Arrange(run);
            }
        }

        static int PairColumn(SlotMachine slot)
        {
            var b = slot.board;
            for (int l = 3; l < 8; l++)
            {
                var L = SlotMachine.Lines[l];
                for (int skip = 0; skip < 3; skip++)
                {
                    int i1 = L[(skip + 1) % 3], i2 = L[(skip + 2) % 3];
                    if (b[i1] != b[i2] || b[i1] == SlotMachine.Joker || slot.marked[i1] && slot.marked[i2]) continue;
                    if (slot.CanHold(i1 % 3)) return i1 % 3;
                }
            }
            return -1;
        }

        /// Merge every pair, then keep the strongest pieces on the field.
        static void Arrange(RunState run)
        {
            bool again = true; int guard = 0;
            while (again && guard++ < 100)
            {
                again = false;
                foreach (var p in run.AllPieces())
                {
                    var o = run.MergePartner(p);
                    if (o == null) continue;
                    run.Merge(p, o); again = true; break;
                }
            }
            for (int b = 0; b < run.bench.Length; b++)
            {
                var p = run.bench[b];
                if (p == null) continue;
                int free = -1;
                int row = run.deck[p.deckIdx].role == Role.Tanker ? 0 : run.deck[p.deckIdx].role == Role.Attacker ? 1 : 2;
                for (int c = 0; c < 3 && free < 0; c++) if (run.field[row * 3 + c] == null) free = row * 3 + c;
                for (int i = 0; i < run.field.Length && free < 0; i++) if (run.field[i] == null) free = i;
                if (free >= 0) { run.field[free] = p; run.bench[b] = null; continue; }
                int weak = -1;
                for (int i = 0; i < run.field.Length; i++) if (run.field[i].tier < p.tier && (weak < 0 || run.field[i].tier < run.field[weak].tier)) weak = i;
                if (weak >= 0) { var t = run.field[weak]; run.field[weak] = p; run.bench[b] = t; }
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
            float spins = 0, hitSpins = 0, heroes = 0, nh = 0; int maxMiss = 0;
            int wins = 0; float waves = 0, wall = 0, deaths = 0, time = 0, pieces = 0, tier = 0;
            var wt = new float[c.waves]; var ww = new float[c.waves]; var cnt = new int[c.waves];
            for (int i = 0; i < runs; i++)
            {
                var r = Play(camp, lv, star, 1000 + i * 7919 + camp * 31, null, skill);
                if (r.won) wins++;
                spins += r.spins; hitSpins += r.hitSpins; heroes += r.heroes; nh += r.nudgeHeroes; maxMiss = Mathf.Max(maxMiss, r.maxMiss);
                waves += r.waves; wall += r.wallHp; deaths += r.heroDeaths; time += r.battleTime; pieces += r.pieces; tier += r.maxTier;
                for (int w = 0; w < c.waves; w++) if (r.waveTime[w] > 0) { wt[w] += r.waveTime[w]; ww[w] += r.waveWall[w]; cnt[w]++; }
            }
            var sb = new StringBuilder();
            sb.AppendFormat("camp {0} lv{1} s{2} skill {3:0.0}: win {4,3}%  waves {5:0.0}/{6}  wall {7:0}  deaths {8:0.0}  pieces {9:0.0} maxTier {10:0.0}\n",
                camp, lv, star, skill, wins * 100 / runs, waves / runs, c.waves, wall / runs, deaths / runs, pieces / runs, tier / runs);
            float wv = Mathf.Max(1f, waves + (runs - wins));   // waves played (cleared + the lost one)
            sb.AppendFormat("    slot: spins/wave {0:0.0}  hit% {1:0}  heroes/wave {2:0.00} (nudge {3:0.00})  heroes/spin {4:0.00}  worst miss streak {5}\n",
                spins / wv, 100f * hitSpins / Mathf.Max(1f, spins), heroes / wv, nh / wv, heroes / Mathf.Max(1f, spins), maxMiss);
            sb.Append("    t/wall per wave:");
            for (int w = 0; w < c.waves; w++) if (cnt[w] > 0) sb.AppendFormat(" {0:0}s/{1:0}", wt[w] / cnt[w], ww[w] / cnt[w]);
            sb.Append("\n");
            return sb.ToString();
        }
    }
}
