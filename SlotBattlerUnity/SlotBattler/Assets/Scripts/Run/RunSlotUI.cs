using System.Collections;
using System.Collections.Generic;
using UnityEngine;
using UnityEngine.UI;

namespace SB
{
    /// Slot machine panel (spin / nudge / merge toggle) and the hero field (free drag and drop, merge, sell).
    public partial class RunController
    {
        const float X0 = 270f, Y0 = 150f;      // top-left of the slot frame inside the panel
        readonly Image[] cellBg = new Image[9];
        readonly Image[] sym = new Image[9];
        readonly RectTransform[] cellRT = new RectTransform[9];
        readonly GameObject[] cloverOv = new GameObject[9];
        readonly Button[] cellBtn = new Button[9];
        readonly Button[] arrowBtn = new Button[12];   // 0-2 column up, 3-5 column down, 6-8 row left, 9-11 row right
        Button spinBtn, battleBtn, nudgeTool, mergeTool, x2Tool;
        PixelLabel spinLabel, spinCost, nudgeCount, mergeLabel, x2Label, unitLabel;
        Image spinGem, leverImg;
        bool spinning, sellMode, mergeMode;

        static Vector2 CellCenter(int cell) => new Vector2(X0 + 116 + 120 * (cell % 3), Y0 + 108 + 120 * (cell / 3));
        static T At<T>(T c, float cx, float cy, float w, float h) where T : Component => c.TL(cx - w / 2f, cy - h / 2f, w, h);

        void BuildSlotPanel()
        {
            slotPanel = UI.Rect(hud, "slotPanel");
            slotPanel.BottomBar(0, PanelH);
            var bg = UI.Img(slotPanel, Art.Bg("bg_slot"), true, "bg");
            bg.TL(0, 0, 1080, 1200);
            UI.Solid(slotPanel, Pal.Ink, false, "edge").TL(0, -8, 1080, 12);

            infoLabel = UI.Label(slotPanel, "", 3, Pal.Cream, TextAnchor.MiddleLeft, false, true).TL(30, 14, 760, 60);
            infoLabel.wrap = false;
            unitLabel = UI.Label(slotPanel, "", 3, Pal.Cyan, TextAnchor.MiddleRight, true, true).TR(30, 14, 300, 60);
            unitLabel.wrap = false;

            // window + cells (behind the frame)
            UI.Solid(slotPanel, Pal.Ink, false, "window").TL(X0 + 52, Y0 + 44, 368, 368);
            for (int i = 0; i < 9; i++)
            {
                var c = CellCenter(i);
                var cell = UI.Rect(slotPanel, "cell" + i);
                At(cell, c.x, c.y, 112, 112);
                cell.gameObject.AddComponent<RectMask2D>();
                cellRT[i] = cell;
                cellBg[i] = UI.Img(cell, Art.UI("slot_cell"), false, "bg").Fill();
                sym[i] = UI.Img(cell, null, false, "sym");
                sym[i].C(0, 10, 128, 128);
                // Four-Leaf Clover: the lucky cell of this wave
                var ov = UI.Solid(cell, new Color(0.39f, 0.78f, 0.3f, 0.3f), false, "clover");
                ov.Fill();
                UI.Img(ov.transform, Art.Icon("star_gold")).TR(4, 4, 40, 40).color = Pal.Green;
                cloverOv[i] = ov.gameObject;
                ov.gameObject.SetActive(false);
            }
            var frame = UI.Img(slotPanel, Art.UI("slot_frame"), false, "frame");
            frame.TL(X0, Y0, 480, 448);
            leverImg = UI.Img(slotPanel, Art.UI("slot_lever_up"), true, "lever");
            leverImg.TL(X0 + 472, Y0, 96, 256);
            var lb = leverImg.gameObject.AddComponent<Button>(); lb.transition = Selectable.Transition.None;
            lb.onClick.AddListener(OnSpinButton);

            // tap a cell: Crooked Fang swaps it with the center
            for (int i = 0; i < 9; i++)
            {
                int cell = i;
                var c = CellCenter(i);
                var hit = UI.Solid(slotPanel, new Color(0, 0, 0, 0), true, "tap" + i);
                At(hit, c.x, c.y, 116, 116);
                cellBtn[i] = hit.gameObject.AddComponent<Button>();
                cellBtn[i].transition = Selectable.Transition.None;
                cellBtn[i].onClick.AddListener(() => OnCell(cell));
            }

            // nudge arrows: columns up / down, rows left / right
            for (int i = 0; i < 12; i++)
            {
                int id = i, k = i % 3;
                var b = UI.Btn(slotPanel, "btn_blue", null, () => OnNudge(id));
                float rot;
                if (i < 3) { At(b, X0 + 116 + 120 * k, Y0 - 44, 80, 76); rot = 90; }
                else if (i < 6) { At(b, X0 + 116 + 120 * k, Y0 + 448 + 44, 80, 76); rot = 270; }
                else if (i < 9) { At(b, X0 - 52, Y0 + 108 + 120 * k, 80, 76); rot = 180; }
                else { At(b, X0 + 620, Y0 + 108 + 120 * k, 80, 76); rot = 0; }
                var ic = UI.Img(b.transform, Art.UI("slot_arrow"));
                ic.C(0, 4, 44, 44);
                ic.transform.localRotation = Quaternion.Euler(0, 0, rot);
                arrowBtn[i] = b;
            }

            // tools: nudge charges, merge mode, X2
            nudgeTool = Tool("slot_arrow", 0, () => UI.Toast("Tap an arrow to NUDGE a row or column"), out nudgeCount);
            mergeTool = Tool(null, 1, ToggleMerge, out mergeLabel);
            mergeLabel.text = "MERGE"; mergeLabel.RT().Fill(4, 4, 4, 4);
            x2Tool = Tool(null, 2, ToggleX2, out x2Label);
            x2Label.text = "X2"; x2Label.RT().Fill(4, 4, 4, 4);

            spinBtn = UI.Btn(slotPanel, "btn_green", "SPIN", OnSpinButton, 6);
            spinBtn.TL(40, 694, 600, 150);
            spinLabel = spinBtn.LabelOf();
            spinLabel.RT().Fill(20, 16, 260, 8);
            spinGem = UI.Icon(spinBtn.transform, "gold", 64); spinGem.RC(170, 6, 64, 64);
            spinCost = UI.Label(spinBtn.transform, "100", 5, Color.white, TextAnchor.MiddleLeft, true, true).RC(20, 6, 144, 70);
            spinCost.wrap = false;
            battleBtn = UI.Btn(slotPanel, "btn_red", "BATTLE", StartBattle, 4);
            battleBtn.TL(660, 694, 380, 150);
        }

