using System;
using UnityEngine;
using UnityEngine.UI;

namespace SB
{
    // =====================================================================================
    //  The card of a hero on the hero list and in Change Team: the colour is the role, the sign of the role and the rank share one tag in the corner (no star: no strip below).
    //  Take D2 with the signs R1 of ArtSource/toon/heroes5_lab.py. Drawn for a width of 188 canvas units, wider cards grow in all parts.
    // =====================================================================================
    internal static class HeroCard
    {
        const float DrawnW = 188f, Ratio = 304f / 292f, PlateW = 106f;      // Ratio: height of a close-up for its width; PlateW: behind the rank, the same for all ranks
        static readonly Color Ink = new Color32(27, 20, 32, 255), Locked = Art.Hex("454a72"), LockText = Art.Hex("b9c1ea"), Shadow = Art.Hex("1f2142");
        public static readonly Color In = Art.Hex("6fdc4a"), Out = Art.Hex("ff7d8e");

        public static Color RoleColor(Role r) => r == Role.Tanker ? Art.Hex("4a94ee") : r == Role.Attacker ? Art.Hex("f2b32e") : Art.Hex("9a62e4");

        /// The sign of a role on a round plate; (x, y): its middle, from the top left of the parent.
        public static Image Badge(Transform parent, Role r, float x, float y, float radius) =>
            HomeUI.Image(parent, r == Role.Tanker ? "badge_t" : r == Role.Attacker ? "badge_a" : "badge_s").TL(x - radius, y - radius, radius * 2f, radius * 2f);

        /// s null: a hero still to come. up: the hopping arrow, note: the red dot.
        public static Button Make(Transform parent, HeroDef d, HeroSave s, float x, float y, float w, float h, bool up, bool note, Action click)
        {
            bool band = s == null || s.star > 0;      // without a star there is no strip
            float z = w / DrawnW, strip = band ? 40f * z : 0f;
            var b = Blank(parent, "card " + d.name, s != null ? RoleColor(d.role) : Locked, x, y, w, h, band, click, win => Face(win, d, 0f, w, h - strip * 1.02f, s == null, !band));
            if (s == null)
            {
                UI.Icon(b.transform, "lock", 86f * z).TL((w - 86f * z) / 2f, h * 0.5f - 43f * z, 86f * z, 86f * z);
                HomeUI.Label(b.transform, "Camp " + d.unlock, Mathf.RoundToInt(28f * z), LockText).TL(0, h - 45f * z, w, 48f * z);
                return b;
            }
            var info = UI.Rect(b.transform, "info").TL(0, 0, w, h);
            // as the currency pills: the sign hangs over the left end of the plate, the rank stands in the middle of what is left of it
            HomeUI.Round(info, new Color(Ink.r, Ink.g, Ink.b, 0.7f), 13f * z, "rank").TL(26f * z, 11f * z, PlateW * z, 38f * z);
            float from = 52f * z, room = (26f + PlateW) * z - from;
            var rank = HomeUI.Label(info, s.level < 100 ? "Lv.88" : "Lv.888", Mathf.RoundToInt(34f * z), Color.white);
            rank.name = "level"; rank.size *= Mathf.Min(1f, (room - 6f * z) / rank.PreferredWidth());      // one size for all ranks with as many digits
            rank.text = "Lv." + s.level; rank.TL(from, 11f * z, room, 38f * z);
            Badge(info, d.role, 25f * z, 30f * z, 27f * z);
            int stars = MetaArt.StarsInTier(s.star);
            float step = 33f * z, size = 42f * z;
            for (int i = 0; i < stars; i++) UI.Icon(info, MetaArt.StarIcon(s.star), size).TL(w / 2f + (i - (stars - 1) / 2f) * step - size / 2f, h - 20f * z - size / 2f, size, size);
            if (up)
            {
                var a = UI.Icon(b.transform, "arrow_up", 62f).TL(w - 45f, -29f, 62f, 62f);
                a.gameObject.AddComponent<MetaBobber>().amp = 7f;
            }
            if (note) HomeUI.Image(b.transform, "dot").TL(w - 39f, -23f, 58f, 58f);
            return b;
        }

        /// A hero who is not in the game yet, only his shadow; i: which of the shadows.
        public const int SoonCount = 10;
        public static Button Soon(Transform parent, int i, float x, float y, float w, float h, Action click)
        {
            float z = w / DrawnW, high = h - 40f * z * 1.02f;
            var b = Blank(parent, "soon " + (i + 1), Locked, x, y, w, h, true, click, win =>
            {
                float k = Mathf.Min(1.12f, high / (w * Ratio));
                UI.Img(win, Art.HeroSoon(i), false, "face").TL(w * (1f - k) / 2f, high - w * Ratio * k, w * k, w * Ratio * k).color = Shadow;
            });
            HomeUI.Label(b.transform, "Coming soon", Mathf.RoundToInt(24f * z), LockText).TL(0, h - 44f * z, w, 46f * z);
            return b;
        }

