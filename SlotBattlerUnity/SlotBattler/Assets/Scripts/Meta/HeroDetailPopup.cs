using System.Collections.Generic;
using UnityEngine;
using UnityEngine.UI;

namespace SB
{
    /// A popup that covers the whole screen. `box` is the design area: 1080 wide, at least 640 grid pixels tall, below the notch.
    /// bar: canvas units kept free at the bottom for a SubBar, they are not part of the box. least: a shorter screen shrinks the box.
    public static class FullPopup
    {
        public static Popup Open(HomeScreen home, bool pop, out RectTransform box, out float gh, float bar = 0f, float least = 1920f)
        {
            var p = new Popup(null, 1080, 1920, false, "panel_dark", pop: pop);
            var im = p.panel.GetComponent<Image>();
            im.type = Image.Type.Simple; im.sprite = Art.WhiteUI; im.color = Pal.Ink;
            p.panel.Fill(); p.body.Fill();
            float full = Game.I.canvasRT.rect.height, top = home ? home.SafeTop : 0f, bottom = home ? home.SafeBottom : 0f, h = full - top - bottom - bar, min = least - bar;
            box = UI.Rect(p.body, "box");
            box.TC(0, top, 1080, Mathf.Max(h, min));
            float s = Mathf.Min(1f, h / min);
            box.localScale = new Vector3(s, s, 1f);
            gh = Mathf.Max(h, min) / 3f;
            return p;
        }
    }

    // =====================================================================================
    //  Hero detail, a sub menu of the hero list. The hero alone on a stage, below it three tabs with one job each: rank up, star up, and what
    //  the hero learns in a battle. Picked 2026-12-28, take A of ArtSource/toon/herodetail_lab.py. Back and Deploy are on the bottom bar.
    //  All numbers are canvas units from the top left of the box (1080 wide), only the stage is painted in grid pixels (3 units each).
    //  A taller phone gives most of its room to the stage.
    // =====================================================================================
    public class HeroDetailPopup
    {
        public const int TabRank = 0, TabStar = 1, TabSkills = 2;
        const float MinH = 1460f, TabsH = 118f, W = 1080f;
        static readonly Color PanelBg = Art.Hex("3a4387"), Deep = Art.Hex("232750"), Line = Art.Hex("3d4688"), Dim = Art.Hex("b9c1ea"), Outline = new Color32(27, 20, 32, 255), Rim = Art.Hex("5460ad"), Gain = Art.Hex("7be06a");

        readonly HomeScreen home;
        readonly Popup p;
        readonly RectTransform box, still, bar;               // still: everything that is rebuilt on a change
        readonly float boxH, panelH, over;                    // over: how far the stage goes on above the box, behind the notch
        PxCanvas front;
        string heroId;
        int tab, form, ownedForm;
        string pick;                                          // the skill that is explained, "" = the trait
        float upAt = -99f, starAt = -99f, formAt = -99f;      // starAt: when the hero is back from the show of a star up
        bool away;                                            // the hero is in that show
        readonly float[] was = new float[3];                  // the stats before the last upgrade
        int wasPower;
        readonly List<(Rect at, bool arrow)> rows = new List<(Rect, bool)>();      // the numbers that light up after an upgrade, in grid pixels

        static float PanelHigh(float boxH) => Mathf.Round(Mathf.Clamp(780f + (boxH - 1744f) * 0.25f, 740f, 920f));

        /// Where the power of the hero stands on this page (its middle), canvas units from the top of the screen; also asked for when the page is not open.
        public static float PowerY(HomeScreen home)
        {
            float top = home ? home.SafeTop : 0f, h = Game.I.canvasRT.rect.height - top - (home ? home.SafeBottom : 0f) - SubBar.H, high = Mathf.Max(h, MinH);
            return top + (high - PanelHigh(high) - PowerUp) * Mathf.Min(1f, h / MinH);
        }

