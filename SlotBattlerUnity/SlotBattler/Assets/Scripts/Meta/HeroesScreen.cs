using System;
using System.Collections.Generic;
using UnityEngine;
using UnityEngine.UI;

namespace SB
{
    // =====================================================================================
    //  Heroes page: the active reels above a filterable collection.
    //  "Change Team" is a second view of the same tab (TeamPage).
    //  Positions are grid pixels (360 wide, 1 = 3 canvas units) unless a name says otherwise.
    // =====================================================================================
    public static class HeroesPage
    {
        const float MinH = 523f;               // page height of a 9:16 phone
        const float CardW = 85f, StepX = 87f;
        static Role? filter;
        /// The cards show the close-ups of Art/Portraits. False: the old faces (Units/<form>_face), one per form.
        static readonly bool CardPictures = true;

        public static string Frame(HeroDef d) => d.role == Role.Tanker ? "card_rare" : d.role == Role.Support ? "card_epic" : "card_legendary";

        public static bool Upgradable(HeroSave s) => s != null && (Meta.LevelUpBlock(s) == null || Meta.EvolveBlock(s) == null);

        /// Places a widget by grid pixels from the parent's top left corner.
        public static T Px<T>(this T c, float x, float y, float w, float h) where T : Component => c.TL(x * 3f, y * 3f, w * 3f, h * 3f);

        public static void Build(HomeScreen home, RectTransform page, float w, float h)
        {
            var box = MetaUi.FitBox(page, h, MinH * 3f, 2600f);
            float gh = box.sizeDelta.y / 3f;
            if (home.pageFresh) filter = null;
            if (!string.IsNullOrEmpty(home.tutStep)) { TeamPage.IsOpen = false; filter = null; }
            if (TeamPage.IsOpen) { TeamPage.Build(home, box, gh); return; }

            var head = UI.Panel(box, "panel_wood", false, "team").Px(2, 1, 356, 42);
            UI.Label(head.transform, "YOUR TEAM", 3, Pal.Yellow, TextAnchor.MiddleLeft, true, true).Px(10, 6, 93, 28);
            UI.Icon(head.transform, "swords", 84).Px(112, 7, 28, 28);
            UI.Label(head.transform, Meta.TeamCp().ToString(), 4, Pal.Cream, TextAnchor.MiddleLeft, true, true).Px(145, 6, 80, 28);
            var change = UI.Btn(head.transform, "btn_blue", "CHANGE TEAM", () => TeamPage.Open(home, null), 3).Px(229, 5, 120, 32);
            change.LabelOf().Fill(4, 12, 4, 4);

            float reelH = 104 + Mathf.Clamp(Mathf.Floor((gh - MinH) / 3), 0, 30);
            for (int i = 0; i < Save.D.deck.Count; i++)
            {
                var id = Save.D.deck[i];
                var d = Db.Hero(id);
                var s = Save.GetHero(id);
                var reel = UI.Btn(box, Frame(d), null, () => HeroDetailPopup.Show(home, id)).Px(6 + i * 70, 45, 68, reelH);
                reel.name = "teamReel";
                var t = reel.transform;
                var tint = MetaArt.Tint(d);
                Ground(t, tint, 5, 5, 58, reelH - 42);
                var hero = MetaUi.Portrait(t, d.Sprite(1 + (s?.star ?? 0) / 4), 174, true);
                float size = hero.RT().sizeDelta.x;
                hero.C(0, 48, size, size);
                SlotBadge(t, i, 2);
                NameRow(t, d.name, 3, 3, reelH - 36, 62, 16, Upgradable(s), 2f);
                UI.Label(t, "Rank " + (s?.level ?? 1), 3, Pal.Yellow, TextAnchor.MiddleCenter, true, true).Px(3, reelH - 21, 62, 15);
                if (!home.tutHeroCard && s != null && Meta.LevelUpBlock(s) == null) home.tutHeroCard = reel.RT();   // the guided first upgrade points at it
            }

            float listY = 45 + reelH + 3;
            var list = UI.Panel(box, "panel_dark", true, "list").Px(2, listY, 356, gh - listY + 3f);
            Tabs(home, list.transform);
            int owned = 0, total = 0;
            foreach (var d in Db.Heroes)
            {
                if (Meta.InTeam(d.id) || (filter.HasValue && d.role != filter.Value)) continue;
                total++;
                if (Save.GetHero(d.id) != null) owned++;
            }
            string title = filter.HasValue ? MetaUi.RoleName(filter.Value) : "Reserves";
            UI.Label(list.transform, title + "  <#ffd76e>" + owned + "/" + total + "</>", 3, Pal.Cream, TextAnchor.MiddleRight, true, true).Px(177, 7, 166, 28);
            Grid(home, box, listY + 39f, gh, false);
        }

