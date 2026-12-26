using System;
using System.Collections.Generic;
using UnityEngine;
using UnityEngine.EventSystems;

namespace SB
{
    // ---------------- Art/cutins.json, written by ArtSource/toon/build_cutins.py. What the fields mean: cutin_acts.py ----------------
    [Serializable] class CutKey { public string p, e; public float t0, t1, a, b, s; [NonSerialized] public int prop, ease; }

    [Serializable]
    class CutStep
    {
        public string k, s, n, kind, c;
        public float x, y, px, py, t0, t1, dur, r0, r1, a0, a1, size, flat, grav, spin, r, w;
        public int num, seed;
        public float[] sw;
        public CutKey[] keys;
        [NonSerialized] public int type, flow;                  // CutIn.Lay.., CutIn.Out..
        [NonSerialized] public Color col;
        [NonSerialized] public CutPart[] parts;                 // the drawing, or all that fly
    }

    [Serializable] class CutDark { public bool on; public string col; public float t0, t1; public float[] planes, move; [NonSerialized] public Color color; }
    [Serializable] class CutSound { public float t, v; public string n; }

    [Serializable]
    class CutDef
    {
        public string id, trim;
        public float beat, len, h, flash, shake;
        public string[] bg;
        public float[] place;
        public CutKey[] body;
        public CutStep[] back, fig, inner, front;
        public CutDark dark;
        public CutSound[] snd;
        [NonSerialized] public bool ready;
        [NonSerialized] public Color[] colors;
        [NonSerialized] public Color trimColor;
        [NonSerialized] public readonly List<CutSheet> sheets = new List<CutSheet>();
        public IEnumerable<CutStep> Steps() { foreach (var l in new[] { back, fig, inner, front }) foreach (var s in l) yield return s; }
    }

    [Serializable] class CutSheet { public string id; public float unit; public string[] names; public int[] rects; [NonSerialized] public Texture2D tex; }
    [Serializable] class CutFile { public CutDef[] cuts; public CutSheet[] sheets; }

    /// One drawing of a sheet: its rectangle in the texture (texels, y from the top) and where it sits from the origin of the hero (units).
    class CutPart { public CutSheet sheet; public int x, y, w, h; public float ox, oy, uw, uh; }

    /// The cut-in of an evolution: a slanted band with the hero, the old form turns into the new one in a way only this hero does it.
    /// Plays over everything and takes all taps; a tap skips it. The 30 acts are data, see ArtSource/toon/cutin_acts.py; cutin_view.html
    /// plays the same data in a browser, so a change in here belongs in there too.
    public class CutIn : MonoBehaviour, IPointerDownHandler
    {
        const float PX = 3.35f;                       // canvas units per unit of the drawings
        const float Tilt = -7f, FromMid = -140f;      // slant of the band, its middle above the middle of the screen
        const float FigX = -54f, FigY = -96f;         // the hero's origin in the band
        const float Leave = 0.16f;
        const int Lay = 0, Burst = 1, Slash = 2, Beam = 3, Hit = 4, Veil = 5;
        const int Out = 0, In = 1, Rain = 2, Rise = 3;
        const int PX_ = 0, PY = 1, PR = 2, PS = 3, PSX = 4, PSY = 5, PA = 6;

        static CutIn current;
        /// A cut-in is on the screen.
        public static bool On => current;
        internal static CutIn I => current;
        static CutFile file;
        static readonly Dictionary<string, CutDef> defs = new Dictionary<string, CutDef>();
        static readonly Dictionary<string, CutSheet> sheets = new Dictionary<string, CutSheet>();
        static CutPart hitPart;

        CutDef def;
        string heroName, formName;
        Action done, onBeat;
        float t, screenH;
        bool hold;                                    // tests: the picture stands still
        internal float Len => def.len;
        internal float Beat => def.beat;
        internal float At => t;                       // seconds since it began

