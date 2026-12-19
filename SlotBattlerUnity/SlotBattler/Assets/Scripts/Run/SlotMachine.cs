using System.Collections.Generic;
using UnityEngine;

namespace SB
{
    public struct LineHit { public int line; public int hero; }

    public enum SlotForce { None, Hit, NudgeBoard, HoldBoard, Miss }

    /// Slot machine rules from the GDD sheet "Slot Machine Logic": the outcome is decided first
    /// (hit / near-miss / miss), then a 3x3 board is built to show exactly that outcome.
    /// Cell index = row * 3 + reel.
    public class SlotMachine
    {
        public const int Joker = 5;
        /// Payline order = payout order: Column 1-3, Row 1-3, Diagonals.
        public static readonly int[][] Lines =
        {
            new[] { 0, 3, 6 }, new[] { 1, 4, 7 }, new[] { 2, 5, 8 },
            new[] { 0, 1, 2 }, new[] { 3, 4, 5 }, new[] { 6, 7, 8 },
            new[] { 0, 4, 8 }, new[] { 2, 4, 6 },
        };

        public int[] board = new int[9];
        public bool[] marked = new bool[9];
        public int missStreak;
        public int[] drought = new int[5];
        public int spinsThisRun;
        public int holdCol = -1;
        public int forceHits;                  // Loaded Dice
        public SlotForce forceNext = SlotForce.None;   // tutorial scripting
        public bool hasBoard;
        readonly List<int> bag = new List<int>();     // remaining outcomes of the current spin bag
        public int statHitSpins, statMaxMissStreak;   // dev stats (balance bot)
        /// Set when the last spin produced a Nudge Board: the nudge that completes the line.
        public bool hintValid, hintIsRow; public int hintIndex, hintDir;

        readonly RunState run;
        System.Random Rng => run.rng;

        public SlotMachine(RunState run)
        {
            this.run = run;
            for (int i = 0; i < 9; i++) board[i] = i % 5;
        }

        // ------------------------------------------------------------------ weights
        int Chain(int[,] counts, int h)
        {
            int chain = 0;
            for (int t = 1; t < Db.MaxTier; t++) { if (counts[h, t] % 2 == 1) chain++; else break; }
            return chain;
        }

        int[,] CountTable()
        {
            var c = new int[5, Db.MaxTier + 2];
            foreach (var p in run.AllPieces()) c[p.deckIdx, p.tier]++;
            return c;
        }

        static void AddCopy(int[,] counts, int h)
        {
            for (int t = 1; t <= Db.MaxTier; t++)
            {
                if (t < Db.MaxTier && counts[h, t] % 2 == 1) { counts[h, t]--; continue; }
                counts[h, t]++; break;
            }
        }

        float Weight(int[,] counts, int h)
        {
            float pair = Mathf.Min(Db.PairBonusMax, 1f + Db.PairBonusStep * Chain(counts, h));
            int d = drought[h];
            float dr = d < Db.DroughtStart ? 1f : Mathf.Min(Db.DroughtMax, 1f + Db.DroughtStep * (d - Db.DroughtStart + 1));
            return Db.HeroSymbolWeight * pair * dr;
        }

        int PickHero(int[,] counts, bool allowForce)
        {
            if (allowForce)
            {
                int best = -1, bd = Db.DroughtForce - 1;
                for (int h = 0; h < 5; h++) if (drought[h] > bd) { bd = drought[h]; best = h; }
                if (best >= 0) return best;
            }
            float total = 0; var w = new float[5];
            for (int h = 0; h < 5; h++) { w[h] = Weight(counts, h); total += w[h]; }
            float r = (float)Rng.NextDouble() * total;
            for (int h = 0; h < 5; h++) { r -= w[h]; if (r <= 0) return h; }
            return 4;
        }

        // ------------------------------------------------------------------ evaluation
        /// Hero of a line on board b, -1 = no line, Joker = three jokers.
        public static int LineHero(int[] b, int line)
        {
            int hero = -1;
            foreach (int c in Lines[line])
            {
                int s = b[c];
                if (s < 0) return -1;
                if (s == Joker) continue;
                if (hero == -1) hero = s; else if (hero != s) return -1;
            }
            return hero == -1 ? Joker : hero;
        }

