using System.Collections.Generic;
using UnityEngine;

namespace SB
{
    /// What a summon can bring. The number of matching reels, the colour of the light and the form shown all say how good it is.
    public class SummonTier
    {
        public string key, label, card;
        public int souls, reels, form;
        public Color[] c;                       // 0 darkest .. 5 lightest
        public float s1, s2, s3;                // when the three reels stop, seconds after the pull

        static Color[] Ramp(params string[] h) { var r = new Color[h.Length]; for (int i = 0; i < h.Length; i++) r[i] = Art.Hex(h[i]); return r; }
        public static readonly SummonTier Blue = new SummonTier
        { key = "blue", label = "1 SHARD", card = "card_rare", souls = 1, reels = 1, form = 1, s1 = 1.3f, s2 = 1.6f, s3 = 1.95f, c = Ramp("0b1a3c", "143672", "2360b8", "3f8ce8", "6fd0f5", "b8ecff") };
        public static readonly SummonTier Purple = new SummonTier
        { key = "purple", label = "2 SHARDS", card = "card_epic", souls = 2, reels = 2, form = 3, s1 = 1.35f, s2 = 1.75f, s3 = 2.35f, c = Ramp("1c0f38", "3c1c74", "6a35b4", "a056ea", "c98aff", "ecccff") };
        public static readonly SummonTier Gold = new SummonTier
        { key = "gold", label = "JACKPOT!", card = "card_legendary", souls = 4, reels = 3, form = 4, s1 = 1.35f, s2 = 1.75f, s3 = 3.75f, c = Ramp("3a1c08", "7a4210", "c47a1c", "f2b23a", "ffd76e", "fff1b8") };
        public static readonly SummonTier[] All = { Blue, Purple, Gold };
        public static SummonTier Of(int souls) => souls >= 4 ? Gold : souls >= 2 ? Purple : Blue;
    }

    /// Pictures shared by the hero detail and the summon: pedestal, large hero, the tent and the slot machine of the summon, the reveal.
    /// Everything is drawn on a PxCanvas (360 pixels wide); times are seconds since the start of the scene.
    public static class MetaScene
    {
        public static readonly Color Flash = Art.Hex("fff1b8");
        static readonly Color Shadow = Art.Hex("0c1022"), Paper = Art.Hex("fff4dc"), Cloth = Art.Hex("8f1c3a"), Copper = Art.Hex("d9801a"), Lamp = Art.Hex("8a4b1c"), Warm = Art.Hex("ffb44a");
        static readonly Color[] Drape = { Art.Hex("c23a6a"), Art.Hex("d64c7c"), Art.Hex("9c2a58"), Art.Hex("5a3fb0"), Art.Hex("6d50c8"), Art.Hex("46309a") };
        static readonly Color Plank = Art.Hex("a3633a"), PlankHi = Art.Hex("c98a50"), PlankLo = Art.Hex("6b3a22"), Rug = Art.Hex("e23c4a"), RugLo = Art.Hex("c02a40"), Awning = Art.Hex("f0504a");
        static readonly Color PlankMid = Art.Hex("96582f");
        static float Seg(float t, float a, float b) => PxCanvas.Seg(t, a, b);
        static float Rnd(float i) => PxCanvas.Rnd(i);
        const float Tau = Mathf.PI * 2f, Reach = 160f;

        public static void Pedestal(PxCanvas p, float x, float y, Color c, float w)
        {
            p.Ell(x, y + 12, w + 4, 20, Pal.Ink); p.Ell(x, y + 11, w + 2, 18, Pal.Slate); p.Ell(x, y + 5, w + 4, 20, Pal.Ink); p.Ell(x, y + 4, w + 2, 18, Pal.Steel);
            p.Ell(x, y + 3, w, 16, Pal.Grey); p.Ell(x, y + 4, w - 7, 13, Pal.Steel); p.Ell(x, y + 4, w - 9, 12, c); p.Ell(x, y + 5, w - 16, 9, Pal.Navy, 0.55f);
        }