        // ---------------------------------------------------------------- loading
        static CutDef Def(string id)
        {
            if (file == null)
            {
                var ta = Resources.Load<TextAsset>("Art/cutins");
                file = ta ? JsonUtility.FromJson<CutFile>(ta.text) : new CutFile { cuts = new CutDef[0], sheets = new CutSheet[0] };
                foreach (var c in file.cuts) defs[c.id] = c;
                foreach (var s in file.sheets) sheets[s.id] = s;
            }
            return defs.TryGetValue(id, out var d) ? d : null;
        }

        static string Id(HeroDef h, int form) => h.art.Replace("hero_", "") + "_f" + form;

        /// Starts to load the pictures, so that the cut-in itself begins without a hitch.
        public static void Warm(HeroDef h, int form)
        {
            var d = Def(Id(h, form));
            if (d == null) return;
            Prepare(d);
            foreach (var s in d.sheets) if (!s.tex) Resources.LoadAsync<Texture2D>("Art/Cutin/" + s.id);
        }

        static CutPart Part(CutDef d, string sheet, string name)
        {
            if (!sheets.TryGetValue(sheet, out var s)) { Debug.LogError("cutins: no sheet " + sheet); return null; }
            if (!d.sheets.Contains(s)) d.sheets.Add(s);
            if (s.unit <= 0f) { Debug.LogError("cutins: sheet " + sheet + " without a scale"); s.unit = 3f; }
            int i = Array.IndexOf(s.names, name) * 6;
            if (i < 0) { Debug.LogError("cutins: " + sheet + " has no " + name); return null; }
            var r = s.rects;
            return new CutPart { sheet = s, x = r[i], y = r[i + 1], w = r[i + 2], h = r[i + 3], ox = r[i + 4] / s.unit, oy = r[i + 5] / s.unit, uw = r[i + 2] / s.unit, uh = r[i + 3] / s.unit };
        }

        static void Prepare(CutDef d)
        {
            if (d.ready) return;
            d.ready = true;
            Color C(string hex) => string.IsNullOrEmpty(hex) ? Color.white : Art.Hex(hex.TrimStart('#'));
            void Keys(CutKey[] ks)
            {
                if (ks == null) return;
                foreach (var k in ks)
                {
                    k.prop = k.p == "x" ? PX_ : k.p == "y" ? PY : k.p == "r" ? PR : k.p == "s" ? PS : k.p == "sx" ? PSX : k.p == "sy" ? PSY : PA;
                    k.ease = Array.IndexOf(Eases, k.e);
                    if (k.ease < 0) { Debug.LogError("cutins: unknown ease " + k.e); k.ease = 0; }
                }
            }
            d.colors = new[] { C(d.bg[0]), C(d.bg[1]), C(d.bg[2]) }; d.trimColor = C(d.trim); d.dark.color = C(d.dark.col);
            Keys(d.body);
            foreach (var s in d.Steps())
            {
                Keys(s.keys); s.col = C(s.c);
                s.type = Array.IndexOf(Kinds, s.k); s.flow = Array.IndexOf(Flows, s.kind);
                if (s.type == Lay) s.parts = new[] { Part(d, s.s, s.n) };
                else if (s.type == Burst) s.parts = Array.ConvertAll(s.n.Split(','), n => Part(d, "fx", n));
            }
            hitPart = Part(d, "fx", "hit");
        }
        static readonly string[] Eases = { "lin", "out", "in", "in3", "back", "spring", "hop", "wave", "shake" }, Kinds = { "lay", "burst", "slash", "beam", "hit", "veil" }, Flows = { "out", "in", "rain", "rise" };

        // ---------------------------------------------------------------- playing
        /// Plays on its own, no run needed. False when there is nothing to play; done is then not called, nor when its object is destroyed halfway.
        public static bool Play(HeroDef h, int form, Action done, Action onBeat = null)
        {
            var d = Def(Id(h, form));
            if (d == null || current) return false;
            Prepare(d);
            foreach (var s in d.sheets)
            {
                if (!s.tex) s.tex = Resources.Load<Texture2D>("Art/Cutin/" + s.id);
                if (!s.tex) { Debug.LogError("cutins: missing picture " + s.id); return false; }
            }
            var root = UI.Solid(Game.I.popupLayer, new Color(0, 0, 0, 0), true, "cutin").Fill();     // takes the taps
            var c = root.gameObject.AddComponent<CutIn>();
            c.def = d; c.done = done; c.onBeat = onBeat; c.heroName = h.name.ToUpperInvariant(); c.formName = h.forms[form - 1].ToUpperInvariant();
            c.Build();
            current = c;
            c.Redraw();
            return true;
        }

