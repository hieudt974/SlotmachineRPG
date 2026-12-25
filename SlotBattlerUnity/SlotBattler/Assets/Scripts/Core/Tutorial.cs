using System;
using System.Text.RegularExpressions;
using UnityEngine;
using UnityEngine.UI;

namespace SB
{
    /// FTUE overlay: the Joker explains the step in a speech bubble, a bouncing hand points at a UI element.
    /// With force = true everything except the target is dimmed and blocked.
    /// The caller clears the step (Tutorial.Clear) when the expected action happened.
    public static class Tutorial
    {
        static TutorialOverlay cur;
        public static bool Active => cur;
        /// Height (canvas units from the bottom) of a panel the bubble should stay out of; the Joker then speaks from just
        /// above it, over the wall, so the field stays free. 0 = no such panel.
        public static float BubbleFloor;

        public static void Clear()
        {
            if (cur) UnityEngine.Object.Destroy(cur.gameObject);
            cur = null;
        }

        static TutorialOverlay Make(string text)
        {
            Clear();
            var rt = UI.Rect(Game.I.topLayer, "Tutorial").Fill();
            cur = rt.gameObject.AddComponent<TutorialOverlay>();
            cur.text = text; cur.floor = BubbleFloor;
            return cur;
        }

        /// Point at a UI element.
        public static void Point(RectTransform target, string text, bool force = true)
        {
            if (!target) return;
            var o = Make(text);
            o.target = target; o.force = force; o.hasTarget = true;
            o.Build();
        }

        /// Teach a drag on the field. The Joker stands on the panel of this height at the bottom of the screen, which is
        /// blocked except for the lit element; the field stays bright and free. pair gives the two world points the hand
        /// moves between (asked again on every loop), null = hide the hand.
        public static void Drag(RectTransform lit, float panelH, Func<(Vector2 from, Vector2 to)?> pair, string text)
        {
            var o = Make(text);
            o.target = lit; o.force = true; o.hasTarget = true; o.useWorld = true; o.pair = pair; o.panelH = panelH;
            o.Build();
        }

        /// Modal message, tap anywhere to continue.
        public static void Message(string text, Action onContinue)
        {
            var o = Make(text);
            o.onContinue = onContinue;
            o.Build();
        }

        /// Non-blocking hint. floor = canvas units from the bottom the bubble stands on (< 0 = BubbleFloor),
        /// life = seconds until it goes away (0 = when the caller clears it).
        public static void Hint(string text, float floor = -1f, float life = 0f)
        {
            var o = Make(text);
            o.hintOnly = true; o.life = life;
            if (floor >= 0f) o.floor = floor;
            o.Build();
        }
    }

    public class TutorialOverlay : MonoBehaviour
    {
        public RectTransform target;
        public bool hasTarget, force, useWorld, hintOnly;
        public string text;
        public Action onContinue;
        public Func<(Vector2 from, Vector2 to)?> pair;
        public float floor, panelH, life;

        const float JokerX = 8f, Gap = 6f, Margin = 20f, TalkTime = 1.5f, DragLoop = 1.7f;
        /// Words in capitals (SPIN, DRAG, XP ..) are the ones to act on: they get this colour.
        const string Accent = "<#c4301c>$0</>";

        RectTransform self, hand, bubble, joker, ticks;
        Image face, handImg;
        CanvasGroup group;
        readonly RectTransform[] dims = new RectTransform[4];
        float t;
        (Vector2 from, Vector2 to)? path; int loop = -1;
        static readonly Vector3[] corners = new Vector3[4];

        bool Modal => !hasTarget && !hintOnly;

        public void Build()
        {
            self = (RectTransform)transform;
            if (FieldSkin.InRun || FieldSkin.InCamp) gameObject.AddComponent<FieldSkin>();
            group = gameObject.AddComponent<CanvasGroup>();
            if (hintOnly) group.blocksRaycasts = false;
            var shade = new Color(0.05f, 0.04f, 0.1f, 0.6f);
            if (hasTarget && force)
                for (int i = 0; i < 4; i++) dims[i] = UI.Solid(self, shade, true, "dim" + i).RT();
            if (Modal)
            {
                var dim = UI.Solid(self, shade, true, "dim").Fill();
                var b = dim.gameObject.AddComponent<Button>(); b.transition = Selectable.Transition.None;
                b.onClick.AddListener(() => { var cb = onContinue; Tutorial.Clear(); Sfx.Play("ui_click"); cb?.Invoke(); });
            }
            BuildGuide(pair != null ? 4 : 3);
            if (hasTarget)
            {
                handImg = UI.Icon(self, "hand", 120);
                hand = handImg.RT();
                hand.anchorMin = hand.anchorMax = new Vector2(0.5f, 0.5f);
                hand.pivot = pair != null ? new Vector2(0.41f, 0.95f) : new Vector2(0.2f, 0.85f);     // dragging: the fingertip
            }
            LateUpdate();
            Tw.PopIn(bubble); Tw.PopIn(joker);
        }

