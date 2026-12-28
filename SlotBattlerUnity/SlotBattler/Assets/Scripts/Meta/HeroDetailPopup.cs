using System.Collections.Generic;
using UnityEngine;
using UnityEngine.UI;

namespace SB
{
    /// A popup that covers the whole screen. `box` is the design area: 1080 wide, at least 640 grid pixels tall, below the notch.
    /// bar: canvas units kept free at the bottom for a SubBar, they are not part of the box.
    public static class FullPopup
    {
        public static Popup Open(HomeScreen home, bool pop, out RectTransform box, out float gh, float bar = 0f)
        {
            var p = new Popup(null, 1080, 1920, false, "panel_dark", pop: pop);
            var im = p.panel.GetComponent<Image>();
            im.type = Image.Type.Simple; im.sprite = Art.WhiteUI; im.color = Pal.Ink;
            p.panel.Fill(); p.body.Fill();
            float full = Game.I.canvasRT.rect.height, top = home ? home.SafeTop : 0f, bottom = home ? home.SafeBottom : 0f, h = full - top - bottom - bar, min = 1920f - bar;
            box = UI.Rect(p.body, "box");
            box.TC(0, top, 1080, Mathf.Max(h, min));
            float s = Mathf.Min(1f, h / min);
            box.localScale = new Vector3(s, s, 1f);
            gh = Mathf.Max(h, min) / 3f;
            return p;
        }
    }

    // =====================================================================================
    //  Hero detail, a sub menu of the hero list. From the top: what upgrades cost, the stats beside the hero and its four forms,
    //  a list with the trait and every battle skill, rank up and star up. Back, the next hero and the team are on the bottom bar.
    //  A taller phone gives the hero a little more room and the list the rest.
    // =====================================================================================
    public class HeroDetailPopup
    {
        const float MinH = 573f;                             // grid pixels above the bar on a 9:16 phone
        const float StageY = 46f, StageMin = 238f, BtnH = 62f;
        const float CostY = 62f, ShardSize = 78f;             // canvas units: the price sits between the caption and the dark lip of the button

        readonly HomeScreen home;
        readonly Popup p;
        readonly float gh, stageH;
        readonly RectTransform still;  // everything that is rebuilt on a change
        readonly RectTransform info;   // trait and skills: only rebuilt for another hero, so the list keeps its place
        readonly RectTransform bar;
        ScrollRect list;
        PxCanvas front;
        string heroId;
        int form, ownedForm;
        float upAt = -99f, starAt = -99f, formAt = -99f;   // starAt: when the hero is back from the show of a star up
        bool away;                                           // the hero is in that show
        readonly RectTransform box;
        readonly float[] was = new float[3];                 // the stats before the last upgrade
        int wasPower;
        readonly Rect[] rows = new Rect[5];                  // power, rank and the three stats on the sheet: they light up

        float StageEnd => StageY + stageH;
        float InfoY => StageEnd + 2f;
        float BtnY => Mathf.Floor(gh) - BtnH - 1f;             // right above the bottom bar

        public static void Show(HomeScreen home, string heroId)
        {
            if (Save.GetHero(heroId) == null) return;
            new HeroDetailPopup(home, heroId);
        }

        HeroDetailPopup(HomeScreen home, string heroId)
        {
            this.home = home; this.heroId = heroId;
            p = FullPopup.Open(home, false, out box, out gh, SubBar.H);
            stageH = StageMin + Mathf.Round(Mathf.Clamp((gh - MinH) * 0.3f, 0f, 70f));
            PxCanvas.Make(box, 0, 0, 360, StageEnd, DrawStage);
            still = UI.Rect(box, "still"); still.Fill();
            info = UI.Rect(box, "info"); info.Fill();
            front = PxCanvas.Make(box, 0, 0, 360, gh, DrawFront);
            bar = SubBar.Make(p.body, home ? home.SafeBottom : 0f);
            p.root.gameObject.AddComponent<MetaListener>().onChanged = Build;
            if (home && home.tutStep == "lv_card") home.tutStep = "lv_btn";
            BuildInfo();
            Build();
        }

        void Switch(string id) { heroId = id; ownedForm = 0; away = false; upAt = starAt = formAt = -99f; BuildInfo(); Build(); }

