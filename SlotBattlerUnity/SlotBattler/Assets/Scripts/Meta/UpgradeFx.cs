using System.Collections.Generic;
using UnityEngine;
using UnityEngine.UI;

namespace SB
{
    // =====================================================================================
    //  What the player sees when a hero gets better (pictures: Art/Meta/upgrade, drawn by ArtSource/toon/build_vfx.py upgrade).
    //  RANK UP is tapped many times in a row: green, on the stage of the hero detail, at full strength from the first frame, over in a second.
    //  STAR UP is rare: gold, a short show of its own over the whole screen (StarUpShow).
    // =====================================================================================
    public static class UpgradeFx
    {
        public const float RankTime = 1.35f;
        public static readonly Color Leaf = Art.Hex("5fd045"), LeafLight = Art.Hex("c9ff8a"), LeafInk = Art.Hex("14432b");
        public static readonly Color Sun = Art.Hex("ffb52e"), SunLight = Art.Hex("fff0a0"), SunInk = Art.Hex("6b3a10");

        static float Seg(float t, float a, float b) => PxCanvas.Seg(t, a, b);
        static float Rnd(float i) => PxCanvas.Rnd(i);
        public static Pic Up(string name) => PxCanvas.Of("up/" + name);

        /// Crouch, jump and land. low: how flat the crouch is. lift in pixels, sx and sy for MetaScene.Big.
        public static void Hop(float t, float high, float low, out float lift, out float sx, out float sy)
        {
            const float Crouch = 0.07f, Land = 0.42f;
            lift = 0f; sx = sy = 1f;
            if (t < 0f || t > 1.4f) return;
            if (t < Crouch) sy = Mathf.Lerp(1f, low, t / Crouch);
            else if (t < Land)
            {
                float q = (t - Crouch) / (Land - Crouch);
                lift = high * 4f * q * (1f - q);
                sy = q < 0.22f ? Mathf.Lerp(low, 1.24f, q / 0.22f) : 1f + 0.24f * Mathf.Abs(1f - 2f * Mathf.InverseLerp(0.22f, 1f, q)) * (q < 0.61f ? 1f : 0.5f);
            }
            else { float u = t - Land; sy = 1f - 0.26f * Mathf.Exp(-u * 8f) * Mathf.Cos(u * 26f); }
            sx = 1f + (1f - sy) * (sy < 1f ? 0.85f : 0.6f);
        }

        /// A thick wave on the floor with an outline, q = 0..1.
        public static void Wave(PxCanvas c, float x, float y, float q, float r0, float r1, float w, Color col, Color ink, float flat = 0.24f)
        {
            if (q <= 0f || q >= 1f) return;
            float r = Mathf.Lerp(r0, r1, Tw.OutCubic(q)), k = w * Mathf.Pow(1f - q, 0.8f);
            c.Ring(x, y, r + 2f, (r + 2f) * flat + 1f, k + 4f, ink, 0.9f);
            c.Ring(x, y, r, r * flat, k, col);
        }

        /// Light that shoots up from the floor, three flat bands.
        static void Column(PxCanvas c, float t, float x, float y, float h, float wide, Color col, Color light)
        {
            float w = wide * Tw.OutCubic(Seg(t, 0f, 0.12f)) * (1f - Tw.InCubic(Seg(t, 0.4f, 0.85f)));
            if (w < 1f) return;
            void Band(float k, Color b, float a) => c.Poly(b, a, new Vector2(x - w * k * 1.25f, y - h), new Vector2(x + w * k * 1.25f, y - h), new Vector2(x + w * k, y), new Vector2(x - w * k, y));
            Band(1f, col, 0.5f); Band(0.72f, light, 0.6f); Band(0.34f, Color.white, 0.85f);
        }

        /// Behind the hero, t seconds after the tap; feet at (x, y), top: where the light ends. gold: the smaller echo on the stage after a star up.
        public static void Back(PxCanvas c, float t, float x, float y, float top, bool gold)
        {
            if (t < 0f || t > RankTime) return;
            Color col = gold ? Sun : Leaf, light = gold ? SunLight : LeafLight, ink = gold ? SunInk : LeafInk;
            Column(c, t, x, y + 2f, y + 2f - top, 50f, col, light);
            if (!gold)
            {
                float k = PxCanvas.OutBack(Seg(t, 0.02f, 0.18f)) * 1.12f;
                c.Turn(Up("burst_green"), x, y - 60f, k, k, t * 40f, 1f - Seg(t, 0.26f, 0.42f));
            }
            Wave(c, x, y, Seg(t, 0.02f, 0.5f), 34f, 88f, 15f, light, ink);
            Wave(c, x, y, Seg(t, 0.36f, 0.85f), 34f, 80f, 10f, light, ink);     // the landing
        }