        static void SlotBadge(Transform parent, int slot, float x)
        {
            var badge = UI.Panel(parent, "btn_green", false, "slot").Px(x, 3, 19, 19);
            UI.Label(badge.transform, (slot + 1).ToString(), 3, Color.white, TextAnchor.MiddleCenter, true, true).Fill(0, 4, 0, 0);
        }

        /// The name in the middle of a strip. When the hero can rank up or star up, a hopping arrow stands at the right end of the strip,
        /// never on the picture; a long name moves left to keep clear of it.
        static void NameRow(Transform t, string name, int scale, float x, float y, float w, float h, bool up, float inset = 0f)
        {
            var l = UI.Label(t, name, scale, Color.white, TextAnchor.MiddleCenter, true, true);
            if (!up) { l.Px(x, y, w, h); return; }
            const float A = 14f, Gap = 1f;
            float ax = x + w - A - inset;   // the inset keeps the arrow off the frame of a narrow card
            float nw = Mathf.Min(l.PreferredWidth() / 3f, ax - Gap - x), x0 = Mathf.Min(x + (w - nw) / 2f, ax - Gap - nw);
            l.Px(x0 - 3f, y, nw + 6f, h);
            UpArrow(t, ax, y + (h - A) / 2f + 1f);
        }

        /// The hopping arrow of a hero that can rank up or star up.
        static void UpArrow(Transform parent, float x, float y)
        {
            var a = MetaArt.Small(parent, "arrow_up"); a.Px(x, y, 14, 14);
            a.gameObject.AddComponent<MetaBobber>().amp = 6f;
        }

        // ---------------- pieces shared with Change Team ----------------
        /// All + one tab per role.
        public static void Tabs(HomeScreen home, Transform list)
        {
            float x = 7f;
            for (int i = 0; i < 4; i++)
            {
                Role? r = i == 0 ? (Role?)null : (Role)(i - 1);
                float w = i == 0 ? 46f : 36f;
                var b = UI.Btn(list, filter == r ? "btn_yellow" : "btn_grey", i == 0 ? "All" : null, () =>
                {
                    filter = r;
                    if (home.pageScroll) home.pageScroll.content.anchoredPosition = Vector2.zero;
                    home.Refresh();
                }, 3).Px(x, 7, w, 28);
                if (r.HasValue) MetaArt.Small(b.transform, MetaUi.RoleIcon(r.Value)).C(0, 4, 42, 42);
                x += w + 4f;
            }
        }

        /// The cards of the heroes outside the team (the team stands on the reels above), heroes still to come last.
        public static void Grid(HomeScreen home, RectTransform box, float y, float gh, bool pick)
        {
            var list = new List<HeroDef>();
            foreach (var d in Db.Heroes) if (Save.GetHero(d.id) != null && !Meta.InTeam(d.id)) list.Add(d);
            foreach (var d in Db.Heroes) if (Save.GetHero(d.id) == null) list.Add(d);
            if (filter.HasValue) list.RemoveAll(d => d.role != filter.Value);

            float avail = gh - y - 3f, ch = Mathf.Clamp(Mathf.Floor(avail / 3f) - 1f, 82f, 118f);
            var content = UI.Scroll(box, out var sr);
            sr.Px(4, y, 352, avail);
            home.pageScroll = sr;
            for (int i = 0; i < list.Count; i++)
            {
                var d = list[i]; var s = Save.GetHero(d.id);
                Card(content, home, d, s, CardW, ch, pick).Px(3f + i % 4 * StepX, i / 4 * (ch + 1f), CardW, ch);
            }
            if (list.Count == 0) UI.Label(content, "All of them are in your team", 3, Pal.Grey, TextAnchor.MiddleCenter, true, true).Px(0, 0, 352, ch);
            UI.SetContentHeight(content, (Mathf.Max(1, (list.Count + 3) / 4) * (ch + 1f) - 1f) * 3f + (pick ? 0f : HomeScreen.TabOver));      // Change Team has the sub bar, no tab stands out there
        }

