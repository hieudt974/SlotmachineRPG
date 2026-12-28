using System;
using System.Collections.Generic;
using UnityEngine;
using UnityEngine.UI;

namespace SB
{
    /// One mesh of a PxCanvas: every quad in a row that uses the same texture.
    [RequireComponent(typeof(CanvasRenderer))]
    public class PxLayer : MaskableGraphic
    {
        public Texture tex;
        public readonly List<UIVertex> verts = new List<UIVertex>(256);
        public readonly List<int> tris = new List<int>(384);
        public Material raysMat;
        public bool quads;             // drawn with the shared material, more quads may join
        public override Texture mainTexture => tex ? tex : Art.White;
        protected override void OnPopulateMesh(VertexHelper vh)
        {
            vh.Clear();
            if (verts.Count > 0) vh.AddUIVertexStream(verts, tris);
        }
    }

    /// Part of a texture with its place inside a larger cell (pixels, y from the top).
    public struct Pic
    {
        public Texture tex;
        public float u0, vTop, u1, vBottom;
        public float ox, oy, w, h, cw, ch;     // logical pixels
        public bool Ok => tex;
    }

    /// Draws a moving picture on a grid of logical pixels: 360 pixels wide, y down, 1 pixel = 3 canvas units. `draw` is called
    /// for every frame and issues the picture back to front, like on a 2D canvas; neighbouring quads of one texture are merged into
    /// one mesh. Meant for scenes where nearly everything moves (reels, light, effects). Buttons and lists stay regular uGUI.
    public class PxCanvas : MonoBehaviour
    {
        public const float Px = 3f;
        public Action<PxCanvas> draw;
        public float fps = 30f;
        /// Size in grid pixels.
        public float W, H;
        /// Shared clock, so a scene that is rebuilt goes on where it was.
        public static float Now => Tw.Step > 0f ? Tw.Now : Time.unscaledTime;

        struct State { public float s, tx, ty, a; public List<Vector2> clip; }
        State st;
        readonly Stack<State> stack = new Stack<State>();
        readonly List<PxLayer> layers = new List<PxLayer>();
        int used, lastUsed;
        PxLayer cur;
        float due;
        static Material quadMat;
        static Shader raysShader;

        /// Placed at (x, y) of the parent's top left corner, all in grid pixels.
        public static PxCanvas Make(Transform parent, float x, float y, float w, float h, Action<PxCanvas> draw, float fps = 30f)
        {
            var rt = UI.Rect(parent, "pixels");
            var cv = rt.gameObject.AddComponent<Canvas>();      // its own canvas: redrawing it leaves the rest of the screen alone
            cv.additionalShaderChannels |= AdditionalCanvasShaderChannels.TexCoord1;
            var root = Game.I ? Game.I.canvas : null;
            if (root) root.additionalShaderChannels |= AdditionalCanvasShaderChannels.TexCoord1;
            rt.TL(x * Px, y * Px, w * Px, h * Px);
            var p = rt.gameObject.AddComponent<PxCanvas>();
            p.W = w; p.H = h; p.draw = draw; p.fps = fps;
            p.Redraw();
            return p;
        }

        void Update()
        {
            due -= Tw.Step > 0f ? 1f : Time.unscaledDeltaTime;
            if (due > 0.002f) return;
            due = Mathf.Max(due + 1f / fps, 0f);
            Redraw();
        }

        public void Redraw()
        {
            used = 0; cur = null; stack.Clear();
            st = new State { s = 1f, a = 1f };
            draw?.Invoke(this);
            for (int i = 0; i < used; i++) layers[i].SetVerticesDirty();
            for (int i = used; i < lastUsed; i++) { layers[i].verts.Clear(); layers[i].tris.Clear(); layers[i].SetVerticesDirty(); }
            lastUsed = used;
        }

        void OnDestroy() { foreach (var l in layers) if (l && l.raysMat) Destroy(l.raysMat); }