        public void OnPointerDown(PointerEventData e) => Skip();

        public void Skip() { if (t > 0.1f && t < def.len - 0.1f) t = def.len - 0.1f; }

        /// Tests: show the picture of a moment and stay there.
        internal void Seek(float time) { hold = true; t = time; Redraw(); }
        internal void Release() { hold = false; }

        void Update()
        {
            if (hold) { Redraw(); return; }
            float was = t;
            t += Mathf.Min(Time.unscaledDeltaTime, 0.05f) * Tw.Rate;        // a slow frame must not swallow the best part
            foreach (var s in def.snd) { float at = s.t + def.beat; if (at >= was && at < t && t < def.len - 0.1f) Sfx.Play(s.n, s.v); }
            if (was < def.beat && t >= def.beat) onBeat?.Invoke();
            if (t >= def.len) { End(); return; }
            Redraw();
        }

        void End()
        {
            var d = done; done = null;
            current = null;
            Destroy(gameObject);
            d?.Invoke();
        }

        void OnDestroy()
        {
            if (current == this) current = null;
            if (current) return;
            // large and rarely seen: do not keep them
            foreach (var s in def.sheets) if (s.tex) { Resources.UnloadAsset(s.tex); s.tex = null; }
        }

        // ---------------------------------------------------------------- the picture: quads and convex shapes, cut by half planes, y down from the middle of the screen
        struct M
        {
            public float a, b, c, d, x, y;
            public static readonly M One = new M { a = 1f, d = 1f };
            public Vector2 At(float px, float py) => new Vector2(a * px + c * py + x, b * px + d * py + y);
            public M Move(float dx, float dy) { var m = this; m.x += a * dx + c * dy; m.y += b * dx + d * dy; return m; }
            public M Scale(float sx, float sy) { var m = this; m.a *= sx; m.b *= sx; m.c *= sy; m.d *= sy; return m; }
            public M Turn(float deg)
            {
                float r = deg * Mathf.Deg2Rad, k = Mathf.Cos(r), s = Mathf.Sin(r); var m = this;
                m.a = a * k + c * s; m.b = b * k + d * s; m.c = c * k - a * s; m.d = d * k - b * s; return m;
            }
        }
        struct V { public Vector2 p, uv; }
        static readonly Vector2 ModeSprite = Vector2.zero, ModeSolid = new Vector2(1f, 1f);
        static Material quadMat;

        M m;
        readonly List<Vector3> clip = new List<Vector3>();        // nx, ny, d: seen where nx * x + ny * y >= d
        readonly List<PxLayer> layers = new List<PxLayer>();
        List<V> poly = new List<V>(40), spare = new List<V>(40);
        int used, lastUsed;
        PxLayer cur;
        Transform host;

        void Build()
        {
            var rt = UI.Rect(transform, "picture"); rt.Fill();
            var cv = rt.gameObject.AddComponent<Canvas>();        // its own canvas: redrawing it leaves the rest of the screen alone
            cv.additionalShaderChannels |= AdditionalCanvasShaderChannels.TexCoord1;
            Game.I.canvas.additionalShaderChannels |= AdditionalCanvasShaderChannels.TexCoord1;
            if (!quadMat) quadMat = new Material(Resources.Load<Shader>("Shaders/SBPixelUI"));
            host = rt;
        }

        PxLayer Next(Texture tex)
        {
            if (used == layers.Count)
            {
                var rt = UI.Rect(host, "layer"); rt.C(0, 0, 100, 100);
                var n = rt.gameObject.AddComponent<PxLayer>(); n.raycastTarget = false; n.maskable = false; n.material = quadMat;
                layers.Add(n);
            }
            var l = layers[used++];
            l.verts.Clear(); l.tris.Clear();
            if (l.tex != tex) { l.tex = tex; l.SetMaterialDirty(); }
            return cur = l;
        }

