using System;
using System.Collections;
using System.Collections.Generic;
using UnityEngine;
using UnityEngine.UI;

namespace SB
{
    /// The drawings of the Joker's bar: Art/Joker/joker.png and Art/joker.json, written by ArtSource/toon/build_joker.py.
    /// Every part hangs on its own origin, sizes are canvas units.
    public static class JokerArt
    {
        [Serializable] class Sheet { public string[] names; public float[] units; public int[] rects; }
        static readonly Dictionary<string, Pic> parts = new Dictionary<string, Pic>();
        static Texture2D tex;

        public static Pic Get(string name)
        {
            if (!tex)
            {
                parts.Clear();
                tex = Art.Tex("Joker/joker");
                var ta = Resources.Load<TextAsset>("Art/joker");
                if (!ta) { Debug.LogError("Art/joker.json is missing"); return default; }
                var s = JsonUtility.FromJson<Sheet>(ta.text);
                for (int i = 0; i < s.names.Length; i++)
                {
                    int o = i * 6; float u = s.units[i], w = tex.width, h = tex.height; var r = s.rects;
                    parts[s.names[i]] = new Pic { tex = tex, u0 = r[o] / w, u1 = (r[o] + r[o + 2]) / w, vTop = 1f - r[o + 1] / h, vBottom = 1f - (r[o + 1] + r[o + 3]) / h, ox = r[o + 4] / u, oy = r[o + 5] / u, w = r[o + 2] / u, h = r[o + 3] / u };
                }
            }
            return parts.TryGetValue(name, out var p) ? p : default;
        }

        /// The lowest part of a drawing, share 0..1 of its height.
        public static Pic Lower(Pic p, float share)
        {
            float cut = 1f - Mathf.Clamp01(share);
            p.vTop = Mathf.Lerp(p.vTop, p.vBottom, cut); p.oy += p.h * cut; p.h *= 1f - cut;
            return p;
        }
    }

    /// The bar the Joker sleeps on, and his show when it is full. All positions are canvas units from the top left corner of the slot
    /// panel, so what flies over the field has a negative y. The first version of all this is the concept page Concept/JokerMask_v01/preview.html.
    public partial class RunController
    {
        const float BarX = 30f, BarY = 532f, HeadX = 138f, HeadY = 496f, HeadS = 0.7f, SymS = 0.754f;      // plate, the head on it, size of the Joker in a cell
        const float MaskLift = 0.22f, MaskFly = 0.5f, MaskGap = 0.09f;
        PxCanvas jokerBar, jokerShow;
        GameObject jokerSeat;                 // the golden plate of the held cell
        int barShown;                         // masks the bar shows: it counts up when a mask arrives, not when the reels stop
        int masksFlying;
        bool jokerHeld; int jokerLeft;
        float barHitAt = -9f, barBornAt = -9f, seatAt = -9f, leftAt = -9f, goneAt = -9f, barDrain = 1f, barDrainFrom;
        bool jokerGone;                       // he is out of the bar: only the plate is left
        readonly List<MaskFlight> flights = new List<MaskFlight>();
        class MaskFlight { public Vector2 from; public float t0; public bool landed, card; }

        void BuildJokerBar()
        {
            jokerSeat = UI.Img(cellRT[SlotMachine.Center], FieldSkin.Panel("slot_cell_hit"), false, "seat").C(0, 0, CellW, CellW).gameObject;
            jokerSeat.transform.SetAsFirstSibling(); jokerSeat.SetActive(false);
            cellRT[SlotMachine.Center].SetSiblingIndex(cellRT[8].GetSiblingIndex());      // above the symbols that fall past him
            jokerBar = PxCanvas.Make(slotPanel, 0, 0, 360, PanelH / PxCanvas.Px, DrawJokerBar, 60f);
        }

        // ------------------------------------------------------------------ state
        /// Bar and seat as the rules have them, for all moments without an animation.
        void SyncJoker()
        {
            if (masksFlying == 0) barShown = run.masks;
            SeatJoker(run.slot.JokerHeld);
            if (jokerLeft != run.slot.jokerSpins) leftAt = Tw.Now;
            jokerLeft = run.slot.jokerSpins;
        }

        void SeatJoker(bool on)
        {
            if (on && !jokerHeld) seatAt = Tw.Now;
            if (!on && jokerHeld) goneAt = Tw.Now;
            jokerHeld = on;
            if (jokerSeat.activeSelf != on) jokerSeat.SetActive(on);
        }

        /// The new masks of a step leave their cells and fly to the bar one after the other; masks from a card come out of its name.
        void CollectMasks(SlotStep st)
        {
            int n = st.masks.Count + st.extra;
            if (n == 0) return;
            for (int k = 0; k < n; k++)
            {
                int cell = k < st.masks.Count ? st.masks[k] : -1;
                flights.Add(new MaskFlight { from = CellCenter(cell < 0 ? 1 : cell) + (cell < 0 ? new Vector2((k - st.masks.Count) * 60f - 30f, 0) : Vector2.zero), t0 = Tw.Now + 0.1f + k * MaskGap, card = cell < 0 });
                masksFlying++;
            }
            if (st.extra > 0)
            {
                string who = run.Has("slot_torn_note") && st.extra >= Db.Slot.tornNoteMasks ? "slot_torn_note" : "slot_wildcard";
                CellPop(1, Db.Card(who).name + "  +" + st.extra, Pal.Yellow);
            }
            Tw.Delay(0.12f, () => { if (jokerBar) Sfx.Play("nudge", 0.5f); });
        }