        PxLayer Next(Texture t, bool rays)
        {
            if (used == layers.Count)
            {
                var rt = UI.Rect(transform, "layer");
                rt.anchorMin = rt.anchorMax = rt.pivot = new Vector2(0f, 1f);
                rt.anchoredPosition = Vector2.zero; rt.sizeDelta = new Vector2(W * Px, H * Px);
                var n = rt.gameObject.AddComponent<PxLayer>();
                n.raycastTarget = false; n.maskable = false;
                layers.Add(n);
            }
            var l = layers[used++];
            l.verts.Clear(); l.tris.Clear();
            Material m;
            if (rays)
            {
                if (!l.raysMat)
                {
                    if (!raysShader) raysShader = Resources.Load<Shader>("Shaders/SBPixelRays");
                    l.raysMat = new Material(raysShader);
                }
                m = l.raysMat;
            }
            else
            {
                if (!quadMat) quadMat = new Material(Resources.Load<Shader>("Shaders/SBPixelUI"));
                m = quadMat;
            }
            l.quads = !rays;
            if (l.material != m) l.material = m;
            if (l.tex != t) { l.tex = t; l.SetMaterialDirty(); }
            return cur = l;
        }

        // ---------------- state ----------------
        public void Push() { stack.Push(st); }
        public void Pop() { st = stack.Pop(); }
        public void Translate(float x, float y) { st.tx += x * st.s; st.ty += y * st.s; }
        public void Scale(float k) { st.s *= k; }
        public void Fade(float a) { st.a *= a; }

        public void ClipRect(float x, float y, float w, float h)
            => ClipPoly(new Vector2(x, y), new Vector2(x + w, y), new Vector2(x + w, y + h), new Vector2(x, y + h));

        /// Convex, clockwise on screen. Narrows the clip that is already set; undone by Pop.
        public void ClipPoly(params Vector2[] pts)
        {
            var poly = new List<Vector2>(pts.Length + 4);
            foreach (var p in pts) poly.Add(new Vector2((st.tx + p.x * st.s) * Px, -(st.ty + p.y * st.s) * Px));
            if (st.clip != null)
            {
                tmpA.Clear(); foreach (var p in poly) tmpA.Add(new ClipV { p = p });
                CutTo(st.clip);
                poly.Clear(); foreach (var v in tmpA) poly.Add(v.p);
            }
            st.clip = poly;
        }

        struct ClipV { public Vector2 p, uv; }
        static List<ClipV> tmpA = new List<ClipV>(), tmpB = new List<ClipV>();

        static float Side(Vector2 a, Vector2 b, Vector2 p) => (b.x - a.x) * (p.y - a.y) - (b.y - a.y) * (p.x - a.x);

        /// Cuts tmpA down to the convex polygon.
        static void CutTo(List<Vector2> clip)
        {
            int n = clip.Count;
            if (n < 3) { tmpA.Clear(); return; }
            for (int e = 0; e < n && tmpA.Count > 0; e++)
            {
                Vector2 a = clip[e], b = clip[(e + 1) % n];
                bool all = true;
                for (int i = 0; i < tmpA.Count; i++) if (Side(a, b, tmpA[i].p) > 0.001f) { all = false; break; }     // clockwise with y up: inside is on the right
                if (all) continue;
                tmpB.Clear();
                for (int i = 0; i < tmpA.Count; i++)
                {
                    ClipV p = tmpA[i], q = tmpA[(i + 1) % tmpA.Count];
                    float sp = Side(a, b, p.p), sq = Side(a, b, q.p);
                    if (sp <= 0f) tmpB.Add(p);
                    if ((sp < 0f && sq > 0f) || (sp > 0f && sq < 0f))
                    {
                        float k = sp / (sp - sq);
                        tmpB.Add(new ClipV { p = Vector2.Lerp(p.p, q.p, k), uv = Vector2.Lerp(p.uv, q.uv, k) });
                    }
                }
                var t = tmpA; tmpA = tmpB; tmpB = t;
            }
        }

        // ---------------- quads ----------------
        static readonly Vector2 ModeSprite = Vector2.zero, ModeShape = new Vector2(1f, 0f), ModeSolid = new Vector2(1f, 1f);