        static bool AnyLine(int[] b) { for (int l = 0; l < 8; l++) if (LineHero(b, l) >= 0) return true; return false; }
        static int CountLines(int[] b) { int n = 0; for (int l = 0; l < 8; l++) if (LineHero(b, l) >= 0) n++; return n; }

        static bool WouldLine(int[] b, int cell, int sym)
        {
            int old = b[cell]; b[cell] = sym; bool any = false;
            for (int l = 0; l < 8 && !any; l++)
            {
                var L = Lines[l];
                if (L[0] != cell && L[1] != cell && L[2] != cell) continue;
                if (LineHero(b, l) >= 0) any = true;
            }
            b[cell] = old;
            return any;
        }

        /// Pay every line that has at least one unmarked symbol; marks them. Updates pity counters.
        List<LineHit> Collect()
        {
            var hits = new List<LineHit>();
            var counts = CountTable();
            var newly = new bool[9];
            for (int l = 0; l < 8; l++)
            {
                int hero = LineHero(board, l);
                if (hero < 0) continue;
                var L = Lines[l];
                if (marked[L[0]] && marked[L[1]] && marked[L[2]]) continue;
                if (hero == Joker) hero = PickHero(counts, false);
                AddCopy(counts, hero);
                hits.Add(new LineHit { line = l, hero = hero });
                newly[L[0]] = newly[L[1]] = newly[L[2]] = true;
            }
            for (int i = 0; i < 9; i++) if (newly[i]) marked[i] = true;
            if (hits.Count > 0)
            {
                missStreak = 0;
                var came = new bool[5];
                foreach (var h in hits) came[h.hero] = true;
                for (int h = 0; h < 5; h++) drought[h] = came[h] ? 0 : drought[h] + 1;
            }
            return hits;
        }

        // ------------------------------------------------------------------ spin
        public bool CanHold(int col)
        {
            if (run.holdsUsed >= Db.HoldPerWave || !hasBoard) return false;
            return LineHero(board, col) < 0;   // a column that already forms a vertical line cannot be held
        }

        /// Spin: decides the outcome, builds the board and returns the paid lines (empty = miss).
        public List<LineHit> Spin()
        {
            spinsThisRun++;
            hintValid = false;
            bool hit; int lineCount = 1;
            SlotForce force = forceNext; forceNext = SlotForce.None;
            if (force == SlotForce.Hit) hit = true;
            else if (force == SlotForce.NudgeBoard || force == SlotForce.HoldBoard || force == SlotForce.Miss) hit = false;
            else if (spinsThisRun == 1) { hit = true; lineCount = 2; }      // first spin of the run: at least 2 heroes
            else if (spinsThisRun == 2) hit = true;                           // onboarding: 2 first spins always hit
            else if (forceHits > 0) { hit = true; forceHits--; }
            else
            {
                int o = DrawOutcome();
                hit = o > 0;
                if (o >= 2) lineCount = Rng.NextDouble() < Db.TripleLineRate ? 3 : 2;
                else if (o == -1) force = SlotForce.NudgeBoard;
                else if (o == -2) force = SlotForce.HoldBoard;
                else if (o == -3) force = SlotForce.Miss;
            }

            int hold = holdCol;
            int[] result = null;
            for (int attempt = 0; attempt < 80 && result == null; attempt++)
            {
                var b = new int[9];
                for (int i = 0; i < 9; i++) b[i] = -1;
                if (hold >= 0) for (int r = 0; r < 3; r++) b[r * 3 + hold] = board[r * 3 + hold];
                if (hit)
                {
                    int want = Mathf.Max(1, lineCount - attempt / 20);
                    int built = BuildHit(b, want, hold, force == SlotForce.Hit);
                    if (built == 0) continue;
                    Fill(b);
                    int got = CountLines(b);
                    bool firstSpin = spinsThisRun == 1 && attempt < 60;
                    if (got == built && (!firstSpin || got >= 2)) result = b;
                    else if (attempt >= 60 && got >= 1) result = b;
                }
                else
                {
                    if (!BuildMiss(b, hold, force, attempt)) continue;
                    Fill(b);
                    if (!AnyLine(b)) result = b;
                }
            }
            if (result == null) result = Fallback(hit, hold);

            board = result;
            for (int i = 0; i < 9; i++) marked[i] = false;
            hasBoard = true;
            if (hold >= 0) { run.holdsUsed++; holdCol = -1; }
            if (run.freeSpins > 0) run.freeSpins--; else run.gems -= Db.SpinCost;
            run.totalSpins++;
            var hits = Collect();
            if (hits.Count == 0) { missStreak++; if (missStreak > statMaxMissStreak) statMaxMissStreak = missStreak; }
            else statHitSpins++;
            return hits;
        }