        const float PowerUp = 96f;                            // the power stands so far above the tabs
        float TabY => boxH - panelH;                          // the tabs: the end of the stage
        float Top => TabY + TabsH;                            // the panel under the tabs
        // the stage, in grid pixels
        const float X = 180f;
        float FeetY => Mathf.Round((TabY - 246f) / 3f);
        float High => Mathf.Clamp(FeetY - 84f, 90f, 200f);    // room for the hero above the feet
        float Zoom => High / 122f;
        float Reach => Mathf.Min(94f * Zoom, 128f);           // and on each side: the arrows to the next hero stay free

        public static void Show(HomeScreen home, string heroId, int tab = TabRank)
        {
            if (Save.GetHero(heroId) == null) return;
            new HeroDetailPopup(home, heroId, tab);
        }

        HeroDetailPopup(HomeScreen home, string heroId, int tab)
        {
            this.home = home; this.heroId = heroId; this.tab = tab;
            p = FullPopup.Open(home, false, out box, out float gh, SubBar.H, MinH + SubBar.H);
            boxH = gh * 3f; panelH = PanelHigh(boxH);
            over = (home ? home.SafeTop : 0f) / 3f / box.localScale.y + 2f;
            PxCanvas.Make(box, 0, 0, 360, TabY / 3f, DrawStage);
            still = UI.Rect(box, "still"); still.Fill();
            front = PxCanvas.Make(box, 0, 0, 360, gh, DrawFront);
            bar = SubBar.Make(p.body, home ? home.SafeBottom : 0f);
            barItems = UI.Rect(bar, "items").Fill();
            p.root.gameObject.AddComponent<MetaListener>().onChanged = Build;
            if (home && home.tutStep == "lv_card") home.tutStep = "lv_btn";
            Build();
        }
        readonly RectTransform barItems;

        void Switch(string id) { heroId = id; ownedForm = 0; away = false; upAt = starAt = formAt = -99f; Build(); }

        void OpenTab(int i)
        {
            if (i == tab || away) return;
            tab = i; upAt = starAt = -99f;
            if (form != ownedForm) { form = ownedForm; formAt = PxCanvas.Now; }      // another look is only shown beside the skills
            pick = null;
            Build();
        }

        void Build()
        {
            if (p == null || !p.root || away) return;       // the old numbers stay until the star has landed
            var hs = Save.GetHero(heroId);
            if (hs == null) { p.Close(); return; }
            var def = Db.Hero(heroId);
            int current = Mathf.Clamp(1 + hs.star / 4, 1, Db.MaxForm);
            if (current != ownedForm) { form = ownedForm = current; pick = null; }
            if (pick == null) pick = FirstSkill(def, form);
            MetaUi.Clear(still); rows.Clear();

            Header(hs, def);
            UI.Solid(still, Outline, true, "tabs").TL(-60, TabY, W + 120, boxH - TabY + 4);      // wider than the box: on a very short phone the box is smaller than the screen
            UI.Solid(still, SubBar.Backing).TL(-60, TabY + 7, W + 120, TabsH - 7);
            UI.Solid(still, PanelBg, false, "page").TL(-60, Top, W + 120, boxH - Top + 4);

            string rankBlock = Meta.LevelUpBlock(hs), starBlock = Meta.EvolveBlock(hs);
            Button rankBtn = null;
            if (tab == TabRank) rankBtn = RankPage(hs, def, rankBlock);
            else if (tab == TabStar) StarPage(hs, def, starBlock);
            else SkillPage(def);
            // the open tab stands out above the others, so it comes last
            string[] names = { "Rank Up", "Star Up", "Skills" }, icons = { "token_upgrade", "star_gold", "energy" };
            for (int k = 1; k <= 3; k++) { int i = (tab + k) % 3; TabButton(i, names[i], icons[i], i == TabRank ? rankBlock == null : i == TabStar && starBlock == null); }
            BottomBar();

            // ---- guided first level up ----
            if (home && home.tutStep == "lv_btn")
            {
                if (rankBlock != null) home.AbortGuide();
                else if (rankBtn) Tutorial.Point(rankBtn.RT(), "Tap RANK UP to make your hero stronger!");
            }
        }