        static readonly float[] ArrowX = { -66f, 60f, -40f, 74f, -78f, 44f, -56f, 66f };
        /// In front of the hero: fat arrows on both sides, so that the face stays free, and sparks.
        public static void Front(PxCanvas c, float t, float x, float y, bool gold)
        {
            if (t < 0f || t > RankTime) return;
            if (!gold)
                for (int i = 0; i < ArrowX.Length; i++)
                {
                    float q = (t - 0.03f - i * 0.055f) / 0.7f;
                    if (q <= 0f || q >= 1f) continue;
                    float k = (0.72f + 0.42f * Rnd(i + 2)) * Tw.OutBack(Mathf.Min(1f, q * 5f)) * (1f - Tw.InCubic(Seg(q, 0.65f, 1f)));
                    c.Turn(Up("arrow"), x + ArrowX[i], y + 4f - (96f + 34f * Rnd(i + 20)) * Tw.OutCubic(q), k, k * (1f + 0.35f * (1f - Seg(q, 0f, 0.4f))));
                }
            Sparks(c, t - 0.05f, x, y - 58f, 10, 74f, 1.1f, gold, from: 42f);       // the face stays free
        }

        /// Fat twinkles that fly apart.
        public static void Sparks(PxCanvas c, float t, float x, float y, int n, float reach, float size, bool gold, float time = 0.65f, float from = 0f)
        {
            if (t <= 0f || t >= time + 0.1f) return;
            var pic = Up(gold ? "spark_gold" : "spark_green");
            for (int i = 0; i < n; i++)
            {
                float q = Seg(t, 0.1f * Rnd(i + 31), time * (0.8f + 0.35f * Rnd(i + 8)));
                if (q <= 0f || q >= 1f) continue;
                float a = (i + 0.6f * Rnd(i + 5)) / n * Mathf.PI * 2f, d = Mathf.Lerp(from, reach * (0.75f + 0.5f * Rnd(i + 12)), Tw.OutCubic(q)), k = size * (0.7f + 0.6f * Rnd(i + 3)) * Mathf.Sin(Mathf.Pow(q, 0.6f) * Mathf.PI);
                c.Turn(pic, x + Mathf.Cos(a) * d, y + Mathf.Sin(a) * d + 18f * q * q, k, k, 90f * q * (i % 2 == 0 ? 1f : -1f));
            }
        }

        /// Slams in, stays until `until`, then floats away.
        public static void Title(PxCanvas c, string s, float x, float y, float size, float t, float until, Color col)
        {
            if (t <= 0f) return;
            float k = Mathf.LerpUnclamped(0.3f, 1f, PxCanvas.OutBack(Seg(t, 0f, 0.2f))), leave = Seg(t, until, until + 0.25f);
            c.Text(s, x, y + size * 0.33f * (k - 1f) - 10f * leave, size, col, 1, k, Seg(t, 0f, 0.05f) * (1f - leave));
        }

        /// Coloured paper that is thrown up from (x, y) and rains down over `h` rows.
        public static void Paper(PxCanvas c, float t, float x, float y, float h)
        {
            if (t <= 0f || t > 3.2f) return;
            for (int i = 0; i < 46; i++)
            {
                float vx = (Rnd(i + 2) - 0.5f) * 820f, up = 330f + 330f * Rnd(i + 13), drag = (1f - Mathf.Exp(-2.4f * t)) / 2.4f, fall = 60f + 50f * Rnd(i + 21);
                float px = x + vx * drag * 1.7f + Mathf.Sin(t * 4f + i) * 6f, py = y - up * drag * 1.8f + fall * t * t * 0.55f + fall * t * 0.6f;
                if (py > y + h) continue;
                float a = t * (3f + 5f * Rnd(i + 6)) + i, w = 4.4f, l = Mathf.Max(0.6f, 7f * Mathf.Abs(Mathf.Cos(t * (4f + 4f * Rnd(i + 9)) + i))), cs = Mathf.Cos(a), sn = Mathf.Sin(a);
                Vector2 P(float dx, float dy) => new Vector2(px + dx * cs - dy * sn, py + dx * sn + dy * cs);
                float o = 1f - Seg(t, 2.6f, 3.2f);
                c.Poly(Pal.Ink, o, P(-w - 1.4f, -l - 1.4f), P(w + 1.4f, -l - 1.4f), P(w + 1.4f, l + 1.4f), P(-w - 1.4f, l + 1.4f));
                c.Poly(papers[i % papers.Length], o, P(-w, -l), P(w, -l), P(w, l), P(-w, l));
            }
        }
        static readonly Color[] papers = { Pal.Red, Pal.Yellow, Pal.Green, Pal.Blue, Pal.Pink, Pal.Purple, Color.white };

