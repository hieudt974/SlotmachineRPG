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
            public bool won; public int waves; public int hearts, lostWaves; public float battleTime; public int heroDeaths; public int pieces, maxLevel, sumLevel;
            public float[] waveTime, waveHurt, waveDead, wavePower, creepHit, bigHit; public int suddenDeaths; public float longest; public int[] waveHearts;
            public int spins, hitSpins, heroes, nudgeHeroes, maxMiss, natural, pity, card, bar, jokers, sold;
            public int essEarned, essLeft, rerolls, offers, bought;
        }

        /// Cards the bot likes best, strongest first; any other card is taken as it comes.
        static readonly string[] Prefer =
        {
            "slot_militia", "slot_wildcard", "slot_clover", "slot_golden_crest", "slot_golden_lever", "slot_lone_champion", "slot_ban_stamp", "slot_crooked_fang",
            "slot_blood_oath", "slot_resonant_anvil", "slot_echo_lantern", "slot_grand_ledger", "slot_royal_contract", "slot_rebound_axis", "slot_powder_keg", "slot_greedy_tail",
            "slot_copycap", "slot_black_note", "slot_rally_horn", "slot_gold_tooth", "slot_echo_mirror", "slot_double_ledger",
        };

        public static Result Play(int campIndex, int level, int star, int seed, List<string> deck = null, float skill = 1f)
        {
            var camp = Db.Camp(campIndex);
            var run = new RunState(camp, deck ?? DefaultDeck ?? new List<string>(Db.StarterDeck), seed);
            if (level > 0) for (int i = 0; i < 5; i++) run.deckSave[i] = new HeroSave { id = run.deck[i].id, level = level, star = star };
            var res = new Result { waveTime = new float[camp.waves], waveHearts = new int[camp.waves], waveHurt = new float[camp.waves], waveDead = new float[camp.waves], wavePower = new float[camp.waves], creepHit = new float[camp.waves], bigHit = new float[camp.waves] };
            run.BeginWave();
            while (true)
            {
                Ready(run, skill);
                var sim = new BattleSim(run);
                int guard = 0;
                while (!sim.finished && guard++ < 6000) sim.Step(0.05f);
                res.battleTime += sim.time;
                if (sim.suddenDeath) res.suddenDeaths++;
                res.longest = Mathf.Max(res.longest, sim.time);
                // share of an average hero's HP that one plain hit takes
                float mean = 0, amr = 0; foreach (var h in sim.heroes) if (!h.summon) { mean += h.maxHp / sim.HeroCount; amr += h.Amr / sim.HeroCount; }
                float ca = 0; int cn = 0;
                foreach (var e in sim.enemies)
                {
                    float hit = e.baseAtk * (1f - Mathf.Min(Db.DrCap, amr * Db.DrPerArmor)) / Mathf.Max(1f, mean);
                    if (e.IsBig) res.bigHit[run.wave - 1] = hit; else { ca += hit; cn++; }
                }
                res.creepHit[run.wave - 1] = ca / Mathf.Max(1, cn);
                res.waveTime[run.wave - 1] = sim.time; res.waveHearts[run.wave - 1] = run.hearts; if (sim.overrun) res.lostWaves++;
                float hp = 0, max = 0;
                foreach (var h in sim.heroes)
                {
                    if (h.summon) continue;
                    if (h.dead) res.heroDeaths++;
                    hp += Mathf.Max(0f, h.hp); max += h.maxHp;
                    res.wavePower[run.wave - 1] += Db.UnitMult(h.level);
                }
                res.waveHurt[run.wave - 1] = 1f - hp / Mathf.Max(1f, max);
                res.waveDead[run.wave - 1] = 1f - sim.AliveHeroes / Mathf.Max(1f, sim.HeroCount);
                sim.ApplyEndOfWave();
                if (run.Lost(sim.overrun) || !sim.finished) break;
                run.WinBattle(sim.time);
                if (run.wave >= camp.waves) { res.won = true; break; }
                Shop(run, res);
                run.NextWave();
            }
            res.essEarned = run.essenceEarned; res.essLeft = run.essence;
            res.waves = run.wavesCleared; res.hearts = run.hearts;
            res.spins = run.totalSpins; res.hitSpins = run.slot.statHitSpins; res.maxMiss = run.slot.statMaxMissStreak;
            res.natural = run.slot.statNatural; res.pity = run.slot.statPity; res.card = run.slot.statCard; res.bar = run.slot.statBar; res.jokers = run.slot.statJokers;
            res.heroes = statHeroes; res.nudgeHeroes = statNudge; res.sold = statSold; statHeroes = statNudge = statSold = 0;
            foreach (var p in run.units) { res.pieces++; res.sumLevel += p.level; res.maxLevel = Mathf.Max(res.maxLevel, p.level); }
            return res;
        }

        /// The cards after a won wave: rerolls while it pays, then buys one.
        static void Shop(RunState run, Result res)
        {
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
                    if (pick.id == "slot_royal_contract") run.contractHero = StrongestHero(run);
                }
            }
        }

        /// How many heroes of every level stand on the field when each battle begins: [wave - 1][level - 1], the average of many runs.
        /// The battles are not fought: every wave counts as won, so the late waves are not only made of the lucky runs.
        public static float[][] TeamByWave(int campIndex, int runs, float skill, float focus)
        {
            const float battleTime = 40f;       // only decides the speed bonus: half of its 20 gold
            var camp = Db.Camp(campIndex); var mean = new float[camp.waves][]; float had = Focus;
            for (int w = 0; w < camp.waves; w++) mean[w] = new float[Db.MaxLevel];
            Focus = focus;
            try
            {
                for (int i = 0; i < runs; i++)
                {
                    var run = new RunState(camp, DefaultDeck ?? new List<string>(Db.StarterDeck), 1000 + i * 7919 + campIndex * 31);
                    var res = new Result();
                    while (true)
                    {
                        run.BeginWave();
                        Ready(run, skill);
                        foreach (var p in run.units) mean[run.wave - 1][p.level - 1] += 1f / runs;
                        run.WinBattle(battleTime);
                        if (run.wave >= camp.waves) break;
                        Shop(run, res);
                        run.wave++;
                    }
                }
            }
            finally { Focus = had; statHeroes = statNudge = statSold = 0; }
            return mean;
        }

        static int statHeroes, statNudge, statSold;

        /// Place in the list of favourites, 999 = not in it.
        static int Rank(CardDef c) { int k = System.Array.IndexOf(Prefer, c.id); return k < 0 ? 999 : k; }

        /// The bot's favourite card among those it can pay for and its rank (999 = none of the preferred ones); null = nothing affordable.
        static int Best(RunState run, List<CardDef> offer, out CardDef pick)
        {
            pick = null; int best = 999;
            foreach (var c in offer)
            {
                if (!run.CanBuy(c)) continue;
                int k = Rank(c);
                if (pick == null) pick = c;
                if (k < best) { best = k; pick = c; }
            }
            return best;
        }

        static void Place(RunState run, List<LineHit> hits, bool nudge = false)
        {
            int n = run.PlaceHits(hits).Count;
            statHeroes += n; if (nudge) statNudge += n;
        }

        /// An average player: nudges into a line when one is a push away, spins while the gold lasts,
        /// bombs the most common symbol at the end (skill = how often it sees such a chance), and feeds heroes to a few favourites whenever the field is full.
        static void Ready(RunState run, float skill)
        {
            int guard = 0;
            var slot = run.slot;
            if (run.Has("slot_ban_stamp")) run.stampedHero = StrongestHero(run);
            Feed(run, false);
            while (guard++ < 200)
            {
                if (slot.hasBoard && run.Rand() < skill)
                {
                    if (slot.hintValid && run.nudgeCharges > 0)
                    {
                        run.nudgeCharges--;
                        foreach (var st in slot.Nudge(slot.hintIndex)) Place(run, st.hits, true);
                        continue;
                    }
                    if (run.bombCharges > 0 && run.gold < Db.SpinCostAt(run.paidSpinsThisWave + 1))
                    {
                        run.bombCharges--;
                        foreach (var st in slot.Bomb(slot.CommonSymbol())) Place(run, st.hits, true);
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

        static int StrongestHero(RunState run)
        {
            var n = new int[5];
            foreach (var p in run.units) n[p.deckIdx] += p.level;
            int w = 0; for (int h = 1; h < 5; h++) if (n[h] > n[w]) w = h;
            return w;
        }

        /// A new account that plays camp after camp: a lost run pays its rewards, the heroes are ranked up, and it tries again.
        /// Real Meta rules; half an hour of Patrol between two runs and, once unlocked, the daily quests every 6 runs (a full energy bar).
        public class Trip { public int[] tries = new int[8]; public float[] rankIn = new float[8], rankWon = new float[8], starWon = new float[8]; public List<int>[] reached = new List<int>[8]; public bool stuck; }

        public static Trip Journey(int seed, float skill, bool upgrade = true, int maxTries = 15, bool stars = true)
        {
            Save.persist = false; Save.D = null; Save.Reset(); Meta.SummonRng = new System.Random(seed);
            var t = new Trip(); int runs = 0;
            for (int camp = 1; camp <= Db.MaxCampAvailable; camp++)
            {
                t.reached[camp] = new List<int>();
                while (Save.D.campCleared < camp)
                {
                    if (t.tries[camp] >= maxTries) { t.stuck = true; return t; }
                    if (upgrade && stars) StarUp();
                    if (upgrade) RankUp();
                    float rank = 0; foreach (var id in Save.D.deck) rank += Save.GetHero(id).level / 5f;
                    if (t.tries[camp]++ == 0) t.rankIn[camp] = rank;
                    t.rankWon[camp] = rank;
                    t.starWon[camp] = 0; foreach (var id in Save.D.deck) t.starWon[camp] += Save.GetHero(id).star / 5f;
                    var c = Db.Camp(camp);
                    var r = Play(camp, 0, 0, seed + runs * 7919 + camp * 31, Save.D.deck, skill);
                    int gold = 0; for (int w = 1; w <= r.waves; w++) gold += Db.WaveGold(c, w);
                    Meta.ReportRun(camp, r.waves, r.won, gold);
                    t.reached[camp].Add(r.waves);
                    for (int s = 1; s <= 3; s++) Meta.ClaimChest(camp, s);
                    Save.D.patrolTs = Save.Now - 1800; Meta.ClaimPatrol();
                    if (++runs % 6 == 0 && Meta.Unlocked("quests"))
                    {
                        foreach (var q in Meta.DailyQuests) Meta.Grant(q.reward, false);
                        foreach (var ch in Meta.DailyChestRewards) foreach (var x in ch) Meta.Grant(x, false);
                    }
                }
            }
            return t;
        }

        /// Every Key and Diamond goes into summons, every Shard of the team into stars.
        static void StarUp()
        {
            if (!Meta.Unlocked("heroes") || !Meta.Unlocked("summon")) return;
            if (!Save.HasFlag("unlock_summon")) { Save.SetFlag("unlock_summon"); Meta.Grant(new Reward("key_summon", 2), false); }      // the gift of the unlock popup
            while (Meta.CanSummon(1)) Meta.Summon(1);
            foreach (var id in Save.D.deck) while (Meta.EvolveBlock(Save.GetHero(id)) == null) Meta.Evolve(Save.GetHero(id));
        }

        static void RankUp()
        {
            if (!Meta.Unlocked("heroes")) return;
            while (true)
            {
                HeroSave low = null;
                foreach (var id in Save.D.deck) { var h = Save.GetHero(id); if (Meta.LevelUpBlock(h) == null && (low == null || h.level < low.level)) low = h; }
                if (low == null) return;
                Meta.LevelUp(low);
            }
        }

        public static string JourneyReport(int n, float skill, bool upgrade = true, bool stars = true)
        {
            var sb = new StringBuilder(); var l = new List<Trip>(); int stuck = 0;
            for (int i = 0; i < n; i++) { var t = Journey(100 + i * 104729, skill, upgrade, 15, stars); l.Add(t); if (t.stuck) stuck++; }
            sb.Append("journey skill " + skill + " focus " + Focus + (!upgrade ? " WITHOUT hero upgrades" : stars ? "" : " WITHOUT stars") + ": " + (n - stuck) + "/" + n + " finish camp 7\n");
            for (int c = 1; c <= Db.MaxCampAvailable; c++)
            {
                float tries = 0, rin = 0, rw = 0, st = 0; int k = 0, first = 0, worst = 0; var wv = new float[4]; var wn = new int[4]; int up = 0, pairs = 0;
                foreach (var t in l)
                {
                    if (t.tries[c] == 0) continue;
                    k++; tries += t.tries[c]; rin += t.rankIn[c]; rw += t.rankWon[c]; st += t.starWon[c]; worst = Mathf.Max(worst, t.tries[c]);
                    if (t.tries[c] == 1 && !t.stuck) first++;
                    for (int i = 0; i < t.reached[c].Count; i++) { if (i < 4) { wv[i] += t.reached[c][i]; wn[i]++; } if (i > 0) { pairs++; if (t.reached[c][i] > t.reached[c][i - 1]) up++; } }
                }
                if (k == 0) break;
                sb.AppendFormat("  camp {0}: tries {1:0.0} (max {2})  first try wins {3,3:0}%  rank in {4:0.0} -> won at {5:0.0}  stars {6:0.0}  waves by try", c, tries / k, worst, 100f * first / k, rin / k, rw / k, st / k);
                for (int i = 0; i < 4; i++) if (wn[i] > 0) sb.AppendFormat(" {0:0.0}", wv[i] / wn[i]);
                sb.AppendFormat(" /{0}  deeper than the last try {1:0}%\n", Db.Camp(c).waves, pairs > 0 ? 100f * up / pairs : 0f);
            }
            return sb.ToString();
        }

        public static string Report(int runs = 40, int[] levels = null)
        {
            levels = levels ?? Db.RecRank;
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
            float spins = 0, hitSpins = 0, heroes = 0, nh = 0, nat = 0, pity = 0, card = 0, sold = 0, bar = 0, jokers = 0, ee = 0, el = 0, rr = 0, of = 0, bo = 0; int maxMiss = 0;
            int wins = 0; float waves = 0, hearts = 0, lostWaves = 0, deaths = 0, time = 0, pieces = 0, tier = 0, suml = 0;
            var wt = new float[c.waves]; var ww = new float[c.waves]; var wh = new float[c.waves]; var wd = new float[c.waves]; var wp = new float[c.waves]; var ch = new float[c.waves]; var bh = new float[c.waves]; int ot = 0; float longest = 0; var cnt = new int[c.waves];
            for (int i = 0; i < runs; i++)
            {
                var r = Play(camp, lv, star, 1000 + i * 7919 + camp * 31, null, skill);
                if (r.won) wins++;
                spins += r.spins; hitSpins += r.hitSpins; heroes += r.heroes; nh += r.nudgeHeroes; maxMiss = Mathf.Max(maxMiss, r.maxMiss); nat += r.natural; pity += r.pity; card += r.card; bar += r.bar; jokers += r.jokers; sold += r.sold; ee += r.essEarned; el += r.essLeft; rr += r.rerolls; of += r.offers; bo += r.bought;
                waves += r.waves; hearts += r.hearts; lostWaves += r.lostWaves; deaths += r.heroDeaths; time += r.battleTime; pieces += r.pieces; tier += r.maxLevel; suml += r.sumLevel;
                ot += r.suddenDeaths; longest = Mathf.Max(longest, r.longest);
                for (int w = 0; w < c.waves; w++) if (r.waveTime[w] > 0) { ch[w] += r.creepHit[w]; bh[w] += r.bigHit[w]; wt[w] += r.waveTime[w]; ww[w] += r.waveHearts[w]; wh[w] += r.waveHurt[w]; wd[w] += r.waveDead[w]; wp[w] += r.wavePower[w]; cnt[w]++; }
            }
            var sb = new StringBuilder();
            sb.AppendFormat("camp {0} lv{1} s{2} skill {3:0.0}: win {4,3}%  waves {5:0.0}/{6}  hearts left {7:0.0} (waves lost {12:0.0})  deaths {8:0.0}  pieces {9:0.0} maxLevel {10:0.0} sumLevel {11:0.0}\n",
                camp, lv, star, skill, wins * 100 / runs, waves / runs, c.waves, hearts / runs, deaths / runs, pieces / runs, tier / runs, suml / runs, lostWaves / runs);
            float wv = Mathf.Max(1f, waves + (runs - wins));   // waves played (cleared + the lost one)
            sb.AppendFormat("    slot: spins/wave {0:0.0}  hit% {1:0}  heroes/wave {2:0.00} (nudge+bomb {3:0.00})  heroes/spin {4:0.00}  worst miss streak {5}\n",
                spins / wv, 100f * hitSpins / Mathf.Max(1f, spins), heroes / wv, nh / wv, heroes / Mathf.Max(1f, spins), maxMiss);
            sb.AppendFormat("    hits: natural {0:0}%  pity {1:0}%  card {2:0}%  joker bar {4:0}% of spins   sold/run {3:0.0}  jokers/wave {5:0.00}\n",
                100f * nat / Mathf.Max(1f, spins), 100f * pity / Mathf.Max(1f, spins), 100f * card / Mathf.Max(1f, spins), sold / runs, 100f * bar / Mathf.Max(1f, spins), jokers / wv);
            sb.AppendFormat("    essence/run: earned {0:0.0}  left {1:0.0}   rerolls {2:0.0}, bought {4:0.0} in {3:0.0} offers\n", ee / runs, el / runs, rr / runs, of / runs, bo / runs);
            void Row(string name, float[] v, float k)
            {
                sb.Append("    " + name.PadRight(22));
                for (int w = 0; w < c.waves; w++) if (cnt[w] > 0) sb.AppendFormat("{0,6:0}", v[w] / cnt[w] * k);
                sb.Append("\n");
            }
            Row("seconds per wave", wt, 1f); Row("hearts after it x10", ww, 10f); Row("hero HP lost %", wh, 100f); Row("heroes fallen %", wd, 100f); Row("creep hit % of HP", ch, 100f); Row("elite/boss hit %", bh, 100f); Row("team power", wp, 1f);
            sb.AppendFormat("    longest battle {0:0}s, battles in Sudden Death {1:0.0}%\n", longest, 100f * ot / wv);
            sb.Append("\n");
            return sb.ToString();
        }
    }
}
