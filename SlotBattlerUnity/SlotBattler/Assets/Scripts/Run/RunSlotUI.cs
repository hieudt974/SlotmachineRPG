using System.Collections;
using System.Collections.Generic;
using UnityEngine;
using UnityEngine.UI;

namespace SB
{
    /// Slot machine panel (spin, nudge, bomb) and the hero field (free drag and drop, absorb, sell).
    public partial class RunController
    {
        const float WX = 300f, WY = 84f, Pitch = 160f, CellW = 154f;      // top-left of the reel window inside the panel, cell pitch, side of a cell
        const float FrameX = WX - 48f, FrameY = WY - 84f;                 // slot_frame: 576 x 612, the window sits at (48, 84) in it
        const float LeverX = 874f, LeverY = 204f;
        RectTransform window, frame;
        readonly Image[] cellBg = new Image[9];
        readonly Image[] sym = new Image[9];
        readonly RectTransform[] cellRT = new RectTransform[9];
        readonly GameObject[] cloverOv = new GameObject[9];
        readonly Image[] cellRims = new Image[9];
        readonly Button[] cellBtn = new Button[9];
        readonly Button[] arrowBtn = new Button[3];          // push column 1-3 down
        readonly Image[] arrowIcon = new Image[3], arrowGlow = new Image[3];
        int hintCol = -1;                                    // the column whose push makes a line, lit until the board changes; -1 = none
        const float ArrowY = 5f;                             // the arrow sits above the lip of its button
        Button spinBtn, battleBtn, bombTool, x2Tool;
        PixelLabel spinLabel, spinCost, nudgeCount, bombCount, bombWord, x2Label, unitLabel;
        Image bombLock, bombIcon, bombBadge;
        Image spinGem, leverImg, unitPlaque;
        bool spinning, sellMode, bombMode;   // spinning: the reels, a card or their effects are still playing, the whole panel is locked
        float slotFxEnd;                     // Tw.Now when the last effect started on the slot machine is over

        static Vector2 CellCenter(int cell) => new Vector2(WX + Pitch * (cell % 3 + 0.5f), WY + Pitch * (cell / 3 + 0.5f));
        static T At<T>(T c, float cx, float cy, float w, float h) where T : Component => c.TL(cx - w / 2f, cy - h / 2f, w, h);

        void BuildSlotPanel()
        {
            slotPanel = UI.Rect(hud, "slotPanel");
            slotPanel.BottomBar(0, PanelH);
            UI.Img(slotPanel, Art.Bg("Field/bg_slot"), true, "bg").TL(0, 0, 1080, 900);
            UI.Img(slotPanel, FieldSkin.Panel("slot_glow"), false, "glow").TL(-20, 22, 1120, 640);
            UI.Solid(slotPanel, new Color32(91, 63, 176, 255), true, "foot").TL(0, 890, 1080, 250);      // the same colour on, under the gesture bar

            // reel window: cell plates, then the symbols on top (they fall from cell to cell), all clipped by the window
            window = UI.Rect(slotPanel, "window");
            window.TL(WX, WY, Pitch * 3, Pitch * 3);
            UI.Solid(window, Art.Hex("1b1420"), false, "back").Fill();      // the ink of the frame
            window.gameObject.AddComponent<RectMask2D>();
            for (int i = 0; i < 9; i++)
            {
                cellBg[i] = UI.Img(window, FieldSkin.Panel("slot_cell"), false, "bg" + i);
                At(cellBg[i], Pitch * (i % 3 + 0.5f), Pitch * (i / 3 + 0.5f), CellW, CellW);
            }
            for (int i = 0; i < 9; i++)
            {
                var cell = UI.Rect(window, "cell" + i);
                cell.anchorMin = cell.anchorMax = new Vector2(0, 1); cell.pivot = new Vector2(0.5f, 0.5f);
                cell.sizeDelta = new Vector2(CellW, CellW);
                cell.anchoredPosition = new Vector2(Pitch * (i % 3 + 0.5f), -Pitch * (i / 3 + 0.5f));
                cellRT[i] = cell;
                sym[i] = UI.Img(cell, null, false, "sym");
                sym[i].C(0, 0, CellW, CellW);
            }
            // Fixed overlays sit above the moving portraits. Transparent corners leave faces clear.
            for (int i = 0; i < 9; i++)
            {
                var rim = UI.Img(window, null, false, "cellRim");
                At(rim, Pitch * (i % 3 + 0.5f), Pitch * (i / 3 + 0.5f), CellW, CellW);
                cellRims[i] = rim;
                rim.enabled = false;
                var clover = UI.Img(window, Art.Card("Field/small_slot_clover"), false, "clover");
                clover.TL(Pitch * (i % 3), Pitch * (i / 3), 60, 60);
                cloverOv[i] = clover.gameObject;
                clover.gameObject.SetActive(false);
            }
            frame = UI.Img(slotPanel, FieldSkin.Panel("slot_frame"), false, "frame").TL(FrameX, FrameY, 576, 612).RT();

            // tap a cell: the Bomb picks its symbol
            for (int i = 0; i < 9; i++)
            {
                int cell = i;
                var c = CellCenter(i);
                var hit = UI.Solid(slotPanel, new Color(0, 0, 0, 0), true, "tap" + i);
                At(hit, c.x, c.y, Pitch - 4, Pitch - 4);
                cellBtn[i] = hit.gameObject.AddComponent<Button>();
                cellBtn[i].transition = Selectable.Transition.None;
                cellBtn[i].onClick.AddListener(() => OnCell(cell));
            }

            // nudge: one arrow under each column, clear of the frame (it ends at y 600), and how many pushes are left beside them
            for (int i = 0; i < 3; i++)
            {
                int col = i;
                arrowGlow[i] = UI.Panel(slotPanel, "btn_flat", false, "hintGlow");
                At(arrowGlow[i], CellCenter(i).x, 644, 140, 84);
                arrowGlow[i].enabled = false;
                var b = UI.Btn(slotPanel, "btn_blue", null, () => OnNudge(col));
                At(b, CellCenter(i).x, 644, 124, 68);
                b.image.raycastPadding = new Vector4(-16, -6, -16, -8);      // the plate is small, the finger is not
                var cb = b.colors; cb.disabledColor = Color.white; b.colors = cb;      // RefreshSlotUI swaps the plate instead
                arrowIcon[i] = UI.Img(b.transform, FieldSkin.Panel("slot_arrow")).C(0, ArrowY, 54, 45);
                arrowBtn[i] = b;
            }
            nudgeCount = HomeUI.Label(slotPanel, "", 38, Pal.Cream, TextAnchor.MiddleLeft).TL(808, 614, 120, 60);

            // left: bomb and X2. The number is on a badge, words come up only for CANCEL and for the camp that opens it
            bombTool = UI.Btn(slotPanel, "btn_tool", null, ToggleBomb);
            bombTool.TL(63, 95, 150, 150);
            bombIcon = UI.Icon(bombTool.transform, "bomb", 102).C(0, 5, 102, 102);
            bombLock = UI.Icon(bombTool.transform, "lock", 60).C(36, 14, 60, 60);
            bombLock.enabled = !run.BombUnlocked;
            if (bombLock.enabled) bombIcon.color = new Color(0.45f, 0.45f, 0.52f, 1f);
            bombWord = HomeUI.Label(bombTool.transform, "", 30, Color.white).BC(0, 20, 200, 40);
            bombBadge = UI.Img(bombTool.transform, FieldSkin.Panel("badge_num"), false, "badge").TR(-15, -15, 56, 56);
            bombCount = HomeUI.Label(bombBadge.transform, "", 32, Color.white).Fill();
            bombCount.outline = false;
            x2Tool = UI.Btn(slotPanel, "btn_blue", "X2", ToggleX2, 4);
            x2Tool.TL(63, 270, 150, 84);
            x2Label = x2Tool.LabelOf();

            // right: field counter and the lever
            unitPlaque = UI.Solid(slotPanel, new Color(0, 0, 0, 0), false, "units").TL(848, 78, 200, 76);      // no plate: the tutorial and the punch need its place
            UI.Icon(unitPlaque.transform, "helmet", 62).LC(12, 0, 62, 62);
            unitLabel = HomeUI.Label(unitPlaque.transform, "", 48, Pal.Cream, TextAnchor.MiddleLeft).Fill(84, 0, 0, 0);
            leverImg = UI.Img(slotPanel, FieldSkin.Panel("slot_lever_up"), true, "lever");
            leverImg.TL(LeverX, LeverY, 132, 330);
            var lb = leverImg.gameObject.AddComponent<Button>(); lb.transition = Selectable.Transition.None;
            lb.onClick.AddListener(OnSpinButton);

            spinBtn = UI.Btn(slotPanel, "btn_green", "SPIN", OnSpinButton, 6);
            spinBtn.TL(30, 696, 620, 122);
            spinLabel = spinBtn.LabelOf();
            spinLabel.RT().Fill(20, 16, 260, 8);
            spinGem = UI.Icon(spinBtn.transform, "gold", 72); spinGem.RC(206, 6, 72, 72);
            spinCost = UI.Label(spinBtn.transform, "100", 5, Color.white, TextAnchor.MiddleLeft, true, true).RC(40, 6, 160, 70);
            spinCost.wrap = false;
            battleBtn = UI.Btn(slotPanel, "btn_red", "BATTLE", StartBattle, 5);
            battleBtn.TL(680, 696, 370, 122);
            BuildJokerBar();
        }

