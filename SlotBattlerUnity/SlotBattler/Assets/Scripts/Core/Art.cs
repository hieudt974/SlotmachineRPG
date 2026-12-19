using System.Collections.Generic;
using UnityEngine;

namespace SB
{
    public class VfxDef
    {
        public string key;
        public Sprite[] frames;
        public float fps = 15f;
        public bool loop;
    }

    [System.Serializable]
    class VfxItem
    {
        public string key, file;
        public int cols, rows, frames, fw, fh;
        public float fps;
        public bool loop;
        public float pivotX = 0.5f, pivotY = 0.5f;
    }

    [System.Serializable]
    class VfxManifest { public VfxItem[] items; }

    /// Loads pixel art from Resources/Art and slices it at runtime. Missing files fall back to
    /// generated placeholders so the game always runs.
    public static class Art
    {
        public const float PPU = 16f;     // world: 16 px = 1 tile
        public const float UI_PPU = 20f;  // UI: 1 art px = 5 canvas units

        static readonly Dictionary<string, Texture2D> texCache = new Dictionary<string, Texture2D>();
        static readonly Dictionary<string, Sprite> spriteCache = new Dictionary<string, Sprite>();
        static readonly Dictionary<string, Sprite[]> unitCache = new Dictionary<string, Sprite[]>();
        static Dictionary<string, VfxDef> vfx;
        static Texture2D white, placeholder;
        static Sprite whiteSprite, whiteUI;
        static Material spriteMat;

        static readonly Dictionary<string, int> borders = new Dictionary<string, int>
        {
            { "bar_bg", 2 }, { "bar_fill_white", 1 }, { "card_rare", 8 }, { "card_epic", 8 }, { "card_legendary", 8 },
            { "badge_red", 0 }, { "slot_frame", 0 }, { "slot_lever_up", 0 }, { "slot_lever_down", 0 }, { "slot_joker", 0 },
            { "slot_lock", 0 }, { "slot_arrow", 0 }, { "slot_line", 0 },
        };

        public static Material SpriteMaterial
        {
            get
            {
                if (!spriteMat)
                {
                    var sh = Resources.Load<Shader>("Shaders/SBSprite");
                    if (!sh) sh = Shader.Find("Sprites/Default");
                    spriteMat = new Material(sh);
                }
                return spriteMat;
            }
        }

        static readonly Dictionary<Texture, Material> texMats = new Dictionary<Texture, Material>();

        /// One material per texture, with the texture also set on the material itself. World sprites that share a
        /// single material were merged into one draw call with the wrong texture (stars drawn as white squares next
        /// to the HP bars), so every texture gets its own instance; sprites of one sheet still batch together.
        public static Material MatFor(Sprite s)
        {
            Texture t = s ? s.texture : White;
            if (!texMats.TryGetValue(t, out var m) || !m)
            {
                m = new Material(SpriteMaterial) { name = "SB_" + t.name, mainTexture = t };
                texMats[t] = m;
            }
            return m;
        }

        /// Assign a sprite together with its material.
        public static void Set(this SpriteRenderer sr, Sprite s) { sr.sprite = s; sr.sharedMaterial = MatFor(s); }

        public static Texture2D White
        {
            get
            {
                if (!white)
                {
                    white = new Texture2D(4, 4, TextureFormat.RGBA32, false) { filterMode = FilterMode.Point };
                    var px = new Color32[16];
                    for (int i = 0; i < 16; i++) px[i] = new Color32(255, 255, 255, 255);
                    white.SetPixels32(px); white.Apply();
                }
                return white;
            }
        }

        /// 1x1 world unit white square, pivot centre.
        public static Sprite WhiteSprite => whiteSprite ? whiteSprite : (whiteSprite = Sprite.Create(White, new Rect(0, 0, 4, 4), new Vector2(0.5f, 0.5f), 4f));
        public static Sprite WhiteUI => whiteUI ? whiteUI : (whiteUI = Sprite.Create(White, new Rect(0, 0, 4, 4), new Vector2(0.5f, 0.5f), 100f));

        static Texture2D Placeholder
        {
            get
            {
                if (!placeholder)
                {
                    placeholder = new Texture2D(16, 16, TextureFormat.RGBA32, false) { filterMode = FilterMode.Point };
                    var px = new Color32[256];
                    for (int y = 0; y < 16; y++)
                        for (int x = 0; x < 16; x++)
                        {
                            bool edge = x == 0 || y == 0 || x == 15 || y == 15;
                            px[y * 16 + x] = edge ? new Color32(24, 20, 37, 255) : new Color32(200, 200, 210, 255);
                        }
                    placeholder.SetPixels32(px); placeholder.Apply();
                }
                return placeholder;
            }
        }