        void Emit(Texture tex, Color c, Vector2 mode)
        {
            for (int e = 0; e < clip.Count && poly.Count > 0; e++)
            {
                var k = clip[e]; int n = poly.Count; bool all = true;
                for (int i = 0; i < n; i++) if (k.x * poly[i].p.x + k.y * poly[i].p.y < k.z) { all = false; break; }
                if (all) continue;
                spare.Clear();
                for (int i = 0; i < n; i++)
                {
                    V p = poly[i], q = poly[(i + 1) % n];
                    float a = k.x * p.p.x + k.y * p.p.y - k.z, b = k.x * q.p.x + k.y * q.p.y - k.z;
                    if (a >= 0f) spare.Add(p);
                    if ((a > 0f && b < 0f) || (a < 0f && b > 0f)) { float f = a / (a - b); spare.Add(new V { p = Vector2.Lerp(p.p, q.p, f), uv = Vector2.Lerp(p.uv, q.uv, f) }); }
                }
                var t_ = poly; poly = spare; spare = t_;
            }
            if (poly.Count < 3) return;
            var l = (object)cur != null && (tex == null || ReferenceEquals(cur.tex, tex)) ? cur : Next(tex ? tex : Art.White);
            var v = UIVertex.simpleVert; v.color = c; v.uv1 = mode; int o = l.verts.Count;
            for (int i = 0; i < poly.Count; i++) { v.position = new Vector3(poly[i].p.x, -poly[i].p.y); v.uv0 = poly[i].uv; l.verts.Add(v); }
            for (int i = 2; i < poly.Count; i++) { l.tris.Add(o); l.tris.Add(o + i - 1); l.tris.Add(o + i); }
        }

        void Draw(CutPart p, float alpha = 1f)
        {
            if (p == null || alpha <= 0.004f) return;
            float tw = p.sheet.tex.width, th = p.sheet.tex.height, x1 = p.ox + p.uw, y1 = p.oy + p.uh, u0 = p.x / tw, u1 = (p.x + p.w) / tw, v0 = 1f - p.y / th, v1 = 1f - (p.y + p.h) / th;
            poly.Clear();
            poly.Add(new V { p = m.At(p.ox, p.oy), uv = new Vector2(u0, v0) }); poly.Add(new V { p = m.At(x1, p.oy), uv = new Vector2(u1, v0) });
            poly.Add(new V { p = m.At(x1, y1), uv = new Vector2(u1, v1) }); poly.Add(new V { p = m.At(p.ox, y1), uv = new Vector2(u0, v1) });
            Emit(p.sheet.tex, new Color(1f, 1f, 1f, alpha), ModeSprite);
        }

        void Begin() => poly.Clear();
        void Pt(float x, float y) => poly.Add(new V { p = m.At(x, y) });
        void Fill(Color c, float alpha = 1f) { c.a = PxCanvas.Veil(c, alpha); if (c.a > 0.002f) Emit(null, c, ModeSolid); }
        void Box(float x0, float y0, float x1, float y1, Color c, float alpha = 1f) { Begin(); Pt(x0, y0); Pt(x1, y0); Pt(x1, y1); Pt(x0, y1); Fill(c, alpha); }

        /// Nothing is seen on the far side of the line through (x, y), given in the present frame; (nx, ny) points to what stays.
        void Cut(float nx, float ny, float x, float y)
        {
            Vector2 n = m.At(nx, ny) - m.At(0f, 0f), p = m.At(x, y);
            clip.Add(new Vector3(n.x, n.y, n.x * p.x + n.y * p.y));
        }

        // ---------------- letters of the label font ----------------
        static PixelFont Font => PixelFont.Get("font_pxb");
        static float Width(string s) { float w = 0f; foreach (char ch in s) if (Font.TryGet(ch, out var g)) w += g.adv; return w; }

