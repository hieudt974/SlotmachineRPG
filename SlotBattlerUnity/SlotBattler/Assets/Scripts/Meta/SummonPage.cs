using System.Collections.Generic;
using UnityEngine;
using UnityEngine.UI;

namespace SB
{
    // =====================================================================================
    //  Summon page: the Jester's slot machine waits in its tent
    // =====================================================================================
    public static class SummonPage
    {
        const float MinH = 523f;           // page height of a 9:16 phone, grid pixels
        public const float Top = 44f;      // the scene's row under the top bar

        /// The scene's row at the upper edge of the screen, behind the currencies.
        public static float Head(HomeScreen home, float scale = 1f) => Top - (home ? home.PageTop : 150f) / 3f / scale;

        /// Row of the machine in the scene for a page of this height.
        public static float MachineY(float gh) => 78f + Mathf.Floor(Mathf.Max(0f, gh - MinH) * 0.5f);

        public static void Build(HomeScreen home, RectTransform page, float w, float h)
        {
            var box = MetaUi.FitBox(page, h, MinH * 3f, 2600f);
            float gh = box.sizeDelta.y / 3f;
            var pool = Pool();
            var star = Db.Hero("H_BLADE"); if (!pool.Contains(star)) star = pool[0];
            float my = MachineY(gh), end = gh + Top, head = Head(home, box.localScale.y), payY = end - 155f;
            PxCanvas.Make(box, 0, 0, 360, gh, p =>
            {
                float t = PxCanvas.Now;
                p.Translate(0, -Top);
                MetaScene.Tent(p, t, head, end, my - 82f);
                MetaScene.Awnings(p, t, head);
                MetaScene.Machine(p, MetaScene.MachineX, my, t, -1f, SummonTier.Blue, star, pool, Save.D.summonSinceRare);
                PayTable(p, payY);
            });
            var b1 = SummonBtn(box, home, 1, "btn_blue"); b1.Px(5, gh - 65f, 173, 62);
            var b10 = SummonBtn(box, home, 10, "btn_yellow"); b10.Px(182, gh - 65f, 173, 62);
            var tag = UI.Panel(b10.transform, "btn_red", false, "tag").Px(107, -9, 66, 20);
            UI.Label(tag.transform, "JACKPOT", 2, Pal.Yellow, TextAnchor.MiddleCenter, true, true).Fill(4, 6, 4, 0);
            home.tutSummonBtn = b1.RT();
        }

        /// The heroes that can win: everybody the player owns.
        public static List<HeroDef> Pool()
        {
            var r = new List<HeroDef>();
            foreach (var d in Db.Heroes) if (Save.GetHero(d.id) != null) r.Add(d);
            return r;
        }

        static readonly string[] Rates = { "85%", "15%", "every 10th" };
        static void PayTable(PxCanvas p, float y)
        {
            int left = Mathf.Clamp(10 - Save.D.summonSinceRare, 1, 10);
            p.Nine("panel_dark", 2, y, 356, 88);
            p.Text(left == 1 ? "Jackpot on the next summon!" : "Jackpot in " + left + " summons", 13, y + 18, 13.5f, Pal.Yellow);
            if (left > 1) p.Text("Shards raise your heroes' stars", 347, y + 18, 11.5f, Pal.Cream, 2);
            for (int i = 0; i < 3; i++)
            {
                var k = SummonTier.All[i]; float x = 10 + i * 114;
                p.Nine(k.card, x, y + 25, 112, 56);
                for (int j = 0; j < 3; j++)
                {
                    bool on = j < k.reels;
                    p.Rect(x + 9 + j * 15, y + 34, 13, 15, Pal.Ink); p.Rect(x + 10 + j * 15, y + 35, 11, 13, on ? k.c[4] : Pal.Slate);
                    if (on) p.Mid(PxCanvas.Of("s/helmet"), x + 15.5f + j * 15, y + 41.5f, 0.7f, 1f, k.c[0]);
                }
                p.Text(k.souls + (k.souls > 1 ? " Shards" : " Shard"), x + 58, y + 46, 13, Color.white);
                p.Text(Rates[i], x + 56, y + 69, 13, k.c[4], 1);
            }
        }

