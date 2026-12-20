using System.Collections.Generic;
using UnityEngine;

namespace SB
{
    /// One paid line: the hero it summons, at which tier and how many of it (cards add copies).
    public struct LineHit { public int line; public int hero; public int tier; public int count; }

    public enum SlotForce { None, Hit, NudgeBoard, Miss }

    public enum StepKind { Spin, Respin, Patch, Nudge, Cascade }

    /// One thing that happened to the board during a spin: the spin itself, then whatever the cards did to it.
    /// The UI plays the steps in order; the board and the hits of each step are a snapshot.
    public class SlotStep
    {
        public StepKind kind;
        public string card;                 // id of the card that caused it (null = the player)
        public int[] board;
        public bool[] changed;
        public List<LineHit> hits;
        public bool nudgeRow; public int nudgeIndex, nudgeDir;
    }

    /// Slot machine rules (GDD update). Every cell shows one of the 5 deck heroes with the same chance, then turns
    /// into a Joker with a small independent chance. 3 in a line (8 lines) summons the hero.
    /// A missed spin can be rescued by the hidden pity rules, then by the player's cards.
    /// The player's own tool is the Nudge: shift one row or column by one cell, the symbols wrap around.
    /// A line pays once; it pays again only after one of its cells changed. Cell index = row * 3 + reel.
    public class SlotMachine
    {
        public const int Joker = 5;
        public static bool IsHero(int s) => s >= 0 && s < 5;

        /// Payline order = payout order: Column 1-3, Row 1-3, Diagonals.
        public static readonly int[][] Lines =
        {
            new[] { 0, 3, 6 }, new[] { 1, 4, 7 }, new[] { 2, 5, 8 },
            new[] { 0, 1, 2 }, new[] { 3, 4, 5 }, new[] { 6, 7, 8 },
            new[] { 0, 4, 8 }, new[] { 2, 4, 6 },
        };
        public const int Center = 4;

        public int[] board = new int[9];
        public bool[] marked = new bool[9];          // cells of lines already paid (drawn dimmed)
        /// Every symbol set each line has paid with on this board: a line never pays twice with the same symbols.
        readonly HashSet<int>[] paid = new HashSet<int>[8];
        public bool hasBoard;
        public int missStreak;                       // paid spins missed in a row (carries across waves)
        public int spinsThisRun, hitsThisRun;
        public bool golden;                          // the spin on screen is a golden one (Golden Lever)
        public SlotForce forceNext = SlotForce.None; // tutorial scripting
        // dev stats (balance bot): spins that hit on their own, by pity, by a card
        public int statHitSpins, statNatural, statPity, statCard, statMaxMissStreak;
        /// A nudge that would make a new line on the current board (UI hint).
        public bool hintValid, hintIsRow; public int hintIndex, hintDir;

        readonly RunState run;
        System.Random Rng => run.rng;
        bool x2;                                     // the spin being resolved was doubled (X2)

        public SlotMachine(RunState run)
        {
            this.run = run;
            for (int i = 0; i < 9; i++) board[i] = i % 5;
            for (int l = 0; l < 8; l++) paid[l] = new HashSet<int>();
        }

        // ------------------------------------------------------------------ rolling
        public float JokerChance => Db.JokerChance + (run.Has("slot_joker_seed") ? 0.015f : 0f) + (run.Has("slot_wildcard") ? 0.02f : 0f);

        /// Chance of each hero on a non-Joker cell: equal shares, a banned hero gets none (the others share its part),
        /// Old Crown gives its hero 5 percentage points taken evenly from the others.
        public float[] HeroChances()
        {
            var w = new float[5]; int n = 0;
            for (int h = 0; h < 5; h++) if (h != run.bannedHero) n++;
            for (int h = 0; h < 5; h++) w[h] = h == run.bannedHero ? 0f : 1f / n;
            int f = run.favoredHero;
            if (f >= 0 && f != run.bannedHero && n > 1 && run.Has("slot_old_crown"))
                for (int h = 0; h < 5; h++) if (w[h] > 0) w[h] += h == f ? 0.05f : -0.05f / (n - 1);
            return w;
        }

