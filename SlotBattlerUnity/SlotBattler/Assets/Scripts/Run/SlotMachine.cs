using System.Collections.Generic;
using UnityEngine;

namespace SB
{
    /// One paid line: the hero it summons, at which level and how many of it (cards add copies).
    public struct LineHit { public int line; public int hero; public int level; public int count; public bool clover; }     // clover: this line used up the Four-Leaf Clover

    public enum SlotForce { None, Hit, NudgeBoard, Miss }

    public enum StepKind { Spin, Respin, Patch, Nudge, Cascade, Bomb }

    /// One thing that happened to the board during a spin: the spin itself, then whatever the cards did to it.
    /// The UI plays the steps in order; the board and the hits of each step are a snapshot.
    public class SlotStep
    {
        public StepKind kind;
        public string card;                 // id of the card that caused it (null = the player)
        public int[] board;
        public bool[] changed;
        public List<LineHit> hits;
        public int nudgeCol;
        public int swapCell;                // Crooked Fang: the cell that changed places with the center
        public bool[] gone;                 // cells that were cleared before the drop (Cascade, Bomb)
        public int[] fall;                  // how many rows each symbol of the new board falls
    }

    /// Fixed results for the slot test (SlotLab): the next boards, then the next single symbols (Witch's Torch, drops).
    public class SlotScript
    {
        public readonly Queue<int[]> boards = new Queue<int[]>();
        public readonly Queue<int> symbols = new Queue<int>();
    }

    /// Slot machine rules (GDD update). Every cell shows one of the 5 deck heroes with the same chance, then turns
    /// into a Joker with a small independent chance. 3 in a line (8 lines) summons the hero.
    /// A missed spin can be rescued by the hidden pity rules, then by the player's cards.
    /// The player's own tool is the Nudge: push one column one cell down, the symbol at the bottom comes back on top.
    /// Once per wave a Bomb blows up every copy of one symbol: the rest falls down and new symbols drop in from the top.
    /// A line pays once; it pays again when another symbol moved into it, even one of the same hero.
    /// Cell index = row * 3 + reel.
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
        /// Which symbol lies in each cell: every symbol that lands on the board gets its own number and keeps it while it
        /// slides or falls, so two symbols of the same hero can be told apart.
        int[] ids = new int[9];
        int nextId;
        /// The three symbols (by number) each line has paid with: a line never pays twice with the same three.
        readonly HashSet<(int, int, int)>[] paid = new HashSet<(int, int, int)>[8];
        public bool hasBoard;
        public int missStreak;                       // paid spins missed in a row (carries across waves)
        public int spinsThisRun, hitsThisRun;
        public bool golden;                          // the spin on screen is a golden one (Golden Lever)
        public SlotForce forceNext = SlotForce.None; // tutorial scripting
        public int[] forcedBoard;                    // slot test scene: the next spin lands on exactly this board
        public SlotScript script;                    // card test only: set = these results come up and nothing is rescued by pity
        // dev stats (balance bot): spins that hit on their own, by pity, by a card
        public int statHitSpins, statNatural, statPity, statCard, statMaxMissStreak;
        /// A nudge that would make a new line on the current board (UI hint).
        public bool hintValid; public int hintIndex;

        readonly RunState run;
        System.Random Rng => run.rng;
        bool x2;                                     // the spin being resolved was doubled (X2)

