using UnityEngine;
using UnityEngine.UI;

namespace SB
{
    /// Bot hooks for AutoPlay: plays the run through the same buttons and board input a player uses.
    public partial class RunController
    {
        int botShotWave = -1, botBattleShots;
        float botBattleT;
        bool botMoved;
        AutoPlay botAp;      // set while AutoPlay drives the run (screenshots of slot effects)

        Vector2 BotScreen(Vector2 world) => Game.I.cam.WorldToScreenPoint(world + new Vector2(0, 0.6f));

        void BotDrag(Vector2 from, Vector2 to, string shot)
        {
            BoardDown(from); BoardDrag(from + new Vector2(60, 60)); BoardDrag(to);
            if (shot != null) botAp.ShotOnce(shot);
            BoardUp(to);
        }

        /// Taps the speed button: a new profile must be able to switch to x2 in camp 1.
        public bool BotSpeedCheck()
        {
            speedBtn.onClick.Invoke();
            return Save.D.speed2 && BattleScale == 2f * Game.DevSpeed && speedBtn.LabelOf().text == "x2";
        }

        /// The symbol with the most copies on the reels.
        int BotBombCell()
        {
            int best = 0, bn = 0;
            for (int i = 0; i < 9; i++) { int n = 0; foreach (int s in run.slot.board) if (s == run.slot.board[i]) n++; if (n > bn) { bn = n; best = i; } }
            return best;
        }