        void StepMasks()
        {
            for (int i = 0; i < flights.Count; i++)
            {
                var f = flights[i];
                if (f.landed || Tw.Now < f.t0 + MaskLift + MaskFly) continue;
                f.landed = true; masksFlying--; barShown++; barHitAt = Tw.Now;
                Sfx.Play("coin", 0.7f);
            }
            flights.RemoveAll(f => Tw.Now > f.t0 + MaskLift + MaskFly + 0.6f);
        }

        // ------------------------------------------------------------------ small tools of the drawings
        static float Seg(float t, float a, float b) => PxCanvas.Seg(t, a, b);
        static float Back(float x, float s = 1.9f) { x -= 1f; return 1f + (s + 1f) * x * x * x + s * x * x; }
        static float Smooth(float q) => q * q * (3f - 2f * q);
        static float Bump(float t, float t0, float dur) => t < t0 || t > t0 + dur ? 0f : Mathf.Sin((t - t0) / dur * Mathf.PI);
        /// A spring that comes to rest.
        static float Spring(float t, float t0, float f, float d) => t < t0 ? 0f : Mathf.Exp(-(t - t0) * d) * Mathf.Sin((t - t0) * f * Mathf.PI * 2f);
        static float Rnd(float i) => PxCanvas.Rnd(i);
        static readonly Color JGold = Art.Hex("ffc93e"), JLight = Art.Hex("ffe173"), JPurple = Art.Hex("a056ea"), JGreen = Art.Hex("35c263"), JPink = Art.Hex("ff4f7d"), JInk = Art.Hex("2a1048"), JCream = Art.Hex("fffaf4");
        static readonly Color[] Paper = { JGold, JPurple, JGreen, JPink, Art.Hex("55c8ff"), JCream };
        static readonly Color[] SegCol = Array.ConvertAll(new[] { "b05cf0", "c65cf0", "df60e2", "f463c6", "ff66a0", "ff7d6a", "ffa043", "ffc93e" }, Art.Hex);

        static void Part(PxCanvas c, string n, float x, float y, float s, float r = 0f, float a = 1f, float sx = 1f, float sy = 1f)
        {
            var p = JokerArt.Get(n);
            if (sx < 0f) { float u = p.u0; p.u0 = p.u1; p.u1 = u; p.ox = -p.ox - p.w; sx = -sx; }
            c.Turn(p, x, y, s * sx, s * sy, r * Mathf.Rad2Deg, a);
        }

        static void Sparks(PxCanvas c, float x, float y, float t, float seed, int n, float r, float life = 0.5f, float s = 0.8f)
        {
            if (t < 0f || t > life) return;
            float q = t / life;
            for (int i = 0; i < n; i++)
            {
                float a = i / (float)n * Mathf.PI * 2f + Rnd(seed + i) * 0.8f, d = r * Tw.OutCubic(q) * (0.6f + 0.6f * Rnd(seed + i + 50));
                Part(c, "spark", x + Mathf.Cos(a) * d, y + Mathf.Sin(a) * d, s * (1f - q) * (0.6f + 0.7f * Rnd(seed + i + 9)), q * 2f);
            }
        }

        static void Puffs(PxCanvas c, float x, float y, float t, int n, float r, float life, float s, float flat = 1f, float r0 = 0f)
        {
            if (t < 0f || t > life) return;
            float q = t / life;
            for (int i = 0; i < n; i++)
            {
                float a = (i + 0.3f * Rnd(i)) / n * Mathf.PI * 2f, d = r0 + (r - r0) * Tw.OutCubic(q);
                Part(c, "puff", x + Mathf.Cos(a) * d, y + Mathf.Sin(a) * d * flat, s * (0.55f + 0.7f * Bump(q, 0f, 1f)) * (1f - q * q * q) * (0.8f + 0.4f * Rnd(i + 3)), a + q);
            }
        }

        static void Circle(PxCanvas c, float x, float y, float r, float w, Color col) { if (r > 0f && w > 0f) c.Ring(x, y, r + w / 2f, r + w / 2f, w, col); }