        void Quad(PxLayer l, float x0, float y0, float x1, float y1, float u0, float v0, float u1, float v1, Color32 c, Vector2 mode)
        {
            float X0 = (st.tx + x0 * st.s) * Px, X1 = (st.tx + x1 * st.s) * Px, Y0 = -(st.ty + y0 * st.s) * Px, Y1 = -(st.ty + y1 * st.s) * Px;
            if (X1 <= X0 || Y0 <= Y1 || c.a == 0) return;
            var v = UIVertex.simpleVert; v.color = c; v.uv1 = mode;
            int b = l.verts.Count;
            if (st.clip != null)
            {
                tmpA.Clear();
                tmpA.Add(new ClipV { p = new Vector2(X0, Y0), uv = new Vector2(u0, v0) }); tmpA.Add(new ClipV { p = new Vector2(X1, Y0), uv = new Vector2(u1, v0) });
                tmpA.Add(new ClipV { p = new Vector2(X1, Y1), uv = new Vector2(u1, v1) }); tmpA.Add(new ClipV { p = new Vector2(X0, Y1), uv = new Vector2(u0, v1) });
                CutTo(st.clip);
                if (tmpA.Count < 3) return;
                for (int i = 0; i < tmpA.Count; i++) { v.position = tmpA[i].p; v.uv0 = tmpA[i].uv; l.verts.Add(v); }
                for (int i = 2; i < tmpA.Count; i++) { l.tris.Add(b); l.tris.Add(b + i - 1); l.tris.Add(b + i); }
                return;
            }
            v.position = new Vector3(X0, Y0); v.uv0 = new Vector2(u0, v0); l.verts.Add(v);
            v.position = new Vector3(X1, Y0); v.uv0 = new Vector2(u1, v0); l.verts.Add(v);
            v.position = new Vector3(X1, Y1); v.uv0 = new Vector2(u1, v1); l.verts.Add(v);
            v.position = new Vector3(X0, Y1); v.uv0 = new Vector2(u0, v1); l.verts.Add(v);
            l.tris.Add(b); l.tris.Add(b + 1); l.tris.Add(b + 2); l.tris.Add(b); l.tris.Add(b + 2); l.tris.Add(b + 3);
        }

        PxLayer LayerFor(Texture t) => (object)cur != null && cur.quads && ReferenceEquals(cur.tex, t) ? cur : Next(t, false);

        /// The game renders in linear colour space, where a dark veil looks thinner and a light one stronger than in a paint
        /// program. This bends the opacity of plain colours back to the look they were chosen with.
        internal static float Veil(Color c, float a)
        {
            if (a <= 0f) return 0f;
            if (a >= 1f || QualitySettings.activeColorSpace != ColorSpace.Linear) return Mathf.Clamp01(a);
            float lum = 0.3f * c.r + 0.59f * c.g + 0.11f * c.b;
            return Mathf.Lerp(1f - Mathf.Pow(1f - a, 2.2f), Mathf.Pow(a, 2.2f), lum);
        }

        /// Snaps to whole canvas units.
        static float R(float v) => Mathf.Floor(v * Px + 0.5f) / Px;

        public void Rect(float x, float y, float w, float h, Color c, float a = 1f)
        {
            c.a = Veil(c, a * st.a);
            float x0 = R(x), y0 = R(y);
            var l = (object)cur != null && cur.quads ? cur : Next(Art.White, false);
            Quad(l, x0, y0, x0 + R(w), y0 + R(h), 0f, 0f, 0f, 0f, c, ModeSolid);
        }

        const int EllN = 44;
        static readonly Vector2[] circle = MakeCircle();
        static Vector2[] MakeCircle() { var u = new Vector2[EllN]; for (int i = 0; i < EllN; i++) { float a = i * Mathf.PI * 2f / EllN; u[i] = new Vector2(Mathf.Cos(a), Mathf.Sin(a)); } return u; }

