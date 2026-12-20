using System;
using System.Collections.Generic;
using UnityEngine;
using UnityEngine.UI;

namespace SB
{
    // =====================================================================================
    //  Heroes page: deck row + collection grid
    // =====================================================================================
    public static class HeroesPage
    {
        public static string Frame(HeroDef d) => d.IsRare ? "card_epic" : "card_rare";

        public static bool Upgradable(HeroSave s) => s != null && (Meta.LevelUpBlock(s) == null || Meta.EvolveBlock(s) == null);

        public static void Build(HomeScreen home, RectTransform page, float w, float h)
        {
            UI.Solid(page, MetaUi.PageDim).Fill();
            var deck = Save.D.deck;

            // ---- deck row ----
            var head = UI.Panel(page, "panel_dark", false, "deck");
            head.TopBar(10, 410, 10, 10);
            var ht = head.transform;
            UI.Label(ht, "TEAM", 4, Pal.Yellow, TextAnchor.MiddleLeft, true, true).TL(34, 24, 420, 56);
            UI.Label(ht, "Power: <#fee761>" + Meta.TeamCp() + "</>", 3, Pal.Cream, TextAnchor.MiddleRight, true, true).TR(34, 28, 520, 48);
            const float cw = 196f, gap = 10f;
            float x0 = (w - 20f - (5 * cw + 4 * gap)) / 2f;
            RectTransform tut = null;
            for (int i = 0; i < 5; i++)
            {
                float x = x0 + i * (cw + gap);
                HeroSave hs = i < deck.Count ? Save.GetHero(deck[i]) : null;
                if (hs == null)
                {
                    var empty = UI.Panel(ht, "panel_inset", false, "empty").TL(x, 92, cw, 296);
                    UI.Icon(empty.transform, "plus", 64).C(0, 0, 64, 64).color = MetaUi.Dim;
                    continue;
                }
                var card = DeckCard(ht, home, hs.id);
                card.TL(x, 92, cw, 296);
                if (tut == null && Meta.LevelUpBlock(hs) == null) tut = card.RT();
            }
            home.tutHeroCard = tut;

            // ---- collection grid ----
            var content = UI.Scroll(page, out var sr);
            sr.RT().Fill(0, 0, 0, 430);
            home.pageScroll = sr;

            var order = new List<HeroDef>();
            foreach (var id in deck)
            {
                if (Save.GetHero(id) == null) continue;
                var d = Db.Hero(id);
                if (!order.Contains(d)) order.Add(d);
            }
            foreach (var d in Db.Heroes) if (Save.GetHero(d.id) != null && !order.Contains(d)) order.Add(d);
            int owned = order.Count;
            foreach (var d in Db.Heroes) if (!order.Contains(d)) order.Add(d);

            UI.Label(content, "ALL HEROES  <#fee761>" + owned + "/" + Db.Heroes.Count + "</>", 3, Pal.Cream, TextAnchor.MiddleLeft, true, true).TL(30, 6, 800, 50);
            const float gw = 336f, gh = 330f, gg = 14f;
            float gx0 = (w - (3 * gw + 2 * gg)) / 2f;
            for (int i = 0; i < order.Count; i++)
            {
                int col = i % 3, row = i / 3;
                var c = GridCard(content, home, order[i]);
                c.TL(gx0 + col * (gw + gg), 64f + row * (gh + gg), gw, gh);
            }
            int rows = (order.Count + 2) / 3;
            UI.SetContentHeight(content, 64f + rows * (gh + gg) + 20f);
        }

