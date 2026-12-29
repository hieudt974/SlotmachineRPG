using UnityEngine;
using UnityEngine.UI;

namespace SB
{
    /// The power of the team just changed: a dark plate pops up over everything, the number runs from the old value to the new one,
    /// with the difference beside it. On every screen in the same place, above the power of the hero in his detail (take A of ArtSource/toon/bubble_lab.py). Several changes in a row go on in the same bubble and add up.
    public class PowerBubble : MonoBehaviour
    {
        const float H = 88f, Pop = 0.18f, Run = 0.6f, Stay = 1.9f, Leave = 0.25f;
        static readonly Color Plate = new Color(0.055f, 0.055f, 0.12f, 0.98f);      // colours blend in linear light: less would let the cards behind it through
        static readonly Color Gain = Art.Hex("7be06a"), Loss = Art.Hex("ff8f9c");
        public static PowerBubble I { get; private set; }

        /// What it says when the number stands still.
        public int Power => to;
        public int Change => to - first;

        PixelLabel number, change;
        CanvasGroup group;
        int first, from, to, shown;      // first: before the first change, from: where the running number started
        float t, runAt, y;

        /// Middle of the bubble, canvas units from the top of the screen.
        public float Y => y;

        /// Nothing happens when the power stayed the same.
        public static void Show(HomeScreen home, int before, int after)
        {
            if (before == after || !Game.I) return;
            if (!I || I.t > Stay)
            {
                if (I) Destroy(I.gameObject);
                I = UI.Rect(Game.I.topLayer, "powerBubble").gameObject.AddComponent<PowerBubble>();
                I.first = I.shown = before;
                I.group = I.gameObject.AddComponent<CanvasGroup>(); I.group.blocksRaycasts = false; I.group.interactable = false;
            }
            else { I.t = Pop; if (I.first == after) I.first = before; }
            I.from = I.shown; I.to = after; I.y = HeroDetailPopup.PowerY(home) - 104f; I.runAt = I.t;
            I.Build(); I.Step();
        }

        void Build()
        {
            MetaUi.Clear(transform);
            var plate = HomeUI.Round(transform, Plate, 24f, "plate").Fill();
            HomeUI.Icon(plate.transform, "swords", 0, H / 2f, 118);
            var icon = plate.transform.GetChild(0); ((RectTransform)icon).anchorMin = ((RectTransform)icon).anchorMax = new Vector2(0f, 1f); ((RectTransform)icon).anchoredPosition += new Vector2(36f, 0f);
            float x = 108f;
            PixelLabel Text(string s, int size, Color c)
            {
                var l = HomeUI.Label(transform, s, size, c, TextAnchor.MiddleLeft);
                float w = l.PreferredWidth(); l.TL(x, 3, w + 8f, H); x += w;
                return l;
            }
            bool up = Change > 0; Color col = up ? Gain : Loss;
            string wide = Mathf.Max(from, to).ToString();
            number = Text(wide, 54, Pal.Yellow); x += 22f;
            var arrow = up ? UI.Icon(transform, "arrow_up", 60) : HomeUI.Image(transform, "down");
            arrow.TL(x, H / 2f - 30f, 60, 60); arrow.name = up ? "up" : "down"; x += 66f;
            change = Text(Mathf.Abs(Change).ToString(), 50, col); x += 34f;
            this.C(0, 0, x, H);
            var rt = this.RT(); rt.anchorMin = rt.anchorMax = new Vector2(0.5f, 1f);
        }

        void Update() { t += Tw.Dt; Step(); }

        void Step()
        {
            if (t >= Stay + Leave) { if (I == this) I = null; Destroy(gameObject); return; }
            float k = Tw.OutCubic(Mathf.Clamp01((t - runAt) / Run)), pop = Mathf.Clamp01(t / Pop), leave = Mathf.Clamp01((t - Stay) / Leave);
            shown = Mathf.RoundToInt(Mathf.Lerp(from, to, k));
            number.text = shown.ToString(); change.text = Mathf.Abs(shown - first).ToString();
            float beat = runAt > 0f ? 0.08f * Mathf.Sin(Mathf.Clamp01((t - runAt) / 0.2f) * Mathf.PI) : 0f;      // one more change: it jumps a little
            transform.localScale = Vector3.one * (Mathf.LerpUnclamped(0.6f, 1f, Tw.OutBack(pop)) + beat);
            group.alpha = Mathf.Clamp01(pop * 2f) * (1f - leave);
            this.RT().anchoredPosition = new Vector2(0f, -y + 36f * leave);
        }

        void OnDestroy() { if (I == this) I = null; }
    }
}