        static Texture2D RawTex(string path)
        {
            if (!texCache.TryGetValue(path, out var t))
            {
                t = Resources.Load<Texture2D>("Art/" + path);
                if (t) { t.filterMode = FilterMode.Point; t.wrapMode = TextureWrapMode.Clamp; }
                texCache[path] = t;
            }
            return t;
        }

        public static bool Has(string path) => RawTex(path) != null;
        public static Texture2D Tex(string path) { var t = RawTex(path); return t ? t : Placeholder; }

        /// World sprite (16 ppu). pivot in 0..1.
        public static Sprite World(string path, float pivotX = 0.5f, float pivotY = 0.5f)
        {
            string k = "w:" + path + pivotX + "," + pivotY;
            if (!spriteCache.TryGetValue(k, out var s))
            {
                var t = Tex(path);
                s = Sprite.Create(t, new Rect(0, 0, t.width, t.height), new Vector2(pivotX, pivotY), PPU, 0, SpriteMeshType.FullRect);
                spriteCache[k] = s;
            }
            return s;
        }

        /// UI sprite. border &lt; 0 = use the default table (6 px for panels/buttons).
        public static Sprite UI(string name, int border = -1)
        {
            string k = "u:" + name;
            if (!spriteCache.TryGetValue(k, out var s))
            {
                var t = Tex("UI/" + name);
                if (border < 0) border = borders.TryGetValue(name, out var b) ? b : 6;
                border = Mathf.Min(border, Mathf.Min(t.width, t.height) / 2 - 1);
                if (border < 0) border = 0;
                s = Sprite.Create(t, new Rect(0, 0, t.width, t.height), new Vector2(0.5f, 0.5f), UI_PPU, 0, SpriteMeshType.FullRect,
                    new Vector4(border, border, border, border));
                spriteCache[k] = s;
            }
            return s;
        }

        static Sprite Flat(string path)
        {
            string k = "f:" + path;
            if (!spriteCache.TryGetValue(k, out var s))
            {
                var t = Tex(path);
                s = Sprite.Create(t, new Rect(0, 0, t.width, t.height), new Vector2(0.5f, 0.5f), UI_PPU, 0, SpriteMeshType.FullRect);
                spriteCache[k] = s;
            }
            return s;
        }

        public static Sprite Icon(string name) => Flat("Icons/" + name);
        public static Sprite Card(string id) => Has("Cards/" + id) ? Flat("Cards/" + id) : Flat("Cards/card_generic");
        public static Sprite Bg(string name) => Flat("Bg/" + name);

        /// 9 frames: 0-1 idle, 2-5 walk, 6-8 attack. Pivot bottom-centre (1 px margin).
        public static Sprite[] UnitFrames(string id)
        {
            if (unitCache.TryGetValue(id, out var arr)) return arr;
            arr = new Sprite[9];
            var t = RawTex("Units/" + id);
            if (t)
            {
                int cell = t.height;
                int n = Mathf.Max(1, t.width / cell);
                for (int i = 0; i < 9; i++)
                {
                    int f = Mathf.Min(i, n - 1);
                    arr[i] = Sprite.Create(t, new Rect(f * cell, 0, cell, cell), new Vector2(0.5f, 1f / cell), PPU, 0, SpriteMeshType.FullRect);
                }
            }
            else
            {
                // placeholder: coloured block so different units can be told apart
                var tex = new Texture2D(32, 32, TextureFormat.RGBA32, false) { filterMode = FilterMode.Point };
                var rnd = new System.Random(id.GetHashCode());
                var col = Color.HSVToRGB((float)rnd.NextDouble(), 0.6f, 0.9f);
                var px = new Color32[32 * 32];
                for (int y = 0; y < 32; y++)
                    for (int x = 0; x < 32; x++)
                    {
                        bool body = x >= 9 && x <= 22 && y >= 1 && y <= 22;
                        bool edge = body && (x == 9 || x == 22 || y == 1 || y == 22);
                        bool eye = (x == 17 || x == 20) && (y == 16 || y == 17);
                        px[y * 32 + x] = !body ? new Color32(0, 0, 0, 0) : (edge || eye) ? new Color32(24, 20, 37, 255) : (Color32)col;
                    }
                tex.SetPixels32(px); tex.Apply();
                var sp = Sprite.Create(tex, new Rect(0, 0, 32, 32), new Vector2(0.5f, 1f / 32f), PPU, 0, SpriteMeshType.FullRect);
                for (int i = 0; i < 9; i++) arr[i] = sp;
            }
            unitCache[id] = arr;
            return arr;
        }