        /// The Joker on the left and his words on the right. zoom = canvas units per art pixel of the Joker.
        void BuildGuide(int zoom)
        {
            face = UI.Img(self, FieldSkin.Panel("guide_joker"), false, "joker");
            joker = face.RT();
            joker.sizeDelta = face.sprite.rect.size * (zoom / (float)Art.K);
            var tk = UI.Img(joker, FieldSkin.Panel("guide_ticks"), false, "ticks");
            ticks = tk.RT(); ticks.TL(4, -2 * zoom, 28 * zoom, 24 * zoom);

            var p = UI.Img(self, FieldSkin.Panel("guide_bubble"), false, "bubble");
            p.type = Image.Type.Sliced;
            bubble = p.RT();
            var l = UI.Label(bubble, Regex.Replace(text ?? "", @"\b[A-Z]{2,}\b", Accent), 3, Pal.Ink, TextAnchor.MiddleCenter);
            float max = 1080 - JokerX - joker.sizeDelta.x - Gap - Margin;
            float w = Mathf.Min(max, Mathf.Max(360, l.PreferredWidth() + 74));
            float h = l.HeightFor(w - 64) + 48;
            if (Modal)
            {
                h += 40;
                UI.Label(bubble, "- tap to continue -", 2, Pal.Brown, TextAnchor.LowerCenter).Fill(10, 20, 10, 10);
                l.Fill(32, 64, 32, 22);
            }
            else l.Fill(32, 26, 32, 22);
            bubble.sizeDelta = new Vector2(w, h);
            UI.Img(bubble, FieldSkin.Panel("guide_tail"), false, "tail").BL(20, -45, 60, 54);
            foreach (var rt in new[] { joker, bubble }) { rt.anchorMin = rt.anchorMax = new Vector2(0.5f, 0f); rt.pivot = new Vector2(0.5f, 0.5f); }
        }

        /// Stand the bubble with its lower edge at y (from the bottom of the screen); the Joker's face is beside its tail.
        void PlaceGuide(float y)
        {
            Vector2 js = joker.sizeDelta, bs = bubble.sizeDelta;
            float left = -540f + JokerX;
            y = Mathf.Clamp(y, 60f, self.rect.height - bs.y - Margin);
            bubble.anchoredPosition = new Vector2(left + js.x + Gap + bs.x / 2f, y + bs.y / 2f);
            joker.anchoredPosition = new Vector2(left + js.x / 2f, Mathf.Max(6f, y - js.y * 0.33f) + js.y / 2f + Mathf.Round(Mathf.Sin(t * 2.6f) * 2f) * 3f);
        }

        void Animate()
        {
            bool talk = t < TalkTime && Mathf.Repeat(t, 0.24f) < 0.12f;
            bool blink = t >= TalkTime && Mathf.Repeat(t, 2.8f) > 2.66f;
            face.sprite = FieldSkin.Panel(talk ? "guide_joker_talk" : blink ? "guide_joker_blink" : "guide_joker");
            ticks.gameObject.SetActive(t < TalkTime && Mathf.Repeat(t, 0.5f) < 0.32f);
        }

        bool TargetRect(out Rect r)
        {
            r = default;
            if (!target) return false;
            target.GetWorldCorners(corners);
            Vector2 mn = self.InverseTransformPoint(corners[0]), mx = self.InverseTransformPoint(corners[2]);
            r = Rect.MinMaxRect(mn.x - 12, mn.y - 12, mx.x + 12, mx.y + 12);
            return true;
        }

        void LateUpdate()
        {
            if (!self) return;
            t += Time.unscaledDeltaTime;
            if (life > 0f && t > life) { Tutorial.Clear(); return; }
            // a popup (pause menu, hero evolution) has the word: these steps wait behind it
            if (hintOnly || pair != null)
            {
                bool wait = Popup.open.Count > 0;
                group.alpha = wait ? 0f : 1f;
                group.blocksRaycasts = !wait && !hintOnly;
            }
            Animate();
            var full = self.rect;
            if (!hasTarget) { PlaceGuide(floor + 10f); return; }
            if (!TargetRect(out var r)) { Tutorial.Clear(); return; }
            if (force)
            {
                float top = pair != null ? full.yMin + panelH : full.yMax;
                SetRect(dims[0], full.xMin, r.yMax, full.xMax, top);        // top
                SetRect(dims[1], full.xMin, full.yMin, full.xMax, r.yMin);  // bottom
                SetRect(dims[2], full.xMin, r.yMin, r.xMin, r.yMax);        // left
                SetRect(dims[3], r.xMax, r.yMin, full.xMax, r.yMax);        // right
            }
            if (pair != null)
            {
                PlaceGuide(r.yMin - full.yMin - 30f - bubble.sizeDelta.y);  // right under the lit counter
                DragHand();
                return;
            }
            float bob = Mathf.Abs(Mathf.Sin(t * 5f)) * 26f;
            hand.anchoredPosition = new Vector2(r.center.x + 10 + bob * 0.5f, r.center.y - 10 - bob);
            float bh = bubble.sizeDelta.y;
            bool above = r.center.y < full.center.y + full.height * 0.15f;
            float y = above ? r.yMax + 100 : r.yMin - 170 - bh;
            if (floor > 0 && r.yMax < full.yMin + floor) y = full.yMin + floor + 10;
            PlaceGuide(y - full.yMin);
        }

        /// The hand presses on one hero, carries it over to the other one, lets go and starts again.
        void DragHand()
        {
            int n = Mathf.FloorToInt(t / DragLoop);
            if (n != loop) { loop = n; path = pair(); }
            bool show = path != null && pair() != null;
            handImg.enabled = show;
            if (!show) return;
            float k = Mathf.Repeat(t, DragLoop) / DragLoop;
            float go = Tw.InOut(Mathf.Clamp01((k - 0.2f) / 0.5f));
            hand.anchoredPosition = Vector2.Lerp(Game.I.WorldToCanvas(path.Value.from), Game.I.WorldToCanvas(path.Value.to), go);
            hand.localScale = Vector3.one * (k > 0.12f && k < 0.78f ? 0.88f : 1f);
            handImg.color = new Color(1, 1, 1, Mathf.Clamp01(k / 0.08f) * Mathf.Clamp01((1f - k) / 0.12f));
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