        static Button DeckCard(Transform parent, HomeScreen home, string id)
        {
            var d = Db.Hero(id);
            var s = Save.GetHero(id);
            var b = UI.Btn(parent, Frame(d), null, () => HeroDetailPopup.Show(home, id));
            var t = b.transform;
            MetaUi.Portrait(t, d.sprite, 170f).Pin(0.5f, 1f, 0f, -16f);
            UI.Icon(t, MetaUi.RoleIcon(d.role), 48).TL(8, 8, 48, 48);
            UI.Label(t, d.name, 2, Color.white, TextAnchor.UpperCenter, true, true).TC(0, 184, 190, 58);
            UI.Label(t, "Lv " + s.level, 3, Pal.Yellow, TextAnchor.MiddleCenter, true, true).BC(0, 12, 186, 44);
            if (Upgradable(s))
            {
                var a = UI.Icon(t, "arrow_up", 48);
                a.TR(6, 6, 48, 48);
                a.gameObject.AddComponent<MetaBobber>();
            }
            return b;
        }

        static Button GridCard(Transform parent, HomeScreen home, HeroDef d)
        {
            var s = Save.GetHero(d.id);
            bool owned = s != null;
            string id = d.id;
            var b = UI.Btn(parent, owned ? Frame(d) : "panel_inset", null, () =>
            {
                if (Save.GetHero(id) != null) HeroDetailPopup.Show(home, id);
                else UI.Toast("Not owned - get heroes from Summon");
            });
            var t = b.transform;
            var por = MetaUi.Portrait(t, d.sprite, 170f);
            por.Pin(0.5f, 1f, 0f, -18f);
            UI.Icon(t, MetaUi.RoleIcon(d.role), 48).TL(12, 12, 48, 48);
            if (!owned)
            {
                por.color = new Color(0.3f, 0.33f, 0.45f, 1f);   // dimmed, still visible on the ink panel
                UI.Icon(t, "lock", 64).TC(0, 66, 64, 64);
                UI.Label(t, d.name, 2, Pal.Grey, TextAnchor.MiddleCenter, true, true).TC(0, 188, 324, 34);
                UI.Label(t, d.IsRare ? "Rare - not owned" : "Not owned", 2, Pal.Grey, TextAnchor.MiddleCenter, false, true).TC(0, 238, 324, 34);
                return b;
            }

            UI.Label(t, d.name, 2, Color.white, TextAnchor.MiddleCenter, true, true).TC(0, 188, 324, 34);
            UI.Label(t, "Lv " + s.level, 3, Pal.Yellow, TextAnchor.MiddleLeft, true, true).TL(20, 228, 150, 44);
            var stars = MetaUi.Stars(t, s.star, 32f);
            stars.anchorMin = stars.anchorMax = new Vector2(1f, 1f);
            stars.pivot = new Vector2(1f, 1f);
            stars.anchoredPosition = new Vector2(-18f, -234f);
            if (s.souls > 0) MetaUi.Chip(t, "soul", "x" + s.souls, Pal.Cyan, 2, 32f).PinTL(20, 280);
            if (Save.D.deck.Contains(id)) UI.Icon(t, "check", 48).TR(12, 12, 48, 48);
            if (Upgradable(s))
            {
                var a = UI.Icon(t, "arrow_up", 48);
                a.TR(12, 68, 48, 48);
                a.gameObject.AddComponent<MetaBobber>();
            }
            return b;
        }
    }

    // =====================================================================================
    //  Hero detail popup: stats, skill, level up, evolve, put into the deck
    // =====================================================================================
    public class HeroDetailPopup
    {
        const float W = 940f;          // body width (panel 1000 - 2 x 30)
        const float BottomH = 336f;    // deck row + cost rows + buttons

        readonly HomeScreen home;
        readonly string heroId;
        readonly Popup p;
        RectTransform portrait;

        public static void Show(HomeScreen home, string heroId)
        {
            if (Save.GetHero(heroId) == null) return;
            new HeroDetailPopup(home, heroId);
        }

        HeroDetailPopup(HomeScreen home, string heroId)
        {
            this.home = home;
            this.heroId = heroId;
            p = new Popup(Db.Hero(heroId).name, 1000, 1440);
            MetaUi.FitTitle(p);
            p.root.gameObject.AddComponent<MetaListener>().onChanged = Build;
            if (home && home.tutStep == "lv_card") home.tutStep = "lv_btn";
            Build();
        }

