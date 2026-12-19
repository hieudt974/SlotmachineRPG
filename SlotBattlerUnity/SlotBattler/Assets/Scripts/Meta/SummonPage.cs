using System;
using System.Collections.Generic;
using UnityEngine;
using UnityEngine.UI;

namespace SB
{
    // =====================================================================================
    //  Summon page
    // =====================================================================================
    public static class SummonPage
    {
        public static void Build(HomeScreen home, RectTransform page, float w, float h)
        {
            UI.Solid(page, MetaUi.PageDim).Fill();
            var box = MetaUi.FitBox(page, h, 1300f, 1500f);
            var d = Save.D;

            // ---- banner with featured heroes ----
            var banner = UI.Panel(box, "panel_wood", false, "banner").TC(0, 20, 1030, 590);
            var bt = banner.transform;
            UI.Label(bt, "HERO SUMMON", 5, Pal.Yellow, TextAnchor.MiddleCenter, true, true).TC(0, 24, 960, 80);
            UI.Label(bt, "Recruit new heroes. Duplicates become Souls for evolving.", 2, Pal.Cream, TextAnchor.MiddleCenter, false, true).TC(0, 108, 960, 34);
            var stage = UI.Panel(bt, "panel_inset", false, "stage").TC(0, 156, 960, 400);

            var rare = new List<HeroDef>();
            foreach (var hd in Db.Heroes) if (hd.IsRare && rare.Count < 3) rare.Add(hd);
            var common = new List<HeroDef>();
            foreach (var hd in Db.Heroes) if (!hd.IsRare && Save.GetHero(hd.id) == null && common.Count < 2) common.Add(hd);
            foreach (var hd in Db.Heroes) if (!hd.IsRare && !common.Contains(hd) && common.Count < 2) common.Add(hd);

            var show = new List<HeroDef>();
            var sizes = new List<float>();
            if (common.Count > 0) { show.Add(common[0]); sizes.Add(160f); }
            if (rare.Count > 1) { show.Add(rare[1]); sizes.Add(192f); }
            if (rare.Count > 0) { show.Add(rare[0]); sizes.Add(256f); }
            if (rare.Count > 2) { show.Add(rare[2]); sizes.Add(192f); }
            if (common.Count > 1) { show.Add(common[1]); sizes.Add(160f); }
            for (int i = 0; i < show.Count; i++)
            {
                float x = (i - (show.Count - 1) / 2f) * 190f;
                var hd = show[i];
                MetaUi.Portrait(stage.transform, hd.sprite, sizes[i], true).Pin(0.5f, 0f, x, 78f);
                UI.Label(stage.transform, hd.name, 2, hd.IsRare ? Pal.Pink : Color.white, TextAnchor.UpperCenter, true, true).BC(x, 16, 184, 58);
            }

            // ---- keys + pity ----
            var keyBar = UI.Panel(box, "panel_dark", false, "keys").TC(0, 626, 1030, 112);
            var info = new List<RectTransform>();
            info.Add(MetaUi.Chip(keyBar.transform, "key_summon", "x" + d.keySummon, Color.white, 4, 64f));
            int left = Mathf.Clamp(10 - d.summonSinceRare, 1, 10);
            info.Add(MetaUi.Chip(keyBar.transform, "star_gold", "Rare guaranteed in " + left + (left == 1 ? " summon" : " summons"), Pal.Cream, 2, 48f));
            MetaUi.Row(info, 48f, 0.5f, 0.5f, 0f, 2f);

            // ---- buttons ----
            var b1 = SummonBtn(box, home, 1, "btn_blue");
            b1.TC(-262, 756, 500, 190);
            var b10 = SummonBtn(box, home, 10, "btn_yellow");
            b10.TC(262, 756, 500, 190);
            home.tutSummonBtn = b1.RT();

            // ---- drop rates ----
            var note = UI.Panel(box, "panel_dark", false, "rates").TC(0, 966, 1030, 280);
            UI.Label(note.transform, "RATES", 3, Pal.Yellow, TextAnchor.MiddleLeft, true, true).TL(36, 24, 400, 46);
            UI.Label(note.transform,
                "Weight per hero: Common 10 : Rare 3.\n" +
                "Every 10 summons guarantee at least 1 Rare hero.\n" +
                "Out of Keys? Each summon costs " + Meta.SummonDiamondCost + " Diamonds.",
                3, Pal.Cream, TextAnchor.UpperLeft, false, true).TL(36, 82, 958, 170);
        }

