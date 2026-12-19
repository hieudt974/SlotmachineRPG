using System.Collections;
using System.Collections.Generic;
using UnityEngine;
using UnityEngine.UI;

namespace SB
{
    /// Slot machine panel (spin / nudge / hold) and the hero board (drag, merge, sell).
    public partial class RunController
    {
        const float X0 = 270f, Y0 = 150f;      // top-left of the slot frame inside the panel
        readonly Image[] cellBg = new Image[9];
        readonly Image[] sym = new Image[9];
        readonly RectTransform[] cellRT = new RectTransform[9];
        readonly Image[] lockOv = new Image[3];
        readonly Button[] colBtn = new Button[3];
        readonly Button[] arrowBtn = new Button[12];   // 0-2 column up, 3-5 column down, 6-8 row left, 9-11 row right
        Button spinBtn, battleBtn;
        PixelLabel spinLabel, spinCost;
        Image spinGem, leverImg;
        bool spinning, sellMode;

        static Vector2 CellCenter(int cell) => new Vector2(X0 + 116 + 120 * (cell % 3), Y0 + 108 + 120 * (cell / 3));
        static T At<T>(T c, float cx, float cy, float w, float h) where T : Component => c.TL(cx - w / 2f, cy - h / 2f, w, h);

        void BuildSlotPanel()
        {
            slotPanel = UI.Rect(hud, "slotPanel");
            slotPanel.BottomBar(0, PanelH);
            var bg = UI.Img(slotPanel, Art.Bg("bg_slot"), true, "bg");
            bg.TL(0, 0, 1080, 1200);
            UI.Solid(slotPanel, Pal.Ink, false, "edge").TL(0, -8, 1080, 12);

            infoLabel = UI.Label(slotPanel, "", 3, Pal.Cream, TextAnchor.MiddleLeft, false, true).TL(30, 14, 720, 60);
            infoLabel.wrap = false;
            nudgeLabel = UI.Label(slotPanel, "", 3, Pal.Cyan, TextAnchor.MiddleRight, false, true).TR(30, 14, 300, 60);
            nudgeLabel.wrap = false;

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
            }
            var frame = UI.Img(slotPanel, Art.UI("slot_frame"), false, "frame");
            frame.TL(X0, Y0, 480, 448);
            leverImg = UI.Img(slotPanel, Art.UI("slot_lever_up"), true, "lever");
            leverImg.TL(X0 + 472, Y0, 96, 256);
            var lb = leverImg.gameObject.AddComponent<Button>(); lb.transition = Selectable.Transition.None;
            lb.onClick.AddListener(OnSpinButton);

            for (int c = 0; c < 3; c++)
            {
                int col = c;
                float cx = X0 + 116 + 120 * c;
                var ov = UI.Solid(slotPanel, new Color(0f, 0.6f, 0.86f, 0.38f), false, "lock" + c);
                At(ov, cx, Y0 + 228, 112, 352);
                UI.Img(ov.transform, Art.UI("slot_lock")).C(0, 0, 80, 80);
                lockOv[c] = ov;
                var hit = UI.Solid(slotPanel, new Color(0, 0, 0, 0), true, "col" + c);
                At(hit, cx, Y0 + 228, 116, 356);
                colBtn[c] = hit.gameObject.AddComponent<Button>();
                colBtn[c].transition = Selectable.Transition.None;
                colBtn[c].onClick.AddListener(() => OnColumn(col));
            }

            // 12 nudge arrows
            for (int i = 0; i < 12; i++)
            {
                int id = i, k = i % 3;
                var b = UI.Btn(slotPanel, "btn_blue", null, () => OnNudge(id));
                float rot;
                if (i < 3) { At(b, X0 + 116 + 120 * k, Y0 - 44, 80, 76); rot = 90; }
                else if (i < 6) { At(b, X0 + 116 + 120 * k, Y0 + 448 + 44, 80, 76); rot = -90; }
                else if (i < 9) { At(b, X0 - 52, Y0 + 108 + 120 * k, 80, 76); rot = 180; }
                else { At(b, X0 + 620, Y0 + 108 + 120 * k, 80, 76); rot = 0; }
                var ic = UI.Img(b.transform, Art.UI("slot_arrow"));
                ic.C(0, 4, 44, 44);
                ic.transform.localRotation = Quaternion.Euler(0, 0, rot);
                arrowBtn[i] = b;
            }