        static Button SummonBtn(Transform parent, HomeScreen home, int n, string sprite)
        {
            var b = UI.Btn(parent, sprite, null, () => DoSummon(home, n));
            UI.Label(b.transform, "SUMMON x" + n, 4, Color.white, TextAnchor.MiddleCenter, true, true).Px(4, 7, 165, 25);
            Price(b.transform, n, 54f);
            return b;
        }

        /// What n summons cost right now: Keys first, Diamonds for the missing ones.
        public static void Price(Transform parent, int n, float y)
        {
            int keys = Mathf.Min(n, Save.D.keySummon);
            long dia = (long)Meta.SummonDiamondCost * (n - keys);
            var cost = new List<RectTransform>();
            if (keys > 0) cost.Add(MetaArt.Chip(parent, "key_summon", "x" + keys, Color.white));
            if (dia > 0) cost.Add(MetaArt.Chip(parent, "diamond", UI.Num(dia), Save.D.diamond >= dia ? Color.white : Pal.Pink));
            MetaUi.Row(cost, 20f, 0.5f, 0f, 0f, y);
        }

        public static void DoSummon(HomeScreen home, int n)
        {
            if (Popup.open.Count > 0) return;
            if (!Meta.CanSummon(n)) { UI.Toast("Not enough Summon Keys or Diamonds"); return; }
            if (home) home.OnSummoned();      // ends the guided step before the page rebuilds itself
            else Save.SetFlag("tut_summon");
            int lamps = Save.D.summonSinceRare;
            var res = Meta.Summon(n);
            if (res != null && res.Count > 0) SummonResultPopup.Show(home, res, lamps);
        }
    }

    // =====================================================================================
    //  The show of a summon. The result is already decided and saved when it starts, so it can be skipped at any time.
    // =====================================================================================
    public class SummonResultPopup : MonoBehaviour
    {
        HomeScreen home;
        Popup p;
        RectTransform box;
        float gh, t0, pageTop, head, machineY, sceneY;
        static SummonResultPopup front;    // the latest one
        List<SummonResult> res;
        List<HeroDef> pool;
        int lamps;                         // pity lamps lit before this summon
        bool single, grand;                // grand: a jackpot or a new hero, revealed with the full light show
        Button skip;
        RectTransform end;                 // buttons of the last picture
        PixelLabel tapHint;                // "Tap to continue" under the buttons of a single summon
        const float OneUp = 56f;           // a single result stands this much higher, the hint goes below it
        readonly HashSet<string> done = new HashSet<string>();
        float T => PxCanvas.Now - t0;

        public static void Show(HomeScreen home, List<SummonResult> res, int lamps)
        {
            var p = FullPopup.Open(home, false, out var box, out float gh);
            var s = p.root.gameObject.AddComponent<SummonResultPopup>();
            s.home = home; s.p = p; s.box = box; s.gh = gh; s.lamps = lamps; s.pool = SummonPage.Pool();
            s.res = new List<SummonResult>(res); s.single = res.Count == 1; s.grand = !s.single || res[0].souls >= 4 || res[0].isNew;
            // the jackpot of ten is turned over last
            int j = s.res.FindLastIndex(x => x.souls >= 4);
            if (j >= 0 && j < s.res.Count - 1) { var g = s.res[j]; s.res.RemoveAt(j); s.res.Add(g); }
            s.Begin();
        }

        void Begin()
        {
            // the machine starts exactly where it stands on the page behind
            float barH = home ? (home.PageTop - home.SafeTop) / 3f : 50f;
            float page = Mathf.Max(523f, gh - barH - HomeScreen.TabBarH / 3f);
            pageTop = barH - SummonPage.Top; head = SummonPage.Head(home); front = this; machineY = SummonPage.MachineY(page); sceneY = Mathf.Floor((gh - 640f) / 2f);
            t0 = PxCanvas.Now;
            // the currencies stay in sight while the reels turn: they are lifted over the scene, see Update
            p.panel.GetComponent<Image>().color = new Color(0f, 0f, 0f, 0f);
            p.root.Find("dim").GetComponent<Image>().color = new Color(0f, 0f, 0f, 0f);
            PxCanvas.Make(box, 0, 0, 360, gh, Draw, 60f);
            skip = UI.Btn(box, "btn_grey", "SKIP", Skip, 3).Px(290, gh - 40f, 64, 34);
            skip.gameObject.SetActive(false);
        }

