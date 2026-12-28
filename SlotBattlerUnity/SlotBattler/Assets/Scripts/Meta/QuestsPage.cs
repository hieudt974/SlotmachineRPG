using System;
using System.Collections.Generic;
using UnityEngine;
using UnityEngine.UI;

namespace SB
{
    // =====================================================================================
    //  Quests page: daily quests (+ activity chests) and achievements
    // =====================================================================================
    public static class QuestsPage
    {
        const float RowH = 176f, RowGap = 10f;

        public static void Build(HomeScreen home, RectTransform page, float w, float h)
        {
            UI.Solid(page, MetaUi.PageDim).Fill(0, 0, 0, -home.PageTop);      // up behind the currencies
            Meta.CheckDailyReset();
            bool daily = home.questTab == 0;

            // ---- sub tabs ----
            for (int i = 0; i < 2; i++)
            {
                int idx = i;
                bool on = home.questTab == i;
                var b = UI.Btn(page, on ? "tab_on" : "tab_off", i == 0 ? "Daily" : "Achievements", () => home.SetQuestTab(idx), 3,
                    on ? Pal.Yellow : Pal.Cream);
                b.TC(i == 0 ? -262f : 262f, 14, 510, 112);
                if (i == 0 ? DailyHasClaim() : AchievementHasClaim()) MetaUi.Dot(b.transform);
            }
            float top = 138f;

            // ---- daily activity points + 5 chests ----
            if (daily)
            {
                BuildPoints(home, page, top, w);
                top += 332f;
            }

            // ---- quest list (claimable first, claimed last) ----
            var content = UI.Scroll(page, out var sr);
            sr.RT().Fill(0, 0, 0, top);
            home.pageScroll = sr;

            var src = daily ? Meta.DailyQuests : Meta.Achievements;
            var sorted = new List<QuestDef>();
            foreach (var q in src) if (Meta.CanClaim(q, daily)) sorted.Add(q);
            foreach (var q in src) if (!Meta.CanClaim(q, daily) && !Meta.IsClaimed(q, daily)) sorted.Add(q);
            foreach (var q in src) if (Meta.IsClaimed(q, daily)) sorted.Add(q);

            float y = 6f;
            for (int i = 0; i < sorted.Count; i++)
            {
                Row(home, content, sorted[i], daily, y, w);
                y += RowH + RowGap;
            }
            UI.SetContentHeight(content, y + 16f + HomeScreen.TabOver);
        }

        static bool DailyHasClaim()
        {
            foreach (var q in Meta.DailyQuests) if (Meta.CanClaim(q, true)) return true;
            for (int i = 0; i < Meta.DailyChestPoints.Length; i++) if (Meta.CanClaimDailyChest(i)) return true;
            return false;
        }

        static bool AchievementHasClaim()
        {
            foreach (var q in Meta.Achievements) if (Meta.CanClaim(q, false)) return true;
            return false;
        }

        static void BuildPoints(HomeScreen home, Transform page, float top, float w)
        {
            int pts = Meta.DailyPoints();
            var chestPts = Meta.DailyChestPoints;
            int max = chestPts.Length > 0 ? chestPts[chestPts.Length - 1] : 100;
            var pn = UI.Panel(page, "panel_dark", false, "points");
            pn.TopBar(top, 322, 10, 10);
            var pt = pn.transform;
            float pw = w - 20f;
            UI.Label(pt, "Activity", 3, Pal.Cream, TextAnchor.MiddleLeft, true, true).TL(36, 22, 620, 48);
            UI.Label(pt, "Resets daily", 2, Pal.Light, TextAnchor.MiddleRight, false, true).TR(36, 26, 340, 40);

            // one row from 0 to max: the points box stands on 0, each chest on its own mark, the same margin on both sides
            const float box = 124f, edge = 36f, inset = 6f;    // inset: the frame of the bar around its fill
            float x0 = edge + box * 0.5f, span = pw - 2f * x0;
            var fill = UI.Bar(pt, Pal.Gold, out var bar);
            bar.TL(x0 - inset, 216, span + 2f * inset, 44);
            MetaUi.SetBar(fill, max > 0 ? pts / (float)max : 0f);

            var now = UI.Panel(pt, "panel_inset", false, "now").TL(x0 - box * 0.5f, 82, box, box);
            UI.Label(now.transform, Mathf.Min(pts, max).ToString(), 4, Pal.Yellow, TextAnchor.MiddleCenter, true, true).TC(0, 20, box, 56);
            UI.Label(now.transform, "pts", 2, Pal.Light, TextAnchor.MiddleCenter, true, true).TC(0, 74, box, 30);
            UI.Label(pt, "0", 2, Pal.Light, TextAnchor.MiddleCenter, true, true).TL(x0 - 60f, 262, 120, 30);

            for (int i = 0; i < chestPts.Length; i++)
            {
                int idx = i;
                bool claimed = (Save.D.dailyChestMask & (1 << i)) != 0;
                bool can = Meta.CanClaimDailyChest(i);
                float at = span * Mathf.Clamp01(chestPts[i] / (float)Mathf.Max(1, max)), cx = x0 + at;
                if (i < chestPts.Length - 1) UI.Solid(bar, new Color(0.09f, 0.08f, 0.15f, 0.6f), false, "mark").TL(inset + at - 2f, inset, 4, 44f - 2f * inset);
                var b = UI.Btn(pt, "panel_inset", null, () => ChestTap(home, idx));
                b.TL(cx - box * 0.5f, 82, box, box);
                var ic = UI.Icon(b.transform, claimed ? "chest_open" : "chest_closed", 96);
                ic.C(0, 2, 96, 96);
                if (!claimed && !can)
                {
                    ic.color = new Color(0.62f, 0.62f, 0.68f, 1f);
                    UI.Icon(b.transform, "lock", 44).BR(5, 5, 44, 44);
                }
                if (claimed) UI.Icon(b.transform, "check", 48).BR(4, 4, 48, 48);
                if (can)
                {
                    ic.gameObject.AddComponent<MetaBobber>();
                    MetaUi.Dot(b.transform);
                }
                UI.Label(pt, chestPts[i].ToString(), 2, pts >= chestPts[i] ? Pal.Yellow : Pal.Light, TextAnchor.MiddleCenter, true, true).TL(cx - 60f, 262, 120, 30);
            }
        }