        /// The symbol of a hero is its simplified head.
        Sprite SymbolSprite(int s)
        {
            if (s == SlotMachine.Joker) return FieldSkin.Panel("slot_joker");
            if (s == SlotMachine.Mask) return FieldSkin.Panel("slot_mask");
            if (s < 0 || s >= 5) return null;
            return Art.Symbol(run.deck[s]);
        }

        static readonly Color SpentTint = new Color(0.85f, 0.85f, 0.95f, 0.45f);
        static readonly Color OldTint = new Color(0.92f, 0.92f, 0.96f, 1f);
        /// The reels still show the last wave: every symbol is grey until the first spin of this one.
        bool OldBoard => run.slot.hasBoard && run.spinsThisWave == 0;

        /// spent: a mask that already went into the bar, only its grey shell is left.
        void SetSymbol(int cell, int s, bool dim = false, float yOff = 0, bool spent = false)
        {
            var im = sym[cell];
            im.sprite = SymbolSprite(s);
            im.enabled = im.sprite != null;
            im.RT().anchoredPosition = new Vector2(0, yOff);
            bool here = jokerHeld && cell == SlotMachine.Center, old = OldBoard && !here;      // the held Joker is not used up, he still has a spin to go
            dim &= !here;
            spent &= s == SlotMachine.Mask;
            im.material = old || spent ? Art.GreyUI : null;
            im.color = spent ? SpentTint : old ? OldTint : dim ? new Color(0.62f, 0.62f, 0.7f, 0.85f) : Color.white;
        }

        /// What flies past on turning reels is what can land: heroes, and masks as long as no Joker sits in the centre.
        int BlurKinds => jokerHeld ? 5 : 6;
        static int Blur(int k) => k < 5 ? k : SlotMachine.Mask;

        void ShowBoard(int[] b)
        {
            for (int i = 0; i < 9; i++) SetSymbol(i, b[i], false, 0, true);
        }

        void RefreshUnitCount()
        {
            unitLabel.text = run.units.Count + "/" + run.unitLimit;
            unitLabel.color = run.OverLimit ? Pal.Red : run.units.Count == run.unitLimit ? Pal.Yellow : Pal.Cream;
        }

        void RefreshSlotUI(bool cells = false)
        {
            var slot = run.slot;
            bool early = run.tutorial && run.wave < 2;      // the Nudge has not been explained yet
            hintCol = !spinning && !bombMode && !early && slot.hintValid && run.NudgeReady ? slot.hintIndex : -1;
            var hint = hintCol >= 0 ? slot.HintCells() : null;
            if (!spinning) SyncJoker();
            if (cells)
                for (int i = 0; i < 9; i++) SetSymbol(i, slot.hasBoard ? slot.board[i] : -1, slot.marked[i] || slot.board[i] == SlotMachine.Joker, 0, true);      // a Joker whose spins are over is used up
            for (int i = 0; i < 9; i++)
            {
                if (cells || bombMode) cellBg[i].sprite = FieldSkin.Panel(bombMode ? "slot_cell_bomb" : "slot_cell");
                if (!spinning) cloverOv[i].SetActive(run.cloverCell == i);      // a used clover goes when its line lights up (ProcessHits)
                var rim = cellRims[i];
                rim.enabled = !spinning && bombMode && !(slot.JokerHeld && i == SlotMachine.Center);
                if (rim.enabled) rim.sprite = FieldSkin.Panel("slot_target");
                else if (hint != null && hint[i]) { rim.enabled = true; rim.sprite = FieldSkin.Panel("slot_win"); }      // these symbols are one push away from a line
                rim.color = Color.white;
                cellBg[i].color = hint != null && hint[i] ? new Color(1f, 0.84f, 0.36f, 1f) : Color.white;
            }
            spinBtn.interactable = battleBtn.interactable = x2Tool.interactable = !spinning;
            for (int c = 0; c < 3; c++)
            {
                bool push = arrowBtn[c].interactable = !spinning && run.NudgeReady && slot.CanPush(c);
                // on: a raised button, gold when it makes a line. Off: a flat dark hollow
                var plate = arrowBtn[c].image;
                plate.sprite = FieldSkin.Panel(!push ? "btn_flat" : c == hintCol ? "btn_yellow" : "btn_blue");
                plate.color = push ? Color.white : (Color)new Color32(67, 44, 140, 255);
                arrowIcon[c].color = new Color(1f, 1f, 1f, push ? 1f : 0.25f);
                arrowIcon[c].RT().anchoredPosition = new Vector2(0, push ? ArrowY : 0f);
                arrowGlow[c].enabled = c == hintCol;
            }
            StepHint();
            nudgeCount.text = "x" + run.nudgeCharges;
            nudgeCount.color = run.NudgeReady ? Pal.Cream : Pal.Grey;
            bool bombOpen = run.BombUnlocked;      // locked: the button stays tappable and says when it opens
            bombTool.interactable = !spinning && (!bombOpen || run.BombReady);
            bombTool.image.sprite = FieldSkin.Panel(!bombOpen ? "btn_grey" : bombMode ? "btn_yellow" : "btn_tool");
            bombWord.text = !bombOpen ? "CAMP " + Db.BombUnlockCamp : bombMode ? "CANCEL" : "";
            bombIcon.RT().anchoredPosition = new Vector2(0, bombWord.text == "" ? 5 : 20);
            if (bombOpen) bombIcon.color = bombTool.interactable ? Color.white : new Color(0.62f, 0.62f, 0.72f, 1f);
            bombBadge.gameObject.SetActive(bombOpen && !bombMode);
            bombBadge.sprite = FieldSkin.Panel(bombTool.interactable ? "badge_num" : "badge_off");
            bombCount.text = run.bombCharges.ToString();
            x2Tool.gameObject.SetActive(run.Has("slot_x2"));
            x2Tool.image.sprite = FieldSkin.Panel(run.x2Armed ? "btn_yellow" : "btn_blue");
            RefreshUnitCount();
            if (!sellMode)
            {
                bool full = run.OverLimit;
                spinBtn.image.sprite = FieldSkin.Panel(full ? "btn_grey" : "btn_green");
                spinLabel.text = full ? "FULL" : "SPIN";
                int cost = run.SpinCost + (run.x2Armed ? RunState.X2Cost : 0);
                spinGem.enabled = cost > 0;
                spinCost.text = cost > 0 ? cost.ToString() : "FREE";
                spinCost.color = cost > run.gold ? Pal.Red : Color.white;
            }
            RefreshPurse();
        }