        /// Centred on x = 0, base line on y = 0; u: units per font pixel (capitals are 20 tall).
        void Letters(string s, float u, Color col, float alpha, bool outline)
        {
            var f = Font;
            if (!f.tex) return;
            float k = f.texels, tw = f.tex.width / k, th = f.tex.height / k, x0 = -Width(s) * u / 2f;
            for (int pass = outline ? 0 : 1; pass < 2; pass++)
            {
                float pen = x0; Color c = pass == 0 ? (Color)new Color32(27, 20, 32, 255) : col; c.a = alpha;
                foreach (char ch in s)
                {
                    if (!f.TryGet(ch, out var g)) continue;
                    if (pass == 0) g = g.Outline;
                    if (g.w > 0 && g.h > 0)
                    {
                        float gx = pen + (g.xo - 1) * u, gy = (g.yo - 1 - f.ascent) * u, gw = (g.w + 2) * u, gh = (g.h + 2) * u, u0 = (g.x - 1) / tw, u1 = (g.x + g.w + 1) / tw, v0 = 1f - (g.y - 1) / th, v1 = 1f - (g.y + g.h + 1) / th;
                        poly.Clear();
                        poly.Add(new V { p = m.At(gx, gy), uv = new Vector2(u0, v0) }); poly.Add(new V { p = m.At(gx + gw, gy), uv = new Vector2(u1, v0) });
                        poly.Add(new V { p = m.At(gx + gw, gy + gh), uv = new Vector2(u1, v1) }); poly.Add(new V { p = m.At(gx, gy + gh), uv = new Vector2(u0, v1) });
                        Emit(f.tex, c, ModeSprite);
                    }
                    pen += g.adv * u;
                }
            }
        }

        // ---------------------------------------------------------------- timing
        static float Seg(float t, float a, float b) => b <= a ? (t >= a ? 1f : 0f) : Mathf.Clamp01((t - a) / (b - a));
        static float Out3(float t) { t = 1f - t; return 1f - t * t * t; }
        static float Back(float t, float s) { t -= 1f; return 1f + (s + 1f) * t * t * t + s * t * t; }
        static float Rnd(float i) { float v = Mathf.Sin(i * 127.1f + 11.7f) * 43758.547f; return v - Mathf.Floor(v); }

        static readonly float[] val = new float[7], add = new float[7];
        /// All keys of a list at the time b, into val.
        static void Eval(CutKey[] keys, float b)
        {
            for (int i = 0; i < 7; i++) { val[i] = i < PS ? 0f : 1f; add[i] = 0f; }
            foreach (var k in keys)
            {
                float x = Seg(b, k.t0, k.t1);
                if (k.ease < 5)
                {
                    float e = k.ease == 0 ? x : k.ease == 1 ? Out3(x) : k.ease == 2 ? x * x : k.ease == 3 ? x * x * x : Back(x, k.s), v = k.a + (k.b - k.a) * e;
                    if (k.prop < PS) val[k.prop] += v; else val[k.prop] *= v;
                }
                else if (k.ease == 5) { if (b >= k.t0) add[k.prop] += k.b * Mathf.Exp(-k.s * (b - k.t0)) * Mathf.Cos(k.a * (b - k.t0)); }
                else if (k.ease == 6) add[k.prop] += k.b * Mathf.Sin(Mathf.PI * x);
                else if (k.ease == 7) add[k.prop] += k.b * Mathf.Sin(k.a * b + k.s);
                else if (b >= k.t0 && b < k.t1) add[k.prop] += k.b * x * Mathf.Sin(b * 150f);
            }
            for (int i = 0; i < 7; i++) val[i] += add[i];
            val[PA] = Mathf.Clamp01(val[PA]);
        }

