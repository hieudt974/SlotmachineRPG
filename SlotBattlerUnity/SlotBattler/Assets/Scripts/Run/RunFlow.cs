using System.Collections.Generic;
using UnityEngine;
using UnityEngine.UI;

namespace SB
{
    /// Card pick, result screen, pause menu and the FTUE script of the first camp.
    public partial class RunController
    {
        RectTransform overlay;

        static Color RarityColor(Rarity r) => r == Rarity.Legendary ? Pal.Gold : r == Rarity.Epic ? Art.Hex("d77bff") : Pal.Cyan;
        static string RarityName(Rarity r) => r == Rarity.Legendary ? "LEGENDARY" : r == Rarity.Epic ? "EPIC" : "RARE";
        static string RarityFrame(Rarity r) => r == Rarity.Legendary ? "card_legendary" : r == Rarity.Epic ? "card_epic" : "card_rare";

        // ------------------------------------------------------------------ roguelike cards
        void ShowCards(bool afterElite)
        {
            phase = RunPhase.Cards;
            var offer = run.RollCards(afterElite);
            if (offer.Count == 0) { NextWave(); return; }
            BuildCardOverlay(offer);
        }

        void BuildCardOverlay(List<CardDef> offer)
        {
            if (overlay) Destroy(overlay.gameObject);
            overlay = UI.Rect(Game.I.popupLayer, "cardPick").Fill();
            UI.Solid(overlay, new Color(0.05f, 0.04f, 0.1f, 0.82f), true, "dim").Fill();
            var title = UI.Label(overlay, "PICK 1 CARD", 7, Pal.Gold, TextAnchor.MiddleCenter, true, true);
            title.C(0, 690, 1000, 110);
            var sub = UI.Label(overlay, "Cards last until the end of this Camp", 3, Pal.Cream, TextAnchor.MiddleCenter, false, true);
            sub.C(0, 600, 1000, 50);
            for (int i = 0; i < offer.Count; i++)
            {
                var def = offer[i];
                var row = UI.Btn(overlay, RarityFrame(def.rarity), null, () => PickCard(def));
                row.GetComponent<PressFx>().sfx = null;
                row.C(0, 380 - i * 310, 1000, 290);
                var well = UI.Panel(row.transform, "panel_inset", false, "well");
                well.LC(44, 0, 190, 190);
                UI.Img(well.transform, Art.Card(def.id)).C(0, 0, 160, 160);
                var name = UI.Label(row.transform, def.name, 4, RarityColor(def.rarity), TextAnchor.UpperLeft, true, true);
                name.wrap = false; name.TL(262, 44, 700, 60);
                var rar = UI.Label(row.transform, RarityName(def.rarity), 2, RarityColor(def.rarity), TextAnchor.UpperRight, true, true);
                rar.wrap = false; rar.TR(50, 50, 300, 40);
                var desc = UI.Label(row.transform, def.desc, 3, Color.white, TextAnchor.UpperLeft, false, true);
                desc.TL(262, 112, 690, 150);
                var rt = row.RT();
                float delay = 0.08f * i;
                rt.localScale = Vector3.zero;
                Tw.Delay(delay, () => { if (rt) Tw.PopIn(rt); });
            }
            if (run.rerollsLeft > 0)
            {
                var rb = UI.IconBtn(overlay, "btn_blue", "refresh", "Reroll (free)", () =>
                {
                    run.rerollsLeft--;
                    Sfx.Play("card_show");
                    BuildCardOverlay(run.PickCards(offer[0].rarity));
                }, 3, 60);
                rb.C(0, -590, 560, 110);
            }
            Sfx.Play("card_show");
            if (run.tutorial && run.wave == 1) Tutorial.Hint("After each wave you pick 1 card to power up!", 120);
        }

        void PickCard(CardDef def)
        {
            if (phase != RunPhase.Cards) return;
            Tutorial.Clear();
            var promoted = run.TakeCard(def);
            Sfx.Play("card_pick");
            if (overlay) Destroy(overlay.gameObject);
            if (promoted != null)
            {
                var loc = run.Find(promoted);
                EnsureView(promoted, loc);
                promoted.view.SetTier(promoted.tier);
                Vector2 pos = RunState.SlotPos(loc);
                Fx.Play("level_up", pos);
                Fx.Text(pos + new Vector2(0, 1.9f), Db.TierName[promoted.tier], Pal.Yellow, 3);
            }
            NextWave();
        }

