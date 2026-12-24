using System;
using System.Collections.Generic;

namespace SB
{
    public enum LabDo { Spin, Nudge, Bomb, Fang, X2, Wave, Win, Crown }

    /// One thing the simulated player does in a slot test case.
    public class LabAct
    {
        public LabDo what;
        public int arg;                 // Nudge: column. Bomb, Fang: cell
        public string[] boards = { };   // what the reels show: the spin, then every full respin ("012/340/123", J = Joker)
        public string symbols = "";     // what drops in or is spun again cell by cell (Witch's Torch, Double Ledger, Bomb)

        static int Sym(char c) => c == 'J' ? SlotMachine.Joker : c - '0';
        public SlotScript Script()
        {
            var s = new SlotScript();
            foreach (var b in boards) { var a = new int[9]; int i = 0; foreach (char c in b) if (c != '/') a[i++] = Sym(c); s.boards.Enqueue(a); }
            foreach (char c in symbols) s.symbols.Enqueue(Sym(c));
            return s;
        }
    }

    /// One situation of the slot test (SlotLab): the cards the player owns, what the reels do, and what should be seen.
    /// Pure data on top of the real rules, so Tools/dev/rules.sh can check that every case still triggers its card.
    public class LabCase
    {
        public string title, note;
        public string[] cards;
        public LabAct[] acts;
        public Action<RunState> setup;
        public string fires = "";       // cards that must act on the board, in order, separated by spaces
        public int heroes = -1;         // heroes summoned in all, -1 = depends on the roll

        public CardDef Card => cards.Length > 0 ? Db.Card(cards[0]) : null;

        public RunState NewRun(List<string> deck)
        {
            var run = new RunState(Db.Camp(Db.BombUnlockCamp), deck, 7) { wave = 2 };
            foreach (var id in cards) run.cards.Add(new CardInst { def = Db.Card(id) });
            run.BeginWave();
            run.gold = 3000; run.essence = 5;
            setup?.Invoke(run);
            return run;
        }

        /// The case without any graphics: returns the cards that acted, in order.
        public string Simulate(RunState run)
        {
            var fired = new List<string>();
            foreach (var a in acts)
            {
                var steps = new List<SlotStep>();
                run.slot.script = a.Script();
                switch (a.what)
                {
                    case LabDo.Spin: steps = run.slot.Spin(); break;
                    case LabDo.Nudge: run.nudgeCharges--; steps.Add(run.slot.Nudge(a.arg)); break;
                    case LabDo.Bomb: run.bombCharges--; steps.Add(run.slot.Bomb(run.slot.board[a.arg])); break;
                    case LabDo.Fang: steps.Add(run.slot.Fang(a.arg)); break;
                    case LabDo.X2: run.x2Armed = true; break;
                    case LabDo.Wave: run.wave++; run.BeginWave(); if (run.Has("slot_ban_stamp")) run.bannedHero = 4; break;
                    case LabDo.Win: run.WinBattle(30f, 1, 1); break;
                    case LabDo.Crown: run.favoredHero = 4; break;
                }
                run.slot.script = null;
                foreach (var s in steps) { if (s.card != null) fired.Add(s.card); run.PlaceHits(s.hits); }
            }
            return string.Join(" ", fired);
        }

        // ------------------------------------------------------------------ the list
        static LabAct Spin(params string[] boards) => new LabAct { what = LabDo.Spin, boards = boards };
        static LabAct SpinDrop(string board, string symbols) => new LabAct { what = LabDo.Spin, boards = new[] { board }, symbols = symbols };
        static LabAct Nudge(int col) => new LabAct { what = LabDo.Nudge, arg = col };
        static LabAct Bomb(int cell, string symbols) => new LabAct { what = LabDo.Bomb, arg = cell, symbols = symbols };
        static LabAct Fang(int cell) => new LabAct { what = LabDo.Fang, arg = cell };
        static LabAct Do(LabDo what) => new LabAct { what = what };