        void Build()
        {
            if (p == null || !p.root || away) return;       // the old numbers stay until the star has landed
            var hs = Save.GetHero(heroId);
            if (hs == null) { p.Close(); return; }
            var def = Db.Hero(heroId);
            int current = Mathf.Clamp(1 + hs.star / 4, 1, Db.MaxForm);
            if (current != ownedForm) form = ownedForm = current;
            MetaUi.Clear(still);
            int cap = Db.LevelCap(hs.star);
            var d = Save.D;

            // ---- what upgrades cost ----
            var top = UI.Panel(still, "panel_dark", true, "top").Px(0, 0, 360, 44);
            TopChip(top.transform, 0, "gold", UI.Num(d.gold)); TopChip(top.transform, 1, "token_upgrade", d.tokenUp.ToString());
            TopChip(top.transform, 2, MetaUi.MedalIcon(def.role), Meta.Medals(def.role).ToString());

            // ---- the hero: name, stars, form ----
            // The portrait previews a battle form. The sheet always shows permanent stats.
            for (int f = 1; f <= Db.MaxForm; f++)
            {
                int n = f;
                PxCanvas.Hot(still, FormX, FormY(f), FormSize, FormSize, () => { form = n; formAt = PxCanvas.Now; Build(); });
            }
            UI.Panel(still, "panel_wood", true, "name").Px(156, StageY, 202, 34);
            UI.Label(still, def.name, 4, Pal.Cream, TextAnchor.MiddleCenter, true, true).Px(164, StageY + 3, 186, 26);
            UI.Panel(still, "panel_wood", true, "form").Px(156, StageEnd - 28, 150, 28);
            UI.Label(still, def.forms[form - 1], 3, Pal.Yellow, TextAnchor.MiddleCenter, true, true).Px(162, StageEnd - 26, 138, 22);
            int stars = MetaArt.StarsInTier(hs.star);
            for (int i = 0; i < 5; i++)
                MetaArt.Small(still, i < stars ? MetaArt.StarIcon(hs.star) : "star_silver",
                    i < stars ? (Color?)null : new Color(0.36f, 0.41f, 0.55f, 0.9f)).Px(StarX(i) - 7, 83, 14, 14);

            // ---- stats (base x rank x star; the green number is what the next rank adds) ----
            var sheet = UI.Panel(still, "panel_parchment", true, "stats").Px(2, StageY, 154, stageH);
            sheet.transform.SetAsFirstSibling();
            // Make draws immediately. Keep the paper grain fixed between frames.
            PxCanvas.Make(sheet.transform, 0, 0, 154, stageH, DrawPaper).enabled = false;
            // The rows take 168 pixels. What is left goes into the stat rows first, then into the 8 gaps.
            float left = stageH - 16f - 168f, statH = 28f + Mathf.Min(8f, Mathf.Floor(left / 9f)), gap = Mathf.Floor((left - (statH - 28f) * 3f) / 8f);
            float y = StageY + 8f + gap;
            UI.Icon(still, MetaUi.RoleIcon(def.role), 84).Px(13, y, 26, 26);
            UI.Label(still, def.role.ToString(), 3, Pal.Ink, TextAnchor.MiddleLeft, true, false).Px(43, y, 100, 26);
            y += 26f + gap;
            bool rising = PxCanvas.Now - Mathf.Max(upAt, starAt) < 0.1f;
            var pp = UI.Panel(still, "panel_inset", false, "power").Px(12, y, 134, 28);
            if (rising) UpgradeFx.Lit(pp.transform);
            int power = Db.HeroCp(hs.level, hs.star), oldPower = wasPower;
            var pl = UI.Label(still, "Power " + power, 3, Pal.Yellow, TextAnchor.MiddleCenter, true, true).Px(16, y + 3, 126, 22);
            rows[0] = new Rect(12, y, 134, 28);
            if (rising) Tw.To(pl, 0.5f, k => pl.text = "Power " + Mathf.RoundToInt(Mathf.Lerp(oldPower, power, k)), Tw.OutCubic);
            y += 28f + gap;
            var rl = UI.Label(still, "Rank " + hs.level + "/" + cap, 3, Pal.Ink, TextAnchor.MiddleLeft, true, false).Px(15, y, 128, 20);
            rows[1] = new Rect(12, y - 2, 134, 34);
            if (rising)
            {   // grows from its left end, the paper has no room there
                rl.RT().pivot = new Vector2(0f, 0.5f); rl.RT().anchoredPosition -= new Vector2(0f, 30f);
                Tw.To(rl, 0.32f, k => rl.transform.localScale = Vector3.one * (1f + 0.22f * Mathf.Sin(k * Mathf.PI)));
                rl.color = LeafText; Tw.Delay(0.9f, () => { if (rl) rl.color = Pal.Ink; });
            }
            var fill = UI.Bar(still, Pal.Gold, out var rankBar);
            rankBar.Px(15, y + 20, 128, 10);
            MetaUi.SetBar(fill, hs.level / (float)cap);
            y += 30f + gap;
            bool hasNext = hs.level < cap && hs.level < 100;
            float sm = Db.StarMult(hs.star), k1 = Db.LevelMult(hs.level) * sm, k2 = Db.LevelMult(hs.level + 1) * sm;
            string[] names = { "ATK", "HP", "ARMOR" };
            float[] bases = { def.atk, def.hp, def.amr };
            for (int i = 0; i < 3; i++)
            {
                var cell = UI.Panel(still, "panel_inset", false, "stat").Px(12, y + i * (statH + gap), 134, statH);
                if (rising) UpgradeFx.Lit(cell.transform);
                float ty = Mathf.Floor((statH - 20f) / 2f);
                UI.Label(cell.transform, names[i], 2, Pal.Light, TextAnchor.MiddleLeft, true, true).Px(8, ty, 34, 20);
                rows[2 + i] = new Rect(12, y + i * (statH + gap), 134, statH);
                int from = Mathf.RoundToInt(was[i]), to = Mathf.RoundToInt(bases[i] * k1), add = Mathf.RoundToInt(bases[i] * k2) - to;
                string gain = hasNext && add > 0 ? " <#6fc457>+" + add + "</>" : "";
                var l = UI.Label(cell.transform, to + gain, 3, Color.white, TextAnchor.MiddleRight, true, true).Px(44, ty, 83, 20);
                if (rising)
                {   // first what this upgrade gave, in yellow, then what the next one will give
                    string got = " <#ffe14a>+" + (to - from) + "</>";
                    Tw.Punch(cell.transform, 0.07f, 0.24f);
                    Tw.To(l, 0.4f, k => l.text = Mathf.RoundToInt(Mathf.Lerp(from, to, k)) + got, Tw.OutCubic, () => Tw.To(l, 0.9f, k => { }, null, () => l.text = to + gain));
                }
            }

            // ---- rank up ----
            string lvBlock = Meta.LevelUpBlock(hs);
            var lvBtn = BigButton(still, 3, BtnY, lvBlock == null ? "btn_green" : "btn_grey", "RANK UP", OnLevelUp);
            var cost = new List<RectTransform>();
            if (hasNext)
            {
                int g = Db.LevelGold(hs.level), tk = Db.LevelToken(hs.level);
                cost.Add(MetaArt.Chip(lvBtn.transform, "gold", UI.Num(g), d.gold >= g ? Color.white : Pal.Pink));
                cost.Add(MetaArt.Chip(lvBtn.transform, "token_upgrade", tk.ToString(), d.tokenUp >= tk ? Color.white : Pal.Pink));
                if (Db.NeedsBreakthrough(hs.level))
                {
                    int bk = Db.BreakthroughCost(hs.level);
                    cost.Add(MetaArt.Chip(lvBtn.transform, "token_break", d.tokenBreak + "/" + bk, d.tokenBreak >= bk ? Color.white : Pal.Pink));
                }
                MetaUi.Row(cost, 14f, 0.5f, 0f, 0f, CostY);
            }
            else UI.Label(lvBtn.transform, lvBlock ?? "", 2, Pal.Cream, TextAnchor.MiddleCenter, true, true).Px(4, 32, 168, 24);

            // ---- star up ----
            string evBlock = Meta.EvolveBlock(hs);
            var evBtn = BigButton(still, 181, BtnY, evBlock == null ? "btn_yellow" : "btn_grey", "STAR UP", OnEvolve);
            if (hs.star < Db.MaxStar)
            {
                int ns = Db.EvolveSoul(hs.star + 1), nm = Db.EvolveMedal(hs.star + 1), have = Meta.Medals(def.role);
                // the bar fills with the Shards of this hero; the Medals of the high stars stand to its right
                float barW = 144f;
                if (nm > 0)
                {
                    var medals = MetaArt.Chip(evBtn.transform, MetaUi.MedalIcon(def.role), have + "/" + nm, have >= nm ? Color.white : Pal.Pink);
                    float w = Mathf.Ceil(medals.sizeDelta.x / 3f);
                    MetaUi.Row(new List<RectTransform> { medals }, 0f, 0f, 0f, (168f - w / 2f) * 3f, CostY);
                    barW -= w + 2f;
                }
                ShardBar(evBtn.transform, def, 22f, barW, hs.souls, ns);
            }
            else UI.Label(evBtn.transform, evBlock ?? "", 2, Pal.Cream, TextAnchor.MiddleCenter, true, true).Px(4, 32, 168, 24);

            // ---- guided first level up ----
            if (home && home.tutStep == "lv_btn")
            {
                if (lvBlock == null) Tutorial.Point(lvBtn.RT(), "Tap RANK UP to make your hero stronger!");
                else home.AbortGuide();
            }
        }