        /// A burst of paper: flies out, falls, flutters.
        static void Confetti(PxCanvas c, float x, float y, float t, float seed, int n, float v, float up, float life = 1.7f)
        {
            if (t < 0f || t > life) return;
            float dr = (1f - Mathf.Exp(-3.2f * t)) / 3.2f, fade = 1f - Seg(t, life - 0.4f, life);
            for (int i = 0; i < n; i++)
            {
                float s = seed + i * 7.3f, a = Rnd(s) * Mathf.PI * 2f, q = v * (0.35f + 0.75f * Rnd(s + 1)), z = 9f + 9f * Rnd(s + 2);
                float px = x + Mathf.Cos(a) * q * dr + Mathf.Sin(t * 5f + s) * 14f * t, py = y + (Mathf.Sin(a) * q - up) * dr + 260f * t * t;
                float flip = Mathf.Cos(t * (9f + 8f * Rnd(s + 3)) + s), turn = s + t * 5f * (Rnd(s + 4) - 0.5f);
                Vector2 ax = new Vector2(Mathf.Cos(turn), Mathf.Sin(turn)), ay = new Vector2(-ax.y, ax.x) * flip, at = new Vector2(px, py);
                if (i % 3 == 2) { c.Ell(px, py, z * 0.55f + 2f, z * 0.55f + 2f, JInk, fade); c.Ell(px, py, z * 0.55f, z * 0.55f, Paper[i % 6], fade); continue; }
                bool dia = i % 3 == 0; float w = z * (dia ? 0.75f : 0.8f), h = z * (dia ? 1f : 0.45f);
                for (int k = 0; k < 2; k++)
                {
                    float e = k == 0 ? 2.5f : 0f; Vector2 X = ax * (w + e), Y = ay * (h + e / Mathf.Max(0.3f, Mathf.Abs(flip)));
                    var col = k == 0 ? JInk : Paper[i % 6];
                    if (dia) c.Poly(col, fade, at - Y, at + X, at + Y, at - X); else c.Poly(col, fade, at - X - Y, at + X - Y, at + X + Y, at - X + Y);
                }
            }
        }

        static readonly List<Vector2> bandL = new List<Vector2>(), bandR = new List<Vector2>();
        /// A ribbon behind something that flies: way(t) = x, y, size; off and phase spread several ribbons, w = width at the head.
        static void Ribbon(PxCanvas c, Func<float, Vector3> way, float t0, float t1, float t, float len, float off, float phase, float w, Color col, Color edge)
        {
            float a = Mathf.Max(t0, t - len), b = Mathf.Min(t, t1);
            if (b - a < 0.012f) return;
            const int N = 26;
            for (int k = 0; k < 2; k++)
            {
                bandL.Clear(); bandR.Clear();
                for (int i = 0; i <= N; i++)
                {
                    float q = Mathf.Lerp(a, b, i / (float)N);
                    Vector3 p = way(q), p2 = way(q + 0.004f);
                    Vector2 d = new Vector2(p2.x - p.x, p2.y - p.y); d = d.sqrMagnitude < 1e-6f ? Vector2.right : d.normalized;
                    Vector2 n = new Vector2(-d.y, d.x), m = new Vector2(p.x, p.y) + n * (Mathf.Sin(q * 17f + phase) * off * p.z);
                    float h = Mathf.Max(0f, 1f - (t - q) / len), half = w * p.z * Mathf.Pow(h, 0.8f) / 2f + (k == 0 ? 4.5f : 0f);
                    bandL.Add(m + n * half); bandR.Add(m - n * half);
                }
                c.Band(k == 0 ? edge : col, 1f, bandL, bandR);
            }
        }

        static float Bez(float a, float b, float c, float d, float u) { float v = 1f - u; return v * v * v * a + 3f * v * v * u * b + 3f * v * u * u * c + u * u * u * d; }

        // ------------------------------------------------------------------ the bar
        int MaskNeed => run.slot.MaskNeed;
        float SegW => 184f / MaskNeed;
        float SegX(int i) => BarX + 16f + SegW * (i + 0.5f);
        float barFull;                        // 0..1: it glows golden while he wakes up