        void ShowOwnedCards()
        {
            if (run.cards.Count == 0) return;
            Time.timeScale = 0f;
            var p = new Popup("YOUR CARDS", 1000, 1300);
            p.onClose = () => { if (!disposed) Time.timeScale = phase == RunPhase.Battle ? BattleScale : 1f; };
            var content = UI.Scroll(p.body, out var sr);
            sr.RT().Fill(0, 0, 0, 10);
            float y = 0;
            // group duplicates
            var seen = new Dictionary<string, int>();
            foreach (var c in run.cards) { seen.TryGetValue(c.def.id, out int n); seen[c.def.id] = n + 1; }
            foreach (var kv in seen)
            {
                var def = Db.Card(kv.Key);
                var row = UI.Panel(content, "panel_inset", false, "row");
                row.TopBar(y, 170, 6, 6);
                UI.Img(row.transform, Art.Card(def.id)).LC(20, 0, 120, 120);
                var name = UI.Label(row.transform, def.name + (kv.Value > 1 ? "  x" + kv.Value : ""), 3, RarityColor(def.rarity), TextAnchor.UpperLeft, true, true);
                name.wrap = false; name.TL(160, 14, 740, 50);
                UI.Label(row.transform, def.desc, 2, Color.white, TextAnchor.UpperLeft).TL(160, 66, 740, 100);
                y += 180;
            }
            UI.SetContentHeight(content, y);
        }

        // ------------------------------------------------------------------ result
        void ShowResult(bool won)
        {
            if (phase == RunPhase.Result) return;
            phase = RunPhase.Result;
            Time.timeScale = 1f;
            Tutorial.Clear();
            Popup.CloseAll();
            if (bview != null) { bview.Dispose(); bview = null; }
            bool firstClear = won && run.camp.index > Save.D.campCleared;
            Meta.ReportRun(run.camp.index, run.wavesCleared, won, run.goldEarned);
            Save.SetFlag("ftue_done");
            Sfx.Music(null);
            Sfx.Play(won ? "victory" : "defeat");
            if (won) Fx.Play("confetti", new Vector2(0, Game.I.CameraBottom + Game.I.ViewH * 0.45f), 2f);

            if (overlay) Destroy(overlay.gameObject);
            overlay = UI.Rect(Game.I.popupLayer, "result").Fill();
            UI.Solid(overlay, new Color(0.05f, 0.04f, 0.1f, 0.8f), true, "dim").Fill();
            var panel = UI.Panel(overlay, "panel_parchment", true, "panel");
            panel.C(0, 0, 900, 980);
            var band = UI.Panel(panel.transform, won ? "btn_yellow" : "btn_grey", false, "band");
            band.TC(0, -50, 760, 140);
            UI.Label(band.transform, won ? "VICTORY!" : "DEFEAT", 6, Color.white, TextAnchor.MiddleCenter, true, true).Fill(10, 14, 10, 6);
            UI.Label(panel.transform, "Camp " + run.camp.index + ": " + run.camp.name, 4, Pal.Ink, TextAnchor.MiddleCenter, true).TC(0, 120, 820, 60);

            int stars = Meta.Stars(run.camp.index);
            for (int i = 0; i < 3; i++)
            {
                var st = UI.Icon(panel.transform, i < stars ? "star_gold" : "star_silver", 120);
                st.TC((i - 1) * 150, 200, 120, 120);
                if (i >= stars) st.color = new Color(0.35f, 0.3f, 0.3f, 0.6f);
                else { var tr = st.transform; tr.localScale = Vector3.zero; Tw.Delay(0.25f + 0.2f * i, () => { if (tr) { Tw.PopIn(tr); Sfx.Play("coin"); } }); }
            }
            float y = 360;
            ResultLine(panel.transform, "swords", "Waves cleared", run.wavesCleared + "/" + run.camp.waves, ref y);
            ResultLine(panel.transform, "skull", "Enemies defeated", run.totalKills.ToString(), ref y);
            ResultLine(panel.transform, "gold", "Gold earned", "+" + UI.Num(run.goldEarned), ref y);
            string tip = won
                ? (firstClear ? "New Camp unlocked! Check the camp for rewards." : "You conquered this Camp again.")
                : "Tip: upgrade heroes and merge to higher tiers, then try again!";
            UI.Label(panel.transform, tip, 3, Pal.Brown, TextAnchor.MiddleCenter).TC(0, y + 10, 800, 110);
            var ok = UI.Btn(panel.transform, "btn_green", "BACK TO CAMP", () => Game.I.ShowHome(), 5);
            ok.BC(0, 50, 520, 150);
            Tw.PopIn(panel.transform);
        }