        // ---------------- on the stage: who it is, no plates ----------------
        const float StarX0 = 74f, StarStep = 58f, StarY = 248f;
        void Header(HeroSave hs, HeroDef def)
        {
            Text(still, def.name, 48, 92, 700, 92, Color.white, TextAnchor.MiddleLeft);
            HeroCard.Badge(still, def.role, 78, 176, 28);
            Text(still, MetaUi.RoleName(def.role), 120, 176, 400, 42, null, TextAnchor.MiddleLeft);
            int stars = MetaArt.StarsInTier(hs.star);
            for (int i = 0; i < 5; i++) Star(still, MetaArt.StarIcon(hs.star), StarX0 + i * StarStep, StarY, 60, i < stars);
            if (tab == TabSkills) Text(still, def.forms[form - 1], 48, 316, 420, 42, Pal.Yellow, TextAnchor.MiddleLeft);
            if (Meta.InTeam(heroId))
            {
                var l = Text(still, "In team", 632, 84, 400, 38, null, TextAnchor.MiddleRight);
                Icon(still, "check", 1032 - l.PreferredWidth() - 40, 84, 62);
            }

            // power, on the pill of the home screen
            float y = TabY - PowerUp; int power = Db.HeroCp(hs.level, hs.star), from = wasPower;
            var pill = HomeUI.Image(still, "pill"); pill.name = "power"; pill.TL(410, y - 36, 270, 72);
            HomeUI.Icon(still, "swords", 428 - W / 2f, y, 90);
            var pl = Text(still, power.ToString(), 476, y, 190, 52, Pal.Yellow);
            Lights(410, y - 36, 270, 72);
            if (Rising) Tw.To(pl, 0.5f, k => pl.text = Mathf.RoundToInt(Mathf.Lerp(from, power, k)).ToString(), Tw.OutCubic);

            // the arrows go through the team only, in the order of the team row; a reserve has none
            var team = Save.D.deck.FindAll(id => Save.GetHero(id) != null);
            int ix = team.IndexOf(heroId);
            if (ix < 0 || team.Count < 2) return;
            Arrow("prev", 0, true, () => Switch(team[(ix + team.Count - 1) % team.Count]));
            Arrow("next", W - 140, false, () => Switch(team[(ix + 1) % team.Count]));
        }

        void Arrow(string name, float x, bool left, System.Action click)
        {
            var b = HomeUI.Btn(still, "inset", click).TL(x, TabY - 520f, 140, 240);      // easier to hit than it looks
            b.name = name; b.image.color = Color.clear;
            HomeUI.Image(b.transform, "chevron").C(left ? -6 : 6, 0, 116, 116).transform.localScale = new Vector3(left ? -1 : 1, 1, 1);
        }

        void TabButton(int i, string title, string icon, bool up)
        {
            const float N = W / 3f;
            bool on = i == tab; int size = on ? 46 : 40; float z = on ? 78f : 66f;
            var b = HomeUI.Btn(still, "tab", () => OpenTab(i));
            b.name = "tab " + title;
            if (on) b.TL(i * N + 6, TabY - 22, N - 12, 136); else { b.TL(i * N, TabY, N, TabsH); b.image.color = Color.clear; }
            float w = on ? N - 12 : N, y = on ? 60f : 64f;
            var l = HomeUI.Label(b.transform, title, size, on ? Color.white : Dim);
            float tw = l.PreferredWidth(), x = (w - tw - z - 10f) / 2f;
            l.align = TextAnchor.MiddleLeft; l.TL(x + z + 10f, y - 36, tw + 8, 72);
            Icon(b.transform, icon, x + z / 2f, y, z);
            if (up) { var a = Icon(b.transform, "arrow_up", w - 34, on ? 8 : 14, 62); a.gameObject.AddComponent<MetaBobber>().amp = 8f; }
        }

