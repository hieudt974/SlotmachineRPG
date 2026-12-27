using System.Collections.Generic;
using UnityEngine;
using UnityEngine.UI;

namespace SB
{
    /// Every kind of spin the reels present in their own way. Each result of the slot machine is exactly one of them.
    public enum SlotCase
    {
        NearMiss, JokerTease,                                   // no line, but reels 1-2 promise one
        LateRow, LateDiagonal, LastColumn,                      // one line, completed by the last reel
        TwoLines, ManyLines, LockedColumn,                      // big wins; locked: a column of reel 1-2 already paid
        FastHit, PlainMiss,                                     // never a slow last reel
    }

    /// Slot test scene (Assets/Scenes/SlotTest.unity, menu SlotBattler > Open slot test scene).
    /// The real RunController with its real slot panel, spinning for ever: gold, nudges, bombs and room on the field never
    /// run out, and there is no battle. REAL ODDS spins like a run does (dice, pity, pause between two slow reels);
    /// every other button lands on a random board of its case and always plays that case in full.
    /// SPIN repeats the chosen mode, AUTO keeps spinning. The save is read but never written.
    public class SlotSandbox : MonoBehaviour
    {
        public const string SceneName = "SlotTest";
        public static SlotSandbox I;
        public static readonly int Cases = System.Enum.GetValues(typeof(SlotCase)).Length;

        const int RealOdds = -1, InTurn = -2;
        const float AutoGap = 0.7f;                             // time to look at the result before the next automatic spin

        static readonly string[] Names =
        {
            "NEAR MISS", "JOKER TEASE", "LAST REEL ROW", "LAST REEL DIAG", "LAST COLUMN",
            "2 LINES", "3+ LINES", "LOCKED COLUMN", "FAST HIT", "PLAIN MISS",
        };

        RunController run;
        int mode = RealOdds, turn;
        bool auto, wasSpinning, forced;
        float idleSince;
        SlotCase now;
        PixelLabel title, last, stats;
        readonly Dictionary<int, Button> modeBtns = new Dictionary<int, Button>();
        // what the real odds gave so far
        readonly int[] seen = new int[Cases], slow = new int[Cases];

        public static void Begin()
        {
            UI.Rect(Game.I.screenLayer, "SlotSandbox").Fill().gameObject.AddComponent<SlotSandbox>();
        }

        void Awake()
        {
            I = this;
            Save.persist = false;                               // the player's team is on the reels, but nothing is saved
            foreach (var f in new[] { "ftue_done", "tut_bomb", "tut_sacrifice" }) Save.SetFlag(f);
            run = Game.I.run = new GameObject("Run").AddComponent<RunController>();
            run.Begin(Db.BombUnlockCamp);
            run.TestSetup(Spin, () => { auto = !auto; Refresh(); });
            transform.SetAsLastSibling();
            BuildHud();
            Refresh();
        }

        void OnDestroy() { if (I == this) { I = null; Save.persist = !AutoPlay.Enabled; } }

        // ------------------------------------------------------------------ hud
        void BuildHud()
        {
            gameObject.AddComponent<FieldSkin>();
            var top = UI.Panel(transform, "panel_dark", true, "top");
            top.TopBar(0, 150);
            title = UI.Label(top.transform, "", 3, Pal.Yellow, TextAnchor.MiddleLeft, true, true).TL(28, 12, 500, 44);
            last = UI.Label(top.transform, "", 3, Color.white, TextAnchor.MiddleRight, true, true).TR(28, 12, 540, 44);
            stats = UI.Label(top.transform, "", 2, Pal.Cream, TextAnchor.UpperLeft, false, true).TL(28, 60, 1024, 80);
            title.wrap = last.wrap = false;

            // two columns over the borders of the field, where no hero lands
            ModeBtn(RealOdds, 0, 0, "REAL\nODDS");
            ModeBtn(InTurn, 1, 0, "ALL IN\nTURN");
            for (int i = 0; i < Cases; i++)
            {
                var b = Sample((SlotCase)i);
                int chance = b == null ? 0 : RunController.SpotlightChance(Look(b));
                ModeBtn(i, i / 5, i % 5 + 1, Names[i].Replace("LAST REEL", "LAST\nREEL") + "\n" + (chance > 0 ? chance + "%" : "fast"));
            }
        }

        void ModeBtn(int m, int col, int row, string text)
        {
            var b = UI.Btn(transform, "btn_blue", text, () => { mode = m; Refresh(); Spin(); }, 2);
            if (col == 0) b.TL(6, 158 + row * 116, 152, 110); else b.TR(6, 158 + row * 116, 152, 110);
            modeBtns[m] = b;
        }