        Button Tool(string icon, int row, System.Action onTap, out PixelLabel count)
        {
            var b = UI.Btn(slotPanel, "btn_blue", null, () => onTap());
            b.TL(18, Y0 + 30 + row * 140, 140, 124);
            if (icon != null)
            {
                var ic = UI.Img(b.transform, Art.UI(icon));
                ic.C(0, 16, 60, 60);
                if (icon == "slot_arrow") ic.transform.localRotation = Quaternion.Euler(0, 0, 90);
            }
            count = UI.Label(b.transform, "x1", 3, Color.white, TextAnchor.MiddleCenter, true, true).BC(0, 8, 130, 44);
            count.wrap = false;
            return b;
        }

        Sprite SymbolSprite(int s)
        {
            if (s == SlotMachine.Joker) return Art.UI("slot_joker");
            if (s < 0 || s >= 5) return null;
            return Art.UnitIcon(run.deck[s].sprite);
        }

        void SetSymbol(int cell, int s, bool dim = false, float yOff = 0)
        {
            var im = sym[cell];
            im.sprite = SymbolSprite(s);
            im.enabled = im.sprite != null;
            bool flat = s >= SlotMachine.Joker;
            im.RT().sizeDelta = flat ? new Vector2(104, 104) : new Vector2(128, 128);
            im.RT().anchoredPosition = new Vector2(0, (flat ? 0 : 10) + yOff);
            im.color = dim ? new Color(0.62f, 0.62f, 0.7f, 0.85f) : Color.white;
        }

        void ShowBoard(int[] b)
        {
            for (int i = 0; i < 9; i++) SetSymbol(i, b[i]);
        }

