using System;
using System.Collections.Generic;

namespace SB
{
    public enum LabDo { Spin, Nudge, Bomb, X2, Wave, Win, Crown, Contract, Feed, Sell }

    /// One thing the simulated player does in a slot test case.
    public class LabAct
    {
        public LabDo what;
        public int arg;                 // Nudge: column. Bomb: cell
        public string[] boards = { };   // what the reels show: the spin, then every full respin ("012/340/123", J = Joker, M = mask)
        public string symbols = "";     // what drops in or is spun again cell by cell (Witch's Torch, Double Ledger, Bomb, the top of a Nudge)

        static int Sym(char c) => c == 'J' ? SlotMachine.Joker : c == 'M' ? SlotMachine.Mask : c - '0';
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
        public int heroes = -1;         // heroes on the field at the end, -1 = depends on the roll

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
                    case LabDo.Nudge: run.nudgeCharges--; steps = run.slot.Nudge(a.arg); break;
                    case LabDo.Bomb: run.bombCharges--; steps = run.slot.Bomb(run.slot.board[a.arg]); break;
                    case LabDo.X2: run.x2Armed = true; break;
                    case LabDo.Wave: run.wave++; run.BeginWave(); if (run.Has("slot_ban_stamp")) run.stampedHero = 4; break;
                    case LabDo.Win: run.WinBattle(30f); break;
                    case LabDo.Crown: run.favoredHero = 4; break;
                    case LabDo.Contract: run.contractHero = 4; break;
                    case LabDo.Feed: run.Absorb(run.units[1], run.units[0]); break;
                    case LabDo.Sell: run.Sell(run.units[0]); break;
                }
                run.slot.script = null;
                foreach (var s in steps) { if (s.card != null) fired.Add(s.card); run.PlaceHits(s.hits); }
            }
            return string.Join(" ", fired);
        }

        // ------------------------------------------------------------------ the list
        static LabAct Spin(params string[] boards) => new LabAct { what = LabDo.Spin, boards = boards };
        static LabAct SpinDrop(string board, string symbols) => new LabAct { what = LabDo.Spin, boards = new[] { board }, symbols = symbols };
        static LabAct Nudge(int col, string symbols = "") => new LabAct { what = LabDo.Nudge, arg = col, symbols = symbols };
        static LabAct Bomb(int cell, string symbols) => new LabAct { what = LabDo.Bomb, arg = cell, symbols = symbols };
        static LabAct Do(LabDo what) => new LabAct { what = what };

        // boards used more than once
        const string Miss1 = "012/340/123", Miss2 = "120/304/241", RowTop = "000/123/241", RowMid = "123/000/241",
            JokerRow = "124/0J0/342", OneNudge = "123/340/001", CherryMiss = "012/340/124";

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
            Add("", "Nudge makes a line", "The arrow of the right column pops, then the push: the bottom symbol leaves, a new one comes in on top", 1, "", null, Spin(OneNudge), Nudge(2, "4"));
            Add("", "Nudge without a line", "The column moves, nothing lights up", 0, "", null, Spin(Miss1), Nudge(0, "4"));
            Add("", "Nudge, lucky symbol", "The new symbol on top makes the row", 1, "", null, Spin("100/342/214"), Nudge(0, "0"));
            Add("", "Bomb", "Target rims, explosions, the rest falls, a new line", 1, "", null, Spin(Miss1), Bomb(0, "11"));

            Add("", "Nudge next to a line", "The paid column stays as it is, only the new row pays", 2, "", null, Spin("031/020/004"), Nudge(2, "4"));
            Add("", "Nudge brings a line back", "The first push breaks the row, the second one brings the same hero in on top: it pays again", 2, "", r => r.nudgeCharges = 2, Spin("000/023/241"), Nudge(0, "4"), Nudge(0, "0"));

            // the Joker's bar
            Add("", "Masks", "Three of them make no line, each one flies into the bar", 0, "", null, Spin("MMM/342/214"));
            Add("", "Masks and a line", "The hero lands while the mask is on its way", 1, "", r => r.masks = 3, Spin("000/12M/241"));
            Add("", "Bar full, no line", "He jumps into the center and stays for 3 spins, counting down", 3, "", r => r.masks = r.slot.MaskNeed - 1, Spin("012/340/12M"), Spin("120/303/410"), Spin("120/404/313"), Spin("010/124/230"), Spin(Miss1));
            Add("", "Bar full, line at once", "He makes a line where he lands, then one more with the next spin", 2, "", r => r.masks = r.slot.MaskNeed - 1, Spin("012/M40/130"), Spin("120/303/410"));
            Add("", "Joker held: Nudge", "The middle arrow is off, the left column is pushed into a line", 1, "", r => r.masks = r.slot.MaskNeed - 1, Spin("341/12M/020"), Nudge(0, "4"));
            Add("", "Joker held: Bomb", "He stays where he is, the others fall past him into a line", 1, "", r => r.masks = r.slot.MaskNeed - 1, Spin("012/340/12M"), Bomb(1, "33"));

            // Common
            One("slot_twisted_bell", "saved", "First spin misses, all reels spin again and hit", 1, 1, null, Spin(Miss1, RowTop));
            One("slot_twisted_bell", "misses again", "First spin misses, so does the free one", 0, 1, null, Spin(Miss1, Miss2));
            One("slot_double_ledger", "new line", "The paid cells burst, the drop hits, bursts too, then misses", 2, 2, null, SpinDrop(RowTop, "444" + "341"));
            One("slot_double_ledger", "long chain", "3 drops hit in a row, the first with the same hero again", 4, 4, null, SpinDrop(RowTop, "000" + "444" + "000" + "341"));
            One("slot_double_ledger", "once per wave", "Only the first winning spin drops, the second one does not", 2, 1, null, SpinDrop(RowTop, "341"), Spin(RowTop));
            One("slot_double_ledger", "after a Nudge", "The Nudge makes the first line of the wave: its cells burst too", 1, 1, null, Spin(OneNudge), Nudge(2, "4" + "021"));
            One("slot_double_ledger", "after a Bomb", "The Bomb makes the first line of the wave: its cells burst too", 1, 1, null, Spin(Miss1), Bomb(0, "11" + "304"));
            One("slot_double_ledger", "no new line", "The paid cells burst, the drop misses", 1, 1, null, SpinDrop(RowTop, "341"));
            One("slot_ban_stamp", "", "New wave: the popup asks for a hero (picks by itself), then a spin", 1, 0, null, Do(LabDo.Wave), Spin("000/123/231"));
            One("slot_x2", "", "X2 is armed, SPIN costs 100 more, the line summons 2", 2, 0, null, Do(LabDo.X2), Spin(RowTop));
            One("slot_echo_mirror", "", "New wave: 50 gold more in the income", 0, 0, null, Do(LabDo.Wave));
            One("slot_greedy_tail", "1st respin", "3rd spin misses, the first free respin hits", 1, 1, r => r.spinsThisWave = 2, Spin(Miss1, RowTop));
            One("slot_greedy_tail", "2nd respin", "3rd spin misses, only the second free respin hits", 1, 2, r => r.spinsThisWave = 2, Spin(Miss1, Miss2, RowTop));
            One("slot_greedy_tail", "both miss", "Two free respins and still nothing", 0, 2, r => r.spinsThisWave = 2, Spin(Miss1, Miss2, Miss1));
            One("slot_old_crown", "", "The popup asks for a hero (picks by itself), then a spin", 1, 0, null, Do(LabDo.Crown), Spin(RowTop));
            One("slot_spare_battery", "", "The wave is won with 3000 gold left: the next income has 600 more", 0, 0, null, Do(LabDo.Win), Do(LabDo.Wave));

            // Uncommon
            One("slot_twin_cherries", "saved", "A light scans column 1, its copy flies onto column 3 and hits", 1, 1, null, Spin("001/342/214"));
            One("slot_twin_cherries", "no line", "The same copy, but it makes no line", 0, 1, null, Spin(CherryMiss));
            One("slot_joker_seed", "", "The bar is 3 masks shorter: the last one wakes the Joker", 0, 0, r => r.masks = r.slot.MaskNeed - 1, Spin("012/340/12M"));
            One("slot_torn_note", "", "The first miss puts 1 mask into the bar, the second one none", 0, 0, null, Spin(Miss1), Spin(Miss2));
            One("slot_torn_note", "bar full", "The mask of the card fills the bar", 0, 0, r => r.masks = r.slot.MaskNeed - 1, Spin(Miss1));
            One("slot_rewind_clock", "", "After the miss the price on SPIN drops by 25, then a hit", 1, 0, null, Spin(Miss1), Spin(RowTop));
            One("slot_copycap", "", "The middle of the top row turns into its neighbours, on the first miss only", 1, 1, null, Spin("010/342/214"), Spin("010/342/214"));
            One("slot_echo_lantern", "", "The same hero hits three times: the second line summons 2, the third one 1 again", 4, 0, null, Spin(RowTop), Spin(RowMid), Spin(RowTop));
            One("slot_witch_torch", "new line", "First hit: the other 6 cells spin again and hit", 2, 1, null, SpinDrop(RowTop, "444213"));
            One("slot_witch_torch", "no new line", "First hit: the other 6 cells spin again and miss", 1, 1, null, SpinDrop(RowTop, "314241"));
            One("slot_witch_torch", "Joker stays", "The held Joker does not spin with the other cells and completes the row", 2, 1, r => r.slot.jokerSpins = 2, SpinDrop("000/1J2/341", "44213"));
            One("slot_chalice", "paid", "3 hits store 300 gold, the won wave pays them out", 3, 0, null, Spin(RowTop), Spin(RowMid), Spin(RowTop), Do(LabDo.Win));
            One("slot_chalice", "after a miss", "A hit stores 100 gold, the miss after it does not take them away", 1, 0, null, Spin(RowTop), Spin(Miss1), Do(LabDo.Win));
            One("slot_gold_tooth", "", "First hit: SPIN turns to FREE, then the free spin", 1, 0, null, Spin(RowTop), Spin(Miss1));

            // Rare
            One("slot_black_note", "", "The Joker holds the center for 5 spins, not 3", 5, 0, r => r.masks = r.slot.MaskNeed - 1, Spin("012/340/12M"), Spin("120/303/410"), Spin("120/404/313"), Spin("010/124/230"), Spin("120/303/410"), Spin("120/404/313"), Spin(Miss1));
            One("slot_resonant_anvil", "", "4 cells of the hero that hits: 2 are summoned, the second time only 1", 3, 0, null, Spin("000/102/241"), Spin("000/102/241"));
            One("slot_crooked_fang", "", "The spin misses, two cells change places by themselves and hit", 1, 1, null, Spin("010/302/421"));
            One("slot_crooked_fang", "no line", "No swap makes a line: nothing moves and the Fang is kept", 0, 0, null, Spin(Miss1));
            One("slot_crooked_fang", "once per wave", "The second miss is not saved, the first one of the next wave is", 2, 2, null, Spin("010/302/421"), Spin("010/302/421"), Do(LabDo.Wave), Spin("010/302/421"));
            One("slot_magic_lamp", "", "After the miss a column is pushed by itself and hits", 1, 1, null, Spin(OneNudge));
            One("slot_clover", "in the line", "The line runs through the clover: 3 are summoned", 3, 0, r => r.cloverCell = 1, Spin(RowTop));
            One("slot_clover", "used up", "The first line summons 3 and takes the clover away, the second one summons 1", 4, 0, r => r.cloverCell = 1, Spin(RowTop), Spin("111/023/240"));
            One("slot_clover", "2 lines", "Both lines run through the clover: 3 are summoned for each, then it is gone", 6, 0, r => r.cloverCell = 0, Spin("000/012/034"));
            One("slot_clover", "beside the line", "The line does not touch the clover: 1 is summoned", 1, 0, r => r.cloverCell = 7, Spin(RowTop));
            One("slot_clover", "new wave", "The clover lands on another cell", 0, 0, r => r.cloverCell = 0, Do(LabDo.Wave));
            One("slot_rebound_axis", "", "New wave: the first spin is free", 1, 0, null, Do(LabDo.Wave), Spin(RowTop));
            One("slot_powder_keg", "", "The spin misses, the zeros blow up by themselves, the drop hits", 1, 1, null, SpinDrop(Miss1, "11"));

            // Legendary
            One("slot_wildcard", "", "First spin: 1 mask into the bar. A line with a Joker summons 2", 2, 0, r => r.slot.jokerSpins = 1, Spin(JokerRow));
            One("slot_golden_lever", "", "5th winning line: golden banner, the hero arrives at level 3. The next one is level 1 again", 2, 0, r => r.leverLines = 4, Spin(RowTop), Spin(RowTop));
            One("slot_golden_lever", "2 lines", "Only the first line is the 5th one: a level 3 hero, then a level 1 hero", 2, 0, r => r.leverLines = 4, Spin("000/123/444"));
            One("slot_golden_crest", "", "New wave: the first two spins are free", 1, 0, null, Do(LabDo.Wave), Spin(RowTop), Spin(Miss1));

            // cards that steer the build
            One("slot_grand_ledger", "", "Every winning spin drops, not only the first one", 2, 2, null, SpinDrop(RowTop, "341"), SpinDrop(RowTop, "341"));
            One("slot_bounty", "", "The first sale turns SPIN to FREE, the second one does not add another", 1, 0, null, Spin("000/123/444"), Do(LabDo.Sell), Spin(RowTop), Do(LabDo.Sell));
            One("slot_blood_oath", "", "Sacrifice to a hero of the same kind: SAME HERO +3 XP", 1, 0, null, Spin("000/123/000"), Do(LabDo.Feed));
            One("slot_rally_horn", "", "The field takes 7 heroes, the counter shows it", 1, 0, null, Spin(RowTop));
            One("slot_royal_contract", "", "Pick a hero (the last one by itself): its first line summons 3, the next one 1", 4, 0, null, Do(LabDo.Contract), Spin("444/123/201"), Spin("444/123/201"));
            One("slot_lone_champion", "", "The field takes 4 heroes. Two sacrifices of 2 XP each give 6 in all", 1, 0, null, Spin("000/123/000"), Spin(RowTop), Do(LabDo.Feed), Do(LabDo.Feed));
            One("slot_militia", "", "The hero arrives at level 2", 1, 0, null, Spin(RowTop));

            // several cards at once
            Add("slot_twisted_bell slot_twin_cherries slot_copycap", "Mix: 3 rescues", "Bell misses, Cherries miss, Copycap hits: 3 names in a row", 1,
                "slot_twisted_bell slot_twin_cherries slot_copycap", null, Spin(Miss1, CherryMiss));
            Add("slot_magic_lamp slot_twisted_bell", "Mix: Bell and Lamp", "The Bell misses, the Lamp pushes a column", 1, "slot_twisted_bell slot_magic_lamp", null, Spin(Miss1, OneNudge));
            Add("slot_witch_torch slot_double_ledger", "Mix: Torch and Ledger", "Hit, the Torch hits again, both lines burst, the drop hits and bursts too", 3,
                "slot_witch_torch slot_double_ledger slot_double_ledger", null, SpinDrop(RowTop, "444213" + "313430" + "341"));
            Add("slot_golden_lever slot_x2 slot_wildcard", "Mix: golden X2 Joker", "One golden line summons 4 heroes at level 3", 4, "", r => { r.leverLines = 4; r.slot.jokerSpins = 1; }, Do(LabDo.X2), Spin(JokerRow));
            Add("slot_x2 slot_wildcard slot_resonant_anvil slot_echo_lantern slot_clover", "Mix: 12 at once", "Every extra copy on one line. Is the wait too long?", 12, "",
                r => { r.lastHitHero = 0; r.cloverCell = 3; r.slot.jokerSpins = 1; }, Do(LabDo.X2), Spin("120/0J0/304"));
            var ids = new List<string>(); foreach (var c in Db.Cards) ids.Add(c.id);
            Add(string.Join(" ", ids), "All cards owned", "The card icons at the sides of the field. Tap one for the list", 0, "", null);
        }
    }
}
