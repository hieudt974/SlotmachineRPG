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
                    // merge pairs: MERGE on, drag one hero onto its twin
                    foreach (var p in run.units)
                    {
                        var o = run.MergePartner(p);
                        if (o == null) continue;
                        if (!mergeMode) { mergeTool.onClick.Invoke(); ap.ShotOnce(tag + "_merge_mode"); return; }
                        BotDrag(BotScreen(p.pos), BotScreen(o.pos), tag + "_merge_drag");
                        ap.ShotOnce(tag + "_merged");
                        return;
                    }
                    if (mergeMode) { mergeTool.onClick.Invoke(); return; }
                    if (Tutorial.Active && run.tutorial && tutStep != TutDone && tutStep != TutFreeSpins && tutStep != TutW2Free) return;   // a forced step is handled by AutoPlay
                    var slot = run.slot;
                    bool free = !run.tutorial || tutStep == TutDone;
                    // once per run: move a hero to a free spot of the zone
                    if (free && !botMoved && run.units.Count > 0)
                    {
                        botMoved = true;
                        BotDrag(BotScreen(run.units[0].pos), BotScreen(new Vector2(Db.ZoneXMin + 0.5f, Db.ZoneYMin + 0.5f)), tag + "_dragging");
                        ap.ShotOnce(tag + "_moved");
                        return;
                    }
                    if (free && slot.hasBoard)
                    {
                        if (run.fangReady && slot.FangHint() >= 0) { cellBtn[slot.FangHint()].onClick.Invoke(); ap.ShotOnce(tag + "_fang"); return; }
                        if (slot.hintValid && run.nudgeCharges > 0) { arrowBtn[HintArrow()].onClick.Invoke(); ap.ShotOnce(tag + "_nudge"); return; }
                    }
                    // field full and no pair: sell the weakest hero to open the slot machine again
                    if (free && run.AtLimit && run.gold + Db.SellPrice(1) >= run.SpinCost && run.units.Count > 1)
                    {
                        var weak = run.units[0];
                        foreach (var p in run.units) if (p.tier < weak.tier) weak = p;
                        ap.ShotOnce(tag + "_full");
                        BotDrag(BotScreen(weak.pos), RectTransformUtility.WorldToScreenPoint(Game.I.cam, spinBtn.transform.position), tag + "_sell");
                        return;
                    }
                    if (run.CanAffordSpin && !run.AtLimit) { spinBtn.onClick.Invoke(); return; }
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