        // Only the sheets of the reveal, and only when no other show is on: AGAIN opens the next one before this one is gone.
        // The machine itself must stay loaded, the page behind is still drawing it.
        static int alive;
        void Awake() { alive++; }
        void OnDestroy() { if (--alive > 0) return; if (home) home.LiftTopBar(false); MetaArt.Unload("summon_circle_blue", "summon_circle_purple", "summon_circle_gold", "jackpot_pillar", "jackpot_firework"); }

        /// Runs once, when the clock passes `at`. Sounds that a skip jumped over stay silent.
        void Once(string key, float at, System.Action a)
        {
            if (T < at || !done.Add(key)) return;
            if (T < at + 0.3f) a();
        }

        // ---------------- one summon ----------------
        /// When the result replaces the machine: right after the reels, or once the soul has swallowed the screen.
        float White(SummonTier k) => k.s3 + (grand ? 1.15f : 0.45f);
        /// When the clock of MetaScene.Reveal reads 0.
        float RevealAt(SummonTier k) => White(k) - (grand ? 0f : MetaScene.PlainAt);
        void Skip()
        {
            if (single) t0 = PxCanvas.Now - RevealAt(SummonTier.Of(res[0].souls)) - MetaScene.NameAt - 0.1f;
            else if (Finale && T < GoldAt) t0 = PxCanvas.Now - GoldAt;
            else t0 = PxCanvas.Now - GoldAt - RevealTime;
        }

        void Draw(PxCanvas c)
        {
            if (single) One(c); else Ten(c);
        }

        void Update()
        {
            if (!skip) return;
            if (home && front == this) home.LiftTopBar(single ? T < White(SummonTier.Of(res[0].souls)) - (grand ? 0.12f : 0f) : !Finale || T < GoldAt || AllShown);
            if (single)
            {
                var k = SummonTier.Of(res[0].souls); float r = T - RevealAt(k);
                skip.gameObject.SetActive(T > 0.2f && T < White(k));
                Machine(k); Reveal(k, RevealAt(k));
                if (r > MetaScene.RevealEnd && !end) EndOne();
                if (tapHint) tapHint.color = new Color(1f, 1f, 1f, 0.7f + 0.3f * Mathf.Cos((r - MetaScene.RevealEnd) * 3.5f));
            }
            else
            {
                skip.gameObject.SetActive(T > DealAt + 0.2f && !AllShown && !(Finale && T > GoldAt));
                Once("lever", 0.38f, () => Sfx.Play("spin_start"));
                for (int i = 0; i < res.Count; i++)
                {
                    int n = i; var k = SummonTier.Of(res[i].souls);
                    Once("deal" + i, DealAt + i * 0.06f, () => Sfx.Play("card_show", 0.5f));
                    Once("flip" + i, FlipAt(i) + 0.13f, () => Sfx.Play(k == SummonTier.Blue ? "card_pick" : "reward", 0.8f));
                }
                if (Finale) Reveal(SummonTier.Gold, GoldAt);
                if (AllShown && !end) EndTen();
            }
        }

        void Machine(SummonTier k)
        {
            Once("key", 0.24f, () => Sfx.Play("hold_lock"));
            Once("lever", 0.38f, () => Sfx.Play("spin_start"));
            Once("s1", k.s1, () => Sfx.Play("reel_stop")); Once("s2", k.s2, () => Sfx.Play("reel_stop")); Once("s3", k.s3, () => Sfx.Play("reel_stop"));
            // the last reel of a jackpot crawls: tick with every symbol that passes
            if (k == SummonTier.Gold && T > k.s2 && T < k.s3)
            {
                int sym = Mathf.FloorToInt(135f * Mathf.Pow(k.s3 - T, 1.75f) / 64f);
                if (sym != tick) { tick = sym; Sfx.Play("reel_tick"); }
            }
            Once("win", k.s3 + 0.05f, () => Sfx.Play(k == SummonTier.Gold ? "jackpot" : "line_win"));
        }
        int tick = -1;

