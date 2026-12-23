using System;
using UnityEngine;
using UnityEngine.UI;

namespace SB
{
    /// FTUE overlay: a bouncing hand + speech bubble pointing at a UI element or a world position.
    /// With force = true everything except the target is dimmed and blocked.
    /// The caller clears the step (Tutorial.Clear) when the expected action happened.
    public static class Tutorial
    {
        static TutorialOverlay cur;
        public static bool Active => cur;
        /// Height (canvas units from the bottom) of a panel the bubble should stay out of; a target inside it gets
        /// its bubble just above the panel instead of on top of the neighbouring controls. 0 = no such panel.
        public static float BubbleFloor;

        public static void Clear()
        {
            if (cur) UnityEngine.Object.Destroy(cur.gameObject);
            cur = null;
        }

        static TutorialOverlay Make()
        {
            Clear();
            var rt = UI.Rect(Game.I.topLayer, "Tutorial").Fill();
            cur = rt.gameObject.AddComponent<TutorialOverlay>();
            return cur;
        }

        /// Point at a UI element.
        public static void Point(RectTransform target, string text, bool force = true)
        {
            if (!target) return;
            var o = Make();
            o.target = target; o.force = force; o.text = text; o.hasTarget = true;
            o.Build();
        }

        /// Point at a world position (radius in tiles defines the highlighted square).
        public static void PointWorld(Vector3 world, float radius, string text, bool force = false)
        {
            var o = Make();
            o.worldPos = world; o.worldRadius = radius; o.useWorld = true; o.force = force; o.text = text; o.hasTarget = true;
            o.Build();
        }

        /// Modal message, tap anywhere to continue.
        public static void Message(string text, Action onContinue)
        {
            var o = Make();
            o.text = text; o.onContinue = onContinue; o.hasTarget = false;
            o.Build();
        }

        /// Small non-blocking hint bubble near the top of the screen.
        public static void Hint(string text, float yFromTop = 420)
        {
            var o = Make();
            o.text = text; o.hasTarget = false; o.hintOnly = true; o.hintY = yFromTop;
            o.Build();
        }
    }

    public class TutorialOverlay : MonoBehaviour
    {
        public RectTransform target;
        public bool hasTarget, force, useWorld, hintOnly;
        public Vector3 worldPos; public float worldRadius = 1f;
        public string text;
        public Action onContinue;
        public float hintY;

        RectTransform self, hand, bubble;
        readonly RectTransform[] dims = new RectTransform[4];
        float t;
        static readonly Vector3[] corners = new Vector3[4];

        public void Build()
        {
            self = (RectTransform)transform;
            if (FieldSkin.InRun || FieldSkin.InCamp) gameObject.AddComponent<FieldSkin>();
            if (hasTarget && force)
                for (int i = 0; i < 4; i++) dims[i] = UI.Solid(self, new Color(0.05f, 0.04f, 0.1f, 0.6f), true, "dim" + i).RT();
            if (!hasTarget && !hintOnly)
            {
                var dim = UI.Solid(self, new Color(0.05f, 0.04f, 0.1f, 0.6f), true, "dim").Fill();
                var b = dim.gameObject.AddComponent<Button>(); b.transition = Selectable.Transition.None;
                b.onClick.AddListener(() => { var cb = onContinue; Tutorial.Clear(); Sfx.Play("ui_click"); cb?.Invoke(); });
            }
            if (!string.IsNullOrEmpty(text))
            {
                var p = UI.Panel(self, "panel_parchment", false, "bubble");
                bubble = p.RT();
                var l = UI.Label(bubble, text, 3, Pal.Ink, TextAnchor.MiddleCenter);
                float w = Mathf.Min(900, Mathf.Max(360, l.PreferredWidth() + 90));
                float h = l.HeightFor(w - 80) + 70;
                if (!hasTarget && !hintOnly)
                {
                    h += 50;
                    var tap = UI.Label(bubble, "- tap to continue -", 2, Pal.Brown, TextAnchor.LowerCenter);
                    tap.Fill(10, 16, 10, 10);
                    l.Fill(40, 50, 40, 26);
                }
                else l.Fill(40, 30, 40, 26);
                bubble.anchorMin = bubble.anchorMax = bubble.pivot = new Vector2(0.5f, 0.5f);
                bubble.sizeDelta = new Vector2(w, h);
                if (hintOnly)
                {
                    bubble.anchorMin = bubble.anchorMax = new Vector2(0.5f, 1); bubble.pivot = new Vector2(0.5f, 1);
                    bubble.anchoredPosition = new Vector2(0, -hintY);
                }
                Tw.PopIn(bubble);
            }
            if (hasTarget)
            {
                var hi = UI.Icon(self, "hand", 120);
                hand = hi.RT(); hand.pivot = new Vector2(0.2f, 0.85f);
            }
            if (hintOnly) { var cg = gameObject.AddComponent<CanvasGroup>(); cg.blocksRaycasts = false; }
            LateUpdate();
        }

