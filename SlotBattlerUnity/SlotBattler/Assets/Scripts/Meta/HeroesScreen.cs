using System;
using System.Collections.Generic;
using UnityEngine;
using UnityEngine.UI;

namespace SB
{
    // =====================================================================================
    //  Heroes page: the team in five slanted panels, every hero in square cards below.
    //  "Change Team" is a second view of the same tab (TeamPage).
    //  Positions are grid pixels (360 wide, 1 = 3 canvas units) unless a name says otherwise.
    // =====================================================================================
    public static class HeroesPage
    {
        const float MinH = 523f;               // page height of a 9:16 phone
        const float CardW = 85f, StepX = 87f;
        static Role? filter;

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

            // spare height of tall phones: taller panels first, then taller cards
            float extra = Mathf.Max(0f, gh - MinH), y0 = 30f, y1 = Mathf.Floor(214f + Mathf.Min(54f, extra * 0.45f)), listY = y1 + 2f;
            UI.Solid(page, Pal.Ink).Fill().transform.SetAsFirstSibling();
            TeamPanels.Build(home, box, y0, y1, home.pageFresh);

            var head = UI.Panel(box, "panel_wood", false, "head").Px(2, 1, 356, 28);
            UI.Label(head.transform, "YOUR TEAM", 3, Pal.Yellow, TextAnchor.MiddleLeft, true, true).Px(14, 1, 150, 25);
            UI.Label(head.transform, "Power  <#ffd76e>" + Meta.TeamCp() + "</>", 3, Pal.Cream, TextAnchor.MiddleRight, true, true).Px(180, 1, 162, 25);