        /// A line of numbers that just went up: a glint runs over it and an arrow jumps up at its lower right corner, where nothing is written. The green behind the numbers is made by Lit.
        public static void Row(PxCanvas c, float t, Rect r, bool arrow)
        {
            if (t <= 0f || t > 0.95f) return;
            float sweep = Seg(t, 0f, 0.2f);
            if (sweep < 1f) c.Rect(r.x + 4f + (r.width - 22f) * sweep, r.y + 4f, 14f, r.height - 8f, Color.white, 0.6f);
            if (!arrow) return;
            float k = 0.62f * Tw.OutBack(Seg(t, 0f, 0.16f)) * (1f - Tw.InCubic(Seg(t, 0.65f, 0.95f)));
            c.Turn(Up("arrow"), r.xMax - 12f, r.yMax - 6f - 9f * Tw.OutCubic(Seg(t, 0f, 0.5f)), k, k);
        }

        /// Lights a panel up in green; call it before its texts are made, they stay readable on top.
        public static void Lit(Transform panel)
        {
            var im = UI.Round(panel, DarkLeaf, "lit").Fill(9, 9, 9, 9);
            Tw.To(im, 1f, q => im.color = new Color(DarkLeaf.r, DarkLeaf.g, DarkLeaf.b, 1f - Tw.InCubic(q)));
        }
        static readonly Color DarkLeaf = Art.Hex("2f9a3c");
    }

    /// STAR UP: the screen goes dark, the Shards rush into the hero, a big star drops on their head, they spring up again and the star lands in
    /// the row; then what it brought. A tap goes on, first to the numbers, then back to the hero detail.
    public class StarUpShow : MonoBehaviour
    {
        /// One line of the result: a number before and after, or only `after` as a text.
        public struct Gain { public string name, before, after; }

        public HeroDef hero;
        public int star, form0, form1;          // the new number of stars, the look before and after
        public List<Gain> gains;
        public Vector2 heroFrom, shardFrom;     // where the hero stands and the button is: grid pixels of the whole screen
        public float heroHigh = 98f, heroWide = 75f;     // how large the hero is there: room above the feet and on each side
        public System.Action done;

        const float Drop = 0.62f, Hit = 0.95f, Slot = Hit + 0.5f, Rows = Slot + 0.3f, Leave = 0.26f, AutoClose = 6f;
        const float X = 180f, FeetY = 376f, StarsY = 170f, SlotStep = 46f, SlotSize = 0.54f;
        float t0, closeAt = -1f, H, k, oy;
        readonly HashSet<string> played = new HashSet<string>();
        readonly Color[] ramp = new Color[5];
        float T => PxCanvas.Now - t0;
        float RowsDone => Rows + gains.Count * 0.09f + 0.25f;

        /// Over everything in `root`, the bars included.
        public static StarUpShow Make(RectTransform root)
        {
            var tap = UI.Solid(root, Color.clear, true, "starUpShow").Fill();
            var s = tap.gameObject.AddComponent<StarUpShow>();
            var b = tap.gameObject.AddComponent<Button>(); b.transition = Selectable.Transition.None;
            b.onClick.AddListener(s.Tap);
            return s;
        }

        public void Begin()
        {
            t0 = PxCanvas.Now;
            H = ((RectTransform)transform).rect.height / PxCanvas.Px;
            k = Mathf.Min(1f, H / 640f); oy = (H - 640f * k) / 2f;
            PxCanvas.Make(transform, 0, 0, 360, H, Draw, 60f);
        }

        public void Tap()
        {
            if (closeAt >= 0f) return;
            if (T < RowsDone) { t0 = PxCanvas.Now - RowsDone; return; }
            Close();
        }

        void Close() { closeAt = PxCanvas.Now; Sfx.Play("ui_click"); }

        void Once(string key, float at, string sound, float vol = 1f)
        {
            if (T < at || !played.Add(key)) return;
            if (T < at + 0.25f) Sfx.Play(sound, vol);        // a tap jumped over the others
        }