        // ---------------- the list: the trait, then both skills of every evolution ----------------
        void BuildInfo()
        {
            MetaUi.Clear(info); MetaUi.Clear(barItems ? barItems : barItems = UI.Rect(bar, "items").Fill());
            var def = Db.Hero(heroId);
            const float W = 340f;
            float viewH = BtnY - 2f - InfoY - 12f;
            UI.Panel(info, "panel_dark", true, "list").Px(2, InfoY, 356, viewH + 12f);
            var content = UI.Scroll(info, out list);
            list.Px(7, InfoY + 6f, 347, viewH);

            float y = 0f;
            var trait = UI.Panel(content, "panel_wood", false, "trait");
            UI.Label(trait.transform, "TRAIT", 2, Pal.Yellow, TextAnchor.MiddleLeft, true, true).Px(10, 5, 46, 18);
            UI.Label(trait.transform, def.traitName, 3, Color.white, TextAnchor.MiddleLeft, true, true).Px(56, 4, 274, 20);
            float h = 24f + Text(trait.transform, def.traitDesc, 10, 24, W - 20f, true) + 7f;
            trait.Px(0, 0, W, h);
            y += h + 2f;
            for (int s = 0; s < 3; s++)
            {
                UI.Label(content, "BATTLE SKILL  <#ffd76e>Lv " + Db.EvolveLevel[s] + "</>", 3, Pal.Cyan, TextAnchor.MiddleLeft, true, true).Px(5, y, 200, 20);
                UI.Label(content, "Choose 1 of 2 in battle", 2, Pal.Light, TextAnchor.MiddleRight, true, true).Px(190, y, W - 195f, 20);
                y += 21f;
                foreach (var sk in def.skills[s])
                {
                    var card = UI.Panel(content, "panel_inset", false, "skill");
                    var ic = UI.Img(card.transform, Art.Skill(sk.id));
                    UI.Label(card.transform, sk.name, 3, Pal.Yellow, TextAnchor.MiddleLeft, true, true).Px(50, 4, 200, 18);
                    UI.Label(card.transform, sk.Kind, 2, sk.Active ? Pal.Cyan : Pal.Green, TextAnchor.MiddleRight, true, true).Px(240, 4, W - 249f, 18);
                    h = Mathf.Max(50f, 22f + Text(card.transform, sk.desc, 50, 22, W - 58f, false) + 6f);
                    ic.Px(7, Mathf.Floor((h - 36f) / 2f), 36, 36);
                    card.Px(0, y, W, h);
                    y += h + 2f;
                }
                y += 3f;
            }
            y -= 5f;
            UI.SetContentHeight(content, y * 3f);

            // a thin bar shows that there is more below
            var rail = UI.Solid(list.transform, Pal.Ink, false, "rail").Px(343, 0, 4, viewH);
            var handle = UI.Solid(rail.transform, Pal.Steel, false, "handle").Fill();
            var sb = rail.gameObject.AddComponent<Scrollbar>();
            sb.transition = Selectable.Transition.None;
            sb.handleRect = handle.RT(); sb.direction = Scrollbar.Direction.BottomToTop;
            list.verticalScrollbar = sb; list.verticalScrollbarVisibility = ScrollRect.ScrollbarVisibility.AutoHide;

            // ---- bottom bar ----
            SubBar.Back(barItems, p.Close);
            var own = new List<string>();
            foreach (var x in Db.Heroes) if (Save.GetHero(x.id) != null) own.Add(x.id);
            int ix = own.IndexOf(heroId);
            if (own.Count > 1)      // one switch on the right: a left arrow next to Back would read as Back
            {
                UI.Panel(barItems, "panel_inset", false, "switch").TL(804, 50, 244, 96);
                HomeUI.Label(barItems, (ix + 1) + "/" + own.Count, 36, Pal.Yellow).TL(866, 50, 120, 94);
                Arrow("prev", 804, true, () => Switch(own[(ix + own.Count - 1) % own.Count]));
                Arrow("next", 926, false, () => Switch(own[(ix + 1) % own.Count]));
            }
            if (Meta.InTeam(heroId))
            {
                HomeUI.Image(barItems, "check").TL(388, 64, 72, 68);
                HomeUI.Label(barItems, "In team", 46, null, TextAnchor.MiddleLeft).TL(474, 38, 300, 120);
            }
            else if (home)
                HomeUI.Label(HomeUI.Btn(barItems, "wave", () => { p.Close(); TeamPage.Open(home, heroId, true); }).TL(340, 38, 400, 120).transform, "Deploy", 52).Fill(20, 10, 20, 0);
        }
        RectTransform barItems;

