using System.Collections.Generic;
using UnityEngine;
using UnityEngine.UI;

namespace SB
{
    /// A popup that covers the whole screen. `box` is the design area: 1080 wide, at least 640 grid pixels tall, below the notch.
    public static class FullPopup
    {
        public static Popup Open(HomeScreen home, bool pop, out RectTransform box, out float gh)
        {
            var p = new Popup(null, 1080, 1920, false, "panel_dark", pop: pop);
            var im = p.panel.GetComponent<Image>();
            im.type = Image.Type.Simple; im.sprite = Art.WhiteUI; im.color = Pal.Ink;
            p.panel.Fill(); p.body.Fill();
            float full = Game.I.canvasRT.rect.height, top = home ? home.SafeTop : 0f, bottom = home ? home.SafeBottom : 0f, h = full - top - bottom;
            const float min = 1920f;
            box = UI.Rect(p.body, "box");
            box.TC(0, top, 1080, Mathf.Max(h, min));
            float s = Mathf.Min(1f, h / min);
            box.localScale = new Vector3(s, s, 1f);
            gh = Mathf.Max(h, min) / 3f;
            return p;
        }
    }

    // =====================================================================================
    //  Hero detail: the hero on a pedestal with its four forms, stats, trait, battle skills, rank up, star up
    // =====================================================================================
    public class HeroDetailPopup
    {
        const float BodyH = 311f;      // grid pixels under the stage

        readonly HomeScreen home;
        readonly Popup p;
        readonly float gh, bodyY;
        readonly RectTransform still;  // everything that is rebuilt on a change
        PxCanvas front;
        string heroId;
        int form = 1;
        int selected;                  // skill shown in the text panel: evolution * 2 + choice
        float upAt = -99f, starAt = -99f, formAt = -99f;

        public static void Show(HomeScreen home, string heroId)
        {
            if (Save.GetHero(heroId) == null) return;
            new HeroDetailPopup(home, heroId);
        }

        HeroDetailPopup(HomeScreen home, string heroId)
        {
            this.home = home; this.heroId = heroId;
            p = FullPopup.Open(home, true, out var box, out gh);
            bodyY = gh - BodyH;
            PxCanvas.Make(box, 0, 0, 360, bodyY, DrawStage);
            still = UI.Rect(box, "still"); still.Fill();
            front = PxCanvas.Make(box, 0, 0, 360, gh, DrawFront);
            p.root.gameObject.AddComponent<MetaListener>().onChanged = Build;
            if (home && home.tutStep == "lv_card") home.tutStep = "lv_btn";
            Build();
        }

        void Switch(string id) { heroId = id; form = 1; selected = 0; upAt = starAt = formAt = -99f; Build(); }