        void Reveal(SummonTier k, float at)
        {
            if (grand) Once("r_circle", at + 0.05f, () => Sfx.Play("skill_cast"));
            if (grand) Once("r_land", at + MetaScene.LandAt, () => Sfx.Play(k == SummonTier.Gold ? "explosion" : "hero_spawn"));
            Once("r_name", at + MetaScene.NameAt, () => Sfx.Play(k == SummonTier.Gold ? "victory" : "unlock"));
            for (int i = 0; i < k.souls; i++) Once("r_soul" + i, at + MetaScene.SoulsAt + i * 0.12f + 0.2f, () => Sfx.Play("reward", 0.7f));
        }

        void One(PxCanvas c)
        {
            float t = T, now = PxCanvas.Now; var k = SummonTier.Of(res[0].souls); var hero = res[0].hero; var col = k.c; float white = White(k);
            if (t >= white)
            {
                float y = sceneY - OneUp;
                c.Push(); c.Translate(0, y); MetaScene.Reveal(c, t - RevealAt(k), k, hero, -y - 60f, gh - y + 60f, grand); c.Pop();
                float flash = grand ? 1f - PxCanvas.Seg(t, white, white + 0.35f) : 0f;
                if (flash > 0f) c.Rect(0, -60, 360, gh + 120, col[5], flash);
                return;
            }
            // a jackpot in the making: the camera moves in on the last reel
            float reach = k == SummonTier.Gold ? PxCanvas.Seg(t, k.s2 + 0.15f, k.s2 + 0.5f) * (1f - PxCanvas.Seg(t, k.s3, k.s3 + 0.2f)) : 0f, e = Tw.OutCubic(reach);
            float z = 1f + 0.55f * e + (reach > 0f ? 0.02f * Mathf.Sin(t * 14f) : 0f), dy = Mathf.Round(50f * Tw.OutCubic(PxCanvas.Seg(t, 0f, 0.35f))), my = machineY + dy, bottom = gh - pageTop + 4f;
            c.Push(); c.Translate(0, pageTop); c.ClipRect(0, head, 360, gh - pageTop - head + 60f);
            c.Push(); c.Translate(180, my + 150); c.Scale(z); c.Translate(-180 - 54f * e, -my - 150);
            MetaScene.Tent(c, now, head - 100f, bottom + 60f, my - 82f);
            MetaScene.Awnings(c, now, head);
            MetaScene.Machine(c, MetaScene.MachineX, my, now, t, k, hero, pool, Mathf.Min(10, lamps + (t > 0.24f ? 1 : 0)));
            if (reach > 0f) Reach(c, t, k, my, 0.72f * reach);
            c.Pop();
            float u = t - k.s3, mx = MetaScene.MachineX + MetaScene.MouthX, mouth = my + MetaScene.MouthY;
            if (grand && u >= 0f)
            {
                if (u < 0.1f) c.Rect(0, head, 360, bottom + 60f - head, col[5], 0.6f);
                c.Fx("merge_burst", mx, my + 150, u, 3f);
                if (k == SummonTier.Gold) { c.Fx("coin_burst", mx - 62, mouth - 8, u - 0.05f, 2f); c.Fx("coin_burst", mx + 62, mouth - 8, u - 0.18f, 2f); c.Fx("confetti", mx, my + 168, u - 0.1f, 2f); }
                else if (k == SummonTier.Purple) c.Fx("star_fall", mx, mouth - 8, u);
                // the soul leaps out of the mouth and swallows the screen
                float q = PxCanvas.Seg(u, 0.35f, 1f);
                if (q > 0f)
                {
                    float y = mouth - Tw.OutCubic(q) * 110 + Tw.InCubic(q) * 60, rr = 12 + Tw.InCubic(q) * 440, sx = mx + 28 * q;
                    c.Ell(sx, y, Mathf.Round(rr * 1.25f), Mathf.Round(rr * 1.25f), col[3], 0.45f); c.Ell(sx, y, Mathf.Round(rr * 1.08f), Mathf.Round(rr * 1.08f), col[4], 0.8f);
                    c.Ell(sx, y, Mathf.Round(rr), Mathf.Round(rr), col[5]); c.Ell(sx, y, Mathf.Round(rr * 0.7f), Mathf.Round(rr * 0.7f), Color.white, 1f - PxCanvas.Seg(q, 0.6f, 1f));
                    for (int i = 0; i < 18; i++) { float a = PxCanvas.Rnd(i) * Mathf.PI * 2f, d = (1f - q) * (30 + PxCanvas.Rnd(i + 5) * 90); c.Rect(mx + Mathf.Cos(a) * d, y + Mathf.Sin(a) * d, 2, 2, col[5]); }
                }
            }
            c.Pop();
            // the last step covers the bars too
            float cover = grand ? PxCanvas.Seg(t, white - 0.12f, white) : 0f;
            if (cover > 0f) c.Rect(0, -60, 360, gh + 120, col[5], cover);
        }

