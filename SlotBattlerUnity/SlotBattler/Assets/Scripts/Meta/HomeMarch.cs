using System.Collections.Generic;
using UnityEngine;
using UnityEngine.UI;

namespace SB
{
    // One batched UI mesh. Draw the far props first so the crest hides their bases.
    [RequireComponent(typeof(CanvasRenderer))]
    public sealed class HomeMarch : MaskableGraphic
    {
        const float Crest = 487, Summit = .81f, Focal = 205, Loop = 768;
        // Road and props share the atlas: stay this far from their border, or filtering draws one as a thin line on the other.
        const float Inset = 2;
        const int Columns = 18;
        // The atlas of build_bg.py: the road, then 3 x 2 cells with the things of the verge, their feet Foot below the top of a cell.
        const float AtlasW = 384, AtlasH = 968, CellW = 128, CellH = 100, Foot = 88;
        Texture2D atlas;

        /// Canvas units from the top of the page to the crest. A taller page has more sky and more road.
        public static float CrestY(float h) => (Crest - 75) / 785 * h;
        /// How much larger the far view and the things of the verge are on a tall page, the same in both directions.
        public static float Zoom(float h) => Mathf.Clamp(1 + (h / 1570 - 1) * .35f, 1, 1.25f);
        /// The part of the picture of the far view (540 wide, 540 high, more sky on top) that fills a w x h page and `above` units over it.
        /// It is never stretched: it grows around the point where the crest hides it.
        public static Rect ViewUv(Texture tex, float w, float h, float above)
        {
            const float Horizon = Crest - 8;      // row of the square that lies on the crest
            float rows = 540f * tex.height / tex.width, unit = w / 540 * Zoom(h), crest = CrestY(h);
            float top = rows - 540 + Horizon - (crest + above) / unit, bottom = rows - 540 + Horizon + (h - crest) / unit;
            return new Rect(.5f - .5f / Zoom(h), 1 - bottom / rows, 1 / Zoom(h), (bottom - top) / rows);
        }

        public override Texture mainTexture => atlas;
        Rect area;
        internal double Way => way;
        double way;                 // walked so far, in units of the road
        float travel;               // the same within the loop of the verge
        // On a tall page the rows are further apart: the picture of the road runs `dense` times as fast, so its pebbles stay round.
        // `road` is its row under the viewer.
        float dense = 1, road;

        public void Bind(string theme)
        {
            raycastTarget = false;
            atlas = Art.Tex("Home/March/" + theme);
            SetAllDirty();
            // The page is rebuilt while it shows (energy spent, a reward): the first Update comes a frame late, the road would flash its start.
            Sample(Time.unscaledTimeAsDouble);
        }

        void Update() => Sample(Time.unscaledTimeAsDouble);

        public void Sample(double seconds)
        {
            if (seconds * 32.5 == way) return;
            way = seconds * 32.5;
            travel = Mathf.Repeat((float)(way % Loop), Loop);
            SetVerticesDirty();
        }

        static float Curve(float x) => 20 * ((x - 270) / 270) * ((x - 270) / 270);
        static float Slope(float k) => 425 * k * k / (k + .16f);

        void Point(VertexHelper mesh, float x, float y, float u, float v, Color32 tint)
        {
            mesh.AddVert(new Vector3(area.xMin + area.width * x / 540,
                area.yMax - area.height * (y - 75) / 785, 0), tint,
                new Vector2(u / AtlasW, 1 - v / AtlasH));
        }

        static void Face(VertexHelper mesh, int a, int b, int d, int e)
        {
            mesh.AddTriangle(a, b, d);
            mesh.AddTriangle(d, b, e);
        }

        void Row(VertexHelper mesh, float z, float v)
        {
            float scale = Focal / z, y = Slope(scale - Summit);
            Color32 tint = Color.Lerp(new Color(1,.96f,.91f), Color.white, y / 48);
            for (int i = 0; i <= Columns; ++i)
            {
                float x = i * (540f / Columns);
                Point(mesh, x, Crest + y + Curve(x), 192 + (x - 270) / (2 * scale), Mathf.Min(v, Loop - Inset), tint);
            }
        }

        enum Kind { Tall, Tall2, Low, Tiny, Grass, Flowers }

        struct Thing
        {
            public float at, offset, size;      // place along the loop, distance to the edge of the road
            public int side;
            public Kind kind;
            public bool flip;
        }

        static readonly Thing[] verge = Verge();