        void BottomBar()
        {
            MetaUi.Clear(barItems);
            SubBar.Back(barItems, p.Close);
            if (!home || Meta.InTeam(heroId)) return;
            var b = HomeUI.Btn(barItems, "frame", () => { p.Close(); TeamPage.Open(home, heroId, true); }).TL(W - 332, 34, 300, 112);
            HomeUI.Label(b.transform, "Deploy", 48, Color.white).Fill(16, 10, 16, 0);
        }

        // ---------------- tab 1: rank up ----------------
        Button RankPage(HeroSave hs, HeroDef def, string block)
        {
            var y = Spread(60, 156, 72, 150);
            int cap = Db.LevelCap(hs.star); bool more = hs.level < cap && hs.level < 100;
            var rank = Text(still, "Rank " + hs.level, 60, y[0] + 30, 400, 54, Pal.Yellow, TextAnchor.MiddleLeft);
            float x = 60f + rank.PreferredWidth() + 30f, w = 1020f - x;
            Progress(still, "rank_bar", x, y[0] + 30, w, 48, hs.level / (float)cap, Pal.Gold);
            Text(still, "Max " + cap, x, y[0] + 30, w - 26, 34, Color.white, TextAnchor.MiddleRight);
            Lights(48, y[0] - 6, 984, 72);
            if (Rising)
            {
                rank.RT().pivot = new Vector2(0f, 0.5f); rank.RT().anchoredPosition -= new Vector2(0f, rank.RT().sizeDelta.y / 2f);
                Tw.To(rank, 0.32f, k => rank.transform.localScale = Vector3.one * (1f + 0.16f * Mathf.Sin(k * Mathf.PI)));
            }
            float sm = Db.StarMult(hs.star);
            Stats(y[1], def, Db.LevelMult(hs.level) * sm, more ? Db.LevelMult(hs.level + 1) * sm : 0f);
            if (more)
            {
                var d = Save.D; var cost = new List<RectTransform>();
                int g = Db.LevelGold(hs.level), t = Db.LevelToken(hs.level);
                cost.Add(Cost(still, "gold", UI.Num(d.gold), UI.Num(g), d.gold >= g));
                cost.Add(Cost(still, "token_upgrade", UI.Num(d.tokenUp), t.ToString(), d.tokenUp >= t));
                if (Db.NeedsBreakthrough(hs.level)) { int b = Db.BreakthroughCost(hs.level); cost.Add(Cost(still, "token_break", UI.Num(d.tokenBreak), b.ToString(), d.tokenBreak >= b)); }
                MetaUi.Row(cost, 34f, 0f, 1f, W / 2f, -(y[2] + 36f));
            }
            else Text(still, block ?? "", 40, y[2] + 36, 1000, 40, Dim);
            return Big("RANK UP", block == null ? "fightGreen" : "fightGrey", y[3], OnLevelUp);
        }

