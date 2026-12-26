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
            void Add(string id, int x, int y, int w, int h, int border = 0)
            {
                var rect = new Rect(x, tex.height - y - h, w, h);
                sprites[id] = Sprite.Create(tex, rect, Vector2.one * .5f, 150, 0,
                    SpriteMeshType.FullRect, Vector4.one * border);
            }
            string[] icons = { "energy", "gold", "diamond", "gear", "calendar", "skull_boss", "chest_closed", "patrol", "key", "helmet", "swords", "scroll", "check", "arrow", "dot" };
            for (int i = 0; i < icons.Length; i++) Add(icons[i], i % 6 * 200, i / 6 * 200, 200, 200);
            string[] plates = { "frame", "inset", "camp", "wave", "blue", "yellow" };      // blue: the big BATTLE button (it is yellow now)
            for (int i = 0; i < plates.Length; i++) Add(plates[i], 10 + i * 210, 620, 200, 200, 62);
            // the floating currencies: pill, round plate of the gear, line beside "CAMP 4"
            Add("pill", 10, 840, 120, 93, 40); Add("round", 150, 840, 120, 120); Add("dash", 290, 840, 108, 22);
        }

        public static Sprite Plate(bool active) => sprites[active ? "frame" : "inset"];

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
        public static readonly Color Backing = new Color32(54, 61, 124, 255);

        /// safeBottom: canvas units the gesture bar takes, the bar reaches down behind it.
        public static RectTransform Make(Transform parent, float safeBottom)
        {
            var root = UI.Rect(parent, "subBar").BottomBar(0, H + safeBottom);
            UI.Solid(root, Backing, true).Fill();
            HomeUI.Image(root, "inset").Fill();
            return root;
        }

        public static Button Back(Transform bar, Action click)
        {
            var b = HomeUI.Btn(bar, "yellow", click).TL(32, 44, 124, 108);
            b.name = "back";
            HomeUI.Image(b.transform, "arrow").C(0, 4, 70, 70).transform.localScale = new Vector3(-1, 1, 1);
            return b;
        }
    }
}