        /// The empty card: shadow, window with the strip, dark line around it. draw: puts the picture into the window, below the strip.
        static Button Blank(Transform parent, string name, Color col, float x, float y, float w, float h, bool band, Action click, Action<Transform> draw)
        {
            float z = w / DrawnW;
            var b = HomeUI.Btn(parent, "card", click).TL(x, y, w, h + 7f);      // the button itself is the shadow under the card
            b.name = name;
            b.image.color = new Color(Ink.r, Ink.g, Ink.b, 0.3f); b.image.pixelsPerUnitMultiplier = 1f / z;
            var win = Piece(b.transform, "card", col, z).TL(0, 0, w, h); win.name = "window";
            win.gameObject.AddComponent<Mask>();
            draw(win.transform);
            if (band) HomeUI.Image(win.transform, "strip").TL(0, h - 46f * z, w, 46f * z).color = Color.Lerp(col, Ink, 0.62f);
            Piece(b.transform, "card_line", Ink, z).TL(-3.2f * z, -3.2f * z, w + 6.4f * z, h + 6.4f * z);
            return b;
        }

        internal static Image Piece(Transform parent, string id, Color c, float z)
        {
            var im = HomeUI.Image(parent, id); im.color = c; im.pixelsPerUnitMultiplier = 1f / z;
            return im;
        }

        /// Rays and close-up in a window w wide, standing on its lower edge at y + h. Some pictures end short of their edge, so all are a bit larger and lower.
        /// whole: the window is the whole card (no strip), the hero grows with it or the face would sit too low.
        static void Face(Transform win, HeroDef d, float y, float w, float h, bool locked, bool whole)
        {
            float fit = h / (w * Ratio), k = whole ? fit * 0.9f : Mathf.Min(1.12f, fit), pw = w * k, ph = w * Ratio * k, lh = Mathf.Max(h, w * Ratio);
            if (!locked) UI.Img(win, Art.HeroCardLight).TL(0, y + h - lh, w, lh);
            var im = UI.Img(win, Art.HeroCard(d) ?? Art.Face(d.Sprite(1)), false, "face");
            im.TL((w - pw) / 2f, y + h - ph * 0.965f, pw, ph);
            if (locked) im.color = new Color(0.1f, 0.11f, 0.24f, 1f);
        }

        /// A bright edge around the picked card, with a word on it. The card comes to the front.
        public static void Mark(Button card, float w, float h, string word, Color c)
        {
            float z = w / DrawnW;
            card.transform.SetAsLastSibling();
            var edge = HomeUI.Image(card.transform, "card_edge").TL(-16, -16, w + 32, h + 32);
            edge.color = c; edge.name = "edge"; edge.pixelsPerUnitMultiplier = 1f / z;
            if (word == null) return;
            var tag = HomeUI.Image(card.transform, "tag"); tag.color = Color.Lerp(c, Ink, 0.45f);
            var l = HomeUI.Label(tag.transform, word, 30, Color.white);
            float tw = l.PreferredWidth() + 40f;
            tag.TL((w - tw) / 2f, -41, tw, 50); l.Fill(0, 3, 0, 0);
        }

        /// The card turns like a reel, from the hero who leaves to the one who comes in. at: PxCanvas.Now of the start.
        public static void Spin(Button card, HeroDef from, HeroDef to, float w, float h, float at, float time)
        {
            var spin = card.gameObject.AddComponent<CardSpin>();
            spin.at = at; spin.time = time; spin.reach = CardSpin.Cells * h;
            spin.info = card.transform.Find("info").gameObject;
            var win = card.transform.Find("window");
            spin.reel = UI.Rect(win, "reel").TL(0, 0, w, h);
            for (int i = 0; i <= CardSpin.Cells; i++)
            {   // the one who comes in is the highest, everything moves down
                var d = i == 0 ? from : i == CardSpin.Cells ? to : Db.Heroes[(i * 3 + 1) % Db.Heroes.Count];
                var cell = UI.Solid(spin.reel, RoleColor(d.role), false, "cell").TL(0, -i * h, w, h);
                UI.Solid(cell.transform, new Color(0f, 0f, 0f, 0.25f)).TL(0, 0, w, 6);
                Face(cell.transform, d, 0f, w, h, false, true);
            }
            spin.flash = UI.Solid(win, Color.clear, false, "flash").Fill();
            PxCanvas.Make(card.transform, w / 6f - 60f, h / 6f - 60f, 120, 120, c => c.Fx("merge_burst", 60, 60, PxCanvas.Now - at - time + 0.05f));
            spin.Step();
        }
    }

    public class CardSpin : MonoBehaviour
    {
        public const int Cells = 7;
        public float at, time, reach;
        public RectTransform reel;
        public Image flash;
        public GameObject info;

        void Update() { Step(); }

        public void Step()
        {
            float t = PxCanvas.Now - at; bool on = t < time;
            if (reel.gameObject.activeSelf != on) reel.gameObject.SetActive(on);
            if (info.activeSelf == on) info.SetActive(!on);
            if (on) reel.anchoredPosition = new Vector2(0f, -reach * Tw.OutCubic(Mathf.Clamp01(t / time)));
            flash.color = new Color(1f, 1f, 1f, t < time - 0.05f ? 0f : 1f - PxCanvas.Seg(t, time - 0.05f, time + 0.25f));
        }
    }
}