        void RefreshSlotUI(bool cells = false)
        {
            var slot = run.slot;
            if (cells)
                for (int i = 0; i < 9; i++)
                {
                    SetSymbol(i, slot.hasBoard ? slot.board[i] : -1, slot.marked[i]);
                    cellBg[i].sprite = Art.UI("slot_cell");
                }
            for (int i = 0; i < 9; i++) cloverOv[i].SetActive(run.cloverCell == i);
            bool can = slot.hasBoard && !spinning;
            foreach (var b in arrowBtn) b.interactable = can && run.nudgeCharges > 0;
            nudgeCount.text = "x" + run.nudgeCharges;
            mergeTool.image.sprite = Art.UI(mergeMode ? "btn_yellow" : "btn_blue");
            x2Tool.gameObject.SetActive(run.Has("slot_x2"));
            x2Tool.image.sprite = Art.UI(run.x2Armed ? "btn_yellow" : "btn_blue");
            unitLabel.text = "UNITS " + run.units.Count + "/" + run.unitLimit;
            unitLabel.color = run.AtLimit ? Pal.Red : Pal.Cyan;
            if (!sellMode)
            {
                bool full = run.AtLimit;
                spinBtn.image.sprite = Art.UI(full ? "btn_grey" : "btn_green");
                spinLabel.text = full ? "FULL" : "SPIN";
                int cost = run.SpinCost + (run.x2Armed ? RunState.X2Cost : 0);
                spinGem.enabled = cost > 0;
                spinCost.text = cost > 0 ? cost.ToString() : "FREE";
                spinCost.color = cost > run.gold ? Pal.Red : Color.white;
            }
            if (run.fangReady) infoLabel.text = "FANG: tap a cell to swap it with the center";
            else if (mergeMode) infoLabel.text = "MERGE: drag a hero onto its twin";
            else if (string.IsNullOrEmpty(infoLabel.text) || infoLabel.text.StartsWith("Tap") || infoLabel.text.StartsWith("FANG") || infoLabel.text.StartsWith("MERGE") || infoLabel.text.StartsWith("Field"))
                infoLabel.text = run.AtLimit ? "Field is full: MERGE or SELL to spin" : !slot.hasBoard ? "Tap SPIN to summon heroes" : "Tap an arrow to NUDGE - drag heroes to move";
            gemLabel.text = run.gold.ToString();
        }

        // ------------------------------------------------------------------ spin
        void OnSpinButton()
        {
            if (phase != RunPhase.Ready || spinning || sellMode) return;
            if (run.AtLimit)
            {
                UI.Toast("Field is full (" + run.units.Count + "/" + run.unitLimit + "): MERGE or SELL a hero to spin again");
                Sfx.Play("error");
                Tw.Punch(mergeTool.transform);
                return;
            }
            if (!run.CanAffordSpin)
            {
                UI.Toast("Out of gold! Tap BATTLE to start the wave.");
                Sfx.Play("error");
                Tw.Punch(battleBtn.transform);
                return;
            }
            StartCoroutine(SpinCo());
        }

        void ToggleX2()
        {
            if (phase != RunPhase.Ready || spinning) return;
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
            Meta.Track("spin");
            Sfx.Play("spin_start");
            leverImg.sprite = Art.UI("slot_lever_down");
            RefreshSlotUI();
            if (slot.golden) Banner("GOLDEN SPIN", "Heroes arrive 1 Tier higher", Pal.Gold);
            yield return PlaySteps(steps);
            spinning = false;
            RefreshSlotUI(true); RefreshBoard();
            bool hit = steps[steps.Count - 1].hits.Count > 0;
            if (!hit && slot.hintValid && !run.tutorial && run.nudgeCharges > 0) Tw.Punch(arrowBtn[HintArrow()].transform, 0.3f, 0.4f);
            TutorialAfterSpin(hit ? 1 : 0);
        }