        /// Size in px of one unit cell (32 or 48).
        public static int UnitCell(string id)
        {
            var t = RawTex("Units/" + id);
            return t ? t.height : 32;
        }

        /// Idle frame 0 as a UI sprite (portraits, slot symbols).
        public static Sprite UnitIcon(string id)
        {
            string k = "ui:" + id;
            if (!spriteCache.TryGetValue(k, out var s))
            {
                var fr = UnitFrames(id)[0];
                s = Sprite.Create(fr.texture, fr.rect, new Vector2(0.5f, 0.5f), UI_PPU, 0, SpriteMeshType.FullRect);
                spriteCache[k] = s;
            }
            return s;
        }

        public static VfxDef Vfx(string key)
        {
            if (vfx == null)
            {
                vfx = new Dictionary<string, VfxDef>();
                var ta = Resources.Load<TextAsset>("Art/vfx");
                if (ta)
                {
                    VfxManifest m = null;
                    try { m = JsonUtility.FromJson<VfxManifest>(ta.text); } catch (System.Exception e) { Debug.LogWarning("vfx.json: " + e.Message); }
                    if (m != null && m.items != null)
                        foreach (var it in m.items)
                        {
                            var t = RawTex("Vfx/" + it.file);
                            if (!t || it.fw <= 0 || it.fh <= 0) continue;
                            int cols = Mathf.Max(1, it.cols);
                            var d = new VfxDef { key = it.key, fps = it.fps > 0 ? it.fps : 15f, loop = it.loop };
                            var list = new List<Sprite>();
                            for (int i = 0; i < it.frames; i++)
                            {
                                int cx = i % cols, cy = i / cols;
                                float x = cx * it.fw, y = t.height - (cy + 1) * it.fh;
                                if (x + it.fw > t.width || y < 0) break;
                                list.Add(Sprite.Create(t, new Rect(x, y, it.fw, it.fh), new Vector2(it.pivotX, it.pivotY), PPU, 0, SpriteMeshType.FullRect));
                            }
                            if (list.Count == 0) continue;
                            d.frames = list.ToArray();
                            vfx[it.key] = d;
                        }
                }
            }
            return vfx.TryGetValue(key, out var def) ? def : null;
        }

        public static Color Hex(string hex)
        {
            if (hex.StartsWith("#")) hex = hex.Substring(1);
            int v = System.Convert.ToInt32(hex.Substring(0, 6), 16);
            return new Color(((v >> 16) & 255) / 255f, ((v >> 8) & 255) / 255f, (v & 255) / 255f, 1f);
        }
    }

    /// Shared palette (ENDESGA-32 picks).
    public static class Pal
    {
        public static readonly Color Ink = Art.Hex("181425");
        public static readonly Color Navy = Art.Hex("262b44");
        public static readonly Color Slate = Art.Hex("3a4466");
        public static readonly Color Steel = Art.Hex("5a6988");
        public static readonly Color Grey = Art.Hex("8b9bb4");
        public static readonly Color Light = Art.Hex("c0cbdc");
        public static readonly Color White = Color.white;
        public static readonly Color Cream = Art.Hex("ead4aa");
        public static readonly Color Gold = Art.Hex("feae34");
        public static readonly Color Yellow = Art.Hex("fee761");
        public static readonly Color Orange = Art.Hex("f77622");
        public static readonly Color Red = Art.Hex("e43b44");
        public static readonly Color DarkRed = Art.Hex("a22633");
        public static readonly Color Green = Art.Hex("63c74d");
        public static readonly Color DarkGreen = Art.Hex("3e8948");
        public static readonly Color Blue = Art.Hex("0099db");
        public static readonly Color Cyan = Art.Hex("2ce8f5");
        public static readonly Color Purple = Art.Hex("b55088");
        public static readonly Color Violet = Art.Hex("68386c");
        public static readonly Color Brown = Art.Hex("733e39");
        public static readonly Color Pink = Art.Hex("f6757a");
    }
}
