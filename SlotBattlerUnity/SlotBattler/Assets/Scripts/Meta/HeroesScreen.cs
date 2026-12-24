using System;
using System.Collections.Generic;
using UnityEngine;
using UnityEngine.UI;

namespace SB
{
    // =====================================================================================
    //  Heroes page: the active reels above a filterable list of the heroes that are not in the team.
    //  "Change Team" is a second view of the same tab (TeamPage).
    //  Positions are grid pixels (360 wide, 1 = 3 canvas units) unless a name says otherwise.
    // =====================================================================================
    public static class HeroesPage
    {
        const float MinH = 523f;               // page height of a 9:16 phone
        const float CardW = 85f, StepX = 87f;
        static Role? filter;

        public static string Frame(HeroDef d) => d.role == Role.Tanker ? "card_rare" : d.role == Role.Support ? "card_epic" : "card_legendary";

        /// Places a widget by grid pixels from the parent's top left corner.
        public static T Px<T>(this T c, float x, float y, float w, float h) where T : Component => c.TL(x * 3f, y * 3f, w * 3f, h * 3f);

        public static void Build(HomeScreen home, RectTransform page, float w, float h)
        {
            var box = MetaUi.FitBox(page, h, MinH * 3f, 2600f);
            float gh = box.sizeDelta.y / 3f;
            if (home.pageFresh) filter = null;
            if (!string.IsNullOrEmpty(home.tutStep)) { TeamPage.IsOpen = false; filter = null; }
            if (TeamPage.IsOpen) { TeamPage.Build(home, box, gh); return; }

            UI.Solid(page, Pal.Ink).Fill().transform.SetAsFirstSibling();
            var head = UI.Panel(box, "panel_wood", false, "team").Px(2, 1, 356, 42);
            UI.Label(head.transform, "YOUR TEAM", 3, Pal.Yellow, TextAnchor.MiddleLeft, true, true).Px(10, 6, 93, 28);
            UI.Icon(head.transform, "swords", 48).Px(105, 12, 16, 16);
            UI.Label(head.transform, "Power " + Meta.TeamCp(), 3, Pal.Cream, TextAnchor.MiddleLeft, true, true).Px(124, 6, 102, 28);
            var change = UI.Btn(head.transform, "btn_blue", "CHANGE TEAM", () => TeamPage.Open(home, null), 3).Px(229, 5, 120, 32);
            change.LabelOf().Fill(4, 12, 4, 4);

            home.tutHeroCard = null;               // the guided first upgrade points at a reel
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
                UI.Solid(t, MetaArt.Shade(tint, -0.48f)).Px(5, 5, 58, reelH - 42);
                UI.Solid(t, MetaArt.Shade(tint, -0.32f)).Px(5, 5, 58, (reelH - 42) / 2);
                var hero = MetaUi.Portrait(t, d.Sprite(1 + (s?.star ?? 0) / 4), 174, true);
                float size = hero.RT().sizeDelta.x;
                hero.C(0, 48, size, size);
                SlotBadge(t, i, 2);
                UpgradeMark(t, s, 68, reelH);
                if (!home.tutHeroCard && s != null && Meta.LevelUpBlock(s) == null) home.tutHeroCard = reel.RT();
                UI.Label(t, d.name, 3, Color.white, TextAnchor.MiddleCenter, true, true).Px(3, reelH - 36, 62, 16);
                UI.Label(t, "Rank " + (s?.level ?? 1), 3, Pal.Yellow, TextAnchor.MiddleCenter, true, true).Px(3, reelH - 21, 62, 15);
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

        /// What a hero can do right now: a green arrow plate for a rank, a yellow star plate for a star, and a frame in the
        /// same colour that glows. Both plates sit in the top right corner of a card or reel.
        static void UpgradeMark(Transform t, HeroSave s, float w, float h)
        {
            if (s == null || !Meta.Unlocked("heroes")) return;
            bool rank = Meta.LevelUpBlock(s) == null, star = Meta.EvolveBlock(s) == null;
            if (!rank && !star) return;
            var glow = UI.Rect(t, "upgrade").Fill();
            Edge(glow, w, h, star ? Pal.Yellow : Pal.Green);
            glow.gameObject.AddComponent<MetaGlow>();
            float x = w - 24f;
            if (star) { Plate(t, true, x); x -= 22f; }
            if (rank) Plate(t, false, x);
        }

        static void Plate(Transform t, bool star, float x)
        {
            var plate = UI.Panel(t, star ? "btn_yellow" : "btn_green", false, star ? "canStar" : "canRank").Px(x, 2, 22, 22);
            MetaArt.Glyph(plate.transform, star).Pin(0.5f, 0.5f, 0f, 1f).gameObject.AddComponent<MetaBobber>().amp = 6f;
        }

        static void SlotBadge(Transform parent, int slot, float x)
        {
            var badge = UI.Panel(parent, "btn_grey", false, "slot").Px(x, 3, 19, 19);
            UI.Label(badge.transform, (slot + 1).ToString(), 3, Color.white, TextAnchor.MiddleCenter, true, true).Fill(0, 4, 0, 0);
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

        /// The cards of the heroes outside the team, heroes still to come last. pick: a tap chooses who comes in (Change Team).
        public static void Grid(HomeScreen home, RectTransform box, float y, float gh, bool pick)
        {
            var list = new List<HeroDef>();
            foreach (var d in Db.Heroes) if (Save.GetHero(d.id) != null && !Meta.InTeam(d.id)) list.Add(d);
            foreach (var d in Db.Heroes) if (Save.GetHero(d.id) == null) list.Add(d);
            if (filter.HasValue) list.RemoveAll(d => d.role != filter.Value);
            if (list.Count == 0)
                UI.Label(box, "All " + MetaUi.RoleName(filter.Value) + " heroes are in your team", 3, Pal.Grey, TextAnchor.MiddleCenter, true, true).Px(12, y + 32f, 336, 30);

            float avail = gh - y - 3f, ch = Mathf.Clamp(Mathf.Floor(avail / 3f) - 1f, 82f, 118f);
            var content = UI.Scroll(box, out var sr);
            sr.Px(4, y, 352, avail);
            home.pageScroll = sr;
            for (int i = 0; i < list.Count; i++)
            {
                var d = list[i]; var s = Save.GetHero(d.id);
                Card(content, home, d, s, CardW, ch, pick).Px(3f + i % 4 * StepX, i / 4 * (ch + 1f), CardW, ch);
            }
            UI.SetContentHeight(content, ((list.Count + 3) / 4 * (ch + 1f) - 1f) * 3f);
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
            UI.Solid(t, MetaArt.Shade(tint, -0.35f)).Px(6, 6, bw, bh);
            UI.Solid(t, MetaArt.Shade(tint, -0.52f)).Px(6, 6 + Mathf.Round(bh * 0.55f), bw, bh - Mathf.Round(bh * 0.55f));
            float faceSize = Mathf.Min(64, bh);
            var bust = UI.Img(t, Art.Face(d.Sprite(1 + (s?.star ?? 0) / 4)))
                .Px(Mathf.Floor((w - faceSize) / 2), 6 + bh - faceSize, faceSize, faceSize);
            UI.Solid(t, Pal.Ink).Px(6, 6 + bh, bw, 1);
            float ny = 6f + bh;
            if (s == null)
            {
                bust.color = new Color(0.1f, 0.12f, 0.22f, 1f);
                UI.Icon(t, "lock", 84).Px((w - 28f) / 2f, 6 + (bh - 28f) / 2f, 28, 28);
                UI.Label(t, d.name, 3, Pal.Grey, TextAnchor.MiddleCenter, true, true).Px(4, ny + 2f, w - 8f, 16);
                UI.Label(t, "Clear Camp " + d.unlock, 2, Pal.Yellow, TextAnchor.MiddleCenter, true, true).Px(4, ny + 17f, w - 8f, 13);
                return b;
            }
            UI.Label(t, d.name, 4, Color.white, TextAnchor.MiddleCenter, true, true).Px(4, ny + 1f, w - 8f, 18);
            UI.Label(t, "Rank " + s.level, 3, Pal.Yellow, TextAnchor.MiddleLeft, true, true).Px(8, ny + 18f, 48, 14);
            var star = MetaArt.Small(t, MetaArt.StarIcon(s.star), s.star > 0 ? (Color?)null : Pal.Steel); star.Px(w - 32f, ny + 18f, 14, 14);
            UI.Label(t, MetaArt.StarsInTier(s.star).ToString(), 3, s.star > 0 ? Color.white : Pal.Grey, TextAnchor.MiddleRight, true, true).Px(w - 19f, ny + 18f, 11, 14);
            var chip = UI.Panel(t, "tooltip", false, "role").Px(3, 3, 19, 19);
            MetaArt.Small(chip.transform, MetaUi.RoleIcon(d.role)).C(0, 0, 42, 42);

            if (pick && d.id == TeamPage.InId) Edge(t, w, ch, Color.white);
            if (!pick) UpgradeMark(t, s, w, ch);
            return b;
        }

        static void Edge(Transform t, float w, float h, Color c)
        {
            UI.Solid(t, c).Px(0, 0, w, 3); UI.Solid(t, c).Px(0, h - 3f, w, 3);
            UI.Solid(t, c).Px(0, 0, 3, h); UI.Solid(t, c).Px(w - 3f, 0, 3, h);
        }
    }

}
