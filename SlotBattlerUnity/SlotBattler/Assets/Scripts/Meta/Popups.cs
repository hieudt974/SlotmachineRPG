using System;
using System.Collections.Generic;
using UnityEngine;
using UnityEngine.UI;

namespace SB
{
    // =====================================================================================
    //  Small helper components used by the meta screens
    // =====================================================================================

    /// Calls onChanged whenever Meta.Changed fires, for as long as the host object is alive and enabled.
    public class MetaListener : MonoBehaviour
    {
        public Action onChanged;
        void OnEnable() { Meta.Changed += Fire; }
        void OnDisable() { Meta.Changed -= Fire; }
        void Fire() { if (this && isActiveAndEnabled && onChanged != null) onChanged(); }
    }

    /// Calls onTick once per second of unscaled time.
    public class MetaTicker : MonoBehaviour
    {
        public Action onTick;
        float t;
        void Update()
        {
            t += Time.unscaledDeltaTime;
            if (t < 1f) return;
            t = 0f;
            if (onTick != null) onTick();
        }
    }

    /// Swaps the idle frames of a unit on a UI Image (unscaled time).
    public class MetaIdleAnim : MonoBehaviour
    {
        public Image image;
        public Sprite[] frames;
        public float interval = 0.45f;
        float t; int i;
        void Update()
        {
            if (!image || frames == null || frames.Length < 2) return;
            t += Time.unscaledDeltaTime;
            if (t < interval) return;
            t = 0f; i = (i + 1) % frames.Length;
            if (frames[i]) image.sprite = frames[i];
        }
    }

    /// Small hop to attract attention (claimable chests, upgrade arrows).
    public class MetaBobber : MonoBehaviour
    {
        public float amp = 10f, speed = 6f;
        RectTransform rt; Vector2 basePos; bool init;
        void Update()
        {
            if (!init) { rt = (RectTransform)transform; basePos = rt.anchoredPosition; init = true; }
            rt.anchoredPosition = basePos + new Vector2(0f, Mathf.Abs(Mathf.Sin(Time.unscaledTime * speed)) * amp);
        }
    }

    // =====================================================================================
    //  Shared building blocks
    // =====================================================================================
    public static class MetaUi
    {
        public static readonly Color PageDim = new Color(0.07f, 0.06f, 0.2f, 0.18f);
        /// Tint for "not reached yet" icons (empty stars, empty slots): slate, readable on both navy and ink panels.
        public static readonly Color Dim = new Color(0.36f, 0.41f, 0.55f, 0.8f);
        public static readonly Color Shade = new Color(0.09f, 0.08f, 0.15f, 0.5f);


        /// Destroy every child (hidden immediately, destroyed at the end of the frame).
        public static void Clear(Transform t)
        {
            if (!t) return;
            for (int i = t.childCount - 1; i >= 0; i--)
            {
                var c = t.GetChild(i).gameObject;
                c.SetActive(false);
                UnityEngine.Object.Destroy(c);
            }
        }

        // ---------- placement that keeps the current size ----------
        /// Anchor and pivot both at (ax, ay) of the parent, offset (x, y) with y upward. Size is kept.
        public static T Pin<T>(this T c, float ax, float ay, float x = 0f, float y = 0f) where T : Component
        {
            var rt = (RectTransform)c.transform;
            rt.anchorMin = rt.anchorMax = new Vector2(ax, ay);
            rt.pivot = new Vector2(ax, ay);
            rt.anchoredPosition = new Vector2(x, y);
            return c;
        }

        /// Top-left anchored, y downward. Size is kept.
        public static T PinTL<T>(this T c, float x, float y) where T : Component
        {
            var rt = (RectTransform)c.transform;
            rt.anchorMin = rt.anchorMax = new Vector2(0f, 1f);
            rt.pivot = new Vector2(0f, 1f);
            rt.anchoredPosition = new Vector2(x, -y);
            return c;
        }

        /// Lay items out left to right, the whole row centred on centerX relative to anchor (ax, ay);
        /// y is the vertical centre of the row (upward from the anchor).
        public static void Row(IList<RectTransform> items, float gap, float ax, float ay, float centerX, float y)
        {
            float total = 0f;
            for (int i = 0; i < items.Count; i++) total += items[i].sizeDelta.x + (i > 0 ? gap : 0f);
            float x = centerX - total / 2f;
            for (int i = 0; i < items.Count; i++)
            {
                var rt = items[i];
                rt.anchorMin = rt.anchorMax = new Vector2(ax, ay);
                rt.pivot = new Vector2(0f, 0.5f);
                rt.anchoredPosition = new Vector2(Mathf.Round(x), y);
                x += rt.sizeDelta.x + gap;
            }
        }

