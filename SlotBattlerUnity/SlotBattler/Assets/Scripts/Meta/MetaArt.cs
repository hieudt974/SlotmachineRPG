using System.Collections.Generic;
using UnityEngine;
using UnityEngine.UI;

namespace SB
{
    [System.Serializable] public class MetaFrame { public int x, y, w, h, ox, oy; }

    /// One packed sheet entry. Frames are trimmed: (ox, oy) is where the drawn part sits inside the fw x fh cell, y from the top.
    [System.Serializable]
    public class MetaSheet
    {
        public string name, file;
        public int fw, fh;
        public float fps, px, py;      // pivot in the cell, y from the top
        public float tipX, tipY;       // weapon tip of an idle sheet
        public bool loop;
        public MetaFrame[] frames;
    }

    [System.Serializable] class MetaManifest { public MetaSheet[] sheets; }

    /// Art of the hero and summon screens: Resources/Art/Meta, listed in Art/meta_art.json
    /// (both written by Concept/HeroGacha_PA4_v01/src/export_unity.py).
    ///   idle/knight    128 px tall idle, 6 frames        hi/knight_1..4   showcase cut of each form, drawn at 2x
    ///   bust/knight    head and shoulders, 84 x 64       s/gold           small 14 px icons
    public static class MetaArt
    {
        static Dictionary<string, MetaSheet> sheets;
        static readonly Dictionary<string, Texture2D> tex = new Dictionary<string, Texture2D>();
        static readonly Dictionary<string, Sprite> crops = new Dictionary<string, Sprite>();

        public static MetaSheet Get(string name)
        {
            if (sheets == null)
            {
                sheets = new Dictionary<string, MetaSheet>();
                var ta = Resources.Load<TextAsset>("Art/meta_art");
                var m = ta ? JsonUtility.FromJson<MetaManifest>(ta.text) : null;
                if (m != null && m.sheets != null) foreach (var s in m.sheets) sheets[s.name] = s;
                else Debug.LogError("MetaArt: Art/meta_art.json is missing");
            }
            return sheets.TryGetValue(name, out var r) ? r : null;
        }

        public static Texture2D Tex(string file)
        {
            if (tex.TryGetValue(file, out var t) && t) return t;
            t = Resources.Load<Texture2D>("Art/Meta/" + file);
            if (t) { t.filterMode = FilterMode.Point; t.wrapMode = TextureWrapMode.Clamp; }
            else Debug.LogError("MetaArt: missing Art/Meta/" + file);
            tex[file] = t;
            return t;
        }

        /// The effect sheets of a summon are large and rarely shown: they leave memory when it is over.
        public static void Unload(params string[] files)
        {
            foreach (var f in files)
            {
                if (!tex.TryGetValue(f, out var t)) continue;
                tex.Remove(f);
                if (t) Resources.UnloadAsset(t);
            }
        }

        /// "hero_knight" -> "knight": the name used by the sheets.
        public static string Key(HeroDef d) => d.art.StartsWith("hero_") ? d.art.Substring(5) : d.art;

        /// Backdrop colour of each hero.
        public static Color Tint(HeroDef d)
        {
            switch (Key(d))
            {
                case "knight": case "mage": return Blue;
                case "bow": return Green;
                case "heal": return Amber;
                case "tink": return Rust;
                case "axe": return Crimson;
                case "blade": return Purple;
                case "hook": return Teal;
                case "necro": return Jade;
                case "luck": return Magenta;
                default: return Pal.Steel;
            }
        }
        static readonly Color Blue = Art.Hex("3f74cf"), Green = Art.Hex("4c9a4a"), Amber = Art.Hex("e0a83a"), Rust = Art.Hex("c46a35"), Crimson = Art.Hex("b8483f"),
            Purple = Art.Hex("7f55bd"), Teal = Art.Hex("2f8f95"), Jade = Art.Hex("3f9a6a"), Magenta = Art.Hex("a0479a");

        static readonly Color ShadeDark = new Color(14f / 255f, 16f / 255f, 32f / 255f), ShadeLight = new Color(1f, 241f / 255f, 200f / 255f);
        /// k below 0 goes towards night blue, above 0 towards warm white.
        public static Color Shade(Color c, float k) { var r = Color.Lerp(c, k < 0 ? ShadeDark : ShadeLight, Mathf.Abs(k)); r.a = 1f; return r; }

        // ---------------- uGUI pieces ----------------
        /// The part of a frame inside the window (cx, cy, cw, ch) of its cell, as an Image placed in `parent` at 3 canvas units
        /// per pixel; (x, y) is where the window's top left corner goes, in canvas units from the parent's top left.
        public static Image Window(Transform parent, string name, int frame, float x, float y, int cx, int cy, int cw, int ch)
        {
            var s = Get(name);
            var im = UI.Img(parent, null, false, name);
            if (s == null) { im.enabled = false; return im; }
            var f = s.frames[frame];
            int x0 = Mathf.Max(cx, f.ox), y0 = Mathf.Max(cy, f.oy), x1 = Mathf.Min(cx + cw, f.ox + f.w), y1 = Mathf.Min(cy + ch, f.oy + f.h);
            if (x1 <= x0 || y1 <= y0) { im.enabled = false; return im; }
            string k = name + "|" + frame + "|" + x0 + "," + y0 + "," + x1 + "," + y1;
            if (!crops.TryGetValue(k, out var sp) || !sp)
            {
                var t = Tex(s.file);
                sp = Sprite.Create(t, new Rect(f.x + x0 - f.ox, t.height - (f.y + y1 - f.oy), x1 - x0, y1 - y0), new Vector2(0.5f, 0.5f), Art.UI_PPU, 0, SpriteMeshType.FullRect);
                crops[k] = sp;
            }
            im.sprite = sp;
            im.TL(x + (x0 - cx) * 3f, y + (y0 - cy) * 3f, (x1 - x0) * 3f, (y1 - y0) * 3f);
            return im;
        }