        void Build()
        {
            if (p == null || !p.root) return;
            var hs = Save.GetHero(heroId);
            if (hs == null) { p.Close(); return; }
            var def = Db.Hero(heroId);
            MetaUi.Clear(still);
            int cap = Db.LevelCap(hs.star);
            var d = Save.D;

            // ---- what upgrades cost, and the way out ----
            var top = UI.Panel(still, "panel_dark", true, "top").Px(0, 0, 360, 44);
            TopChip(top.transform, 0, "gold", UI.Num(d.gold)); TopChip(top.transform, 1, "token_upgrade", d.tokenUp.ToString());
            TopChip(top.transform, 2, MetaUi.MedalIcon(def.role), Meta.Medals(def.role).ToString());
            var x = UI.Btn(top.transform, "btn_red", null, p.Close).Px(313, 7, 40, 30);
            MetaArt.Small(x.transform, "close").C(0, 4, 42, 42);

            // ---- the stage: forms, neighbours, team ----
            for (int f = 1; f <= Db.MaxForm; f++)
            {
                int n = f;
                PxCanvas.Hot(still, 4, LadderY(f), 56, 56, () => { form = n; formAt = PxCanvas.Now; });
            }
            var own = new List<string>();
            foreach (var h in Db.Heroes) if (Save.GetHero(h.id) != null) own.Add(h.id);
            int ix = own.IndexOf(heroId);
            if (own.Count > 1)
            {
                UI.Btn(still, "btn_grey", "<", () => Switch(own[(ix + own.Count - 1) % own.Count]), 3).Px(66, bodyY - 150f, 24, 34);
                UI.Btn(still, "btn_grey", ">", () => Switch(own[(ix + 1) % own.Count]), 3).Px(332, bodyY - 150f, 24, 34);
            }
            bool inTeam = Meta.InTeam(heroId);
            var tb = UI.Btn(still, inTeam ? "btn_green" : "btn_blue", inTeam ? "IN TEAM" : "+ TEAM", () =>
            {
                if (Meta.InTeam(heroId)) { UI.Toast("Already on the reels"); return; }
                if (!home) return;
                p.Close(); TeamPage.Open(home, heroId);
            }, 3).Px(272, 48, 84, 28);
            tb.LabelOf().Fill(4, 12, 4, 4);

            // ---- name plate ----
            float y = bodyY;
            var plate = UI.Panel(still, "panel_wood", true, "plate").Px(2, y - 33f, 356, 34);
            UI.Icon(plate.transform, MetaUi.RoleIcon(def.role), 84).Px(7, 3, 28, 28);
            UI.Label(plate.transform, def.name + "  <#f4e5c0>" + def.forms[form - 1] + "</>", 4, Pal.Yellow, TextAnchor.MiddleLeft, true, true).Px(40, 2, 232, 29);
            for (int i = 0; i < 5; i++)
                MetaArt.Small(plate.transform, i < MetaArt.StarsInTier(hs.star) ? MetaArt.StarIcon(hs.star) : "star_silver", i < MetaArt.StarsInTier(hs.star) ? (Color?)null : Dim).Px(StarX(i) - 9f, 10, 14, 14);

            // ---- rank and power ----
            UI.Panel(still, "panel_dark", true, "body").Px(2, y, 356, BodyH + 3f);
            UI.Label(still, "Rank " + hs.level + "<#8b96b8>/" + cap + "</>", 4, Color.white, TextAnchor.MiddleLeft, true, true).Px(13, y + 8f, 108, 20);
            var fill = UI.Bar(still, Pal.Gold, out var bar); bar.Px(126, y + 12f, 112, 12); MetaUi.SetBar(fill, hs.level / (float)cap);
            UI.Label(still, "Power <#ffd76e>" + Db.HeroCp(hs.level, hs.star) + "</>", 3, Pal.Cream, TextAnchor.MiddleRight, true, true).Px(240, y + 8f, 107, 20);

            // ---- stats (base x rank x star; the green number is what the next rank adds) ----
            bool hasNext = hs.level < cap && hs.level < 100;
            float sm = Db.StarMult(hs.star), k0 = Db.LevelMult(Mathf.Max(1, hs.level - 1)) * sm, k1 = Db.LevelMult(hs.level) * sm, k2 = Db.LevelMult(hs.level + 1) * sm;
            string[] names = { "ATK", "HP", "ARMOR" };
            float[] bases = { def.atk, def.hp, def.amr };
            bool rising = PxCanvas.Now - upAt < 0.1f;
            for (int i = 0; i < 3; i++)
            {
                var cell = UI.Panel(still, "panel_inset", false, "stat").Px(10 + i * 114, y + 31f, 112, 30);
                UI.Label(cell.transform, names[i], 2, Pal.Light, TextAnchor.MiddleLeft, true, true).Px(8, 5, 34, 20);
                int from = Mathf.RoundToInt(bases[i] * k0), to = Mathf.RoundToInt(bases[i] * k1), add = Mathf.RoundToInt(bases[i] * k2) - to;
                string gain = hasNext && add > 0 ? " <#6fc457>+" + add + "</>" : "";
                var l = UI.Label(cell.transform, to + gain, 3, Color.white, TextAnchor.MiddleLeft, true, true).Px(42, 5, 66, 20);
                if (rising)
                    Tw.To(l, 0.5f, k => l.text = "<#6fc457>" + Mathf.RoundToInt(Mathf.Lerp(from, to, k)) + "</>" + gain, Tw.OutCubic, () => l.text = to + gain);
            }

            // ---- what the hero does from level 1 on ----
            var trait = UI.Panel(still, "panel_inset", false, "trait").Px(10, y + 63f, 340, 42);
            UI.Label(trait.transform, def.traitName + ": <#f4e5c0>" + def.traitDesc + "</>", 3, Pal.Cyan, TextAnchor.MiddleLeft, true, true).Px(9, 3, 323, 36);

            // ---- battle skills: one of two at each evolution ----
            for (int s = 0; s < 3; s++)
            {
                var cell = UI.Panel(still, "panel_inset", false, "evo").Px(10 + s * 114, y + 107f, 112, 54);
                UI.Label(cell.transform, "Lv\n" + Db.EvolveLevel[s], 3, Pal.Yellow, TextAnchor.MiddleCenter, true, true).Px(3, 7, 24, 40);
                for (int c = 0; c < 2; c++)
                {
                    int id = s * 2 + c;
                    var b = UI.Btn(cell.transform, id == selected ? "btn_yellow" : "btn_grey", null, () => { selected = id; Build(); }).Px(26 + c * 42, 4, 42, 46);
                    var ic = UI.Img(b.transform, Art.Skill(def.skills[s][c].id)).C(0, 3, 108, 108);
                    if (id != selected) ic.color = new Color(0.8f, 0.8f, 0.85f, 1f);
                }
            }
            var sel = def.skills[selected / 2][selected % 2];
            var info = UI.Panel(still, "panel_inset", false, "info").Px(10, y + 163f, 340, 70);
            UI.Label(info.transform, sel.name, 3, Pal.Yellow, TextAnchor.MiddleLeft, true, true).Px(9, 4, 220, 17);
            UI.Label(info.transform, sel.Kind, 2, sel.Active ? Pal.Cyan : Pal.Green, TextAnchor.MiddleRight, true, true).Px(232, 4, 99, 17);
            UI.Label(info.transform, sel.desc, 3, Pal.Cream, TextAnchor.UpperLeft, false, true).Px(9, 21, 323, 46);

            // ---- rank up ----
            string lvBlock = Meta.LevelUpBlock(hs);
            var lvBtn = BigButton(still, 8, y + 237f, lvBlock == null ? "btn_green" : "btn_grey", "RANK UP", OnLevelUp);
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
            else UI.Label(lvBtn.transform, lvBlock ?? "", 2, Pal.Cream, TextAnchor.MiddleCenter, true, true).Px(4, 32, 162, 24);

            // ---- star up ----
            string evBlock = Meta.EvolveBlock(hs);
            var evBtn = BigButton(still, 182, y + 237f, evBlock == null ? "btn_yellow" : "btn_grey", "STAR UP", OnEvolve);
            if (hs.star < Db.MaxStar)
            {
                int ns = Db.EvolveSoul(hs.star + 1), nm = Db.EvolveMedal(hs.star + 1), have = Meta.Medals(def.role);
                cost = new List<RectTransform>();
                if (ns > 0) cost.Add(MetaArt.Chip(evBtn.transform, "soul", hs.souls + "/" + ns, hs.souls >= ns ? Color.white : Pal.Pink));
                if (nm > 0) cost.Add(MetaArt.Chip(evBtn.transform, MetaUi.MedalIcon(def.role), have + "/" + nm, have >= nm ? Color.white : Pal.Pink));
                MetaUi.Row(cost, 14f, 0.5f, 0f, 0f, 52f);
            }
            else UI.Label(evBtn.transform, evBlock ?? "", 2, Pal.Cream, TextAnchor.MiddleCenter, true, true).Px(4, 32, 162, 24);

            // ---- guided first level up ----
            if (home && home.tutStep == "lv_btn")
            {
                if (lvBlock == null) Tutorial.Point(lvBtn.RT(), "Tap RANK UP to make your hero stronger!");
                else home.AbortGuide();
            }
        }