        /// Ellipse with a soft rim of one canvas unit.
        public void Ell(float cx, float cy, float rx, float ry, Color c, float a = 1f)
        {
            c.a = Veil(c, a * st.a);
            if (c.a <= 0f || rx <= 0f || ry <= 0f) return;
            var l = (object)cur != null && cur.quads ? cur : Next(Art.White, false);
            float X = (st.tx + cx * st.s) * Px, Y = -(st.ty + cy * st.s) * Px, ax = rx * st.s * Px, ay = ry * st.s * Px;
            var v = UIVertex.simpleVert; v.color = c; v.uv1 = ModeSolid;
            int b = l.verts.Count;
            if (st.clip != null)
            {   // clockwise on screen, like the clip polygons
                tmpA.Clear();
                for (int i = 0; i < EllN; i++) tmpA.Add(new ClipV { p = new Vector2(X + circle[i].x * ax, Y - circle[i].y * ay) });
                CutTo(st.clip);
                if (tmpA.Count < 3) return;
                for (int i = 0; i < tmpA.Count; i++) { v.position = tmpA[i].p; l.verts.Add(v); }
                for (int i = 2; i < tmpA.Count; i++) { l.tris.Add(b); l.tris.Add(b + i - 1); l.tris.Add(b + i); }
                return;
            }
            v.position = new Vector3(X, Y); l.verts.Add(v);
            float ix = Mathf.Max(0f, ax - 0.6f), iy = Mathf.Max(0f, ay - 0.6f), ox = ax + 0.6f, oy = ay + 0.6f;
            for (int i = 0; i < EllN; i++) { v.position = new Vector3(X + circle[i].x * ix, Y - circle[i].y * iy); l.verts.Add(v); }
            var rim = c; rim.a = 0f; v.color = rim;
            for (int i = 0; i < EllN; i++) { v.position = new Vector3(X + circle[i].x * ox, Y - circle[i].y * oy); l.verts.Add(v); }
            for (int i = 0; i < EllN; i++)
            {
                int p = b + 1 + i, q = b + 1 + (i + 1) % EllN;
                l.tris.Add(b); l.tris.Add(p); l.tris.Add(q);
                l.tris.Add(p); l.tris.Add(p + EllN); l.tris.Add(q); l.tris.Add(q); l.tris.Add(p + EllN); l.tris.Add(q + EllN);
            }
        }

        /// Hollow ellipse, w = width of the band on the left and right (thinner above and below when it lies flat). Not cut by a clip.
        public void Ring(float cx, float cy, float rx, float ry, float w, Color c, float a = 1f)
        {
            c.a = Veil(c, a * st.a);
            if (c.a <= 0f || rx <= 0f || ry <= 0f || w <= 0f) return;
            var l = (object)cur != null && cur.quads ? cur : Next(Art.White, false);
            float X = (st.tx + cx * st.s) * Px, Y = -(st.ty + cy * st.s) * Px, ax = rx * st.s * Px, ay = ry * st.s * Px, k = Mathf.Max(0f, 1f - w / rx);
            var v = UIVertex.simpleVert; v.uv1 = ModeSolid; var rim = c; rim.a = 0f;
            int b = l.verts.Count;
            for (int r = 0; r < 4; r++)      // soft rim, band, soft rim
            {
                float qx = r < 2 ? ax * k : ax, qy = r < 2 ? ay * k : ay, d = r == 0 ? -0.6f : r == 1 ? 0.6f : r == 2 ? -0.6f : 0.6f;
                v.color = r == 0 || r == 3 ? rim : c;
                qx = Mathf.Max(0f, qx + d); qy = Mathf.Max(0f, qy + d);
                for (int i = 0; i < EllN; i++) { v.position = new Vector3(X + circle[i].x * qx, Y - circle[i].y * qy); l.verts.Add(v); }
            }
            for (int r = 0; r < 3; r++)
                for (int i = 0; i < EllN; i++)
                {
                    int p = b + r * EllN + i, q = b + r * EllN + (i + 1) % EllN;
                    l.tris.Add(p); l.tris.Add(p + EllN); l.tris.Add(q); l.tris.Add(q); l.tris.Add(p + EllN); l.tris.Add(q + EllN);
                }
        }

