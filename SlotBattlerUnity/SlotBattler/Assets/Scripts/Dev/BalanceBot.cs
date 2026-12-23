using System.Collections.Generic;
using System.Text;
using UnityEngine;

namespace SB
{
    /// Headless "average player" that plays whole camps with the real rules (slot, board, battle, cards).
    /// Used to tune the numbers; no Unity objects are touched.
    public static class BalanceBot
    {
        /// How often the bot makes the good choice when it absorbs or picks a card; otherwise it takes a random one (a new player: 0.3).
        public static float Focus = 1f;
        /// Spend Essence on rerolls until one of the first Wanted cards of Prefer shows up.
        public static bool Rerolls = true;
        public static int Wanted = 10;
        public static List<string> DefaultDeck;      // null = the starters

        public class Result
        {
            public bool won; public int waves; public int wallHp; public float battleTime; public int heroDeaths; public int pieces, maxLevel, sumLevel;
            public float[] waveTime; public int[] waveWall;
            public int spins, hitSpins, heroes, nudgeHeroes, maxMiss, natural, pity, card, sold;
            public int essEarned, essLeft, rerolls, offers, bought;
        }

        /// Cards the bot likes best, strongest first; any other card is taken as it comes.
        static readonly string[] Prefer =
        {
            "slot_wildcard", "slot_powder_keg", "slot_golden_lever", "slot_clover", "slot_golden_crest", "slot_crooked_fang", "slot_magic_lamp", "slot_copycap",
            "slot_ban_stamp", "slot_gold_tooth", "slot_double_ledger", "slot_rebound_axis", "slot_long_fuse", "slot_black_note", "slot_joker_seed",
        };

        public static Result Play(int campIndex, int level, int star, int seed, List<string> deck = null, float skill = 1f)
        {
            var camp = Db.Camp(campIndex);
            var run = new RunState(camp, deck ?? DefaultDeck ?? new List<string>(Db.StarterDeck), seed);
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
                foreach (var h in sim.heroes) if (h.dead && !h.summon) res.heroDeaths++;
                int alive = sim.AliveHeroes;
                sim.ApplyEndOfWave();
                if (run.wallHp <= 0 || !sim.finished) break;
                run.WinBattle(sim.time, alive, sim.HeroCount);
                if (run.wave >= camp.waves) { res.won = true; break; }
                var offer = run.RollCards(run.WaveKind != WaveType.Normal);
                if (offer.Count > 0)
                {
                    res.offers++;
                    int best = Best(run, offer, out var pick);
                    // nothing it likes and can pay: reroll while enough is left to buy an Uncommon card afterwards
                    while (Rerolls && best >= Wanted && run.essence >= run.RerollCost + Db.CardPrices[1])
                    {
                        var next = run.Reroll(run.WaveKind != WaveType.Normal);
                        res.rerolls++;
                        if (next.Count == 0) break;
                        offer = next; best = Best(run, offer, out pick);
                    }
                    if (run.Rand() >= Focus) { var any = offer[run.Rand(offer.Count)]; if (run.CanBuy(any)) pick = any; }
                    if (pick != null && run.BuyCard(pick))
                    {
                        res.bought++;
                        if (pick.id == "slot_old_crown") run.favoredHero = StrongestHero(run);
                    }
                }
                run.wave++;
                run.BeginWave();
            }
            res.essEarned = run.essenceEarned; res.essLeft = run.essence;
            res.waves = run.wavesCleared; res.wallHp = run.wallHp;
            res.spins = run.totalSpins; res.hitSpins = run.slot.statHitSpins; res.maxMiss = run.slot.statMaxMissStreak;
            res.natural = run.slot.statNatural; res.pity = run.slot.statPity; res.card = run.slot.statCard;
            res.heroes = statHeroes; res.nudgeHeroes = statNudge; res.sold = statSold; statHeroes = statNudge = statSold = 0;
            foreach (var p in run.units) { res.pieces++; res.sumLevel += p.level; res.maxLevel = Mathf.Max(res.maxLevel, p.level); }
            return res;
        }