            spinBtn = UI.Btn(slotPanel, "btn_green", "SPIN", OnSpinButton, 6);
            spinBtn.TL(40, 694, 600, 150);
            spinLabel = spinBtn.LabelOf();
            spinLabel.RT().Fill(20, 16, 220, 8);
            spinGem = UI.Icon(spinBtn.transform, "gem", 64); spinGem.RC(130, 6, 64, 64);
            spinCost = UI.Label(spinBtn.transform, "3", 5, Color.white, TextAnchor.MiddleLeft, true, true).RC(20, 6, 104, 70);
            spinCost.wrap = false;
            battleBtn = UI.Btn(slotPanel, "btn_red", "BATTLE", StartBattle, 4);
            battleBtn.TL(660, 694, 380, 150);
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
            bool joker = s == SlotMachine.Joker;
            im.RT().sizeDelta = joker ? new Vector2(104, 104) : new Vector2(128, 128);
            im.RT().anchoredPosition = new Vector2(0, (joker ? 0 : 10) + yOff);
            im.color = dim ? new Color(0.62f, 0.62f, 0.7f, 0.85f) : Color.white;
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
            for (int c = 0; c < 3; c++) lockOv[c].gameObject.SetActive(slot.holdCol == c);
            bool can = slot.hasBoard && !spinning;
            foreach (var b in arrowBtn) b.interactable = can;
            int nc = run.NudgeCost;
            nudgeLabel.text = !slot.hasBoard ? "" : nc == 0 ? "Nudge: FREE" : "Nudge: " + nc + " gem";
            if (!sellMode)
            {
                spinBtn.image.sprite = Art.UI("btn_green");
                spinLabel.text = "SPIN";
                int cost = run.SpinCost;
                spinGem.enabled = cost > 0;
                spinCost.text = cost > 0 ? cost.ToString() : "FREE";
                spinCost.color = cost > run.gems ? Pal.Red : Color.white;
            }
            if (string.IsNullOrEmpty(infoLabel.text) || infoLabel.text.StartsWith("Tap"))
                infoLabel.text = slot.hasBoard ? "Tap a column to HOLD - arrows to NUDGE" : "Tap SPIN to summon heroes";
            gemLabel.text = run.gems.ToString();
        }

        // ------------------------------------------------------------------ spin
        void OnSpinButton()
        {
            if (phase != RunPhase.Ready || spinning || sellMode) return;
            if (run.SpinCost > run.gems)
            {
                UI.Toast("Out of gems! Tap BATTLE to start the wave.");
                Sfx.Play("error");
                Tw.Punch(battleBtn.transform);
                return;
            }
            StartCoroutine(SpinCo());
        }

