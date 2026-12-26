using System.Collections.Generic;
using UnityEngine;
using UnityEngine.UI;

namespace SB
{
    public class PixelFont
    {
        /// o*: the same letter grown to its outline, one solid shape.
        public struct Glyph
        {
            public int x, y, w, h, xo, yo, adv, ox, oy, ow, oh, oxo, oyo;
            public Glyph Outline => new Glyph { x = ox, y = oy, w = ow, h = oh, xo = oxo, yo = oyo, adv = adv };
        }
        /// Canvas units per font pixel for a label of scale 1 (capitals are 20 font pixels tall).
        public const float Unit = 0.44f;
        public Texture2D tex;
        public int ascent, descent, lineHeight;
        public int texels = 1;      // atlas texels per font pixel
        public readonly Dictionary<int, Glyph> glyphs = new Dictionary<int, Glyph>();
        static readonly Dictionary<string, PixelFont> cache = new Dictionary<string, PixelFont>();

        public static PixelFont Get(string name)
        {
            if (cache.TryGetValue(name, out var f)) return f;
            f = new PixelFont();
            f.tex = Resources.Load<Texture2D>("Art/Font/" + name);
            var ta = Resources.Load<TextAsset>("Art/Font/" + name + "_glyphs");   // separate name: a same-named .png would shadow it
            if (!f.tex || !ta) Debug.LogError("PixelFont: missing font resource " + name + " (texture " + (f.tex ? "ok" : "missing") + ", glyphs " + (ta ? "ok" : "missing") + ")");
            if (f.tex) f.tex.filterMode = FilterMode.Bilinear;   // enlarged atlas + mipmaps: sharp at any scale
            if (ta)
            {
                var lines = ta.text.Split('\n');
                var head = lines[0].Trim().Split(' ');
                f.ascent = int.Parse(head[1]); f.descent = int.Parse(head[2]); f.lineHeight = int.Parse(head[3]);
                if (head.Length > 4) f.texels = Mathf.Max(1, int.Parse(head[4]));
                for (int i = 1; i < lines.Length; i++)
                {
                    var p = lines[i].Trim().Split(' ');
                    if (p.Length < 14) continue;
                    f.glyphs[int.Parse(p[0])] = new Glyph
                    {
                        x = int.Parse(p[1]), y = int.Parse(p[2]), w = int.Parse(p[3]), h = int.Parse(p[4]),
                        xo = int.Parse(p[5]), yo = int.Parse(p[6]), adv = int.Parse(p[7]),
                        ox = int.Parse(p[8]), oy = int.Parse(p[9]), ow = int.Parse(p[10]), oh = int.Parse(p[11]), oxo = int.Parse(p[12]), oyo = int.Parse(p[13])
                    };
                }
            }
            else { f.ascent = 28; f.descent = 6; f.lineHeight = 34; }
            cache[name] = f;
            return f;
        }

        public bool TryGet(int cp, out Glyph g)
        {
            if (glyphs.TryGetValue(cp, out g)) return true;
            return glyphs.TryGetValue('?', out g);
        }
    }

    /// Bitmap-font text for uGUI (atlas: ArtSource/toon/font/bake_font.py). Supports '\n', word wrap and inline colour tags:
    /// "&lt;#fee761&gt;text&lt;/&gt;".
    [RequireComponent(typeof(CanvasRenderer))]
    public class PixelLabel : MaskableGraphic
    {
        [SerializeField] string m_Text = "";
        public int scale = 3;
        public float size;          // > 0: capitals are 0.74 x size canvas units tall, instead of scale (the home screen)
        public string face;         // font resource, null = the regular or bold label font
        public TextAnchor align = TextAnchor.MiddleCenter;
        public bool wrap = true;
        public bool bold;
        public bool outline;
        public Color outlineColor = new Color32(27, 20, 40, 255);
        public int lineGap = 0;

        struct G { public PixelFont.Glyph g; public int x; public Color32 col; }
        static readonly List<List<G>> lines = new List<List<G>>();
        static readonly List<int> lineW = new List<int>();

        PixelFont Font => PixelFont.Get(face ?? (bold ? "font_pxb" : "font_px"));
        /// Canvas units per font pixel.
        float U => size > 0f ? size * 0.037f : Mathf.Max(1, scale) * PixelFont.Unit;
        public override Texture mainTexture => Font.tex ? Font.tex : (Texture)Texture2D.whiteTexture;

        public string text
        {
            get => m_Text;
            set { value = value ?? ""; if (m_Text == value) return; m_Text = value; SetVerticesDirty(); }
        }

        public void Set(string t, Color c) { color = c; text = t; }