        /// A 1080-wide design box centred in the page. Its height follows the page between minH and maxH;
        /// pages shorter than minH are scaled down so nothing overlaps.
        public static RectTransform FitBox(RectTransform page, float pageH, float minH, float maxH)
        {
            if (pageH < 50f) pageH = minH;
            float d = Mathf.Clamp(pageH, minH, maxH);
            var box = UI.Rect(page, "box").C(0, 0, 1080, d);
            float s = Mathf.Min(1f, pageH / minH);
            box.localScale = new Vector3(s, s, 1f);
            return box;
        }

        // ---------- units ----------
        /// The idle frames of a unit as UI sprites.
        public static Sprite[] IdleFrames(string spriteId) => Art.Unit(spriteId).icon;

        /// Side of the unit's icon in `box` canvas units: it fills the box, but tiny units are not blown up.
        public static float UnitSize(string spriteId, float box)
        {
            int px = Mathf.Max(1, Art.Unit(spriteId).iconPx);
            return Mathf.Min(box, px * 6f);
        }

        /// Unit portrait that fits in `box`. Position it with Pin / PinTL.
        public static Image Portrait(Transform parent, string spriteId, float box, bool animate = false)
        {
            var im = UI.Img(parent, Art.UnitIcon(spriteId), false, "portrait");
            float s = UnitSize(spriteId, box);
            im.RT().sizeDelta = new Vector2(s, s);
            if (animate)
            {
                var a = im.gameObject.AddComponent<MetaIdleAnim>();
                var ua = Art.Unit(spriteId);
                a.image = im; a.frames = ua.icon; a.interval = 1f / Mathf.Max(1f, ua.idleFps);
            }
            return im;
        }

        public static string RoleIcon(Role r) => r == Role.Tanker ? "role_tanker" : r == Role.Attacker ? "role_attacker" : "role_support";
        public static string MedalIcon(Role r) => r == Role.Tanker ? "medal_tanker" : r == Role.Attacker ? "medal_attacker" : "medal_support";
        public static string RoleName(Role r) => r == Role.Tanker ? "Tanker" : r == Role.Attacker ? "Attacker" : "Support";

        /// Row of stars: 1-5 silver, 6-10 gold, 11+ platinum. Empty slots are dimmed.
        public static RectTransform Stars(Transform parent, int star, float size)
        {
            var root = UI.Rect(parent, "stars");
            int tier = star <= 0 ? 0 : Mathf.Min(2, (star - 1) / 5);
            int filled = star <= 0 ? 0 : star - tier * 5;
            int slots = Mathf.Max(5, filled);
            string icon = tier == 0 ? "star_silver" : tier == 1 ? "star_gold" : "star_plat";
            float step = Mathf.Round(size * 0.9f);
            root.sizeDelta = new Vector2(step * (slots - 1) + size, size);
            for (int i = 0; i < slots; i++)
            {
                var im = UI.Icon(root, i < filled ? icon : "star_silver", size);
                im.LC(i * step, 0, size, size);
                if (i >= filled) im.color = Dim;
            }
            return root;
        }

        // ---------- small widgets ----------
        /// icon + text on one line. The returned rect has its size set; place it with Row / Pin / PinTL.
        public static RectTransform Chip(Transform parent, string icon, string text, Color col, int scale = 3, float iconSize = 48f)
        {
            var root = UI.Rect(parent, "chip");
            UI.Icon(root, icon, iconSize).LC(0, 0, iconSize, iconSize);
            var l = UI.Label(root, text, scale, col, TextAnchor.MiddleLeft, true, true);
            l.wrap = false;
            float w = l.PreferredWidth() + 10f;
            l.LC(iconSize + 8f, 0, w, iconSize);
            root.sizeDelta = new Vector2(iconSize + 8f + w, iconSize);
            return root;
        }