        /// A lamp above the screen that shines on a pedestal (same x, y; w and k = its width and scale as drawn). The beam ends in the pool of
        /// light on the floor: an ellipse around the foot of the pedestal, in the same perspective. Draw it before the pedestal.
        public static void Spotlight(PxCanvas p, float x, float y, float w, float k, float top, Color light)
        {
            const int N = 28;
            float foot = w + 4f * k, cy = y + 12f * k, rx = foot * 1.2f, ry = 20f * k * 1.2f, lamp = rx * 0.36f;
            p.Ell(x, cy, rx, ry, light, 0.2f); p.Ell(x, cy, rx * 0.93f, ry * 0.93f, light, 0.16f);
            Vector2 a0 = default, b0 = default; float s0 = 0f;
            for (int i = 0; i <= N; i++)
            {   // strips from the lamp to the front edge of the pool, fading out at both sides
                float u = -Mathf.Cos(Mathf.PI * i / N), s = 1f - u * u * u * u;
                Vector2 a = new Vector2(x + u * lamp, top), b = new Vector2(x + u * rx, cy + ry * Mathf.Sqrt(Mathf.Max(0f, 1f - u * u)));
                if (i > 0) { p.Tri(a0, a, b, light, 0.1f * s0, 0.1f * s, 0.22f * s); p.Tri(a0, b, b0, light, 0.1f * s0, 0.22f * s, 0.22f * s0); }
                a0 = a; b0 = b; s0 = s;
            }
        }

        /// The light of that lamp on top of the pedestal.
        public static void PedestalLight(PxCanvas p, float x, float y, Color light, float w)
        {
            p.Ell(x, y + 4, w - 9, 12, light, 0.22f); p.Ell(x, y + 4, w - 22, 8.5f, light, 0.22f);
        }

        /// On the pedestal, under the feet.
        public static void FootShadow(PxCanvas p, float x, float y) => p.Ell(x, y - 1, 44, 6, Pal.Ink, 0.45f);

        /// The idle frames with the feet at (x, y). A lamp, a cape or a staff may hang lower than the feet, so the lowest pixel does not count.
        /// The feet never leave x: a long weapon on one side makes the picture smaller. reach: free pixels on each side of x.
        /// sx, sy: squash and stretch around the feet.
        public static void Big(PxCanvas p, HeroDef d, int form, float x, float y, float t, Color? tint = null, bool still = false, float a = 1f, float reach = Reach, float height = 153f, float sx = 1f, float sy = 1f)
        {
            var unit = Art.Unit(d.Sprite(form));
            int frame = still ? 0 : Mathf.FloorToInt(Mathf.Max(0f, t) * unit.idleFps) % unit.icon.Length;
            var pic = PxCanvas.Of(unit.icon[frame]);
            Rect bounds = unit.iconContent;
            float wide = Mathf.Max(unit.iconFoot.x - bounds.xMin, bounds.xMax - unit.iconFoot.x);
            float side = Mathf.Min(220f / bounds.width, height / bounds.height, reach / wide), scale = side / unit.iconPx;
            p.Spr(pic, x - unit.iconFoot.x * side * sx, y - unit.iconFoot.y * side * sy, scale * sy, a, tint, scale * sx);
        }

        /// Rows from the feet to the highest pixel in the picture that Big draws.
        public static float Tall(HeroDef d, int form, float reach = Reach, float height = 153f)
        {
            var unit = Art.Unit(d.Sprite(form)); Rect b = unit.iconContent;
            float wide = Mathf.Max(unit.iconFoot.x - b.xMin, b.xMax - unit.iconFoot.x);
            return (unit.iconFoot.y - b.yMin) * Mathf.Min(220f / b.width, height / b.height, reach / wide);
        }

        // ---------------- the tent ----------------
        /// top: row under the top bar; bottom: last row to fill; dy: how far the floor has slid down.
        public static void Tent(PxCanvas p, float t, float top, float bottom, float dy)
        {
            float floor = 422f + dy;
            for (int i = 0; i < 12; i++)
            {
                int k = i % 2 * 3; float x = i * 30, h = floor + 10f - top;
                p.Rect(x, top, 30, h, Drape[k]); p.Rect(x, top, 5, h, Drape[k + 2]); p.Rect(x + 15, top, 8, h, Drape[k + 1]);
            }
            p.Push(); p.Translate(0, dy);
            float end = bottom - dy;
            p.Rect(0, 420, 360, end - 420, Pal.Ink);
            for (int i = 0; 422 + i * 18 < end; i++)
            {
                float y = 422 + i * 18;
                p.Rect(0, y, 360, 17, i % 2 == 1 ? Plank : PlankMid); p.Rect(0, y, 360, 2, PlankHi);
                for (int j = 0; j < 4; j++) p.Rect((j * 97 + i * 53) % 360, y + 2, 1, 15, PlankLo);
            }
            p.Rect(0, 418, 360, 4, Pal.Ink);
            void Strip(float inset, float ya, float yb, Color c)
            {
                float wa = 88 + (ya - 424) * 0.42f - inset, wb = 88 + (yb - 424) * 0.42f - inset;
                p.Poly(c, 1f, new Vector2(180 - wa, ya), new Vector2(180 + wa, ya), new Vector2(180 + wb, yb), new Vector2(180 - wb, yb));
            }
            Strip(-2, 424, end, Pal.Ink); Strip(0, 424, end, Pal.Gold); Strip(6, 424, end, Cloth); Strip(8, 424, end, Rug);
            for (float y = 438; y < end; y += 28) Strip(8, y, Mathf.Min(end, y + 4), RugLo);
            p.Ell(180, 424, 170, 24, Warm, 0.10f); p.Ell(180, 420, 134, 12, Shadow, 0.5f);
            p.Pop();
        }