        // ------------------------------------------------------------------ spin
        void OnSpinButton()
        {
            if (Locked || sellMode) return;
            if (bombMode)
            {
                bombMode = false;
                RefreshSlotUI(true);
            }
            if (run.OverLimit)
            {
                TutorialCheckMerge();
                if (tutMergePending) return;
                UI.Toast("Too many heroes (" + run.units.Count + "/" + run.unitLimit + "): sacrifice or sell a hero to spin again");
                Sfx.Play("error");
                Tw.Punch(unitPlaque.transform);
                return;
            }
            if (!run.CanAffordSpin)
            {
                UI.Toast("Out of gold! Tap BATTLE to start the wave.");
                Sfx.Play("error");
                RefuseSpin();
                Tw.Punch(battleBtn.transform);
                return;
            }
            StartCoroutine(SpinCo());
        }

        /// The lever jolts the machine: the reels and their frame rattle once, it is almost over when the first reel stops.
        void JoltMachine()
        {
            RattleMachine(0.32f, k => new Vector2(Mathf.Sin(k * 26f) * 7f, -Mathf.Sin(k * 19f) * 11f) * ((1f - k) * (1f - k)));
            if (botAp) Tw.Delay(0.05f, () => botAp.ShotOnce("slot_jolt"));
        }

        /// Not enough gold: the machine shakes its head, left and right only, and the price jumps.
        void RefuseSpin()
        {
            RattleMachine(0.45f, k => new Vector2(Mathf.Sin(k * Mathf.PI * 8f) * 16f * (1f - k), 0f), true);
            Tw.Punch(spinCost.transform, 0.3f, 0.3f);
        }

        Coroutine rattle;
        /// Moves the reels and their frame around their place, and the lever too when asked. A new rattle replaces the one that still plays.
        void RattleMachine(float dur, System.Func<float, Vector2> offset, bool lever = false)
        {
            Vector2 reelsAt = new Vector2(WX, -WY), frameAt = new Vector2(FrameX, -FrameY), leverAt = new Vector2(LeverX, -LeverY);
            void Put(Vector2 d)
            {
                window.anchoredPosition = reelsAt + d;
                frame.anchoredPosition = frameAt + d;
                leverImg.RT().anchoredPosition = leverAt + (lever ? d : Vector2.zero);
            }
            Tw.Stop(rattle);
            rattle = Tw.To(window, dur, k => Put(offset(k)), Tw.Linear, () => Put(Vector2.zero));
        }

        void ToggleX2()
        {
            if (Locked) return;
            if (!run.x2Armed && run.gold < run.SpinCost + RunState.X2Cost) { UI.Toast("X2 needs " + RunState.X2Cost + " extra gold"); Sfx.Play("error"); return; }
            run.x2Armed = !run.x2Armed;
            Sfx.Play(run.x2Armed ? "ui_click" : "ui_back");
            RefreshSlotUI();
        }

        IEnumerator SpinCo()
        {
            spinning = true;
            Tutorial.Clear();
            CancelDrag();
            var slot = run.slot;
            TutorialBeforeSpin();
            var steps = slot.Spin();
            if (!lab) Meta.Track("spin");
            Sfx.Play("spin_start");
            leverImg.sprite = FieldSkin.Panel("slot_lever_down");
            JoltMachine();
            RefreshSlotUI();
            yield return PlaySteps(steps);
            spinning = false;
            RefreshSlotUI(true); RefreshBoard();
            bool hit = steps.Exists(s => s.hits.Count > 0);     // not the last step: a Double Ledger chain always ends on a miss
            if (!hit && slot.hintValid && !run.tutorial && run.nudgeCharges > 0) Tw.Punch(arrowBtn[slot.hintIndex].transform, 0.3f, 0.4f);
            TutorialAfterSpin(hit ? 1 : 0);
            TutorialCheckMask();
        }