        /// Groves and open ground take turns, left and right out of step. Sorted along the road.
        static Thing[] Verge()
        {
            const int Groves = 6;
            float[] shift = { -4.9f, -6.7f, -7.5f, 9.0f, 2.6f, -0.8f, -5.5f, -7.4f, -8.6f, -1.7f, -2.2f, -4.3f };
            bool[] mirror = { false, false, true, true, true, true, false, true, true, false, true, false };
            var list = new List<Thing>();
            for (int n = 0; n < 2 * Groves; ++n)
            {
                int i = n % Groves, side = n < Groves ? -1 : 1;
                float at = (i + (side < 0 ? 0 : .5f)) * Loop / Groves + shift[n];
                bool flip = mirror[n];
                void Add(float along, float offset, Kind kind, float size, bool turned) => list.Add(new Thing {
                    at = Mathf.Repeat(at + along, Loop), offset = offset, kind = kind, size = size, side = side, flip = turned });
                // the grove, the high things at the back
                Add(0, 41, i % 3 == 1 ? Kind.Tall2 : Kind.Tall, 1.3f, flip);
                Add(-13, 23, Kind.Low, .98f, flip);
                Add(-23, 11, i % 2 == 1 ? Kind.Tiny : Kind.Grass, .95f, flip);
                if (i % 2 == 1) Add(13, 60, Kind.Tall, 1.12f, !flip);
                // the open ground up to the next one
                Add(-52, 14, Kind.Flowers, .9f, flip);
                Add(-60, 27, Kind.Grass, 1, !flip);
                Add(-78, 9, Kind.Grass, .85f, flip);
                Add(-86, 38, Kind.Flowers, .85f, !flip);
            }
            list.Sort((a, b) => a.at.CompareTo(b.at));
            return list.ToArray();
        }

        void Props(VertexHelper mesh, bool behind)
        {
            // Rows of the road are stretched over a tall page, its things are not.
            float zoom = Zoom(area.height), tall = 1 / dense;
            // Far to near. The view reaches past the end of the loop, so the list runs twice.
            for (int n = 2 * verge.Length - 1; n >= 0; --n)
            {
                var t = verge[n % verge.Length];
                float z = t.at + (n >= verge.Length ? Loop : 0) - travel;
                if (z < 99 || z > 390) continue;
                float scale = Focal / z, k = scale - Summit;
                if ((k < 0) != behind) continue;
                float angle = (road + dense * z) * (2 * Mathf.PI / Loop);      // the edge of the road as painted there
                float edge = t.side * (91 + 6 * Mathf.Sin(6 * angle + t.side) + 3 * Mathf.Sin(13 * angle)
                    + 1.5f * Mathf.Sin(29 * angle + t.side)) + 6 * Mathf.Sin(4 * angle);
                float x = 270 + (edge + t.side * t.offset) * 2 * scale;
                float size = scale * t.size * zoom, half = CellW / 2 * size;
                if (x < -half || x > 540 + half) continue;
                float delta = z - Focal / Summit;
                float y = Crest + Curve(x) + (behind ? .0128f * delta * delta : Slope(k));
                float top = y - (Foot - Inset) * size * tall, bottom = y + (CellH - Foot) * size * tall;
                float u0 = CellW * ((int)t.kind % 3), u1 = u0 + CellW;
                float v = Loop + CellH * ((int)t.kind / 3);
                if (t.flip) (u0, u1) = (u1, u0);
                int p = mesh.currentVertCount;
                Point(mesh, x - half, top, u0, v + Inset, Color.white);
                Point(mesh, x + half, top, u1, v + Inset, Color.white);
                Point(mesh, x - half, bottom, u0, v + CellH, Color.white);
                Point(mesh, x + half, bottom, u1, v + CellH, Color.white);
                Face(mesh, p, p + 1, p + 2, p + 3);
            }
        }

        protected override void OnPopulateMesh(VertexHelper mesh)
        {
            mesh.Clear();
            if (!atlas) return;
            area = rectTransform.rect;
            dense = area.height / 785 / (area.width / 540);
            road = Mathf.Repeat((float)(way * dense % Loop), Loop);
            Props(mesh,true);
            // Split exactly at the texture seam, keeping the atlas in clamp mode.
            float z = Focal / Summit;
            while (z > 99)
            {
                float v = Mathf.Repeat(road + dense * z, Loop);
                if (v < .001f) v = Loop;
                float end = Mathf.Max(99, z - Mathf.Min(v / dense, 5));
                int p = mesh.currentVertCount;
                Row(mesh,z,v);
                Row(mesh,end,Mathf.Max(0,v-dense*(z-end)));
                for (int i = p; i < p + Columns; ++i)
                    Face(mesh,i,i+1,i+Columns+1,i+Columns+2);
                z = end;
            }
            Props(mesh,false);
        }
    }
}