        void Arrow(string name, float x, bool left, System.Action click)
        {
            var b = HomeUI.Btn(barItems, "inset", click).TL(x, 30, 122, 136);      // half of the switch, taller than it looks: easy to hit
            b.name = name;
            b.image.color = Color.clear;
            HomeUI.Image(b.transform, "arrow").C(left ? -10 : 10, 0, 56, 56).transform.localScale = new Vector3(left ? -1 : 1, 1, 1);
        }

        /// Wrapped text; returns the grid pixels it takes.
        static float Text(Transform parent, string text, float x, float y, float w, bool bold)
        {
            var l = UI.Label(parent, text, 3, Pal.Cream, TextAnchor.UpperLeft, bold, true);
            float h = Mathf.Ceil(l.HeightFor(w * 3f) / 3f);
            l.Px(x, y, w, h);
            return h;
        }

        static readonly Color LeafText = Art.Hex("1f8a34");

        static float StarX(int i) => X + (i - 2) * 17f;

        static void TopChip(Transform top, int i, string icon, string text)
        {
            var c = UI.Panel(top, "panel_inset", false, icon).Px(7 + i * 116, 7, 114, 30);
            MetaArt.Small(c.transform, icon).Px(8, 8, 14, 14);
            UI.Label(c.transform, text, 3, Color.white, TextAnchor.MiddleLeft, true, true).Px(27, 5, 82, 20);
        }