        /// Play what the slot machine did: the spin, then every card that reacted, each with its own hits.
        IEnumerator PlaySteps(List<SlotStep> steps)
        {
            foreach (var st in steps)
            {
                LineBeam[] previews = null;
                if (st.kind != StepKind.Joker) SeatJoker(st.held);
                if (st.card != null)
                {
                    yield return Tw.Wait(0.25f);
                    if (st.card == TwinCherries) CardPlate(Db.Card(st.card), CopyScan + CopyLift + CopyFly + CopyTwin + CopyFade);
                    else CellPop(1, Db.Card(st.card).name, Pal.Yellow);
                    Sfx.Play("card_pick", 0.7f);
                }
                switch (st.kind)
                {
                    case StepKind.Spin:
                    {
                        if (steps.Count == 1 && !st.held && SpotlightSpin(st))
                        {
                            previews = new LineBeam[2];
                            yield return SpotlightReels(st, previews);
                            leverImg.sprite = FieldSkin.Panel("slot_lever_up");
                            break;
                        }
                        float[] stop = { Db.FirstReelStop, Db.FirstReelStop + Db.ReelStopInterval, Db.FirstReelStop + 2 * Db.ReelStopInterval };
                        if (SlotMachine.Anticipation(st.board)) stop[2] += Db.AnticipationDelay;
                        var stay = new bool[9]; stay[SlotMachine.Center] = st.held;
                        yield return ReelAnim(stop, stay, st.board);
                        leverImg.sprite = FieldSkin.Panel("slot_lever_up");
                        break;
                    }
                    case StepKind.Respin:
                    {
                        var held = new bool[9];
                        for (int i = 0; i < 9; i++) { held[i] = !st.changed[i] || st.held && i == SlotMachine.Center; cellBg[i].sprite = FieldSkin.Panel("slot_cell"); }
                        Sfx.Play("spin_start", 0.7f);
                        JoltMachine();
                        float s = Db.FirstReelStop + 0.1f;
                        yield return ReelAnim(new[] { s, s + 0.06f, s + 0.12f }, held, st.board);
                        break;
                    }
                    case StepKind.Joker:
                        yield return JokerShowCo(st);
                        break;
                    case StepKind.Nudge:
                    {
                        // the column slides down: its bottom symbol leaves the window, the new one comes in from the top
                        Sfx.Play("nudge");
                        int col = st.nudgeCol; var low = sym[6 + col];
                        var ghost = UI.Img(window, low.sprite, false, "ghost");
                        At(ghost, Pitch * (col + 0.5f), Pitch * 2.5f, CellW, CellW);
                        ghost.material = low.material; ghost.color = low.color;
                        for (int r = 0; r < 3; r++) SetSymbol(r * 3 + col, st.board[r * 3 + col], false, Pitch);
                        Vector2 g0 = ghost.RT().anchoredPosition;
                        yield return Glide(0.18f, k =>
                        {
                            for (int r = 0; r < 3; r++) sym[r * 3 + col].RT().anchoredPosition = new Vector2(0, Pitch * (1 - k));
                            ghost.RT().anchoredPosition = g0 - new Vector2(0, Pitch * k);
                        });
                        Destroy(ghost.gameObject);
                        break;
                    }
                    case StepKind.Bomb:
                    case StepKind.Cascade:
                    {
                        bool boom = st.kind == StepKind.Bomb;
                        for (int i = 0; i < 9; i++)
                        {
                            cellBg[i].sprite = FieldSkin.Panel(st.gone[i] ? (boom ? "slot_cell_bomb" : "slot_cell_hit") : "slot_cell");
                            if (st.gone[i]) Tw.Punch(cellRT[i], 0.3f, 0.22f);
                        }
                        if (boom) { Sfx.Play("ui_click"); yield return Tw.Wait(0.24f); shakeT = 0.25f; Sfx.Play("explosion"); }
                        for (int i = 0; i < 9; i++)
                            if (st.gone[i]) { sym[i].enabled = false; UiFx(boom ? "explosion_big" : "hit_spark", cellRT[i], boom ? 250 : 180, boom); }
                        if (boom && botAp) { yield return Tw.Wait(0.1f); botAp.ShotOnce("slot_bomb"); }
                        yield return Tw.Wait(0.22f);
                        for (int i = 0; i < 9; i++) { cellBg[i].sprite = FieldSkin.Panel("slot_cell"); SetSymbol(i, st.board[i], false, Pitch * st.fall[i]); }
                        // everything above a hole drops down together with the new symbols
                        yield return Glide(0.26f, k => { for (int i = 0; i < 9; i++) sym[i].RT().anchoredPosition = new Vector2(0, Pitch * st.fall[i] * (1 - k * k)); });
                        for (int i = 0; i < 9; i++) if (st.fall[i] > 0) { Tw.Punch(cellRT[i], 0.06f, 0.12f); HoldSlot(0.12f); }
                        Sfx.Play("reel_stop", 0.8f);
                        yield return Tw.Wait(0.1f);
                        break;
                    }
                    default:
                    {
                        if (st.card == TwinCherries) { yield return CopyColumnCo(0, 2, st.board); break; }
                        if (st.card == CrookedFang) { yield return SwapCo(st.swapCell, SlotMachine.Center, st.board); break; }
                        for (int i = 0; i < 9; i++) if (st.changed[i]) { SetSymbol(i, st.board[i]); Tw.Punch(cellRT[i], 0.25f, 0.2f); HoldSlot(0.2f); cellBg[i].sprite = FieldSkin.Panel("slot_cell"); }
                        Sfx.Play("reel_stop", 0.8f);
                        yield return Tw.Wait(0.12f);
                        break;
                    }
                }
                ShowBoard(st.board);
                CollectMasks(st);
                yield return ProcessHits(st.hits, previews);
            }
            // the callers unlock the buttons after this: the card names, explosions and beams must be gone first
            while (Tw.Now < slotFxEnd) yield return null;
        }

        /// An effect of this length starts on the slot machine now: the buttons stay locked until it is over (and a few frames for its clean-up).
        void HoldSlot(float dur) { slotFxEnd = Mathf.Max(slotFxEnd, Tw.Now + dur + 0.05f); }

        static IEnumerator Glide(float dur, System.Action<float> step)
        {
            float t = 0;
            while (t < dur) { t += Tw.Dt; step(Mathf.Clamp01(t / dur)); yield return null; }
        }

        /// A one-shot effect sheet played on the canvas, centred on a cell; size = its biggest frame.
        /// The frames are trimmed to what they show, so all share one scale and hang on their pivot: stretched to one size, the
        /// last tiny spark would fill the whole cell with its dark outline. Ground = the pivot is at the feet of the effect,
        /// its middle goes on the cell instead.
        void UiFx(string key, RectTransform at, float size, bool ground = false)
        {
            var def = Art.Vfx(key);
            if (def == null) return;
            var big = def.frames[0].rect; float middle = 0;
            foreach (var s in def.frames)
                if (Mathf.Max(s.rect.width, s.rect.height) > Mathf.Max(big.width, big.height)) { big = s.rect; middle = big.height / 2 - s.pivot.y; }
            float scale = size / Mathf.Max(big.width, big.height);
            var im = UI.Img(slotPanel, def.frames[0], false, "fx");
            var rt = im.RT();
            void Show(Sprite s)
            {
                im.sprite = s;
                rt.pivot = new Vector2(s.pivot.x / s.rect.width, s.pivot.y / s.rect.height);
                rt.sizeDelta = s.rect.size * scale;
            }
            rt.anchorMin = rt.anchorMax = new Vector2(0.5f, 0.5f);
            Show(def.frames[0]);
            rt.position = at.TransformPoint(at.rect.center);
            if (ground) rt.anchoredPosition -= new Vector2(0, middle * scale);
            int n = def.frames.Length;
            float dur = n / Mathf.Max(18f, def.fps);
            HoldSlot(dur);
            Tw.To(im, dur, k => Show(def.frames[Mathf.Min(n - 1, (int)(k * n))]), Tw.Linear, () => Destroy(im.gameObject));
        }

        // Presentation only. Never consume the slot generator's random stream.
        readonly System.Random reelRandom = new System.Random();
        int lastSpotlight = -2;

        bool spotlightAlways;      // slot test scene: skip the pause between two spotlights and the dice

        /// Chance (%) that this result gets the slow last reel, 0 = it never does.
        public static int SpotlightChance(SlotStep st)
        {
            if (!SlotMachine.Anticipation(st.board)) return 0;
            bool late = st.hits.Exists(h => h.line >= 2);
            if (st.hits.Count > 0 && !late) return 0;
            return st.hits.Count >= 2 ? 100 : late ? 35 : 12;
        }