        static void ChestTap(HomeScreen home, int i)
        {
            if (i < 0 || i >= Meta.DailyChestRewards.Length) return;
            var rw = Meta.DailyChestRewards[i];
            string title = Meta.DailyChestPoints[i] + "-POINT CHEST";
            if (Meta.CanClaimDailyChest(i))
            {
                ClaimAll(home, true, null, title);
                return;
            }
            bool claimed = (Save.D.dailyChestMask & (1 << i)) != 0;
            RewardPopup.Preview(title, rw, claimed ? "Claimed today" : "Needs " + Meta.DailyChestPoints[i] + " activity points");
        }

        static void Row(HomeScreen home, Transform content, QuestDef q, bool daily, float y, float w)
        {
            int prog = Meta.Progress(q, daily);
            bool claimed = Meta.IsClaimed(q, daily);
            bool can = Meta.CanClaim(q, daily);
            float rw = w - 40f;
            var row = UI.Panel(content, "panel_parchment", false, q.id).TL(20, y, rw, RowH);
            var t = row.transform;

            UI.Label(t, q.desc, 3, Pal.Ink, TextAnchor.UpperLeft, true).TL(34, 22, rw - 440f, 88);
            var fill = UI.Bar(t, can || claimed ? Pal.Green : Pal.Gold, out var bar);
            bar.TL(34, 114, 440, 44);
            MetaUi.SetBar(fill, q.target > 0 ? prog / (float)q.target : 1f);
            UI.Label(bar, UI.Num(Mathf.Min(prog, q.target)) + "/" + UI.Num(q.target), 2, Color.white, TextAnchor.MiddleCenter, true, true).Fill();
            if (daily && q.points > 0)
                UI.Label(t, "+" + q.points + " pts", 2, Pal.Brown, TextAnchor.MiddleLeft, true).TL(488, 114, 170, 44);

            var r = q.reward;
            RectTransform gift = null;
            if (r != null)
            {
                gift = UI.Icon(t, Meta.RewardIcon(r), 80).RT().TR(250, 20, 80, 80);
                UI.Label(t, "x" + UI.Num(r.amount), 3, Pal.Ink, TextAnchor.MiddleCenter, true).TR(220, 108, 140, 44);
            }

            if (claimed)
            {
                UI.Solid(t, new Color(0.09f, 0.08f, 0.15f, 0.35f)).Fill(6, 6, 6, 6);
                UI.Icon(t, "check", 80).TR(84, 48, 80, 80);
                UI.Icon(t, "scroll", 48).TR(14, 12, 48, 48);
            }
            else if (can) UI.Btn(t, "btn_green", "CLAIM", () => ClaimAll(home, daily, gift), 3).TR(24, 33, 200, 110);
            else UI.Label(t, "In progress", 3, Pal.Brown, TextAnchor.MiddleCenter, true).TR(24, 33, 200, 110);
        }

        /// One tap on anything that is ready claims everything that is ready on this tab. A single reward flies off at once,
        /// several are added up in a popup first.
        static void ClaimAll(HomeScreen home, bool daily, RectTransform gift, string title = null)
        {
            var from = gift ? gift.TransformPoint(gift.rect.center) : Vector3.zero;    // the claim rebuilds the page
            var got = Meta.ClaimAllQuests(daily, out int boxes);
            if (boxes == 0) return;
            if (boxes == 1 && gift && got.Count == 1)
            {
                home.HoldReward(got[0]); home.UpdateTopBar();
                Sfx.Play("reward");
                RewardFly.Play(home, got[0], from);
            }
            else RewardPopup.Show(boxes == 1 && title != null ? title : "REWARDS", got);
        }
    }
}