        /// Everything but the last reel goes dark; its frame climbs from blue to gold.
        static void Reach(PxCanvas c, float t, SummonTier k, float my, float a)
        {
            float x = MetaScene.MachineX + MetaScene.ReelX + 2 * MetaScene.ReelStep, y = my + MetaScene.ReelY, w = MetaScene.ReelW, h = MetaScene.ReelH;
            c.Rect(-60, my - 220, x + 60, 860, Pal.Ink, a); c.Rect(x + w, my - 220, 260, 860, Pal.Ink, a); c.Rect(x, my - 220, w, y - my + 220, Pal.Ink, a); c.Rect(x, y + h, w, 860 - (y + h - my + 220), Pal.Ink, a);
            var col = SummonTier.All[Mathf.Min(2, (int)((t - k.s2) / 0.62f))].c;
            for (int i = 0; i < 26; i++)
            {
                float p = (t * 1.6f + PxCanvas.Rnd(i)) % 1f, q = PxCanvas.Rnd(i + 40), d = p * 16; int s = i % 4;
                c.Rect(s == 0 ? x - 3 - d : s == 1 ? x + w + 1 + d : x + q * w, s == 2 ? y - 3 - d : s == 3 ? y + h + 2 + d : y + q * h, 2, 2, col[p < 0.4f ? 5 : 3], 1f - p);
            }
            c.Rect(x - 3, y - 3, w + 6, 2, col[4]); c.Rect(x - 3, y + h + 1, w + 6, 2, col[4]); c.Rect(x - 3, y - 3, 2, h + 6, col[4]); c.Rect(x + w + 1, y - 3, 2, h + 6, col[4]);
        }

        void EndOne()
        {
            end = UI.Rect(box, "end"); end.Fill();
            float y = sceneY - OneUp + 562f; var hero = res[0].hero;
            // a tap anywhere but on the buttons leaves; it reaches past the box to cover the safe areas too
            const float over = 200f;
            var tap = UI.Solid(end, Color.clear, true, "tap").Px(-over, -over, 360 + over * 2f, gh + over * 2f);
            var tb = tap.gameObject.AddComponent<Button>(); tb.transition = Selectable.Transition.None;
            tb.onClick.AddListener(() => { Sfx.Play("ui_click"); p.Close(); });
            tapHint = UI.Label(tap.transform, "Tap to continue", 3, Color.white, TextAnchor.MiddleCenter, true, true); tapHint.Px(over, over + y + 74f, 360, 28);
            bool star = Meta.Unlocked("heroes") && Meta.EvolveBlock(Save.GetHero(hero.id)) == null;
            var again = UI.Btn(end, "btn_blue", null, () =>
            {
                if (!Meta.CanSummon(1)) { UI.Toast("Not enough Summon Keys or Diamonds"); return; }
                var h = home; p.Close(); SummonPage.DoSummon(h, 1);
            }).Px(star ? 14 : 99, y, 162, 60);
            UI.Label(again.transform, "AGAIN", 4, Color.white, TextAnchor.MiddleCenter, true, true).Px(4, 6, 154, 24);
            SummonPage.Price(again.transform, 1, 54f);
            if (star) UI.Btn(end, "btn_green", "STAR UP", () => { var h = home; p.Close(); HeroDetailPopup.Show(h, hero.id); }, 4).Px(184, y, 162, 60);
            Rise(end);
        }

        // ---------------- ten summons ----------------
        const float DealAt = 1.75f, RevealTime = 4.6f, CardW = 66f, CardH = 118f;
        bool Finale => res[res.Count - 1].souls >= 4;
        static float FlipAt(int i) => DealAt + 0.95f + (i < 9 ? i * 0.24f + (i > 2 ? 0.2f : 0f) + (i > 6 ? 0.2f : 0f) : 3.05f);
        float GoldAt => FlipAt(res.Count - 1) + 0.45f;
        bool AllShown => T > GoldAt + (Finale ? RevealTime : 0.4f);