        // ---------------------------------------------------------------- the steps of an act
        void Step(CutStep o, float b, float c)
        {
            if (b < o.t0 || (o.type != Burst && b >= o.t1)) return;
            var keep = m;
            switch (o.type)
            {
                case Lay:
                {
                    Eval(o.keys, b);
                    if (val[PA] <= 0f) break;
                    float w = Mathf.Sin(o.sw[1] * c + o.sw[2]);
                    m = m.Move(o.px + o.x + val[PX_], o.py + o.y + val[PY]).Turn(val[PR] + o.sw[0] * w).Scale(val[PS] * val[PSX], val[PS] * val[PSY] * (1f + o.sw[3] * w)).Move(-o.px, -o.py);
                    Draw(o.parts[0], val[PA]);
                    break;
                }
                case Burst:
                    for (int i = 0; i < o.num; i++)
                    {
                        float A = Rnd(o.seed * 37 + i), B = Rnd(o.seed * 37 + i + 100), C = Rnd(o.seed * 37 + i + 200), x, y, k, z;
                        if (o.flow == In)
                        {
                            if (b >= o.t0 + o.dur) break;
                            k = Mathf.Repeat((b - o.t0) / o.dur * 1.6f + B, 1f);
                            float an = (o.a0 + (o.a1 - o.a0) * (i + C) / o.num) * Mathf.Deg2Rad, d = o.r0 + (o.r1 - o.r0) * (0.6f + 0.5f * A) * (1f - k * k);
                            x = o.x + Mathf.Cos(an) * d; y = o.y + Mathf.Sin(an) * d * o.flat; z = (0.5f + 0.6f * k) * Mathf.Min(1f, k * 4f) * Seg(b, o.t0, o.t0 + 0.1f);
                        }
                        else
                        {
                            k = o.flow == Out ? (b - o.t0 - B * 0.12f * o.dur) / (o.dur * (0.7f + 0.3f * A)) : (b - o.t0 - B * 0.55f * o.dur) / (o.dur * (0.45f + 0.2f * A));
                            if (k <= 0f || k >= 1f) continue;
                            z = (0.65f + 0.6f * C) * (o.flow == Rain ? 1f : 1f - k * k * k);
                            if (o.flow == Out)
                            {
                                float an = (o.a0 + (o.a1 - o.a0) * (i + C * 0.6f) / o.num) * Mathf.Deg2Rad, d = o.r0 * (0.4f + 0.6f * B) + (o.r1 - o.r0) * (0.55f + 0.6f * A) * Out3(k);
                                x = o.x + Mathf.Cos(an) * d; y = o.y + Mathf.Sin(an) * d * o.flat + o.grav * k * k;
                            }
                            else { x = o.x + (A - 0.5f) * 2f * o.r1; y = o.y + (o.flow == Rain ? 1f : -1f) * o.r0 * k; }
                        }
                        m = keep.Move(x, y).Turn(o.spin * k * (i % 2 == 1 ? 1f : -1f) + (o.spin > 60f ? i * 47f : 0f)).Scale(z * o.size, z * o.size);
                        Draw(o.parts[i % o.parts.Length]);
                    }
                    break;
                case Slash:
                {
                    float k = Seg(b, o.t0, o.t1), head = Out3(Mathf.Clamp01(k * 2.2f)), tail = Mathf.Clamp01(k * 1.5f - 0.5f), w = o.w / PX * (1f - k * k); const float L = 290f; tail *= tail;
                    m = m.Move(o.x, o.y).Turn(o.r);
                    for (int q = 0; q < 2; q++)
                    {
                        float f = q == 0 ? 1.9f : 1f;
                        Begin();
                        for (int j = 0; j <= 16; j++) Pt(Mathf.Lerp(-L, L, Mathf.Lerp(tail, head, j / 16f)), -f * w * Mathf.Sin(Mathf.PI * j / 16f));
                        for (int j = 15; j > 0; j--) Pt(Mathf.Lerp(-L, L, Mathf.Lerp(tail, head, j / 16f)), f * w * Mathf.Sin(Mathf.PI * j / 16f));
                        Fill(q == 0 ? o.col : Color.white);
                    }
                    break;
                }
                case Beam:
                {
                    Eval(o.keys, b); float w = o.w * val[PS] / 2f, a = val[PA];
                    Begin(); Pt(o.x - w * 0.7f, -700f); Pt(o.x + w * 0.7f, -700f); Pt(o.x + w, 300f); Pt(o.x - w, 300f); Fill(o.col, a * 0.5f);
                    Begin(); Pt(o.x - w * 0.4f, -700f); Pt(o.x + w * 0.4f, -700f); Pt(o.x + w * 0.62f, 300f); Pt(o.x - w * 0.62f, 300f); Fill(o.col, a * 0.7f);
                    break;
                }
                case Hit:
                {
                    float z = (Back(Seg(b, 0f, 0.1f), 1.9f) * 2.4f + b * 0.5f) / 1.7f;
                    m = m.Move(4f, 6f).Turn(b * 34.4f).Scale(z, z); Draw(hitPart, 0.55f * (1f - Seg(b, 0.2f, 0.6f)));
                    break;
                }
                case Veil: Eval(o.keys, b); Box(-500f, -500f, 500f, 500f, o.col, val[PA]); break;
            }
            m = keep;
        }

