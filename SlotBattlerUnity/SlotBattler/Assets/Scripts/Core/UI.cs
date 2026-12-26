using System;
using System.Collections;
using System.Collections.Generic;
using UnityEngine;
using UnityEngine.EventSystems;
using UnityEngine.UI;

namespace SB
{
    /// Coroutine host + tiny tween helpers (unscaled time by default, so UI keeps moving while the battle is paused/sped up).
    public class Runner : MonoBehaviour
    {
        static Runner inst;
        public static Runner I
        {
            get
            {
                if (!inst)
                {
                    var go = new GameObject("Runner");
                    DontDestroyOnLoad(go);
                    inst = go.AddComponent<Runner>();
                }
                return inst;
            }
        }
        void Update() { Tw.Now += Tw.Dt; }
    }

    public static class Tw
    {
        /// Speed of everything timed here and on the slot machine: 1 in the game, less (or 0 = frozen) in the slot test (SlotLab).
        public static float Rate = 1f;
        /// Above 0 every frame counts as this many seconds, however long it took: a test films an effect picture by picture (MetaTour.Upgrades).
        public static float Step;
        /// Unscaled frame time and clock at that speed.
        public static float Dt => Step > 0f ? Step : Time.unscaledDeltaTime * Rate;
        public static float Now;
        /// To yield in a coroutine: waits in the same time as the tweens.
        public static CustomYieldInstruction Wait(float sec) => new WaitTime(sec);
        class WaitTime : CustomYieldInstruction
        {
            float left;
            public WaitTime(float sec) { left = sec; }
            public override bool keepWaiting { get { left -= Dt; return left > 0f; } }
        }

        public static float OutCubic(float t) { t = 1 - t; return 1 - t * t * t; }
        public static float InCubic(float t) => t * t * t;
        public static float InOut(float t) => t < 0.5f ? 2 * t * t : 1 - (2 - 2 * t) * (2 - 2 * t) / 2f;
        public static float OutBack(float t) { const float c1 = 1.70158f, c3 = c1 + 1; t -= 1; return 1 + c3 * t * t * t + c1 * t * t; }
        public static float Linear(float t) => t;

        public static Coroutine Run(IEnumerator e) => Runner.I.StartCoroutine(e);
        public static void Stop(Coroutine c) { if (c != null) Runner.I.StopCoroutine(c); }

        /// Calls step(0..1 eased) every frame while owner is alive.
        public static Coroutine To(UnityEngine.Object owner, float dur, Action<float> step, Func<float, float> ease = null, Action done = null, bool unscaled = true)
            => Run(ToCo(owner, dur, step, ease, done, unscaled));

        static IEnumerator ToCo(UnityEngine.Object owner, float dur, Action<float> step, Func<float, float> ease, Action done, bool unscaled)
        {
            float t = 0;
            while (t < dur)
            {
                if (!owner) yield break;
                step(ease != null ? ease(t / dur) : t / dur);
                yield return null;
                t += unscaled ? Dt : Time.deltaTime;
            }
            if (!owner) yield break;
            step(1f);
            done?.Invoke();
        }

        public static Coroutine Delay(float sec, Action a, bool unscaled = true) => Run(DelayCo(sec, a, unscaled));
        static IEnumerator DelayCo(float sec, Action a, bool unscaled)
        {
            if (unscaled) yield return Wait(sec); else yield return new WaitForSeconds(sec);
            a?.Invoke();
        }

        public static void Punch(Transform t, float amt = 0.18f, float dur = 0.22f)
        {
            if (!t) return;
            UI.CenterPivot(t);
            To(t, dur, k => t.localScale = Vector3.one * (1 + amt * Mathf.Sin(k * Mathf.PI)), null, () => t.localScale = Vector3.one);
        }

        public static void PopIn(Transform t, float dur = 0.22f)
        {
            if (!t) return;
            t.localScale = Vector3.one * 0.6f;
            To(t, dur, k => t.localScale = Vector3.one * Mathf.LerpUnclamped(0.6f, 1f, k), OutBack);
        }