        void Ten(PxCanvas c)
        {
            float t = T, now = PxCanvas.Now; bool all = AllShown;
            if (Finale && t > GoldAt && !all)
            {
                float r = t - GoldAt;
                c.Push(); c.Translate(0, sceneY); MetaScene.Reveal(c, r, SummonTier.Gold, res[res.Count - 1].hero, -sceneY - 60f, gh - sceneY + 60f); c.Pop();
                float flash = 1f - PxCanvas.Seg(r, 0f, 0.35f);
                if (flash > 0f) c.Rect(0, -60, 360, gh + 120, SummonTier.Gold.c[5], flash);
                return;
            }
            float dy = Mathf.Round(50f * Tw.OutCubic(PxCanvas.Seg(t, 0f, 0.35f))), my = machineY + dy, bottom = gh - pageTop + 64f, dark = PxCanvas.Seg(t, DealAt - 0.2f, DealAt + 0.3f);
            c.Push(); c.Translate(0, pageTop); c.ClipRect(0, head, 360, bottom - head);
            MetaScene.Tent(c, now, head, bottom, my - 82f);
            MetaScene.Awnings(c, now, head);
            MetaScene.Machine(c, MetaScene.MachineX, my, now, t < DealAt + 0.2f ? Mathf.Min(t, 1.2f) : -1f, SummonTier.Purple, res[0].hero, pool, lamps);
            if (dark > 0f) c.Rect(0, head, 360, bottom - head, Pal.Ink, 0.84f * dark);
            c.Pop();
            if (dark <= 0f) return;
            float y0 = Mathf.Max(pageTop + 6f, sceneY - 6f);
            c.Push(); c.Translate(0, y0);
            c.Text(all ? "YOU GOT" : "x10 SUMMON", 180, 84, 26, Pal.Yellow, 1, 1f, dark);
            float mx = MetaScene.MachineX + MetaScene.MouthX, mouth = my + pageTop + MetaScene.MouthY - y0;
            for (int i = 0; i < res.Count; i++)
            {
                float a = DealAt + i * 0.06f, q = Tw.OutCubic(PxCanvas.Seg(t, a, a + 0.34f));
                if (q <= 0f) continue;
                var k = SummonTier.Of(res[i].souls); var d = res[i].hero; var col = k.c;
                float ex = 11 + i % 5 * 68 + CardW / 2f, ey = 104 + i / 5 * 126 + CardH / 2f, x = mx + (ex - mx) * q, y = mouth + (ey - mouth) * q - Mathf.Sin(q * Mathf.PI) * 50;
                float at = FlipAt(i), turn = all ? 1f : PxCanvas.Seg(t, at, at + 0.26f), kx = Mathf.Abs(Mathf.Cos(turn * Mathf.PI)), w = Mathf.Max(2f, Mathf.Round(CardW * kx));
                bool waiting = !all && q >= 1f && turn <= 0f;
                if (k == SummonTier.Gold && waiting) x += Mathf.Round(Mathf.Sin(t * 60f) * 2f * PxCanvas.Seg(t, at - 0.9f, at));
                if (k != SummonTier.Blue && (waiting || turn >= 1f))
                {
                    float glow = (waiting ? 0.25f + 0.2f * Mathf.Sin(t * 7f + i) : 0.35f) * 0.6f;
                    for (int g = 6; g >= 2; g -= 2) c.Rect(x - CardW / 2f - g, y - CardH / 2f - g, CardW + g * 2, CardH + g * 2, col[3], glow);
                }
                c.Nine(k.card, x - w / 2f, y - CardH / 2f, w, CardH);
                if (turn < 0.5f)
                {
                    if (w > 40f)
                    {
                        c.Rect(x - w / 2f + 8, y - CardH / 2f + 8, w - 16, CardH - 16, col[1]);
                        for (int r = 0; r < 5; r++) for (int b = 0; b < 3; b++) if ((r + b) % 2 == 1) c.Rect(x + (-24 + b * 17) * kx, y - 50 + r * 21, 15 * kx, 19, col[2], 0.6f);
                        c.Mid(PxCanvas.Of(Art.UI("slot_joker")), x, y, 1f, 1f, null, kx);
                    }
                }
                else
                {
                    if (w > 30f) { c.Rect(x - w / 2f + 7, y - CardH / 2f + 7, w - 14, 54, col[2], 0.7f); c.Mid(PxCanvas.Of(Art.Face(d.Sprite(k.form))), x, y - 26, 1f, 1f, null, kx); }
                    if (turn >= 1f)
                    {
                        c.Text(d.name, x, y + 17, 14, Color.white, 1);
                        c.Mid(PxCanvas.Of(Art.Shard(d)), x - 13, y + 36, 0.75f); c.Text("x" + k.souls, x + 4, y + 41.5f, 15, col[4]);
                    }
                }
                if (!all) c.Fx(k == SummonTier.Blue ? "hit_spark" : "merge_burst", x, y - 10, t - at - 0.13f, k == SummonTier.Blue ? 1f : 2f);
            }
            c.Pop();
        }

