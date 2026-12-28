using System.Collections;
using UnityEngine;
using UnityEngine.UI;

namespace SB
{
    /// Card effects on the slot machine that tell a story of their own (the plain steps are in RunSlotUI.PlaySteps).
    /// Everything runs on Tw's clock and calls HoldSlot, so slow motion works and the buttons wait for it.
    public partial class RunController
    {
        // ------------------------------------------------------------------ Twin Cherries: a column is copied onto another one
        const string TwinCherries = "slot_twin_cherries";
        const float CopyScan = 0.30f, CopyLift = 0.12f, CopyFly = 0.36f, CopyTwin = 0.50f, CopyFade = 0.16f;

        /// Like a photocopier: a light runs down the column, a copy of it peels off (the column itself stays), flies over to the
        /// other one and slams onto it. Then both light up together as twins. The rest of the board steps back meanwhile.
        IEnumerator CopyColumnCo(int from, int to, int[] board)
        {
            for (int i = 0; i < 9; i++) cellBg[i].sprite = FieldSkin.Panel("slot_cell");
            Vector2 a = ColumnPos(from), b = ColumnPos(to);

            // 1. the scan
            var source = ColumnFrame(from);
            var glow = UI.Solid(source, new Color(1f, 0.95f, 0.7f, 0.35f), false, "scanGlow");
            var line = UI.Solid(source, new Color(1f, 1f, 0.9f, 1f), false, "scan");
            int row = -1;
            yield return Glide(CopyScan, k =>
            {
                for (int i = 0; i < 9; i++) if (i % 3 != from) sym[i].color = Color.Lerp(Color.white, StepBack, k * 3f);
                float y = Pitch * 3f * k;
                line.TL(3, y - 6, Pitch - 6, 12); glow.TL(3, 0, Pitch - 6, y);
                int r = Mathf.Min(2, (int)(k * 3f));
                if (r == row) return;
                row = r;
                Tw.Punch(cellRT[r * 3 + from], 0.14f, 0.2f);
                Sfx.Play("reel_tick", 0.7f + 0.15f * r);
            });
            Destroy(line.gameObject); Destroy(glow.gameObject);

            // 2. the copy peels off
            var copy = ColumnCopy(from, board, true);
            if (cardPlate) cardPlate.SetAsLastSibling();      // the name stays readable above it
            Sfx.Play("nudge");
            yield return Glide(CopyLift, k =>
            {
                float e = Tw.OutCubic(k);
                copy.anchoredPosition = a + new Vector2(18f, 12f) * e;
                copy.localScale = Vector3.one * (1f + 0.1f * e);
            });

            // 3. it flies across the board, leaving a trail from one column to the other
            Vector2 start = copy.anchoredPosition;
            int trail = 0;
            yield return Glide(CopyFly, k =>
            {
                float e = Tw.InOut(k);
                copy.anchoredPosition = Vector2.Lerp(start, b, e) + new Vector2(0f, 24f * Mathf.Sin(k * Mathf.PI));
                copy.localScale = Vector3.one * Mathf.Lerp(1.1f, 1f, k * k * k);
                if (trail >= 5 || e < 0.08f + trail * 0.17f) return;
                trail++;
                var ghost = ColumnCopy(from, board, false);
                ghost.anchoredPosition = copy.anchoredPosition; ghost.localScale = copy.localScale;
                ghost.SetSiblingIndex(copy.GetSiblingIndex());
                var g = ghost.gameObject.AddComponent<CanvasGroup>(); g.blocksRaycasts = false;
                HoldSlot(0.3f);
                Tw.To(ghost, 0.3f, q => g.alpha = 0.55f * (1f - q), Tw.Linear, () => Destroy(ghost.gameObject));
            });
            Destroy(copy.gameObject);

            // 4. it lands: two equal columns, one blink
            var target = ColumnFrame(to);
            Sfx.Play("reel_stop");
            for (int r = 0; r < 3; r++)
            {
                int s = r * 3 + from, t = r * 3 + to;
                SetSymbol(t, board[t]);
                UiFx("hit_spark", cellRT[t], 180);
                Tw.Punch(cellRT[s], 0.16f, 0.26f); Tw.Punch(cellRT[t], 0.16f, 0.26f);
                foreach (int c in new[] { s, t })
                {
                    var flash = UI.Solid(cellRT[c], new Color(1f, 1f, 0.85f, 0.8f), false, "flash").Fill();
                    Tw.To(flash, 0.28f, k => flash.color = new Color(1f, 1f, 0.85f, 0.8f * (1f - k)), Tw.OutCubic, () => Destroy(flash.gameObject));
                }
            }
            HoldSlot(0.28f);
            yield return Glide(CopyTwin, k => source.localScale = target.localScale = Vector3.one * (1f + 0.05f * Mathf.Sin(k * Mathf.PI)));

            foreach (var f in new[] { source, target })
            {
                var g = f.gameObject.AddComponent<CanvasGroup>(); g.blocksRaycasts = false;
                Tw.To(f, CopyFade, k => g.alpha = 1f - k, Tw.Linear, () => Destroy(f.gameObject));
            }
            HoldSlot(CopyFade);
        }

