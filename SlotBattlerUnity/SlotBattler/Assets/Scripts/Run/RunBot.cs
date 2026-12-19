using UnityEngine;
using UnityEngine.UI;

namespace SB
{
    /// Bot hooks for AutoPlay: plays the run through the same buttons and board input a player uses.
    public partial class RunController
    {
        int botShotWave = -1, botBattleShots;
        float botBattleT;
        AutoPlay botAp;      // set while AutoPlay drives the run (screenshots of slot effects)

        Vector2 BotScreen(Loc l) => Game.I.cam.WorldToScreenPoint(RunState.SlotPos(l) + new Vector2(0, 0.6f));

        public void BotStep(AutoPlay ap)
        {
            botAp = ap;
            switch (phase)
            {
                case RunPhase.Ready:
                {
                    if (spinning) return;
                    if (run.wave == 1) ap.ShotOnce("run" + run.camp.index + "_ready_start");
                    // merge pairs with a double tap
                    foreach (var p in run.AllPieces())
                    {
                        if (run.MergePartner(p) == null) continue;
                        ap.ShotOnce("run" + run.camp.index + "_merge_hint");
                        var sp = BotScreen(run.Find(p));
                        BoardDown(sp); BoardUp(sp); BoardDown(sp); BoardUp(sp);
                        ap.ShotOnce("run" + run.camp.index + "_merged");
                        return;
                    }
                    // drag bench heroes onto free field slots
                    for (int b = 0; b < run.bench.Length; b++)
                    {
                        if (run.bench[b] == null) continue;
                        for (int f = 0; f < run.field.Length; f++)
                        {
                            if (run.field[f] != null) continue;
                            Vector2 a = BotScreen(new Loc(true, b)), to = BotScreen(new Loc(false, f));
                            BoardDown(a); BoardDrag(a + new Vector2(60, 60)); BoardDrag(to);
                            ap.ShotOnce("run" + run.camp.index + "_dragging");
                            BoardUp(to);
                            return;
                        }
                    }
                    if (Tutorial.Active && run.tutorial && tutStep != TutMerge && tutStep != TutDone && tutStep != TutFreeSpins && tutStep != TutW2Free) return;   // a forced step is handled by AutoPlay
                    if (run.gems >= run.SpinCost)
                    {
                        if (!run.tutorial && run.slot.hasBoard && run.holdsUsed == 0 && run.slot.holdCol < 0)
                        {
                            int col = HoldColumnHint();
                            if (col >= 0) { colBtn[col].onClick.Invoke(); ap.ShotOnce("run" + run.camp.index + "_hold"); }
                        }
                        spinBtn.onClick.Invoke();
                        return;
                    }
                    if (run.slot.hintValid && run.NudgeCost == 0) { arrowBtn[HintArrow()].onClick.Invoke(); return; }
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
                        ap.Log("camp " + run.camp.index + " wave " + run.wave + " cleared, wall " + run.wallHp + ", pieces " + (run.FieldCount + run.BenchCount));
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