        /// Striped awning and a string of lights along the upper edge.
        public static void Awnings(PxCanvas p, float t, float top)
        {
            for (int i = 0; i < 7; i++)
            {
                float x = i * 60 - 30; bool g = i % 2 == 1;
                p.Rect(x, top, 60, 14, Pal.Ink); p.Ell(x + 30, top + 14, 30, 13, Pal.Ink);
                p.Rect(x + 1, top, 58, 13, g ? Pal.Gold : Awning); p.Ell(x + 30, top + 13, 29, 12, g ? Pal.Gold : Awning); p.Rect(x + 1, top, 58, 3, g ? Copper : Cloth);
            }
            for (int i = 0; i < 13; i++)
            {
                float s = Mathf.Sin(i / 12f * Mathf.PI * 3f), x = 6 + i * 29, y = top + 32 + Mathf.Round(s * s * 7); bool on = ((int)(t * 3f) + i) % 3 != 0;
                p.Rect(x - 1, y - 4, 3, 3, Pal.Ink);
                if (on) p.Ell(x + 0.5f, y + 1, 8, 8, Pal.Yellow, 0.13f);
                p.Ell(x + 0.5f, y + 1, 3, 3, on ? Flash : Copper);
            }
        }

        // ---------------- the machine ----------------
        // MachineX puts the cabinet (118 = its middle) in the middle of the screen; the lever sticks out to the right.
        public const float MachineX = 62f, MachineH = 322f, ReelX = 38f, ReelY = 111f, ReelStep = 54f, ReelW = 52f, ReelH = 74f, MouthX = 118f, MouthY = 256f;