        static Button BigButton(Transform parent, float x, float y, string sprite, string text, System.Action onClick)
        {
            var b = UI.Btn(parent, sprite, null, onClick).Px(x, y, 176, BtnH);
            UI.Label(b.transform, text, 4, Color.white, TextAnchor.MiddleCenter, true, true).Px(4, 5, 168, 24);
            return b;
        }

        /// How many of the Shards for the next star are there: 2/5 on a bar, with the Shard over its left end.
        static void ShardBar(Transform parent, HeroDef def, float x, float w, int have, int need)
        {
            var fill = UI.Bar(parent, have >= need ? Pal.Green : Pal.Blue, out var root);
            root.name = "shard_bar"; root.Px(x, 32, w, 18);
            MetaUi.SetBar(fill, have / (float)need);
            UI.Label(root, have + "/" + need, 3, Color.white, TextAnchor.MiddleCenter, true, true).Px(8, 0, w - 10f, 18);
            MetaArt.ShardIcon(parent, def, ShardSize).Px(x - 14f, 28, ShardSize / 3f, ShardSize / 3f);
        }

        // ---------------- the stage ----------------
        const float X = 232f;                                // middle of the hero, left of the form tiles
        const float PortraitScale = 0.8f;
        const float FormX = 308f, FormSize = 48f;
        float FormStep => Mathf.Min(58f, Mathf.Floor((stageH - 36f) / Db.MaxForm));
        float FormY(int f) => StageY + 36f + (f - 1) * FormStep;
        float FeetY => StageEnd - 52f - Mathf.Round((stageH - StageMin) * 0.4f);