        bool TargetRect(out Rect r)
        {
            r = default;
            if (useWorld)
            {
                Vector2 a = self.InverseTransformPoint(WorldOnCanvas(worldPos + new Vector3(-worldRadius, -worldRadius * 0.4f)));
                Vector2 b = self.InverseTransformPoint(WorldOnCanvas(worldPos + new Vector3(worldRadius, worldRadius * 1.8f)));
                r = Rect.MinMaxRect(a.x, a.y, b.x, b.y);
                return true;
            }
            if (!target) return false;
            target.GetWorldCorners(corners);
            Vector2 mn = self.InverseTransformPoint(corners[0]), mx = self.InverseTransformPoint(corners[2]);
            r = Rect.MinMaxRect(mn.x - 12, mn.y - 12, mx.x + 12, mx.y + 12);
            return true;
        }

        Vector3 WorldOnCanvas(Vector3 w)
        {
            // the canvas plane sits in front of the camera; x/y map 1:1 because the camera is orthographic
            return new Vector3(w.x, w.y, Game.I.canvasRT.position.z);
        }

        void LateUpdate()
        {
            if (!self) return;
            t += Time.unscaledDeltaTime;
            if (!hasTarget) return;
            if (!TargetRect(out var r)) { Tutorial.Clear(); return; }
            var full = self.rect;
            if (force)
            {
                SetRect(dims[0], full.xMin, r.yMax, full.xMax, full.yMax);  // top
                SetRect(dims[1], full.xMin, full.yMin, full.xMax, r.yMin);  // bottom
                SetRect(dims[2], full.xMin, r.yMin, r.xMin, r.yMax);        // left
                SetRect(dims[3], r.xMax, r.yMin, full.xMax, r.yMax);        // right
            }
            float bob = Mathf.Abs(Mathf.Sin(t * 5f)) * 26f;
            if (hand)
            {
                hand.anchorMin = hand.anchorMax = new Vector2(0.5f, 0.5f);
                hand.anchoredPosition = new Vector2(r.center.x + 10 + bob * 0.5f, r.center.y - 10 - bob);
            }
            if (bubble)
            {
                float bh = bubble.sizeDelta.y, bw = bubble.sizeDelta.x;
                bool above = r.center.y < full.center.y + full.height * 0.15f;
                float y = above ? r.yMax + 60 + bh / 2f : r.yMin - 170 - bh / 2f;
                if (Tutorial.BubbleFloor > 0 && r.yMax < full.yMin + Tutorial.BubbleFloor) y = full.yMin + Tutorial.BubbleFloor + 30 + bh / 2f;
                y = Mathf.Clamp(y, full.yMin + bh / 2f + 20, full.yMax - bh / 2f - 20);
                float x = Mathf.Clamp(r.center.x, full.xMin + bw / 2f + 20, full.xMax - bw / 2f - 20);
                bubble.anchoredPosition = new Vector2(x, y);
            }
        }

        static void SetRect(RectTransform rt, float x0, float y0, float x1, float y1)
        {
            if (!rt) return;
            rt.anchorMin = rt.anchorMax = new Vector2(0.5f, 0.5f); rt.pivot = new Vector2(0, 0);
            rt.anchoredPosition = new Vector2(x0, y0);
            rt.sizeDelta = new Vector2(Mathf.Max(0, x1 - x0), Mathf.Max(0, y1 - y0));
        }
    }
}