        // ------------------------------------------------------------------ Crooked Fang: two cells change places
        const string CrookedFang = "slot_crooked_fang";
        const float SwapLift = 0.12f, SwapFly = 0.36f, SwapLand = 0.12f;

        /// Both symbols are picked up, circle around each other into the other's cell and slam down. The rest of the board
        /// steps back meanwhile. The board is the one after the swap.
        IEnumerator SwapCo(int a, int b, int[] board)
        {
            foreach (int c in new[] { a, b }) { cellRims[c].sprite = FieldSkin.Panel("slot_swap"); cellRims[c].enabled = true; }
            for (int i = 0; i < 9; i++) sym[i].color = i == a || i == b ? Color.white : StepBack;
            RectTransform Lifted(int cell, int s)
            {
                sym[cell].enabled = false;
                var im = UI.Img(window, SymbolSprite(s), false, "swap");
                var rt = im.RT();
                rt.anchorMin = rt.anchorMax = new Vector2(0, 1); rt.pivot = new Vector2(0.5f, 0.5f);
                rt.sizeDelta = new Vector2(CellW, CellW);
                rt.anchoredPosition = cellRT[cell].anchoredPosition;
                return rt;
            }
            var toA = Lifted(b, board[a]); var toB = Lifted(a, board[b]);      // the symbol from outside passes in front
            Vector2 pa = cellRT[a].anchoredPosition, pb = cellRT[b].anchoredPosition;
            Vector2 dir = (pb - pa).normalized, side = new Vector2(-dir.y, dir.x) * 40f;

            Sfx.Play("nudge");
            yield return Glide(SwapLift, k => toA.localScale = toB.localScale = Vector3.one * (1f + 0.14f * Tw.OutCubic(k)));
            yield return Glide(SwapFly, k =>
            {
                float e = Tw.InOut(k), arc = Mathf.Sin(e * Mathf.PI);
                toB.anchoredPosition = Vector2.Lerp(pa, pb, e) + side * arc;
                toA.anchoredPosition = Vector2.Lerp(pb, pa, e) - side * arc;
                toA.localScale = toB.localScale = Vector3.one * Mathf.Lerp(1.14f, 1f, k * k * k);
            });
            Destroy(toA.gameObject); Destroy(toB.gameObject);

            ShowBoard(board);
            Sfx.Play("reel_stop");
            foreach (int c in new[] { a, b })
            {
                Tw.Punch(cellRT[c], 0.18f, 0.24f);
                var flash = UI.Solid(cellRT[c], new Color(1f, 1f, 0.85f, 0.8f), false, "flash").Fill();
                Tw.To(flash, 0.24f, k => flash.color = new Color(1f, 1f, 0.85f, 0.8f * (1f - k)), Tw.OutCubic, () => Destroy(flash.gameObject));
            }
            HoldSlot(0.24f);
            yield return Tw.Wait(SwapLand);
            cellRims[a].enabled = cellRims[b].enabled = false;
        }