        void DrawJokerBar(PxCanvas c)
        {
            if (run == null || run.slot == null) return;
            c.Scale(1f / PxCanvas.Px);
            float now = Tw.Now, hit = now - barHitAt;
            int need = MaskNeed; float n = Mathf.Min(barShown, need);
            if (barDrain < 1f) n = barDrainFrom * (1f - Smooth(barDrain));
            DrawSeat(c, now);

            // him: a navy shadow who gets his colours back from the chin up
            if (!jokerGone)
            {
                float born = Seg(now, barBornAt, barBornAt + 0.4f), pop = born < 1f ? Mathf.Max(0.01f, Back(born)) : 1f, q = n / need, nod = Spring(hit, 0f, 5f, 5f), breathe = Mathf.Sin(now * Mathf.PI);
                float y = HeadY + 40f * (1f - born) - 14f * Bump(hit, 0f, 0.25f) + (q > 0f ? 1.5f : 2f) * breathe, sx = 1f - 0.1f * nod - 0.012f * breathe, sy = 1f + 0.1f * nod + 0.02f * breathe;
                bool blink = Mathf.Repeat(now, 3.4f) < 0.13f && hit > 0.4f;
                if (q < 1f) Part(c, "sleep", HeadX, y, HeadS * pop, 0f, 1f, sx, sy);
                if (q > 0f) c.Turn(JokerArt.Lower(JokerArt.Get(blink && q > 0.5f ? "blink" : hit < 0.35f ? "laugh" : "joker"), q), HeadX, y, HeadS * pop * sx, HeadS * pop * sy);
                if (q <= 0f && born >= 1f)
                    for (int i = 0; i < 2; i++) { float z = Mathf.Repeat(now / 2f + i / 2f, 1f); Part(c, "zed", HeadX + 62f + 20f * z + 7f * Mathf.Sin(z * 8f), HeadY - 34f - 66f * z, 0.5f + 0.45f * z, 0.2f * Mathf.Sin(z * 6f), Bump(z, 0f, 1f)); }
            }

            // plate and segments
            float punch = 0.1f * Bump(hit, 0f, 0.22f), midY = BarY + 35f;
            c.Push(); c.Translate(HeadX, midY); c.Scale(1f + punch); c.Translate(-HeadX, -midY);
            Part(c, "plate", BarX, BarY, 1f);
            float gap = need > 12 ? 1f : 2f;
            for (int i = 0; i < need; i++)
            {
                float x = BarX + 17f + i * SegW, w = SegW - gap, q = Mathf.Clamp01(n - i); float l = i == 0 ? 9f : 2f, r = i == need - 1 ? 9f : 2f;
                Cell(c, x, BarY + 17f, w, 36f, l, r, SegOff, 1f);
                if (q > 0f)
                {
                    float grow = i == barShown - 1 ? Back(Seg(hit, 0f, 0.25f), 1.2f) : 1f, h = 36f * Mathf.Min(1f, q * grow);
                    c.Push(); c.ClipRect(x, BarY + 53f - h, w, h);
                    Cell(c, x, BarY + 17f, w, 36f, l, r, SegCol[need == 1 ? 7 : Mathf.RoundToInt(i * 7f / (need - 1))], 1f);
                    c.Rect(x + (i == 0 ? 4f : 0f), BarY + 44f, w - (i == 0 ? 4f : 0f) - (i == need - 1 ? 4f : 0f), 9f, JInk, 0.3f);
                    c.Rect(x + 4f, BarY + 21f, Mathf.Max(2f, w - 8f), 4f, Color.white, 0.55f);
                    c.Pop();
                }
                float wave = barFull > 0f ? Mathf.Max(0f, 1f - Mathf.Abs(Mathf.Repeat(now * 16f, need + 5f) - 1f - i) / 1.6f) : 0f, flash = i == barShown - 1 && hit < 0.4f && barDrain >= 1f ? 1f - hit / 0.4f : 0f;
                float gold = barFull * (0.65f + 0.35f * Mathf.Sin(now * 25f)) * 0.85f;
                if (gold > 0f) Cell(c, x, BarY + 17f, w, 36f, l, r, JGold, gold);
                if (Mathf.Max(wave, flash) > 0f) Cell(c, x, BarY + 17f, w, 36f, l, r, Art.Hex("fffbe0"), Mathf.Max(wave, flash));
            }
            c.Text(Mathf.RoundToInt(n) + "/" + need, HeadX, midY + 12f, 36f, n >= need ? JLight : Color.white, 1);
            c.Pop();
            if (barShown > 0) { float sx = SegX(Mathf.Min(barShown, need) - 1); Sparks(c, sx, midY, hit, 4f, 9, 110f); Circle(c, sx, midY, 90f * Tw.OutCubic(Seg(hit, 0f, 0.35f)), 14f * (1f - Seg(hit, 0f, 0.35f)), JLight); }

            // masks on their way: up from the cell, then over the frame down into the bar
            for (int i = 0; i < flights.Count; i++)
            {
                var f = flights[i]; float t = now - f.t0;
                if (t < 0f) { if (!f.card) Part(c, "mask", f.from.x, f.from.y - 3f, 0.8f); continue; }
                Vector2 to = new Vector2(SegX(Mathf.Min(need - 1, barShown + (f.landed ? -1 : 0) + Before(i))), midY);
                Vector3 Way(float u) { u = Mathf.Pow(Seg(u, MaskLift, MaskLift + MaskFly), 1.7f); return new Vector3(Bez(f.from.x, f.from.x + 40f, 330f, to.x, u), Bez(f.from.y, f.from.y - 330f, BarY - 330f, to.y, u), 1f); }
                if (t > MaskLift)
                {
                    Ribbon(c, Way, MaskLift, MaskLift + MaskFly, t, 0.22f, 15f, 0f, 17f, JPurple, JInk);
                    Ribbon(c, Way, MaskLift, MaskLift + MaskFly, t, 0.22f, 15f, 2.1f, 13f, JGold, GoldInk);
                    Ribbon(c, Way, MaskLift, MaskLift + MaskFly, t, 0.22f, 15f, 4.2f, 13f, JPink, RedInk);
                }
                if (f.landed) continue;
                var p = Way(t); float q = Seg(t, MaskLift, MaskLift + MaskFly), lift = Back(Seg(t, 0f, MaskLift));
                c.Halo(p.x, p.y, JLight, 0f, 0.7f, 120f, 0f);
                Part(c, "mask", p.x, p.y, Mathf.Lerp(0.8f + 0.4f * lift, 0.42f, Mathf.Pow(q, 1.7f)), Mathf.Sin(q * Mathf.PI) * -0.9f + Mathf.Sin(t * 30f) * 0.1f * (1f - q));
            }
        }
        static readonly Color SegOff = Art.Hex("323a78"), GoldInk = Art.Hex("6b3a10"), RedInk = Art.Hex("5e1016"), GreenInk = Art.Hex("0f4028");
        int Before(int i) { int n = 0; for (int k = 0; k < i; k++) if (!flights[k].landed) n++; return n; }