        /// UI.SetBar for a bar that was placed with an explicit size. UI.SetBar keeps a 10 unit inset on the left,
        /// so a very small value would give the fill a negative width: hide the fill until it has real width.
        public static void SetBar(Image fill, float k)
        {
            if (!fill) return;
            k = Mathf.Clamp01(k);
            float w = ((RectTransform)fill.transform.parent).sizeDelta.x;
            fill.enabled = k * w > 12f;
            UI.SetBar(fill, k);
        }

        /// Red notification dot on the top-right corner of a widget.
        public static GameObject Dot(Transform parent, float size = 40f)
        {
            var im = UI.Img(parent, FieldSkin.Applies(parent) ? FieldSkin.Panel("badge_red") : Art.UI("badge_red"), false, "dot");
            im.TR(-6, -6, size, size);
            return im.gameObject;
        }

        /// Square reward tile: icon (or hero portrait) + amount.
        public static RectTransform RewardCell(Transform parent, Reward r, float size = 170f)
        {
            var bg = UI.Panel(parent, "panel_inset", false, "reward");
            var rt = bg.RT();
            rt.sizeDelta = new Vector2(size, size);
            bool unit = !string.IsNullOrEmpty(r.heroId);
            if (unit && r.type == "hero") Portrait(rt, Db.Hero(r.heroId).sprite, size - 26f).Pin(0.5f, 0.5f, 0f, 8f);
            else if (unit && r.type == "soul") MetaArt.ShardIcon(rt, Db.Hero(r.heroId), 108f).Pin(0.5f, 0.5f, 0f, 14f);
            else UI.Icon(rt, Meta.RewardIcon(r), 96).Pin(0.5f, 0.5f, 0f, 12f);
            string amt = r.type == "hero" ? "Heroes" : "x" + UI.Num(r.amount);
            UI.Label(rt, amt, 3, Color.white, TextAnchor.MiddleCenter, true, true).BottomBar(8, 44, 4, 4);
            return rt;
        }

        /// Shrinks a popup title that would not fit its band.
        public static void FitTitle(Popup p)
        {
            if (p == null || !p.title) return;
            float max = ((RectTransform)p.title.transform.parent).sizeDelta.x - 60f;
            for (int s = 4; s >= 3 && p.title.PreferredWidth() > max; s--)
            {
                p.title.scale = s;
                p.title.SetVerticesDirty();
            }
        }

        public static string Clock(int sec)
        {
            if (sec < 0) sec = 0;
            return (sec / 60).ToString("00") + ":" + (sec % 60).ToString("00");
        }

        public static string HourClock(int sec)
        {
            if (sec < 0) sec = 0;
            return (sec / 3600).ToString("00") + ":" + (sec / 60 % 60).ToString("00") + ":" + (sec % 60).ToString("00");
        }
    }

    // =====================================================================================
    //  Reward popup
    // =====================================================================================
    public static class RewardPopup
    {
        /// Shows rewards that were granted in this frame. They fly to their counters when the popup closes (RewardFly).
        public static void Show(string title, IList<Reward> rewards, Action onClose = null)
        {
            var home = Game.I.home;
            if (home && rewards != null)
            {
                foreach (var r in rewards) home.HoldReward(r);
                home.UpdateTopBar();
            }
            Open(title, rewards, () => { if (rewards != null) RewardFly.PlayRow(home, rewards); if (onClose != null) onClose(); }, null, true);
        }

        /// Shows what a chest contains without granting anything.
        public static void Preview(string title, IList<Reward> rewards, string note, Action onClose = null)
        {
            Open(title, rewards, onClose, note, false);
        }

        const float CellW = 212f, CellH = 250f;
        static int Cols(int n) => n <= 4 ? Mathf.Max(1, n) : n <= 6 ? 3 : 4;
        static int Rows(int n) => (n + Cols(n) - 1) / Cols(n);
        static float CellX(int i, int n) { int c = Cols(n); return (i % c - (Mathf.Min(c, n - i / c * c) - 1) / 2f) * CellW; }
        /// Middle of the picture of reward i of n, from the middle of a popup without a note.
        public static Vector2 CellMid(int i, int n) => new Vector2(CellX(i, n), 73f + ((Rows(n) - 1) / 2f - i / Cols(n)) * CellH);