        static int statHeroes, statNudge, statSold;

        /// The bot's favourite card among those it can pay for and its rank (999 = none of the preferred ones); null = nothing affordable.
        static int Best(RunState run, List<CardDef> offer, out CardDef pick)
        {
            pick = null; int best = 999;
            foreach (var c in offer)
            {
                if (!run.CanBuy(c)) continue;
                int k = System.Array.IndexOf(Prefer, c.id);
                if (pick == null) pick = c;
                if (k >= 0 && k < best) { best = k; pick = c; }
            }
            return best;
        }

        static void Place(RunState run, List<LineHit> hits, bool nudge = false)
        {
            int n = run.PlaceHits(hits).Count;
            statHeroes += n; if (nudge) statNudge += n;
        }

        /// An average player: nudges into a line when one is a push away, uses Crooked Fang, spins while the gold lasts,
        /// bombs the most common symbol, and feeds heroes to a few favourites whenever the field is full.
        static void Ready(RunState run, float skill)
        {
            int guard = 0;
            var slot = run.slot;
            if (run.Has("slot_ban_stamp")) run.bannedHero = WeakestHero(run);
            Feed(run, false);
            while (guard++ < 200)
            {
                if (slot.hasBoard && run.Rand() < skill)
                {
                    if (run.fangReady)
                    {
                        int cell = slot.FangHint();
                        if (cell >= 0) { Place(run, slot.Fang(cell).hits); continue; }
                    }
                    if (slot.hintValid && run.nudgeCharges > 0)
                    {
                        run.nudgeCharges--;
                        Place(run, slot.Nudge(slot.hintIndex).hits, true);
                        continue;
                    }
                    if (run.bombCharges > 0 && run.gold < Db.SpinCostAt(run.paidSpinsThisWave + 1))
                    {
                        run.bombCharges--;
                        var n = new int[6]; int best = 0;
                        foreach (int s in slot.board) { n[s]++; if (n[s] > n[best]) best = s; }
                        Place(run, slot.Bomb(best).hits, true);
                        continue;
                    }
                }
                if (run.OverLimit && run.CanAffordSpin) Feed(run, true);
                if (!run.CanAffordSpin || run.OverLimit) break;
                foreach (var st in slot.Spin()) Place(run, st.hits);
            }
            Feed(run, false);
        }

        /// Absorb: twins of the strongest heroes always, the weakest hero only to make room (force) or when the field is over the limit.
        static void Feed(RunState run, bool force)
        {
            int guard = 0;
            while (guard++ < 60 && run.units.Count > 1)
            {
                bool room = !force && !run.OverLimit || force && run.units.Count <= run.unitLimit;
                var l = new List<HeroPiece>(run.units);
                l.Sort((a, b) => a.level.CompareTo(b.level));
                HeroPiece v = l[0], t = null;
                // the carry eats until its next evolution is closest; twins give a bonus level
                for (int i = l.Count - 1; i > 0; i--)
                {
                    if (!run.CanAbsorb(v, l[i])) continue;
                    if (t == null || Score(run, v, l[i]) > Score(run, v, t)) t = l[i];
                }
                if (t == null) return;
                if (run.Rand() >= Focus) { var r = l[1 + run.Rand(l.Count - 1)]; if (run.CanAbsorb(v, r)) t = r; }
                bool evolves = Db.Form(run.LevelAfter(v, t)) > t.Form;
                if (room && !(evolves && run.units.Count > 3)) return;
                run.Absorb(v, t);
                while (t.NeedsPick) run.Pick(t, run.Rand(2));
            }
        }

        static float Score(RunState run, HeroPiece v, HeroPiece t) =>
            t.level + (v.deckIdx == t.deckIdx ? 3f : 0f) + (Db.Form(run.LevelAfter(v, t)) > t.Form ? 6f : 0f);