        public static void Move(RectTransform rt, Vector2 to, float dur, Func<float, float> ease = null, Action done = null)
        {
            Vector2 from = rt.anchoredPosition;
            To(rt, dur, k => rt.anchoredPosition = Vector2.LerpUnclamped(from, to, k), ease ?? OutCubic, done);
        }

        public static void Fade(CanvasGroup g, float to, float dur, Action done = null)
        {
            float from = g.alpha;
            To(g, dur, k => g.alpha = Mathf.Lerp(from, to, k), null, done);
        }
    }

    /// Button press feedback.
    public class PressFx : MonoBehaviour, IPointerDownHandler, IPointerUpHandler, IPointerExitHandler
    {
        public string sfx = "ui_click";
        Button btn;
        void Awake() { btn = GetComponent<Button>(); }
        public void OnPointerDown(PointerEventData e)
        {
            if (btn && !btn.interactable) return;
            UI.CenterPivot(transform);
            transform.localScale = Vector3.one * 0.93f;
            if (!string.IsNullOrEmpty(sfx)) Sfx.Play(sfx);
        }
        public void OnPointerUp(PointerEventData e) { transform.localScale = Vector3.one; }
        public void OnPointerExit(PointerEventData e) { transform.localScale = Vector3.one; }
    }

    public static class UI
    {
        // ---------- creation ----------
        public static RectTransform Rect(Transform parent, string name = "rt")
        {
            var go = new GameObject(name, typeof(RectTransform));
            go.layer = 5;
            var rt = (RectTransform)go.transform;
            rt.SetParent(parent, false);
            return rt;
        }

        public static Image Img(Transform parent, Sprite s, bool raycast = false, string name = "img")
        {
            var rt = Rect(parent, name);
            var im = rt.gameObject.AddComponent<Image>();
            im.sprite = s; im.raycastTarget = raycast;
            if (s) rt.sizeDelta = s.rect.size * (100f / s.pixelsPerUnit);
            return im;
        }

        /// 9-sliced UI piece from Art/UI.
        public static Image Panel(Transform parent, string uiName, bool raycast = true, string name = null)
        {
            var im = Img(parent, FieldSkin.Applies(parent) ? FieldSkin.Panel(uiName) : Art.UI(uiName), raycast, name ?? uiName);
            im.type = Image.Type.Sliced;
            return im;
        }

        public static Image Icon(Transform parent, string iconName, float size = 80)
        {
            var im = Img(parent, FieldSkin.Applies(parent) ? FieldSkin.Icon(iconName) : Art.Icon(iconName), false, iconName);
            im.RT().sizeDelta = new Vector2(size, size);
            im.preserveAspect = true;
            return im;
        }

        public static Image Solid(Transform parent, Color c, bool raycast = false, string name = "solid")
        {
            var im = Img(parent, Art.WhiteUI, raycast, name);
            im.color = c;
            return im;
        }

        /// A plain block with round corners, for the coloured ground of cards.
        public static Image Round(Transform parent, Color c, string name = "round")
        {
            var im = Img(parent, Art.UI("round_white"), false, name);
            im.type = Image.Type.Sliced; im.color = c;
            return im;
        }

        public static PixelLabel Label(Transform parent, string text, int scale = 3, Color? color = null, TextAnchor align = TextAnchor.MiddleCenter, bool bold = false, bool outline = false)
        {
            var rt = Rect(parent, "label");
            var l = rt.gameObject.AddComponent<PixelLabel>();
            l.raycastTarget = false;
            l.scale = scale; l.align = align; l.bold = bold; l.outline = outline;
            l.color = color ?? Color.white;
            l.text = text;
            return l;
        }