        // ---------------- soft shapes: the opacity runs from corner to corner. Not cut by a clip ----------------
        PxLayer Solid => (object)cur != null && cur.quads ? cur : Next(Art.White, false);
        void Vert(PxLayer l, float x, float y, Color c, float a)
        {
            var v = UIVertex.simpleVert; c.a = Veil(c, a * st.a); v.color = c; v.uv1 = ModeSolid;
            v.position = new Vector3((st.tx + x * st.s) * Px, -(st.ty + y * st.s) * Px); l.verts.Add(v);
        }

        public void Tri(Vector2 p, Vector2 q, Vector2 r, Color c, float ap, float aq, float ar)
        {
            var l = Solid; int b = l.verts.Count;
            Vert(l, p.x, p.y, c, ap); Vert(l, q.x, q.y, c, aq); Vert(l, r.x, r.y, c, ar);
            l.tris.Add(b); l.tris.Add(b + 1); l.tris.Add(b + 2);
        }

        /// A round light (a0 in the middle, a1 = 0 outside) or a round hole in the dark (r0 = its edge, far = how far the dark reaches).
        public void Halo(float cx, float cy, Color c, float r0, float a0, float r1, float a1, float far = 0f)
        {
            if (r1 <= 0f || a0 <= 0f && a1 <= 0f) return;
            var l = Solid; int b = l.verts.Count; const int Steps = 6;
            int rings = Steps + 1 + (far > 0f ? 1 : 0);
            for (int k = 0; k < rings; k++)      // several rings: between two corners the opacity is linear, but Veil is not
            {
                float q = Mathf.Min(1f, k / (float)Steps), r = k > Steps ? far : Mathf.Lerp(r0, r1, q);
                for (int i = 0; i < EllN; i++) Vert(l, cx + circle[i].x * r, cy + circle[i].y * r, c, Mathf.Lerp(a0, a1, q));
            }
            for (int k = 0; k < rings - 1; k++)
                for (int i = 0; i < EllN; i++)
                {
                    int p = b + k * EllN + i, q = b + k * EllN + (i + 1) % EllN;
                    l.tris.Add(p); l.tris.Add(p + EllN); l.tris.Add(q); l.tris.Add(q); l.tris.Add(p + EllN); l.tris.Add(q + EllN);
                }
        }

        /// A bent band between two rows of points, with soft edges.
        public void Band(Color c, float a, List<Vector2> left, List<Vector2> right)
        {
            var l = Solid; int b = l.verts.Count, n = left.Count; float soft = 0.7f / (st.s * Px);
            for (int i = 0; i < n; i++)
            {
                Vector2 d = (left[i] - right[i]).normalized * soft;
                Vert(l, left[i].x + d.x, left[i].y + d.y, c, 0f); Vert(l, left[i].x - d.x, left[i].y - d.y, c, a);
                Vert(l, right[i].x + d.x, right[i].y + d.y, c, a); Vert(l, right[i].x - d.x, right[i].y - d.y, c, 0f);
            }
            for (int i = 0; i < n - 1; i++)
                for (int k = 0; k < 3; k++) { int p = b + i * 4 + k, q = p + 4; l.tris.Add(p); l.tris.Add(q); l.tris.Add(p + 1); l.tris.Add(p + 1); l.tris.Add(q); l.tris.Add(q + 1); }
        }

        /// Convex shape in one colour, clockwise on screen.
        public void Poly(Color c, float a, params Vector2[] pts)
        {
            c.a = Veil(c, a * st.a);
            if (c.a <= 0f || pts.Length < 3) return;
            var l = (object)cur != null && cur.quads ? cur : Next(Art.White, false);
            tmpA.Clear();
            foreach (var q in pts) tmpA.Add(new ClipV { p = new Vector2((st.tx + q.x * st.s) * Px, -(st.ty + q.y * st.s) * Px) });
            if (st.clip != null) CutTo(st.clip);
            if (tmpA.Count < 3) return;
            var v = UIVertex.simpleVert; v.color = c; v.uv1 = ModeSolid;
            int b = l.verts.Count;
            for (int i = 0; i < tmpA.Count; i++) { v.position = tmpA[i].p; l.verts.Add(v); }
            for (int i = 2; i < tmpA.Count; i++) { l.tris.Add(b); l.tris.Add(b + i - 1); l.tris.Add(b + i); }
        }

