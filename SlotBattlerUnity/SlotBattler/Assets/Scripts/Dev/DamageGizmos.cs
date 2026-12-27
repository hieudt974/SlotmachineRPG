using System.Collections.Generic;
using UnityEngine;
using UnityEngine.UI;
using Shape = SB.BattleSim.AreaShape;

namespace SB
{
    // Game-view overlay. Uses simulation time so slow motion and pause preserve the hit test.
    [RequireComponent(typeof(CanvasRenderer))]
    public sealed class DamageGizmos : MaskableGraphic
    {
        public override Texture mainTexture => Art.White;
        struct Area
        {
            public Shape shape;
            public Vector2 origin, dir;
            public float range, param, time;
            public bool support;
        }

        const float Lifetime = .85f;
        readonly List<Area> areas = new List<Area>();
        BattleSim battle;
        Vector2 lastPos;
        float lastTime;

        internal void Bind(BattleSim next)
        {
            if (battle != null) { battle.onDamageArea -= Record; battle.onSupportArea -= Support; }
            battle = next;
            areas.Clear();
            if (battle != null) { battle.onDamageArea += Record; battle.onSupportArea += Support; }
            SetVerticesDirty();
        }

        void Support(Vector2 origin, float range) => Add(Shape.Circle, origin, Vector2.zero, range, 0, true);
        void Record(Shape shape, Vector2 origin, Vector2 dir, float range, float param) => Add(shape, origin, dir, range, param, false);

        void Add(Shape shape, Vector2 origin, Vector2 dir, float range, float param, bool support)
        {
            // Refresh repeated ticks without darkening stationary beams or zones.
            for (int i = areas.Count - 1; i >= 0; --i)
            {
                var a = areas[i];
                if (a.shape == shape && a.origin == origin && a.dir == dir &&
                    a.range == range && a.param == param && a.support == support) areas.RemoveAt(i);
            }
            if (areas.Count >= 64) areas.RemoveAt(0);
            areas.Add(new Area { shape = shape, origin = origin, dir = dir,
                range = range, param = param, time = battle.time, support = support });
            SetVerticesDirty();
        }

        void LateUpdate()
        {
            if (battle == null) return;
            var target = battle.previewTarget;
            if (lastTime == battle.time && lastPos == target.pos) return;
            lastTime = battle.time;
            lastPos = target.pos;
            for (int i = areas.Count - 1; i >= 0; i--)
                if (battle.time - areas[i].time >= Lifetime) areas.RemoveAt(i);
            SetVerticesDirty();
        }

        static void Quad(VertexHelper v, Vector2 a, Vector2 b, Vector2 c, Vector2 d, Color tint)
        {
            int i = v.currentVertCount;
            v.AddVert(a, tint, Vector2.zero);
            v.AddVert(b, tint, Vector2.zero);
            v.AddVert(c, tint, Vector2.zero);
            v.AddVert(d, tint, Vector2.zero);
            v.AddTriangle(i, i + 1, i + 2);
            v.AddTriangle(i, i + 2, i + 3);
        }

        static void Edge(VertexHelper v, Vector2 a, Vector2 b, Color tint)
        {
            var n = Vector2.Perpendicular(b - a).normalized * 1.8f;
            Quad(v, a - n, a + n, b + n, b - n, tint);
        }

        static void Arc(VertexHelper v, Vector2 center, float r, float angle, float span, Color tint)
        {
            int steps = Mathf.CeilToInt(span / 5f);
            Vector2 prev = center;
            var fill = tint;
            fill.a *= .12f;
            for (int i = 0; i <= steps; i++)
            {
                float t = angle + (i / (float)steps - .5f) * span * Mathf.Deg2Rad;
                var p = center + new Vector2(Mathf.Cos(t), Mathf.Sin(t)) * r;
                if (i > 0)
                {
                    Quad(v, center, prev, p, center, fill);
                    Edge(v, prev, p, tint);
                }
                if (span < 360 && (i == 0 || i == steps)) Edge(v, center, p, tint);
                prev = p;
            }
        }

        protected override void OnPopulateMesh(VertexHelper v)
        {
            v.Clear();
            if (battle == null || !Game.I) return;
            float scale = 1f / Game.I.TilesPerUnit;
            foreach (var a in areas)
            {
                float alpha = Mathf.Clamp01((Lifetime - (battle.time - a.time)) / .42f);
                var tint = a.support ? new Color(.3f, 1f, .35f, alpha) : new Color(1f, .34f, .14f, alpha);      // green: heals, shields and buffs
                var start = Game.I.WorldToCanvas(a.origin);
                float size = a.range * scale;
                if (a.shape == Shape.Line)
                {
                    var end = start + a.dir * size;
                    var n = Vector2.Perpendicular(a.dir) * (a.param * scale);
                    var fill = tint;
                    fill.a *= .12f;
                    Quad(v, start - n, start + n, end + n, end - n, fill);
                    Edge(v, start - n, start + n, tint);
                    Edge(v, end - n, end + n, tint);
                    Edge(v, start + n, end + n, tint);
                    Edge(v, start - n, end - n, tint);
                }
                else if (a.shape == Shape.Cone)
                {
                    Arc(v, start, size, Mathf.Atan2(a.dir.y, a.dir.x), a.param, tint);
                    // InCone also accepts targets closer than 0.6, regardless of angle.
                    Arc(v, start, .6f * scale, 0, 360, tint);
                }
                else Arc(v, start, size, 0, 360, tint);
                Edge(v, start - Vector2.right * 8, start + Vector2.right * 8, tint);
                Edge(v, start - Vector2.up * 8, start + Vector2.up * 8, tint);
            }
            foreach (var team in new[] { battle.heroes, battle.enemies })
                foreach (var u in team)
                    if (!u.dead && !u.away) Arc(v, Game.I.WorldToCanvas(u.Center), u.hit * scale, 0, 360, u.isHero ? new Color(.35f, .75f, 1f) : Color.cyan);
            // shots hit when their circle meets the one of the target
            foreach (var p in battle.projectiles) Arc(v, Game.I.WorldToCanvas(p.pos), p.radius * p.scale * scale, 0, 360, Color.yellow);
        }
    }
}