        static void DrawPaper(PxCanvas c)
        {
            // a faint pattern of dots so the sheet is not one flat colour
            Color warm = new Color32(236, 205, 150, 255);
            for (int y = 0; 16 + y * 14 < c.H - 12; y++)
                for (int x = 0; x < 10; x++) c.Ell(12 + x * 14 + (y % 2) * 7, 16 + y * 14, 1.5f, 1.5f, warm, 0.45f);
        }

        void DrawStage(PxCanvas c)
        {
            if (Save.GetHero(heroId) == null) return;
            var d = Db.Hero(heroId); var tint = MetaArt.Tint(d);
            float t = PxCanvas.Now, up = t - upAt, su = t - starAt, ff = t - formAt, y = FeetY;
            for (int i = 0; i < ramp.Length; i++) ramp[i] = MetaArt.Shade(tint, RampShade[i]);
            c.Rays(X, y - 82f * PortraitScale, ramp, 14, t * 0.02f, 250, 40, StageEnd);
            for (int i = 0; i < 16; i++)
            {
                float q = (t * (0.10f + PxCanvas.Rnd(i) * 0.1f) + PxCanvas.Rnd(i + 9)) % 1f, s = i % 3 == 0 ? 2 : 1;
                c.Ell(160 + PxCanvas.Rnd(i + 3) * 192, y + 38 - q * 240, s, s, MetaArt.Shade(tint, 0.5f), Mathf.Sin(q * Mathf.PI) * 0.8f);
            }
            for (int f = 1; f <= Db.MaxForm; f++)
            {
                float left = FormX, ly = FormY(f);
                bool on = f == form;
                c.Nine(on ? "card_legendary" : "panel_inset", left, ly, FormSize, FormSize);
                c.Rect(left + 6, ly + 6, 36, 36, tint, on ? 0.5f : 0.22f);
                c.Push(); c.ClipRect(left + 6, ly + 6, 36, 36);
                c.Spr(PxCanvas.Of(Art.Face(d.Sprite(f))), left, ly + 2); c.Pop();
                c.Rect(left + 6, ly + 31, 36, 11, Pal.Ink, 0.72f);
                c.Text("Lv " + (f == 1 ? 1 : Db.EvolveLevel[f - 2]), left + 24, ly + 43, 12.5f, on ? Pal.Yellow : Pal.Cream, 1);
            }
            // Scale the pedestal, hero and effects together around the foot anchor.
            c.Push();
            c.Translate(X, y);
            c.Scale(PortraitScale);
            c.Translate(-X, -y);
            MetaScene.Pedestal(c, X, y - 2, tint, 78);
            float pop = ff < 0.25f ? -Mathf.Round(Mathf.Sin(ff / 0.25f * Mathf.PI) * 8f) : 0f;
            const float On = 3f;         // from FeetY to the middle of the pedestal's top
            bool gold = su < up; float age = Mathf.Min(up, su);
            c.fps = age < UpgradeFx.RankTime ? 60f : 30f;
            if (!away)
            {
                float lift = 0f, sx = 1f, sy = 1f;
                UpgradeFx.Hop(gold ? age + 0.35f : age, 30f, 0.74f, out lift, out sx, out sy);       // back from the show: only the landing
                UpgradeFx.Back(c, age, X, y + On, y - (y - StageY - 6f) / PortraitScale, gold);
                MetaScene.FootShadow(c, X, y + On);
                MetaScene.Big(c, d, form, X, y + On + pop - lift, t, reach: 94, height: 122, sx: sx, sy: sy);
                float flash = gold ? 0f : 0.95f * (1f - PxCanvas.Seg(age, 0.05f, 0.26f));
                if (flash > 0f) MetaScene.Big(c, d, form, X, y + On + pop - lift, t, Color.white, a: flash, reach: 94, height: 122, sx: sx, sy: sy);
                else if (ff < 0.12f) MetaScene.Big(c, d, form, X, y + On + pop, t, Color.white, reach: 94, height: 122);
                UpgradeFx.Front(c, age, X, y + On, gold);
            }
            if (ff < 0.8f) c.Fx("smoke_poof", X, y - 16, ff, 2f, 0.8f);
            c.Pop();
        }
        static readonly float[] RampShade = { -0.86f, -0.74f, -0.6f, -0.46f, -0.3f };
        readonly Color[] ramp = new Color[5];

