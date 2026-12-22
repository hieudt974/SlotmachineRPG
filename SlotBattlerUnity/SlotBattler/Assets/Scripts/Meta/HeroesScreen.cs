using System;
using System.Collections.Generic;
using UnityEngine;
using UnityEngine.UI;

namespace SB
{
    // =====================================================================================
    //  Heroes page: the team of five on top, every hero below
    // =====================================================================================
    public static class HeroesPage
    {
        public static string Frame(HeroDef d) => d.role == Role.Tanker ? "card_rare" : d.role == Role.Support ? "card_epic" : "card_legendary";

        public static bool Upgradable(HeroSave s) => s != null && (Meta.LevelUpBlock(s) == null || Meta.EvolveBlock(s) == null);

        public static void Build(HomeScreen home, RectTransform page, float w, float h)
        {
            UI.Solid(page, MetaUi.PageDim).Fill();
            var box = MetaUi.FitBox(page, h, 1500f, 1660f);
            float bh = box.sizeDelta.y;
            var head = UI.Panel(box, "panel_dark", false, "head").TC(0, 14, 1040, 100);
            UI.Label(head.transform, "HEROES", 4, Pal.Yellow, TextAnchor.MiddleLeft, true, true).Fill(34, 6, 400, 6);
            UI.Label(head.transform, "Team power: <#ffd76e>" + Meta.TeamCp() + "</>", 3, Pal.Cream, TextAnchor.MiddleRight, true, true).Fill(400, 6, 34, 6);
            // ---- the team of five ----
            var team = UI.Panel(box, "panel_wood", false, "team").TC(0, 124, 1040, 292);
            UI.Label(team.transform, "YOUR TEAM", 3, Pal.Yellow, TextAnchor.MiddleLeft, true, true).TL(34, 16, 400, 44);
            UI.Label(team.transform, "These 5 are on the reels", 2, Pal.Cream, TextAnchor.MiddleRight, true, true).TR(34, 16, 540, 44);
            for (int i = 0; i < Save.D.deck.Count; i++)
            {
                var d = Db.Hero(Save.D.deck[i]);
                var b = UI.Btn(team.transform, Frame(d), null, () => HeroDetailPopup.Show(home, d.id));
                b.TL(26 + i * 199, 66, 190, 204);
                UI.Img(b.transform, Art.Face(d.sprite)).C(0, 18, 144, 144);
                UI.Label(b.transform, d.name, 3, Color.white, TextAnchor.MiddleCenter, true, true).BottomBar(16, 40, 6, 6);
            }

            // ---- everybody ----
            var content = UI.Scroll(box, out var sr);
            sr.RT().TC(0, 428, 1060, bh - 428f - 6f);
            const float gap = 12f, rh = 274f;
            RectTransform tut = null;
            float y = 0f;
            var list = new List<HeroDef>();
            foreach (var d in Db.Heroes) if (Save.GetHero(d.id) != null) list.Add(d);
            foreach (var d in Db.Heroes) if (Save.GetHero(d.id) == null) list.Add(d);
            foreach (var d in list)
            {
                var s = Save.GetHero(d.id);
                var c = s != null ? Card(content, home, d, s, rh) : Locked(content, d, rh);
                c.TC(0, y, 1040, rh);
                y += rh + gap;
                if (tut == null && s != null && Meta.LevelUpBlock(s) == null) tut = c.RT();
            }
            UI.SetContentHeight(content, y);
            home.tutHeroCard = tut;
        }

        static Button Locked(Transform parent, HeroDef d, float rh)
        {
            var b = UI.Btn(parent, "panel_dark", null, () => UI.Toast(d.name + " joins after Camp " + d.unlock));
            var t = b.transform;
            float ps = Art.Unit(d.sprite).iconPx * 3f;
            var por = MetaUi.Portrait(t, d.sprite, ps); por.Pin(0f, 0f, 138f - ps / 2f, 30f); por.color = new Color(0.1f, 0.12f, 0.22f, 1f);
            UI.Icon(t, "lock", 72).TL(104, 110, 72, 72);
            UI.Label(t, d.name + " <#8b96b8>" + d.title + "</>", 4, Pal.Light, TextAnchor.MiddleLeft, true, true).TL(256, 28, 600, 56);
            UI.Label(t, "Joins after Camp " + d.unlock, 3, Pal.Yellow, TextAnchor.MiddleLeft, true, true).TL(256, 88, 700, 48);
            UI.Label(t, d.blurb, 3, Pal.Light, TextAnchor.UpperLeft, false, true).TL(256, 142, 740, 100);
            return b;
        }