        public SlotMachine(RunState run)
        {
            this.run = run;
            for (int i = 0; i < 9; i++) board[i] = i % 5;
            for (int l = 0; l < 8; l++) paid[l] = new HashSet<(int, int, int)>();
            NewBoard(board);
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

        int RollSymbol(float[] w) => script != null && script.symbols.Count > 0 ? script.symbols.Dequeue() : Rng.NextDouble() < JokerChance ? Joker : RollHero(w);

        public int[] RollBoard()
        {
            if (script != null && script.boards.Count > 0) return (int[])script.boards.Dequeue().Clone();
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

        /// The three symbols lying on a line, in any order (a column pushed around keeps the same three).
        static (int, int, int) Trio(int[] id, int line)
        {
            var L = Lines[line];
            int a = id[L[0]], b = id[L[1]], c = id[L[2]];
            int lo = Mathf.Min(a, Mathf.Min(b, c)), hi = Mathf.Max(a, Mathf.Max(b, c));
            return (lo, a + b + c - lo - hi, hi);
        }

        /// A whole new board: nine new symbols, nothing paid yet.
        void NewBoard(int[] b)
        {
            board = b;
            for (int i = 0; i < 9; i++) ids[i] = nextId++;
            for (int l = 0; l < 8; l++) paid[l].Clear();
        }

        /// A new symbol lands in a cell.
        void Put(int cell, int sym) { board[cell] = sym; ids[cell] = nextId++; }

        public static bool AnyLine(int[] b) { for (int l = 0; l < 8; l++) if (LineHero(b, l) >= 0) return true; return false; }

        /// A line on b (symbol numbers id) that pays: it is a line and it was not paid with these same three symbols already.
        bool Pays(int[] b, int[] id, int l) => LineHero(b, l) >= 0 && !paid[l].Contains(Trio(id, l));

        int NewLines(int[] b, int[] id) { int n = 0; for (int l = 0; l < 8; l++) if (Pays(b, id, l)) n++; return n; }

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
                if (LineHero(board, l) >= 0 && paid[l].Contains(Trio(ids, l))) foreach (int c in Lines[l]) marked[c] = true;
        }

        /// Pay every new line on the board. Cards add copies: Wildcard (line with a Joker), Echo Lantern (same hero as the previous hit,
        /// once per wave), Resonant Anvil (4+ cells of that hero, once per wave), Four-Leaf Clover (all lines through the clover that win together,
        /// then it is used up), Royal Contract (first line of its hero in the wave), X2 (everything doubled). A golden spin summons at level 3, Militia adds levels.
        List<LineHit> Collect()
        {
            var hits = new List<LineHit>();
            int cloverCell = run.cloverCell, level = (golden ? 3 : 1) + run.Count("slot_militia");
            for (int l = 0; l < 8; l++)
            {
                if (!Pays(board, ids, l)) continue;
                int hero = LineHero(board, l);
                var L = Lines[l];
                bool joker = board[L[0]] == Joker || board[L[1]] == Joker || board[L[2]] == Joker;
                if (hero == Joker) hero = RollHero(HeroChances());
                int count = 1;
                if (joker && run.Has("slot_wildcard")) count++;
                if (hero == run.lastHitHero && !run.lanternUsed && run.Has("slot_echo_lantern")) { count++; run.lanternUsed = true; }
                if (!run.anvilUsed && run.Has("slot_resonant_anvil"))
                {
                    int n = 0;
                    foreach (int s in board) if (s == hero) n++;
                    if (n >= 4) { count++; run.anvilUsed = true; }
                }
                bool clover = cloverCell >= 0 && (L[0] == cloverCell || L[1] == cloverCell || L[2] == cloverCell);
                if (clover) { count += 2; run.cloverCell = -1; }      // gone until the next wave, but the other lines of this board still get it
                if (hero == run.contractHero && !run.contractUsed && run.Has("slot_royal_contract")) { count += 2; run.contractUsed = true; }
                if (x2) count *= 2;
                run.lastHitHero = hero;
                hits.Add(new LineHit { line = l, hero = hero, level = level, count = count, clover = clover });
                paid[l].Add(Trio(ids, l));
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
            for (int col = 0; col < 3 && hasBoard && !hintValid; col++)
                if (NewLines(Shifted(board, col), Shifted(ids, col)) > 0) { hintValid = true; hintIndex = col; }
        }

        /// The cells after pushing a column one cell down.
        static int[] Shifted(int[] a, int col)
        {
            var n = (int[])a.Clone();
            for (int r = 0; r < 3; r++) n[r * 3 + col] = a[(r + 2) % 3 * 3 + col];
            return n;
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
            var L = Lines[3 + Rng.Next(5)];         // a row or a diagonal: a column cannot be completed by pushing itself
            int m = L[Rng.Next(3)];
            int src = (m / 3 + 2) % 3 * 3 + m % 3;  // the cell above the gap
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
            run.x2Armed = false;
            int n = run.spinsThisWave;
            golden = run.Has("slot_golden_lever") && spinsThisRun % 5 == 0;

            bool scripted = forcedBoard != null;
            var b = forcedBoard ?? RollBoard(); forcedBoard = null;
            if (!scripted && !HasJoker(b) && ((n == 1 && run.Has("slot_black_note")) || (spinsThisRun % 6 == 0 && run.Has("slot_torn_note")))) b[Rng.Next(9)] = Joker;
            bool natural = AnyLine(b), pity = false;
            if (scripted) { }
            else if (force == SlotForce.Hit) { if (!natural) BuildHit(b); }
            else if (force == SlotForce.Miss) { for (int i = 0; i < 9; i++) b[i] = -1; FillNoLine(b); }
            else if (force == SlotForce.NudgeBoard)
            {
                bool ok = false;
                for (int attempt = 0; attempt < 60 && !ok; attempt++) ok = BuildNudgeBoard(b);
                if (!ok) { for (int i = 0; i < 9; i++) b[i] = -1; FillNoLine(b); }
            }
            else if (script == null && !natural && Rng.NextDouble() < RescueChance(paidSpin, lastHope))
            {
                BuildHit(b); pity = true;
                run.rescuedThisWave = true;
            }

            NewBoard(b);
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
                if (run.Has("slot_rewind_clock")) run.spinDiscount = 25;
            }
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
                NewBoard(RollBoard());
                steps.Add(Snap(StepKind.Respin, card, All(true), Collect()));
            }
            if (n == 1 && run.Has("slot_twisted_bell")) Reroll("slot_twisted_bell");
            if (!Done() && n == 3 && run.Has("slot_greedy_tail"))
                for (int k = 0; k < 2 && !Done(); k++) Reroll("slot_greedy_tail");
            if (!Done() && n == 1 && run.Has("slot_twin_cherries"))
            {
                var ch = new bool[9];
                for (int r = 0; r < 3; r++) { ch[r * 3 + 2] = board[r * 3 + 2] != board[r * 3]; Put(r * 3 + 2, board[r * 3]); }
                steps.Add(Snap(StepKind.Patch, "slot_twin_cherries", ch, Collect()));
            }
            if (!Done() && !run.copycapUsed && run.Has("slot_copycap"))
                for (int r = 0; r < 3; r++)
                {
                    int a = board[r * 3], c = board[r * 3 + 2];
                    if (a != c && a != Joker && c != Joker) continue;
                    var ch = new bool[9]; ch[r * 3 + 1] = true;
                    Put(r * 3 + 1, a != Joker ? a : c); run.copycapUsed = true;
                    steps.Add(Snap(StepKind.Patch, "slot_copycap", ch, Collect()));
                    break;
                }
            if (!Done() && !run.fangUsed && run.Has("slot_crooked_fang"))
            {
                int cell = FangCell();
                if (cell >= 0) steps.Add(Fang(cell));
            }
            if (Done()) return;
            FindHint();
            if (hintValid && !run.lampUsed && run.Has("slot_magic_lamp"))
            {
                run.lampUsed = true;
                var st = Push(hintIndex);
                st.card = "slot_magic_lamp";
                steps.Add(st);
            }
            // the bomb of Powder Keg does not destroy a board that the player can still nudge into a line: it waits for the next miss
            else if (!(hintValid && run.nudgeCharges > 0) && !run.kegUsed && run.Has("slot_powder_keg"))
            {
                run.kegUsed = true;
                steps.Add(Blast(CommonSymbol(), "slot_powder_keg"));
            }
        }