        void Update()
        {
            Once("cast", 0f, "skill_cast"); Once("fall", Drop, "nudge", 0.7f);
            Once("hit", Hit, "hit_heavy"); Once("boom", Hit + 0.02f, "explosion", 0.6f); Once("title", Hit + 0.12f, "level_up");
            Once("slot", Slot, "unlock");
            for (int i = 0; i < gains.Count; i++) Once("row" + i, Rows + i * 0.09f, "reel_stop", 0.6f);
            if (closeAt < 0f && T > AutoClose) Close();
            if (closeAt >= 0f && PxCanvas.Now > closeAt + Leave) { done?.Invoke(); Destroy(gameObject); }
        }

        static float Seg(float t, float a, float b) => PxCanvas.Seg(t, a, b);
        static float Rnd(float i) => PxCanvas.Rnd(i);
        Vector2 In(Vector2 screen) => new Vector2((screen.x - 180f * (1f - k)) / k, (screen.y - oy) / k);

        void Draw(PxCanvas c)
        {
            float t = T, u = t - Hit, now = PxCanvas.Now, leave = closeAt < 0f ? 0f : Seg(now, closeAt, closeAt + Leave), stay = 1f - leave;
            var gold = SummonTier.Gold.c; var tint = MetaArt.Tint(hero);

            // ---- the ground: dark while the power gathers, gold from the blow on ----
            c.Push(); c.Fade(Seg(t, 0f, 0.2f) * stay);
            float lit = u >= 0f ? 1f : 0f;
            for (int i = 0; i < 5; i++) ramp[i] = Color.Lerp(MetaArt.Shade(tint, -0.94f + i * 0.055f), i == 0 ? gold[1] : i < 3 ? gold[2] : i == 3 ? gold[3] : gold[4], lit);
            float feet = oy + FeetY * k;
            c.Rays(X, feet - 74f * k, ramp, 16, now * 0.03f, Mathf.Lerp(240f, 420f, lit), 0f, H);
            c.Pop();

            c.Push();
            c.Translate(180f * (1f - k), oy); c.Scale(k);
            if (u > 0f && u < 0.4f) { float s = 9f * (1f - u / 0.4f); c.Translate(Mathf.Sin(t * 96f) * s, Mathf.Cos(t * 81f) * s); }

            c.Push(); c.Fade(Seg(t, 0.1f, 0.3f) * stay);
            MetaScene.Pedestal(c, X, FeetY - 5f, u > 0f ? gold[3] : tint, 98);
            if (u > 0f)
            {
                float b = PxCanvas.OutBack(Seg(u, 0f, 0.16f)) * 2.1f;
                c.Turn(UpgradeFx.Up("burst_gold"), X, FeetY - 88f, b, b, u * 50f, 1f - Seg(u, 0.24f, 0.42f));
                UpgradeFx.Wave(c, X, FeetY, Seg(u, 0f, 0.55f), 50f, 190f, 30f, Color.white, UpgradeFx.SunInk);
                UpgradeFx.Wave(c, X, FeetY, Seg(u, 0.44f, 1f), 50f, 150f, 16f, UpgradeFx.SunLight, UpgradeFx.SunInk);
            }
            else Gather(c, t);
            c.Pop();

            Hero(c, t, u, leave);
            c.Fade(stay * stay);
            if (u < 0f) Shards(c, t);
            if (u > 0f)
            {
                UpgradeFx.Sparks(c, u, X, FeetY - 90f, 18, 150f, 1.7f, true, 0.9f);
                UpgradeFx.Paper(c, u - 0.05f, X, FeetY - 60f, H / k);
            }
            Stars(c, t, u);
            UpgradeFx.Title(c, "STAR UP!", X, 122f, 58f, u - 0.12f, 99f, Pal.Yellow);
            Gains(c, t);
            c.Pop();

            if (u >= 0f && u < 0.1f) c.Rect(0, 0, 360, H, Color.white, 1f - 0.9f * u / 0.1f);
        }

        /// Lines of light that are sucked into the hero.
        void Gather(PxCanvas c, float t)
        {
            float on = Seg(t, 0.15f, 0.4f);
            for (int i = 0; i < 26; i++)
            {
                float q = (t * 2.1f + Rnd(i)) % 1f, a = Rnd(i + 7) * Mathf.PI * 2f, far = (1f - q) * 220f + 34f, len = 46f * (1f - q) + 10f;
                float x = Mathf.Cos(a), y = Mathf.Sin(a), w = 4f;
                var o = new Vector2(X + x * far, FeetY - 70f + y * far); var e = o + new Vector2(x, y) * len; var n = new Vector2(-y, x) * w;
                c.Poly(UpgradeFx.SunLight, q * on, e - n, e + n, o + n * 0.2f, o - n * 0.2f);
            }
        }