        bool SpotlightSpin(SlotStep st)
        {
            int spin = run.slot.spinsThisRun, chance = SpotlightChance(st);
            if (chance == 0 || (run.tutorial && tutStep != TutDone)) return false;
            if (!spotlightAlways && (spin - lastSpotlight < 5 || reelRandom.Next(100) >= chance)) return false;
            lastSpotlight = spin;
            return true;
        }

        void ReelHighlight(int cell, bool on)
        {
            cellBg[cell].sprite = FieldSkin.Panel(on ? "slot_cell_hit" : "slot_cell");
            if (on) cellRims[cell].sprite = FieldSkin.Panel("slot_win");
            cellRims[cell].enabled = on;
        }

        IEnumerator SpotlightReels(SlotStep st, LineBeam[] previews)
        {
            var waiting = new bool[9];
            var locked = new bool[9];
            foreach (var hit in st.hits)
                if (hit.line < 2)
                    foreach (int i in SlotMachine.Lines[hit.line]) locked[i] = true;
            foreach (var line in SlotMachine.Lines)
            {
                if (line[0] % 3 == line[2] % 3) continue;
                int left = line[0] % 3 == 0 ? line[0] : line[2], mid = line[1];
                int a = st.board[left], b = st.board[mid];
                if (a != SlotMachine.Mask && b != SlotMachine.Mask && (a == b || a == SlotMachine.Joker || b == SlotMachine.Joker))
                    waiting[left] = waiting[mid] = true;
            }

            // One extra portrait per strip fills the clipped edge between rows.
            var strip = new int[3, 27];
            var edge = new Image[3];
            for (int c = 0; c < 3; c++)
            {
                for (int i = 0; i < 27; i++)
                    strip[c,i] = i < 3 ? st.board[i * 3 + c] : Blur(reelRandom.Next(BlurKinds));
                edge[c] = UI.Img(cellRT[c + 6], null, false, "rolling");
                edge[c].C(0, 0, CellW, CellW);
            }
            float[] stops = { .49f, .84f, 3.14f };
            int stopped = 0, tick = -1;
            float t = 0;
            while (stopped < 3)
            {
                t += Tw.Dt;
                for (int c = stopped; c < 3; c++)
                {
                    float left = stops[c] - t;
                    if (left <= 0)
                    {
                        stopped++;
                        Destroy(edge[c].gameObject);
                        Sfx.Play("reel_stop", .8f);
                        for (int i = c; i < 9; i += 3)
                        {
                            SetSymbol(i, st.board[i]);
                            if (!locked[i]) Tw.Punch(cellRT[i], .08f, .15f);
                            if (waiting[i] || locked[i]) ReelHighlight(i, true);
                        }
                        if (c < 2 && locked[c])
                        {
                            previews[c] = new LineBeam();
                            Sfx.Play("line_win");
                            StartCoroutine(LineSweep(SlotMachine.Lines[c], previews[c]));
                        }
                        if (c == 1)
                            for (int i = 0; i < 9; i++)
                                if (i % 3 < 2 && !waiting[i] && !locked[i]) SetSymbol(i, st.board[i], true);
                        continue;
                    }
                    float u = left / (stops[2] - stops[1]);
                    float distance = c < 2 ? left * 12f :
                        12f * (u > 1 ? 1 + 2.3f * (u - 1) : Mathf.Pow(u, 2.3f));
                    int row = Mathf.FloorToInt(distance);
                    float y = (distance - row) * Pitch;
                    if (c == 2 && stopped == 2 && tick != row)
                    {
                        tick = row;
                        Sfx.Play("reel_tick", .45f);
                    }
                    for (int r = 0; r < 3; r++) SetSymbol(c + r * 3, strip[c,row + r], false, y);
                    edge[c].sprite = SymbolSprite(strip[c,row + 3]);
                    edge[c].RT().anchoredPosition = new Vector2(0, y - Pitch);
                }
                yield return null;
            }
            if (st.hits.Count == 0)
            {
                yield return Tw.Wait(.32f);
                yield return Glide(.38f, k =>
                {
                    for (int i = 0; i < 9; i++)
                        if (waiting[i]) cellRims[i].color = new Color(1, 1, 1, 1 - k);
                });
            }
            foreach (var hit in st.hits)
                foreach (int i in SlotMachine.Lines[hit.line]) locked[i] = true;
            for (int i = 0; i < 9; i++)
                if (waiting[i] && !locked[i])
                {
                    ReelHighlight(i, false);
                    cellRims[i].color = Color.white;
                }
        }

        /// Reels spin and stop column by column; held cells stay still.
        IEnumerator ReelAnim(float[] stop, bool[] held, int[] board)
        {
            var done = new bool[3];
            float t = 0, swapT = 0;
            while (!(done[0] && done[1] && done[2]))
            {
                t += Tw.Dt; swapT -= Tw.Dt;
                bool swap = swapT <= 0;
                if (swap) swapT = 0.045f;
                for (int c = 0; c < 3; c++)
                {
                    if (done[c]) continue;
                    if (t >= stop[c])
                    {
                        done[c] = true;
                        bool any = false;
                        for (int r = 0; r < 3; r++)
                        {
                            int cell = r * 3 + c;
                            if (held[cell]) continue;
                            SetSymbol(cell, board[cell]); Tw.Punch(cellRT[cell], 0.08f, 0.15f); HoldSlot(0.15f); any = true;
                        }
                        if (any) Sfx.Play("reel_stop", 0.8f);
                    }
                    else
                    {
                        float off = Mathf.Repeat(t * 1500f + c * 47f, Pitch) - Pitch / 2f;
                        for (int r = 0; r < 3; r++)
                        {
                            int cell = r * 3 + c;
                            if (held[cell]) continue;
                            if (swap) SetSymbol(cell, Blur(Random.Range(0, BlurKinds)), false, -off);
                            else sym[cell].RT().anchoredPosition = new Vector2(0, -off);
                        }
                    }
                }
                yield return null;
            }
        }

        void CellPop(int cell, string text, Color c)
        {
            var l = UI.Label(slotPanel, text, 3, c, TextAnchor.MiddleCenter, true, true);
            l.wrap = false;
            var p = CellCenter(cell);
            At(l, p.x, p.y, 520, 50);
            var rt = l.RT(); Vector2 a = rt.anchoredPosition;
            HoldSlot(0.9f);
            Tw.To(l, 0.9f, k => { if (rt) { rt.anchoredPosition = a + new Vector2(0, 70f * k); l.color = new Color(c.r, c.g, c.b, 1 - k * k); } }, Tw.Linear, () => { if (l) Destroy(l.gameObject); });
        }