        void ResultLine(Transform parent, string icon, string label, string value, ref float y)
        {
            var row = UI.Panel(parent, "panel_inset", false, "line");
            row.TC(0, y, 780, 96);
            UI.Icon(row.transform, icon, 64).LC(20, 0, 64, 64);
            var l = UI.Label(row.transform, label, 3, Color.white, TextAnchor.MiddleLeft, false, true); l.wrap = false; l.Fill(104, 0, 200, 0);
            var v = UI.Label(row.transform, value, 4, Pal.Yellow, TextAnchor.MiddleRight, true, true); v.wrap = false; v.Fill(400, 0, 26, 0);
            y += 108;
        }

        // ------------------------------------------------------------------ pause
        void OpenPause()
        {
            if (phase == RunPhase.Result || phase == RunPhase.Cards) return;
            if (Tutorial.Active && run.tutorial && tutStep < TutDone) { /* allow pausing but keep the hint */ }
            Time.timeScale = 0f;
            var p = new Popup("PAUSED", 820, 840);
            p.onClose = () => { if (!disposed) Time.timeScale = phase == RunPhase.Battle ? BattleScale : 1f; };
            UI.Btn(p.body, "btn_green", "RESUME", p.Close, 5).TC(0, 30, 620, 130);
            Button sb = null, mb = null;
            sb = UI.Btn(p.body, "btn_blue", "", () => { Save.D.sfxOn = !Save.D.sfxOn; Save.Write(); sb.SetText("Sound: " + (Save.D.sfxOn ? "ON" : "OFF")); }, 4);
            sb.TC(0, 190, 620, 120); sb.SetText("Sound: " + (Save.D.sfxOn ? "ON" : "OFF"));
            mb = UI.Btn(p.body, "btn_blue", "", () => { Save.D.musicOn = !Save.D.musicOn; Save.Write(); Sfx.RefreshMusic(); mb.SetText("Music: " + (Save.D.musicOn ? "ON" : "OFF")); }, 4);
            mb.TC(0, 330, 620, 120); mb.SetText("Music: " + (Save.D.musicOn ? "ON" : "OFF"));
            UI.Label(p.body, "Giving up keeps the gold from waves already cleared.", 2, Pal.Light, TextAnchor.MiddleCenter).TC(0, 470, 700, 40);
            UI.Btn(p.body, "btn_red", "GIVE UP", () =>
            {
                p.onClose = null; p.Close();
                Time.timeScale = 1f;
                StopAllCoroutines(); spinning = false;
                ShowResult(false);
            }, 4).TC(0, 520, 620, 120);
        }

        // ------------------------------------------------------------------ FTUE (camp 1)
        const int TutSpin1 = 0, TutSpin2 = 1, TutFreeSpins = 2, TutToBattle = 3;
        const int TutW2Spin = 10, TutW2Nudge = 11, TutW2Free = 12;
        const int TutW3Spin = 20, TutW3Hold = 21, TutW3Respin = 22, TutDone = 99;
        const int TutMerge = 50;
        int tutStep = TutDone;
        bool tutMergeDone, tutMergePending;
        int tutResume;

        void TutorialOnReady()
        {
            if (!run.tutorial) return;
            if (run.wave == 1)
            {
                tutStep = TutSpin1;
                Tutorial.Message("Commander! Monsters are marching on the wall.\nSpin the Slot to summon heroes!", () =>
                    Tutorial.Point(spinBtn.RT(), "Tap SPIN (costs 3 gems).\n3 matching symbols in a line = 1 hero summoned!"));
            }
            else if (run.wave == 2)
            {
                tutStep = TutW2Spin;
                Tutorial.Point(spinBtn.RT(), "New wave, new gems! Spin again.");
            }
            else if (run.wave == 3)
            {
                tutStep = TutW3Spin;
                Tutorial.Point(spinBtn.RT(), "Spin, commander!");
            }
            else { tutStep = TutDone; TutorialCheckMerge(); }
        }

        void TutorialBeforeSpin()
        {
            if (!run.tutorial) return;
            if (tutStep == TutW2Spin) run.slot.forceNext = SlotForce.NudgeBoard;
            else if (tutStep == TutW3Spin) run.slot.forceNext = SlotForce.HoldBoard;
            else if (tutStep == TutW3Respin && run.slot.holdCol >= 0) run.slot.forceNext = SlotForce.Hit;
        }