        // ---------------- sprites ----------------
        static readonly Dictionary<Sprite, Pic> spritePics = new Dictionary<Sprite, Pic>();
        public static Pic Of(Sprite s)
        {
            if (!s) return default;
            if (spritePics.TryGetValue(s, out var p) && p.tex) return p;
            var t = s.texture; var r = s.rect; float d = Art.Density(t);
            p = new Pic
            {
                tex = t, u0 = r.xMin / t.width, u1 = r.xMax / t.width, vTop = r.yMax / t.height, vBottom = r.yMin / t.height,
                w = r.width / d, h = r.height / d, cw = r.width / d, ch = r.height / d,
            };
            return spritePics[s] = p;
        }

        public static Pic Of(string metaName, int frame = 0)
        {
            var s = MetaArt.Get(metaName);
            if (s == null) return default;
            var f = s.frames[Mathf.Clamp(frame, 0, s.frames.Length - 1)];
            var t = MetaArt.Tex(s.file);
            if (!t) return default;
            float iw = (float)s.K / t.width, ih = (float)s.K / t.height;
            return new Pic
            {
                tex = t, u0 = f.x * iw, u1 = (f.x + f.w) * iw, vTop = 1f - f.y * ih, vBottom = 1f - (f.y + f.h) * ih,
                ox = f.ox, oy = f.oy, w = f.w, h = f.h, cw = s.fw, ch = s.fh,
            };
        }

        /// The cell's top left corner at (x, y). tint: draw the shape in one colour.
        public void Spr(in Pic p, float x, float y, float k = 1f, float a = 1f, Color? tint = null, float kx = -1f)
        {
            if (!p.Ok) return;
            if (kx < 0f) kx = k;
            Color c = tint ?? Color.white;
            c.a = tint.HasValue ? Veil(c, a * st.a) : Mathf.Clamp01(a * st.a);
            float x0 = R(x + p.ox * kx), y0 = R(y + p.oy * k);
            Quad(LayerFor(p.tex), x0, y0, x0 + R(p.w * kx), y0 + R(p.h * k), p.u0, p.vTop, p.u1, p.vBottom, c, tint.HasValue ? ModeShape : ModeSprite);
        }

        /// Centred on (x, y).
        public void Mid(in Pic p, float x, float y, float k = 1f, float a = 1f, Color? tint = null, float kx = -1f)
            => Spr(p, x - p.cw * (kx < 0f ? k : kx) / 2f, y - p.ch * k / 2f, k, a, tint, kx);

        /// Centred on (x, y), turned by deg (clockwise) and stretched by kx, ky. Not cut by a clip.
        public void Turn(in Pic p, float x, float y, float kx, float ky, float deg = 0f, float a = 1f, Color? tint = null)
        {
            if (!p.Ok || kx <= 0f || ky <= 0f) return;
            Color c = tint ?? Color.white;
            c.a = tint.HasValue ? Veil(c, a * st.a) : Mathf.Clamp01(a * st.a);
            if (c.a <= 0f) return;
            var l = LayerFor(p.tex); int b = l.verts.Count;
            float r = deg * Mathf.Deg2Rad, cs = Mathf.Cos(r), sn = Mathf.Sin(r), x0 = p.ox - p.cw / 2f, y0 = p.oy - p.ch / 2f;
            var v = UIVertex.simpleVert; v.color = c; v.uv1 = tint.HasValue ? ModeShape : ModeSprite;
            for (int i = 0; i < 4; i++)
            {
                bool right = i == 1 || i == 2, low = i > 1;
                float dx = (x0 + (right ? p.w : 0f)) * kx, dy = (y0 + (low ? p.h : 0f)) * ky;
                v.position = new Vector3((st.tx + (x + dx * cs - dy * sn) * st.s) * Px, -(st.ty + (y + dx * sn + dy * cs) * st.s) * Px);
                v.uv0 = new Vector2(right ? p.u1 : p.u0, low ? p.vBottom : p.vTop); l.verts.Add(v);
            }
            l.tris.Add(b); l.tris.Add(b + 1); l.tris.Add(b + 2); l.tris.Add(b); l.tris.Add(b + 2); l.tris.Add(b + 3);
        }