        static Button SummonBtn(Transform parent, HomeScreen home, int n, string sprite)
        {
            var b = UI.Btn(parent, sprite, null, () => DoSummon(home, n));
            UI.Label(b.transform, "Summon x" + n, 4, Color.white, TextAnchor.MiddleCenter, true, true).TC(0, 22, 480, 64);
            int keys = Mathf.Min(n, Save.D.keySummon);
            long dia = (long)Meta.SummonDiamondCost * (n - keys);
            var cost = new List<RectTransform>();
            if (keys > 0) cost.Add(MetaUi.Chip(b.transform, "key_summon", "x" + keys, Color.white, 3, 48f));
            if (dia > 0) cost.Add(MetaUi.Chip(b.transform, "diamond", UI.Num(dia), Save.D.diamond >= dia ? Color.white : Pal.Red, 3, 48f));
            MetaUi.Row(cost, 20f, 0.5f, 0f, 0f, 58f);
            return b;
        }

        static void DoSummon(HomeScreen home, int n)
        {
            if (Popup.open.Count > 0) return;
            if (!Meta.CanSummon(n)) { UI.Toast("Not enough Summon Keys or Diamonds"); return; }
            if (home) home.OnSummoned();      // ends the guided step before the page rebuilds itself
            else Save.SetFlag("tut_summon");
            var res = Meta.Summon(n);
            if (res != null && res.Count > 0) SummonResultPopup.Show(res);
        }
    }

    // =====================================================================================
    //  Summon results: heroes pop in one by one
    // =====================================================================================
    public static class SummonResultPopup
    {
        public static void Show(List<SummonResult> res)
        {
            int n = res.Count;
            bool single = n == 1;
            int cols = single ? 1 : 5;
            int rows = (n + cols - 1) / cols;
            float cw = single ? 340f : 180f, ch = single ? 470f : 292f, gap = 8f;
            float bodyH = 20f + rows * (ch + gap) + 150f;
            var p = new Popup("RESULTS", 1000, bodyH + 120f, false);
            var body = p.body;

            for (int i = 0; i < n; i++)
            {
                var r = res[i];
                if (r == null || r.hero == null) continue;
                int row = i / cols, col = i % cols;
                int cnt = Mathf.Min(cols, n - row * cols);
                float x = (col - (cnt - 1) / 2f) * (cw + gap);
                float y = 20f + row * (ch + gap);

                var cell = UI.Panel(body, HeroesPage.Frame(r.hero), false, "result").TC(x, y, cw, ch);
                var ct = cell.transform;
                MetaUi.Portrait(ct, r.hero.sprite, single ? 256f : 160f, single).Pin(0.5f, 1f, 0f, single ? -24f : -12f);
                UI.Label(ct, r.hero.name, single ? 3 : 2, r.hero.IsRare ? Pal.Pink : Color.white, TextAnchor.UpperCenter, true, true)
                    .TC(0, single ? 290f : 176f, cw - 8f, single ? 88f : 58f);
                UI.Label(ct, r.isNew ? "NEW!" : "+1 Soul", single ? 4 : 2, r.isNew ? Pal.Yellow : Pal.Cyan, TextAnchor.MiddleCenter, true, true)
                    .BC(0, single ? 26f : 10f, cw - 8f, single ? 60f : 34f);

                // hidden until its turn comes
                ct.localScale = Vector3.zero;
                Tw.Delay(0.3f + i * 0.22f, () =>
                {
                    if (!ct) return;
                    ct.localScale = Vector3.one;
                    Tw.PopIn(ct, 0.25f);
                    Sfx.Play("reward", 0.8f);
                });
            }
            UI.Btn(body, "btn_green", "OK", p.Close).BC(0, 10, 360, 120);
        }
    }
}