        // ---------------- tab 2: star up ----------------
        float starBtnY;
        void StarPage(HeroSave hs, HeroDef def, string block)
        {
            var y = Spread(96, 156, 72, 150);
            bool more = hs.star < Db.MaxStar; int have = MetaArt.StarsInTier(hs.star); float m = y[0] + 48f;
            if (more && have >= 5)
            {   // the row is full: the next star starts a better one
                for (int i = 0; i < 5; i++) Star(still, MetaArt.StarIcon(hs.star), 540 + (i - 3.3f) * 96, m, 100, true);
                HomeUI.Image(still, "arrow").TL(540 + 1.75f * 96 - 14, m - 32, 64, 64);
                NextStar(540 + 3.1f * 96, m, MetaArt.StarIcon(hs.star + 1), true);
            }
            else
                for (int i = 0; i < 5; i++)
                {
                    float x = 540 + (i - 2) * 112;
                    if (more && i == have) NextStar(x, m, MetaArt.StarIcon(hs.star + 1), false); else Star(still, MetaArt.StarIcon(hs.star), x, m, 116, i < have);
                }
            float lm = Db.LevelMult(hs.level);
            Stats(y[1], def, lm * Db.StarMult(hs.star), more ? lm * Db.StarMult(hs.star + 1) : 0f);
            if (more)
            {
                int ns = Db.EvolveSoul(hs.star + 1), nm = Db.EvolveMedal(hs.star + 1), medals = Meta.Medals(def.role);
                float mid = y[2] + 36f, x = 260f, w = 560f;
                if (nm > 0)
                {   // the high stars also take Medals
                    var c = Cost(still, MetaUi.MedalIcon(def.role), UI.Num(medals), nm.ToString(), medals >= nm);
                    float all = 480f + 30f + c.sizeDelta.x; w = 480f; x = 540f - all / 2f + 20f;
                    MetaUi.Row(new List<RectTransform> { c }, 0f, 0f, 1f, x + w + 30f + c.sizeDelta.x / 2f, -mid);
                }
                var root = Progress(still, "shard_bar", x, mid, w, 60, hs.souls / (float)ns, hs.souls >= ns ? Art.Hex("5ccb3f") : Pal.Blue);
                HomeUI.Label(root, hs.souls + "/" + ns, 42, Color.white).Fill(40, 0, 10, 0);
                MetaArt.ShardIcon(still, def, 112f).TL(x - 52, mid - 56, 112, 112);
            }
            else Text(still, block ?? "", 40, y[2] + 36, 1000, 40, Dim);
            starBtnY = y[3] + 75f;
            Big("STAR UP", block == null ? "fight" : "fightGrey", y[3], OnEvolve);
        }

        void NextStar(float x, float y, string icon, bool lit)
        {
            var s = Star(still, icon, x, y, 112, lit);
            if (!lit) Icon(still, "plus", x, y + 3, 50);
            UI.CenterPivot(s.transform);
            Tw.To(s, 600f, k => s.transform.localScale = Vector3.one * (1f + 0.05f * Mathf.Sin(k * 600f * 4f)));      // breathes until the page is rebuilt
        }

        // ---------------- tab 3: every look and what it brings in a battle ----------------
        void SkillPage(HeroDef def)
        {
            var y = Spread(292, 34, 214);
            float[] xs = { 100f, 328f, 621f, 915f };
            HomeUI.Round(still, Deep, 6, "way").TL(100, y[0] + 58, 815, 12);
            for (int i = 0; i < Db.MaxForm; i++)
            {
                int f = i + 1; bool on = f == form; float x = xs[i];
                var b = Tile(x, y[0] + 62, 124, on, () => Choose(FirstSkill(def, f), f)); b.name = "form " + f;
                var room = HomeUI.Round(b.transform, MetaArt.Shade(MetaArt.Tint(def), -0.3f), 22, "room").C(0, 0, 96, 96);
                room.gameObject.AddComponent<Mask>();
                UI.Img(room.transform, Art.Face(def.Sprite(f))).C(0, -2, 100, 100);
                Text(still, "Lv " + (i == 0 ? 1 : Db.EvolveLevel[i - 1]), x - 90, y[0] + 134, 180, 34, on ? Pal.Yellow : Color.white);
                if (i == 0) Skill(x, y[0] + 232, "", MetaUi.RoleIcon(def.role), f);
                else for (int n = 0; n < 2; n++) Skill(x + (n == 0 ? -65 : 65), y[0] + 232, def.skills[i - 1][n].id, null, f);
            }
            Text(still, "In battle you pick 1 of 2 at every new look", 40, y[1] + 17, 1000, 32, Dim);

            string name = def.traitName, kind = "TRAIT", desc = def.traitDesc; Color kc = Gain;
            foreach (var pair in def.skills) foreach (var s in pair) if (s.id == pick) { name = s.name; kind = s.Kind; desc = s.desc; kc = s.Active ? Pal.Cyan : Gain; }
            var card = HomeUI.Round(still, Deep, 30, "about"); card.TL(40, y[2], 1000, 214);
            Text(card.transform, name, 34, 42, 600, 44, Pal.Yellow, TextAnchor.MiddleLeft);
            Text(card.transform, kind, 566, 42, 400, 30, kc, TextAnchor.MiddleRight);
            var l = HomeUI.Label(card.transform, desc, 35, null, TextAnchor.UpperLeft); l.wrap = true; l.TL(34, 70, 936, 138);
        }

