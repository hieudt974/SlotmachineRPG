using System.Collections.Generic;
using UnityEngine;
using UnityEngine.UI;

namespace SB
{
    /// Card pick, result screen, pause menu and the FTUE script of the first camp.
    public partial class RunController
    {
        RectTransform overlay;

        static Color RarityColor(Rarity r) => r == Rarity.Legendary ? Pal.Gold : r == Rarity.Rare ? Art.Hex("d77bff") : r == Rarity.Uncommon ? Pal.Cyan : Pal.Light;
        static string RarityName(Rarity r) => r == Rarity.Legendary ? "LEGENDARY" : r == Rarity.Rare ? "RARE" : r == Rarity.Uncommon ? "UNCOMMON" : "COMMON";
        static string RarityFrame(Rarity r) => r == Rarity.Legendary ? "card_legendary" : r == Rarity.Rare ? "card_epic" : r == Rarity.Uncommon ? "card_rare" : "card_common";

        public static Sprite Relic(CardDef card, bool small = false)
        {
            string key = "Field/" + (small ? "small_" : "") + card.art;
            return Art.Has("Cards/" + key) ? Art.Card(key) : Art.Card(card.id);
        }

        static void RarityMarks(Transform row, Rarity rarity, float x, float y, int size)
        {
            for (int i = 0; i <= (int)rarity; i++)
                UI.Solid(row, RarityColor(rarity), false, "rarity").TR(x + i * (size + 4), y, size, size + 3);
        }

        // ------------------------------------------------------------------ roguelike cards
        void ShowCards(bool afterElite)
        {
            phase = RunPhase.Cards;
            var offer = run.RollCards(afterElite);
            if (offer.Count == 0) { NextWave(); return; }
            BuildCardOverlay(offer, afterElite);
        }

        List<CardDef> botOffer;   // the cards on screen, for the auto-play bot
        void BuildCardOverlay(List<CardDef> offer, bool afterElite)
        {
            botOffer = offer;
            if (overlay) Destroy(overlay.gameObject);
            overlay = UI.Rect(Game.I.popupLayer, "cardPick").Fill();
            overlay.gameObject.AddComponent<FieldSkin>();
            UI.Solid(overlay, new Color(0.05f, 0.04f, 0.1f, 0.82f), true, "dim").Fill();
            var title = UI.Label(overlay, "BUY 1 CARD", 7, Pal.Gold, TextAnchor.MiddleCenter, true, true);
            title.C(0, 690, 1000, 110);
            var sub = UI.Label(overlay, "Cards change your slot machine until the end of this Camp", 3, Pal.Cream, TextAnchor.MiddleCenter, false, true);
            sub.C(0, 600, 1000, 50);
            for (int i = 0; i < offer.Count; i++)
            {
                var def = offer[i];
                var row = UI.Btn(overlay, RarityFrame(def.rarity), null, () => BuyCard(def));
                row.GetComponent<PressFx>().sfx = null;
                row.C(0, 380 - i * 310, 1000, 290);
                var well = UI.Panel(row.transform, "panel_inset", false, "well");
                well.TL(44, 24, 180, 180);
                UI.Img(well.transform, Relic(def)).C(0, 0, 160, 160);
                bool canBuy = run.CanBuy(def);
                var price = UI.Label(row.transform, Db.CardPrice(def).ToString(), 4, canBuy ? Color.white : Pal.Red, TextAnchor.MiddleRight, true, true);
                price.wrap = false; price.TL(64, 208, 64, 56);
                UI.Icon(row.transform, "essence", 52).TL(136, 210, 52, 52);
                var name = UI.Label(row.transform, def.name, 4, RarityColor(def.rarity), TextAnchor.UpperLeft, true, true);
                name.wrap = false; name.TL(262, 38, 500, 60);
                if (name.PreferredWidth() > 500) name.scale = 3;
                var rar = UI.Label(row.transform, RarityName(def.rarity), 2, RarityColor(def.rarity), TextAnchor.UpperRight, true, true);
                rar.wrap = false; rar.TR(46, 40, 184, 40);
                RarityMarks(row.transform, def.rarity, 46, 79, 10);
                var desc = UI.Label(row.transform, def.desc, 3, Color.white, TextAnchor.UpperLeft, false, true);
                desc.TL(262, 112, 690, 150);
                var rt = row.RT();
                float delay = 0.08f * i;
                rt.localScale = Vector3.zero;
                Tw.Delay(delay, () => { if (rt) Tw.PopIn(rt); });
            }
            // rerolling the offer costs Essence, more each time (see Db.RerollCostAt)
            var purse = UI.Rect(overlay, "essence").C(0, -500, 300, 60);
            UI.Icon(purse, "essence", 56).C(-44, 0, 56, 56);
            var have = UI.Label(purse, run.essence.ToString(), 4, Pal.Essence, TextAnchor.MiddleLeft, true, true);
            have.wrap = false; have.C(54, 0, 120, 56);
            var rb = UI.IconBtn(overlay, run.CanReroll ? "btn_blue" : "btn_grey", "refresh", "", () =>
            {
                if (!run.CanReroll) { UI.Toast("Not enough Essence"); Sfx.Play("error"); return; }
                var next = run.Reroll(afterElite);
                RefreshPurse();
                Sfx.Play("card_show");
                if (next.Count > 0) BuildCardOverlay(next, afterElite);
            }, 3, 60);
            rb.C(-165, -600, 460, 110);
            var rl = UI.Label(rb.transform, "REROLL", 4, Color.white, TextAnchor.MiddleLeft, true, true);
            rl.wrap = false; rl.LC(92, 4, 200, 60);
            var rc = UI.Label(rb.transform, run.RerollCost.ToString(), 4, run.CanReroll ? Color.white : Pal.Red, TextAnchor.MiddleRight, true, true);
            rc.wrap = false; rc.RC(80, 4, 70, 60);
            UI.Icon(rb.transform, "essence", 56).RC(18, 4, 56, 56);
            // no card this time: the Essence is saved for a better offer
            var skip = UI.Btn(overlay, "btn_yellow", "SKIP", () => { if (phase != RunPhase.Cards) return; Tutorial.Clear(); if (overlay) Destroy(overlay.gameObject); NextWave(); }, 4);
            skip.C(245, -600, 300, 110);
            Sfx.Play("card_show");
            if (run.tutorial && run.wave == 1) Tutorial.Hint("Buy a card with Essence, or save it!", 120);
        }