        static void Open(string title, IList<Reward> rewards, Action onClose, string note, bool granted)
        {
            if (rewards == null || rewards.Count == 0) { if (onClose != null) onClose(); return; }
            int n = rewards.Count;
            float noteH = string.IsNullOrEmpty(note) ? 0f : 70f;
            float bodyH = 24f + Rows(n) * CellH + noteH + 150f;
            var p = new Popup(title, 940, bodyH + 120f, field: FieldSkin.InCamp);
            MetaUi.FitTitle(p);
            p.onClose = onClose;
            var body = p.body;

            for (int i = 0; i < n; i++)
            {
                float x = CellX(i, n), y = 24f + i / Cols(n) * CellH;
                var r = rewards[i];
                var cell = MetaUi.RewardCell(body, r, 170f);
                cell.TC(x, y, 170, 170);
                UI.Label(body, Meta.RewardName(r), 2, Pal.Cream, TextAnchor.UpperCenter, false, true).TC(x, y + 178f, CellW - 8f, 60);
                if (granted)
                {
                    var t = (Transform)cell;
                    t.localScale = Vector3.zero;
                    Tw.Delay(0.1f + 0.08f * i, () =>
                    {
                        if (!t) return;
                        t.localScale = Vector3.one;
                        Tw.PopIn(t);
                    });
                }
            }
            if (noteH > 0f)
                UI.Label(body, note, 3, Pal.Yellow, TextAnchor.MiddleCenter, true, true).BottomBar(146, 60, 10, 10);
            UI.Btn(body, granted ? "btn_green" : "btn_blue", granted ? "GREAT!" : "CLOSE", p.Close).BC(0, 10, 360, 120);
            if (granted) Sfx.Play("reward");
        }
    }

    // =====================================================================================
    //  New feature popup (onboarding unlock queue)
    // =====================================================================================
    public static class FeaturePopup
    {
        public static string Icon(string f)
        {
            switch (f)
            {
                case "heroes": return "helmet";
                case "speed2": return "speed2";
                case "summon": return "bag";
                case "bomb": return "bomb";
                case "quests": return "scroll";
                case "login": return "calendar";
                case "patrol": return "patrol";
                default: return "gift";
            }
        }

        public static string Desc(string f)
        {
            switch (f)
            {
                case "heroes": return "Spend Gold and Upgrade Books to raise the rank of your heroes. They get stronger in every battle!";
                case "speed2": return "Turn on x2 in battle to make fights run twice as fast.";
                case "summon": return "Use Summon Keys to get Shards. Shards raise the stars and the rank cap of your heroes.";
                case "bomb": return "Once per wave, blow up every copy of one symbol on the slot machine. New ones drop in.";
                case "quests": return "Complete daily quests and achievements to earn lots of rewards.";
                case "login": return "Log in every day for gifts. Day 7 gives 5 Shards!";
                case "patrol": return "Your team gathers Gold and Upgrade Books on its own, even while you are away.";
                default: return "";
            }
        }

        /// gift: rewards that were granted together with the unlock (shown as a row), may be null.
        public static void Show(string feature, IList<Reward> gift, Action onClose)
        {
            bool hasGift = gift != null && gift.Count > 0;
            var p = new Popup("NEW FEATURE", 900, hasGift ? 900 : 780, field: FieldSkin.InCamp);
            var chips = new List<RectTransform>();
            p.onClose = () =>
            {
                for (int i = 0; i < chips.Count; i++) RewardFly.Play(Game.I.home, gift[i], chips[i].TransformPoint(chips[i].rect.center));
                if (onClose != null) onClose();
            };
            var body = p.body;
            var frame = UI.Panel(body, "panel_inset", false, "icon").TC(0, 20, 200, 200);
            var ic = UI.Icon(frame.transform, Icon(feature), 128);
            ic.C(0, 0, 128, 128);
            Tw.PopIn(ic.transform, 0.35f);
            UI.Label(body, Meta.FeatureName(feature), 4, Pal.Yellow, TextAnchor.MiddleCenter, true, true).TC(0, 236, 820, 64);
            UI.Label(body, Desc(feature), 3, Pal.Cream, TextAnchor.UpperCenter, false, true).TC(0, 312, 780, 180);
            if (hasGift)
            {
                var items = new List<RectTransform>();
                var cap = UI.Label(body, "Unlock gift:", 3, Pal.Yellow, TextAnchor.MiddleLeft, true, true);
                cap.wrap = false;
                cap.RT().sizeDelta = new Vector2(cap.PreferredWidth() + 10f, 64f);
                items.Add(cap.RT());
                foreach (var r in gift) chips.Add(MetaUi.Chip(body, Meta.RewardIcon(r), "x" + UI.Num(r.amount), Color.white, 4, 64f));
                items.AddRange(chips);
                MetaUi.Row(items, 20f, 0.5f, 0f, 0f, 190f);
            }
            UI.Btn(body, "btn_green", "GREAT!", p.Close).BC(0, 10, 360, 120);
            Sfx.Play("reward");
        }
    }