        void Refresh()
        {
            foreach (var kv in modeBtns) kv.Value.image.sprite = FieldSkin.Panel(kv.Key == mode ? "btn_yellow" : kv.Key < 0 ? "btn_green" : "btn_blue");
            title.text = mode == RealOdds ? "REAL ODDS" : mode == InTurn ? "ALL IN TURN" : Names[mode];
            run.TestAutoLook(auto);
            int n = 0, hits = 0, slows = 0; string slowOf = "";
            for (int i = 0; i < Cases; i++)
            {
                n += seen[i]; slows += slow[i];
                if ((SlotCase)i != SlotCase.NearMiss && (SlotCase)i != SlotCase.JokerTease && (SlotCase)i != SlotCase.PlainMiss) hits += seen[i];
                if (slow[i] > 0) slowOf += "   " + Names[i].ToLowerInvariant() + " " + slow[i] + "/" + seen[i];
            }
            stats.text = n == 0 ? "Tap a case to play it. SPIN repeats it, AUTO keeps going. % = chance of the slow reel in a real run."
                : "Real odds: " + n + " spins, " + Mathf.RoundToInt(100f * hits / n) + "% hit, " + slows + " slow reels (" + Mathf.RoundToInt(100f * slows / n) + "%)\n" + (slows > 0 ? "Slow:" + slowOf : "");
        }

        // ------------------------------------------------------------------ boards
        /// The board as the first step of a spin without cards.
        public static SlotStep Look(int[] b)
        {
            var st = new SlotStep { kind = StepKind.Spin, board = b, hits = new List<LineHit>() };
            for (int l = 0; l < SlotMachine.Lines.Length; l++)
            {
                int h = SlotMachine.LineHero(b, l);
                if (h >= 0) st.hits.Add(new LineHit { line = l, hero = h, level = 1, count = 1 });
            }
            return st;
        }

        public static SlotCase CaseOf(SlotStep st)
        {
            int n = st.hits.Count;
            if (RunController.SpotlightChance(st) == 0) return n == 0 ? SlotCase.PlainMiss : SlotCase.FastHit;
            if (n == 0)
            {
                for (int i = 0; i < 9; i++) if (i % 3 < 2 && st.board[i] == SlotMachine.Joker) return SlotCase.JokerTease;
                return SlotCase.NearMiss;
            }
            if (st.hits.Exists(h => h.line < 2)) return SlotCase.LockedColumn;
            if (n > 1) return n == 2 ? SlotCase.TwoLines : SlotCase.ManyLines;
            int line = st.hits[0].line;
            return line == 2 ? SlotCase.LastColumn : line < 6 ? SlotCase.LateRow : SlotCase.LateDiagonal;
        }

        /// A board of this case, rolled with the odds of the real reels until one fits.
        int[] Sample(SlotCase c)
        {
            for (int i = 0; i < 200000; i++)
            {
                var b = run.run.slot.RollBoard();
                if (CaseOf(Look(b)) == c) return b;
            }
            return null;
        }

        // ------------------------------------------------------------------ spinning
        void Spin()
        {
            if (!run.TestIdle) return;
            run.TestRefill();
            int c = mode == InTurn ? turn++ % Cases : mode;
            int[] board = null;
            if (c >= 0 && (board = Sample((SlotCase)c)) == null)
            {
                UI.Toast("The rules never give: " + Names[c]); auto = false; Refresh();
                return;
            }
            if (!run.TestSpin(board)) return;
            forced = board != null;
            now = CaseOf(Look(run.run.slot.board));
            wasSpinning = true;
            last.text = "";
            if (mode == InTurn) title.text = (c + 1) + "/" + Cases + "  " + Names[c];
        }

        void Update()
        {
            if (!run.TestIdle) { idleSince = Time.unscaledTime; return; }
            if (wasSpinning)
            {
                wasSpinning = false;
                bool s = run.TestWasSlow;
                last.text = Names[(int)now] + (s ? " - SLOW" : " - fast");
                last.color = s ? Pal.Yellow : Color.white;
                if (!forced) { seen[(int)now]++; if (s) slow[(int)now]++; Refresh(); }
            }
            float idle = Time.unscaledTime - idleSince;
            if (idle > AutoGap) run.TestRefill();
            if (auto && idle > AutoGap) Spin();
        }

        // ------------------------------------------------------------------ AutoPlay
        int botStage; bool botSpun, botShot; float botT; int botHeroes;

