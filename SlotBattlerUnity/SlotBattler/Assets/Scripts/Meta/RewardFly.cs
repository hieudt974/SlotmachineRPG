using System.Collections.Generic;
using UnityEngine;

namespace SB
{
    // =====================================================================================
    //  Claimed rewards fly to the place that keeps them: gold, diamonds and energy to the top bar (which counts up
    //  as they land), everything else to the tab where it is spent.
    //  RewardPopup does all of it for what it shows. Anywhere else call home.HoldReward in the frame of the grant, so the
    //  counter does not run ahead of the flight, and then Play.
    // =====================================================================================
    public static class RewardFly
    {
        const int MaxPieces = 8;
        const float Size = 72f, BurstTime = 0.24f, Stagger = 0.045f, FlyTime = 0.46f;

        /// from: world position the pieces burst out of.
        public static void Play(HomeScreen home, Reward r, Vector3 from)
        {
            if (!home || r == null || r.amount <= 0) return;
            var layer = home.flyLayer;
            Vector2 a = layer.InverseTransformPoint(from);
            int n = Mathf.Clamp(r.amount, 1, MaxPieces);
            home.flying += n;
            for (int i = 0; i < n; i++)
            {
                int share = r.amount / n + (i < r.amount % n ? 1 : 0);
                float ang = (90f + i * 360f / n) * Mathf.Deg2Rad, rad = n == 1 ? 0f : i % 2 == 0 ? 95f : 62f;
                Piece(home, layer, r, share, a, a + new Vector2(Mathf.Cos(ang), Mathf.Sin(ang)) * rad, 0.08f + i * Stagger, i % 2 == 0 ? 1f : -1f);
            }
        }

        /// The cells of a reward popup that was just closed (one row, see RewardPopup).
        public static void PlayRow(HomeScreen home, IList<Reward> rewards)
        {
            for (int i = 0; i < rewards.Count; i++)
                Play(home, rewards[i], Game.I.popupLayer.TransformPoint(new Vector3((i - (rewards.Count - 1) / 2f) * 212f, 73f, 0f)));
        }

        static void Piece(HomeScreen home, RectTransform layer, Reward r, int share, Vector2 a, Vector2 b, float wait, float side)
        {
            var ic = UI.Icon(layer, Meta.RewardIcon(r), Size);
            if (r.type == "soul" && !string.IsNullOrEmpty(r.heroId)) ic.sprite = Art.Shard(Db.Hero(r.heroId));
            var rt = ic.RT().C(a.x, a.y, Size, Size);
            Tw.To(ic, BurstTime, k =>
            {
                rt.anchoredPosition = Vector2.LerpUnclamped(a, b, k);
                rt.localScale = Vector3.one * Mathf.Lerp(0.4f, 1f, k);
            }, Tw.OutCubic, () => Tw.To(ic, wait, k => { }, null, () =>
            {
                var goal = home.FlyTarget(r);
                Vector2 c = layer.InverseTransformPoint(goal.TransformPoint(goal.rect.center));
                var mid = (b + c) / 2f + new Vector2(side * 110f, 0f);
                Tw.To(ic, FlyTime, k =>
                {
                    float q = 1f - k;
                    rt.anchoredPosition = q * q * b + 2f * q * k * mid + k * k * c;
                    rt.localScale = Vector3.one * Mathf.Lerp(1f, 0.7f, k);
                }, t => t * t, () =>
                {
                    Object.Destroy(ic.gameObject);
                    home.LandReward(r, share);
                });
            }));
        }
    }
}
