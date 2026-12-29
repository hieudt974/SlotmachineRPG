using System;
using System.Collections.Generic;
using UnityEngine;
using UnityEngine.UI;

namespace SB
{
    // One atlas (ArtSource/toon/build_ui.py home): icon cells of 200 px, 6 in a row, sliced plates below them. y from the top.
    internal static class HomeUI
    {
        static readonly Dictionary<string, Sprite> sprites = new Dictionary<string, Sprite>();

        static HomeUI()
        {
            var tex = Art.Tex("UI/home_atlas");
            void Add(string id, int x, int y, int w, int h, int border = 0, int bottom = 0, int left = 0)
            {
                var rect = new Rect(x, tex.height - y - h, w, h);
                sprites[id] = Sprite.Create(tex, rect, Vector2.one * .5f, 150, 0,
                    SpriteMeshType.FullRect, new Vector4(Mathf.Max(border, left), Mathf.Max(border, bottom), border, border));
            }
            string[] icons = { "energy", "gold", "diamond", "gear", "calendar", "skull_boss", "chest_closed", "patrol", "key", "helmet", "swords", "scroll", "check", "arrow", "dot", "bolt", "chevron", "shop" };
            for (int i = 0; i < icons.Length; i++) Add(icons[i], i % 6 * 200, i / 6 * 200, 200, 200);
            string[] plates = { "frame", "inset", "camp", "wave", "blue", "yellow" };      // blue: the big BATTLE button (it is yellow now)
            for (int i = 0; i < plates.Length; i++) Add(plates[i], 10 + i * 210, 620, 200, 200, 62);
            // the floating currencies: pill, round plate of the gear, line beside "CAMP 4"
            Add("pill", 10, 840, 120, 93, 40); Add("round", 150, 840, 120, 120); Add("dash", 290, 840, 108, 22);
            // thick plates with a high lower lip: BATTLE, the open tab, "Camp 7" (the last two with a gloss on the left); white, for shadows
            Add("fight", 10, 980, 240, 240, 80, 105); Add("tab", 270, 980, 240, 240, 80, 105, 105); Add("camp7", 530, 980, 240, 240, 80, 105, 105);
            Add("blob", 790, 980, 160, 160, 78);
            // the same thick plates: RANK UP, and one for a button that cannot be used now
            Add("fightGreen", 10, 1230, 240, 240, 80, 105); Add("fightGrey", 270, 1230, 240, 240, 80, 105);
            // hero cards: the signs of the roles, the filter "All", white pieces to tint (HeroCard), the button "Change", the arrow of a loss (PowerBubble)
            string[] badges = { "badge_t", "badge_a", "badge_s", "badge_all" };
            for (int i = 0; i < badges.Length; i++) Add(badges[i], 11 + i * 138, 1491, 126, 126);
            Add("card", 562, 1490, 112, 112, 44); Add("card_line", 685, 1491, 110, 110, 46); Add("card_edge", 807, 1493, 134, 134, 62); Add("tag", 960, 1490, 75, 75, 30); Add("disc", 1049, 1491, 126, 126);
            Add("change", 10, 1650, 160, 120, 58); Add("strip", 190, 1650, 282, 69); Add("down", 496, 1652, 120, 124);
            Add("buy", 640, 1650, 160, 108, 46, 50);      // the price in the Shop
        }

        public static Sprite Get(string id) => sprites[id];

        /// An icon as large as it is drawn: `size` canvas units for the 100 units of its drawing. (x, y): its middle, from the top of the parent.
        public static Image Icon(Transform parent, string id, float x, float y, float size)
        {
            float cell = size * 200f / (id == "chest_closed" || id == "patrol" || id == "helmet" ? 176f : id == "swords" ? 240f / 1.32f : id == "bolt" ? 160f : 186f);
            return Image(parent, id).TC(x, y - cell / 2f, cell, cell);
        }

        /// A black transparent shadow with round ends.
        public static Image Shadow(Transform parent, float alpha)
        {
            var image = Image(parent, "blob"); image.name = "shadow"; image.color = new Color(0f, 0f, 0f, alpha);
            return image;
        }

        /// A plain block whose corners have this radius (canvas units).
        public static Image Round(Transform parent, Color color, float radius, string name = "round")
        {
            var image = Image(parent, "blob"); image.name = name; image.color = color;
            image.pixelsPerUnitMultiplier = 52f / radius;
            return image;
        }

        /// The dark bar at the bottom of the screen, no frame: behind the tabs and behind the buttons of a sub menu.
        public static RectTransform Bar(Transform parent, string name, float height)
        {
            var root = UI.Rect(parent, name).BottomBar(0, height);
            UI.Solid(root, new Color32(27, 20, 32, 255), true).Fill();
            UI.Solid(root, SubBar.Backing).Fill(0, 0, 0, 7);
            return root;
        }

        public static Image Image(Transform parent, string id, bool block = false)
        {
            var image = UI.Img(parent, sprites[id], block, id);
            if (image.sprite.border != Vector4.zero) image.type = UnityEngine.UI.Image.Type.Sliced;
            else image.preserveAspect = true;
            return image;
        }

        public static Button Btn(Transform parent, string id, Action click)
        {
            var button = UI.Btn(parent, "panel_dark", null, click);
            var image = (Image)button.targetGraphic;
            image.sprite = sprites[id];
            return button;
        }

        public static GameObject Dot(Transform parent) =>
            Image(parent, "dot").TR(7, -6, 48, 48).gameObject;
        /// (x, y): its middle, from the top of the parent.
        public static GameObject Dot(Transform parent, float x, float y) =>
            Image(parent, "dot").TC(x, y - 33, 66, 66).gameObject;

        public static PixelLabel Label(Transform parent, string value, int size, Color? color = null,
            TextAnchor alignment = TextAnchor.MiddleCenter)
        {
            var label = UI.Label(parent, value, 1, color ?? new Color32(255, 246, 224, 255), alignment, true, true);
            label.face = "font_home"; label.size = size; label.wrap = false;
            return label;
        }
    }

    /// The bottom bar of a sub menu (hero detail, Change Team). It stands where the tab bar stands, with Back on the left.
    /// Its buttons are clearly lower than the bar (picked 2026-12-26, take B of ArtSource/toon/subbar_lab.py).
    internal static class SubBar
    {
        public const float H = HomeScreen.TabBarH;
        public static readonly Color Backing = new Color32(38, 43, 88, 255);

        /// safeBottom: canvas units the gesture bar takes, the bar reaches down behind it.
        public static RectTransform Make(Transform parent, float safeBottom)
        {
            return HomeUI.Bar(parent, "subBar", H + safeBottom);
        }

        public static Button Back(Transform bar, Action click)
        {
            var b = HomeUI.Btn(bar, "yellow", click).TL(32, 36, 124, 108);
            b.name = "back";
            HomeUI.Image(b.transform, "arrow").C(0, 4, 70, 70).transform.localScale = new Vector3(-1, 1, 1);
            return b;
        }
    }
}