        /// A rectangle whose left and right corners are cut round.
        static void Cell(PxCanvas c, float x, float y, float w, float h, float rl, float rr, Color col, float a)
        {
            float k = 0.3f; rl = Mathf.Min(rl, w / 2f); rr = Mathf.Min(rr, w / 2f);
            c.Poly(col, a, new Vector2(x + rl, y), new Vector2(x + w - rr, y), new Vector2(x + w - rr * k, y + rr * k), new Vector2(x + w, y + rr), new Vector2(x + w, y + h - rr), new Vector2(x + w - rr * k, y + h - rr * k), new Vector2(x + w - rr, y + h),
                new Vector2(x + rl, y + h), new Vector2(x + rl * k, y + h - rl * k), new Vector2(x, y + h - rl), new Vector2(x, y + rl), new Vector2(x + rl * k, y + rl * k));
        }

        /// The held cell: a shining golden rim, he does not move while the others spin.
        void DrawSeat(PxCanvas c, float now)
        {
            var at = CellCenter(SlotMachine.Center);
            Puffs(c, at.x, at.y, now - goneAt, 8, 105f, 0.45f, 0.9f, 1f, 45f);      // his spins are over
            if (!jokerHeld) return;
            float pulse = 0.5f + 0.5f * Mathf.Sin(now * 7f), t = now - seatAt;
            float s = 1.02f + 0.035f * pulse + 0.5f * (1f - Tw.OutCubic(Seg(t, 0f, 0.3f)));
            var p = PxCanvas.Of(FieldSkin.Panel("slot_win"));
            c.Turn(p, at.x, at.y, s * CellW / p.w, s * CellW / p.h);
            for (int i = 0; i < 4; i++)
            {
                float v = now * 0.8f + i / 4f, a = Rnd(i + Mathf.Floor(v) * 5f) * Mathf.PI * 2f; v -= Mathf.Floor(v);
                Part(c, "spark", at.x + Mathf.Cos(a) * 70f, at.y + Mathf.Sin(a) * 70f, 0.5f * Bump(v, 0f, 1f), v * 2f);
            }
            // how many spins he still stays: a badge on the lower right corner that jumps when it counts down
            float b = 1.18f * Back(Seg(t, 0.25f, 0.5f)) * (1f + 0.45f * Bump(now - leftAt, 0f, 0.3f));
            if (b <= 0f || jokerLeft <= 0) return;
            c.Push(); c.Translate(at.x + 56f, at.y + 54f); c.Scale(b);
            c.Ell(0f, 0f, 29f, 29f, JInk); c.Ell(0f, 0f, 24f, 24f, JPink); c.Ell(0f, -4f, 19f, 16f, Color.white, 0.18f);
            c.Text(jokerLeft.ToString(), 0f, 13f, 42f, Color.white, 1);
            c.Pop();
        }

        // ------------------------------------------------------------------ the show: he wakes, jumps out, bows and dives into the centre cell
        const float ShowBegin = 0.95f, ShowJump = 1.88f, ShowBow = 2.78f, ShowDive = 3.46f, ShowLand = 3.72f, ShowEnd = 5.8f;
        const int FullShows = 2, FullShowCamps = 2;      // so often per run he plays it all, and only in the first camps; else he lands in the cell at once
        float showT;
        bool showQuick;
        static readonly Vector3[] ShowWay = { new Vector3(HeadX, HeadY, 1.05f), new Vector3(150, 190, 1.3f), new Vector3(300, -200, 1.7f), new Vector3(700, -420, 2f), new Vector3(850, -160, 2.05f), new Vector3(790, 160, 2.2f), new Vector3(540, 130, 2.75f) };
        static Vector3 FlyAt(float t)
        {
            float u = 1f - Mathf.Pow(1f - Seg(t, ShowJump, ShowBow), 1.55f); int n = ShowWay.Length - 1, i = Mathf.Min(n - 1, (int)(u * n)); float f = u * n - i;
            Vector3 a = ShowWay[Mathf.Max(0, i - 1)], b = ShowWay[i], c = ShowWay[i + 1], d = ShowWay[Mathf.Min(n, i + 2)];
            return 0.5f * (2f * b + (c - a) * f + (2f * a - 5f * b + 4f * c - d) * f * f + (3f * b - a - 3f * c + d) * f * f * f);
        }
        static readonly Func<float, Vector3> FlyWay = FlyAt;