        public void BotStep(AutoPlay ap)
        {
            botAp = ap;
            switch (phase)
            {
                case RunPhase.Ready:
                {
                    if (spinning) return;
                    string tag = "run" + run.camp.index;
                    if (run.wave == 1) ap.ShotOnce(tag + "_ready_start");
                    if (run.units.Count == run.unitLimit) ap.ShotOnce(tag + "_at_limit"); else if (run.OverLimit) ap.ShotOnce(tag + "_over_limit");
                    if (AutoPlay.Quick && !run.tutorial && run.units.Count > 0)
                    {
                        int to = run.camp.waves == 8 ? (run.wave == 3 ? 4 : run.wave == 5 ? 8 : 0) : run.wave == 3 ? 5 : run.wave == 6 ? 10 : run.wave == 11 && run.camp.waves == 15 ? 15 : 0;
                        if (to > run.wave)
                        {
                            run.wave = to;
                            for (int d = 0; d < 5; d++) if (!run.units.Exists(x => x.deckIdx == d)) run.PlaceNew(d);
                            foreach (var p in run.units) { p.xp = Mathf.Max(p.xp, Db.XpFor(to >= 15 || to == 8 ? 15 : to >= 10 ? 10 : 5)); while (p.NeedsPick) p.picks.Add(run.Rand(2)); }
                            RefreshHud(); RefreshBoard(); RefreshSlotUI();
                            return;
                        }
                    }
                    if (bombMode) { cellBtn[BotBombCell()].onClick.Invoke(); return; }
                    // feed: twins at once, anybody when the field is full
                    if (run.units.Count > 1 && (tutStep == TutMerge || !Tutorial.Active))
                    {
                        // raise one hero to its third form, then the next one
                        HeroPiece top = null;
                        foreach (var p in run.units) if (p.level < 10 && (top == null || p.level > top.level)) top = p;
                        if (top == null || top.level < 2) foreach (var p in run.units) if (p.level >= 10 && p.level < Db.MaxLevel && run.units.Count > 5) top = p;
                        if (top == null) top = run.units[0];
                        HeroPiece v = null;
                        foreach (var p in run.units) if (p != top && p.deckIdx == top.deckIdx && run.units.Count > 3) v = p;
                        if (v == null && (run.OverLimit || tutStep == TutMerge)) foreach (var p in run.units) if (p != top && (v == null || p.level < v.level)) v = p;
                        if (v != null && run.CanAbsorb(v, top))
                        {
                            BotDrag(BotScreen(v.pos), BotScreen(top.pos), tag + "_absorb_drag");
                            ap.ShotOnce(tag + "_absorbed");
                            return;
                        }
                    }
                    if (Tutorial.Active && run.tutorial && tutStep != TutDone && tutStep != TutFreeSpins && tutStep != TutW2Free) return;   // a forced step is handled by AutoPlay
                    var slot = run.slot;
                    bool free = !run.tutorial || tutStep == TutDone;
                    // once per run: move a hero to a free spot of the zone, then look at its sheet
                    if (free && !botMoved && run.units.Count > 0)
                    {
                        botMoved = true;
                        BotDrag(BotScreen(run.units[0].pos), BotScreen(new Vector2(Db.ZoneXMin + 0.5f, Db.ZoneYMin + 0.5f)), tag + "_dragging");
                        ap.ShotOnce(tag + "_moved");
                        ShowUnit(run.units[0]);
                        return;
                    }
                    if (free && slot.hasBoard)
                    {
                        if (run.fangReady && slot.FangHint() >= 0) { cellBtn[slot.FangHint()].onClick.Invoke(); ap.ShotOnce(tag + "_fang"); return; }
                        if (slot.hintValid && run.nudgeCharges > 0) { arrowBtn[slot.hintIndex].onClick.Invoke(); ap.ShotOnce(tag + "_nudge"); return; }
                        if (run.bombCharges > 0 && !run.CanAffordSpin) { bombTool.onClick.Invoke(); ap.ShotOnce(tag + "_bomb_mode"); return; }
                    }
                    if (run.CanAffordSpin && !run.OverLimit) { spinBtn.onClick.Invoke(); return; }
                    if (botShotWave != run.wave && (run.wave <= 3 || run.wave % 5 == 0)) { botShotWave = run.wave; ap.Shot("run" + run.camp.index + "_w" + run.wave + "_ready_end"); }
                    botBattleShots = 0; botBattleT = Time.realtimeSinceStartup;
                    battleBtn.onClick.Invoke();
                    break;
                }
                case RunPhase.Battle:
                {
                    bool key = run.wave == 1 || run.wave % 5 == 0 || run.wave == run.camp.waves;
                    float el = Time.realtimeSinceStartup - botBattleT;
                    if (key && botBattleShots < 5 && el > 0.7f + botBattleShots * 1.2f)
                    {
                        botBattleShots++;
                        ap.Shot("run" + run.camp.index + "_w" + run.wave + "_battle" + botBattleShots);
                    }
                    break;
                }
                case RunPhase.WaveEnd:
                {
                    if (run.wave != 1 && run.wave != 5) break;
                    if (botBattleShots < 10) { botBattleShots = 10; botBattleT = Time.realtimeSinceStartup; ap.Shot("run" + run.camp.index + "_w" + run.wave + "_end_wait"); }
                    else if (botBattleShots == 10 && Time.realtimeSinceStartup - botBattleT > 1.3f) { botBattleShots = 11; ap.Shot("run" + run.camp.index + "_w" + run.wave + "_end_home"); }
                    break;
                }
                case RunPhase.Cards:
                {
                    if (!overlay) return;
                    if (run.wave == 1 || run.wave == 5) ap.ShotOnce("run" + run.camp.index + "_w" + run.wave + "_cards");
                    var btns = overlay.GetComponentsInChildren<Button>();
                    if (btns.Length > 0)
                    {
                        ap.Log("camp " + run.camp.index + " wave " + run.wave + " cleared, wall " + run.wallHp + ", gold " + run.gold + ", heroes " + run.units.Count);
                        btns[0].onClick.Invoke();
                    }
                    break;
                }
                case RunPhase.Result:
                {
                    if (!overlay) return;
                    if (ap.ShotOnce("run" + run.camp.index + "_result_" + run.wavesCleared)) { ap.Log("camp " + run.camp.index + " result: waves " + run.wavesCleared + "/" + run.camp.waves + " wall " + run.wallHp + " gold " + run.goldEarned); return; }
                    var btns = overlay.GetComponentsInChildren<Button>();
                    if (btns.Length > 0) btns[btns.Length - 1].onClick.Invoke();
                    break;
                }
            }
        }
    }
}