        /// SB_AUTOPLAY_SCENE=SlotTest: every case once with pictures and checks, then AUTO with the real odds.
        public bool BotStep(AutoPlay ap)
        {
            float t = Time.realtimeSinceStartup;
            void Check(string what, bool ok) { ap.Log(what + ": " + (ok ? "ok" : "FAILED")); if (!ok) AutoPlay.Errors++; }
            if (botStage < Cases)
            {
                var c = (SlotCase)botStage;
                if (!botSpun)
                {
                    if (!run.TestIdle) return false;
                    if (botStage == 0) ap.Shot("slot_start");
                    run.TestRefill();
                    botHeroes = run.run.units.Count;
                    modeBtns[botStage].onClick.Invoke();
                    botSpun = true; botShot = false; botT = t;
                    return false;
                }
                bool slowCase = c != SlotCase.FastHit && c != SlotCase.PlainMiss;
                if (slowCase && !botShot && t - botT > 1.6f) { botShot = true; ap.Shot(c + "_waiting"); }
                if (!run.TestIdle || wasSpinning) return false;
                ap.Shot(c + "_done");
                int lines = Look(run.run.slot.board).hits.Count;
                Check(c + ": right case, slow reel " + run.TestWasSlow + ", " + lines + " lines, " + (t - botT).ToString("0.0") + "s",
                    now == c && run.TestWasSlow == slowCase && t - botT > (slowCase ? 3f : 0.3f) && (slowCase || t - botT < 3f));
                Check(c + ": one hero for each line", run.run.units.Count - botHeroes == lines);
                botStage++; botSpun = false;
                return false;
            }
            if (botStage == Cases) { modeBtns[RealOdds].onClick.Invoke(); run.TestAutoTap(); botT = t; botStage++; return false; }
            int n = 0; foreach (int s in seen) n += s;
            if (n < 40 && t - botT < 200f) return false;
            ap.Shot("real_odds");
            Check("AUTO never stops: " + n + " spins, wave " + run.run.wave + ", gold " + run.run.gold + ", heroes " + run.run.units.Count, n >= 40);
            ap.Log(stats.text);
            return true;
        }
    }

    /// What the slot test scene needs from the run: the same spin as in a run, with a purse and a field that never fill up.
    public partial class RunController
    {
        public bool TestIdle => phase == RunPhase.Ready && !spinning && !sellMode && !bombMode && !dragging && downPiece == null && Popup.open.Count == 0 && !CutIn.On;
        /// The last spin had the slow last reel.
        public bool TestWasSlow => lastSpotlight == run.slot.spinsThisRun;

        public void TestSetup(System.Action spin, System.Action toggleAuto)
        {
            topBar.gameObject.SetActive(false);
            foreach (var b in new[] { spinBtn, leverImg.GetComponent<Button>(), battleBtn }) b.onClick.RemoveAllListeners();
            // the SPIN button also stops the bomb mode, as in a run
            UnityEngine.Events.UnityAction tap = () => { if (bombMode) { bombMode = false; RefreshSlotUI(true); } spin(); };
            spinBtn.onClick.AddListener(tap);
            leverImg.GetComponent<Button>().onClick.AddListener(tap);
            battleBtn.onClick.AddListener(() => toggleAuto());
        }

        public void TestAutoLook(bool on)
        {
            battleBtn.SetText(on ? "STOP" : "AUTO");
            battleBtn.image.sprite = FieldSkin.Panel(on ? "btn_red" : "btn_yellow");
        }

        public void TestAutoTap() => battleBtn.onClick.Invoke();

        /// Out of gold: the next wave begins, with its income, prices and pity. Too many heroes: the oldest ones leave.
        /// The Nudge of the machine and the bomb come back after every use.
        public void TestRefill()
        {
            bool broke = !run.CanAffordSpin, full = run.OverLimit;
            if (full)
                while (run.units.Count > run.unitLimit / 2)
                {
                    var p = run.units[0];
                    run.units.RemoveAt(0);
                    Fx.Play("smoke_poof", p.pos + new Vector2(0, 0.5f), 0.7f);
                    if (p.view != null) { p.view.Destroy(); p.view = null; }
                }
            if (broke) { run.wave = run.wave % run.camp.waves + 1; run.BeginWave(); }
            bool tools = run.nudgeCharges < 1 || run.bombCharges < 1;
            run.nudgeCharges = Mathf.Max(1, run.nudgeCharges); run.bombCharges = Mathf.Max(1, run.bombCharges);
            if (full || broke || tools) RefreshSlotUI();
        }

        /// One spin through the normal button. With a board it lands there and shows the slow reel whenever its rules allow one.
        public bool TestSpin(int[] board)
        {
            int before = run.slot.spinsThisRun;
            run.slot.forcedBoard = board;
            spotlightAlways = board != null;
            OnSpinButton();
            run.slot.forcedBoard = null;      // when the button refused the spin
            return run.slot.spinsThisRun != before;
        }
    }
}