        /// T: seconds since the pull, below 0 = waiting. pity: lamps lit. pool: heroes on the reels, `hero` is the one that wins.
        public static void Machine(PxCanvas p, float X, float Y, float t, float T, SummonTier tier, HeroDef hero, List<HeroDef> pool, int pity)
        {
            bool idle = T < 0f, win = T >= tier.s3, spin = T >= 0.55f && !win;
            var c = tier.c;
            if (win && T < tier.s3 + 0.35f) X += Mathf.Round(Mathf.Sin(T * 90f) * 3f * (1f - (T - tier.s3) / 0.35f)); else if (T > 0.35f && T < 0.5f) X += 1;
            p.Spr(PxCanvas.Of(Art.UI(T >= 0.38f && T < 1.15f ? "slot_lever_down" : "slot_lever_up")), X + 226, Y + 112);
            p.Spr(PxCanvas.Of("machine"), X, Y);
            // lamps along the arch
            int chase = (int)(t * (idle ? 4f : 16f));
            for (int i = 0; i < 15; i++)
            {
                float a = Mathf.PI + (i + 0.5f) / 15f * Mathf.PI, lx = X + 118 + Mathf.Cos(a) * 92, ly = Y + 100 + Mathf.Sin(a) * 55;
                if (ly > Y + 84) continue;
                bool on = win ? (int)(t * 10f) % 2 == 1 : (i + chase) % 3 == 0;
                if (on) p.Ell(lx, ly, 6, 6, win ? c[4] : Pal.Yellow, 0.3f);
                p.Ell(lx, ly, 3, 3, Pal.Ink); p.Ell(lx, ly, 2, 2, on ? win ? c[5] : Flash : Lamp);
            }
            p.Text(win && tier != SummonTier.Gold ? tier.label : "JACKPOT", X + 118, Y + 79, 20, win ? c[5] : idle && (int)(t * 2f) % 2 == 1 ? Flash : Pal.Yellow, 1);

            // ---- the reels ----
            int n = pool.Count, at = Mathf.Max(0, pool.IndexOf(hero));
            for (int r = 0; r < 3; r++)
            {
                float x = X + ReelX + r * ReelStep, y = Y + ReelY, stop = r == 0 ? tier.s1 : r == 1 ? tier.s2 : tier.s3, off = 0f, v = 0f;
                p.Push(); p.ClipRect(x, y, ReelW, ReelH);
                if (T >= 0.5f)
                {
                    float q = Mathf.Max(0f, stop - T); bool slow = r == 2 && tier == SummonTier.Gold;
                    off = slow ? 135f * Mathf.Pow(q, 1.75f) : 640f * Mathf.Pow(q, 1.35f);
                    v = q > 0f ? slow ? q * 120f : 700f : 0f;
                    if (q <= 0f) off = -Mathf.Sin(Mathf.Min(1f, (T - stop) / 0.22f) * Mathf.PI) * 7f;
                }
                bool hit = r < tier.reels;
                if (win && hit) p.Rect(x, y, ReelW, ReelH, (int)(t * 8f) % 2 == 1 ? c[5] : c[4]);
                else if (r == 2 && tier == SummonTier.Gold && T > tier.s2 && !win) p.Rect(x, y, ReelW, ReelH, (int)(t * 6f) % 2 == 1 ? Pal.Yellow : Paper);
                int k0 = Mathf.FloorToInt(off / 64f);
                for (int k = k0 - 1; k <= k0 + 2; k++)
                {
                    // the symbol that stays: the winner on the matching reels, somebody else on the others
                    int id = k == 0 && !idle ? hit ? at : at + 1 + r : at + r * 2 + k * 3 + 1;
                    if (idle && k == 0) id = at;
                    var face = PxCanvas.Of(Art.Face(pool[(id % n + n) % n].sprite));
                    float yy = y + 13 - k * 64 + off;
                    if (v > 260f) { p.Spr(face, x + 2, yy - 14, 1f, 0.3f); p.Spr(face, x + 2, yy + 12, 1f, 0.3f); p.Spr(face, x + 2, yy, 1f, 0.65f); }
                    else p.Spr(face, x + 2, yy);
                }
                if (win && !hit) p.Rect(x, y, ReelW, ReelH, Pal.Ink, 0.5f);
                p.Rect(x, y, ReelW, 5, Pal.Ink, 0.28f); p.Rect(x, y + ReelH - 5, ReelW, 5, Pal.Ink, 0.22f);
                p.Pop();
                if (T > stop && T < stop + 0.4f) p.Fx("hit_spark", x + 26, y + 40, T - stop);
            }

            // ---- ten lamps: the tenth summon is the jackpot ----
            for (int k = 0; k < 10; k++)
            {
                float lx = X + 46 + k * 16, ly = Y + 206;
                if (k < pity) { p.Ell(lx + 0.5f, ly + 0.5f, 7, 7, Pal.Yellow, 0.22f); p.Ell(lx + 0.5f, ly + 0.5f, 4, 4, Pal.Gold); p.Rect(lx - 2, ly - 2, 2, 2, Flash); }
                else if (k == 9) p.Mid(PxCanvas.Of("s/star_gold"), lx + 0.5f, ly, 1f, 0.75f);
            }

            // ---- the mouth: a faint glow that grows with the spin ----
            float mx = X + MouthX, my = Y + MouthY, ch = idle ? 0.25f + 0.1f * Mathf.Sin(t * 2f) : spin ? 0.4f + 0.4f * Seg(T, 0.5f, tier.s3) : win ? 1f : 0.3f;
            var mc = idle ? SummonTier.Purple.c : T < tier.s2 ? SummonTier.Blue.c : !win && tier == SummonTier.Gold ? SummonTier.All[Mathf.Min(2, (int)((T - tier.s2) / 0.55f))].c : c;
            p.Ell(mx, my + 8, 32, 18, mc[3], 0.35f * ch); p.Ell(mx, my + 8, 23, 13, mc[3], 0.5f * ch); p.Ell(mx, my + 8, 13, 7, mc[3], 0.8f * ch);
            p.Mid(PxCanvas.Of(Art.Icon("shard")), mx, my + Mathf.Round(Mathf.Sin(t * 4f)), 1f, Mathf.Clamp01(ch + 0.25f), T > tier.s2 ? (Color?)mc[4] : null);

            // ---- the key goes in ----
            if (T >= 0f && T < 0.7f)
            {
                if (T < 0.4f) p.Mid(PxCanvas.Of(Art.Icon("key_summon")), X + 55, Y + 330 - Tw.OutCubic(Seg(T, 0f, 0.26f)) * 82, 1f, 1f - Seg(T, 0.3f, 0.4f));
                p.Fx("hit_spark", X + 55, Y + 248, T - 0.24f);
            }
        }