        static int WeakestHero(RunState run)
        {
            var n = new int[5];
            foreach (var p in run.units) n[p.deckIdx] += p.level;
            int w = 0; for (int h = 1; h < 5; h++) if (n[h] < n[w]) w = h;
            return w;
        }

        static int StrongestHero(RunState run)
        {
            var n = new int[5];
            foreach (var p in run.units) n[p.deckIdx] += p.level;
            int w = 0; for (int h = 1; h < 5; h++) if (n[h] > n[w]) w = h;
            return w;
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
            float spins = 0, hitSpins = 0, heroes = 0, nh = 0, nat = 0, pity = 0, card = 0, sold = 0, ee = 0, el = 0, rr = 0, of = 0, bo = 0; int maxMiss = 0;
            int wins = 0; float waves = 0, wall = 0, deaths = 0, time = 0, pieces = 0, tier = 0, suml = 0;
            var wt = new float[c.waves]; var ww = new float[c.waves]; var cnt = new int[c.waves];
            for (int i = 0; i < runs; i++)
            {
                var r = Play(camp, lv, star, 1000 + i * 7919 + camp * 31, null, skill);
                if (r.won) wins++;
                spins += r.spins; hitSpins += r.hitSpins; heroes += r.heroes; nh += r.nudgeHeroes; maxMiss = Mathf.Max(maxMiss, r.maxMiss); nat += r.natural; pity += r.pity; card += r.card; sold += r.sold; ee += r.essEarned; el += r.essLeft; rr += r.rerolls; of += r.offers; bo += r.bought;
                waves += r.waves; wall += r.wallHp; deaths += r.heroDeaths; time += r.battleTime; pieces += r.pieces; tier += r.maxLevel; suml += r.sumLevel;
                for (int w = 0; w < c.waves; w++) if (r.waveTime[w] > 0) { wt[w] += r.waveTime[w]; ww[w] += r.waveWall[w]; cnt[w]++; }
            }
            var sb = new StringBuilder();
            sb.AppendFormat("camp {0} lv{1} s{2} skill {3:0.0}: win {4,3}%  waves {5:0.0}/{6}  wall {7:0}  deaths {8:0.0}  pieces {9:0.0} maxLevel {10:0.0} sumLevel {11:0.0}\n",
                camp, lv, star, skill, wins * 100 / runs, waves / runs, c.waves, wall / runs, deaths / runs, pieces / runs, tier / runs, suml / runs);
            float wv = Mathf.Max(1f, waves + (runs - wins));   // waves played (cleared + the lost one)
            sb.AppendFormat("    slot: spins/wave {0:0.0}  hit% {1:0}  heroes/wave {2:0.00} (nudge+bomb {3:0.00})  heroes/spin {4:0.00}  worst miss streak {5}\n",
                spins / wv, 100f * hitSpins / Mathf.Max(1f, spins), heroes / wv, nh / wv, heroes / Mathf.Max(1f, spins), maxMiss);
            sb.AppendFormat("    hits: natural {0:0}%  pity {1:0}%  card {2:0}% of spins   sold/run {3:0.0}\n",
                100f * nat / Mathf.Max(1f, spins), 100f * pity / Mathf.Max(1f, spins), 100f * card / Mathf.Max(1f, spins), sold / runs);
            sb.AppendFormat("    essence/run: earned {0:0.0}  left {1:0.0}   rerolls {2:0.0}, bought {4:0.0} in {3:0.0} offers\n", ee / runs, el / runs, rr / runs, of / runs, bo / runs);
            sb.Append("    t/wall per wave:");
            for (int w = 0; w < c.waves; w++) if (cnt[w] > 0) sb.AppendFormat(" {0:0}s/{1:0}", wt[w] / cnt[w], ww[w] / cnt[w]);
            sb.Append("\n");
            return sb.ToString();
        }
    }
}