        /// Plays until he sits in the cell; what is left of the burst goes on while his lines pay.
        IEnumerator JokerShowCo(SlotStep st)
        {
            while (masksFlying > 0) yield return null;
            if (jokerShow) Destroy(jokerShow.gameObject);
            int need = MaskNeed, center = SlotMachine.Center;
            showQuick = run.camp.index > FullShowCamps || run.slot.statJokers > FullShows;
            showT = showQuick ? ShowLand : ShowBegin;
            var show = jokerShow = PxCanvas.Make(slotPanel, 0, 0, 360, PanelH / PxCanvas.Px, DrawJokerShow, 60f);
            if (!showQuick) Sfx.Play("unlock");
            jokerGone = true;      // from here on the show draws him
            float tick = ShowBegin + 0.3f; bool jumped = false, bowed = false, dived = false;
            while (showT < ShowLand)
            {
                showT += Tw.Dt;
                barFull = showT < ShowJump ? Seg(showT, ShowBegin + 0.2f, ShowBegin + 0.6f) : 0f;
                if (showT < ShowJump - 0.2f && showT > tick) { tick += 0.11f; Sfx.Play("reel_tick", 0.6f); }
                if (!jumped && showT >= ShowJump) { jumped = true; barDrainFrom = need; barDrain = 0f; barShown = Mathf.Max(0, barShown - need); Sfx.Play("skill_cast"); }
                if (jumped) barDrain = Seg(showT, ShowJump + 0.1f, ShowJump + 0.75f);
                if (!bowed && showT >= ShowBow - 0.05f) { bowed = true; Sfx.Play("jackpot"); if (botAp) Tw.Delay(0.25f, () => { if (botAp) botAp.ShotOnce("joker_bow"); }); }
                if (!dived && showT >= ShowDive) { dived = true; Sfx.Play("nudge"); }
                yield return null;
            }
            showT = ShowLand; barFull = 0f; barDrain = 1f;
            if (showQuick)
            {
                barDrainFrom = need; barDrain = 0f; barShown = Mathf.Max(0, barShown - need);
                Tw.To(jokerBar, 0.5f, k => barDrain = k, Tw.Linear);
            }
            SetSymbol(center, SlotMachine.Joker); jokerLeft = run.slot.jokerSpins; SeatJoker(true);
            shakeT = 0.25f; Sfx.Play("hold_lock"); Sfx.Play("explosion"); Sfx.Play("hit_heavy");
            RattleMachine(0.45f, k => new Vector2(Mathf.Sin(k * 43f) * 15f, Mathf.Cos(k * 36f) * 20f) * ((1f - k) * (1f - k)), true);
            HoldSlot(1.1f);
            Tw.To(show, ShowEnd - ShowLand, k => { showT = Mathf.Lerp(ShowLand, ShowEnd, k); }, Tw.Linear, () => { if (show) Destroy(show.gameObject); });
            Tw.Delay(0.7f, () => { if (!jokerBar) return; jokerGone = false; barBornAt = Tw.Now; });
            if (botAp) Tw.Delay(0.12f, () => { if (botAp) botAp.ShotOnce("joker_land"); });
            // the other symbols are thrown aside and swing back
            var home = new Vector2[9]; for (int i = 0; i < 9; i++) home[i] = cellRT[i].anchoredPosition;
            yield return Glide(0.5f, k =>
            {
                float l = k * 0.5f, q = Mathf.Exp(-l * 7f) * Mathf.Cos(l * 16f) * 46f * Seg(l, 0f, 0.03f) * (1f - Seg(k, 0.8f, 1f)), sq = Spring(l, 0f, 4.2f, 6.5f);
                for (int i = 0; i < 9; i++)
                {
                    if (i == center) { sym[i].RT().localScale = new Vector3(1f + 0.42f * sq, 1f - 0.42f * sq, 1f); continue; }
                    Vector2 d = (home[i] - home[center]).normalized;
                    cellRT[i].anchoredPosition = home[i] + d * q; cellRT[i].localRotation = Quaternion.Euler(0, 0, q * (i % 2 == 0 ? -0.35f : 0.35f));
                }
            });
            for (int i = 0; i < 9; i++) { cellRT[i].anchoredPosition = home[i]; cellRT[i].localRotation = Quaternion.identity; }
            sym[center].RT().localScale = Vector3.one;
        }

        void DrawJokerShow(PxCanvas c)
        {
            c.Scale(1f / PxCanvas.Px);
            float t = showT, land = t - ShowLand; var cell = CellCenter(SlotMachine.Center);
            bool gone = t >= ShowJump, settled = land >= 0f;
            float lamps = Seg(t, ShowBegin, ShowBegin + 0.3f) * (1f - Seg(land, 0.6f, 1f));
            if (lamps > 0f) Lamps(c, t * (settled ? 16f : 9f), lamps);

            // he wakes up on the full bar
            float shake = Mathf.Pow(Seg(t, ShowBegin + 0.3f, ShowJump - 0.2f), 2f), crouch = Smooth(Seg(t, ShowJump - 0.22f, ShowJump - 0.04f));
            if (!gone)
            {
                c.Halo(HeadX, HeadY, JLight, 0f, 0.75f * Seg(t, ShowBegin, ShowJump - 0.3f), 230f * Seg(t, ShowBegin, ShowJump), 0f);
                Part(c, (int)((t - ShowBegin) * 9f) % 2 == 0 && t > ShowBegin + 0.25f ? "laugh" : "joker", HeadX + Mathf.Sin(t * 70f) * 6f * shake, HeadY - 18f * Bump(t, ShowBegin, 0.3f) + 16f * crouch, HeadS * (1f + 0.22f * shake), Mathf.Sin(t * 43f) * 0.1f * shake, 1f, 1f + 0.2f * crouch, 1f - 0.24f * crouch);
            }

            // the lights go down, a spot follows him
            Vector3 p = gone ? FlyAt(t) : new Vector3(HeadX, HeadY, 1f);
            float dive = Mathf.Pow(Seg(t, ShowDive, ShowLand), 3f), jx = Mathf.Lerp(p.x, cell.x, dive), jy = Mathf.Lerp(p.y + (t > ShowBow ? 10f * Mathf.Sin((t - ShowBow) * 9f) - 90f * Bump(t, ShowDive - 0.16f, 0.3f) : 0f), cell.y, dive);
            float dark = Mathf.Min(Seg(t, ShowBegin + 0.15f, ShowBegin + 0.7f), 1f - Seg(land, 0.05f, 0.5f)) * (showQuick ? 0f : 0.72f);
            if (dark > 0f)
            {
                float r = Mathf.Lerp(150f, 400f, Seg(t, ShowJump, ShowBow));
                c.Halo(jx, Mathf.Lerp(jy, 230f, Seg(t, ShowBow - 0.3f, ShowBow)), Night, r * 0.75f, 0f, r * 1.5f, dark, 4000f);
            }
            if (gone && !settled) Flying(c, t, jx, jy, p.z, dive);
            Puffs(c, HeadX, BarY + 4f, t - ShowJump, 7, 120f, 0.5f, 1.25f, 0.5f); Confetti(c, HeadX, BarY - 20f, t - ShowJump, 3f, 26, 700f, 500f, 1.4f);
            if (settled) Impact(c, land, cell.x, cell.y);
        }
        static readonly Color Night = Art.Hex("120830");