        static readonly Color Ink = new Color32(27, 20, 32, 255), Dim = new Color32(13, 10, 26, 255), Yellow = new Color32(255, 225, 77, 255);

        void Redraw()
        {
            used = 0; cur = null; clip.Clear();
            Paint(def, t);
            for (int i = 0; i < used; i++) layers[i].SetVerticesDirty();
            for (int i = used; i < lastUsed; i++) { layers[i].verts.Clear(); layers[i].tris.Clear(); layers[i].SetVerticesDirty(); }
            lastUsed = used;
        }

        void Paint(CutDef C, float c)
        {
            float b = c - C.beat, len = C.len, open = Back(Seg(c, 0f, 0.16f), 2.2f), shut = Seg(c, len - 0.1f, len); open *= 1f - shut * shut;
            float up = (C.h - 320f) * open, dn = 320f * open, H = Game.I.canvasRT.rect.height / 2f + 60f;
            m = M.One;
            clip.Add(new Vector3(1f, 0f, -Game.CanvasW / 2f)); clip.Add(new Vector3(-1f, 0f, -Game.CanvasW / 2f));      // tablets: nothing on the black bars
            Box(-560f, -H, 560f, H, Dim, 0.62f * Seg(c, 0f, 0.12f) * (1f - shut));
            int screen = clip.Count;
            float shake = b > 0f ? C.shake * Mathf.Exp(-b * 13f) : 0f;
            var mid = m.Move(Mathf.Sin(b * 95f) * shake, Mathf.Cos(b * 80f) * shake + FromMid);
            var slant = mid.Turn(Tilt);
            var stage = mid.Move(FigX + C.place[0] * PX, FigY + C.place[1] * PX).Scale(PX * C.place[2], PX * C.place[2]);

            if (open > 0.01f)
            {
                // ---- the band
                m = slant;
                Box(-800f, -up - 34f, 800f, dn + 34f, Ink); Box(-800f, -up - 22f, 800f, dn + 22f, C.trimColor); Box(-800f, -up - 4f, 800f, dn + 4f, Ink);
                void InBand() { clip.RemoveRange(screen, clip.Count - screen); m = slant; Cut(0f, 1f, 0f, -up + 7f); Cut(0f, -1f, 0f, dn - 7f); }
                void AboveEdge() { clip.RemoveRange(screen, clip.Count - screen); m = slant; Cut(0f, -1f, 0f, dn - 7f); }
                InBand();
                Box(-800f, -up, 800f, dn, C.colors[0]);
                for (int i = 0; i < 30; i++)
                {   // streaks that rush past
                    float L = 260f + Rnd(i) * 620f, th = 8f + Rnd(i + 50) * 30f, v = 2600f + Rnd(i + 90) * 2600f, x = Mathf.Repeat(Rnd(i + 20) * (1600f + L) - v * c, 1600f + L) - L - 800f, y = -up + (i + 0.5f) / 30f * (up + dn);
                    Begin(); Pt(x, y); Pt(x + L * 0.25f, y - th / 2f); Pt(x + L, y); Pt(x + L * 0.25f, y + th / 2f); Fill(C.colors[i % 3 == 0 ? 1 : 2]);
                }
                foreach (var s in C.back) { if (s.type == Beam) AboveEdge(); else InBand(); m = stage; Step(s, b, c); }

                // ---- the hero slides in, acts, dashes out
                AboveEdge(); m = stage;
                {
                    float i = Back(Seg(c, 0.04f, 0.24f), 1.4f), q = Seg(c, len - Leave, len); q *= q * q;
                    Eval(C.body, b);
                    m = m.Move(-343f * (1f - i) + (c - 0.3f) * 10f + q * 450f, 0f).Turn(-12.6f * (1f - i) + q * 9.2f).Move(val[PX_], val[PY] + 110f).Turn(val[PR]).Scale(val[PS] * val[PSX], val[PS] * val[PSY]).Move(0f, -110f);
                    foreach (var s in C.fig) Step(s, b, c);
                }

                // ---- the dark over it, until it is cut to pieces
                if (C.dark.on)
                {
                    float k = Seg(b, C.dark.t0, C.dark.t1); k *= k; int n = C.dark.move.Length / 2;
                    void Inside(float a) { Box(-900f, -900f, 900f, 900f, C.dark.color, a); if (a >= 1f) foreach (var s in C.inner) Step(s, b, c); }
                    if (k < 1f && (b < 0f || n == 0)) { InBand(); m = stage; Inside(1f - k); }
                    else if (k < 1f)
                        for (int i = 0; i < n; i++)
                        {
                            InBand(); m = stage.Move(C.dark.move[i * 2] * k, C.dark.move[i * 2 + 1] * k);
                            for (int j = 0; j < 3; j++)
                            {
                                float nx = C.dark.planes[i * 9 + j * 3], ny = C.dark.planes[i * 9 + j * 3 + 1], d = C.dark.planes[i * 9 + j * 3 + 2];
                                if (Mathf.Abs(d) < 9000f) Cut(nx, ny, nx * d, ny * d);
                            }
                            Inside(1f);
                        }
                }
                foreach (var s in C.front) { if (s.type == Slash) clip.RemoveRange(screen, clip.Count - screen); else AboveEdge(); m = stage; Step(s, b, c); }

                clip.RemoveRange(screen, clip.Count - screen);
                m = slant.Move(0f, dn - 8f);
                Title(b, c);
            }
            // one white flash on the blow
            clip.RemoveRange(screen, clip.Count - screen); m = M.One;
            if (b >= 0f) Box(-560f, -H, 560f, H, Color.white, C.flash * (1f - Seg(b, 0f, 0.08f)));
        }