        static Button Card(Transform parent, HomeScreen home, HeroDef d, HeroSave s, float w, float ch, bool pick)
        {
            var b = UI.Btn(parent, s != null ? Frame(d) : "panel_dark", null, () =>
            {
                if (s == null) UI.Toast(d.name + " joins after Camp " + d.unlock);
                else if (pick) TeamPage.Pick(home, d.id);
                else HeroDetailPopup.Show(home, d.id);
            });
            var t = b.transform;
            float bw = w - 12f, bh = ch - 43f;
            var tint = MetaArt.Tint(d);
            var ground = Ground(t, s != null ? tint : Pal.Steel, 6, 6, bw, bh, false);
            var picture = CardPictures ? Art.HeroCard(d) : null;
            Image bust;
            if (picture)
            {
                // As wide as the window, 76 high. Low windows (Change Team) cut off the top and a little of the bottom: the eyes stay in.
                float py = bh - 76f + Mathf.Max(0f, (64f - bh) * 0.5f);
                if (s != null) UI.Img(ground, Art.HeroCardLight).Px(0, py, bw, 76f);
                bust = UI.Img(ground, picture).Px(0, py, bw, 76f);
            }
            else
            {
                float faceSize = Mathf.Min(bw, bh);
                bust = UI.Img(ground, Art.Face(d.Sprite(1 + (s?.star ?? 0) / 4)))
                    .Px((bw - faceSize) / 2, bh - faceSize, faceSize, faceSize);
            }
            float ny = 6f + bh;
            if (s == null)
            {
                bust.color = new Color(0.13f, 0.14f, 0.3f, 1f);
                UI.Icon(t, "lock", 84).Px((w - 28f) / 2f, 6 + (bh - 28f) / 2f, 28, 28);
                UI.Label(t, d.name, 3, Pal.Grey, TextAnchor.MiddleCenter, true, true).Px(4, ny + 2f, w - 8f, 16);
                UI.Label(t, "Clear Camp " + d.unlock, 2, Pal.Yellow, TextAnchor.MiddleCenter, true, true).Px(4, ny + 17f, w - 8f, 13);
                return b;
            }
            NameRow(t, d.name, 4, 4, ny + 1f, w - 8f, 18, !pick && Upgradable(s));
            UI.Label(t, "Rank " + s.level, 3, Pal.Yellow, TextAnchor.MiddleLeft, true, true).Px(8, ny + 18f, 48, 14);
            var star = MetaArt.Small(t, MetaArt.StarIcon(s.star), s.star > 0 ? (Color?)null : Pal.Steel); star.Px(w - 32f, ny + 18f, 14, 14);
            UI.Label(t, MetaArt.StarsInTier(s.star).ToString(), 3, s.star > 0 ? Color.white : Pal.Grey, TextAnchor.MiddleRight, true, true).Px(w - 19f, ny + 18f, 11, 14);
            var chip = UI.Panel(t, "tooltip", false, "role").Px(3, 3, 19, 19);
            MetaArt.Small(chip.transform, MetaUi.RoleIcon(d.role)).C(0, 0, 42, 42);

            if (pick && d.id == TeamPage.InId) Edge(t, w, ch, Color.white);
            return b;
        }

        /// The coloured ground behind a hero. A hero drawn whole stands on a darker floor with a shadow under the feet; a head and shoulders has neither.
        static Transform Ground(Transform t, Color tint, float x, float y, float w, float h, bool floor = true)
        {
            var g = UI.Round(t, tint, "ground").Px(x, y, w, h);
            g.gameObject.AddComponent<Mask>();
            if (!floor) return g.transform;
            UI.Solid(g.transform, MetaArt.Shade(tint, -0.22f)).Px(0, Mathf.Round(h * 0.72f), w, h - Mathf.Round(h * 0.72f));
            UI.Img(g.transform, Art.World("Props/shadow")).Px(w * 0.1f, h * 0.68f, w * 0.8f, w * 0.26f).color = new Color(1f, 1f, 1f, 0.3f);
            return g.transform;
        }

        static void Edge(Transform t, float w, float h, Color c)
        {
            var im = UI.Panel(t, "ring_white", false, "edge").Px(-2, -2, w + 4, h + 4);
            im.color = c;
        }
    }

}