        /// The hero with the most copies on the board, the first one on a tie. Jokers are never blown up by themselves.
        int CommonSymbol()
        {
            var n = new int[6]; foreach (int s in board) if (s != Joker) n[s]++;
            int best = board[0]; foreach (int s in board) if (n[s] > n[best]) best = s;
            return best;
        }

        /// Cards that react to a hit: Witch's Torch spins the other cells again, Double Ledger clears every paid line and
        /// drops new symbols, again and again as long as the drop makes a line (no limit).
        void HitCards(List<SlotStep> steps, bool firstHitOfWave)
        {
            var w = HeroChances();
            if (firstHitOfWave && run.Has("slot_witch_torch"))
            {
                var ch = new bool[9]; bool any = false;
                for (int i = 0; i < 9; i++)
                {
                    if (marked[i] || board[i] == Joker) continue;
                    Put(i, RollSymbol(w)); ch[i] = true; any = true;
                }
                if (any) steps.Add(Snap(StepKind.Respin, "slot_witch_torch", ch, Collect()));
            }
            Cascade(steps);
        }

        /// Double Ledger works on the first spin of a wave that wins, whatever made its lines (a card, a Nudge, a Bomb), and on all that this
        /// spin still wins later. Grand Ledger works on every spin.
        void Cascade(List<SlotStep> steps)
        {
            if (run.spinsThisWave == 0) return;      // a Nudge on the board of the last wave
            if (run.ledgerSpin == 0) run.ledgerSpin = run.spinsThisWave;
            bool grand = run.Has("slot_grand_ledger");
            if (!grand && !(run.ledgerSpin == run.spinsThisWave && run.Has("slot_double_ledger"))) return;
            do steps.Add(Drop((bool[])marked.Clone(), StepKind.Cascade, grand ? "slot_grand_ledger" : "slot_double_ledger"));
            while (steps[steps.Count - 1].hits.Count > 0);
        }