        /// Next outcome from the shuffled bag; refills when empty. Pity: after PityMissCount misses
        /// a hit is pulled forward from the bag (or granted if the bag has none left).
        int DrawOutcome()
        {
            if (bag.Count == 0)
            {
                bag.AddRange(Db.SpinBag);
                for (int i = bag.Count - 1; i > 0; i--) { int j = Rng.Next(i + 1); int t = bag[i]; bag[i] = bag[j]; bag[j] = t; }
            }
            int k = 0;
            if (missStreak >= Db.PityMissCount && bag[0] <= 0)
            {
                k = bag.FindIndex(o => o > 0);
                if (k < 0) return 1;
            }
            int r = bag[k]; bag.RemoveAt(k);
            return r;
        }

        int BuildHit(int[] b, int lineCount, int hold, bool forceThroughHold)
        {
            var counts = CountTable();
            var chosen = new List<int>();
            var heroOf = new Dictionary<int, int>();
            int firstHero = -1;
            for (int n = 0; n < lineCount; n++)
            {
                // candidate lines not chosen yet; with a held column prefer lines through it
                var cand = new List<int>();
                for (int l = 0; l < 8; l++) if (!chosen.Contains(l)) cand.Add(l);
                if (hold >= 0) cand.Remove(hold);
                if (hold >= 0 && n == 0 && (forceThroughHold || Rng.NextDouble() < 0.7))
                    cand.RemoveAll(l => l < 3);   // rows + diagonals only: they all cross the held column
                if (cand.Count == 0) break;
                int line = cand[Rng.Next(cand.Count)];
                var L = Lines[line];
                // hero forced by cells already placed (shared cells / held column)
                int forced = -1; bool conflict = false;
                foreach (int c in L)
                {
                    int s = b[c];
                    if (s < 0 || s == Joker) continue;
                    if (forced == -1) forced = s; else if (forced != s) conflict = true;
                }
                if (conflict) { if (n == 0) return 0; continue; }
                int hero;
                if (forced >= 0) hero = forced;
                else if (n == 0) hero = PickHero(counts, true);
                else hero = Rng.NextDouble() < Db.LineSameHeroRate ? firstHero : PickHero(counts, false);
                if (n == 0) firstHero = hero;
                foreach (int c in L) if (b[c] < 0) b[c] = hero;
                AddCopy(counts, hero);
                chosen.Add(line); heroOf[line] = hero;
            }
            return chosen.Count;
        }

