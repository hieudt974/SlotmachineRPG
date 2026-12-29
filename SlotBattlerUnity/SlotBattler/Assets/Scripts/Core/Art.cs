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
        public float radius;      // > 0: shows a damage area. World units from the pivot (its middle) to the edge at scale 1
    }

    [System.Serializable]
    class VfxItem
    {
        public string key, file;
        public int cols, rows, frames, fw, fh;
        public float fps;
        public bool loop;
        public float pivotX = 0.5f, pivotY = 0.5f, radius;
        public int k = 1;               // texels per logical pixel
        public int[] rects;             // 6 per frame: x, y, w, h in the sheet (y from the top), ox, oy in the fw x fh cell
    }

    [System.Serializable]
    class VfxManifest { public VfxItem[] items; }

    /// Frames and measurements of one unit. World sprites have their pivot on the feet.
    public class UnitArt
    {
        public Sprite[] idle, walk, attack;
        /// Skills with frames of their own, by the name they have in units.json (UnitItem.Own).
        public readonly Dictionary<string, Sprite[]> own = new Dictionary<string, Sprite[]>();
        public Sprite[] Own(string clip) => clip != null && own.TryGetValue(clip, out var s) ? s : null;
        public Sprite[] icon;          // idle frames, square, UI pixels per unit
        public float idleFps, walkFps;
        public float topWorld;         // head top above the feet, world units, before scale
        public float halfWidth;        // half the body width, world units, before scale
        public float scale = 1f;       // extra draw scale (elites, bosses, small source art)
        public bool big;               // elite / boss size class: wider bars and shadow
        public bool ownShadow;         // the sheet already draws a ground shadow
        public bool front;             // seen from the front (bosses): never mirrored
        /// Bosses: the frames of the skill. Those before skillHit are the wind-up and fill the cast time, the others play when it goes off.
        public Sprite[] skill;
        public int skillHit;
        public float[] skillEnd;       // when each frame ends, in seconds, counted from the start of its half

        public Sprite SkillWindup(float k)
        {
            float t = Mathf.Clamp01(k) * skillEnd[skillHit - 1];
            int i = 0; while (i < skillHit - 1 && t >= skillEnd[i]) i++;
            return skill[i];
        }
        /// Null once the clip is over.
        public Sprite SkillRelease(float t)
        {
            for (int i = skillHit; i < skill.Length; i++) if (t < skillEnd[i]) return skill[i];
            return null;
        }
        public int iconPx;             // icon side in source pixels
        public Rect iconContent = new Rect(0, 0, 1, 1);   // drawn part of the icon, fractions of the side, y from the top
        public Vector2 iconFoot = new Vector2(0.5f, 1f);  // the ground under the feet, same units: what a hero holds or wears may hang lower
    }

    [System.Serializable]
    class UnitAnim { public int start, count, hit; public float fps; public int[] ms; }

    [System.Serializable]
    class UnitItem
    {
        public string id;
        public bool big, front;
        public int fw, fh, cols, icon, iconK = 1;
        public int[] rects;             // like VfxItem.rects
        public int[] iconBox;
        public float[] iconFoot;
        public float ppu = 16f, scale = 1f, pivotX = 0.5f, pivotY = 0f, topPx, halfWidthPx;
        public UnitAnim idle, walk, attack, skill, shieldBash, powerShot, whirl, sunCall, skyShot, dance, cast, seaCall;
        public IEnumerable<(string name, UnitAnim clip)> Own()
        {
            foreach (var c in new[] { ("shieldBash", shieldBash), ("powerShot", powerShot), ("whirl", whirl), ("sunCall", sunCall), ("skyShot", skyShot), ("dance", dance), ("cast", cast), ("seaCall", seaCall) }) if (c.Item2?.count > 0) yield return c;
        }
    }

    [System.Serializable]
    class UnitManifest { public UnitItem[] items; }

    /// Loads the art from Resources/Art and slices it at runtime. Missing files fall back to
    /// generated placeholders so the game always runs.
    public static class Art
    {
        /// Sizes in code are logical pixels: 1 is 3 canvas units, 80 canvas units are 1 tile. The files hold K texels for each of them
        /// (ArtSource/toon/kit.py has the same number), so a texture is sharp on a screen 1080 wide.
        public const int K = 3;
        const float LogicalPPU = 80f / 3f, LogicalUI = 100f / 3f;
        public const float PPU = LogicalPPU * K, UI_PPU = LogicalUI * K;
        /// Logical pixels per tile of the effect sheets.
        public const float VFX_PPU = 16f;

        static readonly Dictionary<Texture, float> density = new Dictionary<Texture, float>();
        /// Texels per logical pixel of a texture. K unless its sheet says otherwise.
        public static float Density(Texture t) => t && density.TryGetValue(t, out var d) ? d : K;
        public static void SetDensity(Texture t, float d) { if (t) density[t] = d; }

        /// Frame i of a packed sheet. Frames are trimmed, the pivot stays where it was in the full cell.
        static Sprite Packed(Texture2D t, int[] r, int i, int fw, int fh, float pivotX, float pivotY, float ppu)
        {
            int o = i * 6; float w = r[o + 2], h = r[o + 3];
            var pivot = new Vector2((pivotX * fw - r[o + 4]) / w, (pivotY * fh - (fh - r[o + 5] - h)) / h);
            return Sprite.Create(t, new Rect(r[o], t.height - r[o + 1] - h, w, h), pivot, ppu, 0, SpriteMeshType.FullRect);
        }

        static readonly Dictionary<string, Texture2D> texCache = new Dictionary<string, Texture2D>();
        static readonly Dictionary<string, Sprite> spriteCache = new Dictionary<string, Sprite>();
        static readonly Dictionary<string, Sprite[]> unitCache = new Dictionary<string, Sprite[]>();
        static readonly Dictionary<string, UnitArt> unitArt = new Dictionary<string, UnitArt>();
        static Dictionary<string, VfxDef> vfx;
        static Texture2D white, placeholder;
        static Sprite whiteSprite, whiteUI;
        static Material spriteMat;

        /// Nine-slice borders (logical px). Everything not listed here uses 12.
        static readonly Dictionary<string, int> borders = new Dictionary<string, int>
        {
            { "bar_bg", 8 }, { "bar_fill_white", 5 }, { "round_white", 7 }, { "badge_red", 0 }, { "slot_frame", 0 }, { "slot_lever_up", 0 }, { "slot_lever_down", 0 },
            { "slot_joker", 0 }, { "slot_arrow", 0 }, { "slot_cell", 0 }, { "slot_cell_hit", 0 }, { "slot_cell_bomb", 0 },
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

        static readonly Dictionary<Texture, Material> outlineMats = new Dictionary<Texture, Material>();

        /// Material of the hero in the player's hand: the same sprite with an outline (_Outline), without its painted ground shadow.
        public static Material OutlineMatFor(Sprite s)
        {
            var sh = Resources.Load<Shader>("Shaders/SBSpriteOutline");
            if (!sh || !s) return MatFor(s);
            if (!outlineMats.TryGetValue(s.texture, out var m) || !m)
                outlineMats[s.texture] = m = new Material(sh) { name = "SB_outline_" + s.texture.name, mainTexture = s.texture };
            return m;
        }

        static Material greyUI;
        /// Material of a UI Image drawn without its colours.
        public static Material GreyUI
        {
            get
            {
                if (!greyUI) greyUI = new Material(Resources.Load<Shader>("Shaders/SBGreyUI"));
                return greyUI;
            }
        }

        /// Assign a sprite together with its material.
        public static void Set(this SpriteRenderer sr, Sprite s) { sr.sprite = s; sr.sharedMaterial = MatFor(s); }

        static Sprite teamRing;
        /// Flat ring under the feet in battle, drawn white and tinted by team: 32 x 14 px, solid edge over a faint fill.
        public static Sprite TeamRing
        {
            get
            {
                if (teamRing) return teamRing;
                const int w = 32 * K, h = 14 * K;
                var t = new Texture2D(w, h, TextureFormat.RGBA32, false) { name = "team_ring", filterMode = FilterMode.Bilinear, wrapMode = TextureWrapMode.Clamp };
                var px = new Color32[w * h];
                // how far (x, y) lies inside the ellipse that is m texels smaller, in texels, 0..1 for a soft edge
                float In(int x, int y, float m)
                {
                    float rx = w * 0.5f - m, ry = h * 0.5f - m, a = (x + 0.5f - w * 0.5f) / rx, b = (y + 0.5f - h * 0.5f) / ry;
                    return Mathf.Clamp01((1f - Mathf.Sqrt(a * a + b * b)) * ry);
                }
                for (int y = 0; y < h; y++)
                    for (int x = 0; x < w; x++)
                        px[y * w + x] = new Color32(255, 255, 255, (byte)(In(x, y, 1f) * Mathf.Lerp(235f, 64f, In(x, y, 5f))));
                t.SetPixels32(px); t.Apply();
                return teamRing = Sprite.Create(t, new Rect(0, 0, w, h), new Vector2(0.5f, 0.5f), PPU, 0, SpriteMeshType.FullRect);
            }
        }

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

        static Sprite roundBar;
        /// White bar with round ends for the world: draw it sliced and set its size.
        public static Sprite RoundBar
        {
            get
            {
                if (roundBar) return roundBar;
                var t = Tex("UI/round_white"); float b = Mathf.Min(7 * K, t.width / 2 - 1);
                return roundBar = Sprite.Create(t, new Rect(0, 0, t.width, t.height), new Vector2(0.5f, 0.5f), 240f, 0, SpriteMeshType.FullRect, new Vector4(b, b, b, b));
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
                if (t) { t.filterMode = FilterMode.Bilinear; t.wrapMode = TextureWrapMode.Clamp; }
                texCache[path] = t;
            }
            return t;
        }

        public static bool Has(string path) => RawTex(path) != null;
        public static Texture2D Tex(string path) { var t = RawTex(path); return t ? t : Placeholder; }

        /// World sprite. pivot in 0..1.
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

        /// UI sprite. border &lt; 0 = use the default table.
        public static Sprite UI(string name, int border = -1)
        {
            string k = "u:" + name;
            if (!spriteCache.TryGetValue(k, out var s))
            {
                var t = Tex("UI/" + name);
                if (border < 0) border = borders.TryGetValue(name, out var b) ? b : 12;
                border = Mathf.Min(border * K, Mathf.Min(t.width, t.height) / 2 - 1);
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
        public static Sprite Card(string id) { var c = Db.Card(id); string a = c != null ? c.art : id; return Has("Cards/" + a) ? Flat("Cards/" + a) : Flat("Cards/card_generic"); }
        public static Sprite Skill(string id) => Flat("Skills/" + id);
        /// Slot symbol of a hero (54 x 54): the whole head with the face in the middle, the same for all four forms. Drawn by ArtSource/toon/build_units.py.
        public static Sprite Symbol(HeroDef d)
        {
            if (Has("Slot/" + d.art)) return Flat("Slot/" + d.art);
            Debug.LogError("Missing slot symbol Art/Slot/" + d.art + ".png: run ArtSource/toon/build_units.py");
            return Face(d.sprite);
        }
        /// A shard of a hero (40 x 40): the puzzle piece with the face. Icon("shard") is the one that belongs to nobody. Drawn by ArtSource/toon/build_ui.py.
        public static Sprite Shard(HeroDef d) => Has("Icons/shard_" + MetaArt.Key(d)) ? Icon("shard_" + MetaArt.Key(d)) : Icon("shard");
        /// Head and shoulders of a hero form (48 x 48): small portraits.
        public static Sprite Face(string spriteId) => Has("Units/" + spriteId + "_face") ? Flat("Units/" + spriteId + "_face") : UnitIcon(spriteId);
        /// Close-up of a hero on his card (73 x 76, transparent), one for all forms. Null when it is not drawn. Drawn by ArtSource/toon/build_portraits.py.
        public static Sprite HeroCard(HeroDef d) => Has("Portraits/" + d.art) ? Flat("Portraits/" + d.art) : null;
        /// Rays and floor laid over the colour of the card, behind the close-up.
        /// Shadow of a hero who is not in the game yet, i from 0 (ArtSource/toon/soon_art.py).
        public static Sprite HeroSoon(int i) => Flat("Portraits/soon_" + (i + 1).ToString("00"));
        public static Sprite HeroCardLight => Flat("Portraits/light");
        public static Sprite Bg(string name) => Flat("Bg/" + name);

        static Dictionary<string, UnitItem> unitManifest;

        /// Animated unit art, listed in Resources/Art/units.json (built by ArtSource/toon/build_units.py). Every hero form
        /// is a unit of its own (hero_knight_f1 .. f4). A missing unit falls back to a coloured block.
        public static UnitArt Unit(string id)
        {
            if (unitArt.TryGetValue(id, out var ua)) return ua;
            if (unitManifest == null)
            {
                unitManifest = new Dictionary<string, UnitItem>();
                var ta = Resources.Load<TextAsset>("Art/units");
                if (ta)
                {
                    UnitManifest m = null;
                    try { m = JsonUtility.FromJson<UnitManifest>(ta.text); } catch (System.Exception e) { Debug.LogWarning("units.json: " + e.Message); }
                    if (m != null && m.items != null) foreach (var it in m.items) unitManifest[it.id] = it;
                }
            }
            var t = RawTex("Units/" + id);
            var icon = RawTex("Units/" + id + "_icon");
            if (t && icon && unitManifest.TryGetValue(id, out var u) && u.fw > 0 && u.fh > 0)
            {
                Sprite[] Run(UnitAnim a)
                {
                    var s = new Sprite[Mathf.Max(1, a.count)];
                    for (int i = 0; i < s.Length; i++)
                    {
                        int k = a.start + Mathf.Min(i, Mathf.Max(0, a.count - 1));
                        if (u.rects != null && u.rects.Length >= k * 6 + 6) { s[i] = Packed(t, u.rects, k, u.fw, u.fh, u.pivotX, u.pivotY, u.ppu); continue; }
                        int cx = k % u.cols, cy = k / u.cols;
                        s[i] = Sprite.Create(t, new Rect(cx * u.fw, t.height - (cy + 1) * u.fh, u.fw, u.fh), new Vector2(u.pivotX, u.pivotY), u.ppu, 0, SpriteMeshType.FullRect);
                    }
                    return s;
                }
                int side = u.icon * u.iconK, n = Mathf.Max(1, icon.width / Mathf.Max(1, side));
                var ic = new Sprite[n];
                SetDensity(icon, u.iconK);
                for (int i = 0; i < n; i++)
                    ic[i] = Sprite.Create(icon, new Rect(i * side, 0, side, icon.height), new Vector2(0.5f, 0.5f), LogicalUI * u.iconK, 0, SpriteMeshType.FullRect);
                ua = new UnitArt
                {
                    idle = Run(u.idle), walk = Run(u.walk), attack = Run(u.attack), icon = ic,
                    idleFps = u.idle.fps > 0 ? u.idle.fps : 8f, walkFps = u.walk.fps > 0 ? u.walk.fps : 10f,
                    scale = u.scale > 0 ? u.scale : 1f, big = u.big, front = u.front, ownShadow = true, iconPx = u.icon,
                    topWorld = u.topPx / u.ppu, halfWidth = u.halfWidthPx / u.ppu,
                };
                foreach (var c in u.Own()) ua.own[c.name] = Run(c.clip);
                var sk = u.skill;
                if (sk != null && sk.count > 0 && sk.hit > 0 && sk.hit < sk.count && sk.ms != null && sk.ms.Length == sk.count)
                {
                    ua.skill = Run(sk); ua.skillHit = sk.hit; ua.skillEnd = new float[sk.count];
                    float at = 0;
                    for (int i = 0; i < sk.count; i++) { if (i == sk.hit) at = 0; at += sk.ms[i] * 0.001f; ua.skillEnd[i] = at; }
                }
                if (u.iconBox != null && u.iconBox.Length == 4 && u.icon > 0)
                {
                    float k = 1f / u.icon;
                    ua.iconContent = new Rect(u.iconBox[0] * k, u.iconBox[1] * k, (u.iconBox[2] - u.iconBox[0]) * k, (u.iconBox[3] - u.iconBox[1]) * k);
                    ua.iconFoot = u.iconFoot != null && u.iconFoot.Length == 2 ? new Vector2(u.iconFoot[0] * k, u.iconFoot[1] * k) : new Vector2(ua.iconContent.center.x, ua.iconContent.yMax);
                }
            }
            else
            {
                var fr = UnitFrames(id);
                int cell = UnitCell(id);
                var ic = new Sprite[2];
                for (int i = 0; i < 2; i++) ic[i] = Sprite.Create(fr[i].texture, fr[i].rect, new Vector2(0.5f, 0.5f), UI_PPU, 0, SpriteMeshType.FullRect);
                ua = new UnitArt
                {
                    idle = new[] { fr[0], fr[1] }, walk = new[] { fr[2], fr[3], fr[4], fr[5] }, attack = new[] { fr[6], fr[7], fr[8] }, icon = ic,
                    idleFps = 2.5f, walkFps = 8f, big = cell >= 48, iconPx = cell,
                    topWorld = cell * 0.8f / PPU, halfWidth = cell * 0.35f / PPU,
                };
            }
            unitArt[id] = ua;
            return ua;
        }

        /// Old format, 9 frames: 0-1 idle, 2-5 walk, 6-8 attack. Pivot bottom-centre (1 px margin).
        static Sprite[] UnitFrames(string id)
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

        /// Size in px of one old-format unit cell (32 or 48).
        static int UnitCell(string id)
        {
            var t = RawTex("Units/" + id);
            return t ? t.height : 32;
        }

        /// First idle frame as a square UI sprite (portraits, slot symbols).
        public static Sprite UnitIcon(string id) => Unit(id).icon[0];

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
                            int cols = Mathf.Max(1, it.cols), k = Mathf.Max(1, it.k);
                            SetDensity(t, k);
                            var d = new VfxDef { key = it.key, fps = it.fps > 0 ? it.fps : 15f, loop = it.loop, radius = it.radius };
                            var list = new List<Sprite>();
                            for (int i = 0; i < it.frames; i++)
                            {
                                if (it.rects != null && it.rects.Length >= i * 6 + 6) { list.Add(Packed(t, it.rects, i, it.fw, it.fh, it.pivotX, it.pivotY, VFX_PPU * k)); continue; }
                                int cx = i % cols, cy = i / cols;
                                float x = cx * it.fw, y = t.height - (cy + 1) * it.fh;
                                if (x + it.fw > t.width || y < 0) break;
                                list.Add(Sprite.Create(t, new Rect(x, y, it.fw, it.fh), new Vector2(it.pivotX, it.pivotY), VFX_PPU * k, 0, SpriteMeshType.FullRect));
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

    /// Shared palette of the toon style.
    public static class Pal
    {
        public static readonly Color Ink = Art.Hex("1b1d3a");
        public static readonly Color Navy = Art.Hex("272c55");
        public static readonly Color Slate = Art.Hex("4a5394");
        public static readonly Color Steel = Art.Hex("6f7bb0");
        public static readonly Color Grey = Art.Hex("a3aed4");
        public static readonly Color Light = Art.Hex("d3dcf5");
        public static readonly Color White = Color.white;
        public static readonly Color Cream = Art.Hex("fff4dc");
        public static readonly Color Gold = Art.Hex("ffb52e");
        public static readonly Color Yellow = Art.Hex("ffe14a");
        public static readonly Color Orange = Art.Hex("ff9b3d");
        public static readonly Color Red = Art.Hex("ff4a4a");
        public static readonly Color DarkRed = Art.Hex("8c2f3d");
        public static readonly Color Green = Art.Hex("6fdc4a");
        public static readonly Color DarkGreen = Art.Hex("2f7a4a");
        public static readonly Color Blue = Art.Hex("3f9bf5");
        public static readonly Color Cyan = Art.Hex("6fe0ff");
        public static readonly Color Purple = Art.Hex("b05cf0");
        public static readonly Color Violet = Art.Hex("5a3d8c");
        public static readonly Color Brown = Art.Hex("6b4238");
        public static readonly Color Essence = Art.Hex("f5a8ff");
        public static readonly Color Pink = Art.Hex("ff8f9c");
    }
}
