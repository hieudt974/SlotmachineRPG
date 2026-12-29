using System.Collections.Generic;
using UnityEngine;
using UnityEngine.UI;

namespace SB
{
    /// A pack of the Shop: shop.csv (StatConfig.ApplyShop).
    public class ShopPack
    {
        public string type;      // diamond, gold
        public int amount;
        public string price;     // only a text on the button: there is no payment, every pack is free
        public int bonus;        // percent on the tag, already part of the amount
    }

    // =====================================================================================
    //  Shop page: packs of diamonds and gold as cards on the dark ground of the Heroes page. Picked 2026-12-29, take A of ArtSource/toon/shop_lab.py.
    //  The purchases are fake: a tap grants the pack at once. A real store would go into Buy.
    //  Positions are canvas units from the top left of the box (1080 wide).
    // =====================================================================================
    public static class ShopPage
    {
        public const int PerType = 6;                    // as many as Art/Shop/packs.png has drawings
        const int PerRow = 3;
        const float MinH = 1569f, X0 = 26f, Gap = 16f, CardW = (1080f - 2f * X0 - (PerRow - 1) * Gap) / PerRow;
        const float HeadH = HeroesPage.BandH + 12f, Between = 38f;      // the band with the space below it, the space above the second one
        // a drawing: its cell and the point it stands on, in canvas units (shop_art.CELL)
        const float CellW = 240f, CellH = 224f, FootX = 120f, FootY = 208f;
        static readonly Color Ink = new Color32(27, 20, 32, 255), Bonus = Art.Hex("f0423f");
        static readonly string[] Types = { "diamond", "gold" }, Titles = { "Diamonds", "Gold" };
        static readonly Color[] Back = { Art.Hex("8d5fe6"), Art.Hex("3f8fee") }, Floor = { Art.Hex("53348f"), Art.Hex("1e5494") }, Edge = { Art.Hex("432a73"), Art.Hex("194477") };
        static readonly Sprite[] art = new Sprite[PerType * 2];
        static ShopPack bought;                          // its picture jumps when the page is built again after the purchase

        public static void Build(HomeScreen home, RectTransform page, float w, float h)
        {
            UI.Solid(page, HeroesPage.Night, false, "night").Fill(0, -HomeScreen.TabBarH - home.SafeBottom, 0, -home.PageTop);
            var box = MetaUi.FitBox(page, h, MinH, 2600f);
            float ch = Mathf.Min(408f, (box.sizeDelta.y - HomeScreen.TabOver - 2f * HeadH - 2f * Gap - Between) / 4f), y = 0f;
            for (int t = 0; t < Types.Length; t++)
            {
                var head = HeroesPage.Band(box, y, Types[t]);
                HomeUI.Icon(head, Types[t], 48f - 516f, HeroesPage.BandH / 2f, 92f);
                HomeUI.Label(head, Titles[t], 44, null, TextAnchor.MiddleLeft).TL(112, 0, 600, HeroesPage.BandH);
                y += HeadH;
                int i = 0;
                foreach (var p in Db.ShopPacks)
                {
                    if (p.type != Types[t]) continue;
                    Card(home, box, p, t, i, X0 + i % PerRow * (CardW + Gap), y + i / PerRow * (ch + Gap), ch);
                    i++;
                }
                y += 2f * ch + Gap + Between;
            }
            bought = null;
        }

        static void Card(HomeScreen home, Transform box, ShopPack p, int t, int i, float x, float y, float h)
        {
            const float line = 5f, w = CardW;            // the dark line runs around the window
            float ground = h - 162f;                     // upper edge of the floor
            var b = HomeUI.Btn(box, "card", null).TL(x, y, w, h + 5f);      // the button itself is the shadow under the card
            b.name = "pack " + p.type + " " + (i + 1);
            b.image.color = new Color(Ink.r, Ink.g, Ink.b, 0.3f);
            var win = HeroCard.Piece(b.transform, "card", Back[t], 1f).TL(line, line, w - 2f * line, h - 2f * line); win.name = "window";
            win.gameObject.AddComponent<Mask>();
            var light = HomeUI.Image(win.transform, "disc").TL(w / 2f - line - 118f, ground - line - 170f, 236f, 236f); light.color = new Color(1f, 1f, 1f, 0.1f);
            UI.Solid(win.transform, Floor[t]).TL(0, ground - line, w, h - ground);
            UI.Solid(win.transform, Edge[t]).TL(0, ground - line, w, 7);
            HeroCard.Piece(b.transform, "card_line", Ink, 1.25f).TL(1, 1, w - 2f, h - 2f);

            float k = Mathf.Min(1f, (h - 162f) / 212f);
            var pic = UI.Img(b.transform, Picture(t, i), false, "art").TL(w / 2f - FootX * k, ground + 20f - FootY * k, CellW * k, CellH * k);
            if (p == bought) Tw.Punch(pic.transform, 0.16f, 0.26f);
            HomeUI.Label(b.transform, UI.Num(p.amount), 52, Color.white).TL(0, h - 148f, w, 64);
            var price = HomeUI.Image(b.transform, "buy").TL(18, h - 88f, w - 36f, 72);
            HomeUI.Label(price.transform, p.price, 38, Color.white).Fill(8, 10, 8, 2);
            if (p.bonus > 0)
            {
                var tag = HomeUI.Image(b.transform, "tag").TL(w - 100f, -4, 104, 48); tag.name = "bonus"; tag.color = Bonus;
                UI.CenterPivot(tag.transform); tag.transform.localRotation = Quaternion.Euler(0, 0, -7f);
                HomeUI.Label(tag.transform, "+" + p.bonus + "%", 31, Color.white).Fill(0, 2, 0, 0);
            }
            b.onClick.AddListener(() => Buy(home, p, pic.transform));
        }

        static void Buy(HomeScreen home, ShopPack p, Transform from)
        {
            var r = new Reward(p.type, p.amount);
            var at = from.TransformPoint(((RectTransform)from).rect.center);      // the page is built again by the grant
            bought = p;
            home.HoldReward(r);
            Meta.Grant(r);
            Sfx.Play("reward");
            RewardFly.Play(home, r, at);
        }

        static Sprite Picture(int t, int i)
        {
            int n = t * PerType + i;
            if (art[n]) return art[n];
            var tex = Art.Tex("Shop/packs");
            float w = tex.width / (float)PerType, h = tex.height / 2f;
            return art[n] = Sprite.Create(tex, new Rect(i * w, (1 - t) * h, w, h), Vector2.one * 0.5f, 150f, 0, SpriteMeshType.FullRect);
        }
    }
}
