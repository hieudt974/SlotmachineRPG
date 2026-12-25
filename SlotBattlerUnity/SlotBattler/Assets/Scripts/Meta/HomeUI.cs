using System;
using System.Collections.Generic;
using UnityEngine;
using UnityEngine.UI;

namespace SB
{
    // Atlas coordinates are measured from the upper left. Slice the frames so that
    // their corner studs keep the same proportions on wide and square buttons.
    internal static class HomeUI
    {
        static readonly Dictionary<string, Sprite> sprites = new Dictionary<string, Sprite>();
        static readonly Color Ink = new Color32(39, 15, 18, 255);
        static Font font;

        static HomeUI()
        {
            var tex = Art.Tex("UI/home_atlas");
            tex.filterMode = FilterMode.Bilinear;
            void Add(string id, int x, int y, int w, int h, int border = 0)
            {
                var rect = new Rect(x, tex.height - y - h, w, h);
                sprites[id] = Sprite.Create(tex, rect, Vector2.one * .5f, 150, 0,
                    SpriteMeshType.FullRect, Vector4.one * border);
            }
            Add("energy", 116, 30, 168, 200);
            Add("gold", 378, 35, 189, 194);
            Add("diamond", 665, 45, 206, 180);
            Add("gear", 954, 34, 198, 194);
            Add("calendar", 104, 259, 191, 187);
            Add("skull_boss", 393, 259, 168, 194);
            Add("chest_closed", 658, 270, 208, 167);
            Add("patrol", 961, 254, 193, 192);
            Add("key", 108, 481, 185, 186);
            Add("helmet", 386, 477, 190, 201);
            Add("swords", 663, 489, 201, 184);
            Add("scroll", 959, 488, 192, 186);
            Add("check", 131, 718, 165, 139);
            Add("arrow", 400, 709, 170, 151);
            Add("dot", 687, 719, 139, 140);
            Add("leaf", 944, 697, 183, 177);
            Add("frame", 18, 884, 399, 163, 53);
            Add("inset", 423, 884, 405, 163, 46);
            Add("camp", 832, 884, 406, 163, 51);
            Add("blue", 16, 1063, 423, 174);
            Add("wave", 443, 1092, 418, 131, 63);
            Add("yellow", 863, 1092, 379, 131, 58);
        }

        public static Sprite Plate(bool active) => sprites[active ? "frame" : "inset"];

        public static Image Image(Transform parent, string id, bool block = false)
        {
            var image = UI.Img(parent, sprites[id], block, id);
            if (image.sprite.border != Vector4.zero) image.type = UnityEngine.UI.Image.Type.Sliced;
            else image.preserveAspect = id != "blue";
            return image;
        }

        public static Button Btn(Transform parent, string id, Action click)
        {
            var button = UI.Btn(parent, "panel_dark", null, click);
            var image = (Image)button.targetGraphic;
            image.sprite = sprites[id];
            if (id == "blue") image.type = UnityEngine.UI.Image.Type.Simple;
            return button;
        }

        public static GameObject Dot(Transform parent) =>
            Image(parent, "dot").TR(7, -6, 48, 48).gameObject;

        public static Text Label(Transform parent, string value, int size, Color? color = null,
            TextAnchor alignment = TextAnchor.MiddleCenter)
        {
            if (!font) font = Resources.Load<Font>("Art/Font/DejaVuSerifCondensed-Bold");
            var label = UI.Rect(parent, "label").gameObject.AddComponent<Text>();
            label.font = font;
            label.fontSize = label.resizeTextMaxSize = size;
            label.resizeTextMinSize = 15;
            label.resizeTextForBestFit = true;
            label.alignment = alignment;
            label.color = color ?? new Color32(255, 246, 224, 255);
            label.raycastTarget = false;
            label.text = value;
            // A second, smaller pass closes gaps along the thin serifs of large titles.
            if (size >= 50)
            {
                var inner = label.gameObject.AddComponent<Outline>();
                inner.effectColor = Ink;
                inner.effectDistance = new Vector2(1.5f, -1.5f);
            }
            var outline = label.gameObject.AddComponent<Outline>();
            outline.effectColor = Ink;
            outline.effectDistance = new Vector2(size * .046f, -size * .052f);
            return label;
        }
    }

    /// The bottom bar of a sub menu (hero detail, Change Team). It stands where the tab bar stands, with Back on the left.
    internal static class SubBar
    {
        public const float H = HomeScreen.TabBarH;
        public static readonly Color Backing = new Color32(42, 22, 29, 255);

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
            var b = HomeUI.Btn(bar, "yellow", click).TL(11, 9, 310, 182);
            b.name = "back";
            HomeUI.Image(b.transform, "arrow").C(-84, 2, 76, 76).transform.localScale = new Vector3(-1, 1, 1);
            HomeUI.Label(b.transform, "Back", 48).Fill(118, 6, 30, 0);
            return b;
        }
    }
}