        static Button Card(Transform parent, HomeScreen home, HeroDef d, HeroSave s, float rh)
        {
            var b = UI.Btn(parent, Frame(d), null, () => HeroDetailPopup.Show(home, d.id));
            var t = b.transform;
            // looks and drawn height differ per hero: 3x pixels, feet on one line
            float ps = Art.Unit(d.sprite).iconPx * 3f;
            MetaUi.Portrait(t, d.sprite, ps, true).Pin(0f, 0f, 138f - ps / 2f, 30f);
            UI.Label(t, d.name + " <#c3cde4>" + d.title + "</>", 4, Color.white, TextAnchor.MiddleLeft, true, true).TL(256, 28, 560, 56);
            UI.Icon(t, d.melee ? "melee" : "ranged", 56).TL(256, 88, 56, 56);
            UI.Label(t, d.traitName, 3, Pal.Cyan, TextAnchor.MiddleLeft, true, true).TL(320, 90, 400, 52);
            if (Meta.InTeam(d.id)) UI.Label(t, "TEAM", 2, Pal.Green, TextAnchor.MiddleCenter, true, true).TL(68, 24, 140, 36);
            UI.Label(t, "Rank " + s.level, 4, Pal.Yellow, TextAnchor.MiddleRight, true, true).TR(96, 28, 240, 56);
            var stars = MetaUi.Stars(t, s.star, 36f);
            stars.anchorMin = stars.anchorMax = new Vector2(1f, 1f); stars.pivot = new Vector2(1f, 1f); stars.anchoredPosition = new Vector2(-34f, -98f);
            // the four forms it goes through in battle
            for (int f = 1; f <= Db.MaxForm; f++)
            {
                var cell = UI.Panel(t, "panel_inset", false, "form").TL(256 + (f - 1) * 176, 148, 168, rh - 148 - 34);
                UI.Img(cell.transform, Art.Face(d.Sprite(f))).BC(-28, 5, 96, 96);
                UI.Label(cell.transform, "Lv\n" + (f == 1 ? 1 : Db.EvolveLevel[f - 2]), 2, f == 1 ? Pal.Light : Pal.Yellow, TextAnchor.MiddleCenter, true, true).RC(8, 0, 56, 80);
            }
            if (Upgradable(s))
            {
                var a = UI.Icon(t, "arrow_up", 56);
                a.TR(28, 28, 56, 56);
                a.gameObject.AddComponent<MetaBobber>();
            }
            return b;
        }
    }

    // =====================================================================================
    //  Hero detail popup: forms, stats, battle skills, rank up, star up
    // =====================================================================================
    public class HeroDetailPopup
    {
        const float W = 940f;          // body width (panel 1000 - 2 x 30)
        const float BottomH = 220f;    // cost rows + buttons

        readonly HomeScreen home;
        readonly string heroId;
        readonly Popup p;
        RectTransform portrait;
        int selected;                  // skill shown in the text panel: evolution * 2 + choice

        public static void Show(HomeScreen home, string heroId)
        {
            if (Save.GetHero(heroId) == null) return;
            new HeroDetailPopup(home, heroId);
        }