            var list = UI.Panel(box, "panel_dark", true, "list").Px(2, listY, 356, gh - listY + 3f);
            Tabs(home, list.transform);
            var change = UI.Btn(list.transform, "btn_blue", "CHANGE TEAM", () => TeamPage.Open(home, null), 3).Px(231, 7, 118, 28);
            change.LabelOf().Fill(4, 12, 4, 4);
            home.tutHeroCard = Grid(home, box, listY + 37f, gh, false);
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
                var b = UI.Btn(list, filter == r ? "btn_yellow" : "btn_grey", i == 0 ? "All" : null, () => { filter = r; home.Refresh(); }, 3).Px(x, 7, w, 28);
                if (r.HasValue) MetaArt.Small(b.transform, MetaUi.RoleIcon(r.Value)).C(0, 4, 42, 42);
                x += w + 4f;
            }
        }

        /// The hero cards: the team first in reel order, then the others, heroes still to come last.
        /// Returns the first card of a team hero that can rank up (the guided first upgrade points at it).
        public static RectTransform Grid(HomeScreen home, RectTransform box, float y, float gh, bool pick)
        {
            var list = new List<HeroDef>();
            foreach (var id in Save.D.deck) list.Add(Db.Hero(id));
            foreach (var d in Db.Heroes) if (Save.GetHero(d.id) != null && !Meta.InTeam(d.id)) list.Add(d);
            foreach (var d in Db.Heroes) if (Save.GetHero(d.id) == null) list.Add(d);
            if (filter.HasValue) list.RemoveAll(d => d.role != filter.Value);

            float avail = gh - y - 3f, ch = Mathf.Clamp(Mathf.Floor(avail / 3f) - 1f, 82f, 104f);
            var content = UI.Scroll(box, out var sr);
            sr.Px(4, y, 352, avail);
            home.pageScroll = sr;
            RectTransform guide = null;
            for (int i = 0; i < list.Count; i++)
            {
                var d = list[i]; var s = Save.GetHero(d.id);
                var c = Card(content, home, d, s, CardW, ch, pick).Px(3f + i % 4 * StepX, i / 4 * (ch + 1f), CardW, ch);
                if (!guide && s != null && Meta.InTeam(d.id) && Meta.LevelUpBlock(s) == null) guide = c.RT();
            }
            UI.SetContentHeight(content, ((list.Count + 3) / 4 * (ch + 1f) - 1f) * 3f);
            return guide;
        }

        static Button Card(Transform parent, HomeScreen home, HeroDef d, HeroSave s, float w, float ch, bool pick)
        {
            int slot = Save.D.deck.IndexOf(d.id);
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
            int top = Mathf.RoundToInt(56f - bh);
            var bust = MetaArt.Window(t, "bust/" + MetaArt.Key(d), 0, 18f, 18f + Mathf.Max(0, -top) * 3f, 5, Mathf.Max(0, top), (int)bw, Mathf.Min((int)bh, 56));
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

            if (pick && slot >= 0)
            {
                UI.Solid(t, new Color(Pal.Ink.r, Pal.Ink.g, Pal.Ink.b, 0.72f)).Px(2, 2, w - 4f, ch - 4f);
                if (slot == TeamPage.OutSlot) Edge(t, w, ch, Pal.Pink);
            }
            if (pick && d.id == TeamPage.InId) Edge(t, w, ch, Color.white);
            if (slot >= 0)
            {
                var n = UI.Panel(t, "btn_green", false, "slot").Px(w - 22f, 3, 19, 19);
                UI.Label(n.transform, (slot + 1).ToString(), 3, Color.white, TextAnchor.MiddleCenter, true, true).Fill(0, 4, 0, 0);
            }
            if (!pick && Upgradable(s))
            {
                var a = MetaArt.Small(t, "arrow_up"); a.Px(w - 20f, 6f + bh - 16f, 14, 14);
                a.gameObject.AddComponent<MetaBobber>().amp = 6f;
            }
            return b;
        }

        static void Edge(Transform t, float w, float h, Color c)
        {
            UI.Solid(t, c).Px(0, 0, w, 3); UI.Solid(t, c).Px(0, h - 3f, w, 3);
            UI.Solid(t, c).Px(0, 0, 3, h); UI.Solid(t, c).Px(w - 3f, 0, 3, h);
        }
    }

    // =====================================================================================
    //  The five of the team in slanted panels. The leader stands in the middle; the lit panel opens up and moves on
    //  by itself. A tap lights a panel, a tap on the lit one opens the hero.
    // =====================================================================================
    public static class TeamPanels
    {
        static readonly int[] Order = { 3, 1, 0, 2, 4 };       // reel slot shown in each panel
        const float Wider = 46f, Slant = 20f, Hold = 2.6f;
        // kept across page rebuilds, so an upgrade does not restart the show
        static float born, since, last;
        static int lit = 2;
        static readonly float[] open = new float[5];

        public static void Build(HomeScreen home, RectTransform box, float y0, float y1, bool fresh)
        {
            float now = PxCanvas.Now;
            if (fresh)
            {
                born = since = last = now; lit = 2;
                for (int i = 0; i < 5; i++) open[i] = i == 2 ? 1f : 0f;
            }
            var hot = new Button[5];
            PxCanvas.Make(box, 0, 0, 360, y1 + 2f, p => Draw(p, y0, y1, hot));
            for (int k = 0; k < 5; k++)
            {
                int n = k;
                hot[k] = PxCanvas.Hot(box, k * 72f, y0, 72, y1 - y0, () =>
                {
                    if (lit == n) HeroDetailPopup.Show(home, Save.D.deck[Order[n]]);
                    else { lit = n; since = PxCanvas.Now; }
                });
            }
        }

        static void Draw(PxCanvas p, float y0, float y1, Button[] hot)
        {
            float now = PxCanvas.Now, t = now - born, dt = Mathf.Clamp(now - last, 0f, 0.1f), h0 = y1 - y0, sum = 0f;
            last = now;
            if (Popup.open.Count > 0) since = Mathf.Max(since, now - 1f);
            if (now - since > Hold) { since = now; lit = (lit + 1) % 5; }
            for (int i = 0; i < 5; i++) { open[i] += ((i == lit ? 1f : 0f) - open[i]) * Mathf.Min(1f, dt * 9f); sum += open[i]; }
            p.Rect(0, 0, 360, y1 + 2f, Pal.Ink);
            float unit = (360f - sum * Wider) / 5f, x = 0f;
            for (int pass = 0; pass < 2; pass++)
            {
                x = 0f;
                for (int k = 0; k < 5; k++)
                {
                    float w = unit + open[k] * Wider;
                    // the lit panel last: its hero stands in front of the neighbours
                    if ((pass == 1) == (k == lit)) Panel(p, k, x, w, y0, y1, t, now);
                    if (pass == 0 && hot[k]) hot[k].Px(x, y0, w, h0);
                    x += w;
                }
            }
        }

        static void Panel(PxCanvas p, int k, float xa, float w, float y0, float y1, float t, float now)
        {
            if (Order[k] >= Save.D.deck.Count) return;
            var d = Db.Hero(Save.D.deck[Order[k]]); var s = Save.GetHero(d.id);
            float h0 = y1 - y0, v = open[k], xb = xa + w;
            bool on = v > 0.5f;
            var c = MetaArt.Tint(d);
            string sheet = "idle/" + MetaArt.Key(d);
            var art = MetaArt.Get(sheet);
            if (art == null) return;
            var pic = PxCanvas.Of(sheet, Mathf.FloorToInt(now * art.fps + Order[k] * 2) % art.frames.Length);
            float Row(float y) => Mathf.Floor(Slant * (0.5f - (y - y0) / h0) + 0.5f);
            float Left(float y) => k > 0 ? Mathf.Round(xa) + Row(y) + 2f : 0f;
            float Right(float y) => k < 4 ? Mathf.Round(xb) + Row(y) - 2f : 360f;

            float drop = (1f - Tw.OutCubic(PxCanvas.Seg(t, k * 0.06f, 0.32f + k * 0.06f))) * (k % 2 == 1 ? -1f : 1f) * (h0 + 36f);
            p.Push(); if (t < 0.6f) p.ClipRect(0, y0, 360, h0 + 2f);   // flying in: not over the sign above
            p.Translate(0, Mathf.Round(drop));
            float cx = (xa + xb) / 2f + (k > 0 ? 0f : -3f) - v * 6f, fy = y1 - 27f;

            // ---- inside: colour, moving stripes, hero, dark foot for the text ----
            p.Push();
            p.ClipPoly(new Vector2(Left(y0), y0), new Vector2(Right(y0), y0), new Vector2(Right(y1), y1), new Vector2(Left(y1), y1));
            p.Rect(xa - 14f, y0, w + 28f, h0, MetaArt.Shade(c, -0.45f + v * 0.3f));
            var stripe = MetaArt.Shade(c, -0.25f + v * 0.3f);
            float run = now * (14f + v * 50f) % 26f;
            for (float u = -h0 * 0.5f - 40f; u < w + 40f; u += 26f)
                for (float y = y0; y < y1; y += 4f)
                {
                    float sx = xa + u + run + (y1 - y) * 0.5f;
                    if (sx > xb + 12f || sx < xa - 22f) continue;
                    p.Rect(sx, y, 9, 4, stripe);
                }
            if (!on) Hero(p, pic, art, cx, fy, null);
            if (v < 0.9f) p.Rect(xa - 14f, y0, w + 28f, h0, Pal.Ink, 0.22f * (1f - v));
            for (int i = 0; i < 11; i++) p.Rect(xa - 14f, y1 - 44f + i * 4, w + 28f, 4, Pal.Ink, 0.1f + i / 11f * 0.75f);
            p.Pop();

            // ---- frame, stepped on the pixel grid ----
            Color hi = on ? Pal.Yellow : MetaArt.Shade(c, 0.35f), lo = on ? Pal.Gold : MetaArt.Shade(c, 0.1f);
            for (float y = y0; y < y1;)
            {
                float e = y; while (e < y1 && Row(e) == Row(y)) e += 1f;
                p.Rect(Left(y), y, 2, e - y, hi); p.Rect(Right(y) - 2f, y, 2, e - y, lo);
                y = e;
            }
            p.Rect(Left(y0), y0, Right(y0) - Left(y0), 2, hi);
            p.Rect(Left(y1 - 1f), y1 - 2f, Right(y1 - 1f) - Left(y1 - 1f), 2, lo);

            // ---- the lit hero steps over the frame ----
            if (on)
            {
                float m = Mathf.Round((v - 0.5f) * 80f);
                p.Push(); p.ClipRect(Left(y0) - m, y0 - 26f, Right(y0) - Left(y0) + m * 2f, h0 - 18f);
                Hero(p, pic, art, cx, fy, MetaArt.Shade(c, 0.75f));
                Glint(p, cx + art.tipX - art.px, fy + art.tipY - art.py, now - since);
                p.Pop();
                // the foot of the picture goes back behind the dark strip
                p.Push(); p.ClipPoly(new Vector2(Left(y1 - 44f) + 2f, y1 - 44f), new Vector2(Right(y1 - 44f) - 2f, y1 - 44f), new Vector2(Right(y1) - 2f, y1 - 2f), new Vector2(Left(y1) + 2f, y1 - 2f));
                for (int i = 0; i < 11; i++) p.Rect(xa - 14f, y1 - 44f + i * 4, w + 28f, 4, Pal.Ink, 0.06f + i / 11f * 0.7f);
                p.Pop();
            }
            float tx = (Left(y1 - 12f) + Right(y1 - 12f)) / 2f;
            p.Text(d.name, tx, y1 - 19f, 15f + v * 5f, Color.white, 1);
            p.Text("Rank " + (s != null ? s.level : 1), tx, y1 - 5f, 13.5f, Pal.Yellow, 1);
            p.Nine("tooltip", Left(y0) + 4f, y0 + 4f, 19, 19);
            p.Mid(PxCanvas.Of("s/" + MetaUi.RoleIcon(d.role)), Left(y0) + 13.5f, y0 + 13.5f);
            p.Pop();
        }

        static readonly int[] RimX = { -2, 2, 0, 0, -1, 1, -1, 1 }, RimY = { 0, 0, -2, 2, -1, -1, 1, 1 };
        static void Hero(PxCanvas p, in Pic pic, MetaSheet art, float x, float y, Color? rim)
        {
            x = Mathf.Round(x) - art.px; y = Mathf.Round(y) - art.py;
            if (rim.HasValue) for (int i = 0; i < 8; i++) p.Spr(pic, x + RimX[i], y + RimY[i], 1f, 1f, rim);
            p.Spr(pic, x, y);
        }

        /// A star of light on the weapon, once each time a panel opens.
        static void Glint(PxCanvas p, float x, float y, float t)
        {
            float k = (t - 0.55f) / 0.5f;
            if (k <= 0f || k >= 1f) return;
            float r = Mathf.Round(Mathf.Sin(k * Mathf.PI) * 9f), q = Mathf.Floor(r / 3f);
            p.Rect(x - r, y, r * 2f + 1f, 1, Color.white); p.Rect(x, y - r, 1, r * 2f + 1f, Color.white);
            p.Rect(x - q, y - q, q * 2f + 1f, q * 2f + 1f, Light);
        }
        static readonly Color Light = Art.Hex("fff1b8");
    }
}