        static readonly Color Dim = new Color(0.36f, 0.41f, 0.55f, 0.9f);
        static float StarX(int i) => 288f + i * 14f;         // middle of a star of the name plate

        static void TopChip(Transform top, int i, string icon, string text)
        {
            var c = UI.Panel(top, "panel_inset", false, icon).Px(7 + i * 101, 7, 98, 30);
            MetaArt.Small(c.transform, icon).Px(8, 8, 14, 14);
            UI.Label(c.transform, text, 3, Color.white, TextAnchor.MiddleLeft, true, true).Px(27, 5, 66, 20);
        }

        static Button BigButton(Transform parent, float x, float y, string sprite, string text, System.Action onClick)
        {
            var b = UI.Btn(parent, sprite, null, onClick).Px(x, y, 170, 62);
            UI.Label(b.transform, text, 4, Color.white, TextAnchor.MiddleCenter, true, true).Px(4, 7, 162, 24);
            return b;
        }

        // ---------------- the stage ----------------
        float LadderY(int f) => 48f + Mathf.Floor(Mathf.Max(0f, bodyY - 33f - 48f - 236f) / 2f) + (f - 1) * 59f;
        const float X = 210f;
        float FeetY => bodyY - 68f;

        void DrawStage(PxCanvas c)
        {
            if (Save.GetHero(heroId) == null) return;
            var d = Db.Hero(heroId); var tint = MetaArt.Tint(d);
            float t = PxCanvas.Now, up = t - upAt, su = t - starAt, ff = t - formAt, y = FeetY, heat = Mathf.Max(1f - up / 0.8f, 1f - su / 1.6f, 0f);
            for (int i = 0; i < 5; i++) ramp[i] = MetaArt.Shade(tint, RampShade[i] + heat * 0.35f);
            c.Rays(X, y - 82f, ramp, 14, t * 0.02f, 250, 40, bodyY);
            for (int i = 0; i < 16; i++)
            {
                float q = (t * (0.10f + PxCanvas.Rnd(i) * 0.1f) + PxCanvas.Rnd(i + 9)) % 1f, s = i % 3 == 0 ? 2 : 1;
                c.Rect(66 + PxCanvas.Rnd(i + 3) * 284, y + 38 - q * 240, s, s, MetaArt.Shade(tint, 0.5f), Mathf.Sin(q * Mathf.PI) * 0.8f);
            }
            MetaScene.Pedestal(c, X, y - 2, tint, 78);
            // the four forms
            for (int f = 1; f <= Db.MaxForm; f++)
            {
                float ly = LadderY(f); bool on = f == form;
                if (f < Db.MaxForm) { c.Rect(30, ly + 54, 4, 7, Pal.Ink); c.Rect(31, ly + 54, 2, 7, Pal.Yellow); }
                c.Nine(on ? "card_legendary" : "panel_inset", 4, ly, 56, 55);
                c.Rect(10, ly + 6, 44, 43, tint, on ? 0.5f : 0.22f);
                c.Push(); c.ClipRect(10, ly + 6, 44, 43); c.Spr(PxCanvas.Of(Art.Face(d.Sprite(f))), 8, ly + 5); c.Pop();
                c.Rect(10, ly + 38, 44, 11, Pal.Ink, 0.72f);
                c.Text("Lv " + (f == 1 ? 1 : Db.EvolveLevel[f - 2]), 32, ly + 51, 12.5f, on ? Pal.Yellow : Pal.Cream, 1);
            }
            // the hero and what happens to it
            if (up < 2f) { c.Fx("level_up", X, y, up, 3f); c.Fx("buff_up", X, y + 4, up * 1.1f, 5f); }      // both rings lie on the pedestal, around the feet
            if (su < 4f) c.Fx("summon_circle_gold", X, y - 2, su * 1.6f);
            float pop = ff < 0.25f ? -Mathf.Round(Mathf.Sin(ff / 0.25f * Mathf.PI) * 8f) : 0f;
            MetaScene.Big(c, d, form, X, y + pop, t);
            if (ff < 0.12f) MetaScene.Big(c, d, form, X, y + pop, t, Color.white);
            if (up < 0.16f || (su > 0.9f && su < 1.1f)) MetaScene.Big(c, d, form, X, y, t, Color.white);
            if (ff < 0.8f) c.Fx("smoke_poof", X, y - 16, ff, 2f, 0.8f);
            if (su > 1f && su < 3f) c.Fx("merge_burst", X, y - 96, su - 1f, 2f);
        }
        static readonly float[] RampShade = { -0.86f, -0.74f, -0.6f, -0.46f, -0.3f };
        readonly Color[] ramp = new Color[5];