        // boards used more than once
        const string Miss1 = "012/340/123", Miss2 = "120/304/241", RowTop = "000/123/241", RowMid = "123/000/241",
            JokerRow = "0J0/123/241", OneNudge = "001/342/210", CherryMiss = "012/340/124";

        static List<LabCase> all;
        public static List<LabCase> All { get { if (all == null) { all = new List<LabCase>(); Build(); } return all; } }

        static void Add(string cards, string title, string note, int heroes, string fires, Action<RunState> setup, params LabAct[] acts)
        {
            var ids = cards == "" ? new string[0] : cards.Split(' ');
            all.Add(new LabCase { cards = ids, title = title, note = note, heroes = heroes, fires = fires, setup = setup, acts = acts });
        }

        /// A case of a single card: named after it.
        static void One(string id, string variant, string note, int heroes, int fires, Action<RunState> setup, params LabAct[] acts)
        {
            var f = new string[fires]; for (int i = 0; i < fires; i++) f[i] = id;
            Add(id, Db.Card(id).name + (variant == "" ? "" : ": " + variant), note, heroes, string.Join(" ", f), setup, acts);
        }

        static void Build()
        {
            // the machine without cards
            Add("", "Miss", "No line. Nothing lights up", 0, "", null, Spin(Miss1));
            Add("", "1 line", "Beam along the row, one hero flies out", 1, "", null, Spin(RowTop));
            Add("", "2 lines", "Banner, then one beam after the other", 2, "", null, Spin("000/123/444"));
            Add("", "Full board", "All 8 lines of one hero. The field goes over its limit: SPIN turns to FULL", 8, "", null, Spin("000/000/000"));
            Add("", "Joker in a line", "The Joker stands in for the hero", 1, "", null, Spin(JokerRow));
            Add("", "3 Jokers", "A line of Jokers summons a random hero", 1, "", null, Spin("JJJ/012/340"));
            Add("", "Nudge makes a line", "The arrow of the right column pops, then the push", 1, "", null, Spin(OneNudge), Nudge(2));
            Add("", "Nudge without a line", "The column moves, nothing lights up", 0, "", null, Spin(Miss1), Nudge(0));
            Add("", "Bomb", "Target rims, explosions, the rest falls, a new line", 1, "", null, Spin(Miss1), Bomb(0, "11"));
            Add("", "Nudge next to a line", "The paid column stays as it is, only the new row pays", 2, "", null, Spin("031/020/004"), Nudge(2));
            Add("", "Nudge brings a line back", "The first push breaks the row, the second one makes it again: it pays again", 2, "", r => r.nudgeCharges = 2, Spin("000/023/241"), Nudge(0), Nudge(0));

            // Common
            One("slot_twisted_bell", "saved", "First spin misses, all reels spin again and hit", 1, 1, null, Spin(Miss1, RowTop));
            One("slot_twisted_bell", "misses again", "First spin misses, so does the free one", 0, 1, null, Spin(Miss1, Miss2));
            One("slot_double_ledger", "new line", "The paid cells burst, the drop hits, bursts too, then misses", 2, 2, null, SpinDrop(RowTop, "444" + "341"));
            One("slot_double_ledger", "long chain", "3 drops hit in a row, the first with the same hero again", 4, 4, null, SpinDrop(RowTop, "000" + "444" + "000" + "341"));
            One("slot_double_ledger", "2nd hit", "Only the first winning spin drops, the second one just pays", 2, 1, null, SpinDrop(RowTop, "341"), Spin(RowTop));
            One("slot_double_ledger", "after a Nudge", "A miss and a Nudge that hits do not use it up", 2, 1, null, Spin(OneNudge), Nudge(2), SpinDrop(RowTop, "341"));
            One("slot_double_ledger", "new wave", "It works again in the next wave", 2, 2, null, SpinDrop(RowTop, "341"), Do(LabDo.Wave), SpinDrop(RowTop, "341"));
            One("slot_double_ledger", "no new line", "The paid cells burst, the drop misses", 1, 1, null, SpinDrop(RowTop, "341"));
            One("slot_ban_stamp", "", "New wave: the ban popup opens (picks by itself), then a spin", 1, 0, null, Do(LabDo.Wave), Spin("000/123/231"));
            One("slot_x2", "", "X2 is armed, SPIN costs 200 more, the line summons 2", 2, 0, null, Do(LabDo.X2), Spin(RowTop));
            One("slot_echo_mirror", "", "A miss with 4 of a kind: Essence in the top bar goes up by 1", 0, 0, null, Spin("010/201/302"));
            One("slot_greedy_tail", "1st respin", "3rd spin misses, the first free respin hits", 1, 1, r => r.spinsThisWave = 2, Spin(Miss1, RowTop));
            One("slot_greedy_tail", "2nd respin", "3rd spin misses, only the second free respin hits", 1, 2, r => r.spinsThisWave = 2, Spin(Miss1, Miss2, RowTop));
            One("slot_greedy_tail", "both miss", "Two free respins and still nothing", 0, 2, r => r.spinsThisWave = 2, Spin(Miss1, Miss2, Miss1));
            One("slot_old_crown", "", "The popup asks for a hero (picks by itself), then a spin", 1, 0, null, Do(LabDo.Crown), Spin(RowTop));
            One("slot_spare_battery", "", "Two new waves: the Nudge counter goes 1, 2, 3", 0, 0, null, Do(LabDo.Wave), Do(LabDo.Wave));

            // Uncommon
            One("slot_twin_cherries", "saved", "A light scans column 1, its copy flies onto column 3 and hits", 1, 1, null, Spin("001/342/214"));
            One("slot_twin_cherries", "no line", "The same copy, but it makes no line", 0, 1, null, Spin(CherryMiss));
            One("slot_joker_seed", "", "Passive, more Jokers. Shown here: a line with a Joker", 1, 0, null, Spin(JokerRow));
            One("slot_torn_note", "", "6th spin: a Joker is put on the board", -1, 0, r => r.slot.spinsThisRun = 5, Spin(Miss1));
            One("slot_rewind_clock", "", "After the miss the price on SPIN drops by 25, then a hit", 1, 0, null, Spin(Miss1), Spin(RowTop));
            One("slot_copycap", "", "The middle of the top row turns into its neighbours", 1, 1, null, Spin("010/342/214"));
            One("slot_echo_lantern", "", "The same hero hits twice: the second line summons 2", 3, 0, null, Spin(RowTop), Spin(RowMid));
            One("slot_witch_torch", "new line", "First hit: the other 6 cells spin again and hit", 2, 1, null, SpinDrop(RowTop, "444213"));
            One("slot_witch_torch", "no new line", "First hit: the other 6 cells spin again and miss", 1, 1, null, SpinDrop(RowTop, "314241"));
            One("slot_witch_torch", "Joker stays", "The Joker on the right does not spin and completes the line", 2, 1, null, SpinDrop("000/12J/241", "44213"));
            One("slot_chalice", "paid", "3 hits store 300 gold, the won wave pays them out", 3, 0, null, Spin(RowTop), Spin(RowMid), Spin(RowTop), Do(LabDo.Win));
            One("slot_chalice", "emptied", "A hit stores 100 gold, the miss after it empties the Chalice", 1, 0, null, Spin(RowTop), Spin(Miss1));
            One("slot_gold_tooth", "", "First hit: SPIN turns to FREE, then the free spin", 1, 0, null, Spin(RowTop), Spin(Miss1));
            One("slot_long_fuse", "", "After the Bomb SPIN turns to FREE, then the free spin", 1, 0, null, Spin(Miss1), Bomb(0, "11"), Spin(Miss2));

            // Rare
            One("slot_black_note", "", "First spin of the wave: a Joker is put on the board", -1, 0, null, Spin(Miss1));
            One("slot_resonant_anvil", "", "4 cells of the hero that hits: 2 are summoned", 2, 0, null, Spin("000/102/241"));
            One("slot_crooked_fang", "makes a line", "All cells but the center are marked, two change places, the swap hits", 1, 1, null, Spin("010/302/421"), Fang(1));
            One("slot_crooked_fang", "no line", "The swap makes no line", 0, 1, null, Spin("010/312/420"), Fang(8));
            One("slot_crooked_fang", "after a hit", "It works after a hit too: the old line stays unpaid, the new one pays", 2, 1, null, Spin("000/131/214"), Fang(7));
            One("slot_crooked_fang", "once per wave", "After the swap the next spin shows no frames, the first spin of the next wave does", 1, 1, null, Spin("010/302/421"), Fang(1), Spin(Miss1), Do(LabDo.Wave), Spin(Miss2));
            One("slot_magic_lamp", "", "After the miss a column is pushed by itself and hits", 1, 1, null, Spin(OneNudge));
            One("slot_clover", "in the line", "The line runs through the clover: 3 are summoned", 3, 0, r => r.cloverCell = 1, Spin(RowTop));
            One("slot_clover", "beside the line", "The line does not touch the clover: 1 is summoned", 1, 0, r => r.cloverCell = 7, Spin(RowTop));
            One("slot_clover", "new wave", "The clover lands on another cell", 0, 0, r => r.cloverCell = 0, Do(LabDo.Wave));
            One("slot_rebound_axis", "", "New wave: 2 Nudges, both are used", 1, 0, null, Do(LabDo.Wave), Spin(OneNudge), Nudge(2), Nudge(0));
            One("slot_powder_keg", "", "New wave: 2 Bombs, both are used", 1, 0, null, Do(LabDo.Wave), Spin(Miss1), Bomb(0, "11"), Bomb(3, "03"));

            // Legendary
            One("slot_wildcard", "", "A line with a Joker summons 2", 2, 0, null, Spin(JokerRow));
            One("slot_golden_lever", "", "5th spin: golden banner, the hero arrives at level 3", 1, 0, r => r.slot.spinsThisRun = 4, Spin(RowTop));
            One("slot_golden_crest", "", "The Nudge hits and its charge comes back", 1, 0, null, Spin(OneNudge), Nudge(2));

            // several cards at once
            Add("slot_twisted_bell slot_twin_cherries slot_copycap", "Mix: 3 rescues", "Bell misses, Cherries miss, Copycap hits: 3 names in a row", 1,
                "slot_twisted_bell slot_twin_cherries slot_copycap", null, Spin(Miss1, CherryMiss));
            Add("slot_magic_lamp slot_twisted_bell", "Mix: Bell and Lamp", "The Bell misses, the Lamp pushes a column", 1, "slot_twisted_bell slot_magic_lamp", null, Spin(Miss1, OneNudge));
            Add("slot_witch_torch slot_double_ledger", "Mix: Torch and Ledger", "Hit, the Torch hits again, both lines burst, the drop hits and bursts too", 3,
                "slot_witch_torch slot_double_ledger slot_double_ledger", null, SpinDrop(RowTop, "444213" + "313430" + "341"));
            Add("slot_golden_lever slot_x2 slot_wildcard", "Mix: golden X2 Joker", "One golden line summons 4 heroes at level 3", 4, "", r => r.slot.spinsThisRun = 4, Do(LabDo.X2), Spin(JokerRow));
            Add("slot_x2 slot_wildcard slot_resonant_anvil slot_echo_lantern slot_clover", "Mix: 12 at once", "Every extra copy on one line. Is the wait too long?", 12, "",
                r => { r.lastHitHero = 0; r.cloverCell = 1; }, Do(LabDo.X2), Spin("0J0/020/143"));
            var ids = new List<string>(); foreach (var c in Db.Cards) ids.Add(c.id);
            Add(string.Join(" ", ids), "All cards owned", "The card icons at the sides of the field. Tap one for the list", 0, "", null);
        }
    }
}