        void Hero(PxCanvas c, float t, float u, float leave)
        {
            float go = Tw.InOut(Seg(t, 0f, 0.32f)) * (1f - Tw.InOut(leave)), sx = 1f, sy = 1f, lift = 0f;
            Vector2 from = In(heroFrom), p = Vector2.Lerp(from, new Vector2(X, FeetY), go);
            float height = Mathf.Lerp(heroHigh / k, 150f, go), reach = Mathf.Lerp(heroWide / k, 150f, go);
            if (u < 0f)
            {
                float shake = 3f * Seg(t, 0.3f, Hit); p.x += Mathf.Sin(t * 88f) * shake;
                sy = 1f - 0.1f * Seg(t, 0.3f, Hit); sx = 1f + 0.08f * Seg(t, 0.3f, Hit);
            }
            else UpgradeFx.Hop(u < 0.04f ? u / 0.04f * 0.07f : u < 0.12f ? 0.07f : u - 0.05f, 52f, 0.4f, out lift, out sx, out sy);
            MetaScene.FootShadow(c, p.x, p.y);
            int form = u < 0f ? form0 : form1;
            MetaScene.Big(c, hero, form, p.x, p.y - lift, PxCanvas.Now, null, false, 1f, reach, height, sx, sy);
            float glow = u < 0f ? 0.9f * Tw.InCubic(Seg(t, 0.3f, Hit)) : u < 0.12f ? 0f : form0 != form1 ? 1f - Seg(u, 0.12f, 0.45f) : 0.8f * (1f - Seg(u, 0.12f, 0.3f));
            if (glow > 0f) MetaScene.Big(c, hero, form, p.x, p.y - lift, PxCanvas.Now, u < 0f ? UpgradeFx.SunLight : Color.white, false, glow, reach, height, sx, sy);
        }

        /// The Shards that were paid fly from the button into the hero.
        void Shards(PxCanvas c, float t)
        {
            var pic = PxCanvas.Of(Art.Shard(hero)); Vector2 from = In(shardFrom), to = new Vector2(X, FeetY - 66f);
            int n = Mathf.Clamp(Db.EvolveSoul(star), 1, 8);
            for (int i = 0; i < n; i++)
            {
                float at = 0.06f + i * 0.045f, q = Seg(t, at, at + 0.46f);
                if (q <= 0f || t > at + 0.6f) continue;
                if (q < 1f)
                {
                    float side = (i % 2 == 0 ? 1f : -1f) * (70f + 40f * Rnd(i + 4)), e = Tw.InOut(q);
                    Vector2 mid = (from + to) / 2f + new Vector2(side, 0f), p = (1f - e) * (1f - e) * from + 2f * e * (1f - e) * mid + e * e * to;
                    float s = 1.9f * Mathf.Min(1f, q * 6f) * (1f - 0.55f * Tw.InCubic(q));
                    c.Turn(pic, p.x, p.y, s, s, (1f - e) * side * 2.5f);
                }
                UpgradeFx.Sparks(c, t - at - 0.44f, to.x, to.y, 6, 46f, 0.9f, true, 0.3f);
            }
        }