        /// Over the widgets: the big words, the star that flies to its place, the flash.
        void DrawFront(PxCanvas c)
        {
            float t = PxCanvas.Now, up = t - upAt, su = t - starAt, y = FeetY;
            if (up < 1.6f)
                c.Text("RANK UP!", X, y - 142 - Tw.OutCubic(PxCanvas.Seg(up, 0, 0.5f)) * 16, 27, Pal.Yellow, 1, PxCanvas.OutBack(PxCanvas.Seg(up, 0, 0.28f)), 1f - PxCanvas.Seg(up, 1.2f, 1.6f));
            if (su >= 3f) return;
            var hs = Save.GetHero(heroId); if (hs == null) return;
            float ex = StarX(Mathf.Max(0, MetaArt.StarsInTier(hs.star) - 1)), ey = bodyY - 16f;
            if (su > 1f) c.Text("STAR UP!", X, y - 156, 29, Pal.Yellow, 1, PxCanvas.OutBack(PxCanvas.Seg(su, 1f, 1.3f)), 1f - PxCanvas.Seg(su, 2.3f, 2.8f));
            if (su > 0.4f && su < 1f)
            {
                float q = Tw.InCubic(PxCanvas.Seg(su, 0.4f, 1f));
                c.Mid(PxCanvas.Of(Art.Icon("star_gold")), X + (ex - X) * q, y - 82 + (ey - y + 82) * q - Mathf.Sin(q * Mathf.PI) * 60, su < 0.7f ? 2f : 1f);
            }
            if (su > 1f) c.Fx("hit_spark", ex, ey, su - 1f);
            if (su > 0.95f && su < 1.12f) c.Rect(0, -60, 360, gh + 120, MetaScene.Flash, 0.55f);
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
