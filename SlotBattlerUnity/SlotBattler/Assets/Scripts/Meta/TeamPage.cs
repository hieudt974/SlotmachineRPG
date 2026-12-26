using System.Collections.Generic;
using UnityEngine;
using UnityEngine.UI;

namespace SB
{
    // =====================================================================================
    //  Change Team: the five reel symbols on top, the trade in the middle, the hero cards below
    // =====================================================================================
    public static class TeamPage
    {
        public static bool IsOpen;
        public static string InId { get; private set; }      // hero that would come in
        public static int OutSlot { get; private set; }      // reel slot that would change

        const float SpinTime = 0.9f, AllTime = 1.6f, Top = 46f;     // Top: the design's y of the first page row
        static float swapAt = -99f;
        static string from;                                  // hero whose detail opened this page: Back returns there
        static string leaving;                               // hero that just left, shown until the reel has stopped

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

        static bool Swapping => PxCanvas.Now - swapAt < AllTime;

        /// A tap on a card: the hero to come in (the one to leave is picked on the reels).
        public static void Pick(HomeScreen home, string id)
        {
            if (Swapping || Meta.InTeam(id)) return;
            InId = id;
            home.Refresh();
        }

        static void Swap(HomeScreen home)
        {
            if (Swapping || Meta.InTeam(InId)) return;
            string old = Save.D.deck[OutSlot];
            leaving = old; swapAt = PxCanvas.Now;
            float mine = swapAt;
            Sfx.Play("spin_start", 0.8f);
            Tw.Delay(SpinTime - 0.05f, () => { if (swapAt == mine) Sfx.Play("hero_spawn"); });
            // afterwards the one who left stands ready to come back
            Tw.Delay(AllTime + 0.02f, () =>
            {
                if (swapAt != mine) return;
                InId = old; leaving = null;
                if (home && IsOpen && home.tab == HomeScreen.TabHeroes) home.Refresh();
            });
            Meta.SwapTeam(old, InId);         // rebuilds the page through Meta.Changed
        }

        public static void Build(HomeScreen home, RectTransform box, float gh)
        {
            if (InId == null || Save.GetHero(InId) == null || (Meta.InTeam(InId) && !Swapping)) InId = FirstRested();
            if (InId == null) { IsOpen = false; home.Refresh(); return; }
            OutSlot = Mathf.Clamp(OutSlot, 0, Save.D.deck.Count - 1);
            PxCanvas.Make(box, 0, 0, 360, 226, Draw);

            for (int i = 0; i < Save.D.deck.Count; i++)
            {
                int slot = i;
                PxCanvas.Hot(box, 12 + i * 67, 71 - Top, 66, 66, () => { if (!Swapping) { OutSlot = slot; home.Refresh(); } });
            }
            bool busy = Swapping;
            var swap = UI.Btn(box, busy ? "btn_grey" : "btn_green", busy ? "..." : "SWAP", () => Swap(home), 4).Px(122, 232 - Top, 116, 34);
            swap.interactable = !busy;

            float listY = 226f;
            var list = UI.Panel(box, "panel_dark", true, "list").Px(2, listY, 356, gh - listY + 3f);
            HeroesPage.Tabs(home, list.transform);
            UI.Label(list.transform, "Pick who comes in", 3, Pal.Cream, TextAnchor.MiddleRight, true, true).Px(176, 7, 172, 28);
            HeroesPage.Grid(home, box, listY + 37f, gh, true);
        }

        // ---------------- the moving part ----------------
        static readonly Color Paper = Art.Hex("fff4dc"), PaperDark = Art.Hex("e3cfa0"), PaperLow = Art.Hex("ecd9ae"), Rail = Art.Hex("d9801a"), RowBg = Art.Hex("272c55"), Shadow = Art.Hex("0c1022");