        public static Button Btn(Transform parent, string uiName, string text, Action onClick, int textScale = 4, Color? textColor = null)
        {
            var im = Panel(parent, uiName, true, "btn");
            var b = im.gameObject.AddComponent<Button>();
            b.transition = Selectable.Transition.ColorTint;
            var cb = b.colors; cb.pressedColor = new Color(0.85f, 0.85f, 0.85f); cb.disabledColor = new Color(0.55f, 0.55f, 0.6f, 1f); cb.fadeDuration = 0.03f; b.colors = cb;
            b.targetGraphic = im;
            im.gameObject.AddComponent<PressFx>();
            if (onClick != null) b.onClick.AddListener(() => onClick());
            if (text != null)
            {
                var l = Label(im.transform, text, textScale, textColor ?? Color.white, TextAnchor.MiddleCenter, true, true);
                l.RT().Fill(8, 14, 8, 6);
            }
            return b;
        }

        /// Button with an icon on the left of its caption.
        public static Button IconBtn(Transform parent, string uiName, string icon, string text, Action onClick, int textScale = 4, float iconSize = 70)
        {
            var b = Btn(parent, uiName, text, onClick, textScale);
            var ic = Icon(b.transform, icon, iconSize);
            ic.RT().anchorMin = ic.RT().anchorMax = new Vector2(0, 0.5f);
            ic.RT().pivot = new Vector2(0, 0.5f);
            ic.RT().anchoredPosition = new Vector2(18, 4);
            var l = b.GetComponentInChildren<PixelLabel>();
            if (l) l.RT().Fill(18 + iconSize, 14, 10, 6);
            return b;
        }

        public static PixelLabel LabelOf(this Button b) => b.GetComponentInChildren<PixelLabel>();
        public static void SetText(this Button b, string t) { var l = b.LabelOf(); if (l) l.text = t; }

        /// Horizontal progress bar. Returns the fill image; set with SetBar.
        public static Image Bar(Transform parent, Color fill, out RectTransform root)
        {
            var bg = Panel(parent, "bar_bg", false, "bar");
            root = bg.RT();
            var f = Img(bg.transform, Art.UI("bar_fill_white"), false, "fill");
            f.type = Image.Type.Sliced;
            f.color = fill;
            var rt = f.RT();
            rt.anchorMin = new Vector2(0, 0); rt.anchorMax = new Vector2(1, 1);
            rt.offsetMin = new Vector2(6, 6); rt.offsetMax = new Vector2(-6, -6);
            rt.pivot = new Vector2(0, 0.5f);
            return f;
        }

        public static void SetBar(Image fill, float k)
        {
            k = Mathf.Clamp01(k);
            var rt = fill.RT();
            float w = ((RectTransform)rt.parent).rect.width - 12f;
            fill.enabled = k > 0.001f && w * k >= 1f;
            rt.anchorMin = new Vector2(0, 0); rt.anchorMax = new Vector2(0, 1);
            rt.offsetMin = new Vector2(6, 6); rt.offsetMax = new Vector2(6 + Mathf.Max(0f, w) * k, -6);
        }

        /// Vertical scroll view. Returns the content transform (pivot top, set its height with SetContentHeight).
        public static RectTransform Scroll(Transform parent, out ScrollRect sr)
        {
            var root = Rect(parent, "scroll");
            var img = root.gameObject.AddComponent<Image>();
            img.color = new Color(0, 0, 0, 0.001f);
            root.gameObject.AddComponent<RectMask2D>();
            sr = root.gameObject.AddComponent<ScrollRect>();
            var content = Rect(root, "content");
            content.anchorMin = new Vector2(0, 1); content.anchorMax = new Vector2(1, 1); content.pivot = new Vector2(0.5f, 1);
            content.offsetMin = content.offsetMax = Vector2.zero;
            sr.content = content; sr.horizontal = false; sr.vertical = true;
            sr.movementType = ScrollRect.MovementType.Clamped; sr.scrollSensitivity = 40;
            sr.viewport = root;
            return content;
        }

        public static void SetContentHeight(RectTransform content, float h) { content.sizeDelta = new Vector2(0, h); }