        IEnumerator ProcessHits(List<LineHit> hits, LineBeam[] previews = null)
        {
            if (hits.Count == 0) yield break;
            if (hits.Count >= 2) { Sfx.Play("jackpot"); Banner(hits.Count + " LINES!", "Big win", Pal.Gold); }
            else if (hits[0].golden) Banner("GOLDEN LINE", "Heroes arrive at level " + hits[0].level, Pal.Gold);
            foreach (var h in hits)
            {
                var L = SlotMachine.Lines[h.line];
                var beam = previews != null && h.line < 2 ? previews[h.line] : null;
                if (beam == null)
                {
                    Sfx.Play("line_win");
                    beam = new LineBeam();
                    yield return LineSweep(L, beam);
                }
                if (h.clover && hits.FindLastIndex(x => x.clover) == hits.IndexOf(h)) foreach (var c in cloverOv) c.SetActive(false);      // the last line through it takes it away
                string pop = (h.golden && hits.Count > 1 ? "GOLDEN " : "") + (h.count > 1 ? "x" + h.count : "");      // among several lines: which one is the golden one
                if (pop != "") CellPop(L[1], pop.Trim(), h.golden ? Pal.Gold : Pal.Yellow);
                for (int k = 0; k < h.count; k++)
                {
                    var piece = run.PlaceNew(h.hero, h.level);
                    yield return LandPiece(piece, cellRT[L[1]]);
                }
                yield return Tw.Wait(0.1f);
                beam.Fade(this);
                HoldSlot(LineBeam.FadeTime);
                if (previews == null) foreach (int c in L) ReelHighlight(c, false);
                RefreshUnitCount();
            }
            if (previews != null) for (int i = 0; i < 9; i++) ReelHighlight(i, false);
        }

        /// A summoned hero flies from the slot to its place on the field.
        IEnumerator LandPiece(HeroPiece piece, RectTransform from)
        {
            var top = Game.I.topLayer;
            var fly = UI.Img(top, Art.Symbol(run.deck[piece.deckIdx]), false, "fly");
            var frt = fly.RT();
            frt.anchorMin = frt.anchorMax = new Vector2(0.5f, 0.5f);
            frt.sizeDelta = new Vector2(CellW, CellW);
            Vector2 a = top.InverseTransformPoint(from.position);
            Vector2 to = Game.I.WorldToCanvas(piece.pos + new Vector2(0, 0.8f));
            Tw.To(fly, 0.26f, k =>
            {
                frt.anchoredPosition = Vector2.Lerp(a, to, k) + new Vector2(0, 120f * Mathf.Sin(k * Mathf.PI));
                frt.localScale = Vector3.one * Mathf.Lerp(1.2f, 0.6f, k);
            }, Tw.InOut, () => Destroy(fly.gameObject));
            yield return Tw.Wait(0.26f);
            EnsureView(piece);
            Fx.Play("summon_beam", piece.pos);
            if (botAp) foreach (float at in new[] { 0.15f, 0.45f, 0.8f }) Tw.Delay(at, () => { if (botAp) botAp.ShotOnce("slot_beam" + at.ToString("0.00")); });
            Sfx.Play("hero_spawn");
            if (piece.level > 1) Fx.Text(piece.pos + new Vector2(0, 1.9f), "Lv " + piece.level, Pal.Yellow, 3);
            RefreshBoard();
        }

        /// The glowing bar drawn over a winning line; it stays lit until its hero has landed on the board.
        class LineBeam
        {
            public RectTransform root;
            public Image glow, core;
            public Coroutine pulse;
            public const float FadeTime = 0.18f;

            public void Fade(MonoBehaviour owner)
            {
                if (!root) return;
                Tw.Stop(pulse);
                var r = root; Image g = glow, c = core;
                float ga = g.color.a, ca = c.color.a;
                Tw.To(owner, FadeTime, k =>
                {
                    if (!r) return;
                    g.color = new Color(g.color.r, g.color.g, g.color.b, ga * (1 - k));
                    c.color = new Color(c.color.r, c.color.g, c.color.b, ca * (1 - k));
                    r.localScale = new Vector3(1f, 1f - 0.6f * k, 1f);
                }, Tw.Linear, () => { if (r) Destroy(r.gameObject); });
            }
        }

        Vector2 CellLocal(int cell) => slotPanel.InverseTransformPoint(cellRT[cell].TransformPoint(cellRT[cell].rect.center));

        /// A spark runs along the winning line, drawing a gold beam behind it; each cell flashes and pops as the spark
        /// passes it.
        IEnumerator LineSweep(int[] L, LineBeam beam)
        {
            Vector2 a = CellLocal(L[0]), b = CellLocal(L[2]);
            Vector2 dir = (b - a).normalized;
            const float ext = 60f;                       // the beam reaches past the outer cells' centres
            Vector2 start = a - dir * ext;
            float len = Vector2.Distance(a, b) + 2 * ext;
            float ang = Mathf.Atan2(dir.y, dir.x) * Mathf.Rad2Deg;

            var root = UI.Rect(slotPanel, "lineBeam");
            root.SetAsLastSibling();
            root.anchorMin = root.anchorMax = new Vector2(0.5f, 0.5f);
            root.pivot = new Vector2(0f, 0.5f);
            root.localPosition = start;
            root.localRotation = Quaternion.Euler(0, 0, ang);
            root.sizeDelta = new Vector2(len, 40f);
            beam.root = root;
            Image Bar(string n, Color c, float h)
            {
                var im = UI.Solid(root, c, false, n);
                var rt = im.RT();
                rt.anchorMin = new Vector2(0f, 0.5f); rt.anchorMax = new Vector2(0f, 0.5f); rt.pivot = new Vector2(0f, 0.5f);
                rt.anchoredPosition = Vector2.zero; rt.sizeDelta = new Vector2(0f, h);
                return im;
            }
            beam.glow = Bar("glow", new Color(Pal.Orange.r, Pal.Orange.g, Pal.Orange.b, 0.7f), 30f);
            beam.core = Bar("core", new Color(1f, 0.93f, 0.45f, 1f), 12f);

            var head = UI.Img(root, FieldSkin.Icon("star_gold"), false, "spark");
            var hrt = head.RT();
            hrt.anchorMin = hrt.anchorMax = new Vector2(0f, 0.5f);
            hrt.sizeDelta = new Vector2(76f, 76f);

            const float dur = 0.36f;
            var lit = new bool[3];
            float t = 0;
            while (t < dur)
            {
                t += Tw.Dt;
                float k = Tw.InOut(Mathf.Clamp01(t / dur));
                float x = len * k;
                beam.glow.RT().sizeDelta = new Vector2(x, 30f);
                beam.core.RT().sizeDelta = new Vector2(x, 12f);
                hrt.anchoredPosition = new Vector2(x, 0f);
                hrt.localRotation = Quaternion.Euler(0, 0, -ang - t * 720f);
                hrt.localScale = Vector3.one * (1f + 0.25f * Mathf.Sin(t * 40f));
                for (int i = 0; i < 3; i++)
                    if (!lit[i] && x >= ext + i * (len - 2 * ext) / 2f - 4f)
                    {
                        lit[i] = true;
                        LightCell(L[i], i);
                    }
                yield return null;
            }
            Destroy(head.gameObject);
            // keep the beam breathing while the hero flies to the board
            var g = beam.glow; var root2 = root;
            beam.pulse = Tw.Run(PulseCo(root2, g));
        }

        static IEnumerator PulseCo(RectTransform root, Image glow)
        {
            float t = 0;
            while (root)
            {
                t += Tw.Dt;
                glow.color = new Color(glow.color.r, glow.color.g, glow.color.b, 0.5f + 0.25f * Mathf.Sin(t * 18f));
                yield return null;
            }
        }

