using UnityEngine;
using UnityEngine.UI;

namespace SB
{
    // One batched UI mesh. Draw the far props first so the crest hides their bases.
    [RequireComponent(typeof(CanvasRenderer))]
    public sealed class HomeMarch : MaskableGraphic
    {
        const float Crest = 487, Summit = .81f, Focal = 205, Loop = 768;
        const int Columns = 18;
        Texture2D atlas;
        public override Texture mainTexture => atlas;
        Rect area;
        float travel;

        public void Bind(string theme)
        {
            raycastTarget = false;
            atlas = Art.Tex("Home/March/" + theme);
            SetAllDirty();
        }

        void Update() => Sample(Time.unscaledTimeAsDouble);

        public void Sample(double seconds)
        {
            float next = Mathf.Repeat((float)(seconds * 32.5 % Loop), Loop);
            if (next == travel) return;
            travel = next;
            SetVerticesDirty();
        }

        static float Curve(float x) => 20 * ((x - 270) / 270) * ((x - 270) / 270);
        static float Slope(float k) => 425 * k * k / (k + .16f);

        void Point(VertexHelper mesh, float x, float y, float u, float v, Color32 tint)
        {
            mesh.AddVert(new Vector3(area.xMin + area.width * x / 540,
                area.yMax - area.height * (y - 75) / 785, 0), tint,
                new Vector2(u / 384, 1 - v / 864));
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
                Point(mesh, x, Crest + y + Curve(x), 192 + (x - 270) / (2 * scale), v, tint);
            }
        }

        void Props(VertexHelper mesh, bool behind)
        {
            // A repeating pair of staggered verges, sorted far to near.
            int first = Mathf.FloorToInt(travel / 8);
            for (int n = first + 49; n >= first + 10; --n)
            {
                int j = n % 96;
                float z = n * 8 + j * 37 % 7 - travel;
                if (z < 99 || z > 390) continue;
                float scale = Focal / z, k = scale - Summit;
                if ((k < 0) != behind) continue;
                int kind = j % 12 == 0 || j % 12 == 5 ? 0 : (j % 5 < 2 ? 2 : 1);
                float a = j * 8 + j * 37 % 7;
                float side = j % 2 == 0 ? -1 : 1;
                float angle = a * (2 * Mathf.PI / Loop);
                float edge = side * (91 + 6 * Mathf.Sin(6 * angle + side) + 3 * Mathf.Sin(13 * angle)
                    + 1.5f * Mathf.Sin(29 * angle + side)) + 6 * Mathf.Sin(4 * angle);
                float offset = kind == 0 ? 48 : kind == 1 ? 14 + j % 15 : j % 8 - 2;
                float x = 270 + (edge + side * offset) * 2 * scale;
                float size = scale * (1.54f + (j * 17 % 11) * .075f);
                if (x < -32 * size || x > 540 + 32 * size) continue;
                float delta = z - Focal / Summit;
                float y = Crest + Curve(x) + (behind ? .0128f * delta * delta : Slope(k));
                float top = y - 84 * size, bottom = y + 12 * size;
                float left = x - 48 * size, right = x + 48 * size;
                float u = 96 * kind;
                int p = mesh.currentVertCount;
                Point(mesh,left,top,u,768,Color.white);
                Point(mesh,right,top,u+96,768,Color.white);
                Point(mesh,left,bottom,u,864,Color.white);
                Point(mesh,right,bottom,u+96,864,Color.white);
                Face(mesh,p,p+1,p+2,p+3);
            }
        }

        protected override void OnPopulateMesh(VertexHelper mesh)
        {
            mesh.Clear();
            if (!atlas) return;
            area = rectTransform.rect;
            Props(mesh,true);
            // Split exactly at the texture seam, keeping the atlas in clamp mode.
            float z = Focal / Summit;
            while (z > 99)
            {
                float v = Mathf.Repeat(travel + z, Loop);
                if (v < .001f) v = Loop;
                float end = Mathf.Max(99, z - Mathf.Min(v, 5));
                int p = mesh.currentVertCount;
                Row(mesh,z,v);
                Row(mesh,end,v-(z-end));
                for (int i = p; i < p + Columns; ++i)
                    Face(mesh,i,i+1,i+Columns+1,i+Columns+2);
                z = end;
            }
            Props(mesh,false);
        }
    }
}

