using System.Collections.Generic;
using UnityEngine;

namespace SB
{
    /// One paid line: the hero it summons, at which level and how many of it (cards add copies).
    public struct LineHit { public int line; public int hero; public int level; public int count; public bool clover, golden; }     // clover: this line used up the Four-Leaf Clover. golden: the 5th line of Golden Lever

    public enum SlotForce { None, Hit, NudgeBoard, Miss }

    public enum StepKind { Spin, Respin, Patch, Nudge, Cascade, Bomb, Joker }     // Joker: the bar is full, he jumps into the centre cell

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
        public List<int> masks;             // cells where a new Joker mask landed
        public int extra;                   // masks that cards put straight into the bar (Wildcard, Torn Note)
        public bool held;                   // the Joker of the bar holds the centre cell in this picture
    }

    /// Fixed results for the slot test (SlotLab): the next boards, then the next single symbols (Witch's Torch, drops).
    public class SlotScript
    {
        public readonly Queue<int[]> boards = new Queue<int[]>();
        public readonly Queue<int> symbols = new Queue<int>();
    }

    /// Slot machine rules (GDD update). Every cell shows one of the 5 deck heroes with the same chance, then turns
    /// into a Joker mask with a small independent chance. 3 in a line (8 lines) summons the hero.
    /// Some cells show a Joker mask instead: it makes no line, but it fills the Joker's bar (RunState.masks). A full bar sends him into
    /// the centre cell: he pays the lines he makes there at once and holds the cell while the reels spin the next time (slot_rules.csv).
    /// The first spins of some waves are certain to hit (spin_rules.csv). A missed spin can be rescued by the hidden pity rules, then by the player's cards.
    /// The player's own tool is the Nudge: push one column one cell down, the symbol at the bottom drops out and a new random one comes in on top.
    /// Once per wave a Bomb blows up every copy of one symbol: the rest falls down and new symbols drop in from the top.
    /// A line pays once; it pays again when another symbol moved into it, even one of the same hero.
    /// Cell index = row * 3 + reel.
    public class SlotMachine
    {
        public const int Joker = 5, Mask = 6, Symbols = 7;
        public static bool IsHero(int s) => s >= 0 && s < 5;

        /// Payline order = payout order: Column 1-3, Row 1-3, Diagonals.
        public static readonly int[][] Lines =
        {
            new[] { 0, 3, 6 }, new[] { 1, 4, 7 }, new[] { 2, 5, 8 },
            new[] { 0, 1, 2 }, new[] { 3, 4, 5 }, new[] { 6, 7, 8 },
            new[] { 0, 4, 8 }, new[] { 2, 4, 6 },
        };
        public const int Center = 4;
        public const int LeverEvery = 5;             // Golden Lever: so many winning lines make one golden line

        public int[] board = new int[9];
        public bool[] marked = new bool[9];          // cells of lines already paid (drawn dimmed)
        /// Which symbol lies in each cell: every symbol that lands on the board gets its own number and keeps it while it
        /// slides or falls, so two symbols of the same hero can be told apart.
        int[] ids = new int[9];
        int nextId, seenId;                          // seenId: masks with a lower number are in the bar already
        /// Spins the Joker of the bar still holds the centre cell for.
        public int jokerSpins;
        public bool JokerHeld => jokerSpins > 0;
        /// The three symbols (by number) each line has paid with: a line never pays twice with the same three.
        readonly HashSet<(int, int, int)>[] paid = new HashSet<(int, int, int)>[8];
        public bool hasBoard;
        public int missStreak;                       // paid spins missed in a row (carries across waves)
        public int spinsThisRun, hitsThisRun;
        public SlotForce forceNext = SlotForce.None; // tutorial scripting
        public int[] forcedBoard;                    // slot test scene: the next spin lands on exactly this board
        public SlotScript script;                    // card test only: set = these results come up and nothing is rescued by pity
        // dev stats (balance bot): spins that hit on their own, by pity, by a card
        public int statHitSpins, statNatural, statPity, statCard, statBar, statJokers, statMaxMissStreak;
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
        /// No masks in the first lessons: the bar is explained when the first one shows up.
        public float MaskChance => run.tutorial && run.wave < 3 ? 0f : Db.Slot.maskChance;

        /// Chance of each hero on a cell without a mask: equal shares, then Old Crown gives its hero 5 percentage points and
        /// Royal Stamp the hero of this wave 10, taken evenly from the others. Both on one hero add up.
        public float[] HeroChances()
        {
            var w = new[] { 0.2f, 0.2f, 0.2f, 0.2f, 0.2f };
            void Favor(int hero, float more)
            {
                if (hero < 0) return;
                for (int h = 0; h < 5; h++) w[h] += h == hero ? more : -more / 4f;
            }
            if (run.Has("slot_old_crown")) Favor(run.favoredHero, 0.05f);
            if (run.Has("slot_ban_stamp")) Favor(run.stampedHero, 0.1f);
            return w;
        }

        int RollHero(float[] w)
        {
            float r = (float)Rng.NextDouble();
            for (int h = 0; h < 5; h++) { r -= w[h]; if (r < 0 && w[h] > 0) return h; }
            for (int h = 4; h >= 0; h--) if (w[h] > 0) return h;
            return 0;
        }

        /// One new symbol: a hero or a mask, never the Joker (he only comes out of his bar). No masks as long as he sits in the centre.
        int RollSymbol(float[] w) => RollSymbol(w, board[Center] != Joker);
        int RollSymbol(float[] w, bool masks)
        {
            if (script != null && script.symbols.Count > 0) return script.symbols.Dequeue();
            return Rng.NextDouble() < MaskChance && masks ? Mask : RollHero(w);
        }

        public int[] RollBoard()
        {
            if (script != null && script.boards.Count > 0) { var set = (int[])script.boards.Dequeue().Clone(); if (JokerHeld) set[Center] = Joker; return set; }
            var w = HeroChances();
            var b = new int[9];
            for (int i = 0; i < 9; i++) b[i] = Holds(i) ? Joker : RollSymbol(w, !JokerHeld);
            return b;
        }

        /// The Joker of the bar sits in this cell: it does not spin, fall or explode.
        bool Holds(int cell) => JokerHeld && cell == Center;

        // ------------------------------------------------------------------ evaluation
        /// Hero of a line on board b, -1 = no line (a mask never makes one), Joker = three jokers.
        public static int LineHero(int[] b, int line)
        {
            int hero = -1;
            foreach (int c in Lines[line])
            {
                int s = b[c];
                if (s < 0 || s == Mask) return -1;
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
        /// then it is used up), Royal Contract (first line of its hero in the wave), X2 (everything doubled). Golden Lever: every 5th line summons at level 3, then it counts from 0 again. Militia adds levels.
        List<LineHit> Collect()
        {
            var hits = new List<LineHit>();
            int cloverCell = run.cloverCell, militia = run.Count("slot_militia"); bool lever = run.Has("slot_golden_lever");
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
                bool golden = lever && ++run.leverLines >= LeverEvery;
                if (golden) run.leverLines = 0;
                run.lastHitHero = hero;
                hits.Add(new LineHit { line = l, hero = hero, level = (golden ? 3 : 1) + militia, count = count, clover = clover, golden = golden });
                paid[l].Add(Trio(ids, l));
            }
            RefreshMarks();
            return hits;
        }

        /// The picture after a change. Masks that were not on the board before go into the bar.
        SlotStep Snap(StepKind kind, string card, bool[] changed, List<LineHit> hits)
        {
            var masks = new List<int>();
            for (int i = 0; i < 9; i++) if (board[i] == Mask && ids[i] >= seenId) masks.Add(i);
            seenId = nextId; run.masks += masks.Count;
            return new SlotStep { kind = kind, card = card, board = (int[])board.Clone(), changed = changed, hits = hits, masks = masks, held = JokerHeld };
        }

        static bool[] All(bool v) { var a = new bool[9]; for (int i = 0; i < 9; i++) a[i] = v; return a; }

        /// After every change: is there one nudge that makes a new line for sure? The new symbol on top is not known yet, so it does not count.
        void FindHint()
        {
            hintValid = false;
            for (int col = 0; col < 3 && hasBoard && !hintValid; col++)
                if (CanPush(col) && NewLines(Shifted(board, col), Shifted(ids, col)) > 0) { hintValid = true; hintIndex = col; }
        }

        /// Where the symbols of the hinted line lie now, before the push (UI hint).
        public bool[] HintCells()
        {
            var on = new bool[9];
            if (!hintValid) return on;
            int[] b = Shifted(board, hintIndex), id = Shifted(ids, hintIndex);
            for (int l = 0; l < 8; l++)
                if (Pays(b, id, l)) foreach (int c in Lines[l]) on[c % 3 == hintIndex ? c - 3 : c] = true;      // the pushed ones are still one cell higher; the empty top cell never pays
            return on;
        }

        /// The cells after pushing a column one cell down. The top one is empty (-1).
        static int[] Shifted(int[] a, int col)
        {
            var n = (int[])a.Clone();
            for (int r = 0; r < 3; r++) n[r * 3 + col] = r == 0 ? -1 : a[(r - 1) * 3 + col];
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
            foreach (int c in Lines[Rng.Next(8)]) if (!Holds(c)) b[c] = hero;
        }

        /// spin_rules.csv: the board of a spin that must hit and / or may summon only so many heroes. b is kept when it fits. Otherwise the
        /// reels are rolled again until one does, so that heroes, lines and masks look like any other spin.
        int[] RuledBoard(int[] b, bool mustHit, int maxUnits)
        {
            bool Fits(int[] t)
            {
                int lines = 0, masks = 0;
                for (int l = 0; l < 8; l++) if (LineHero(t, l) >= 0) lines++;
                if (mustHit && lines == 0) return false;
                foreach (int s in t) if (s == Mask) masks++;
                return maxUnits == 0 || lines <= maxUnits && (JokerHeld || run.masks + masks < MaskNeed);      // a full bar would send the Joker in, with lines of his own
            }
            for (int i = 0; i < 200; i++)
            {
                if (Fits(b)) return b;
                b = RollBoard();
                if (mustHit && !AnyLine(b)) BuildHit(b);
            }
            for (int i = 0; i < 9; i++) b[i] = Holds(i) ? Joker : -1;      // no luck: one line and nothing else
            if (mustHit) BuildHit(b);
            FillNoLine(b);
            return b;
        }

        /// Tutorial board: two of a hero on a line, the third one nudge away.
        bool BuildNudgeBoard(int[] b)
        {
            for (int i = 0; i < 9; i++) b[i] = -1;
            int hero = RollHero(HeroChances());
            var L = Lines[4 + Rng.Next(4)];         // a lower row or a diagonal: a push moves no known symbol into the top row
            int m = L[Rng.Next(3)];
            if (m < 3) return false;
            int src = m - 3;                        // the cell above the gap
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

            bool scripted = forcedBoard != null;
            var b = forcedBoard ?? RollBoard(); forcedBoard = null;
            if (JokerHeld) b[Center] = Joker;
            bool natural = AnyLine(b), pity = false;
            bool ruled = run.camp.spinRules.TryGetValue(run.wave, out var rule) && n <= rule.spins;
            bool due = ruled && rule.minHits - run.spinHitsThisWave > rule.spins - n;      // it only works out if this spin hits, and all that are left
            if (scripted) { }
            else if (force == SlotForce.Hit) { if (!natural) BuildHit(b); }
            else if (force == SlotForce.Miss) { jokerSpins = 0; for (int i = 0; i < 9; i++) b[i] = -1; FillNoLine(b); }
            else if (force == SlotForce.NudgeBoard)
            {
                jokerSpins = 0;
                bool ok = false;
                for (int attempt = 0; attempt < 60 && !ok; attempt++) ok = BuildNudgeBoard(b);
                if (!ok) { for (int i = 0; i < 9; i++) b[i] = -1; FillNoLine(b); }
            }
            else if (script == null && due) { if (!natural) { BuildHit(b); pity = true; } }
            else if (script == null && !natural && Rng.NextDouble() < RescueChance(paidSpin, lastHope))
            {
                BuildHit(b); pity = true;
                run.rescuedThisWave = true;
            }
            if (ruled && !scripted && script == null && (force == SlotForce.None || force == SlotForce.Hit))
                b = RuledBoard(b, due || pity || force == SlotForce.Hit, rule.maxUnits);

            NewBoard(b);
            hasBoard = true;
            bool firstHitOfWave = run.hitsThisWave == 0;
            var hits = Collect();
            steps.Add(Snap(StepKind.Spin, null, All(true), hits));
            bool hit = hits.Count > 0, card = false;
            if (!hit) { MissCards(steps, n); hit = card = steps[steps.Count - 1].hits.Count > 0; }
            if (JokerHeld) jokerSpins--;      // he has helped this spin; what the winning cards do now takes him along
            if (hit) HitCards(steps, firstHitOfWave);
            int gift = n == 1 && run.Has("slot_wildcard") ? Db.Slot.wildcardMasks : 0;
            if (!hit && !run.noteUsed && run.Has("slot_torn_note")) { run.noteUsed = true; gift += Db.Slot.tornNoteMasks; }
            steps[steps.Count - 1].extra = gift; run.masks += gift;
            bool bar = JokerArrives(steps), byBar = bar && !hit;
            if (byBar) { hit = true; HitCards(steps, firstHitOfWave); }
            else if (bar) Cascade(steps);

            // bookkeeping
            if (hit)
            {
                statHitSpins++; hitsThisRun++; run.hitsThisWave++; run.spinHitsThisWave++;
                if (card) statCard++; else if (byBar) statBar++; else if (pity) statPity++; else statNatural++;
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
                    if (a == Mask || c == Mask || a != c && a != Joker && c != Joker) continue;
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

        /// The hero with the most copies on the board, the first one on a tie. Jokers and masks are never blown up by themselves.
        public int CommonSymbol()
        {
            var n = new int[Symbols]; foreach (int s in board) if (IsHero(s)) n[s]++;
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
            if (run.spinsThisWave == 0) return;      // the board of the last wave
            if (run.ledgerSpin == 0) run.ledgerSpin = run.spinsThisWave;
            bool grand = run.Has("slot_grand_ledger");
            if (!grand && !(run.ledgerSpin == run.spinsThisWave && run.Has("slot_double_ledger"))) return;
            do steps.Add(Drop(marked, StepKind.Cascade, grand ? "slot_grand_ledger" : "slot_double_ledger"));
            while (steps[steps.Count - 1].hits.Count > 0);
        }

        /// Clear some cells: what stays falls to the bottom of its column, new symbols enter from the top.
        /// A held Joker stays where he is, what falls passes behind him.
        SlotStep Drop(bool[] clear, StepKind kind, string card)
        {
            var gone = (bool[])clear.Clone(); if (JokerHeld) gone[Center] = false;
            var w = HeroChances();
            var ch = new bool[9]; var fall = new int[9];
            for (int c = 0; c < 3; c++)
            {
                var rows = new List<int>(); for (int r = 0; r < 3; r++) if (!Holds(r * 3 + c)) rows.Add(r);
                int dst = rows.Count - 1, missing = 0;
                for (int k = dst; k >= 0; k--)
                {
                    int r = rows[k], to = rows[dst] * 3 + c;
                    if (gone[r * 3 + c]) { missing++; continue; }
                    board[to] = board[r * 3 + c]; ids[to] = ids[r * 3 + c]; fall[to] = rows[dst] - r; if (dst != k) ch[to] = true;
                    dst--;
                }
                for (; dst >= 0; dst--) { int to = rows[dst] * 3 + c; Put(to, RollSymbol(w)); fall[to] = rows[dst] - dst + missing; ch[to] = true; }
            }
            var st = Snap(kind, card, ch, Collect());
            st.gone = gone; st.fall = fall;
            return st;
        }

        // ------------------------------------------------------------------ the Joker's bar
        /// Masks that fill the bar.
        public int MaskNeed => Mathf.Max(1, Db.Slot.maskNeed - (run.Has("slot_joker_seed") ? Db.Slot.jokerSeedLess : 0));

        /// The bar is full and nobody holds the centre: he jumps in and pays the lines he makes. Returns true if there are any.
        bool JokerArrives(List<SlotStep> steps)
        {
            if (JokerHeld || run.masks < MaskNeed || !hasBoard) return false;
            run.masks -= MaskNeed; statJokers++;
            jokerSpins = Db.Slot.jokerSpins + (run.Has("slot_black_note") ? Db.Slot.blackNoteSpins : 0);
            var ch = new bool[9]; ch[Center] = true;
            Put(Center, Joker);
            steps.Add(Snap(StepKind.Joker, null, ch, Collect()));
            return steps[steps.Count - 1].hits.Count > 0;
        }

        /// The middle column does not move while the Joker holds its centre.
        public bool CanPush(int col) => !(JokerHeld && col == 1);
        /// The held Joker cannot be blown up.
        public bool CanBomb(int symbol) => !(JokerHeld && symbol == Joker);

        // ------------------------------------------------------------------ nudge, bomb, swap
        /// Push a column one cell down: the bottom symbol is gone, a new random one comes in on top.
        public SlotStep Push(int col)
        {
            var ch = new bool[9];
            for (int r = 0; r < 3; r++) ch[r * 3 + col] = true;
            board = Shifted(board, col); ids = Shifted(ids, col);
            Put(col, RollSymbol(HeroChances()));
            var st = Snap(StepKind.Nudge, null, ch, Collect());
            st.nudgeCol = col;
            return st;
        }

        /// The player pushes a column. The caller spends the charge first. Returns the push, then what Double Ledger makes of its lines.
        public List<SlotStep> Nudge(int col)
        {
            var steps = new List<SlotStep> { Push(col) };
            bool hit = steps[0].hits.Count > 0;
            if (hit) Cascade(steps);
            if (JokerArrives(steps)) { hit = true; Cascade(steps); }
            run.NudgeDone(hit);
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
            if (hit) Cascade(steps);
            if (JokerArrives(steps)) { hit = true; Cascade(steps); }
            run.BombDone(hit);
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
            for (int c = 0; c < 9 && !JokerHeld; c++)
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
                if (a != Mask && c != Mask && (a == c || a == Joker || c == Joker)) return true;
            }
            return false;
        }
    }
}