        /// The name of the new form slams onto the edge of the band, the hero's name pops up over it.
        void Title(float b, float c)
        {
            float k = Seg(b, 0.08f, 0.2f);
            if (k <= 0f) return;
            float q = Seg(c, def.len - Leave, def.len), u = Mathf.Min(5.5f, 930f / Width(formName)), cap = 20f * u, z = 1f + 2.2f * (1f - Out3(k)) - (b > 0.2f ? 0.1f * Mathf.Exp(-10f * (b - 0.2f)) * Mathf.Cos(30f * (b - 0.2f)) : 0f);
            m = m.Move(-q * q * q * 1500f, 0f);
            var keep = m;
            m = keep.Scale(z, z).Move(0f, cap / 2f); Letters(formName, u, Yellow, Mathf.Clamp01(k * 2f), true);
            float p = Back(Seg(b, 0.16f, 0.3f), 1.9f), w = Width(heroName) * 2.1f + 64f;
            if (p <= 0f) return;
            m = keep.Move(-474f + w / 2f, -cap / 2f - 62f).Scale(p, p);
            Pill(w + 11f, 95f, 29f, Ink); Pill(w - 11f, 73f, 19f, Color.white);
            m = m.Move(0f, 21f); Letters(heroName, 2.1f, Ink, 1f, false);
        }

        void Pill(float w, float h, float r, Color col)
        {
            Begin();
            for (int q = 0; q < 4; q++)
                for (int i = 0; i <= 5; i++)
                {
                    float a = (q * 90f + i * 18f - 180f) * Mathf.Deg2Rad, cx = (q == 0 || q == 3 ? -1f : 1f) * (w / 2f - r), cy = (q < 2 ? -1f : 1f) * (h / 2f - r);
                    Pt(cx + Mathf.Cos(a) * r, cy + Mathf.Sin(a) * r);
                }
            Fill(col);
        }
    }
}