        void Build()
        {
            if (p == null || !p.root) return;
            var hs = Save.GetHero(heroId);
            if (hs == null) { p.Close(); return; }
            var def = Db.Hero(heroId);
            var body = p.body;
            MetaUi.Clear(body);
            int cap = Db.LevelCap(hs.star);
            bool inDeck = Save.D.deck.Contains(heroId);

            // ---- portrait + summary ----
            var frame = UI.Panel(body, HeroesPage.Frame(def), false, "frame").TL(0, 10, 270, 270);
            var por = MetaUi.Portrait(frame.transform, def.sprite, 250f, true);
            por.Pin(0.5f, 0.5f);
            portrait = por.RT();

            const float ix = 294f;
            UI.Icon(body, MetaUi.RoleIcon(def.role), 48).TL(ix, 16, 48, 48);
            UI.Label(body, MetaUi.RoleName(def.role) + "  -  " + (def.IsRare ? "<#f6757a>Rare</>" : "<#c0cbdc>Common</>"),
                3, Pal.Cream, TextAnchor.MiddleLeft, true, true).TL(ix + 60f, 16, 560, 48);
            UI.Label(body, "Level " + hs.level + "<#8b9bb4>/" + cap + "</>", 4, Color.white, TextAnchor.MiddleLeft, true, true).TL(ix, 76, 620, 60);
            var stars = MetaUi.Stars(body, hs.star, 48f);
            stars.PinTL(ix, 146);
            UI.Label(body, hs.star + (hs.star == 1 ? " star" : " stars"), 2, Pal.Light, TextAnchor.MiddleLeft, false, true).TL(ix + stars.sizeDelta.x + 16f, 146, 200, 48);
            UI.Label(body, "Power: <#fee761>" + Db.HeroCp(hs.level, hs.star) + "</>", 3, Pal.Cream, TextAnchor.MiddleLeft, true, true).TL(ix, 208, 390, 48);
            MetaUi.Chip(body, "soul", "Souls: " + hs.souls, Pal.Cyan, 2, 48f).PinTL(ix + 400f, 208);

            // ---- stats (base x level x star; the green number is what the next level adds) ----
            float lm = Db.LevelMult(hs.level), sm = Db.StarMult(hs.star), lm2 = Db.LevelMult(hs.level + 1);
            bool hasNext = hs.level < cap && hs.level < 100;
            var stat = UI.Panel(body, "panel_inset", false, "stats").TL(0, 296, W, 150);
            string[] names = { "ATK", "HP", "AMR" };
            float[] bases = { def.atk, def.hp, def.amr };
            for (int i = 0; i < 3; i++)
            {
                float cx = (i - 1) * (W / 3f);
                int v = Mathf.RoundToInt(bases[i] * lm * sm);
                int nv = Mathf.RoundToInt(bases[i] * lm2 * sm);
                string vs = v.ToString(), gs = hasNext && nv > v ? "+" + (nv - v) : "";
                UI.Label(stat.transform, names[i], 2, Pal.Light, TextAnchor.MiddleCenter, true, true).TC(cx, 20, 300, 32);
                string txt = gs.Length > 0 ? vs + " <#63c74d>" + gs + "</>" : vs;
                int sc = vs.Length + gs.Length + 1 > 9 ? 3 : 4;
                UI.Label(stat.transform, txt, sc, Color.white, TextAnchor.MiddleCenter, true, true).TC(cx, 60, 306, 64);
            }

            float y = 456f;
            var tn = UI.Label(body, "Stats at Tier 1 (" + Db.TierName[1] + "): a fresh hero only has its basic attack. Merge 2 in battle to raise the Tier: Tier " + Db.SkillTier + " unlocks the skill, Tier " + Db.PassiveTier + " the passive, and stats scale with the Tier multiplier.",
                2, Pal.Light, TextAnchor.UpperLeft, false, true);
            float tnh = tn.HeightFor(W - 20f);
            tn.TL(10, y, W - 20f, tnh);
            y += tnh + 12f;

            // ---- skill + star-1 bonus ----
            y = TextPanel(body, y, "Skill: " + def.skillName, Pal.Yellow, def.skillDesc, Pal.Cream,
                "Cooldown " + def.skillCd.ToString("0.#") + "s", null);
            y += 12f;
            bool s1 = hs.star >= 1;
            y = TextPanel(body, y, "1-Star Bonus", s1 ? Pal.Yellow : Pal.Grey, def.star1Desc, s1 ? Pal.Cream : Pal.Grey,
                s1 ? "Active" : "Unlocks at 1 star", s1 ? "check" : "lock");

            // ---- bottom: deck row ----
            if (inDeck)
            {
                var chip = MetaUi.Chip(body, "check", "In the team", Pal.Green, 3, 48f);
                MetaUi.Row(new List<RectTransform> { chip }, 0f, 0.5f, 0f, 0f, 276f);
            }
            else UI.IconBtn(body, "btn_blue", "plus", "JOIN TEAM", PickSlot, 4, 64f).BC(0, 222, 440, 110);

            // ---- bottom: level up ----
            string lvBlock = Meta.LevelUpBlock(hs);
            if (hasNext)
            {
                int g = Db.LevelGold(hs.level), tk = Db.LevelToken(hs.level);
                var items = new List<RectTransform>();
                items.Add(MetaUi.Chip(body, "gold", UI.Num(g), Save.D.gold >= g ? Color.white : Pal.Red, 3, 48f));
                items.Add(MetaUi.Chip(body, "token_upgrade", Save.D.tokenUp + "/" + tk, Save.D.tokenUp >= tk ? Color.white : Pal.Red, 3, 48f));
                if (Db.NeedsBreakthrough(hs.level))
                {
                    int bk = Db.BreakthroughCost(hs.level);
                    items.Add(MetaUi.Chip(body, "token_break", Save.D.tokenBreak + "/" + bk, Save.D.tokenBreak >= bk ? Color.white : Pal.Red, 3, 48f));
                }
                MetaUi.Row(items, 16f, 0.5f, 0f, -239f, 174f);
            }
            else UI.Label(body, lvBlock ?? "", 2, Pal.Light, TextAnchor.MiddleCenter, false, true).BC(-239, 142, 450, 64);
            var lvBtn = UI.Btn(body, lvBlock == null ? "btn_green" : "btn_grey", "UPGRADE", OnLevelUp, 4);
            lvBtn.BC(-239, 0, 462, 130);

            // ---- bottom: evolve ----
            string evBlock = Meta.EvolveBlock(hs);
            if (hs.star < Db.MaxStar)
            {
                int ns = Db.EvolveSoul(hs.star + 1), nm = Db.EvolveMedal(hs.star + 1);
                var items = new List<RectTransform>();
                if (ns > 0) items.Add(MetaUi.Chip(body, "soul", hs.souls + "/" + ns, hs.souls >= ns ? Color.white : Pal.Red, 3, 48f));
                if (nm > 0)
                {
                    int have = Meta.Medals(def.role);
                    items.Add(MetaUi.Chip(body, MetaUi.MedalIcon(def.role), have + "/" + nm, have >= nm ? Color.white : Pal.Red, 3, 48f));
                }
                if (items.Count > 0) MetaUi.Row(items, 16f, 0.5f, 0f, 239f, 174f);
            }
            else UI.Label(body, evBlock ?? "", 2, Pal.Light, TextAnchor.MiddleCenter, false, true).BC(239, 142, 450, 64);
            var evBtn = UI.Btn(body, evBlock == null ? "btn_yellow" : "btn_grey", "EVOLVE", OnEvolve, 4);
            evBtn.BC(239, 0, 462, 130);

            // ---- fit the panel to its content ----
            float panelH = y + 24f + BottomH + 120f;
            float maxH = Game.I && Game.I.canvasRT ? Game.I.canvasRT.rect.height - 110f : 1800f;
            if (maxH > 600f) panelH = Mathf.Min(panelH, maxH);
            p.panel.sizeDelta = new Vector2(1000f, panelH);

            // ---- guided first level up ----
            if (home && home.tutStep == "lv_btn")
            {
                if (lvBlock == null) Tutorial.Point(lvBtn.RT(), "Tap UPGRADE to make your hero stronger!");
                else home.AbortGuide();
            }
        }