    // =====================================================================================
    //  A hero joins
    // =====================================================================================
    public static class NewHeroPopup
    {
        public static void Show(HeroDef d, Action onClose)
        {
            var p = new Popup("NEW HERO", 960, 1120);
            p.onClose = onClose;
            var body = p.body;     // 900 wide
            var stage = UI.Panel(body, "panel_inset", false, "stage").TC(0, 10, 900, 400);
            float z = Mathf.Floor(380f / Art.Unit(d.sprite).iconPx);
            var im = MetaUi.Portrait(stage.transform, d.sprite, Art.Unit(d.sprite).iconPx * Mathf.Min(z, 6f), true);
            im.Pin(0.5f, 0f, 0f, 14f);
            Tw.PopIn(im.transform, 0.45f);
            UI.Label(body, d.name + " <#c3cde4>" + d.title + "</>", 5, Color.white, TextAnchor.MiddleCenter, true, true).TC(0, 424, 900, 76);
            UI.Label(body, d.blurb, 3, Pal.Cream, TextAnchor.UpperCenter, false, true).TC(0, 504, 860, 90);
            var tr = UI.Panel(body, "panel_inset", false, "trait").TC(0, 600, 900, 170);
            UI.Label(tr.transform, d.traitName, 3, Pal.Yellow, TextAnchor.MiddleLeft, true, true).TL(30, 16, 840, 44);
            UI.Label(tr.transform, d.traitDesc, 3, Color.white, TextAnchor.UpperLeft, false, true).TL(30, 62, 840, 96);
            UI.Label(body, "Change your team of 5 on the Heroes page.", 2, Pal.Light, TextAnchor.MiddleCenter, true, true).TC(0, 782, 880, 40);
            UI.Btn(body, "btn_green", "WELCOME!", p.Close).BC(0, 10, 420, 120);
            Sfx.Play("unlock");
        }
    }

    // =====================================================================================
    //  What waits in a camp: map rule, advice and every monster with its traits
    // =====================================================================================
    public static class CampInfoPopup
    {
        public static void Show(CampDef c)
        {
            var p = new Popup(c.name.ToUpperInvariant(), 1000, 1560, field: true);
            MetaUi.FitTitle(p);
            var content = UI.Scroll(p.body, out var sr);
            sr.RT().Fill(0, 0, 0, 10);
            float y = 0f;
            var top = UI.Panel(content, "panel_wood", false, "rule").TL(0, y, 940, 246);
            UI.Icon(top.transform, "map", 84).TL(30, 28, 84, 84);
            UI.Label(top.transform, c.ruleName != null ? c.ruleName + ": <#fff1cf>" + c.ruleDesc + "</>" : "Open field: <#fff1cf>no special rule.</>", 3, Pal.Yellow, TextAnchor.UpperLeft, true, true).TL(136, 26, 770, 90);
            UI.Label(top.transform, c.tip, 3, Pal.Cream, TextAnchor.UpperLeft, false, true).TL(136, 124, 770, 92);
            y += 258f;
            foreach (var id in Db.Roster(c))
            {
                var e = Db.Enemy(id);
                var tr = e.Traits();
                float h = Mathf.Max(176f, 78f + 76f * Mathf.Max(1, tr.Count));
                var row = UI.Panel(content, "panel_inset", false, "row").TL(0, y, 940, h);
                MetaUi.Portrait(row.transform, e.sprite, 156f, true).Pin(0f, 0.5f, 104f - MetaUi.UnitSize(e.sprite, 156f) / 2f, 0f);
                UI.Label(row.transform, e.name + (e.type == EnemyType.RaidBoss ? "  <#e0705c>RAID BOSS</>" : e.IsBoss ? "  <#e0705c>BOSS</>" : e.type == EnemyType.Elite ? "  <#e0705c>ELITE</>" : ""), 3, Pal.Yellow, TextAnchor.MiddleLeft, true, true).TL(210, 14, 700, 48);
                if (tr.Count == 0) UI.Label(row.transform, e.melee ? "Fights up close." : "Shoots from range " + e.range.ToString("0.#") + ".", 2, Pal.Light, TextAnchor.MiddleLeft, false, true).TL(210, 72, 700, 50);
                for (int i = 0; i < tr.Count; i++)
                {
                    UI.Icon(row.transform, tr[i][0], 56).TL(208, 72 + i * 76, 56, 56);
                    UI.Label(row.transform, tr[i][1] + ": <#fff1cf>" + tr[i][2] + "</>", 2, Pal.Cyan, TextAnchor.MiddleLeft, false, true).TL(278, 66 + i * 76, 640, 68);
                }
                y += h + 10f;
            }
            UI.SetContentHeight(content, y);
        }
    }