        /// Him in the air: ribbons, the things he drops, rays behind him, two gloves.
        void Flying(PxCanvas c, float t, float x, float y, float s, float dive)
        {
            float u = Seg(t, ShowJump, ShowBow), hov = Seg(t, ShowBow - 0.12f, ShowBow + 0.1f) * (1f - Seg(t, ShowDive - 0.02f, ShowDive + 0.1f)), S = s * Mathf.Lerp(1f, SymS / 2.75f, dive);
            if (hov > 0f)
            {
                float R = 600f * Back(hov, 1.1f);
                for (int i = 0; i < 16; i++)
                {
                    float a = t * 0.55f + i / 16f * Mathf.PI * 2f; Vector2 d = new Vector2(Mathf.Cos(a), Mathf.Sin(a)), n = new Vector2(-d.y, d.x), o = new Vector2(x, y - 10f); var col = i % 2 == 1 ? Art.Hex("ffd23f") : Art.Hex("b36bff");
                    Vector2 a0 = o + d * R * 0.3f - n * R * 0.03f, a1 = o + d * R * 0.3f + n * R * 0.03f, b0 = o + d * R - n * R * 0.1f, b1 = o + d * R + n * R * 0.1f;
                    c.Tri(o, a0, a1, col, hov, hov, hov); c.Tri(a0, b0, b1, col, hov, 0f, 0f); c.Tri(a0, b1, a1, col, hov, 0f, hov);
                }
                c.Halo(x, y, Art.Hex("fff3b0"), 0f, 0.8f * hov, 330f, 0f);
            }
            Ribbon(c, FlyWay, ShowJump, ShowBow, t, 0.34f, 24f, 4.2f, 26f, JGreen, GreenInk);
            Ribbon(c, FlyWay, ShowJump, ShowBow, t, 0.34f, 24f, 0f, 30f, JPurple, JInk);
            Ribbon(c, FlyWay, ShowJump, ShowBow, t, 0.34f, 24f, 2.1f, 24f, JGold, GoldInk);
            for (int i = 0; i < 16; i++)
            {
                float t0 = ShowJump + 0.06f + i * 0.055f, q = (t - t0) / 0.8f;
                if (q < 0f || q > 1f) continue;
                var p = FlyAt(t0); float a = Rnd(i + 70) * Mathf.PI * 2f;
                Part(c, Dropped[i % 4], p.x + Mathf.Cos(a) * 130f * Tw.OutCubic(q), p.y + Mathf.Sin(a) * 90f * Tw.OutCubic(q) + 170f * q * q, (0.95f + 0.4f * Rnd(i)) * (1f - q * q * q), a + q * 5f * (i % 2 == 1 ? 1f : -1f), 1f, i % 2 == 1 ? 1f : Mathf.Max(0.08f, Mathf.Abs(Mathf.Cos(q * 9f))));
            }
            if (dive > 0f)
                for (int i = -3; i <= 3; i++)
                {
                    float w = 12f - Mathf.Abs(i) * 2f, cx = x + i * 24f * S, y0 = y - 420f + Mathf.Abs(i) * 50f, y1 = y - 20f; var col = i % 2 != 0 ? Color.white : Art.Hex("ffd23f");
                    c.Tri(new Vector2(cx, y0), new Vector2(cx + w / 2f, y1), new Vector2(cx - w / 2f, y1), col, 0f, dive, dive);
                }
            float turn = Mathf.PI * 2f * Smooth(Seg(u, 0.12f, 0.86f)), bob = hov * Mathf.Sin(t * 22f) * 0.035f, gl = Back(Seg(t, ShowBow - 0.1f, ShowBow + 0.18f)) * (1f - Seg(t, ShowDive - 0.1f, ShowDive + 0.06f)), squeeze = Bump(t, ShowDive - 0.02f, 0.3f);
            Sparks(c, x, y, t - ShowBow, 11f, 12, 400f, 0.6f, 1.5f);
            Part(c, u < 0.9f || (int)((t - ShowBow) * 9f) % 2 == 0 ? "laugh" : "joker", x, y + 8f * S, S, turn + 0.06f * Mathf.Sin(t * 9f) * hov, 1f, 1f - bob - 0.22f * squeeze, 1f + bob + 0.3f * squeeze);
            float ga = Seg(u, 0.75f, 0.9f) * (1f - Seg(t, ShowDive, ShowDive + 0.1f));
            foreach (float sd in Sides) Part(c, "glove", x + sd * (62f + 66f * gl) * S, y + (34f - 34f * gl + 4f * Mathf.Sin(t * 11f + sd)) * S, S * 0.82f, sd * (0.35f * gl + 0.14f * Mathf.Sin(t * 13f)) + (gl < 0.5f ? turn : 0f), ga, sd);
            float word = Back(Seg(t, ShowBow, ShowBow + 0.24f)), stay = 1f - Seg(t, ShowDive - 0.05f, ShowDive + 0.08f);
            if (t > ShowBow)
            {
                if (stay > 0f) Part(c, "title", 540f, -210f - 30f * (1f - stay), 1.12f * word * (0.7f + 0.3f * stay), -0.05f + 0.02f * Mathf.Sin(t * 8f), stay);
                Confetti(c, 200f, 70f, t - ShowBow - 0.02f, 200f, 30, 900f, 800f, 1.6f); Confetti(c, 880f, 70f, t - ShowBow - 0.08f, 300f, 30, 900f, 800f, 1.6f);
            }
        }
        static readonly float[] Sides = { -1f, 1f };
        static readonly string[] Dropped = { "cardA", "star", "cardB", "spark" };

