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
        static readonly string[] rarityKeys = { "common", "uncommon", "rare", "legendary" };
        static readonly Color[] rarityInks = { Art.Hex("5b4a60"), Art.Hex("1b5e9e"), Art.Hex("7a2ba6"), Art.Hex("a34f0a") };
        static readonly Color TooDear = Art.Hex("ff3b30");       // a price above the purse: a red that stays clear on all four column colours
        /// Sprites of a roguelike card (offers() in pixel-art/pa4-field/build.py): paper, column, tag, gem and the small tile. Names of heroes and souls stay on card_*.
        static string OfferArt(Rarity r, string part = "") => "offer_" + part + rarityKeys[(int)r];
        /// The rarity as text on the paper of a card.
        static Color RarityInk(Rarity r) => rarityInks[(int)r];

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

        /// The coloured column at the left of a card. It lies inside the 12 units of the frame and ends in 9 units of shade and outline,
        /// so what is centred at 12 + (width - 9) / 2 stands in its middle.
        static void RarityColumn(Transform row, Rarity rarity, float width, float height) =>
            UI.Panel(row, OfferArt(rarity, "col_"), false, "column").TL(12, 12, width, height - 24);

        static void RarityTag(Transform row, Rarity rarity, float right, float top)
        {
            var tag = UI.Panel(row, OfferArt(rarity, "tag_"), false, "tag");
            tag.TR(right, top, 195, 54);
            var l = UI.Label(tag.transform, RarityName(rarity), 2, Color.white, TextAnchor.MiddleCenter, true, true);
            l.wrap = false; l.Fill(6, 8, 6, 4);
        }

        /// One to four gems lit, so the rarity can be read without its colour.
        static void RarityGems(Transform row, Rarity rarity, float right, float top)
        {
            for (int i = 0; i < 4; i++)
                UI.Img(row, FieldSkin.Panel(i <= (int)rarity ? OfferArt(rarity, "gem_") : "offer_gem_none"), false, "gem").TR(right + (3 - i) * 36, top, 33, 33);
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
            var sub = UI.Label(overlay, "Cards work until the end of this Camp", 3, Pal.Cream, TextAnchor.MiddleCenter, false, true);
            sub.C(0, 600, 1000, 50);
            for (int i = 0; i < offer.Count; i++)
            {
                var def = offer[i];
                var row = UI.Btn(overlay, OfferArt(def.rarity), null, () => BuyCard(def));
                row.GetComponent<PressFx>().sfx = null;
                row.C(0, 380 - i * 310, 1000, 290);
                RarityColumn(row.transform, def.rarity, 225, 290);
                const float mid = 120;      // middle of the column: the icon and the price below it are centred on it
                var well = UI.Panel(row.transform, "panel_inset", false, "well");
                well.TL(mid - 90, 24, 180, 180);
                UI.Img(well.transform, Relic(def)).C(0, 0, 160, 160);
                bool canBuy = run.CanBuy(def);
                var price = UI.Label(row.transform, Db.CardPrice(def).ToString(), 4, canBuy ? Color.white : TooDear, TextAnchor.MiddleLeft, true, true);
                float pw = price.PreferredWidth(), px = mid - (pw + 56) / 2;      // number, gap of 8, flask of 48 (its picture has 4 empty units at each side)
                price.wrap = false; price.TL(px, 210, pw, 56);
                UI.Icon(row.transform, "essence", 56).TL(px + pw + 4, 210, 56, 56);
                var name = UI.Label(row.transform, def.name, 4, RarityInk(def.rarity), TextAnchor.UpperLeft, true);
                name.wrap = false; name.TL(262, 38, 490, 60);
                if (name.PreferredWidth() > 490) name.scale = 3;
                RarityTag(row.transform, def.rarity, 37, 27);
                RarityGems(row.transform, def.rarity, 37, 231);
                var desc = UI.Label(row.transform, def.desc, 3, Pal.Ink, TextAnchor.UpperLeft);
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
            if (run.tutorial && run.wave == 1) Tutorial.Hint("Buy a card with Essence, or save it!", 110);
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
                PickHeroPopup("OLD CROWN", "Its symbol gets +5% chance", h => run.favoredHero = h, () => { if (!disposed && phase == RunPhase.Cards) NextWave(); });
                return;
            }
            if (def.id == "slot_royal_contract")
            {
                PickHeroPopup("ROYAL CONTRACT", "Its first line each wave summons 2 more", h => run.contractHero = h, () => { if (!disposed && phase == RunPhase.Cards) NextWave(); });
                return;
            }
            NextWave();
        }

        /// All cards of the run as a grid of icons. A tap on one opens a bubble with its name and what it does; first = the bubble that is open at once.
        void ShowOwnedCards(CardDef first = null)
        {
            if (run.cards.Count == 0) return;
            Time.timeScale = 0f;
            const int cols = 5; const float tile = 148f, stepX = 172f, stepY = 206f, pad = 24f;
            int n = run.cards.Count, rows = Mathf.Max(2, (n + cols - 1) / cols);
            float plateH = rows * stepY + 2f * pad;
            var p = new Popup("YOUR CARDS", 1000, plateH + 196f);
            p.onClose = () => { if (!disposed) Time.timeScale = phase == RunPhase.Battle ? BattleScale : 1f; };
            RectTransform tip = null, shown = null;
            void Hide() { if (tip) { tip.gameObject.SetActive(false); Destroy(tip.gameObject); } tip = null; shown = null; }
            // a tap beside the cards closes the bubble
            var back = p.panel.gameObject.AddComponent<Button>(); back.transition = Selectable.Transition.None; back.onClick.AddListener(Hide);
            var plate = UI.Panel(p.body, "panel_inset", false, "plate").TopBar(10, plateH);
            UI.Label(p.body, "Tap a card to see what it does", 3, Pal.Cream, TextAnchor.MiddleCenter, false, true).BottomBar(0, 50);

            void Show(CardDef def, RectTransform at)
            {
                bool again = shown == at;      // two copies of a card are two tiles
                Hide();
                if (again) return;
                shown = at;
                tip = CardTip(p.panel, def, at);
            }
            for (int i = 0; i < n; i++)
            {
                var def = run.cards[i].def;
                var b = UI.Btn(plate.transform, OfferArt(def.rarity, "tile_"), null, null);
                var rt = b.RT(); b.TC((i % cols - (cols - 1) / 2f) * stepX, pad + i / cols * stepY, tile, tile);
                b.onClick.AddListener(() => Show(def, rt));
                UI.Img(b.transform, Relic(def)).C(0, 3, 118, 118);
                // the rarity: one to four gems under the card
                int gems = (int)def.rarity + 1;
                for (int g = 0; g < gems; g++)
                    UI.Img(plate.transform, FieldSkin.Panel(OfferArt(def.rarity, "gem_")), false, "gem").TC((i % cols - (cols - 1) / 2f) * stepX + (g - (gems - 1) / 2f) * 32f, pad + i / cols * stepY + tile + 6f, 32, 32);
                if (def == first && !shown) Show(def, rt);
            }
        }

        /// The bubble of a card: a band with the name in the colour of its rarity, the text below it and a tail that points at the icon.
        static RectTransform CardTip(RectTransform panel, CardDef def, RectTransform at)
        {
            const float w = 620f, head = 84f, tail = 46f;
            var tip = UI.Rect(panel, "tip");
            var edge = UI.Solid(tip, Art.Hex("1a1c3c"), false, "tail");       // half of it shows below the box
            var box = UI.Panel(tip, "tooltip", true, "box");      // takes the taps: what lies under it is not to be hit through it
            var desc = UI.Label(box.transform, def.desc, 3, Color.white, TextAnchor.MiddleCenter, false, true);
            float textH = desc.HeightFor(w - 72f), h = head + textH + 50f;
            // over the icon, inside the popup
            Vector2 top = panel.InverseTransformPoint(at.TransformPoint(new Vector3(at.rect.center.x, at.rect.yMax)));
            float room = panel.rect.width / 2f - w / 2f - 16f, x = Mathf.Clamp(top.x, -room, room);
            tip.C(x, top.y + 28f, w, h); tip.pivot = new Vector2(0.5f, 0f);
            box.Fill();
            desc.TC(0, head + 14f, w - 72f, textH + 8f);
            var band = UI.Panel(box.transform, OfferArt(def.rarity, "tag_"), false, "name").TopBar(0, head);
            var name = UI.Label(band.transform, def.name, 4, Color.white, TextAnchor.MiddleCenter, true, true);
            name.wrap = false; name.Fill(16, 10, 16, 6);
            if (name.PreferredWidth() > w - 40f) name.scale = 3;
            // the tail: a square on its corner behind the lower edge, and a smaller one in the colour of the box that opens the edge
            var fill = UI.Solid(tip, Art.Hex("343b78"), false, "tail");
            foreach (var im in new[] { edge, fill })
            {
                float s = im == edge ? tail : tail - 12f;
                im.BC(top.x - x, 4f - s / 2f, s, s); UI.CenterPivot(im.transform); im.transform.localRotation = Quaternion.Euler(0, 0, 45);
            }
            Tw.PopIn(tip, 0.16f);
            return tip;
        }

        // ------------------------------------------------------------------ result
        void ShowResult(bool won)
        {
            if (phase == RunPhase.Result) return;
            phase = RunPhase.Result;
            Time.timeScale = 1f;
            Tutorial.Clear();
            Popup.CloseAll();
            if (bview != null && !cheering) { bview.Dispose(); bview = null; }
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
            panel.C(0, 0, 900, 1030);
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
            var p = new Popup("PAUSED", 820, 1132);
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
            bool fighting = phase == RunPhase.Battle;
            UI.Btn(p.body, fighting ? "btn_yellow" : "btn_grey", "WIN WAVE", () =>
            {
                if (phase != RunPhase.Battle) { UI.Toast("Start the battle first"); return; }
                p.Close();
                sim.WinNow();       // Update ends the wave as after any won battle
            }, 3).TC(-160, 698, 300, 120);
            UI.Btn(p.body, "btn_yellow", "WIN CAMP", () =>
            {
                p.onClose = null; p.Close();
                WinCamp();
            }, 3).TC(160, 698, 300, 120);
            SettingsPopup.ClearDataButton(p.body).TC(0, 830, 620, 120);
        }

        /// Cheat: the camp is won from any wave, with the gold of all the waves that were left.
        void WinCamp()
        {
            Time.timeScale = 1f;
            StopAllCoroutines(); spinning = false;
            while (run.wavesCleared < run.camp.waves) run.goldEarned += Db.WaveGold(run.camp, ++run.wavesCleared);
            ShowResult(true);
        }

        // ------------------------------------------------------------------ FTUE (camp 1)
        const int TutSpin1 = 0, TutSpin2 = 1, TutFreeSpins = 2, TutToBattle = 3;
        const int TutW2Spin = 10, TutW2Nudge = 11, TutW2Free = 12;
        const int TutDone = 99;
        const int TutMerge = 50, TutBomb = 51, TutTwin = 52;      // the sacrifice lesson: any hero (TutMerge), then two of the same (TutTwin)
        int tutStep = TutDone;
        bool tutMergePending, tutTwinDone, tutDragTip;
        /// The sacrifice lesson is on: no selling.
        bool Sacrificing => tutStep == TutMerge || tutStep == TutTwin;
        /// The second half of the lesson only takes a hero of the same kind.
        bool CanDropOn(HeroPiece victim, HeroPiece keep) => run.CanAbsorb(victim, keep) && (tutStep != TutTwin || victim.deckIdx == keep.deckIdx);
        int tutResume;

        void TutorialOnReady()
        {
            if (!run.tutorial) { TutorialCheckMerge(); return; }
            if (run.wave == 1)
            {
                tutStep = TutSpin1;
                Tutorial.Message("Commander! Monsters are coming.\nSpin the Slot to summon heroes!", () =>
                    Tutorial.Point(spinBtn.RT(), "Tap SPIN! 3 matching symbols\nin a line summon 1 hero."));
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
            if (phase != RunPhase.Ready) return;
            if (!run.tutorial) { TutorialCheckMerge(); return; }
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
                    TutorialCheckMerge();
                    if (!tutMergePending && !tutDragTip && run.wave >= 3 && tutStep == TutDone)
                    {
                        tutDragTip = true;
                        Tutorial.Hint("Tip: DRAG heroes anywhere in the zone.\nDrop one on SPIN to SELL it.", -1f, 6f);
                    }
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
                Tutorial.Point(battleBtn.RT(), "Tap BATTLE to face the first wave.");
            }
            else Tutorial.Hint("Keep spinning while you can afford it!");
        }

        void TutorialAfterNudge()
        {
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

        /// Shown once, after the first spin with a mask, when no other lesson is on the screen.
        void TutorialCheckMask()
        {
            if (lab || phase != RunPhase.Ready || Tutorial.Active || Save.HasFlag("tut_mask") || System.Array.IndexOf(run.slot.board, SlotMachine.Mask) < 0) return;
            Save.SetFlag("tut_mask");
            Tutorial.Hint("MASKS make no line,\nthey fill the bar of the JOKER.\nFull bar = he holds the center for " + Db.Slot.jokerSpins + " spins!", -1f, 7f);
        }

        void TutorialOnBombMode()
        {
            if (tutStep != TutBomb) return;
            if (bombMode) Tutorial.Hint("Now tap a symbol. All of its copies explode,\nthe others fall down and new ones drop in.");
            else { Tutorial.Clear(); tutStep = TutDone; }
        }

        void TutorialAfterBomb()
        {
            if (tutStep == TutBomb) tutStep = TutDone;
            TutorialCheckMerge();
        }

        /// The absorb is over and its skills are picked.
        void TutorialAfterMerge()
        {
            if (!Sacrificing) return;
            if (tutStep == TutTwin) { tutTwinDone = true; tutStep = TutMerge; }
            else if (!tutTwinDone && LessonPair(true) != null)
            {
                tutStep = TutTwin;
                TutorialShowMerge("Well done! Now DRAG a hero onto\nthe SAME hero for EXTRA XP!");
                return;
            }
            if (run.OverLimit) { TutorialShowMerge("Well done! Still too many heroes:\nSACRIFICE one more."); return; }
            Save.SetFlag("tut_sacrifice");
            tutMergePending = false;
            tutStep = tutResume;
            Tutorial.Clear();
            if (tutStep == TutFreeSpins && run.wave == 1) { TutorialFreeSpins(); return; }
            Tutorial.Hint("The reels are open again! At levels 5, 10\nand 15 a hero evolves and learns a skill.", -1f, 5f);
        }

        /// Shown once, the first time the field holds more heroes than the limit: the reels are locked until one is sacrificed.
        void TutorialCheckMerge()
        {
            if (tutMergePending || phase != RunPhase.Ready || !run.OverLimit || Save.HasFlag("tut_sacrifice")) return;
            if (tutStep != TutW2Free && tutStep != TutDone && tutStep != TutFreeSpins) return;
            tutMergePending = true;
            tutResume = tutStep; tutStep = TutMerge;
            TutorialShowMerge("Too many heroes, the reels are locked!\nDRAG any hero onto any other one to SACRIFICE it. The higher level hero stays and takes the XP.");
        }

        void TutorialShowMerge(string text) => Tutorial.Drag(unitPlaque.RT(), PanelH + Game.I.SafeBottom, TutorialPair, text);

        /// Two heroes for the lesson, of the same kind or of two kinds: the lowest level one and its nearest partner. Null = there are none.
        (HeroPiece victim, HeroPiece keep)? LessonPair(bool same)
        {
            (HeroPiece, HeroPiece)? best = null; float least = float.MaxValue;
            foreach (var v in run.units)
                foreach (var p in run.units)
                {
                    if (!run.CanAbsorb(v, p) || v.level > p.level || same != (v.deckIdx == p.deckIdx)) continue;
                    float cost = v.level * 100f + Vector2.Distance(v.pos, p.pos);
                    if (cost < least) { least = cost; best = (v, p); }
                }
            return best;
        }

        /// What the hand shows: first two different heroes, then two of the same. Nothing while the player holds a hero.
        (Vector2 from, Vector2 to)? TutorialPair()
        {
            if (dragging) return null;
            bool same = tutStep == TutTwin || tutTwinDone;
            var pair = LessonPair(same) ?? (tutStep == TutTwin ? null : LessonPair(!same));
            if (pair == null) return null;
            var body = new Vector2(0, 0.7f);
            return (pair.Value.victim.pos + body, pair.Value.keep.pos + body);
        }
    }
}