        /// Inset panel with a title line and a wrapped description. Returns the y below it.
        static float TextPanel(Transform body, float y, string title, Color titleCol, string desc, Color descCol, string side, string sideIcon)
        {
            var pn = UI.Panel(body, "panel_inset", false, "info");
            var d = UI.Label(pn.transform, desc ?? "", 3, descCol, TextAnchor.UpperLeft, false, true);
            float dh = d.HeightFor(W - 56f);
            float h = 20f + 46f + 8f + dh + 26f;
            pn.TL(0, y, W, h);
            UI.Label(pn.transform, title, 3, titleCol, TextAnchor.MiddleLeft, true, true).TL(28, 20, W - 340f, 46);
            float sx = 28f;
            if (sideIcon != null)
            {
                UI.Icon(pn.transform, sideIcon, 48).TR(24, 18, 48, 48);
                sx = 82f;
            }
            if (!string.IsNullOrEmpty(side))
                UI.Label(pn.transform, side, 2, Pal.Light, TextAnchor.MiddleRight, false, true).TR(sx, 20, 280, 46);
            d.TL(28, 74, W - 56f, dh);
            return y + h;
        }

        void OnLevelUp()
        {
            var hs = Save.GetHero(heroId);
            if (hs == null) return;
            string block = Meta.LevelUpBlock(hs);
            if (block != null) { UI.Toast(block); return; }
            if (home) home.OnHeroLeveled();          // ends the guided step before the popup rebuilds itself
            else Save.SetFlag("tut_levelup");
            if (!Meta.LevelUp(hs)) return;           // Meta.Changed has rebuilt the body: `portrait` is the new one
            Sfx.Play("level_up");
            if (portrait) Tw.Punch(portrait, 0.2f, 0.25f);
        }