        HeroDetailPopup(HomeScreen home, string heroId)
        {
            this.home = home;
            this.heroId = heroId;
            var d = Db.Hero(heroId);
            p = new Popup(d.name + " " + d.title, 1000, 1440);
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

            // ---- the four forms ----
            var stage = UI.Panel(body, "panel_inset", false, "forms").TL(0, 6, W, 380);
            float[] fx = { -354f, -140f, 96f, 332f };
            for (int f = 1; f <= Db.MaxForm; f++)
            {
                var por = MetaUi.Portrait(stage.transform, def.Sprite(f), Art.Unit(def.Sprite(f)).iconPx * (f == 4 ? 3f : 3f), true);
                por.Pin(0.5f, 0f, fx[f - 1], 78f);
                if (f == 1) portrait = por.RT();
                UI.Label(stage.transform, def.forms[f - 1], 2, f == 1 ? Color.white : Pal.Yellow, TextAnchor.MiddleCenter, true, true).BC(fx[f - 1], 42, 236, 34);
                UI.Label(stage.transform, f == 1 ? "Lv 1" : "Lv " + Db.EvolveLevel[f - 2], 2, Pal.Light, TextAnchor.MiddleCenter, true, true).BC(fx[f - 1], 12, 220, 32);
            }

            // ---- rank + stats (base x rank x star; the green number is what the next rank adds) ----
            UI.Label(body, "Rank " + hs.level + "<#8b96b8>/" + cap + "</>", 4, Color.white, TextAnchor.MiddleLeft, true, true).TL(8, 398, 330, 56);
            MetaUi.Stars(body, hs.star, 44f).PinTL(330, 404);
            MetaUi.Chip(body, "soul", hs.souls.ToString(), Pal.Cyan, 3, 48f).PinTL(800, 402);
            float lm = Db.LevelMult(hs.level), sm = Db.StarMult(hs.star), lm2 = Db.LevelMult(hs.level + 1);
            bool hasNext = hs.level < cap && hs.level < 100;
            var stat = UI.Panel(body, "panel_inset", false, "stats").TL(0, 464, W, 118);
            string[] names = { "ATK", "HP", "ARMOR" };
            float[] bases = { def.atk, def.hp, def.amr };
            for (int i = 0; i < 3; i++)
            {
                float cx = (i - 1) * (W / 3f);
                int v = Mathf.RoundToInt(bases[i] * lm * sm);
                int nv = Mathf.RoundToInt(bases[i] * lm2 * sm);
                string vs = v.ToString(), gs = hasNext && nv > v ? "+" + (nv - v) : "";
                UI.Label(stat.transform, names[i], 2, Pal.Light, TextAnchor.MiddleCenter, true, true).TC(cx, 14, 300, 32);
                string txt = gs.Length > 0 ? vs + " <#6fc457>" + gs + "</>" : vs;
                int sc = vs.Length + gs.Length + 1 > 9 ? 3 : 4;
                UI.Label(stat.transform, txt, sc, Color.white, TextAnchor.MiddleCenter, true, true).TC(cx, 46, 306, 60);
            }

            // ---- what the hero does from level 1 on ----
            var trait = UI.Panel(body, "panel_wood", false, "trait").TL(0, 592, W, 118);
            UI.Label(trait.transform, def.traitName + ": <#fff1cf>" + def.traitDesc + "</>", 3, Pal.Yellow, TextAnchor.MiddleLeft, true, true).Fill(30, 8, 30, 8);

            // ---- battle skills: one of two at each evolution ----
            for (int s = 0; s < 3; s++)
            {
                var col = UI.Panel(body, "panel_inset", false, "evo").TL(s * 318f, 722, 304, 204);
                UI.Label(col.transform, "Lv " + Db.EvolveLevel[s], 2, Pal.Yellow, TextAnchor.MiddleCenter, true, true).TC(0, 12, 280, 32);
                for (int c = 0; c < 2; c++)
                {
                    int id = s * 2 + c;
                    var b = UI.Btn(col.transform, id == selected ? "btn_yellow" : "btn_grey", null, () => { selected = id; Build(); });
                    b.TC(c == 0 ? -70 : 70, 50, 134, 138);
                    UI.Img(b.transform, Art.Skill(def.skills[s][c].id)).C(0, 3, 120, 120);
                }
            }
            var sel = def.skills[selected / 2][selected % 2];
            var info = UI.Panel(body, "panel_inset", false, "info").TL(0, 938, W, 190);
            UI.Label(info.transform, sel.name, 3, Pal.Yellow, TextAnchor.MiddleLeft, true, true).TL(28, 16, 560, 44);
            UI.Label(info.transform, sel.Kind, 2, sel.Active ? Pal.Cyan : Pal.Green, TextAnchor.MiddleRight, true, true).TR(28, 16, 300, 44);
            UI.Label(info.transform, sel.desc, 3, Pal.Cream, TextAnchor.UpperLeft, false, true).TL(28, 64, W - 56f, 116);
            float y = 1140f;
            if (Meta.InTeam(heroId)) UI.Label(body, "In your team", 3, Pal.Green, TextAnchor.MiddleCenter, true, true).TL(0, y, W, 84);
            else UI.Btn(body, "btn_blue", "ADD TO TEAM", () => TeamSwapPopup.Show(heroId), 4).TL(170, y, 600, 104);
            y += 100f;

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
            var evBtn = UI.Btn(body, evBlock == null ? "btn_yellow" : "btn_grey", "STAR UP", OnEvolve, 4);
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
            UI.Toast("Star gained! New rank cap: " + Db.LevelCap(hs.star));
        }
    }

    // =====================================================================================
    //  Who makes room for the new team member?
    // =====================================================================================
    public static class TeamSwapPopup
    {
        public static void Show(string inId)
        {
            var d = Db.Hero(inId);
            var p = new Popup("CHANGE TEAM", 1000, 620);
            UI.Label(p.body, "Who makes room for " + d.name + "?", 3, Pal.Cream, TextAnchor.MiddleCenter, true, true).TC(0, 10, 900, 60);
            for (int i = 0; i < Save.D.deck.Count; i++)
            {
                var o = Db.Hero(Save.D.deck[i]);
                var b = UI.Btn(p.body, HeroesPage.Frame(o), null, () =>
                {
                    p.Close();
                    Meta.SwapTeam(o.id, inId);
                    Sfx.Play("hero_spawn");
                    UI.Toast(d.name + " joins the team, " + o.name + " takes a rest");
                });
                b.TC((i - 2) * 186f, 90, 178, 230);
                UI.Img(b.transform, Art.Face(o.sprite)).C(0, 24, 144, 144);
                UI.Label(b.transform, o.name, 3, Color.white, TextAnchor.MiddleCenter, true, true).BottomBar(20, 40, 6, 6);
            }
        }
    }
}