    // =====================================================================================
    //  Daily login (7 days)
    // =====================================================================================
    public static class DailyLoginPopup
    {
        public static void Show(Action onClose = null)
        {
            var p = new Popup("DAILY CHECK-IN", 1000, 1080, field: true);
            p.onClose = onClose;
            var body = p.body;   // 940 wide
            UI.Label(body, "Log in every day for gifts. Day 7 gives 5 Shards!", 3, Pal.Cream, TextAnchor.MiddleCenter, false, true).TopBar(4, 92, 10, 10);

            bool can = Meta.CanClaimLogin();
            int idx = Meta.LoginIndex();
            int claimedCount = can ? idx : (idx == 0 && Save.D.loginDay > 0 ? 7 : idx);
            int n = Mathf.Min(7, Meta.LoginRewards.Length);
            for (int i = 0; i < n; i++)
            {
                float cw = i == 6 ? 460f : 220f;
                const float ch = 290f;
                float x = (i < 4 ? i : i - 4) * 240f;
                float y = i < 4 ? 108f : 418f;
                var r = Meta.LoginRewards[i];
                bool isClaimed = i < claimedCount;
                bool isToday = can && i == idx;

                if (isToday) UI.Panel(body, "card_legendary", false, "today").TL(x - 10f, y - 10f, cw + 20f, ch + 20f);
                var cell = UI.Panel(body, "panel_parchment", false, "day" + (i + 1)).TL(x, y, cw, ch);
                var ct = cell.transform;
                UI.Label(ct, "Day " + (i + 1), 3, Pal.Ink, TextAnchor.MiddleCenter, true).TC(0, 18, cw - 20f, 46);
                if (r.type == "hero" && !string.IsNullOrEmpty(r.heroId))
                {
                    var hd = Db.Hero(r.heroId);
                    MetaUi.Portrait(ct, hd.sprite, 150f, isToday).Pin(0.5f, 0.5f, 0f, -4f);
                    UI.Label(ct, hd.name, 2, Pal.Ink, TextAnchor.MiddleCenter, true).BC(0, 18, cw - 20f, 40);
                }
                else
                {
                    if (r.type == "soul") MetaArt.ShardIcon(ct, Db.Hero(r.heroId), 126f).Pin(0.5f, 0.5f, 0f, 2f);
                    else UI.Icon(ct, Meta.RewardIcon(r), 96).Pin(0.5f, 0.5f, 0f, 2f);
                    UI.Label(ct, "x" + UI.Num(r.amount), 3, Pal.Ink, TextAnchor.MiddleCenter, true).BC(0, 20, cw - 20f, 44);
                }
                if (isClaimed)
                {
                    UI.Solid(ct, MetaUi.Shade).Fill(6, 6, 6, 6);
                    UI.Icon(ct, "check", 96).C(0, 0, 96, 96);
                }
            }

            string status = can ? "Today: Day " + (idx + 1) : "Claimed today. See you tomorrow!";
            UI.Label(body, status, 3, can ? Pal.Yellow : Pal.Light, TextAnchor.MiddleCenter, true, true).BottomBar(150, 60, 10, 10);
            if (can)
            {
                UI.Btn(body, "btn_green", "CLAIM", () =>
                {
                    int day = Meta.LoginIndex() + 1;
                    var got = Meta.ClaimLogin();
                    if (got == null) return;
                    var cb = p.onClose;
                    p.onClose = null;
                    p.Close();
                    RewardPopup.Show("DAY " + day, new List<Reward> { got }, cb);
                }).BC(0, 10, 440, 130);
            }
            else UI.Btn(body, "btn_blue", "CLOSE", p.Close).BC(0, 10, 440, 130);
        }
    }