        static void Draw(PxCanvas p)
        {
            float now = PxCanvas.Now, sw = now - swapAt;
            var deck = Save.D.deck;
            p.Translate(0, -Top);
            p.Nine("panel_wood", 2, 47, 356, 92);
            p.Text("CHANGE TEAM", 14, 65, 14.5f, Pal.Yellow);
            p.Text("Pick a hero to rest", 346, 65, 12f, Pal.Cream, 2);
            for (int i = 0; i < deck.Count; i++)
            {
                float x = 14 + i * 67; bool on = i == OutSlot; var d = Db.Hero(deck[i]);
                p.Rect(x - 2, 72, 66, 60, Pal.Ink); p.Rect(x - 1, 73, 64, 58, on ? Pal.Yellow : Rail);
                p.Rect(x + 1, 75, 60, 54, Paper); p.Rect(x + 1, 75, 60, 4, PaperDark); p.Rect(x + 1, 125, 60, 4, PaperLow);
                p.Push(); p.ClipRect(x + 1, 75, 60, 54);
                if (on && sw < SpinTime)
                {
                    float off = (1f - Tw.OutCubic(sw / SpinTime)) * 560f;
                    for (int k = 0; k < 11; k++)
                    {
                        float y = 75 - k * 56 + off;
                        if (y < 10 || y > 140) continue;
                        var face = PxCanvas.Of(Art.Symbol(k == 0 ? d : k == 10 && leaving != null ? Db.Hero(leaving) : Db.Heroes[(k * 3 + i) % Db.Heroes.Count]));
                        if (sw < 0.5f) p.Spr(face, x + 4, y - 12, 1f, 0.4f);
                        p.Spr(face, x + 4, y);
                    }
                }
                else p.Spr(PxCanvas.Of(Art.Symbol(d)), x + 4, 75);
                p.Pop();
                if (on && sw > SpinTime - 0.05f && sw < AllTime)
                {
                    p.Rect(x + 1, 75, 60, 54, Color.white, 1f - PxCanvas.Seg(sw, SpinTime - 0.05f, SpinTime + 0.2f));
                    p.Fx("merge_burst", x + 31, 102, sw - SpinTime + 0.05f);
                }
                p.Mid(PxCanvas.Of("s/" + MetaUi.RoleIcon(d.role)), x + 9, 83);
                p.Rect(x + 40, 115, 18, 13, Pal.Ink, 0.8f);
                p.Text(Save.GetHero(d.id).level.ToString(), x + 49, 126, 13, Pal.Yellow, 1);
            }

            // ---- the trade ----
            p.Nine("panel_dark", 2, 141, 356, 131);
            var a = Db.Hero(InId); var b = Db.Hero(sw < AllTime && leaving != null ? leaving : deck[OutSlot]);
            Side(p, a, 62, "COMES IN", Pal.Green, now); Side(p, b, 298, "RESTS", Pal.Pink, now + 0.4f);
            var sa = Save.GetHero(a.id); var sb = Save.GetHero(b.id);
            float ka = Db.LevelMult(sa.level) * Db.StarMult(sa.star), kb = Db.LevelMult(sb.level) * Db.StarMult(sb.star);
            Row(p, 0, "Power", Db.HeroCp(sa.level, sa.star), Db.HeroCp(sb.level, sb.star));
            Row(p, 1, "ATK", Mathf.RoundToInt(a.atk * ka), Mathf.RoundToInt(b.atk * kb));
            Row(p, 2, "HP", Mathf.RoundToInt(a.hp * ka), Mathf.RoundToInt(b.hp * kb));
            Row(p, 3, "ARMOR", Mathf.RoundToInt(a.amr * ka), Mathf.RoundToInt(b.amr * kb));
            // the pointer under the picked reel comes last: it hangs over the panel of the trade
            p.Mid(PxCanvas.Of(Art.UI("slot_arrow")), 14 + OutSlot * 67 + 31, 138 + Mathf.Round(Mathf.Sin(now * 6f) * 1.5f));
        }

        static void Side(PxCanvas p, HeroDef d, float x, string caption, Color c, float t)
        {
            var tint = MetaArt.Tint(d);
            p.Nine(HeroesPage.Frame(d), x - 52, 147, 104, 101);
            p.Rect(x - 47, 152, 94, 88, tint, 0.55f);
            p.Ell(x, 232, 32, 6, tint, 0.7f); p.Ell(x, 231, 16, 4, Shadow, 0.38f);
            var u = Art.Unit(d.Sprite(1 + Save.GetHero(d.id).star / 4));
            var pic = PxCanvas.Of(u.icon[Mathf.FloorToInt(t * u.idleFps) % u.icon.Length]);
            float k = Mathf.Min(1f, 62f / (u.iconContent.height * pic.ch), 84f / (u.iconContent.width * pic.cw));      // clear of the caption
            p.Spr(pic, x - (u.iconContent.center.x) * pic.cw * k, 233 - u.iconFoot.y * pic.ch * k, k);
            p.Text(caption, x, 168, 13.5f, c, 1);
            p.Text(d.name, x, 264, 17, Color.white, 1);
        }

        static void Row(PxCanvas p, int i, string name, int u, int v)
        {
            float y = 161 + i * 18;
            p.Rect(120, y - 10, 120, 17, RowBg, i % 2 == 0 ? 0.9f : 0.4f);
            p.Text(name, 180, y + 3, 12, Pal.Light, 1);
            p.Text(u.ToString(), 123, y + 3.5f, 14, u >= v ? Pal.Green : Pal.Pink);
            p.Text(v.ToString(), 237, y + 3.5f, 14, Pal.Cream, 2);
        }
    }
}