        /// Play what the slot machine did: the spin, then every card that reacted, each with its own hits.
        IEnumerator PlaySteps(List<SlotStep> steps)
        {
            foreach (var st in steps)
            {
                if (st.card != null)
                {
                    yield return new WaitForSecondsRealtime(0.25f);
                    CellPop(1, Db.Card(st.card).name, Pal.Yellow);
                    Sfx.Play("card_pick", 0.7f);
                }
                switch (st.kind)
                {
                    case StepKind.Spin:
                    {
                        float[] stop = { Db.FirstReelStop, Db.FirstReelStop + Db.ReelStopInterval, Db.FirstReelStop + 2 * Db.ReelStopInterval };
                        if (SlotMachine.Anticipation(st.board)) stop[2] += Db.AnticipationDelay;
                        yield return ReelAnim(stop, new bool[9], st.board);
                        leverImg.sprite = Art.UI("slot_lever_up");
                        break;
                    }
                    case StepKind.Respin:
                    {
                        var held = new bool[9];
                        for (int i = 0; i < 9; i++) { held[i] = !st.changed[i]; cellBg[i].sprite = Art.UI("slot_cell"); }
                        Sfx.Play("spin_start", 0.7f);
                        float s = Db.FirstReelStop + 0.1f;
                        yield return ReelAnim(new[] { s, s + 0.06f, s + 0.12f }, held, st.board);
                        break;
                    }
                    case StepKind.Nudge:
                    {
                        Sfx.Play("nudge");
                        float t = 0;
                        while (t < 0.14f)
                        {
                            t += Time.unscaledDeltaTime;
                            float k = Mathf.Clamp01(t / 0.14f) * 112f;
                            for (int j = 0; j < 3; j++)
                            {
                                int cell = st.nudgeRow ? st.nudgeIndex * 3 + j : j * 3 + st.nudgeIndex;
                                sym[cell].RT().anchoredPosition = st.nudgeRow ? new Vector2(st.nudgeDir * k, 10) : new Vector2(0, 10 - st.nudgeDir * k);
                            }
                            yield return null;
                        }
                        break;
                    }
                    default:
                    {
                        // patched cells pop, cascading cells drop in from above
                        for (int i = 0; i < 9; i++) if (st.changed[i]) { SetSymbol(i, st.board[i]); Tw.Punch(cellRT[i], 0.25f, 0.2f); cellBg[i].sprite = Art.UI("slot_cell"); }
                        if (st.kind == StepKind.Cascade)
                        {
                            float t = 0;
                            while (t < 0.16f)
                            {
                                t += Time.unscaledDeltaTime;
                                float off = 120f * (1f - Mathf.Clamp01(t / 0.16f));
                                for (int i = 0; i < 9; i++)
                                    if (st.changed[i]) sym[i].RT().anchoredPosition = new Vector2(0, (st.board[i] >= SlotMachine.Joker ? 0 : 10) + off);
                                yield return null;
                            }
                        }
                        Sfx.Play("reel_stop", 0.8f);
                        yield return new WaitForSecondsRealtime(0.12f);
                        break;
                    }
                }
                ShowBoard(st.board);
                yield return ProcessHits(st.hits);
            }
        }