        void BuyCard(CardDef def)
        {
            if (phase != RunPhase.Cards) return;
            if (!run.BuyCard(def)) { UI.Toast("Not enough Essence"); Sfx.Play("error"); return; }
            Tutorial.Clear();
            RefreshPurse();
            Sfx.Play("card_pick");
            if (overlay) Destroy(overlay.gameObject);
            if (def.id == "slot_old_crown")
            {
                PickHeroPopup("OLD CROWN", "Its symbol shows up 5% more often", h => run.favoredHero = h, () => { if (!disposed && phase == RunPhase.Cards) NextWave(); });
                return;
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
            foreach (var c in run.cards)
            {
                var def = c.def;
                var row = UI.Panel(content, RarityFrame(def.rarity), false, "row");
                row.TopBar(y, 170, 6, 6);
                RarityMarks(row.transform, def.rarity, 35, 26, 12);
                UI.Img(row.transform, Relic(def)).LC(20, 0, 120, 120);
                var name = UI.Label(row.transform, def.name, 3, RarityColor(def.rarity), TextAnchor.UpperLeft, true, true);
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
            overlay.gameObject.AddComponent<FieldSkin>();
            UI.Solid(overlay, new Color(0.05f, 0.04f, 0.1f, 0.8f), true, "dim").Fill();
            var panel = UI.Panel(overlay, "panel_parchment", true, "panel");
            panel.C(0, 0, 900, 980);
            var band = UI.Img(panel.transform, FieldSkin.Panel(won ? "victory" : "defeat"), false, "band");
            band.TC(0, -50, 760, 140);
            UI.Label(band.transform, won ? "VICTORY!" : "DEFEAT", 6, Color.white, TextAnchor.MiddleCenter, true, true).Fill(10, 14, 10, 6);
            UI.Label(panel.transform, "Camp " + run.camp.index + ": " + run.camp.name, 4, Pal.Ink, TextAnchor.MiddleCenter, true).TC(0, 120, 820, 60);

            int stars = Meta.Stars(run.camp.index);
            for (int i = 0; i < 3; i++)
            {
                UI.Panel(panel.transform, "panel_inset", false, "socket").TC((i - 1) * 150, 194, 132, 132);
                var st = UI.Icon(panel.transform, i < stars ? "star_gold" : "star_silver", 120);
                st.TC((i - 1) * 150, 200, 120, 120);
                if (i >= stars) st.color = new Color(0.55f, 0.55f, 0.65f, 0.8f);
                else { var tr = st.transform; tr.localScale = Vector3.zero; Tw.Delay(0.25f + 0.2f * i, () => { if (tr) { Tw.PopIn(tr); Sfx.Play("coin"); } }); }
            }
            float y = 360;
            ResultLine(panel.transform, "swords", "Waves cleared", run.wavesCleared + "/" + run.camp.waves, ref y);
            ResultLine(panel.transform, "skull", "Enemies defeated", run.totalKills.ToString(), ref y);
            int books = Meta.RunBooks(run.wavesCleared);
            ResultLine(panel.transform, "gold", "Gold" + (books > 0 ? " and Books" : ""), "+" + UI.Num(run.goldEarned) + (books > 0 ? "  +" + books : ""), ref y);
            string tip = won
                ? (firstClear ? "New Camp unlocked! Check the camp for rewards." : "You conquered this Camp again.")
                : Meta.AnyHeroUpgradable() ? "Your heroes can rank up. Upgrade them!"
                : Meta.AnyChestClaimable() ? "Open the camp chest to grow stronger!" : "Tip: heroes evolve at levels 5, 10 and 15!";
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
        public void OpenPause()
        {
            if (lab) { Game.I.ShowHome(); return; }
            if (phase == RunPhase.Result || phase == RunPhase.Cards) return;
            if (Tutorial.Active && run.tutorial && tutStep < TutDone) { /* allow pausing but keep the hint */ }
            Time.timeScale = 0f;
            var p = new Popup("PAUSED", 820, 1000);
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
            UI.Label(p.body, "DEBUG", 2, Pal.Yellow, TextAnchor.MiddleCenter, true, true).TC(0, 656, 620, 36);
            SettingsPopup.ClearDataButton(p.body).TC(0, 698, 620, 120);
        }

        // ------------------------------------------------------------------ FTUE (camp 1)
        const int TutSpin1 = 0, TutSpin2 = 1, TutFreeSpins = 2, TutToBattle = 3;
        const int TutW2Spin = 10, TutW2Nudge = 11, TutW2Free = 12;
        const int TutDone = 99;
        const int TutMerge = 50, TutBomb = 51;
        int tutStep = TutDone;
        bool tutMergeDone, tutMergePending, tutDragTip;
        int tutResume;

        void TutorialOnReady()
        {
            if (!run.tutorial) return;
            if (run.wave == 1)
            {
                tutStep = TutSpin1;
                Tutorial.Message("Commander! Monsters are marching on the wall.\nSpin the Slot to summon heroes!", () =>
                    Tutorial.Point(spinBtn.RT(), "Tap SPIN (" + Db.SpinCostBase + " gold, +" + Db.SpinCostStep + " for each spin this wave).\n3 matching symbols in a line = 1 hero summoned!"));
            }
            else if (run.wave == 2)
            {
                tutStep = TutW2Spin;
                Tutorial.Point(spinBtn.RT(), "New wave, new gold! The price is back to 100.");
            }
            else { tutStep = TutDone; TutorialCheckMerge(); }
        }

        void TutorialBeforeSpin()
        {
            if (!run.tutorial) return;
            if (tutStep == TutSpin1 || tutStep == TutSpin2) run.slot.forceNext = SlotForce.Hit;
            else if (tutStep == TutW2Spin)
            {
                run.slot.forceNext = SlotForce.NudgeBoard;
                run.nudgeCharges = Mathf.Max(1, run.nudgeCharges);   // the next step makes the player use one
            }
        }

        void TutorialAfterSpin(int hits)
        {
            if (TutorialCheckBomb()) return;
            if (!run.tutorial || phase != RunPhase.Ready) return;
            switch (tutStep)
            {
                case TutSpin1:
                    tutStep = TutSpin2;
                    Tutorial.Point(spinBtn.RT(), "Nice! Every line you hit sends that hero out.\nSpin once more!");
                    break;
                case TutSpin2:
                case TutFreeSpins:
                    tutStep = TutFreeSpins;
                    TutorialFreeSpins();
                    break;
                case TutW2Spin:
                    if (run.slot.hintValid)
                    {
                        tutStep = TutW2Nudge;
                        Tutorial.Point(arrowBtn[run.slot.hintIndex].RT(), "So close! NUDGE pushes a column down by one.\nYou get 1 free NUDGE each wave.");
                    }
                    else { tutStep = TutW2Free; TutorialCheckMerge(); }
                    break;
                default:
                    if (!tutDragTip && run.wave >= 3 && tutStep == TutDone)
                    {
                        tutDragTip = true;
                        Tutorial.Hint("Tip: DRAG heroes anywhere in the zone.\nDrop one on another: the higher level one\nabsorbs the other. Or on SPIN to SELL it.", 890);
                        Tw.Delay(6f, () => { if (!disposed && tutStep == TutDone && !tutMergePending) Tutorial.Clear(); });
                        break;
                    }
                    TutorialCheckMerge();
                    break;
            }
        }

        void TutorialFreeSpins()
        {
            TutorialCheckMerge();
            if (tutMergePending) return;
            if (!run.CanAffordSpin || run.OverLimit)
            {
                tutStep = TutToBattle;
                Tutorial.Point(battleBtn.RT(), "Not enough gold for another spin.\nTap BATTLE to face the first wave.");
            }
            else Tutorial.Hint("Keep spinning while you can afford it!", 900);
        }

        void TutorialAfterNudge(int hits)
        {
            if (!run.tutorial) return;
            if (tutStep == TutW2Nudge) tutStep = TutW2Free;
            TutorialCheckMerge();
        }

        /// Shown once, after the first spin of the camp that opens the Bomb.
        bool TutorialCheckBomb()
        {
            if (lab || run.tutorial || phase != RunPhase.Ready || run.bombCharges <= 0 || Save.HasFlag("tut_bomb")) return false;
            Save.SetFlag("tut_bomb");
            tutStep = TutBomb;
            Tutorial.Point(bombTool.RT(), "New: you get 1 free BOMB each wave.\nTap it to blow up all copies of one symbol!");
            return true;
        }

        void TutorialOnBombMode()
        {
            if (tutStep != TutBomb) return;
            if (bombMode) Tutorial.Hint("Now tap a symbol. All of its copies explode,\nthe others fall down and new ones drop in.", 700);
            else { Tutorial.Clear(); tutStep = TutDone; }
        }

        void TutorialAfterBomb()
        {
            if (tutStep == TutBomb) tutStep = TutDone;
            TutorialCheckMerge();
        }

        void TutorialAfterMerge()
        {
            if (!run.tutorial) return;
            tutMergeDone = true;
            if (tutStep != TutMerge) return;
            tutMergePending = false;
            tutStep = tutResume;
            Tutorial.Clear();
            UI.Toast("XP gained! At levels 5, 10 and 15 a hero evolves and learns a skill.");
            if (tutStep == TutFreeSpins && run.wave == 1) TutorialFreeSpins();
        }

        /// The first time the field holds two of the same hero (or is getting crowded), teach the absorb.
        void TutorialCheckMerge()
        {
            if (!run.tutorial || tutMergeDone || tutMergePending || phase != RunPhase.Ready) return;
            if (tutStep != TutW2Free && tutStep != TutDone && tutStep != TutFreeSpins) return;
            HeroPiece v = null; bool twin = false;
            foreach (var a in run.units) foreach (var b in run.units) if (a != b && a.deckIdx == b.deckIdx && v == null) { v = a; twin = true; }
            if (v == null && run.units.Count >= run.unitLimit - 1) v = run.units[run.units.Count - 1];
            if (v == null) return;
            tutMergePending = true;
            tutResume = tutStep; tutStep = TutMerge;
            Tutorial.PointWorld(v.pos + new Vector2(0, 0.6f), 0.9f, (twin ? "Two of the same hero! DRAG this one onto its twin" : "The field is filling up. DRAG this hero onto another one")
                + "\nto merge them: the higher level one stays and takes the XP.", false);
        }

        void TutorialOnBattle()
        {
            if (!run.tutorial || run.wave != 1) return;
            Tutorial.Hint("Heroes fight on their own. Full yellow bar = skill!\nDo not let enemies reach the wall.", 1390);
            Tw.Delay(6f, () => { if (!disposed && phase == RunPhase.Battle) Tutorial.Clear(); });
        }
    }
}
