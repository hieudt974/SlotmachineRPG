using System.Collections.Generic;
using UnityEngine;
using UnityEngine.UI;

namespace SB
{
    /// Claimed rewards burst out of where they were shown and fly to where they are kept: gold, diamonds and energy to the
    /// top bar, keys to the Summon tab, everything heroes need to the Heroes tab. The counters of the top bar stay on the
    /// old value until the icons land and then count up with them.
    /// Lives under the home screen, so it goes away with it.
    public class RewardFly : MonoBehaviour
    {
        class Piece
        {
            public RectTransform rt;
            public Vector2 from, mid, bend, to;
            public float delay;
            public int amount, reward;
            public bool landed;
        }

        const float Burst = 0.26f, Rest = 0.1f, Flight = 0.46f, Linger = 0.3f, IconSize = 66f;

        HomeScreen home;
        IList<Reward> rewards;
        Transform owner;               // popup that shows the rewards; closed without a launch = no show
        int[] held;                    // per reward: the part the counters do not show yet
        readonly List<Piece> pieces = new List<Piece>();
        float t, end;

        public bool Launched { get; private set; }
        public bool HitsTop { get; private set; }
        public bool HitsTabs { get; private set; }

        /// Call right after the rewards were granted. Null when there is no home screen to fly to.
        public static RewardFly Prepare(IList<Reward> rewards, Transform owner)
        {
            var home = Game.I ? Game.I.home : null;
            if (!home || rewards == null || rewards.Count == 0) return null;
            var f = UI.Rect(home.transform, "rewardFly").Fill().gameObject.AddComponent<RewardFly>();
            f.home = home; f.rewards = rewards; f.owner = owner;
            f.held = new int[rewards.Count];
            for (int i = 0; i < rewards.Count; i++) { f.held[i] = rewards[i].amount; home.Hold(rewards[i].type, rewards[i].amount); }
            home.flights.Add(f);
            return f;
        }

        public static Vector3 CenterOf(RectTransform rt) => rt.TransformPoint(rt.rect.center);

        /// from: where each reward was shown, in world space.
        public void Launch(IList<Vector3> from)
        {
            if (Launched || !home) return;
            Launched = true;
            // above the popups too: another popup may still be open
            var cv = gameObject.AddComponent<Canvas>();
            cv.overrideSorting = true; cv.sortingOrder = HomeScreen.LiftOrder + 1;
            for (int r = 0; r < rewards.Count && r < from.Count; r++)
            {
                var rw = rewards[r];
                var target = home.RewardTarget(rw.type, out bool top);
                if (top) HitsTop = true; else HitsTabs = true;
                Vector2 a = transform.InverseTransformPoint(from[r]), b = transform.InverseTransformPoint(CenterOf(target));
                int max = rw.type == "gold" ? 12 : rw.type == "diamond" ? 9 : 5;
                int n = Mathf.Clamp(rw.amount, 1, max);
                for (int i = 0; i < n; i++)
                {
                    float ang = (i + Random.Range(0.2f, 0.8f)) / n * Mathf.PI * 2f, far = n == 1 ? 0f : Random.Range(60f, 130f);
                    var p = new Piece { reward = r, from = a, to = b, delay = r * 0.07f + i * 0.035f };
                    p.amount = rw.amount * (i + 1) / n - rw.amount * i / n;      // the shares add up to the whole
                    p.mid = a + new Vector2(Mathf.Cos(ang), Mathf.Sin(ang)) * far;
                    p.bend = Vector2.Lerp(p.mid, b, 0.35f) + new Vector2(p.mid.x < b.x ? -110f : 110f, 0f);
                    p.rt = Icon(rw);
                    p.rt.anchoredPosition = a; p.rt.localScale = Vector3.zero;
                    pieces.Add(p);
                    end = Mathf.Max(end, p.delay + Burst + Rest + Flight + Linger);
                }
            }
            Sfx.Play("coin", 0.7f);
        }

        RectTransform Icon(Reward r)
        {
            if ((r.type == "soul" || r.type == "hero") && !string.IsNullOrEmpty(r.heroId))
                return MetaArt.SoulIcon(transform, Db.Hero(r.heroId), 84f).C(0, 0, 84, 84);
            string icon = Meta.RewardIcon(r);
            var im = UI.Img(transform, FieldSkin.InCamp ? FieldSkin.Icon(icon) : Art.Icon(icon), false, icon);
            im.preserveAspect = true;
            return im.C(0, 0, IconSize, IconSize).RT();
        }

        void Update()
        {
            if (!Launched) { if (!owner) Destroy(gameObject); return; }
            t += Mathf.Min(Time.unscaledDeltaTime, 0.05f);
            foreach (var p in pieces)
            {
                if (p.landed) continue;
                float k = t - p.delay;
                if (k <= 0f) continue;
                if (k < Burst)
                {
                    float q = k / Burst;
                    p.rt.anchoredPosition = Vector2.Lerp(p.from, p.mid, Tw.OutCubic(q));
                    p.rt.localScale = Vector3.one * Mathf.LerpUnclamped(0.3f, 1f, Tw.OutBack(q));
                    continue;
                }
                float f = Mathf.Clamp01((k - Burst - Rest) / Flight);
                if (f >= 1f) { Land(p); continue; }
                float e = f * f, u = 1f - e;
                p.rt.anchoredPosition = u * u * p.mid + 2f * u * e * p.bend + e * e * p.to;
                p.rt.localScale = Vector3.one * Mathf.Lerp(1f, 0.75f, e);
            }
            if (t >= end) Destroy(gameObject);
        }

        void Land(Piece p)
        {
            p.landed = true;
            p.rt.gameObject.SetActive(false);
            held[p.reward] -= p.amount;
            string type = rewards[p.reward].type;
            home.Hold(type, -p.amount);
            var target = home.RewardTarget(type, out bool top);
            Tw.Punch(target, top ? 0.3f : 0.07f, 0.16f);
            Sfx.Play("coin", 0.35f, 0.12f);
        }

        void OnDestroy()
        {
            if (!home) return;
            home.flights.Remove(this);
            for (int i = 0; i < held.Length; i++) if (held[i] != 0) home.Hold(rewards[i].type, -held[i]);
        }
    }
}