        void Layout(float maxWidthPx)
        {
            var font = Font;
            lines.Clear(); lineW.Clear();
            var cur = new List<G>(); int pen = 0;
            Color32 baseCol = color; Color32 col = baseCol;
            int lastSpaceIdx = -1, lastSpacePen = 0;
            string s = m_Text;
            for (int i = 0; i < s.Length; i++)
            {
                char ch = s[i];
                if (ch == '<')
                {
                    int end = s.IndexOf('>', i);
                    if (end > i)
                    {
                        string tag = s.Substring(i + 1, end - i - 1);
                        if (tag == "/") { col = baseCol; i = end; continue; }
                        if (tag.Length > 1 && tag[0] == '#' && ColorUtility.TryParseHtmlString(tag, out var pc))
                        {
                            Color32 c32 = pc; c32.a = baseCol.a; col = c32; i = end; continue;
                        }
                    }
                }
                if (ch == '\r') continue;
                if (ch == '\n')
                {
                    lines.Add(cur); lineW.Add(pen); cur = new List<G>(); pen = 0; lastSpaceIdx = -1; continue;
                }
                if (!font.TryGet(ch, out var g)) continue;
                if (ch == ' ') { lastSpaceIdx = cur.Count; lastSpacePen = pen; }
                cur.Add(new G { g = g, x = pen, col = col });
                pen += g.adv;
                if (wrap && maxWidthPx > 0 && pen > maxWidthPx && ch != ' ' && lastSpaceIdx >= 0)
                {
                    // move the last word to a new line
                    var next = new List<G>();
                    int shift = cur[lastSpaceIdx].x + cur[lastSpaceIdx].g.adv;
                    for (int k = lastSpaceIdx + 1; k < cur.Count; k++) { var gg = cur[k]; gg.x -= shift; next.Add(gg); }
                    cur.RemoveRange(lastSpaceIdx, cur.Count - lastSpaceIdx);
                    lines.Add(cur); lineW.Add(lastSpacePen);
                    cur = next; pen -= shift; lastSpaceIdx = -1;
                }
            }
            lines.Add(cur); lineW.Add(pen);
        }

        /// Height in canvas units needed for the current text at the given width.
        public float HeightFor(float width)
        {
            Layout(width / U);
            return lines.Count * (Font.lineHeight + lineGap) * U;
        }

        /// Width in canvas units of the widest line (no wrapping).
        public float PreferredWidth()
        {
            bool w = wrap; wrap = false; Layout(0); wrap = w;
            int m = 0; foreach (var lw in lineW) if (lw > m) m = lw;
            return Mathf.Ceil(m * U);
        }

        protected override void OnPopulateMesh(VertexHelper vh)
        {
            vh.Clear();
            var font = Font;
            if (!font.tex || string.IsNullOrEmpty(m_Text)) return;
            var r = rectTransform.rect;
            float sc = U;
            Layout(r.width / sc);
            // a line that cannot wrap any further is squeezed to the box instead of spilling out of it
            if (r.width >= 60f)
            {
                int widest = 0; foreach (var w in lineW) if (w > widest) widest = w;
                if (widest * sc > r.width + 1f)
                {
                    sc = Mathf.Max(sc * 0.6f, r.width / widest);
                    Layout(r.width / sc + 0.5f);
                }
            }
            int lh = font.lineHeight + lineGap;
            float totalH = lines.Count * lh * sc;
            int va = (int)align / 3, ha = (int)align % 3; // 0 upper/left, 1 middle/centre, 2 lower/right
            float top = va == 0 ? r.yMax : va == 1 ? r.center.y + totalH / 2f : r.yMin + totalH;
            top = Mathf.Round(top);
            float k = font.texels;
            float tw = font.tex.width / k, th = font.tex.height / k;   // atlas size in font pixels
            Color32 oc = outlineColor; oc.a = (byte)(oc.a * color.a);
            const float m = 1f;                                        // quad margin in font pixels (keeps edge anti-aliasing)
            for (int p = outline ? 0 : 1; p < 2; p++)                  // all outlines first, the letters on top
            {
                bool main = p == 1;
                for (int li = 0; li < lines.Count; li++)
                {
                    float lw = lineW[li] * sc;
                    float x0 = ha == 0 ? r.xMin : ha == 1 ? r.center.x - lw / 2f : r.xMax - lw;
                    x0 = Mathf.Round(x0);
                    float y0 = top - li * lh * sc;
                    var line = lines[li];
                    for (int gi = 0; gi < line.Count; gi++)
                    {
                        var g = main ? line[gi].g : line[gi].g.Outline;
                        if (g.w == 0 || g.h == 0) continue;
                        float gx = x0 + (line[gi].x + g.xo - m) * sc;
                        float gy = y0 - (g.yo - m) * sc;
                        float gw = (g.w + 2 * m) * sc, gh = (g.h + 2 * m) * sc;
                        float u0 = (g.x - m) / tw, u1 = (g.x + g.w + m) / tw;
                        float v1 = 1f - (g.y - m) / th, v0 = 1f - (g.y + g.h + m) / th;
                        Color32 c = main ? line[gi].col : oc;
                        int vi = vh.currentVertCount;
                        vh.AddVert(new Vector3(gx, gy - gh), c, new Vector2(u0, v0));
                        vh.AddVert(new Vector3(gx, gy), c, new Vector2(u0, v1));
                        vh.AddVert(new Vector3(gx + gw, gy), c, new Vector2(u1, v1));
                        vh.AddVert(new Vector3(gx + gw, gy - gh), c, new Vector2(u1, v0));
                        vh.AddTriangle(vi, vi + 1, vi + 2);
                        vh.AddTriangle(vi, vi + 2, vi + 3);
                    }
                }
            }
        }
    }
}