        void LightCell(int c, int order)
        {
            cellBg[c].sprite = FieldSkin.Panel("slot_cell_hit");
            cellRims[c].sprite = FieldSkin.Panel("slot_win");
            cellRims[c].enabled = true;
            sym[c].material = null; sym[c].color = Color.white;
            Tw.Punch(cellRT[c], 0.2f, 0.24f);
            Sfx.Play("reel_tick", 0.6f + 0.15f * order);
            var flash = UI.Solid(cellRT[c], new Color(1f, 1f, 0.85f, 0.85f), false, "flash");
            flash.Fill();
            Tw.To(flash, 0.28f, k => flash.color = new Color(1f, 1f, 0.85f, 0.85f * (1 - k)), Tw.OutCubic, () => Destroy(flash.gameObject));
            if (order == 1 && botAp) botAp.ShotOnce("slot_line_sweep");
        }

        // ------------------------------------------------------------------ nudge
        /// The hinted button never rests: its arrow keeps dipping and the light around it breathes, it never goes out.
        void StepHint()
        {
            if (hintCol < 0) return;
            float k = 0.5f + 0.5f * Mathf.Sin(Tw.Now * 5f);
            arrowIcon[hintCol].RT().anchoredPosition = new Vector2(0, ArrowY + 4f - 8f * k);
            arrowGlow[hintCol].color = new Color(1f, 0.93f, 0.6f, 0.55f + 0.45f * k);
        }

        void OnNudge(int col)
        {
            if (Locked || !run.slot.hasBoard) return;
            if (run.spinsThisWave == 0) { UI.Toast("Spin first, then Nudge"); Sfx.Play("error"); return; }
            if (run.nudgeCharges <= 0) { UI.Toast("No Nudge left: you get a new one each wave"); Sfx.Play("error"); return; }
            StartCoroutine(NudgeCo(col));
        }

        IEnumerator NudgeCo(int col)
        {
            spinning = true; bombMode = false;
            Tutorial.Clear();
            CancelDrag();
            run.nudgeCharges--;
            var steps = run.slot.Nudge(col);
            RefreshSlotUI();
            for (int i = 0; i < 9; i++) cellBg[i].sprite = FieldSkin.Panel("slot_cell");
            yield return PlaySteps(steps);
            spinning = false;
            RefreshSlotUI(true); RefreshBoard();
            TutorialAfterNudge();
        }

        // ------------------------------------------------------------------ bomb
        void ToggleBomb()
        {
            if (!run.BombUnlocked) { UI.Toast("The Bomb unlocks at Camp " + Db.BombUnlockCamp); Sfx.Play("error"); return; }
            if (Locked || !run.BombReady) return;
            bombMode = !bombMode;
            if (!bombMode) Sfx.Play("ui_back");
            RefreshSlotUI(true);
            TutorialOnBombMode();
        }

        IEnumerator BombCo(int symbol)
        {
            spinning = true; bombMode = false;
            Tutorial.Clear();
            CancelDrag();
            run.bombCharges--;
            var steps = run.slot.Bomb(symbol);
            RefreshSlotUI();
            for (int i = 0; i < 9; i++) cellBg[i].sprite = FieldSkin.Panel("slot_cell");
            yield return PlaySteps(steps);
            spinning = false;
            RefreshSlotUI(true); RefreshBoard();
            TutorialAfterBomb();
        }

        // ------------------------------------------------------------------ taps on the reels
        void OnCell(int cell)
        {
            if (Locked || sellMode || !run.slot.hasBoard) return;
            if (!bombMode) return;
            if (!run.slot.CanBomb(run.slot.board[cell])) { UI.Toast("The Joker holds this cell"); Sfx.Play("error"); return; }
            StartCoroutine(BombCo(run.slot.board[cell]));
        }

        // ------------------------------------------------------------------ field
        void EnsureView(HeroPiece p)
        {
            if (p.view != null) return;
            p.view = new UnitView(run.deck[p.deckIdx], p.xp);
            p.view.SetPos(p.pos);
        }

        void RefreshBoard()
        {
            foreach (var p in run.units)
            {
                EnsureView(p);
                if (p == dragPiece && dragging) continue;
                if (p.view.Xp != p.xp) p.view.SetXp(p.xp);
                if (p.view.unit == null) p.view.SetPos(p.pos);
                p.view.pulse = 0f;
            }
        }

        HeroPiece downPiece, dragPiece;
        Vector2 downScreen; bool dragging;
        public bool Dragging => dragging;
        HeroPiece hover; PixelLabel dropTip;      // the hero under the dragged one, and the XP and level that letting go would bring

        /// The hero under this point (its body, not its feet), nearest first.
        HeroPiece PieceAt(Vector2 world, HeroPiece ignore = null, float reach = 0.9f)
        {
            HeroPiece best = null; float bd = reach;
            foreach (var p in run.units)
            {
                if (p == ignore) continue;
                float d = Vector2.Distance(world, p.pos + new Vector2(0, 0.6f));
                if (d < bd) { bd = d; best = p; }
            }
            return best;
        }

        public void BoardDown(Vector2 screen)
        {
            downPiece = null; dragging = false;
            if (Locked) return;
            downPiece = PieceAt(Game.I.ScreenToWorld(screen));
            downScreen = screen;
        }

        public void BoardDrag(Vector2 screen)
        {
            if (downPiece == null || phase != RunPhase.Ready || spinning) return;
            if (!dragging && (screen - downScreen).magnitude > 22f * Screen.width / 1080f + 6f)
            {
                dragging = true; dragPiece = downPiece;
                dragPiece.view.BeginDrag();
                Sfx.Play("card_pick", 0.5f);
                if (!Sacrificing) SetSellMode(true);      // the lesson is the sacrifice, not the sale
            }
            if (!dragging) return;
            Vector2 world = Game.I.ScreenToWorld(screen);
            dragPiece.view.SetPos(world - new Vector2(0, 0.6f));
            SetHover(PieceAt(world, dragPiece));
            ShowDropState(screen, world - new Vector2(0, 0.6f));
        }

        bool OverSell(Vector2 screen) => !Sacrificing && RectTransformUtility.RectangleContainsScreenPoint(spinBtn.RT(), screen, Game.I.cam);
        /// Close enough to the zone to be put down there.
        static bool CanStand(Vector2 feet) => Vector2.Distance(feet, RunState.ClampToZone(feet)) < 1.2f;

        /// Colours the held hero by what letting go here does, in the order Drop checks it: red = sell or refused,
        /// green = absorb, yellow = absorb and evolve, white = stand on the ring (out of the zone: back where it came from).
        void ShowDropState(Vector2 screen, Vector2 feet)
        {
            var v = dragPiece.view;
            if (OverSell(screen)) v.DragState(null, Pal.Red);
            else if (hover != null)
            {
                Pairing(hover, out var keep, out var victim);
                bool ok = CanDropOn(victim, keep);
                v.DragState(hover.pos, !ok ? Pal.Red : Db.Form(run.LevelAfter(victim, keep)) > keep.Form ? Pal.Yellow : Pal.Green);
            }
            else v.DragState(CanStand(feet) ? RunState.ClampToZone(feet) : dragPiece.pos, Pal.White);
        }