        /// Small 14 px icon in a 42 x 42 box; place the box like any other widget.
        public static RectTransform Small(Transform parent, string icon, Color? tint = null)
        {
            var box = UI.Rect(parent, icon);
            box.sizeDelta = new Vector2(42f, 42f);
            var s = Get("s/" + icon);
            if (s == null) { UI.Icon(box, icon, 42f).C(0, 0, 42, 42); return box; }
            var im = Window(box, s.name, 0, 0f, 0f, 0, 0, s.fw, s.fh);
            if (tint.HasValue) im.color = tint.Value;
            return box;
        }

        /// Small icon + text on one line, sized for MetaUi.Row.
        public static RectTransform Chip(Transform parent, string icon, string text, Color col, int scale = 3)
        {
            var root = UI.Rect(parent, "chip");
            Small(root, icon).LC(0, 0, 42, 42);
            var l = UI.Label(root, text, scale, col, TextAnchor.MiddleLeft, true, true);
            l.wrap = false;
            float w = l.PreferredWidth() + 6f;
            l.LC(48f, 0, w, 48f);
            root.sizeDelta = new Vector2(48f + w, 48f);
            return root;
        }

        /// The Souls of one hero: the soul flame with that hero's head in it. Every hero needs their own.
        public static RectTransform SoulIcon(Transform parent, HeroDef d, float size = 84f)
        {
            var box = UI.Rect(parent, "soul_" + Key(d));
            box.sizeDelta = new Vector2(size, size);
            float k = size / 84f;
            UI.Img(box, Art.Icon("soul")).C(0, 0, size, size);
            UI.Img(box, Art.Symbol(d)).C(0, -12f * k, 54f * k, 54f * k);
            return box;
        }

        /// SoulIcon + text on one line, sized for MetaUi.Row.
        public static RectTransform SoulChip(Transform parent, HeroDef d, string text, Color col)
        {
            var root = UI.Rect(parent, "chip");
            SoulIcon(root, d).LC(0, 0, 84, 84);
            var l = UI.Label(root, text, 3, col, TextAnchor.MiddleLeft, true, true);
            l.wrap = false;
            float w = l.PreferredWidth() + 6f;
            l.LC(84f, 0, w, 48f);
            root.sizeDelta = new Vector2(84f + w, 84f);
            return root;
        }

        // white shapes with an ink outline for coloured plates; # white, o ink
        static readonly string[] ArrowGlyph = {
            "....ooo....", "...oo#oo...", "..oo###oo..", ".oo#####oo.", "oo#######oo", "o#########o",
            "oooo###oooo", "...o###o...", "...o###o...", "...o###o...", "...ooooo..." };
        static readonly string[] StarGlyph = {
            "......o......", ".....o#o.....", "....o###o....", "oooo#####oooo", "o###########o", ".o#########o.",
            "..o#######o..", "..o#######o..", ".o####o####o.", ".o##oo.oo##o.", ".ooo.....ooo." };

        /// White up arrow, or a white star, at 3 canvas units per pixel.
        public static Image Glyph(Transform parent, bool star)
        {
            string key = star ? "glyph|star" : "glyph|arrow";
            var rows = star ? StarGlyph : ArrowGlyph;
            int w = rows[0].Length, h = rows.Length;
            if (!crops.TryGetValue(key, out var sp) || !sp)
            {
                var t = new Texture2D(w, h, TextureFormat.RGBA32, false) { name = key, filterMode = FilterMode.Point, wrapMode = TextureWrapMode.Clamp };
                for (int y = 0; y < h; y++)
                    for (int x = 0; x < w; x++)
                        t.SetPixel(x, h - 1 - y, rows[y][x] == '#' ? Color.white : rows[y][x] == 'o' ? Pal.Ink : Color.clear);
                t.Apply();
                crops[key] = sp = Sprite.Create(t, new Rect(0, 0, w, h), new Vector2(0.5f, 0.5f), Art.UI_PPU, 0, SpriteMeshType.FullRect);
            }
            var im = UI.Img(parent, sp, false, key);
            im.RT().sizeDelta = new Vector2(w * 3f, h * 3f);
            return im;
        }

        /// Star tier icon for a star count: 1-5 silver, 6-10 gold, 11+ platinum.
        public static string StarIcon(int star) => star <= 5 ? "star_silver" : star <= 10 ? "star_gold" : "star_plat";
        public static int StarsInTier(int star) => star <= 0 ? 0 : star - Mathf.Min(2, (star - 1) / 5) * 5;
    }
}