        bool BuildMiss(int[] b, int hold, SlotForce force, int attempt)
        {
            int kind = 2;   // 0 nudge board, 1 hold board, 2 plain
            if (force == SlotForce.NudgeBoard) kind = 0;
            else if (force == SlotForce.HoldBoard) kind = 1;
            else if (force == SlotForce.Miss) kind = 2;
            if (hold >= 0 && attempt > 30) kind = 2;      // cannot arrange around the held column -> plain miss
            if (kind == 2) return true;
            var counts = CountTable();
            int hero = PickHero(counts, false);
            if (kind == 0)
            {
                int line = Rng.Next(8);
                var L = Lines[line];
                int m = L[Rng.Next(3)];
                int mr = m / 3, mc = m % 3;
                // where the third symbol waits: one nudge away from the missing cell
                bool viaColumn = line >= 3 && line <= 5 ? true : line < 3 ? false : Rng.Next(2) == 0;
                int dir = Rng.Next(2) == 0 ? 1 : -1;
                int src = viaColumn ? ((mr - dir + 3) % 3) * 3 + mc : mr * 3 + (mc - dir + 3) % 3;
                foreach (int c in L)
                {
                    if (c == m) continue;
                    if (b[c] >= 0 && b[c] != hero) return false;
                    b[c] = hero;
                }
                if (b[src] >= 0 && b[src] != hero) return false;
                if (b[m] == hero || b[m] == Joker) return false;
                b[src] = hero;
                hintValid = true; hintIsRow = !viaColumn; hintIndex = viaColumn ? mc : mr; hintDir = dir;
                return true;
            }
            else
            {
                int[] opts = { 3, 4, 5, 6, 7 };       // rows and diagonals
                var L = Lines[opts[Rng.Next(opts.Length)]];
                int skip = Rng.Next(3);
                for (int i = 0; i < 3; i++)
                {
                    if (i == skip) continue;
                    if (b[L[i]] >= 0 && b[L[i]] != hero) return false;
                    b[L[i]] = hero;
                }
                if (b[L[skip]] == hero || b[L[skip]] == Joker) return false;
                return true;
            }
        }

        /// Fill empty cells one by one with heroes that do not complete a line, then roll Jokers.
        void Fill(int[] b)
        {
            var filled = new List<int>();
            var cand = new List<int>();
            for (int i = 0; i < 9; i++)
            {
                if (b[i] >= 0) continue;
                cand.Clear();
                for (int h = 0; h < 5; h++) if (!WouldLine(b, i, h)) cand.Add(h);
                b[i] = cand.Count > 0 ? cand[Rng.Next(cand.Count)] : Rng.Next(5);
                filled.Add(i);
            }
            float pJoker = Db.JokerWeight / (Db.HeroSymbolWeight * 5 + Db.JokerWeight);
            foreach (int i in filled)
                if (Rng.NextDouble() < pJoker && !WouldLine(b, i, Joker)) b[i] = Joker;
        }

        int[] Fallback(bool hit, int hold)
        {
            var b = new int[9];
            for (int tries = 0; tries < 500; tries++)
            {
                for (int i = 0; i < 9; i++) b[i] = (hold >= 0 && i % 3 == hold) ? board[i] : Rng.Next(5);
                if (hit)
                {
                    int row = Rng.Next(3);
                    int hero = hold >= 0 && board[row * 3 + hold] != Joker ? board[row * 3 + hold] : Rng.Next(5);
                    for (int c = 0; c < 3; c++) if (c != hold) b[row * 3 + c] = hero;
                    if (AnyLine(b)) return b;
                }
                else if (!AnyLine(b)) return b;
            }
            return b;
        }

        // ------------------------------------------------------------------ nudge
        /// Shift a row (dir +1 = right) or a column (dir +1 = down) by one cell, symbols wrap around.
        /// Returns the newly paid lines. The caller pays the gem cost first.
        public List<LineHit> Nudge(bool isRow, int index, int dir)
        {
            var nb = new int[9]; var nm = new bool[9];
            for (int i = 0; i < 9; i++) { nb[i] = board[i]; nm[i] = marked[i]; }
            for (int k = 0; k < 3; k++)
            {
                int to = isRow ? index * 3 + k : k * 3 + index;
                int fk = (k - dir + 3) % 3;
                int from = isRow ? index * 3 + fk : fk * 3 + index;
                nb[to] = board[from]; nm[to] = marked[from];
            }
            board = nb; marked = nm;
            hintValid = false;
            run.nudgesUsed++;
            return Collect();
        }

        /// True if column 0 and 1 already show two matching symbols on a row/diagonal (used to delay the last reel).
        public static bool Anticipation(int[] b)
        {
            int[][] pairs = { new[] { 0, 1 }, new[] { 3, 4 }, new[] { 6, 7 }, new[] { 0, 4 }, new[] { 6, 4 } };
            foreach (var p in pairs)
            {
                int a = b[p[0]], c = b[p[1]];
                if (a == c || a == Joker || c == Joker) return true;
            }
            return false;
        }
    }
}
