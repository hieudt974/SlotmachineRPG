using System.Collections.Generic;
using UnityEngine;
using UnityEngine.UI;

namespace SB
{
    // =====================================================================================
    //  Heroes page: the team above the reserves, all as the same cards (HeroCard), nothing framed. Picked 2026-12-29, take D2 of ArtSource/toon/heroes3_lab.py.
    //  "Change Team" is a second view of the same tab (TeamPage).
    //  Positions are canvas units from the top left of the box (1080 wide) unless a name says otherwise.
    // =====================================================================================
    public static class HeroesPage
    {
        const float MinH = 1569f;              // page height of a 9:16 phone
        internal const float TeamW = 188f, TeamStep = 206f, X0 = 34f, BandH = 84f, HeadY = 2f;
        internal static readonly Color Night = new Color32(56, 53, 94, 240);
        static readonly Color BandInk = new Color32(20, 21, 48, 180);
        static Role? filter;

        public static bool Upgradable(HeroSave s) => s != null && (Meta.LevelUpBlock(s) == null || Meta.EvolveBlock(s) == null);

        /// Places a widget by grid pixels (3 canvas units) from the parent's top left corner.
        public static T Px<T>(this T c, float x, float y, float w, float h) where T : Component => c.TL(x * 3f, y * 3f, w * 3f, h * 3f);

        public static void Build(HomeScreen home, RectTransform page, float w, float h)
        {
            UI.Solid(page, Night, false, "night").Fill(0, -HomeScreen.TabBarH - home.SafeBottom, 0, -home.PageTop);      // the whole screen, also behind the currencies
            var box = MetaUi.FitBox(page, h, MinH, 2600f);
            float bh = box.sizeDelta.y;
            if (home.pageFresh) filter = null;
            if (!string.IsNullOrEmpty(home.tutStep)) { TeamPage.IsOpen = false; filter = null; }
            if (TeamPage.IsOpen) { TeamPage.Build(home, box, bh); return; }

            var head = Band(box, HeadY, "team");
            HomeUI.Icon(head, "swords", 58f - 516f, BandH / 2f, 118);
            var name = HomeUI.Label(head, "Team", 46, Color.white, TextAnchor.MiddleLeft);
            float nw = name.PreferredWidth(); name.TL(126, 0, nw + 8f, BandH);
            HomeUI.Label(head, Meta.TeamCp().ToString(), 46, Pal.Yellow, TextAnchor.MiddleLeft).TL(156f + nw, 0, 240, BandH);
            var change = HomeUI.Btn(head, "change", () => TeamPage.Open(home, null)).TL(776, 2, 250, 80);
            HomeUI.Label(change.transform, "Change", 40, Color.white).Fill(10, 10, 10, 0);

            float y = HeadY + BandH + 42f, ch = TeamHigh(bh);
            for (int i = 0; i < Save.D.deck.Count; i++)
            {
                var id = Save.D.deck[i];
                var s = Save.GetHero(id);
                var card = HeroCard.Make(box, Db.Hero(id), s, X0 + i * TeamStep, y, TeamW, ch, Upgradable(s), false, () => HeroDetailPopup.Show(home, id));
                card.name = "teamReel";
                if (!home.tutHeroCard && s != null && Meta.LevelUpBlock(s) == null) home.tutHeroCard = card.RT();   // the guided first upgrade points at it
            }
            Reserves(home, box, y + ch + 42f, bh, "Reserves", false);
        }

        // ---------------- pieces shared with Change Team ----------------
        /// Height of a card, in the team and in the reserves: a tall phone gives it a little more.
        internal const int PerRow = 5;
        internal static float TeamHigh(float boxH) => Mathf.Lerp(245f, 255f, Mathf.InverseLerp(1594f, 2074f, boxH));

        internal static RectTransform Band(Transform box, float y, string name) => HomeUI.Round(box, BandInk, BandH / 2f, name).TL(24, y, 1032, BandH).RT();

        /// The line with the filters and, below it, the cards of the heroes outside the team; heroes still to come last.
        internal static void Reserves(HomeScreen home, RectTransform box, float y, float boxH, string title, bool pick)
        {
            var head = Band(box, y, "list");
            HomeUI.Label(head, title, 42, Color.white, TextAnchor.MiddleLeft).TL(40, 0, 580, BandH);
            for (int i = 0; i < 4; i++)
            {
                Role? r = i == 0 ? (Role?)null : (Role)(i - 1);
                float x = 694f + i * 90f - (i == 0 ? 4f : 0f), rad = i == 0 ? 36f : 35f;
                var b = HomeUI.Btn(head, "disc", () =>
                {
                    filter = r;
                    if (home.pageScroll) home.pageScroll.content.anchoredPosition = Vector2.zero;
                    home.Refresh();
                }).TL(x - 42f, 0, 84, 84);
                b.image.type = Image.Type.Simple;
                b.name = "filter " + (r.HasValue ? MetaUi.RoleName(r.Value) : "All");
                b.image.color = filter == r ? Color.white : Color.clear;
                if (r.HasValue) HeroCard.Badge(b.transform, r.Value, 42, 42, rad);
                else { HomeUI.Image(b.transform, "badge_all").TL(42 - rad, 42 - rad, rad * 2f, rad * 2f); HomeUI.Label(b.transform, "All", 30, Color.white).Fill(0, 2, 0, 0); }
            }

            var list = new List<HeroDef>();
            foreach (var d in Db.Heroes) if (Save.GetHero(d.id) != null && !Meta.InTeam(d.id)) list.Add(d);
            foreach (var d in Db.Heroes) if (Save.GetHero(d.id) == null) list.Add(d);
            if (filter.HasValue) list.RemoveAll(d => d.role != filter.Value);

            const float Above = 42f, Gap = 26f;      // room for the edge and the tag of the first row
            float ch = TeamHigh(boxH);
            var content = UI.Scroll(box, out var sr);
            sr.TL(0, y + BandH, 1080, boxH - y - BandH);
            home.pageScroll = sr;
            Button picked = null;
            for (int i = 0; i < list.Count; i++)
            {
                var d = list[i]; var s = Save.GetHero(d.id);
                var card = HeroCard.Make(content, d, s, X0 + i % PerRow * TeamStep, Above + i / PerRow * (ch + Gap), TeamW, ch, false, !pick && s != null && Meta.EvolveBlock(s) == null, () =>
                {
                    if (s == null) UI.Toast(d.name + " joins after Camp " + d.unlock);
                    else if (pick) TeamPage.Pick(home, d.id);
                    else HeroDetailPopup.Show(home, d.id);
                });
                if (pick && d.id == TeamPage.InId) picked = card;
            }
            if (picked) HeroCard.Mark(picked, TeamW, ch, "COMES IN", HeroCard.In);
            int cards = list.Count;
            if (!filter.HasValue)      // heroes to come have no role yet
                for (int i = 0; i < HeroCard.SoonCount; i++, cards++)
                    HeroCard.Soon(content, i, X0 + cards % PerRow * TeamStep, Above + cards / PerRow * (ch + Gap), TeamW, ch, () => UI.Toast("Coming soon"));
            if (picked) picked.transform.SetAsLastSibling();
            if (cards == 0) HomeUI.Label(content, "All of them are in your team", 38, MetaUi.Dim).TL(0, Above, 1080, 200);
            UI.SetContentHeight(content, Above + Mathf.Max(1, (cards + PerRow - 1) / PerRow) * (ch + Gap) + (pick ? 0f : HomeScreen.TabOver));      // Change Team has the sub bar, no tab stands out there
        }
    }
}