        /// Under the ten cards: who can gain a star now, one tap away.
        void EndTen()
        {
            end = UI.Rect(box, "end"); end.Fill();
            float y = Mathf.Max(pageTop + 6f, sceneY - 6f) + 364f;
            var ready = new List<HeroDef>();
            if (Meta.Unlocked("heroes")) foreach (var d in pool) if (Meta.EvolveBlock(Save.GetHero(d.id)) == null) ready.Add(d);
            // those of this summon first
            ready.Sort((a, b) => res.Exists(r => r.hero == b).CompareTo(res.Exists(r => r.hero == a)));
            int n = Mathf.Min(4, ready.Count);
            if (n > 0)
            {
                var pan = UI.Panel(end, "panel_dark", false, "ready").Px(8, y, 344, 36 + n * 38);
                UI.Label(pan.transform, "STAR UP READY", 3, Pal.Yellow, TextAnchor.MiddleCenter, true, true).Px(10, 6, 324, 20);
                for (int i = 0; i < n; i++)
                {
                    var d = ready[i]; var s = Save.GetHero(d.id);
                    var row = UI.Panel(pan.transform, "panel_inset", false, "row").Px(8, 28 + i * 38, 328, 36);
                    UI.Img(row.transform, Art.Face(d.Sprite(1 + s.star / 4))).Px(4, 2, 32, 32);
                    UI.Label(row.transform, d.name, 3, Color.white, TextAnchor.MiddleLeft, true, true).Px(42, 7, 66, 22);
                    MetaArt.Small(row.transform, MetaArt.StarIcon(s.star), s.star > 0 ? (Color?)null : Pal.Steel).Px(110, 11, 14, 14);
                    UI.Label(row.transform, MetaArt.StarsInTier(s.star).ToString(), 3, Color.white, TextAnchor.MiddleLeft, true, true).Px(127, 7, 16, 22);
                    int ns = Db.EvolveSoul(s.star + 1), nm = Db.EvolveMedal(s.star + 1);
                    var cost = new List<RectTransform>();
                    if (ns > 0) cost.Add(MetaArt.ShardChip(row.transform, d, s.souls + "/" + ns, Color.white));
                    if (nm > 0) cost.Add(MetaArt.Chip(row.transform, MetaUi.MedalIcon(d.role), Meta.Medals(d.role) + "/" + nm, Color.white));
                    MetaUi.Row(cost, 12f, 0f, 0.5f, 201f * 3f, 0f);
                    var go = UI.Btn(row.transform, "btn_yellow", "GO", () => { var h = home; p.Close(); HeroDetailPopup.Show(h, d.id); }, 3).Px(262, 4, 62, 28);
                    go.LabelOf().Fill(4, 12, 4, 4);
                }
            }
            UI.Btn(end, "btn_green", "OK", p.Close, 5).Px(100, Mathf.Min(gh - 62f, y + (n > 0 ? 46 + n * 38 : 60)), 160, 54);
            Rise(end);
        }

        static void Rise(RectTransform rt)
        {
            var g = rt.gameObject.AddComponent<CanvasGroup>(); g.alpha = 0f;
            Tw.To(rt, 0.22f, k => { g.alpha = k; rt.anchoredPosition = new Vector2(0f, -36f * (1f - k)); }, Tw.OutCubic);
        }
    }
}