        static string FirstSkill(HeroDef def, int form) => form <= 1 ? "" : def.skills[form - 2][0].id;

        void Skill(float x, float y, string id, string icon, int f)
        {
            var b = Tile(x, y, 120, id == pick, () => Choose(id, f)); b.name = "skill " + id;
            if (icon != null) { HomeUI.Round(b.transform, Art.Hex("7a4bd8"), 21).C(0, 0, 94, 94); UI.Icon(b.transform, icon, 80).C(0, 0, 80, 80); }
            else UI.Img(b.transform, Art.Skill(id)).C(0, 0, 94, 94);
        }

        void Choose(string id, int f)
        {
            pick = id;
            if (f != form) { form = f; formAt = PxCanvas.Now; }
            Build();
        }

        Button Tile(float x, float y, float size, bool on, System.Action click)
        {
            var b = HomeUI.Btn(still, "blob", click); b.TL(x - size / 2f, y - size / 2f, size, size);
            b.image.color = Outline; b.image.pixelsPerUnitMultiplier = 52f / 33f;
            HomeUI.Round(b.transform, on ? Pal.Yellow : Rim, 27, "rim").C(0, 0, size - 13, size - 13);
            return b;
        }

        // ---------------- pieces ----------------
        bool Rising => PxCanvas.Now - Mathf.Max(upAt, starAt) < 0.1f;

        /// Rows for blocks of these heights, with equal gaps between them.
        float[] Spread(params float[] heights)
        {
            float sum = 0f; foreach (float h in heights) sum += h;
            float gap = (boxH - Top - sum) / (heights.Length + 1), y = Top + gap; var r = new float[heights.Length];
            for (int i = 0; i < r.Length; i++) { r[i] = Mathf.Round(y); y += heights[i] + gap; }
            return r;
        }

        /// y: the middle of the capitals.
        static PixelLabel Text(Transform parent, string s, float x, float y, float w, int size, Color? color = null, TextAnchor align = TextAnchor.MiddleCenter)
        {
            var l = HomeUI.Label(parent, s, size, color, align); l.TL(x, y - size, w, size * 2);
            return l;
        }

        static Image Icon(Transform parent, string icon, float x, float y, float size) => UI.Icon(parent, icon, size).TL(x - size / 2f, y - size / 2f, size, size);

        static Image Star(Transform parent, string icon, float x, float y, float size, bool lit)
        {
            var s = Icon(parent, lit ? icon : "star_silver", x, y, size);
            if (!lit) s.color = new Color(0.36f, 0.41f, 0.55f, 0.9f);
            return s;
        }

        static RectTransform Progress(Transform parent, string name, float x, float y, float w, float h, float k, Color color)
        {
            var root = HomeUI.Round(parent, Outline, h / 2f, name); root.TL(x, y - h / 2f, w, h);
            float fw = (w - 14f) * Mathf.Clamp01(k), fh = h - 14f;
            if (k > 0f)
            {
                fw = Mathf.Max(fw, fh);
                HomeUI.Round(root.transform, color, fh / 2f, "fill").TL(7, 7, fw, fh);
                if (fw > 60f) HomeUI.Round(root.transform, new Color(1f, 1f, 1f, 0.35f), 4, "shine").TL(24, 13, fw - 34, 8);
            }
            return root.RT();
        }

        /// What is there and what it costs, 86/7. Sized for MetaUi.Row.
        static RectTransform Cost(Transform parent, string icon, string have, string need, bool enough)
        {
            var root = HomeUI.Round(parent, Deep, 31, "cost " + icon);
            var l = HomeUI.Label(root.transform, enough ? have + "<#b9c1ea>/" + need + "</>" : have + "/" + need, 42, enough ? Color.white : Pal.Pink, TextAnchor.MiddleLeft);
            float w = l.PreferredWidth();
            l.LC(66, 0, w + 6, 60);
            UI.Icon(root.transform, icon, 76).LC(-20, 0, 76, 76);
            root.RT().sizeDelta = new Vector2(w + 90f, 62f);
            return root.RT();
        }

