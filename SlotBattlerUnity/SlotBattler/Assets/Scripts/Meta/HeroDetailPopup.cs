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

        readonly HomeScreen home;
        readonly Popup p;
        readonly float gh, stageH;
        readonly RectTransform still;  // everything that is rebuilt on a change
        readonly RectTransform info;   // trait and skills: only rebuilt for another hero, so the list keeps its place
        readonly RectTransform bar;
        readonly float[] sectionY = new float[Db.MaxForm];   // where the list shows the skills of each form
        ScrollRect list;
        PxCanvas front;
        string heroId;
        int form, ownedForm;
        float upAt = -99f, starAt = -99f, formAt = -99f;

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
            p = FullPopup.Open(home, false, out var box, out gh, SubBar.H);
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

        void Switch(string id) { heroId = id; ownedForm = 0; upAt = starAt = formAt = -99f; BuildInfo(); Build(); }

        void Build()
        {
            if (p == null || !p.root) return;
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
                PxCanvas.Hot(still, FormX, FormY(f), FormSize, FormSize, () => { form = n; formAt = PxCanvas.Now; Build(); ScrollTo(n); });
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
            UI.Panel(still, "panel_inset", false, "power").Px(12, y, 134, 28);
            UI.Label(still, "Power " + Db.HeroCp(hs.level, hs.star), 3, Pal.Yellow, TextAnchor.MiddleCenter, true, true).Px(16, y + 3, 126, 22);
            y += 28f + gap;
            UI.Label(still, "Rank " + hs.level + "/" + cap, 3, Pal.Ink, TextAnchor.MiddleLeft, true, false).Px(15, y, 128, 20);
            var fill = UI.Bar(still, Pal.Gold, out var rankBar);
            rankBar.Px(15, y + 20, 128, 10);
            MetaUi.SetBar(fill, hs.level / (float)cap);
            y += 30f + gap;
            bool hasNext = hs.level < cap && hs.level < 100;
            float sm = Db.StarMult(hs.star), k0 = Db.LevelMult(Mathf.Max(1, hs.level - 1)) * sm, k1 = Db.LevelMult(hs.level) * sm, k2 = Db.LevelMult(hs.level + 1) * sm;
            string[] names = { "ATK", "HP", "ARMOR" };
            float[] bases = { def.atk, def.hp, def.amr };
            bool rising = PxCanvas.Now - upAt < 0.1f;
            for (int i = 0; i < 3; i++)
            {
                var cell = UI.Panel(still, "panel_inset", false, "stat").Px(12, y + i * (statH + gap), 134, statH);
                float ty = Mathf.Floor((statH - 20f) / 2f);
                UI.Label(cell.transform, names[i], 2, Pal.Light, TextAnchor.MiddleLeft, true, true).Px(8, ty, 34, 20);
                int from = Mathf.RoundToInt(bases[i] * k0), to = Mathf.RoundToInt(bases[i] * k1), add = Mathf.RoundToInt(bases[i] * k2) - to;
                string gain = hasNext && add > 0 ? " <#6fc457>+" + add + "</>" : "";
                var l = UI.Label(cell.transform, to + gain, 3, Color.white, TextAnchor.MiddleRight, true, true).Px(44, ty, 83, 20);
                if (rising)
                    Tw.To(l, 0.5f, k => l.text = "<#6fc457>" + Mathf.RoundToInt(Mathf.Lerp(from, to, k)) + "</>" + gain, Tw.OutCubic, () => l.text = to + gain);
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
                MetaUi.Row(cost, 14f, 0.5f, 0f, 0f, 52f);
            }
            else UI.Label(lvBtn.transform, lvBlock ?? "", 2, Pal.Cream, TextAnchor.MiddleCenter, true, true).Px(4, 32, 168, 24);

            // ---- star up ----
            string evBlock = Meta.EvolveBlock(hs);
            var evBtn = BigButton(still, 181, BtnY, evBlock == null ? "btn_yellow" : "btn_grey", "STAR UP", OnEvolve);
            if (hs.star < Db.MaxStar)
            {
                int ns = Db.EvolveSoul(hs.star + 1), nm = Db.EvolveMedal(hs.star + 1), have = Meta.Medals(def.role);
                cost = new List<RectTransform>();
                if (ns > 0) cost.Add(MetaArt.SoulChip(evBtn.transform, def, hs.souls + "/" + ns, hs.souls >= ns ? Color.white : Pal.Pink));
                if (nm > 0) cost.Add(MetaArt.Chip(evBtn.transform, MetaUi.MedalIcon(def.role), have + "/" + nm, have >= nm ? Color.white : Pal.Pink));
                MetaUi.Row(cost, 14f, 0.5f, 0f, 0f, 52f);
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
                sectionY[s + 1] = y;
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
            if (own.Count > 1)      // side by side on the right: a left arrow next to Back would read as Back
            {
                Arrow("prev", 777, true, () => Switch(own[(ix + own.Count - 1) % own.Count]));
                Arrow("next", 929, false, () => Switch(own[(ix + 1) % own.Count]));
            }
            if (Meta.InTeam(heroId))
            {
                var on = HomeUI.Image(barItems, "inset").TL(333, 9, 432, 182).transform;
                HomeUI.Image(on, "check").C(-122, 2, 72, 62);
                HomeUI.Label(on, "In team", 44).Fill(140, 6, 34, 0);
            }
            else if (home)
                HomeUI.Label(HomeUI.Btn(barItems, "blue", () => { p.Close(); TeamPage.Open(home, heroId, true); }).TL(333, 9, 432, 182).transform, "+ TEAM", 48).Fill(40, 0, 40, 10);
        }
        RectTransform barItems;

        void Arrow(string name, float x, bool left, System.Action click)
        {
            var b = HomeUI.Btn(barItems, "frame", click).TL(x, 9, 140, 182);
            b.name = name;
            HomeUI.Image(b.transform, "arrow").C(0, 2, 68, 68).transform.localScale = new Vector3(left ? -1 : 1, 1, 1);
        }

        /// Wrapped text; returns the grid pixels it takes.
        static float Text(Transform parent, string text, float x, float y, float w, bool bold)
        {
            var l = UI.Label(parent, text, 3, Pal.Cream, TextAnchor.UpperLeft, bold, true);
            float h = Mathf.Ceil(l.HeightFor(w * 3f) / 3f);
            l.Px(x, y, w, h);
            return h;
        }

        /// A tap on a form also brings up the skills that come with it.
        void ScrollTo(int f)
        {
            float max = Mathf.Max(0f, list.content.sizeDelta.y - list.RT().sizeDelta.y);
            list.StopMovement();
            Tw.Move(list.content, new Vector2(0f, Mathf.Min(sectionY[f - 1] * 3f, max)), 0.2f);
        }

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
            UI.Label(b.transform, text, 4, Color.white, TextAnchor.MiddleCenter, true, true).Px(4, 7, 168, 24);
            return b;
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
            int h = Mathf.FloorToInt(c.H);
            Color umber = new Color32(115, 61, 34, 255);
            Color honey = new Color32(211, 143, 65, 255);
            Color light = new Color32(255, 245, 192, 255);
            // Uneven, darkened edges and short fibres on the parchment.
            c.Rect(6, 6, 142, h - 12, honey, 0.16f);
            for (int y = 8; y < h - 8; y += 6)
            {
                int len = Mathf.Min(6, h - 8 - y);
                c.Rect(6, y, 2 + Mathf.Floor(PxCanvas.Rnd(y) * 5), len, umber, 0.19f);
                int w = 3 + Mathf.FloorToInt(PxCanvas.Rnd(y + 43) * 5);
                c.Rect(148 - w, y, w, len, honey, 0.38f);
            }
            for (int i = 0; i < h / 2; i++)
            {
                float x = 9 + Mathf.Floor(PxCanvas.Rnd(i + 33) * 130);
                float y = 10 + Mathf.Floor(PxCanvas.Rnd(i + 193) * (h - 22));
                c.Rect(x, y, 2 + i % 5, 1 + i % 2, i % 3 == 0 ? light : umber, i % 3 == 0 ? 0.55f : 0.11f);
            }
            // Stepped brass corners with inset rivets.
            for (int i = 0; i < 4; i++)
            {
                bool right = i % 2 != 0, bottom = i >= 2;
                int x = right ? 145 : 3, y = bottom ? h - 9 : 3;
                c.Rect(right ? 132 : 3, bottom ? h - 7 : 3, 19, 4, umber);
                c.Rect(right ? 147 : 3, bottom ? h - 22 : 3, 4, 19, umber);
                c.Rect(right ? 133 : 4, bottom ? h - 6 : 4, 17, 2, honey);
                c.Rect(right ? 148 : 4, bottom ? h - 21 : 4, 2, 17, honey);
                c.Rect(x, y, 6, 6, umber);
                c.Rect(x + 1, y + 1, 4, 4, honey);
                c.Rect(x + 1, y + 1, 3, 2, light);
            }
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
                c.Rect(160 + PxCanvas.Rnd(i + 3) * 192, y + 38 - q * 240, s, s, MetaArt.Shade(tint, 0.5f), Mathf.Sin(q * Mathf.PI) * 0.8f);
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
            float age = Mathf.Min(up, su);
            Color glow = su < up ? Pal.Yellow : Pal.Cyan;
            if (age < 0.9f)
            {
                float q = age / 0.9f;
                float alpha = Mathf.Min(1f, q * 12f) * (1f - PxCanvas.Seg(q, 0.4f, 1f));
                float radius = 34 + 28 * Tw.OutCubic(q);
                c.Ell(X, y + On, radius + 4, 12, glow, 0.32f * alpha);
                c.Ell(X, y + On, radius, 10, glow, alpha);
                c.Ell(X, y + On, radius - 3, 8, Color.white, 0.95f * alpha);
                c.Ell(X, y + On, radius - 6, 6, Pal.Navy, 0.8f * alpha);
            }
            MetaScene.FootShadow(c, X, y + On);
            MetaScene.Big(c, d, form, X, y + On + pop, t, reach: 94, height: 122);
            if (age < 0.38f)
            {
                // Match the idle frame and foot anchor so only the hero catches the light.
                float fade = PxCanvas.Seg(age, 0.07f, 0.38f);
                Color flash = Color.Lerp(glow, Color.white, 0.55f * (1f - PxCanvas.Seg(age, 0f, 0.12f)));
                MetaScene.Big(c, d, form, X, y + On + pop, t, flash, a: 0.78f * (1f - fade), reach: 94, height: 122);
            }
            else if (ff < 0.12f) MetaScene.Big(c, d, form, X, y + On + pop, t, Color.white, reach: 94, height: 122);
            if (ff < 0.8f) c.Fx("smoke_poof", X, y - 16, ff, 2f, 0.8f);
            c.Pop();
            // The sparks rise outside the silhouette, in unscaled screen pixels.
            if (age < 1.25f)
            {
                for (int i = 0; i < 10; i++)
                {
                    float q = (age - i * 0.05f) / 0.8f;
                    if (q <= 0 || q >= 1) continue;
                    float side = i % 2 == 0 ? -1 : 1;
                    float x = X + side * (26 + (i / 2 * 13) % 31 + 8 * q);
                    float py = y + 2 - (36 + i % 4 * 12) * (1 - (1 - q) * (1 - q));
                    c.Rect(Mathf.Round(x) - 1, Mathf.Round(py), 3, 12 * (1 - q), glow, 0.65f * (1 - q));
                    Glint(c, x, py, q, glow);
                }
            }
        }
        static readonly float[] RampShade = { -0.86f, -0.74f, -0.6f, -0.46f, -0.3f };
        readonly Color[] ramp = new Color[5];

        static void Glint(PxCanvas c, float x, float y, float phase, Color color)
        {
            if (phase <= 0 || phase >= 1) return;
            float a = Mathf.Sin(phase * Mathf.PI);
            int r = Mathf.RoundToInt(5 * a);
            x = Mathf.Round(x); y = Mathf.Round(y);
            c.Ell(x, y, r + 2, r + 2, color, 0.24f * a);
            c.Rect(x - r, y, 2 * r + 1, 1, color, a);
            c.Rect(x, y - r - 1, 1, 2 * r + 3, color, a);
            c.Rect(x - 1, y - 1, 3, 3, Color.white, a);
        }

        void DrawFront(PxCanvas c)
        {
            float up = PxCanvas.Now - upAt, su = PxCanvas.Now - starAt;
            if (up >= 1.2f && su >= 2.2f) return;
            float age = up < su ? up : su - 1f;
            if (age >= 0 && age < 1.2f)
            {
                float rise = Tw.OutCubic(PxCanvas.Seg(age, 0, 0.24f));
                c.Text(up < su ? "RANK UP!" : "STAR UP!", X, FeetY - 92 - 6 * rise, 19,
                    Pal.Yellow, 1, 1f, rise * (1f - PxCanvas.Seg(age, 0.85f, 1.2f)));
            }
            if (su < 0.55f || su >= 1.35f) return;
            var hs = Save.GetHero(heroId); if (hs == null) return;
            float ex = StarX(Mathf.Max(0, MetaArt.StarsInTier(hs.star) - 1));
            if (su < 1f)
            {
                float q = PxCanvas.Seg(su, 0.55f, 1f);
                Glint(c, Mathf.Lerp(X, ex, q), Mathf.Lerp(FeetY - 60, 90, q), q, Pal.Yellow);
            }
            else
            {
                float q = (su - 1f) / 0.35f;
                Glint(c, ex - 6, 90 - 5 * q, q, Pal.Yellow);
                Glint(c, ex + 6, 90 + 5 * q, q, Pal.Yellow);
            }
        }

        void OnLevelUp()
        {
            var hs = Save.GetHero(heroId);
            if (hs == null) return;
            string block = Meta.LevelUpBlock(hs);
            if (block != null) { UI.Toast(block); return; }
            if (home) home.OnHeroLeveled();          // ends the guided step before the popup rebuilds itself
            else Save.SetFlag("tut_levelup");
            upAt = PxCanvas.Now; starAt = -99f;
            Meta.LevelUp(hs);                        // Meta.Changed rebuilds the widgets
            Sfx.Play("level_up");
        }

        void OnEvolve()
        {
            var hs = Save.GetHero(heroId);
            if (hs == null) return;
            string block = Meta.EvolveBlock(hs);
            if (block != null) { UI.Toast(block == "Not enough hero Souls" ? "Summon to find more Souls of " + Db.Hero(heroId).name : block); return; }
            int cap = Db.LevelCap(hs.star);
            starAt = PxCanvas.Now; upAt = -99f;
            if (!Meta.Evolve(hs)) return;
            Sfx.Play("skill_cast");
            float mine = starAt;
            Tw.Delay(1f, () =>
            {
                if (starAt != mine || !p.root) return;
                Sfx.Play("level_up");
                if (Db.LevelCap(hs.star) > cap) UI.Toast("New rank cap: " + Db.LevelCap(hs.star));
            });
        }
    }
}