        int RollHero(float[] w)
        {
            float r = (float)Rng.NextDouble();
            for (int h = 0; h < 5; h++) { r -= w[h]; if (r < 0 && w[h] > 0) return h; }
            for (int h = 4; h >= 0; h--) if (w[h] > 0) return h;
            return 0;
        }

        int RollSymbol(float[] w) => Rng.NextDouble() < JokerChance ? Joker : RollHero(w);

        int[] RollBoard()
        {
            var w = HeroChances();
            var b = new int[9];
            for (int i = 0; i < 9; i++) b[i] = RollSymbol(w);
            return b;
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

        static int Sig(int[] b, int line) { var L = Lines[line]; return (b[L[0]] * 7 + b[L[1]]) * 7 + b[L[2]]; }

        public static bool AnyLine(int[] b) { for (int l = 0; l < 8; l++) if (LineHero(b, l) >= 0) return true; return false; }

        /// A line on b that pays: it is a line and it was not paid with these exact symbols already.
        bool Pays(int[] b, int l) => LineHero(b, l) >= 0 && !paid[l].Contains(Sig(b, l));

        int NewLines(int[] b) { int n = 0; for (int l = 0; l < 8; l++) if (Pays(b, l)) n++; return n; }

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

        void RefreshMarks()
        {
            for (int i = 0; i < 9; i++) marked[i] = false;
            for (int l = 0; l < 8; l++)
                if (LineHero(board, l) >= 0 && paid[l].Contains(Sig(board, l))) foreach (int c in Lines[l]) marked[c] = true;
        }

        /// Pay every new line on the board. Cards add copies: Wildcard (line with a Joker), Echo Lantern (same hero
        /// as the previous hit), Resonant Anvil (4+ cells of that hero), Four-Leaf Clover (line through the clover),
        /// X2 (everything doubled). A golden spin summons one tier higher.
        List<LineHit> Collect()
        {
            var hits = new List<LineHit>();
            for (int l = 0; l < 8; l++)
            {
                if (!Pays(board, l)) continue;
                int hero = LineHero(board, l);
                var L = Lines[l];
                bool joker = board[L[0]] == Joker || board[L[1]] == Joker || board[L[2]] == Joker;
                if (hero == Joker) hero = RollHero(HeroChances());
                int count = 1;
                if (joker && run.Has("slot_wildcard")) count++;
                if (hero == run.lastHitHero && run.Has("slot_echo_lantern")) count++;
                if (run.Has("slot_resonant_anvil"))
                {
                    int n = 0;
                    foreach (int s in board) if (s == hero) n++;
                    if (n >= 4) count++;
                }
                if (run.cloverCell >= 0 && (L[0] == run.cloverCell || L[1] == run.cloverCell || L[2] == run.cloverCell)) count += 2;
                if (x2) count *= 2;
                run.lastHitHero = hero;
                hits.Add(new LineHit { line = l, hero = hero, tier = golden ? 2 : 1, count = count });
                paid[l].Add(Sig(board, l));
            }
            RefreshMarks();
            return hits;
        }

        SlotStep Snap(StepKind kind, string card, bool[] changed, List<LineHit> hits) =>
            new SlotStep { kind = kind, card = card, board = (int[])board.Clone(), changed = changed, hits = hits };

        static bool[] All(bool v) { var a = new bool[9]; for (int i = 0; i < 9; i++) a[i] = v; return a; }

        /// After every change: is there one nudge that makes a new line?
        void FindHint()
        {
            hintValid = false;
            if (!hasBoard) return;
            var b = new int[9];
            for (int isRow = 0; isRow < 2; isRow++)
                for (int idx = 0; idx < 3; idx++)
                    for (int dir = -1; dir <= 1; dir += 2)
                    {
                        ShiftInto(b, isRow == 1, idx, dir);
                        if (NewLines(b) > 0) { hintValid = true; hintIsRow = isRow == 1; hintIndex = idx; hintDir = dir; return; }
                    }
        }

        void ShiftInto(int[] nb, bool isRow, int index, int dir)
        {
            for (int i = 0; i < 9; i++) nb[i] = board[i];
            for (int k = 0; k < 3; k++)
            {
                int to = isRow ? index * 3 + k : k * 3 + index;
                int fk = (k - dir + 3) % 3;
                nb[to] = board[isRow ? index * 3 + fk : fk * 3 + index];
            }
        }

        // ------------------------------------------------------------------ pity
        /// Chance that a missed spin is turned into a hit (final hit chance = p + (1 - p) r). The highest rule wins.
        ///  - the first two spins of the run missed: the third one hits
        ///  - wave 2 with at most 1 hero: the 3rd / 4th / 5th spin of the wave is rescued 25 / 60 / 100%
        ///  - wave 3 with at most 2 heroes, once in the wave: the 4th / 5th / 6th spin 20 / 55 / 100%
        ///  - from wave 4: the 4th .. 8th paid miss in a row (across waves) 15 / 30 / 50 / 75 / 100%
        ///  - no hit yet this wave, from the 3rd paid spin: 70% in waves 2-5, 45% in wave 6, 20% in wave 7
        ///  - from wave 4, after three blank waves in a row: the last spin the player can afford hits
        float RescueChance(bool paidSpin, bool lastHope)
        {
            if (lastHope) return 1f;
            float r = 0f;
            int w = run.wave, n = run.spinsThisWave, pn = run.paidSpinsThisWave;
            if (spinsThisRun == 3 && hitsThisRun == 0) r = 1f;
            if (w == 2 && run.units.Count <= 1) r = Mathf.Max(r, n == 3 ? 0.25f : n == 4 ? 0.60f : n >= 5 ? 1f : 0f);
            if (w == 3 && run.units.Count <= 2 && !run.rescuedThisWave) r = Mathf.Max(r, n == 4 ? 0.20f : n == 5 ? 0.55f : n >= 6 ? 1f : 0f);
            if (!paidSpin) return r;
            if (w >= 4)
            {
                int k = missStreak + 1;     // this would be the k-th paid miss in a row
                r = Mathf.Max(r, k == 4 ? 0.15f : k == 5 ? 0.30f : k == 6 ? 0.50f : k == 7 ? 0.75f : k >= 8 ? 1f : 0f);
                if (run.blankWaves >= 3 && run.freeSpins == 0 && run.gold < Db.SpinCostAt(pn)) r = 1f;
            }
            if (run.hitsThisWave == 0 && pn >= 3) r = Mathf.Max(r, w >= 2 && w <= 5 ? 0.70f : w == 6 ? 0.45f : w == 7 ? 0.20f : 0f);
            return r;
        }

        /// Write one line of a hero onto b.
        void BuildHit(int[] b)
        {
            int hero = RollHero(HeroChances());
            foreach (int c in Lines[Rng.Next(8)]) b[c] = hero;
        }

        /// Tutorial board: two of a hero on a line, the third one nudge away.
        bool BuildNudgeBoard(int[] b)
        {
            for (int i = 0; i < 9; i++) b[i] = -1;
            int hero = RollHero(HeroChances());
            int line = Rng.Next(8);
            var L = Lines[line];
            int m = L[Rng.Next(3)];
            int mr = m / 3, mc = m % 3;
            bool viaColumn = line >= 3 && line <= 5 ? true : line < 3 ? false : Rng.Next(2) == 0;
            int dir = Rng.Next(2) == 0 ? 1 : -1;
            int src = viaColumn ? ((mr - dir + 3) % 3) * 3 + mc : mr * 3 + (mc - dir + 3) % 3;
            foreach (int c in L) if (c != m) b[c] = hero;
            if (b[src] >= 0) return false;
            b[src] = hero;
            FillNoLine(b);
            return !AnyLine(b);
        }

        void FillNoLine(int[] b)
        {
            var w = HeroChances();
            for (int i = 0; i < 9; i++)
            {
                if (b[i] >= 0) continue;
                int s = -1;
                for (int t = 0; t < 12 && s < 0; t++) { int r = RollHero(w); if (!WouldLine(b, i, r)) s = r; }
                if (s < 0) for (int h = 0; h < 5 && s < 0; h++) if (!WouldLine(b, i, h)) s = h;
                b[i] = s < 0 ? i % 5 : s;
            }
        }

        static bool HasJoker(int[] b) { foreach (int s in b) if (s == Joker) return true; return false; }

        // ------------------------------------------------------------------ spin
        /// Spin all reels. Returns what happened, step by step: the spin, then the cards that reacted to it.
        public List<SlotStep> Spin()
        {
            var steps = new List<SlotStep>();
            spinsThisRun++;
            SlotForce force = forceNext; forceNext = SlotForce.None;
            bool lastHope = run.LastHope;
            x2 = run.x2Armed;
            bool paidSpin = run.PaySpin();
            run.x2Armed = false; run.fangReady = false;
            int n = run.spinsThisWave;
            golden = run.Has("slot_golden_lever") && spinsThisRun % 5 == 0;

            var b = RollBoard();
            if (!HasJoker(b) && ((n == 1 && run.Has("slot_black_note")) || (spinsThisRun % 6 == 0 && run.Has("slot_torn_note")))) b[Rng.Next(9)] = Joker;
            bool natural = AnyLine(b), pity = false;
            if (force == SlotForce.Hit) { if (!natural) BuildHit(b); }
            else if (force == SlotForce.Miss) { for (int i = 0; i < 9; i++) b[i] = -1; FillNoLine(b); }
            else if (force == SlotForce.NudgeBoard)
            {
                bool ok = false;
                for (int attempt = 0; attempt < 60 && !ok; attempt++) ok = BuildNudgeBoard(b);
                if (!ok) { for (int i = 0; i < 9; i++) b[i] = -1; FillNoLine(b); }
            }
            else if (!natural && Rng.NextDouble() < RescueChance(paidSpin, lastHope))
            {
                BuildHit(b); pity = true;
                run.rescuedThisWave = true;
            }

            board = b;
            for (int l = 0; l < 8; l++) paid[l].Clear();
            hasBoard = true;
            bool firstHitOfWave = run.hitsThisWave == 0;
            var hits = Collect();
            steps.Add(Snap(StepKind.Spin, null, All(true), hits));
            bool hit = hits.Count > 0, card = false;
            if (!hit) { MissCards(steps, n); hit = card = steps[steps.Count - 1].hits.Count > 0; }
            if (hit) HitCards(steps, firstHitOfWave);

            // bookkeeping
            if (hit)
            {
                statHitSpins++; hitsThisRun++; run.hitsThisWave++;
                if (card) statCard++; else if (pity) statPity++; else statNatural++;
                if (paidSpin) missStreak = 0;
                if (run.Has("slot_chalice")) run.chalice = Mathf.Min(300, run.chalice + 100);
                if (firstHitOfWave && run.Has("slot_gold_tooth")) run.freeSpins++;
            }
            else
            {
                if (paidSpin) { missStreak++; if (missStreak > statMaxMissStreak) statMaxMissStreak = missStreak; }
                run.chalice = 0;
                if (run.Has("slot_rewind_clock")) run.spinDiscount = 25;
                if (run.Has("slot_echo_mirror"))
                {
                    var cnt = new int[6];
                    foreach (int s in board) cnt[s]++;
                    for (int h = 0; h < 5; h++) if (cnt[h] >= 4) { run.essence++; break; }
                }
                run.fangReady = run.Has("slot_crooked_fang");
            }
            if (run.batteryPending) { run.batteryPending = false; run.nudgeCharges++; }
            x2 = false;
            FindHint();
            return steps;
        }

        /// Cards that react to a miss, in a fixed order; the first one that makes a line ends the chain.
        void MissCards(List<SlotStep> steps, int n)
        {
            bool Done() => steps[steps.Count - 1].hits.Count > 0;
            void Reroll(string card)
            {
                board = RollBoard();
                for (int l = 0; l < 8; l++) paid[l].Clear();
                steps.Add(Snap(StepKind.Respin, card, All(true), Collect()));
            }
            if (n == 1 && run.Has("slot_twisted_bell")) Reroll("slot_twisted_bell");
            if (!Done() && n == 3 && run.Has("slot_greedy_tail"))
                for (int k = 0; k < 2 && !Done(); k++) Reroll("slot_greedy_tail");
            if (!Done() && n == 1 && run.Has("slot_twin_cherries"))
            {
                var ch = new bool[9];
                for (int r = 0; r < 3; r++) { ch[r * 3 + 2] = board[r * 3 + 2] != board[r * 3]; board[r * 3 + 2] = board[r * 3]; }
                steps.Add(Snap(StepKind.Patch, "slot_twin_cherries", ch, Collect()));
            }
            if (!Done() && run.Has("slot_copycap"))
                for (int r = 0; r < 3; r++)
                {
                    int a = board[r * 3], c = board[r * 3 + 2];
                    if (a != c && a != Joker && c != Joker) continue;
                    var ch = new bool[9]; ch[r * 3 + 1] = true;
                    board[r * 3 + 1] = a != Joker ? a : c;
                    steps.Add(Snap(StepKind.Patch, "slot_copycap", ch, Collect()));
                    break;
                }
            if (!Done() && run.Has("slot_magic_lamp") && !run.lampUsed)
            {
                FindHint();
                if (hintValid)
                {
                    run.lampUsed = true;
                    var st = Shift(hintIsRow, hintIndex, hintDir);
                    st.card = "slot_magic_lamp";
                    steps.Add(st);
                }
            }
        }

        /// Cards that react to a hit: Witch's Torch spins the other cells again, Double Ledger drops new symbols into the
        /// paid cells.
        void HitCards(List<SlotStep> steps, bool firstHitOfWave)
        {
            var w = HeroChances();
            if (firstHitOfWave && run.Has("slot_witch_torch"))
            {
                var ch = new bool[9]; bool any = false;
                for (int i = 0; i < 9; i++)
                {
                    if (marked[i] || board[i] == Joker) continue;
                    board[i] = RollSymbol(w); ch[i] = true; any = true;
                }
                if (any) steps.Add(Snap(StepKind.Respin, "slot_witch_torch", ch, Collect()));
            }
            if (run.Has("slot_double_ledger"))
            {
                var ch = new bool[9];
                var gone = (bool[])marked.Clone();
                for (int c = 0; c < 3; c++)
                {
                    // the cells that stay fall to the bottom of their column, new symbols enter from the top
                    var keep = new List<int>();
                    for (int r = 2; r >= 0; r--) if (!gone[r * 3 + c]) keep.Add(board[r * 3 + c]);
                    if (keep.Count == 3) continue;
                    for (int r = 2, k = 0; r >= 0; r--, k++)
                    {
                        int cell = r * 3 + c;
                        int s = k < keep.Count ? keep[k] : RollSymbol(w);
                        if (k >= keep.Count || s != board[cell] || gone[cell]) ch[cell] = true;
                        board[cell] = s;
                    }
                }
                steps.Add(Snap(StepKind.Cascade, "slot_double_ledger", ch, Collect()));
            }
        }

        // ------------------------------------------------------------------ nudge
        SlotStep Shift(bool isRow, int index, int dir)
        {
            var nb = new int[9]; var ch = new bool[9];
            ShiftInto(nb, isRow, index, dir);
            for (int k = 0; k < 3; k++) ch[isRow ? index * 3 + k : k * 3 + index] = true;
            board = nb;
            var st = Snap(StepKind.Nudge, null, ch, Collect());
            st.nudgeRow = isRow; st.nudgeIndex = index; st.nudgeDir = dir;
            return st;
        }

        /// Shift a row (dir +1 = right) or a column (dir -1 = up, +1 = down) by one cell, the symbols wrap around.
        /// The caller spends the nudge charge first.
        public SlotStep Nudge(bool isRow, int index, int dir)
        {
            var st = Shift(isRow, index, dir);
            run.fangReady = false;
            run.NudgeDone(st.hits.Count > 0);
            FindHint();
            return st;
        }

        /// Crooked Fang: after a miss, swap one cell with the center.
        public SlotStep Fang(int cell)
        {
            run.fangReady = false;
            var ch = new bool[9]; ch[cell] = ch[Center] = true;
            int t = board[cell]; board[cell] = board[Center]; board[Center] = t;
            var st = Snap(StepKind.Patch, "slot_crooked_fang", ch, Collect());
            if (st.hits.Count > 0) run.hitsThisWave++;
            FindHint();
            return st;
        }

        /// The cell whose swap with the center makes a line (Crooked Fang hint), -1 = none.
        public int FangHint()
        {
            var b = (int[])board.Clone();
            for (int c = 0; c < 9; c++)
            {
                if (c == Center) continue;
                int t = b[c]; b[c] = b[Center]; b[Center] = t;
                bool ok = NewLines(b) > 0;
                b[Center] = b[c]; b[c] = t;
                if (ok) return c;
            }
            return -1;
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