        // ---------------- the reveal ----------------
        public const float BeamAt = 1f, LandAt = 1.45f, NameAt = 1.8f, SoulsAt = 2.15f, RevealEnd = 2.7f;
        /// Where the clock of a plain result starts: the hero already stands there, only the name and the souls come in.
        public const float PlainAt = 1.75f;

        /// r: seconds since the whiteout. Circle, beam at 1.0, hero at 1.45, name at 1.8, souls at 2.15. The scene is 640 rows
        /// tall and drawn at the current origin; y0..y1 are the rows to fill. grand = false: no light around the hero, starts at PlainAt.
        public static void Reveal(PxCanvas p, float r, SummonTier tier, HeroDef d, float y0, float y1, bool grand = true)
        {
            const float X = 180f, Y = 384f;
            var c = tier.c; bool gold = tier == SummonTier.Gold; var pre = gold ? SummonTier.Purple.c : c;
            float on = Seg(r, LandAt, LandAt + 0.25f), u = r - LandAt;
            p.Push();
            if (grand && u > 0f && u < 0.4f) { float sh = (1f - u / 0.4f) * (gold ? 5f : 3f); p.Translate(Mathf.Round(Mathf.Sin(r * 95f) * sh), Mathf.Round(Mathf.Cos(r * 80f) * sh)); }
            y0 -= 9f; y1 += 9f;
            if (on > 0f) { ramp[0] = c[0]; ramp[1] = ramp[2] = c[1]; ramp[3] = c[2]; ramp[4] = gold ? c[3] : c[2]; }
            else { ramp[0] = Pal.Ink; ramp[1] = ramp[2] = ramp[3] = pre[0]; ramp[4] = pre[1]; }
            p.Rays(X, 270, ramp, gold ? 18 : 12, r * (gold ? 0.035f : 0.02f), on > 0f ? 200 + on * 260 : 260, y0, y1, -9, 369);
            for (int i = 0; i < 34; i++)
            {
                float q = (r * (0.25f + Rnd(i) * 0.35f) + Rnd(i + 60)) % 1f, z = i % 5 == 0 ? 3 : i % 2 + 1;
                p.Ell(Rnd(i + 11) * 360, 620 - q * 600, z, z, c[3 + i % 3], Mathf.Sin(q * Mathf.PI) * (on > 0f ? 0.9f : 0.4f));
            }
            // 408 = height of the light above its foot: on a tall phone it hangs from the top edge
            if (gold && u > 0f) p.Fx("jackpot_pillar", X, Mathf.Min(Y + 6, y0 + 408), u * 0.9f + 0.55f, 2f, 0.55f);
            Pedestal(p, X, Y, c[3], 96);
            if (grand && r < 2.3f) p.Fx("summon_circle_" + tier.key, X, Y + 2, r * 1.57f);
            if (r < BeamAt + 0.1f)
                for (int i = 0; i < 24; i++) { float q = (r * 1.3f + Rnd(i)) % 1f, a = Rnd(i + 7) * Tau, e = (1f - q) * 170; p.Ell(X + Mathf.Cos(a) * e, Y - 90 + Mathf.Sin(a) * e, 2, 2, c[4], q); }
            if (r >= BeamAt)
            {
                float w = u < 0f ? Tw.OutCubic(Seg(r, BeamAt, BeamAt + 0.16f)) * 74 : 74 * (1f - Tw.OutCubic(Seg(u, 0f, 0.3f)));
                if (w > 1f)
                {
                    p.Rect(X - w - 8, y0, w * 2 + 16, Y + 2 - y0, c[3], 0.4f); p.Rect(X - w, y0, w * 2, Y + 4 - y0, c[4], 0.75f); p.Rect(X - w * 0.72f, y0, w * 1.44f, Y + 6 - y0, c[5]);
                    p.Ell(X, Y + 5, Mathf.Round(w * 0.9f), Mathf.Round(w * 0.18f) + 1, Color.white);
                }
                if (u < 0f) Big(p, d, tier.form, X, Y + 6 - Mathf.Round((1f - Tw.OutCubic(Seg(r, BeamAt + 0.05f, LandAt))) * 90), r, pre[1], true);
                else
                {
                    FootShadow(p, X, Y + 6); Big(p, d, tier.form, X, Y + 6, r);
                    float f = 1f - Seg(u, 0.06f, 0.3f);
                    if (f > 0f) Big(p, d, tier.form, X, Y + 6, r, Color.white, false, f);
                }
            }
            if (grand && u > 0f)
            {
                p.Fx("merge_burst", X, Y - 80, u, 3f);
                float q = Tw.OutCubic(Seg(u, 0f, 0.5f));
                if (q < 1f)
                    for (int k = 0; k < 2; k++)
                        for (int i = 0; i < 90; i++) { float a = i / 90f * Tau, e = 40 + q * 220 - k * 14; p.Rect(X + Mathf.Cos(a) * e, Y + Mathf.Sin(a) * e * 0.26f, 3 - k, 2, c[5], 1f - q); }
                if (gold)
                {
                    p.Fx("jackpot_firework", 84, 150, u - 0.35f); p.Fx("jackpot_firework", 280, 120, u - 0.85f); p.Fx("jackpot_firework", 180, 96, u - 1.5f);
                    var coin = PxCanvas.Of("s/gold");
                    for (int i = 0; i < 30; i++)
                    {
                        float tt = u - 0.2f - Rnd(i) * 2.6f, y = y0 - 10 + tt * (190 + Rnd(i + 3) * 120);
                        if (tt < 0f || y > y1 + 10) continue;
                        int f = ((int)(tt * 12f) + i) % 4;
                        p.Mid(coin, Rnd(i + 30) * 360, y, 1f, 1f, null, f == 0 ? 1f : f == 2 ? 0.25f : 0.7f);
                    }
                }
                else if (tier == SummonTier.Purple) p.Fx("star_fall", X, Y, u - 0.1f, 2f);
                if (u > 0.02f && u < 0.1f) p.Rect(-9, y0, 378, y1 - y0, c[5], 0.7f);
            }
            // ---- the name slams in ----
            float n = r - NameAt;
            if (n > 0f)
            {
                float bw = Tw.OutCubic(Seg(n, 0f, 0.25f)) * 189;
                p.Rect(X - bw, 424, bw * 2, 62, Pal.Ink, 0.82f); p.Rect(X - bw, 424, bw * 2, 2, c[4]); p.Rect(X - bw, 484, bw * 2, 2, c[4]);
                p.Text(d.name, X, 456, 36, gold ? Flash : Color.white, 1, 1f + (1f - Tw.OutCubic(Seg(n, 0f, 0.2f))) * 1.4f, Seg(n, 0f, 0.1f));
                p.Text(d.forms[tier.form - 1], X, 477, 16, c[4], 1, 1f, Seg(n, 0.15f, 0.3f));
                if (gold) p.Text("JACKPOT!", X, 136, 44, Pal.Yellow, 1, Mathf.Max(0.01f, PxCanvas.OutBack(Seg(n, 0.1f, 0.35f))));
            }
            // ---- then the souls, one by one ----
            float s = r - SoulsAt;
            if (s > 0f)
            {
                var shard = PxCanvas.Of(Art.Shard(d)); float size = tier.souls > 2 ? 0.6f : 0.85f, step = 40f * size - 1f, w = step * tier.souls + 106f, left = Mathf.Round(X - w / 2f);
                p.Nine(tier.card, left, 494, w, 50, Seg(s, 0f, 0.1f));
                for (int i = 0; i < tier.souls; i++)
                {
                    float q = Seg(s, i * 0.12f, i * 0.12f + 0.22f), x = left + 8f + step * (i + 0.5f);
                    if (q <= 0f) continue;
                    p.Mid(shard, x, 519, size * (q < 1f ? 2f - q : 1f));
                    p.Fx("hit_spark", x, 519, s - i * 0.12f - 0.22f);
                }
                p.Text("+" + tier.souls + (tier.souls > 1 ? " Shards" : " Shard"), left + w - 11f, 526, 19, c[4], 2, 1f, Seg(s, tier.souls * 0.12f, tier.souls * 0.12f + 0.1f));
            }
            p.Pop();
        }
        static readonly Color[] ramp = new Color[5];
    }
}