        void TutorialAfterSpin(int hits)
        {
            if (!run.tutorial || phase != RunPhase.Ready) return;
            switch (tutStep)
            {
                case TutSpin1:
                    tutStep = TutSpin2;
                    Tutorial.Point(spinBtn.RT(), "Nice! Every line you hit sends that hero out.\nSpin once more!");
                    break;
                case TutSpin2:
                    tutStep = TutFreeSpins;
                    TutorialFreeSpins();
                    break;
                case TutFreeSpins:
                    TutorialFreeSpins();
                    break;
                case TutW2Spin:
                    if (run.slot.hintValid)
                    {
                        tutStep = TutW2Nudge;
                        Tutorial.Point(arrowBtn[HintArrow()].RT(), "So close! Tap an arrow to NUDGE a whole row/column by 1.\nThe first nudge is free, then each one costs 1 gem more.");
                    }
                    else { tutStep = TutW2Free; TutorialCheckMerge(); }
                    break;
                case TutW3Spin:
                {
                    int col = HoldColumnHint();
                    if (col >= 0)
                    {
                        tutStep = TutW3Hold;
                        Tutorial.Point(colBtn[col].RT(), "2 matching symbols! Tap the column to HOLD it,\nthen respin the other 2. One free hold per wave.");
                    }
                    else { tutStep = TutDone; TutorialCheckMerge(); }
                    break;
                }
                case TutW3Respin:
                    tutStep = TutDone;
                    Tutorial.Hint("Tip: DRAG heroes to swap places.\nDrag onto the SPIN button to SELL for gems.", 890);
                    Tw.Delay(6f, () => { if (!disposed && tutStep == TutDone && !tutMergePending) Tutorial.Clear(); });
                    break;
                default:
                    TutorialCheckMerge();
                    break;
            }
        }

        void TutorialFreeSpins()
        {
            if (run.gems < run.SpinCost)
            {
                tutStep = TutToBattle;
                Tutorial.Point(battleBtn.RT(), "Out of gems! Tap BATTLE to face the first wave.");
            }
            else Tutorial.Hint("Keep spinning until you run out of gems!", 900);
        }

        void TutorialAfterNudge(int hits)
        {
            if (!run.tutorial) return;
            if (tutStep == TutW2Nudge) tutStep = TutW2Free;
            TutorialCheckMerge();
        }

        void TutorialAfterHold()
        {
            if (!run.tutorial || tutStep != TutW3Hold) return;
            if (run.slot.holdCol < 0) return;
            tutStep = TutW3Respin;
            Tutorial.Point(spinBtn.RT(), "Column held! Now spin again.");
        }

        void TutorialAfterMerge()
        {
            if (!run.tutorial || tutStep != TutMerge) return;
            tutMergeDone = true; tutMergePending = false;
            tutStep = tutResume;
            Tutorial.Clear();
            UI.Toast("Merged! Higher-tier heroes are much stronger.");
            if (tutStep == TutFreeSpins && run.wave == 1) TutorialFreeSpins();
        }

        /// The first time two identical heroes are on the board, teach the double-tap merge.
        void TutorialCheckMerge()
        {
            if (!run.tutorial || tutMergeDone || tutMergePending || phase != RunPhase.Ready) return;
            if (tutStep != TutW2Free && tutStep != TutDone && tutStep != TutFreeSpins) return;
            foreach (var p in run.AllPieces())
            {
                if (run.MergePartner(p) == null) continue;
                tutMergePending = true;
                tutResume = tutStep; tutStep = TutMerge;
                Vector2 pos = RunState.SlotPos(run.Find(p));
                Tutorial.PointWorld(pos, 0.9f, "Two identical heroes! DOUBLE-TAP a hero\nto MERGE it to a higher tier.", false);
                return;
            }
        }

        /// Column to hold on a Hold Board: one that carries a symbol of the unfinished pair.
        int HoldColumnHint()
        {
            var b = run.slot.board;
            for (int l = 3; l < 8; l++)
            {
                var L = SlotMachine.Lines[l];
                for (int skip = 0; skip < 3; skip++)
                {
                    int a = b[L[(skip + 1) % 3]], c = b[L[(skip + 2) % 3]];
                    if (a != c || a == SlotMachine.Joker) continue;
                    int col = L[(skip + 1) % 3] % 3;
                    if (run.slot.CanHold(col)) return col;
                    col = L[(skip + 2) % 3] % 3;
                    if (run.slot.CanHold(col)) return col;
                }
            }
            return -1;
        }

        void TutorialOnBattle()
        {
            if (!run.tutorial || run.wave != 1) return;
            Tutorial.Hint("Heroes fight on their own. Full yellow bar = skill!\nDo not let enemies reach the wall.", 1390);
            Tw.Delay(6f, () => { if (!disposed && phase == RunPhase.Battle) Tutorial.Clear(); });
        }
    }
}