    // =====================================================================================
    //  Patrol (idle rewards)
    // =====================================================================================
    public static class PatrolPopup
    {
        public static void Show()
        {
            var p = new Popup("PATROL", 940, 1060, field: true);
            var body = p.body;   // 880 wide
            UI.Icon(body, "patrol", 96).TL(8, 12, 96, 96);   // 24 px art x4
            UI.Label(body, "Your team patrols on its own and gathers rewards, even while you are away. Up to 8 hours.",
                3, Pal.Cream, TextAnchor.UpperLeft, false, true).TL(124, 8, 750, 132);

            var timeLbl = UI.Label(body, "", 3, Pal.Yellow, TextAnchor.MiddleCenter, true, true);
            timeLbl.TopBar(158, 56);
            var fill = UI.Bar(body, Pal.Green, out var barRt);
            barRt.TC(0, 224, 800, 50);
            var rewardsRoot = UI.Rect(body, "rewards");
            rewardsRoot.TopBar(300, 260);
            var note = UI.Label(body, "", 2, Pal.Light, TextAnchor.MiddleCenter, false, true);
            note.BottomBar(150, 70, 20, 20);

            Button btn = null;
            btn = UI.Btn(body, "btn_green", "CLAIM", () =>
            {
                var got = Meta.ClaimPatrol();
                if (got == null) { UI.Toast("No patrol rewards yet"); return; }
                p.Close();
                RewardPopup.Show("PATROL", got);
            });
            btn.BC(0, 10, 440, 130);

            string sig = null;
            Action tick = () =>
            {
                if (!p.root || !timeLbl) return;
                int sec = Meta.PatrolSeconds();
                timeLbl.text = "Patrolled " + MetaUi.HourClock(sec) + " / " + MetaUi.HourClock(Meta.PatrolMaxSec);
                MetaUi.SetBar(fill, sec / (float)Meta.PatrolMaxSec);
                var rw = Meta.PatrolRewards();
                string s = "";
                foreach (var r in rw) s += r.type + r.amount + ";";
                if (s != sig)
                {
                    sig = s;
                    MetaUi.Clear(rewardsRoot);
                    if (rw.Count == 0)
                        UI.Label(rewardsRoot, "No rewards yet", 3, Pal.Grey, TextAnchor.MiddleCenter, true, true).Fill();
                    for (int i = 0; i < rw.Count; i++)
                    {
                        float x = (i - (rw.Count - 1) / 2f) * 230f;
                        MetaUi.RewardCell(rewardsRoot, rw[i], 170f).TC(x, 6, 170, 170);
                        UI.Label(rewardsRoot, Meta.RewardName(rw[i]), 2, Pal.Cream, TextAnchor.UpperCenter, false, true).TC(x, 184, 222, 60);
                    }
                }
                bool can = Meta.CanClaimPatrol();
                if (btn) btn.interactable = can;
                note.text = !can ? "Patrol a little longer to earn rewards."
                    : sec >= Meta.PatrolMaxSec ? "Full! Claim now to keep gathering."
                    : "Higher Camps give better patrol rewards.";
            };
            tick();
            p.root.gameObject.AddComponent<MetaTicker>().onTick = tick;
        }
    }

    // =====================================================================================
    //  Settings + test cheats
    // =====================================================================================
    public static class SettingsPopup
    {
        public static void Show()
        {
            var p = new Popup("SETTINGS", 960, 1582, field: FieldSkin.InCamp);
            Build(p);
        }