        void Impact(PxCanvas c, float l, float x, float y)
        {
            float b = Back(Seg(l, 0f, 0.1f), 1.4f) * (1f - Mathf.Pow(Seg(l, 0.1f, 0.3f), 3f));
            if (l < 0.3f) Part(c, "boom", x, y, 2.9f * b, 0.3f + l);
            Circle(c, x, y, 520f * Tw.OutCubic(Seg(l, 0.02f, 0.55f)), 46f * (1f - Seg(l, 0.02f, 0.55f)), Art.Hex("fff3b0")); Circle(c, x, y, 400f * Tw.OutCubic(Seg(l, 0.08f, 0.65f)), 26f * (1f - Seg(l, 0.08f, 0.65f)), Art.Hex("b36bff"));
            Puffs(c, x, y, l - 0.04f, 12, 330f, 0.65f, 1.9f, 1f, 130f); Confetti(c, x, y, l, 500f, 80, 1700f, 420f, 2f); Sparks(c, x, y, l, 31f, 16, 430f, 0.7f, 1.7f);
            for (int i = 0; i < 8; i++)
            {
                float q = Seg(l, 0.02f, 0.9f), a = (i + 0.5f) / 8f * Mathf.PI * 2f, d = 120f + 340f * Tw.OutCubic(q);
                if (q < 1f) Part(c, i % 2 == 0 ? "star" : i % 4 == 1 ? "cardA" : "cardB", x + Mathf.Cos(a) * d, y + Mathf.Sin(a) * d + 260f * q * q, 1.35f * Seg(q, 0f, 0.08f) * (1f - q * q * q), a + q * 7f);
            }
            if (l < 0.4f)      // he stays on top of his own dust
            {
                float q = Spring(l, 0f, 4.2f, 6.5f); Part(c, "laugh", x, y + 18f + 10f * Mathf.Max(0f, q), SymS * Mathf.Lerp(1.9f, 1f, Smooth(Seg(l, 0f, 0.4f))), 0f, 1f, 1f + 0.42f * q, 1f - 0.42f * q);
            }
            float f = 1f - Seg(l, 0f, 0.14f);
            if (f > 0f) c.Rect(-600f, -3000f, 2400f, 5000f, Art.Hex("ffe9b0"), 0.5f * f);
        }

        /// While he shows off, 36 lamps light up on the red rim of the machine and run around it. The rim itself has none.
        static void Lamps(PxCanvas c, float run, float a)
        {
            const float Out = 21f, Step = 55f, Side = Pitch * 3f;      // middle of the rim outside the window, distance of two lamps
            for (int j = 0; j < 36; j++)
            {
                int k = j % 9, side = j / 9; float along = Side / 2f + (k - 4) * Step, back = Side - along;
                if (Mathf.Repeat(j - Mathf.Floor(run), 4f) >= 2f || side == 0 && k == 4) continue;      // the star sits on the middle of the upper edge
                float x = WX + (side == 0 ? along : side == 1 ? Side + Out : side == 2 ? back : -Out), y = WY + (side == 0 ? -Out : side == 1 ? along : side == 2 ? Side + Out : back);
                c.Halo(x, y, Art.Hex("fff6b0"), 0f, 0.95f * a, 24f, 0f); c.Ell(x, y, 7f, 7f, Color.white, a);
            }
        }
    }
}