        void DrawFront(PxCanvas c)
        {
            float up = PxCanvas.Now - upAt, su = PxCanvas.Now - starAt, age = Mathf.Min(up, su);
            c.fps = age < UpgradeFx.RankTime ? 60f : 30f;
            if (away || age > UpgradeFx.RankTime) return;
            for (int i = 0; i < rows.Length; i++) UpgradeFx.Row(c, age - 0.04f - i * 0.05f, rows[i]);
            if (up < su) { UpgradeFx.Title(c, "RANK UP!", X, FeetY - 98f, 31f, up - 0.03f, 1f, Pal.Yellow); return; }
            var hs = Save.GetHero(heroId); if (hs == null) return;
            UpgradeFx.Sparks(c, su, StarX(Mathf.Max(0, MetaArt.StarsInTier(hs.star) - 1)), 90f, 8, 26f, 0.7f, true);
        }

        /// Keeps the numbers of this moment, to count up from them.
        void Remember(HeroSave hs)
        {
            var def = Db.Hero(heroId); float k = Db.LevelMult(hs.level) * Db.StarMult(hs.star);
            was[0] = def.atk * k; was[1] = def.hp * k; was[2] = def.amr * k; wasPower = Db.HeroCp(hs.level, hs.star);
        }

        void OnLevelUp()
        {
            var hs = Save.GetHero(heroId);
            if (hs == null) return;
            string block = Meta.LevelUpBlock(hs);
            if (block != null) { UI.Toast(block); return; }
            if (home) home.OnHeroLeveled();          // ends the guided step before the popup rebuilds itself
            else Save.SetFlag("tut_levelup");
            Remember(hs);
            upAt = PxCanvas.Now; starAt = -99f;
            Meta.LevelUp(hs);                        // Meta.Changed rebuilds the widgets
            Sfx.Play("level_up"); Sfx.Play("hero_spawn", 0.6f);
        }

        void OnEvolve()
        {
            var hs = Save.GetHero(heroId);
            if (hs == null || away) return;
            string block = Meta.EvolveBlock(hs);
            if (block != null) { UI.Toast(block == "Not enough hero Shards" ? "Summon to find more Shards of " + Db.Hero(heroId).name : block); return; }
            var def = Db.Hero(heroId); int cap = Db.LevelCap(hs.star), oldForm = ownedForm;
            Remember(hs);
            upAt = starAt = -99f; away = true;
            if (!Meta.Evolve(hs)) { away = false; return; }
            int newForm = Mathf.Clamp(1 + hs.star / 4, 1, Db.MaxForm);
            float k = Db.LevelMult(hs.level) * Db.StarMult(hs.star);
            var gains = new List<StarUpShow.Gain>();
            void Gain(string name, float from, float to) => gains.Add(new StarUpShow.Gain { name = name, before = Mathf.RoundToInt(from).ToString(), after = Mathf.RoundToInt(to).ToString() });
            Gain("Power", wasPower, Db.HeroCp(hs.level, hs.star));
            Gain("ATK", was[0], def.atk * k); Gain("HP", was[1], def.hp * k); Gain("ARMOR", was[2], def.amr * k);
            if (Db.LevelCap(hs.star) > cap) Gain("Rank cap", cap, Db.LevelCap(hs.star));
            if (newForm != oldForm) gains.Add(new StarUpShow.Gain { name = "New look", after = def.forms[newForm - 1] });
            var show = StarUpShow.Make(p.root);
            show.hero = def; show.star = hs.star; show.form0 = oldForm; show.form1 = newForm; show.gains = gains;
            show.heroFrom = OnScreen(X, FeetY + 3f); show.shardFrom = OnScreen(181f + 88f, BtnY + BtnH / 2f);
            show.done = () => { away = false; if (!p.root) return; starAt = PxCanvas.Now; Build(); };
            show.Begin();
        }

        /// A place in the box as grid pixels of the whole popup.
        Vector2 OnScreen(float x, float y)
        {
            Vector2 q = p.root.InverseTransformPoint(box.TransformPoint(new Vector3(box.rect.xMin + x * 3f, box.rect.yMax - y * 3f)));
            return new Vector2(q.x - p.root.rect.xMin, p.root.rect.yMax - q.y) / 3f;
        }
    }
}