        // ---------- placement (all sizes in canvas units; canvas is 1080 wide) ----------
        public static RectTransform RT(this Component c) => (RectTransform)c.transform;

        /// Moves the pivot to the middle without moving the widget, so that it scales around its middle (TL, TR... put it in a corner).
        public static void CenterPivot(Transform t)
        {
            var rt = t as RectTransform;
            var mid = new Vector2(0.5f, 0.5f);
            if (!rt || rt.pivot == mid) return;
            Vector2 move = Vector2.Scale(mid - rt.pivot, rt.rect.size);
            rt.pivot = mid;
            rt.anchoredPosition += move;
        }

        static T Place<T>(T c, Vector2 anchor, Vector2 pivot, float x, float y, float w, float h) where T : Component
        {
            var rt = (RectTransform)c.transform;
            rt.anchorMin = rt.anchorMax = anchor; rt.pivot = pivot;
            rt.anchoredPosition = new Vector2(x, y); rt.sizeDelta = new Vector2(w, h);
            return c;
        }
        /// Top-left anchored, pivot top-left; y grows downward.
        public static T TL<T>(this T c, float x, float y, float w, float h) where T : Component => Place(c, new Vector2(0, 1), new Vector2(0, 1), x, -y, w, h);
        /// Top-centre anchored, pivot top-centre; x from centre, y downward.
        public static T TC<T>(this T c, float x, float y, float w, float h) where T : Component => Place(c, new Vector2(0.5f, 1), new Vector2(0.5f, 1), x, -y, w, h);
        public static T TR<T>(this T c, float x, float y, float w, float h) where T : Component => Place(c, new Vector2(1, 1), new Vector2(1, 1), -x, -y, w, h);
        /// Centre anchored, pivot centre; y upward.
        public static T C<T>(this T c, float x, float y, float w, float h) where T : Component => Place(c, new Vector2(0.5f, 0.5f), new Vector2(0.5f, 0.5f), x, y, w, h);
        /// Bottom-centre anchored, pivot bottom-centre; y upward from the bottom.
        public static T BC<T>(this T c, float x, float y, float w, float h) where T : Component => Place(c, new Vector2(0.5f, 0), new Vector2(0.5f, 0), x, y, w, h);
        public static T BL<T>(this T c, float x, float y, float w, float h) where T : Component => Place(c, new Vector2(0, 0), new Vector2(0, 0), x, y, w, h);
        public static T BR<T>(this T c, float x, float y, float w, float h) where T : Component => Place(c, new Vector2(1, 0), new Vector2(1, 0), -x, y, w, h);
        /// Left-centre anchored, pivot left-centre.
        public static T LC<T>(this T c, float x, float y, float w, float h) where T : Component => Place(c, new Vector2(0, 0.5f), new Vector2(0, 0.5f), x, y, w, h);
        public static T RC<T>(this T c, float x, float y, float w, float h) where T : Component => Place(c, new Vector2(1, 0.5f), new Vector2(1, 0.5f), -x, y, w, h);

        /// Stretch to parent with margins.
        public static T Fill<T>(this T c, float l = 0, float b = 0, float r = 0, float t = 0) where T : Component
        {
            var rt = (RectTransform)c.transform;
            rt.anchorMin = Vector2.zero; rt.anchorMax = Vector2.one; rt.pivot = new Vector2(0.5f, 0.5f);
            rt.offsetMin = new Vector2(l, b); rt.offsetMax = new Vector2(-r, -t);
            return c;
        }
        /// Stretch horizontally, anchored to the top: y downward, fixed height.
        public static T TopBar<T>(this T c, float y, float h, float l = 0, float r = 0) where T : Component
        {
            var rt = (RectTransform)c.transform;
            rt.anchorMin = new Vector2(0, 1); rt.anchorMax = new Vector2(1, 1); rt.pivot = new Vector2(0.5f, 1);
            rt.offsetMin = new Vector2(l, -y - h); rt.offsetMax = new Vector2(-r, -y);
            return c;
        }
        /// Stretch horizontally, anchored to the bottom: y upward, fixed height.
        public static T BottomBar<T>(this T c, float y, float h, float l = 0, float r = 0) where T : Component
        {
            var rt = (RectTransform)c.transform;
            rt.anchorMin = new Vector2(0, 0); rt.anchorMax = new Vector2(1, 0); rt.pivot = new Vector2(0.5f, 0);
            rt.offsetMin = new Vector2(l, y); rt.offsetMax = new Vector2(-r, y + h);
            return c;
        }