        /// The three stats; next: the multiplier after the upgrade of this tab, 0 = there is none.
        void Stats(float y, HeroDef def, float now, float next)
        {
            const float H = 156f, N = 1000f / 3f;
            HomeUI.Round(still, Deep, 30, "stats").TL(40, y, 1000, H);
            string[] names = { "ATK", "HP", "ARMOR" }, icons = { "role_attacker", "heart", "role_tanker" };
            float[] bases = { def.atk, def.hp, def.amr };
            for (int i = 0; i < 3; i++)
            {
                float x = 40f + i * N;
                var cell = UI.Rect(still, "stat " + names[i]); cell.TL(x, y, N, H);
                if (Rising) UpgradeFx.Lit(cell);
                if (i > 0) HomeUI.Round(cell, Line, 2, "line").TL(-2, 26, 4, H - 52);
                Icon(cell, icons[i], 72, 62, 82);
                Text(cell, names[i], 0, 124, 144, 25, Dim);
                int from = Mathf.RoundToInt(was[i]), to = Mathf.RoundToInt(bases[i] * now), add = Mathf.RoundToInt(bases[i] * next) - to; bool grows = add > 0;
                var value = Text(cell, to.ToString(), 150, grows || Rising ? 52 : 78, N - 156, 54, Color.white, TextAnchor.MiddleLeft);
                var gain = Text(cell, grows ? "+" + add : "", 150, 110, N - 156, 40, Gain, TextAnchor.MiddleLeft);
                Lights(x + 6, y + 6, N - 12, H - 12, true);
                if (!Rising) continue;
                // first what this upgrade gave, in yellow, then what the next one will give
                gain.Set("+" + (to - from), Pal.Yellow);
                Tw.Punch(cell, 0.06f, 0.24f);
                Tw.To(value, 0.4f, k => value.text = Mathf.RoundToInt(Mathf.Lerp(from, to, k)).ToString(), Tw.OutCubic,
                    () => Tw.To(gain, 0.9f, k => { }, null, () => gain.Set(grows ? "+" + add : "", Gain)));
            }
        }

        void Lights(float x, float y, float w, float h, bool arrow = false) => rows.Add((new Rect(x / 3f, y / 3f, w / 3f, h / 3f), arrow));

        Button Big(string text, string plate, float y, System.Action click)
        {
            var b = HomeUI.Btn(still, plate, click).TL(310, y, 460, 150);
            HomeUI.Label(b.transform, text, 62, Color.white).Fill(16, 16, 16, 2);
            return b;
        }

