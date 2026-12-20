using System;
using UnityEngine;

namespace SB
{
    /// Rewarded ads. PLACEHOLDER until an ad SDK is integrated: shows a short "ad" screen, then grants the reward.
    public static class Ads
    {
        public static bool Busy { get; private set; }

        public static void ShowRewarded(Action onRewarded)
        {
            if (Busy) return;
            Busy = true;
            var root = UI.Rect(Game.I.topLayer, "adPlaceholder").Fill();
            UI.Solid(root, new Color(0.02f, 0.02f, 0.05f, 0.96f), true, "dim").Fill();
            UI.Label(root, "AD", 8, Pal.Gold, TextAnchor.MiddleCenter, true, true).C(0, 80, 600, 160);
            var l = UI.Label(root, "Rewarded ad placeholder", 3, Pal.Cream, TextAnchor.MiddleCenter, false, true);
            l.C(0, -60, 900, 60);
            Tw.Delay(1.6f, () =>
            {
                Busy = false;
                if (root) UnityEngine.Object.Destroy(root.gameObject);
                onRewarded?.Invoke();
            });
        }
    }
}