        static readonly Color StepBack = new Color(0.45f, 0.45f, 0.55f, 0.6f);

        /// Middle of a column in the slot panel, for a rect made by ColumnRect.
        static Vector2 ColumnPos(int col) => new Vector2(WX + Pitch * (col + 0.5f), -(WY + Pitch * 1.5f));

        RectTransform ColumnRect(int col, string name)
        {
            var rt = UI.Rect(slotPanel, name);
            rt.anchorMin = rt.anchorMax = new Vector2(0, 1); rt.pivot = new Vector2(0.5f, 0.5f);
            rt.sizeDelta = new Vector2(Pitch, Pitch * 3);
            rt.anchoredPosition = ColumnPos(col);
            return rt;
        }

        /// A cherry red frame around a column: not the gold of a winning line.
        RectTransform ColumnFrame(int col)
        {
            var rt = ColumnRect(col, "columnFrame");
            AddFrame(rt);
            return rt;
        }

        static void AddFrame(RectTransform rt)
        {
            foreach (var (c, grow, w) in new[] { (Pal.Ink, 6f, 15f), (Pal.Red, 3f, 9f), (Pal.Pink, 0f, 3f) })      // outline, body, inner light
            {
                float W = Pitch + 2 * grow, H = Pitch * 3 + 2 * grow;
                UI.Solid(rt, c).TL(-grow, -grow, W, w); UI.Solid(rt, c).TL(-grow, -grow + H - w, W, w);
                UI.Solid(rt, c).TL(-grow, -grow, w, H); UI.Solid(rt, c).TL(-grow + W - w, -grow, w, H);
            }
        }

        /// The three symbols of a column as one piece. Solid = a framed strip with its cells, else only the symbols (the trail).
        RectTransform ColumnCopy(int col, int[] board, bool solid)
        {
            var rt = ColumnRect(col, "columnCopy");
            if (solid) UI.Solid(rt, new Color(0f, 0f, 0f, 0.4f), false, "shadow").TL(9, 15, Pitch + 6, Pitch * 3 + 6);
            for (int r = 0; r < 3; r++)
            {
                if (solid) At(UI.Img(rt, FieldSkin.Panel("slot_cell"), false, "cell"), Pitch / 2, Pitch * (r + 0.5f), Pitch, Pitch);
                At(UI.Img(rt, SymbolSprite(board[r * 3 + col]), false, "sym"), Pitch / 2, Pitch * (r + 0.5f), CellW, CellW);
            }
            if (solid) AddFrame(rt);
            return rt;
        }

        RectTransform cardPlate;

        /// Icon and name of the card at work, on the top rail of the reels: the symbols stay free.
        void CardPlate(CardDef def, float dur)
        {
            var plate = UI.Panel(slotPanel, "panel_dark", false, "cardPlate");
            cardPlate = plate.RT();
            var name = UI.Label(plate.transform, def.name, 3, Pal.Yellow, TextAnchor.MiddleLeft, true, true);
            name.wrap = false;
            float w = name.PreferredWidth();
            At(plate, WX + Pitch * 1.5f, 46, w + 122, 84);
            plate.RT().pivot = new Vector2(0.5f, 0.5f);
            plate.RT().anchoredPosition = new Vector2(WX + Pitch * 1.5f, -46);
            UI.Img(plate.transform, Relic(def, true), false, "icon").LC(18, 0, 66, 66);
            name.LC(92, 0, w + 10, 50);
            var g = plate.gameObject.AddComponent<CanvasGroup>(); g.blocksRaycasts = false;
            HoldSlot(dur);
            var rt = plate.RT();
            Tw.To(plate, dur, k =>
            {
                float t = k * dur;
                rt.localScale = Vector3.one * Mathf.LerpUnclamped(0.6f, 1f, Tw.OutBack(Mathf.Clamp01(t / 0.18f)));
                g.alpha = Mathf.Clamp01((dur - t) / 0.15f);
            }, Tw.Linear, () => Destroy(plate.gameObject));
        }
    }
}