        // ---------------- the stage ----------------
        void DrawStage(PxCanvas c)
        {
            if (Save.GetHero(heroId) == null) return;
            var d = Db.Hero(heroId); var tint = MetaArt.Tint(d);
            float t = PxCanvas.Now, up = t - upAt, su = t - starAt, ff = t - formAt, y = FeetY, end = TabY / 3f, z = Zoom;
            Color low = MetaArt.Shade(tint, -0.36f), night = MetaArt.Shade(tint, -0.72f), light = MetaArt.Shade(tint, 0.3f);
            const float L = -20f, R = 380f;
            c.Rect(L, -over, R - L, end + over, low);
            Vector2 a0 = new Vector2(L, -over), b0 = new Vector2(R, -over), a1 = new Vector2(L, end), b1 = new Vector2(R, end);
            c.Tri(a0, b0, b1, night, 1f, 1f, 0f); c.Tri(a0, b1, a1, night, 1f, 0f, 0f);
            c.Halo(X, y - 62f, light, 0f, 0.62f, 175f, 0f);
            c.Push(); c.ClipRect(L, y - 40f, R - L, end - y + 40f);
            c.Ell(X, y + 172f, 520f, 200f, MetaArt.Shade(tint, -0.58f), 0.6f);                                                           // the floor
            c.Pop();
            float ped = Mathf.Min(z, 1.3f);                              // the pedestal is never so big that it reaches the power
            MetaScene.Spotlight(c, X, y - 2f * ped, 66f * ped, ped, -over, light);
            for (int i = 0; i < 14; i++)
            {
                float q = (t * (0.07f + PxCanvas.Rnd(i) * 0.07f) + PxCanvas.Rnd(i + 9)) % 1f, s = i % 3 == 0 ? 1.8f : 1.1f;
                c.Ell(60f + PxCanvas.Rnd(i + 3) * 240f, y + 20f - q * 250f, s, s, MetaArt.Shade(tint, 0.6f), Mathf.Sin(q * Mathf.PI) * 0.6f);
            }
            // pedestal, hero and effects grow together around the feet
            c.Push();
            c.Push(); c.Translate(X, y); c.Scale(ped); MetaScene.Pedestal(c, 0f, -2f, tint, 66); MetaScene.PedestalLight(c, 0f, -2f, light, 66); c.Pop();
            c.Translate(X, y); c.Scale(z); c.Translate(-X, -y);
            float pop = ff < 0.25f ? -Mathf.Round(Mathf.Sin(ff / 0.25f * Mathf.PI) * 8f) : 0f;
            const float On = 3f;         // from FeetY to the middle of the pedestal's top
            bool gold = su < up; float age = Mathf.Min(up, su), reach = Reach / z;
            c.fps = age < UpgradeFx.RankTime ? 60f : 30f;
            if (!away)
            {
                float lift = 0f, sx = 1f, sy = 1f;
                UpgradeFx.Hop(gold ? age + 0.35f : age, 22f, 0.74f, out lift, out sx, out sy);       // back from the show: only the landing
                UpgradeFx.Back(c, age, X, y + On, y - (y + over) / z, gold);
                MetaScene.FootShadow(c, X, y + On);
                MetaScene.Big(c, d, form, X, y + On + pop - lift, t, reach: reach, height: 122, sx: sx, sy: sy);
                float flash = gold ? 0f : 0.95f * (1f - PxCanvas.Seg(age, 0.05f, 0.26f));
                if (flash > 0f) MetaScene.Big(c, d, form, X, y + On + pop - lift, t, Color.white, a: flash, reach: reach, height: 122, sx: sx, sy: sy);
                else if (ff < 0.12f) MetaScene.Big(c, d, form, X, y + On + pop, t, Color.white, reach: reach, height: 122);
                UpgradeFx.Front(c, age, X, y + On, gold);
            }
            if (ff < 0.8f) c.Fx("smoke_poof", X, y - 16, ff, 2f, 0.8f);
            c.Pop();
        }

        void DrawFront(PxCanvas c)
        {
            float up = PxCanvas.Now - upAt, su = PxCanvas.Now - starAt, age = Mathf.Min(up, su);
            c.fps = age < UpgradeFx.RankTime ? 60f : 30f;
            if (away || age > UpgradeFx.RankTime) return;
            for (int i = 0; i < rows.Count; i++) UpgradeFx.Row(c, age - 0.04f - i * 0.05f, rows[i].at, rows[i].arrow);
            if (up < su) return;
            var hs = Save.GetHero(heroId); if (hs == null) return;
            UpgradeFx.Sparks(c, su, (StarX0 + StarStep * Mathf.Max(0, MetaArt.StarsInTier(hs.star) - 1)) / 3f, StarY / 3f, 8, 26f, 0.7f, true);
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
            int team = Meta.TeamCp();
            Meta.LevelUp(hs);                        // Meta.Changed rebuilds the widgets
            PowerBubble.Show(home, team, Meta.TeamCp());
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
            int team = Meta.TeamCp();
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
            show.heroFrom = OnScreen(X, FeetY + 3f); show.shardFrom = OnScreen(X, starBtnY / 3f);
            show.heroHigh = High; show.heroWide = Reach;
            show.done = () => { away = false; if (!p.root) return; starAt = PxCanvas.Now; Build(); PowerBubble.Show(home, team, Meta.TeamCp()); };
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