        /// Dropping the held hero on this one: who stays and who is absorbed.
        void Pairing(HeroPiece o, out HeroPiece keep, out HeroPiece victim)
        {
            keep = RunState.Keeper(dragPiece, o);
            victim = keep == o ? dragPiece : o;
        }

        /// The XP of a sacrifice, the same words while the hero is held and after it: a hero of the same kind says why it is more.
        static string XpText(int xp, bool same) => (same ? "SAME HERO  +" : "+") + xp + " XP";

        void SetHover(HeroPiece o)
        {
            if (o != hover)
            {
                if (hover != null && hover.view != null) { hover.view.pulse = 0; hover.view.SetFaded(false); }
                hover = o;
                if (dropTip) Destroy(dropTip.gameObject);
                dropTip = null;
                if (o == null) return;
                Pairing(o, out var keep, out var victim);
                bool max = !run.CanAbsorb(victim, keep), ok = CanDropOn(victim, keep), same = victim.deckIdx == keep.deckIdx;
                int to = run.LevelAfter(victim, keep);
                bool evolve = ok && Db.Form(to) > keep.Form;
                if (keep == o || !ok) o.view.pulse = 1f; else o.view.SetFaded(true);
                // above the held hero, which is drawn over the canvas; under the feet when the top bar would hide it there
                string text = max ? "X  MAX LEVEL" : XpText(run.XpAfter(victim, keep) - keep.xp, same)
                    + (!ok ? "\nTry the SAME hero!" : to > keep.level ? "\nLv " + keep.level + " > Lv " + to : "") + (evolve ? "\nEVOLVES!" : "");
                float high = 65f * Mathf.Max(2, text.Split('\n').Length);
                float foot = Game.I.WorldToCanvas(o.pos + new Vector2(0, o.view.height + 1.7f)).y - 65f;
                bool under = foot + high > Game.I.canvasRT.rect.height * 0.5f - topBar.rect.height;
                if (under) foot = Game.I.WorldToCanvas(o.pos - new Vector2(0, 1.65f)).y + 65f - high;
                dropTip = UI.Label(Game.I.worldLayer, text, 4, !ok ? Pal.Red : evolve || same ? Pal.Yellow : Pal.Green, under ? TextAnchor.UpperCenter : TextAnchor.LowerCenter, true, true);
                dropTip.wrap = false;
                float side = Mathf.Max(0f, 530f - dropTip.PreferredWidth() / 2f);      // a hero at the edge of the zone: the words stay on the screen
                dropTip.RT().sizeDelta = new Vector2(500, high);
                dropTip.RT().anchoredPosition = new Vector2(Mathf.Clamp(Game.I.WorldToCanvas(o.pos).x, -side, side), foot + high / 2f);
            }
        }

        public void BoardUp(Vector2 screen)
        {
            if (downPiece == null) return;
            var p = downPiece; downPiece = null;
            if (dragging) { Drop(screen); return; }
            if (phase != RunPhase.Ready || spinning) return;
            if (Tutorial.Active) return;        // a missed drag must not open the hero sheet in the middle of a lesson
            Sfx.Play("ui_click", 0.5f); ShowUnit(p);
        }

        void CancelDrag()
        {
            if (dragging && dragPiece != null && dragPiece.view != null) dragPiece.view.EndDrag(true);
            SetHover(null);
            dragging = false; dragPiece = null; downPiece = null;
            if (sellMode) SetSellMode(false);
            RefreshBoard();
        }

        void SetSellMode(bool on)
        {
            sellMode = on;
            if (on && dragPiece != null)
            {
                spinBtn.image.sprite = FieldSkin.Panel("btn_red");
                spinLabel.text = "SELL";
                spinGem.enabled = true;
                spinCost.text = "+" + Db.SellPrice(dragPiece.level);
                spinCost.color = Color.white;
            }
            else RefreshSlotUI();
        }

        /// Drop a dragged hero: on the SPIN button it is sold; on another hero the lower level one of the two is absorbed;
        /// anywhere else in the zone it simply stands there.
        void Drop(Vector2 screen)
        {
            var p = dragPiece;
            SetHover(null);
            dragging = false; dragPiece = null;
            p.view.EndDrag();
            Vector2 world = Game.I.ScreenToWorld(screen);
            bool overSell = OverSell(screen);
            SetSellMode(false);
            if (overSell)
            {
                if (!run.CanSell(p)) { UI.Toast("You cannot sell your last hero"); Sfx.Play("error"); }
                else
                {
                    int free = run.freeSpins, g = run.Sell(p);
                    Fx.Play("coin_burst", p.view.Pos);
                    p.view.Destroy(); p.view = null;
                    Sfx.Play("sell");
                    UI.Toast("+" + g + " gold" + (run.freeSpins > free ? "   Bounty: +1 free spin" : ""));
                }
                RefreshBoard(); RefreshSlotUI();
                return;
            }
            var o = PieceAt(world, p);
            Vector2 feet = world - new Vector2(0, 0.6f);
            if (o != null)
            {
                var keep = RunState.Keeper(p, o); var victim = keep == p ? o : p;
                if (CanDropOn(victim, keep))
                {
                    Vector2 from = victim.view.Pos;
                    bool same = p.deckIdx == o.deckIdx;
                    int gain = -keep.level, xp = -keep.xp;
                    bool evolved = run.Merge(p, o);
                    gain += keep.level; xp += keep.xp;
                    victim.view.Destroy(); victim.view = null;
                    if (Sacrificing) Tutorial.Clear();
                    RefreshBoard(); RefreshSlotUI();
                    AbsorbFx(keep, from, gain, xp, same, evolved);
                    return;
                }
                UI.Toast(run.CanAbsorb(victim, keep) ? "Drop it on the same hero for extra XP!" : "This hero is at the highest level"); Sfx.Play("error");
            }
            else if (CanStand(feet)) { p.pos = RunState.ClampToZone(feet); Fx.Play("smoke_poof", p.pos + new Vector2(0, 0.15f), 0.5f); Sfx.Play("ui_click"); }
            RefreshBoard(); RefreshSlotUI();
        }

        /// The sacrificed hero turns into light that streams into the other one; an evolution then asks for a skill.
        void AbsorbFx(HeroPiece o, Vector2 from, int gain, int xp, bool same, bool evolved)
        {
            Fx.Play("smoke_poof", from + new Vector2(0, 0.6f), 0.9f);
            Fx.Play("merge_burst", o.pos + new Vector2(0, 0.7f));
            Fx.Text(o.pos + new Vector2(0, o.view.height + 0.3f), XpText(xp, same) + (gain == 0 ? "" : "\n+" + gain + (gain == 1 ? " LEVEL" : " LEVELS")), same ? Pal.Yellow : Pal.Green, 4);
            Sfx.Play("merge");
            if (!lab) Meta.Track("merge");
            if (!evolved) { if (NextPick() == null) TutorialAfterMerge(); return; }
            Fx.Play("level_up", o.pos, 1.5f);       // both sheets have their pivot on the ground: play them on the feet
            Fx.Play("star_fall", o.pos, 1.2f);
            Sfx.Play("level_up");
            CutIn.Warm(run.deck[o.deckIdx], o.picks.Count + 2);
            evolveAt = Time.unscaledTime + EvolveDelay;
        }
    }
}