        /// Rows [r0, r1) of the drawn part of a sprite, its top left corner at (x, y).
        public void Rows(in Pic p, float x, float y, float r0, float r1, float k, Color? tint = null, float a = 1f)
        {
            if (!p.Ok || r1 <= r0) return;
            Color c = tint ?? Color.white; c.a = tint.HasValue ? Veil(c, a * st.a) : Mathf.Clamp01(a * st.a);
            float v0 = Mathf.Lerp(p.vTop, p.vBottom, r0 / p.h), v1 = Mathf.Lerp(p.vTop, p.vBottom, r1 / p.h);
            Quad(LayerFor(p.tex), R(x), R(y), R(x) + p.w * k, R(y) + (r1 - r0) * k, p.u0, v0, p.u1, v1, c, tint.HasValue ? ModeShape : ModeSprite);
        }

        /// Nine-sliced piece of Art/UI.
        public void Nine(string ui, float x, float y, float w, float h, float a = 1f)
        {
            var s = Art.UI(ui); var p = Of(s);
            if (!p.Ok) return;
            x = R(x); y = R(y); w = R(w); h = R(h);
            float full = s.border.x / Art.Density(p.tex), b = Mathf.Min(full, Mathf.Min(w, h) / 2f);     // a small piece shrinks its corners
            var l = LayerFor(p.tex);
            Color32 c = new Color(1f, 1f, 1f, Mathf.Clamp01(a * st.a));
            float du = (p.u1 - p.u0) / p.w * full, dv = (p.vBottom - p.vTop) / p.h * full;
            for (int i = 0; i < 3; i++)
                for (int j = 0; j < 3; j++)
                    Quad(l, i == 0 ? x : i == 1 ? x + b : x + w - b, j == 0 ? y : j == 1 ? y + b : y + h - b,
                        i == 0 ? x + b : i == 1 ? x + w - b : x + w, j == 0 ? y + b : j == 1 ? y + h - b : y + h,
                        i == 0 ? p.u0 : i == 1 ? p.u0 + du : p.u1 - du, j == 0 ? p.vTop : j == 1 ? p.vTop + dv : p.vBottom - dv,
                        i == 0 ? p.u0 + du : i == 1 ? p.u1 - du : p.u1, j == 0 ? p.vTop + dv : j == 1 ? p.vBottom - dv : p.vBottom, c, ModeSprite);
        }

        /// One frame of an effect sheet (Art/Meta first, then the battle effects of Art/Vfx) t seconds after its start,
        /// its origin at (x, y). Draws nothing before the start and after the end.
        public void Fx(string key, float x, float y, float t, float k = 1f, float a = 1f)
        {
            if (t < 0f) return;
            var m = MetaArt.Get(key);
            if (m != null)
            {
                int i = (int)(t * m.fps);
                if (i >= m.frames.Length) { if (!m.loop) return; i %= m.frames.Length; }
                Spr(Of(key, i), x - m.px * k, y - m.py * k, k, a);
                return;
            }
            var d = Art.Vfx(key);
            if (d == null) return;
            int j = (int)(t * d.fps);
            if (j >= d.frames.Length) { if (!d.loop) return; j %= d.frames.Length; }
            var s = d.frames[j]; float dn = Art.Density(s.texture);
            Spr(Of(s), x - s.pivot.x / dn * k, y - (s.rect.height - s.pivot.y) / dn * k, k, a);
        }