        // ---- the row of stars and the new one on its way ----
        static string Icon(int star) => "up/" + MetaArt.StarIcon(star);
        void Stars(PxCanvas c, float t, float u)
        {
            int target = MetaArt.StarsInTier(star) - 1; bool full = t >= Slot; float show = Seg(u, 0.06f, 0.2f);
            int shown = full ? star : star - 1, lit = MetaArt.StarsInTier(shown);
            var slot = new Vector2(X + (target - 2) * SlotStep, StarsY);
            if (show > 0f)
            {
                float w = 189f * Tw.OutCubic(show);
                c.Rect(X - w, StarsY - 25f, w * 2f, 50f, Pal.Ink, 0.88f); c.Rect(X - w, StarsY - 25f, w * 2f, 2f, Pal.Yellow); c.Rect(X - w, StarsY + 23f, w * 2f, 2f, Pal.Yellow);
                for (int i = 0; i < 5; i++)
                {
                    float x = X + (i - 2) * SlotStep, b = t - Slot - Mathf.Abs(i - target) * 0.05f, s = SlotSize * show * (1f + (b > 0f && b < 0.24f ? 0.35f * Mathf.Sin(b / 0.24f * Mathf.PI) : 0f));
                    if (i < lit) c.Turn(PxCanvas.Of(Icon(shown)), x, StarsY, s, s);
                    else c.Turn(PxCanvas.Of(Icon(1)), x, StarsY, s, s, 0f, 1f, Pal.Slate);
                }
            }
            if (full)
            {
                float b = PxCanvas.OutBack(Seg(t, Slot, Slot + 0.12f)) * 0.62f, a = 1f - Seg(t, Slot + 0.14f, Slot + 0.26f);
                if (a > 0f) { c.Turn(UpgradeFx.Up("burst_gold"), slot.x, slot.y, b, b, 0f, a); c.Turn(PxCanvas.Of(Icon(star)), slot.x, slot.y, SlotSize * 1.3f, SlotSize * 1.3f); }
                UpgradeFx.Sparks(c, t - Slot, slot.x, slot.y, 9, 56f, 1.1f, true, 0.5f, 26f);
                return;
            }
            // it falls on the head, bounces off and lands in its place
            float head = FeetY - Mathf.Min(MetaScene.Tall(hero, form0, 150f, 150f), 122f) - 14f;
            var pic = PxCanvas.Of(Icon(star));
            if (u < 0f)
            {
                float q = Seg(t, Drop, Hit);
                if (q <= 0f) return;
                float y = Mathf.Lerp(-oy / k - 70f, head, q * q), s = Mathf.Lerp(2f, 1.5f, q);
                for (int i = -1; i < 2; i++)
                    c.Poly(i == 0 ? Color.white : UpgradeFx.Sun, 0.8f, new Vector2(X + i * 24f - 5f, y - 190f), new Vector2(X + i * 24f + 5f, y - 190f), new Vector2(X + i * 22f + 9f, y - 8f), new Vector2(X + i * 22f - 9f, y - 8f));
                c.Turn(pic, X, y, s * (1f - 0.12f * q), s * (1f + 0.14f * q), q * 360f);
            }
            else if (u < 0.12f) c.Turn(pic, X, head + 64f, 1.9f, 1.05f);         // both flat for a moment
            else
            {
                float q = Seg(t, Hit + 0.12f, Slot), e = Tw.OutCubic(q), s = Mathf.Lerp(1.5f, 0.95f, q);
                c.Turn(pic, Mathf.Lerp(X, slot.x, q), Mathf.Lerp(head + 40f, slot.y, e) - Mathf.Sin(q * Mathf.PI) * 58f, s, s, 720f * e);
            }
        }

        void Gains(PxCanvas c, float t)
        {
            if (t < Rows - 0.1f) return;
            const float Y = 412f, Step = 27f;
            float open = Tw.OutCubic(Seg(t, Rows - 0.1f, Rows + 0.08f)), h = gains.Count * Step + 18f, x0 = 44f, x1 = 316f;
            c.Nine("panel_dark", x0, Y + h * (1f - open) / 2f, x1 - x0, h * open, open);
            for (int i = 0; i < gains.Count; i++)
            {
                float q = Tw.OutCubic(Seg(t, Rows + i * 0.09f, Rows + i * 0.09f + 0.2f)), y = Y + 9f + Step * (i + 0.5f) + 5.5f; var g = gains[i];
                if (q <= 0f) continue;
                c.Push(); c.Translate(-24f * (1f - q), 0f); c.Fade(q);
                c.Text(g.name, x0 + 16f, y, 17f, Pal.Cream);
                if (g.before != null)
                {
                    c.Text(g.before, 208f, y, 17f, Pal.Light, 2);
                    float b = 0.52f * (1f + 0.12f * Mathf.Sin(t * 7f)); c.Turn(UpgradeFx.Up("arrow"), 226f, y - 5.5f, b, b, 90f);
                }
                c.Text(g.after, x1 - 16f, y, 20f, Pal.Green, 2, 1f + 0.25f * (1f - q));
                c.Pop();
            }
            float tip = Seg(t, RowsDone, RowsDone + 0.2f);
            if (tip > 0f) c.Text("Tap to continue", X, Y + h + 26f, 16f, Color.white, 1, 1f, tip * (0.75f + 0.25f * Mathf.Cos((t - RowsDone) * 4f)));
        }
    }
}