        IEnumerator SpinCo()
        {
            spinning = true;
            Tutorial.Clear();
            CancelDrag();
            var slot = run.slot;
            int hold = slot.holdCol;
            TutorialBeforeSpin();
            var hits = slot.Spin();
            Meta.Track("spin");
            Sfx.Play("spin_start");
            leverImg.sprite = Art.UI("slot_lever_down");
            RefreshSlotUI();
            float[] stop = { Db.FirstReelStop, Db.FirstReelStop + Db.ReelStopInterval, Db.FirstReelStop + 2 * Db.ReelStopInterval };
            if (hold != 2 && SlotMachine.Anticipation(slot.board)) stop[2] += Db.AnticipationDelay;
            var done = new bool[3];
            if (hold >= 0) done[hold] = true;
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
                        for (int r = 0; r < 3; r++) { SetSymbol(r * 3 + c, slot.board[r * 3 + c]); Tw.Punch(cellRT[r * 3 + c], 0.08f, 0.15f); }
                        Sfx.Play("reel_stop", 0.8f);
                    }
                    else
                    {
                        float off = Mathf.Repeat(t * 900f + c * 37f, 120f) - 60f;
                        for (int r = 0; r < 3; r++)
                        {
                            int cell = r * 3 + c;
                            if (swap) SetSymbol(cell, Random.Range(0, 6), false, -off);
                            else sym[cell].RT().anchoredPosition = new Vector2(0, 10 - off);
                        }
                    }
                }
                yield return null;
            }
            leverImg.sprite = Art.UI("slot_lever_up");
            RefreshSlotUI();
            yield return ProcessHits(hits);
            spinning = false;
            RefreshSlotUI(true); RefreshBoard();
            if (hits.Count == 0 && slot.hintValid && !run.tutorial) Tw.Punch(arrowBtn[HintArrow()].transform, 0.3f, 0.4f);
            TutorialAfterSpin(hits.Count);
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
                var res = run.PlaceNew(h.hero);
                if (res.kind == PlaceKind.Sold)
                {
                    UI.Toast("Field and bench are full: +" + res.gems + " gem");
                    Sfx.Play("sell");
                }
                else
                {
                    Vector2 slotWorld = RunState.SlotPos(res.loc);
                    var top = Game.I.topLayer;
                    var fly = UI.Img(top, Art.UnitIcon(run.deck[h.hero].sprite), false, "fly");
                    var frt = fly.RT();
                    frt.anchorMin = frt.anchorMax = new Vector2(0.5f, 0.5f);
                    frt.sizeDelta = new Vector2(128, 128);
                    Vector2 from = top.InverseTransformPoint(cellRT[L[1]].position);
                    Vector2 to = Game.I.WorldToCanvas(slotWorld + new Vector2(0, 0.8f));
                    Tw.To(fly, 0.26f, k =>
                    {
                        frt.anchoredPosition = Vector2.Lerp(from, to, k) + new Vector2(0, 120f * Mathf.Sin(k * Mathf.PI));
                        frt.localScale = Vector3.one * Mathf.Lerp(1.2f, 0.6f, k);
                    }, Tw.InOut, () => Destroy(fly.gameObject));
                    yield return new WaitForSecondsRealtime(0.26f);
                    if (res.kind == PlaceKind.AutoMerge)
                    {
                        if (res.piece.view != null) res.piece.view.SetTier(res.piece.tier);
                        Fx.Play("merge_burst", slotWorld + new Vector2(0, 0.7f));
                        Sfx.Play("merge");
                    }
                    else
                    {
                        EnsureView(res.piece, res.loc);
                        Fx.Play("summon_beam", slotWorld);
                        Sfx.Play("hero_spawn");
                    }
                    RefreshBoard();
                }
                yield return new WaitForSecondsRealtime(0.1f);
                beam.Fade(this);
                foreach (int c in L) cellBg[c].sprite = Art.UI("slot_cell");
                gemLabel.text = run.gems.ToString();
            }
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

        // ------------------------------------------------------------------ nudge / hold
        void OnNudge(int arrow)
        {
            if (phase != RunPhase.Ready || spinning || !run.slot.hasBoard) return;
            if (run.NudgeCost > run.gems) { UI.Toast("Not enough gems to nudge (" + run.NudgeCost + " gem)"); Sfx.Play("error"); return; }
            StartCoroutine(NudgeCo(arrow));
        }

        IEnumerator NudgeCo(int arrow)
        {
            spinning = true;
            Tutorial.Clear();
            CancelDrag();
            bool isRow = arrow >= 6; int index = arrow % 3;
            int dir = (arrow < 3 || (arrow >= 6 && arrow < 9)) ? -1 : 1;
            run.gems -= run.NudgeCost;
            var hits = run.slot.Nudge(isRow, index, dir);
            Sfx.Play("nudge");
            RefreshSlotUI();
            // slide the three symbols one cell, then snap to the new board
            float t = 0;
            while (t < 0.14f)
            {
                t += Time.unscaledDeltaTime;
                float k = Mathf.Clamp01(t / 0.14f) * 112f;
                for (int j = 0; j < 3; j++)
                {
                    int cell = isRow ? index * 3 + j : j * 3 + index;
                    sym[cell].RT().anchoredPosition = isRow ? new Vector2(dir * k, 10) : new Vector2(0, 10 - dir * k);
                }
                yield return null;
            }
            RefreshSlotUI(true);
            yield return ProcessHits(hits);
            spinning = false;
            RefreshSlotUI(true); RefreshBoard();
            TutorialAfterNudge(hits.Count);
        }

        void OnColumn(int col)
        {
            if (phase != RunPhase.Ready || spinning) return;
            var slot = run.slot;
            if (slot.holdCol == col) { slot.holdCol = -1; Sfx.Play("ui_back"); }
            else if (slot.CanHold(col)) { slot.holdCol = col; Sfx.Play("hold_lock"); }
            else
            {
                Sfx.Play("error");
                UI.Toast(!slot.hasBoard ? "Spin first!" : run.holdsUsed >= Db.HoldPerWave ? "Only 1 HOLD per wave" : "This column already made a line and cannot be held");
                return;
            }
            RefreshSlotUI();
            TutorialAfterHold();
        }

        // ------------------------------------------------------------------ board
        void EnsureView(HeroPiece p, Loc loc)
        {
            if (p.view != null) return;
            p.view = new UnitView(run.deck[p.deckIdx].sprite, true);
            p.view.SetTier(p.tier);
            p.view.SetPos(RunState.SlotPos(loc));
        }

        void RefreshBoard()
        {
            for (int b = 0; b < 2; b++)
            {
                var arr = b == 0 ? run.field : run.bench;
                for (int i = 0; i < arr.Length; i++)
                {
                    var p = arr[i];
                    if (p == null) continue;
                    var loc = new Loc(b == 1, i);
                    EnsureView(p, loc);
                    if (p == dragPiece && dragging) continue;
                    if (p.view.Tier != p.tier) p.view.SetTier(p.tier);
                    if (p.view.unit == null) p.view.SetPos(RunState.SlotPos(loc));
                    p.view.pulse = phase == RunPhase.Ready && run.MergePartner(p) != null ? 1f : 0f;
                }
            }
        }

        HeroPiece downPiece, dragPiece, lastTapPiece;
        Vector2 downScreen; bool dragging; float lastTapT;

        HeroPiece PieceAt(Vector2 world, out Loc at)
        {
            HeroPiece best = null; float bd = 0.9f; at = Loc.None;
            for (int b = 0; b < 2; b++)
            {
                var arr = b == 0 ? run.field : run.bench;
                for (int i = 0; i < arr.Length; i++)
                {
                    if (arr[i] == null) continue;
                    var loc = new Loc(b == 1, i);
                    float d = Vector2.Distance(world, RunState.SlotPos(loc) + new Vector2(0, 0.6f));
                    if (d < bd) { bd = d; best = arr[i]; at = loc; }
                }
            }
            return best;
        }

        static Loc SlotAt(Vector2 world)
        {
            Loc best = Loc.None; float bd = 1.0f;
            for (int i = 0; i < Db.FieldSlots; i++)
            {
                float d = Vector2.Distance(world, RunState.SlotPos(new Loc(false, i)) + new Vector2(0, 0.6f));
                if (d < bd) { bd = d; best = new Loc(false, i); }
            }
            for (int i = 0; i < Db.BenchSlots; i++)
            {
                float d = Vector2.Distance(world, RunState.SlotPos(new Loc(true, i)) + new Vector2(0, 0.6f));
                if (d < bd) { bd = d; best = new Loc(true, i); }
            }
            return best;
        }

        public void BoardDown(Vector2 screen)
        {
            downPiece = null; dragging = false;
            if (phase != RunPhase.Ready || spinning) return;
            downPiece = PieceAt(Game.I.ScreenToWorld(screen), out _);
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
                if (tutStep == TutMerge) Tutorial.Clear();
            }
            if (dragging) dragPiece.view.SetPos((Vector2)Game.I.ScreenToWorld(screen) - new Vector2(0, 0.6f));
        }

        public void BoardUp(Vector2 screen)
        {
            if (downPiece == null) return;
            var p = downPiece; downPiece = null;
            if (dragging) { Drop(screen); return; }
            if (phase != RunPhase.Ready || spinning) return;
            if (lastTapPiece == p && Time.unscaledTime - lastTapT < 0.45f) { lastTapPiece = null; DoMerge(p); }
            else { lastTapPiece = p; lastTapT = Time.unscaledTime; ShowInfo(p); Sfx.Play("ui_click", 0.5f); }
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
                if (!run.CanSell(p)) { UI.Toast("You cannot sell the last hero on the field"); Sfx.Play("error"); }
                else
                {
                    int g = run.Sell(p);
                    Fx.Play("coin_burst", p.view.Pos + new Vector2(0, 0.5f));
                    p.view.Destroy(); p.view = null;
                    Sfx.Play("sell");
                    UI.Toast("+" + g + " gem");
                }
                RefreshBoard(); RefreshSlotUI();
                return;
            }
            Loc from = run.Find(p), to = SlotAt(world);
            if (to.Valid && !(to.bench == from.bench && to.idx == from.idx))
            {
                var o = run.Get(to);
                if (o == null) { run.Set(from, null); run.Set(to, p); Sfx.Play("ui_click"); }
                else if (o.deckIdx == p.deckIdx && o.tier == p.tier && o.tier < Db.MaxTier)
                {
                    // merge onto the drop target
                    run.Set(from, null);
                    o.tier++; run.totalMerges++;
                    o.bonusAtk = Mathf.Max(o.bonusAtk, p.bonusAtk); o.bonusMove = Mathf.Max(o.bonusMove, p.bonusMove);
                    p.view.Destroy(); p.view = null;
                    MergeFx(o, to);
                }
                else { run.Swap(from, to); Sfx.Play("ui_click"); }
            }
            RefreshBoard(); RefreshSlotUI();
        }

        void DoMerge(HeroPiece p)
        {
            var partner = run.MergePartner(p);
            if (partner == null)
            {
                if (p.tier < Db.MaxTier) UI.Toast("Need 1 more " + run.deck[p.deckIdx].name + " of the same tier to merge");
                return;
            }
            Loc res = run.Merge(p, partner);
            if (partner.view != null) { partner.view.Destroy(); partner.view = null; }
            MergeFx(p, res);
            RefreshBoard(); RefreshSlotUI();
        }

        void MergeFx(HeroPiece p, Loc at)
        {
            Vector2 pos = RunState.SlotPos(at);
            EnsureView(p, at);
            p.view.SetTier(p.tier);
            p.view.SetPos(pos);
            Fx.Play("merge_burst", pos + new Vector2(0, 0.7f));
            Fx.Text(pos + new Vector2(0, 1.9f), Db.TierName[p.tier], Pal.Yellow, 3);
            Sfx.Play("merge");
            Meta.Track("merge");
            ShowInfo(p);
            TutorialAfterMerge();
        }

        void ShowInfo(HeroPiece p)
        {
            var def = run.deck[p.deckIdx]; var sv = run.deckSave[p.deckIdx];
            float m = Db.LevelMult(Mathf.Max(1, sv.level)) * Db.StarMult(sv.star) * Db.TierCoef[p.tier];
            infoLabel.text = def.name + " [" + Db.TierName[p.tier] + "]  ATK " + UI.Num(Mathf.RoundToInt(def.atk * m)) + "  HP " + UI.Num(Mathf.RoundToInt(def.hp * m));
        }
    }
}