        static void Build(Popup p)
        {
            if (p == null || !p.root) return;
            var body = p.body;   // 900 wide
            MetaUi.Clear(body);
            float y = 16f;
            Toggle(body, y, "Sound", Save.D.sfxOn, () =>
            {
                Save.D.sfxOn = !Save.D.sfxOn;
                Save.Write();
                Build(p);
            });
            y += 124f;
            Toggle(body, y, "Music", Save.D.musicOn, () =>
            {
                Save.D.musicOn = !Save.D.musicOn;
                Save.Write();
                Sfx.RefreshMusic();
                Build(p);
            });
            y += 124f;
            Toggle(body, y, "Show FPS (debug)", Save.D.showFps, () =>
            {
                Save.D.showFps = !Save.D.showFps;
                Save.Write();
                FpsCounter.Refresh();
                Build(p);
            }, "fpsToggle");
            y += 136f;

            UI.Solid(body, Pal.Steel).TopBar(y, 6, 10, 10);
            y += 18f;
            UI.Label(body, "CHEAT (test build)", 3, Pal.Yellow, TextAnchor.MiddleCenter, true, true).TopBar(y, 50);
            y += 62f;

            const float bw = 440f, bh = 112f, gap = 16f;
            int n = 0;
            Action<string, string, Action> add = (sprite, text, act) =>
            {
                float x = n % 2 == 0 ? 0f : bw + 20f;
                float by = y + (n / 2) * (bh + gap);
                UI.Btn(body, sprite, text, act, 3).TL(x, by, bw, bh);
                n++;
            };
            add("btn_blue", "+5000 gold", () => { Meta.Grant(new Reward("gold", 5000)); UI.Toast("+5000 Gold"); });
            add("btn_blue", "+500 diamonds", () => { Meta.Grant(new Reward("diamond", 500)); UI.Toast("+500 Diamonds"); });
            add("btn_blue", "+20 books, stones", () =>
            {
                Meta.Grant(new List<Reward> { new Reward("token_up", 20), new Reward("token_break", 20) });
                UI.Toast("+20 Upgrade Books, +20 Breakthrough Stones");
            });
            add("btn_blue", "+5 keys", () => { Meta.Grant(new Reward("key_summon", 5)); UI.Toast("+5 Summon Keys"); });
            add("btn_blue", "Full energy", () =>
            {
                Save.D.energy = Mathf.Max(Save.D.energy, Db.EnergyMax);
                Save.D.energyTs = Save.Now;
                Save.Write();
                Meta.NotifyChanged();
                UI.Toast("Energy refilled");
            });
            add("btn_blue", "+5 medals", () =>
            {
                Meta.Grant(new List<Reward> { new Reward("medal_tanker", 5), new Reward("medal_attacker", 5), new Reward("medal_support", 5) });
                UI.Toast("+5 Medals of each type");
            });
            add("btn_yellow", "Next camp", () =>
            {
                var d = Save.D;
                if (d.campCleared < Db.MaxCampAvailable)
                {
                    d.campCleared++;
                    int c = d.campCleared;
                    if (c - 1 < d.campBestWave.Count)
                        d.campBestWave[c - 1] = Mathf.Max(d.campBestWave[c - 1], Db.Camp(c).waves);
                }
                Save.Write();
                p.Close();               // no second tap while the screen fades
                Game.I.ShowHome();
            });
            add("btn_yellow", "Unlock all features", () =>
            {
                if (Save.HasFlag("debug_unlock")) { UI.Toast("Everything is unlocked already"); return; }
                Meta.DebugUnlockAll();
                p.Close();
                Game.I.ShowHome();
                UI.Toast("All features unlocked");
            });
            add("btn_yellow", "Card effects test", () => Game.I.StartSlotLab());
            add("btn_yellow", "Cut-in test", () => Game.I.StartCutInLab());
            add("btn_yellow", "Battle test", () => Game.I.StartBattleTest());
            ClearDataButton(body).TL(0f, y + ((n + 1) / 2) * (bh + gap), 2 * bw + 20f, bh);
        }

        /// Debug button: wipes the save and restarts from the tutorial. The first tap only arms it.
        public static Button ClearDataButton(Transform parent)
        {
            bool armed = false;
            Button b = null;
            b = UI.Btn(parent, "btn_red", "CLEAR DATA", () =>
            {
                if (!armed) { armed = true; b.SetText("SURE? TAP AGAIN"); return; }
                b.interactable = false;
                Game.I.ClearDataAndRestart();       // closes the popup once the screen is black
            }, 4);
            return b;
        }

        static void Toggle(Transform body, float y, string text, bool on, Action onClick, string name = "toggle")
        {
            var row = UI.Panel(body, "panel_inset", false, name);
            row.TopBar(y, 112);
            UI.Label(row.transform, text, 3, Pal.Cream, TextAnchor.MiddleLeft, true, true).LC(36, 0, 500, 60);
            UI.Btn(row.transform, on ? "btn_green" : "btn_grey", on ? "ON" : "OFF", onClick, 3).RC(20, 0, 220, 88);
        }
    }
}