        // ---------------- light rays ----------------
        static readonly string[] RampIds = { "_C0", "_C1", "_C2", "_C3", "_C4" };
        /// Turning rays around (cx, cy) between the rows y0 and y1; ramp of 5 colours from the rim to the core.
        public void Rays(float cx, float cy, Color[] ramp, float count, float turn, float radius, float y0, float y1, float x0 = 0f, float x1 = 360f)
        {
            var l = Next(Art.White, true);
            for (int i = 0; i < 5; i++) l.raysMat.SetColor(RampIds[i], ramp[Mathf.Min(i, ramp.Length - 1)]);
            l.raysMat.SetVector("_Ray", new Vector4(cx, cy, count, turn % 1f)); l.raysMat.SetFloat("_Rad", radius);
            Quad(l, x0, y0, x1, y1, x0, y0, x1, y1, new Color(1f, 1f, 1f, st.a), ModeSprite);
            cur = null;
        }

        // ---------------- text ----------------
        const float FontPx = 0.03f;      // grid pixels per font pixel and per unit of `size`: capitals are 0.66 x size tall

        public static float TextWidth(string s, float size)
        {
            var f = PixelFont.Get("font_pxb"); int w = 0;
            foreach (char ch in s) if (f.TryGet(ch, out var g)) w += g.adv;
            return w * FontPx * size;
        }

        /// Outlined text on the base line y. align: 0 left, 1 centre, 2 right. Returns the width.
        public float Text(string s, float x, float y, float size, Color col, int align = 0, float k = 1f, float a = 1f)
        {
            float w = TextWidth(s, size) * k;
            a *= st.a;
            if (a <= 0.01f || k <= 0.01f || string.IsNullOrEmpty(s)) return w;
            var f = PixelFont.Get("font_pxb");
            if (!f.tex) return w;
            var l = LayerFor(f.tex);
            float u = FontPx * size * k, x0 = align == 1 ? x - w / 2f : align == 2 ? x - w : x;
            x0 = Mathf.Round(x0 * Px) / Px;
            float tw = f.tex.width / (float)f.texels, th = f.tex.height / (float)f.texels;
            Color32 main = new Color(col.r, col.g, col.b, a), line = new Color(Pal.Ink.r, Pal.Ink.g, Pal.Ink.b, a);
            for (int p = 0; p < 2; p++)      // all outlines first, the letters on top
            {
                bool top = p == 1;
                float pen = x0;
                foreach (char ch in s)
                {
                    if (!f.TryGet(ch, out var g)) continue;
                    if (!top) g = g.Outline;
                    if (g.w > 0 && g.h > 0)
                    {
                        float gx = pen + (g.xo - 1) * u, gy = y + (g.yo - 1 - f.ascent) * u;
                        Quad(l, gx, gy, gx + (g.w + 2) * u, gy + (g.h + 2) * u, (g.x - 1) / tw, 1f - (g.y - 1) / th, (g.x + g.w + 1) / tw, 1f - (g.y + g.h + 1) / th, top ? main : line, ModeSprite);
                    }
                    pen += g.adv * u;
                }
            }
            return w;
        }

        /// Small icon + text; y is the middle of the icon.
        public void Chip(string icon, string s, float x, float y, float size, Color col)
        {
            Mid(Of("s/" + icon), x + 7f, y);
            Text(s, x + 17f, y + size * 0.36f, size, col);
        }

        // ---------------- timing helpers ----------------
        public static float Seg(float t, float a, float b) => Mathf.Clamp01((t - a) / (b - a));
        public static float OutBack(float x) { const float s = 1.9f; x -= 1f; return 1f + (s + 1f) * x * x * x + s * x * x; }
        /// Fixed pseudo-random number in 0..1 for an index.
        public static float Rnd(float i) { float v = Mathf.Sin(i * 127.1f + 311.7f) * 43758.547f; return v - Mathf.Floor(v); }
        /// Invisible button over part of a drawn picture (grid pixels from the parent's top left).
        public static Button Hot(Transform parent, float x, float y, float w, float h, Action onClick)
        {
            var im = UI.Solid(parent, new Color(0f, 0f, 0f, 0f), true, "hot").TL(x * Px, y * Px, w * Px, h * Px);
            var b = im.gameObject.AddComponent<Button>();
            b.transition = Selectable.Transition.None;
            b.onClick.AddListener(() => { Sfx.Play("ui_click"); onClick(); });
            return b;
        }
    }
}