        // ---------- common widgets ----------
        public static string Num(long v)
        {
            if (v >= 1000000) return (v / 1000000f).ToString("0.#") + "M";
            if (v >= 10000) return (v / 1000f).ToString("0.#") + "K";
            return v.ToString();
        }

        public static void Toast(string msg)
        {
            var layer = Game.I.topLayer;
            var p = Panel(layer, "tooltip", false, "toast");
            if (FieldSkin.InRun || FieldSkin.InCamp) p.sprite = FieldSkin.Panel("tooltip");
            var l = Label(p.transform, msg, 3, Color.white);
            float w = Mathf.Min(960, l.PreferredWidth() + 80);
            p.C(0, 240, w, l.HeightFor(w - 60) + 50);
            l.Fill(30, 20, 30, 20);
            var cg = p.gameObject.AddComponent<CanvasGroup>();
            cg.blocksRaycasts = false;
            var rt = p.RT();
            Tw.To(p, 1.6f, k =>
            {
                rt.anchoredPosition = new Vector2(0, 240 + 60 * Tw.OutCubic(k));
                cg.alpha = k < 0.75f ? 1 : 1 - (k - 0.75f) * 4;
            }, null, () => UnityEngine.Object.Destroy(p.gameObject));
        }
    }

    /// Modal popup: dim background + panel + title + optional close button. Build content under `body`.
    public class Popup
    {
        public RectTransform root, panel, body;
        public PixelLabel title;
        public Action onClose;
        public static readonly List<Popup> open = new List<Popup>();

        public Popup(string titleText, float w, float h, bool closable = true, string panelName = "panel_dark", bool field = false, bool pop = true)
        {
            root = UI.Rect(Game.I.popupLayer, "popup").Fill();
            if (field || FieldSkin.InRun) root.gameObject.AddComponent<FieldSkin>();
            var dim = UI.Solid(root, new Color(0.05f, 0.04f, 0.1f, 0.78f), true, "dim").Fill();
            var p = UI.Panel(root, panelName, true, "panel");
            panel = p.RT(); p.C(0, 0, w, h);
            if (!string.IsNullOrEmpty(titleText))
            {
                var band = UI.Panel(panel, "panel_wood", false, "titleband").TC(0, -40, Mathf.Min(w - 120, 720), 110);
                title = UI.Label(band.transform, titleText, 5, Pal.Cream, TextAnchor.MiddleCenter, true, true).Fill(10, 10, 10, 6);
            }
            body = UI.Rect(panel, "body").Fill(30, 30, 30, title ? 90 : 30);
            if (closable)
            {
                var x = UI.Btn(panel, "btn_red", null, Close);
                x.TR(-20, -20, 100, 100);
                UI.Icon(x.transform, "close", 50).C(0, 4, 50, 50);
                var db = dim.gameObject.AddComponent<Button>(); db.transition = Selectable.Transition.None;
                db.onClick.AddListener(Close);
            }
            if (pop) Tw.PopIn(panel);
            open.Add(this);
            if (pop) Sfx.Play("card_show", 0.6f);
        }

        public void Close()
        {
            if (!root) return;
            open.Remove(this);
            UnityEngine.Object.Destroy(root.gameObject);
            root = null;
            onClose?.Invoke();
        }

        public static void CloseAll()
        {
            for (int i = open.Count - 1; i >= 0; i--) { var p = open[i]; p.onClose = null; p.Close(); }
            open.Clear();
        }
    }
}