        void OnEvolve()
        {
            var hs = Save.GetHero(heroId);
            if (hs == null) return;
            string block = Meta.EvolveBlock(hs);
            if (block != null) { UI.Toast(block); return; }
            if (!Meta.Evolve(hs)) return;
            Sfx.Play("level_up");
            if (portrait) Tw.Punch(portrait, 0.3f, 0.35f);
            UI.Toast("Evolved! New level cap: " + Db.LevelCap(hs.star));
        }

        /// Choose which of the 5 deck slots this hero replaces.
        void PickSlot()
        {
            var deck = Save.D.deck;
            if (deck.Contains(heroId)) return;
            var pp = new Popup("CHOOSE A SLOT", 1000, 600);
            var body = pp.body;
            UI.Label(body, "Pick a team hero to replace with " + Db.Hero(heroId).name, 3, Pal.Cream, TextAnchor.MiddleCenter, false, true).TopBar(4, 90, 10, 10);
            int n = Mathf.Min(5, deck.Count);
            for (int i = 0; i < n; i++)
            {
                int slot = i;
                var d = Db.Hero(deck[i]);
                var s = Save.GetHero(deck[i]);
                var b = UI.Btn(body, HeroesPage.Frame(d), null, () =>
                {
                    pp.Close();
                    if (slot >= Save.D.deck.Count) return;
                    Meta.SetDeck(slot, heroId);
                    Sfx.Play("card_show");
                    UI.Toast(Db.Hero(heroId).name + " joined the team");
                });
                b.TL(i * 188f, 104, 180, 290);
                var t = b.transform;
                MetaUi.Portrait(t, d.sprite, 160f).Pin(0.5f, 1f, 0f, -14f);
                UI.Label(t, d.name, 2, Color.white, TextAnchor.UpperCenter, true, true).TC(0, 178, 174, 58);
                UI.Label(t, "Lv " + (s != null ? s.level : 1), 3, Pal.Yellow, TextAnchor.MiddleCenter, true, true).BC(0, 10, 170, 44);
            }
        }
    }
}
