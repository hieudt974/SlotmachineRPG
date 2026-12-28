using System;
using UnityEngine;
using UnityEngine.UI;

namespace SB
{
    /// The first picture of the game: splash art and a loading bar. Nothing is really loaded, the bar fills in Duration seconds.
    /// The art comes in three layers (ArtSource/toon/build_splash.py), so that logo, heroes and bar fit every phone.
    public class LoadingScreen : MonoBehaviour
    {
        public const float Duration = 1f;
        const float SceneW = 1400, SceneH = 1760, SceneTop = 120;   // SceneTop: rows of the scene that may hide behind the logo
        const float RaysMid = 1070;                                 // this height of the scene and of back.png stays together when the scene is scaled
        const float BarW = 800, BarH = 76;

        /// 0..1, what the bar shows.
        public float Progress { get; private set; }
        RawImage back, scene, logo;
        RectTransform plate, bar;
        Image fill;
        PixelLabel label;
        Action done;
        float t, lastH;
        int frames;

        public static LoadingScreen Show(Transform parent, Action done)
        {
            var l = UI.Rect(parent, "Loading").Fill().gameObject.AddComponent<LoadingScreen>();
            l.done = done;
            l.Build();
            return l;
        }

        RawImage Layer(string file)
        {
            var im = UI.Rect(transform, file).gameObject.AddComponent<RawImage>();
            im.texture = Resources.Load<Texture2D>("Art/Splash/" + file);
            im.raycastTarget = false;
            return im;
        }

        void Build()
        {
            back = Layer("back"); scene = Layer("scene"); logo = Layer("logo");
            // a dark plate and a green bar: they stand out on any ground
            plate = UI.Round(transform, Pal.Ink, "plate").RT();
            fill = UI.Bar(plate, Art.Hex("5bd63f"), out bar);
            bar.C(0, 0, BarW, BarH);
            label = UI.Label(bar, "", 4, Color.white, TextAnchor.MiddleCenter, true, true).Fill(0, 4, 0, 0);
            Layout();
            SetProgress(0f);
        }

        /// Logo at the top, bar at the bottom, the scene stands on the lower edge and takes the height between.
        public void Layout()
        {
            float h = lastH = Game.I.canvasRT.rect.height;
            float tall = Mathf.InverseLerp(1886f, 2400f, h);        // 9:16 .. 9:20
            float lk = Mathf.Lerp(0.82f, 0.97f, tall), top = Mathf.Lerp(36f, 116f, tall);
            var lt = logo.texture; float lw = lt ? lt.width * lk : 0f, lh = lt ? lt.height * lk : 0f;
            logo.TC(0, top, lw, lh);
            float k = Mathf.Clamp((h - top - lh + 20f) / (SceneH - SceneTop), 0.78f, 1.1f);     // under 0.78 the sides of the picture would show
            scene.BC(0, 0, SceneW * k, SceneH * k);
            back.BC(0, (k - 1f) * RaysMid, 1080, 2640);
            if (h > 2640f + (k - 1f) * RaysMid) back.BC(0, 0, 1080 * h / 2640f, h);
            plate.BC(0, Mathf.Lerp(62f, 92f, tall), BarW + 28f, BarH + 28f);
            SetProgress(Progress);
        }

        void SetProgress(float p)
        {
            Progress = p;
            UI.SetBar(fill, p);
            label.text = "LOADING " + Mathf.RoundToInt(p * 100f) + "%";
        }

        void Update()
        {
            if (Game.I.canvasRT.rect.height != lastH) Layout();
            if (done == null) return;
            if (++frames > 2) t += Mathf.Min(Time.unscaledDeltaTime, 0.25f);     // the time of the first frames is the start of the game itself
            SetProgress(Mathf.SmoothStep(0f, 1f, t / Duration));
            if (t < Duration) return;
            var d = done; done = null;
            d();
        }

        void OnDestroy()
        {   // shown once per start, large: do not keep it in memory
            foreach (var im in new[] { back, scene, logo })
                if (im && im.texture) { var tex = im.texture; im.texture = null; Resources.UnloadAsset(tex); }
        }
    }
}