        /// Clear some cells: what stays falls to the bottom of its column, new symbols enter from the top.
        SlotStep Drop(bool[] gone, StepKind kind, string card)
        {
            var w = HeroChances();
            var ch = new bool[9]; var fall = new int[9];
            for (int c = 0; c < 3; c++)
            {
                int dst = 2, missing = 0;
                for (int r = 2; r >= 0; r--)
                {
                    if (gone[r * 3 + c]) { missing++; continue; }
                    int to = dst * 3 + c;
                    board[to] = board[r * 3 + c]; ids[to] = ids[r * 3 + c]; fall[to] = dst - r; if (dst != r) ch[to] = true;
                    dst--;
                }
                for (; dst >= 0; dst--) { int to = dst * 3 + c; Put(to, RollSymbol(w)); fall[to] = missing; ch[to] = true; }
            }
            var st = Snap(kind, card, ch, Collect());
            st.gone = gone; st.fall = fall;
            return st;
        }

        // ------------------------------------------------------------------ nudge, bomb, swap
        /// Push a column one cell down, the bottom symbol comes back on top.
        public SlotStep Push(int col)
        {
            var ch = new bool[9];
            for (int r = 0; r < 3; r++) ch[r * 3 + col] = true;
            board = Shifted(board, col); ids = Shifted(ids, col);
            var st = Snap(StepKind.Nudge, null, ch, Collect());
            st.nudgeCol = col;
            return st;
        }

        /// The player pushes a column. The caller spends the charge first. Returns the push, then what Double Ledger makes of its lines.
        public List<SlotStep> Nudge(int col)
        {
            var steps = new List<SlotStep> { Push(col) };
            bool hit = steps[0].hits.Count > 0;
            run.NudgeDone(hit);
            if (hit) Cascade(steps);
            FindHint();
            return steps;
        }

        SlotStep Blast(int symbol, string card)
        {
            var gone = new bool[9];
            for (int i = 0; i < 9; i++) gone[i] = board[i] == symbol;
            return Drop(gone, StepKind.Bomb, card);
        }

        /// The player blows up every copy of a symbol. The caller spends the charge first. Returns the bomb, then what Double Ledger makes of its lines.
        public List<SlotStep> Bomb(int symbol)
        {
            var steps = new List<SlotStep> { Blast(symbol, null) };
            bool hit = steps[0].hits.Count > 0;
            run.BombDone(hit);
            if (hit) Cascade(steps);
            FindHint();
            return steps;
        }

        /// Crooked Fang: once per wave a cell changes places with the center.
        SlotStep Fang(int cell)
        {
            run.fangUsed = true;
            var ch = new bool[9]; ch[cell] = ch[Center] = true;
            Swap(board, cell); Swap(ids, cell);
            var st = Snap(StepKind.Patch, "slot_crooked_fang", ch, Collect());
            st.swapCell = cell;
            return st;
        }

        /// The cell whose swap with the center makes a line, -1 = none.
        int FangCell()
        {
            for (int c = 0; c < 9; c++)
            {
                if (c == Center) continue;
                var b = (int[])board.Clone(); var id = (int[])ids.Clone();
                Swap(b, c); Swap(id, c);
                if (NewLines(b, id) > 0) return c;
            }
            return -1;
        }

        static void Swap(int[] a, int cell) { int t = a[cell]; a[cell] = a[Center]; a[Center] = t; }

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
