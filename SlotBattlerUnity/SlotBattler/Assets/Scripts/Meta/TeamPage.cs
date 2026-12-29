using UnityEngine;

namespace SB
{
    // =====================================================================================
    //  Change Team: tap who rests in the team above, who comes in below, then SWAP on the bar at the bottom (HomeScreen owns that bar).
    //  Picked 2026-12-29, take T3a of ArtSource/toon/team2_lab.py.
    // =====================================================================================
    public static class TeamPage
    {
        public static bool IsOpen;
        public static string InId { get; private set; }      // hero that would come in
        public static int OutSlot { get; private set; }      // team place that would change

        const float SpinTime = 0.9f, AllTime = 1.3f;
        static float swapAt = -99f;
        static string from;                                  // hero whose detail opened this page: Back returns there
        static string leaving;                               // hero that just left, shown until the card has stopped

        /// inId: hero to bring in, null = the first one that is not in the team.
        public static void Open(HomeScreen home, string inId, bool fromDetail = false)
        {
            string caller = fromDetail ? inId : null;
            if (inId == null || Meta.InTeam(inId) || Save.GetHero(inId) == null) inId = FirstRested();
            if (inId == null) { UI.Toast("Clear camps to find more heroes"); return; }
            InId = inId; OutSlot = Mathf.Clamp(OutSlot, 0, Save.D.deck.Count - 1); IsOpen = true; swapAt = -99f; leaving = null; from = caller;
            if (home.tab == HomeScreen.TabHeroes) home.Refresh(); else home.OnTab(HomeScreen.TabHeroes);
        }

        /// One menu back: the hero list, or the hero detail it was opened from.
        public static void Close(HomeScreen home)
        {
            string back = from; from = null;
            IsOpen = false; home.Refresh();
            if (back != null) HeroDetailPopup.Show(home, back);
        }

        static string FirstRested()
        {
            foreach (var d in Db.Heroes) if (Save.GetHero(d.id) != null && !Meta.InTeam(d.id)) return d.id;
            return null;
        }

        public static bool Swapping => PxCanvas.Now - swapAt < AllTime;

        /// A tap on a card below: the hero to come in (the one to leave is picked in the team).
        public static void Pick(HomeScreen home, string id)
        {
            if (Swapping || Meta.InTeam(id)) return;
            InId = id;
            home.Refresh();
        }

        public static void Swap(HomeScreen home)
        {
            if (Swapping || !IsOpen || Meta.InTeam(InId)) return;
            string old = Save.D.deck[OutSlot];
            int before = Meta.TeamCp();
            leaving = old; swapAt = PxCanvas.Now;
            float mine = swapAt;
            Sfx.Play("spin_start", 0.8f);
            Meta.SwapTeam(old, InId);         // rebuilds the page through Meta.Changed
            int after = Meta.TeamCp();
            Tw.Delay(SpinTime - 0.05f, () =>
            {
                if (swapAt != mine) return;
                Sfx.Play("hero_spawn");
                if (home) PowerBubble.Show(home, before, after);
            });
            // afterwards the one who left stands ready to come back
            Tw.Delay(AllTime + 0.02f, () =>
            {
                if (swapAt != mine) return;
                InId = old; leaving = null;
                if (home && IsOpen && home.tab == HomeScreen.TabHeroes) home.Refresh();
            });
        }

        public static void Build(HomeScreen home, RectTransform box, float boxH)
        {
            if (InId == null || Save.GetHero(InId) == null || (Meta.InTeam(InId) && !Swapping)) InId = FirstRested();
            if (InId == null) { IsOpen = false; home.Refresh(); return; }
            OutSlot = Mathf.Clamp(OutSlot, 0, Save.D.deck.Count - 1);

            var head = HeroesPage.Band(box, HeroesPage.HeadY, "team");
            HomeUI.Label(head, "Pick a hero to rest", 42, Color.white, TextAnchor.MiddleLeft).TL(40, 0, 900, HeroesPage.BandH);
            float y = HeroesPage.HeadY + HeroesPage.BandH + 42f, ch = HeroesPage.TeamHigh(boxH);
            UnityEngine.UI.Button picked = null;
            for (int i = 0; i < Save.D.deck.Count; i++)
            {
                int slot = i; string id = Save.D.deck[i];
                var card = HeroCard.Make(box, Db.Hero(id), Save.GetHero(id), HeroesPage.X0 + i * HeroesPage.TeamStep, y, HeroesPage.TeamW, ch, false, false, () => { if (!Swapping) { OutSlot = slot; home.Refresh(); } });
                card.name = "teamReel";
                if (i == OutSlot) picked = card;
            }
            bool busy = Swapping && leaving != null;
            HeroCard.Mark(picked, HeroesPage.TeamW, ch, busy ? null : "RESTS", busy ? Pal.Yellow : HeroCard.Out);
            if (busy) HeroCard.Spin(picked, Db.Hero(leaving), Db.Hero(Save.D.deck[OutSlot]), HeroesPage.TeamW, ch, swapAt, SpinTime);
            HeroesPage.Reserves(home, box, y + ch + 42f, boxH, "Pick who comes in", true);
        }
    }
}