        /// Reels spin and stop column by column; held cells stay still.
        IEnumerator ReelAnim(float[] stop, bool[] held, int[] board)
        {
            var done = new bool[3];
            float t = 0, swapT = 0;
            while (!(done[0] && done[1] && done[2]))
            {
                t += Time.unscaledDeltaTime; swapT -= Time.unscaledDeltaTime;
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
                            SetSymbol(cell, board[cell]); Tw.Punch(cellRT[cell], 0.08f, 0.15f); any = true;
                        }
                        if (any) Sfx.Play("reel_stop", 0.8f);
                    }
                    else
                    {
                        float off = Mathf.Repeat(t * 900f + c * 37f, 120f) - 60f;
                        for (int r = 0; r < 3; r++)
                        {
                            int cell = r * 3 + c;
                            if (held[cell]) continue;
                            if (swap) SetSymbol(cell, Random.Range(0, 6), false, -off);
                            else sym[cell].RT().anchoredPosition = new Vector2(0, 10 - off);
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
            Tw.To(l, 0.9f, k => { if (rt) { rt.anchoredPosition = a + new Vector2(0, 70f * k); l.color = new Color(c.r, c.g, c.b, 1 - k * k); } }, Tw.Linear, () => { if (l) Destroy(l.gameObject); });
        }

        int HintArrow()
        {
            var s = run.slot;
            if (!s.hintIsRow) return s.hintDir < 0 ? s.hintIndex : 3 + s.hintIndex;
            return s.hintDir < 0 ? 6 + s.hintIndex : 9 + s.hintIndex;
        }

        IEnumerator ProcessHits(List<LineHit> hits)
        {
            if (hits.Count == 0) yield break;
            if (hits.Count >= 2) { Sfx.Play("jackpot"); Banner(hits.Count + " LINES!", "Big win", Pal.Gold); }
            foreach (var h in hits)
            {
                var L = SlotMachine.Lines[h.line];
                Sfx.Play("line_win");
                var beam = new LineBeam();
                yield return LineSweep(L, beam);
                if (h.count > 1) CellPop(L[1], "x" + h.count, Pal.Yellow);
                for (int k = 0; k < h.count; k++)
                {
                    var piece = run.PlaceNew(h.hero, h.tier);
                    yield return LandPiece(piece, cellRT[L[1]]);
                }
                yield return new WaitForSecondsRealtime(0.1f);
                beam.Fade(this);
                foreach (int c in L) cellBg[c].sprite = Art.UI("slot_cell");
                unitLabel.text = "UNITS " + run.units.Count + "/" + run.unitLimit;
                unitLabel.color = run.AtLimit ? Pal.Red : Pal.Cyan;
            }
        }

        /// A summoned hero flies from the slot to its place on the field.
        IEnumerator LandPiece(HeroPiece piece, RectTransform from)
        {
            var top = Game.I.topLayer;
            var fly = UI.Img(top, Art.UnitIcon(run.deck[piece.deckIdx].sprite), false, "fly");
            var frt = fly.RT();
            frt.anchorMin = frt.anchorMax = new Vector2(0.5f, 0.5f);
            frt.sizeDelta = new Vector2(128, 128);
            Vector2 a = top.InverseTransformPoint(from.position);
            Vector2 to = Game.I.WorldToCanvas(piece.pos + new Vector2(0, 0.8f));
            Tw.To(fly, 0.26f, k =>
            {
                frt.anchoredPosition = Vector2.Lerp(a, to, k) + new Vector2(0, 120f * Mathf.Sin(k * Mathf.PI));
                frt.localScale = Vector3.one * Mathf.Lerp(1.2f, 0.6f, k);
            }, Tw.InOut, () => Destroy(fly.gameObject));
            yield return new WaitForSecondsRealtime(0.26f);
            EnsureView(piece);
            Fx.Play("summon_beam", piece.pos);
            Sfx.Play("hero_spawn");
            if (piece.tier > 1) Fx.Text(piece.pos + new Vector2(0, 1.9f), Db.TierName[piece.tier], Pal.Yellow, 3);
            RefreshBoard();
        }

        /// The glowing bar drawn over a winning line; it stays lit until its hero has landed on the board.
        class LineBeam
        {
            public RectTransform root;
            public Image glow, core;
            public Coroutine pulse;

            public void Fade(MonoBehaviour owner)
            {
                if (!root) return;
                Tw.Stop(pulse);
                var r = root; Image g = glow, c = core;
                float ga = g.color.a, ca = c.color.a;
                Tw.To(owner, 0.18f, k =>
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
            const float ext = 46f;                       // the beam reaches past the outer cells' centres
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

            var head = UI.Img(root, Art.Icon("star_gold"), false, "spark");
            var hrt = head.RT();
            hrt.anchorMin = hrt.anchorMax = new Vector2(0f, 0.5f);
            hrt.sizeDelta = new Vector2(76f, 76f);

            const float dur = 0.36f;
            var lit = new bool[3];
            float t = 0;
            while (t < dur)
            {
                t += Time.unscaledDeltaTime;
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
                t += Time.unscaledDeltaTime;
                glow.color = new Color(glow.color.r, glow.color.g, glow.color.b, 0.5f + 0.25f * Mathf.Sin(t * 18f));
                yield return null;
            }
        }

        void LightCell(int c, int order)
        {
            cellBg[c].sprite = Art.UI("slot_cell_hit");
            sym[c].color = Color.white;
            Tw.Punch(cellRT[c], 0.2f, 0.24f);
            Sfx.Play("reel_tick", 0.6f + 0.15f * order);
            var flash = UI.Solid(cellRT[c], new Color(1f, 1f, 0.85f, 0.85f), false, "flash");
            flash.Fill();
            Tw.To(flash, 0.28f, k => flash.color = new Color(1f, 1f, 0.85f, 0.85f * (1 - k)), Tw.OutCubic, () => Destroy(flash.gameObject));
            if (order == 1 && botAp) botAp.ShotOnce("slot_line_sweep");
        }

        // ------------------------------------------------------------------ nudge
        void OnNudge(int arrow)
        {
            if (phase != RunPhase.Ready || spinning || !run.slot.hasBoard) return;
            if (run.nudgeCharges <= 0) { UI.Toast("No NUDGE left this wave"); Sfx.Play("error"); return; }
            StartCoroutine(NudgeCo(arrow));
        }

        IEnumerator NudgeCo(int arrow)
        {
            spinning = true;
            Tutorial.Clear();
            CancelDrag();
            bool isRow = arrow >= 6; int index = arrow % 3;
            int dir = (arrow < 3 || (arrow >= 6 && arrow < 9)) ? -1 : 1;
            run.nudgeCharges--;
            int before = run.nudgeCharges;
            var st = run.slot.Nudge(isRow, index, dir);
            RefreshSlotUI();
            yield return PlaySteps(new List<SlotStep> { st });
            if (run.nudgeCharges > before) UI.Toast("Golden Crest: the Nudge is free");
            spinning = false;
            RefreshSlotUI(true); RefreshBoard();
            TutorialAfterNudge(st.hits.Count);
        }

        // ------------------------------------------------------------------ crooked fang
        void OnCell(int cell)
        {
            if (phase != RunPhase.Ready || spinning || sellMode || !run.fangReady) return;
            if (cell == SlotMachine.Center) { UI.Toast("Tap another cell to swap it with the center"); return; }
            StartCoroutine(FangCo(cell));
        }

        IEnumerator FangCo(int cell)
        {
            spinning = true;
            Tutorial.Clear();
            CancelDrag();
            var st = run.slot.Fang(cell);
            infoLabel.text = "";
            yield return PlaySteps(new List<SlotStep> { st });
            spinning = false;
            RefreshSlotUI(true); RefreshBoard();
        }

        // ------------------------------------------------------------------ field
        void EnsureView(HeroPiece p)
        {
            if (p.view != null) return;
            p.view = new UnitView(run.deck[p.deckIdx].sprite, true);
            p.view.SetTier(p.tier);
            p.view.SetPos(p.pos);
        }

        void RefreshBoard()
        {
            foreach (var p in run.units)
            {
                EnsureView(p);
                if (p == dragPiece && dragging) continue;
                if (p.view.Tier != p.tier) p.view.SetTier(p.tier);
                if (p.view.unit == null) p.view.SetPos(p.pos);
                p.view.pulse = phase == RunPhase.Ready && mergeMode && run.MergePartner(p) != null ? 1f : 0f;
            }
        }

        void ToggleMerge()
        {
            if (phase != RunPhase.Ready || spinning) return;
            mergeMode = !mergeMode;
            Sfx.Play(mergeMode ? "ui_click" : "ui_back");
            if (mergeMode)
            {
                bool any = false;
                foreach (var p in run.units) if (run.MergePartner(p) != null) { any = true; break; }
                if (!any) UI.Toast("No pair yet: merging needs 2 of the same hero at the same tier");
            }
            RefreshSlotUI(); RefreshBoard();
            TutorialAfterMergeToggle();
        }

        HeroPiece downPiece, dragPiece;
        Vector2 downScreen; bool dragging;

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
            if (phase != RunPhase.Ready || spinning) return;
            downPiece = PieceAt(Game.I.ScreenToWorld(screen));
            downScreen = screen;
        }

        public void BoardDrag(Vector2 screen)
        {
            if (downPiece == null || phase != RunPhase.Ready || spinning) return;
            if (!dragging && (screen - downScreen).magnitude > 22f * Screen.width / 1080f + 6f)
            {
                dragging = true; dragPiece = downPiece;
                dragPiece.view.dragging = true;
                SetSellMode(true);
            }
            if (dragging) dragPiece.view.SetPos((Vector2)Game.I.ScreenToWorld(screen) - new Vector2(0, 0.6f));
        }

        public void BoardUp(Vector2 screen)
        {
            if (downPiece == null) return;
            var p = downPiece; downPiece = null;
            if (dragging) { Drop(screen); return; }
            if (phase != RunPhase.Ready || spinning) return;
            ShowInfo(p); Sfx.Play("ui_click", 0.5f);
        }

        void CancelDrag()
        {
            if (dragging && dragPiece != null && dragPiece.view != null) dragPiece.view.dragging = false;
            dragging = false; dragPiece = null; downPiece = null;
            if (sellMode) SetSellMode(false);
            RefreshBoard();
        }

        void SetSellMode(bool on)
        {
            sellMode = on;
            if (on && dragPiece != null)
            {
                spinBtn.image.sprite = Art.UI("btn_red");
                spinLabel.text = "SELL";
                spinGem.enabled = true;
                spinCost.text = "+" + Db.SellPrice(dragPiece.tier);
                spinCost.color = Color.white;
            }
            else RefreshSlotUI();
        }

        /// Drop a dragged hero: on the SPIN button it is sold; on another hero it merges (MERGE mode) or swaps places;
        /// anywhere else in the zone it simply stands there.
        void Drop(Vector2 screen)
        {
            var p = dragPiece;
            dragging = false; dragPiece = null;
            p.view.dragging = false;
            Vector2 world = Game.I.ScreenToWorld(screen);
            bool overSell = RectTransformUtility.RectangleContainsScreenPoint(spinBtn.RT(), screen, Game.I.cam);
            SetSellMode(false);
            if (overSell)
            {
                if (!run.CanSell(p)) { UI.Toast("You cannot sell your last hero"); Sfx.Play("error"); }
                else
                {
                    int g = run.Sell(p);
                    Fx.Play("coin_burst", p.view.Pos + new Vector2(0, 0.5f));
                    p.view.Destroy(); p.view = null;
                    Sfx.Play("sell");
                    UI.Toast("+" + g + " gold");
                }
                RefreshBoard(); RefreshSlotUI();
                return;
            }
            var o = PieceAt(world, p);
            Vector2 feet = world - new Vector2(0, 0.6f);
            if (o != null && mergeMode)
            {
                if (run.CanMerge(p, o))
                {
                    run.Merge(p, o);
                    p.view.Destroy(); p.view = null;
                    MergeFx(o);
                }
                else
                {
                    UI.Toast(o.tier >= Db.MaxTier && o.deckIdx == p.deckIdx ? "This hero is at the highest tier" : "Only the same hero at the same tier can merge");
                    Sfx.Play("error");
                }
            }
            else if (o != null) { var t = o.pos; o.pos = p.pos; p.pos = t; Sfx.Play("ui_click"); }
            else if (Vector2.Distance(feet, RunState.ClampToZone(feet)) < 1.2f) { p.pos = RunState.ClampToZone(feet); Sfx.Play("ui_click"); }
            RefreshBoard(); RefreshSlotUI();
        }

        void MergeFx(HeroPiece p)
        {
            EnsureView(p);
            p.view.SetTier(p.tier);
            p.view.SetPos(p.pos);
            Fx.Play("merge_burst", p.pos + new Vector2(0, 0.7f));
            string unlock = p.tier == Db.SkillTier ? "SKILL UNLOCKED" : p.tier == Db.PassiveTier ? "PASSIVE UNLOCKED" : Db.TierName[p.tier];
            Fx.Text(p.pos + new Vector2(0, 1.9f), unlock, Pal.Yellow, 3);
            Sfx.Play("merge");
            Meta.Track("merge");
            ShowInfo(p);
            TutorialAfterMerge();
        }

        void ShowInfo(HeroPiece p)
        {
            var def = run.deck[p.deckIdx]; var sv = run.deckSave[p.deckIdx];
            float m = Db.LevelMult(Mathf.Max(1, sv.level)) * Db.StarMult(sv.star) * Db.TierCoef[p.tier];
            string skill = p.tier >= Db.SkillTier ? def.skillName : "no skill yet";
            infoLabel.text = def.name + " T" + p.tier + "  ATK " + UI.Num(Mathf.RoundToInt(def.atk * m)) + "  HP " + UI.Num(Mathf.RoundToInt(def.hp * m)) + "  " + skill;
        }
    }
}
