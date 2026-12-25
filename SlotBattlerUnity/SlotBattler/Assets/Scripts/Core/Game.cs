using System;
using UnityEngine;
using UnityEngine.EventSystems;
using UnityEngine.UI;

namespace SB
{
    /// Bootstrap + top-level navigation (Home <-> Run). Everything is built in code;
    /// the scene only needs to exist.
    public class Game : MonoBehaviour
    {
        public static Game I;
        public static bool AutoBoot = true;
        public static float DevSpeed = 1f;         // battle time multiplier for automated play-throughs
        public const float ViewW = 13.5f;          // world tiles visible across the screen width
        public const float CanvasW = 1080f;

        public Camera cam;
        public Canvas canvas;
        public RectTransform canvasRT;
        public RectTransform worldLayer;   // labels that follow world objects (damage numbers)
        public RectTransform screenLayer;  // home screen / run HUD
        public RectTransform popupLayer;   // modal popups
        public RectTransform topLayer;     // tutorial, toasts, fades
        public Transform world;            // root of world-space objects

        public HomeScreen home;
        public RunController run;
        Image fade;

        [RuntimeInitializeOnLoadMethod(RuntimeInitializeLoadType.AfterSceneLoad)]
        static void Boot()
        {
            if (I || !AutoBoot) return;
            // the UI is English: numbers always use '.' as the decimal separator, whatever the device locale
            var inv = System.Globalization.CultureInfo.InvariantCulture;
            System.Globalization.CultureInfo.DefaultThreadCurrentCulture = inv;
            System.Threading.Thread.CurrentThread.CurrentCulture = inv;
            new GameObject("Game").AddComponent<Game>();
        }

        void Awake()
        {
            I = this;
            DontDestroyOnLoad(gameObject);
            Application.targetFrameRate = 60;
            Screen.sleepTimeout = SleepTimeout.NeverSleep;
            Save.Load();
            Meta.TickEnergy();
            Meta.CheckDailyReset();
            SetupCamera();
            SetupCanvas();
            UpdateCameraSize();       // again, now that the canvas exists
            world = new GameObject("World").transform;
        }

        void Start()
        {
            if (UnityEngine.SceneManagement.SceneManager.GetActiveScene().name == BattleSandbox.SceneName) { BattleSandbox.Begin(); return; }
            if (UnityEngine.SceneManagement.SceneManager.GetActiveScene().name == SlotSandbox.SceneName)
            {   // SB_AUTOPLAY_CASES: the automated check of the card test runs here instead
                if (SlotLab.CheckCases != null) SlotLab.Begin(); else SlotSandbox.Begin();
                return;
            }
            if (!Save.HasFlag("ftue_done")) StartRun(1);   // first launch goes straight into the tutorial battle
            else ShowHome();
        }

        void SetupCamera()
        {
            cam = Camera.main;
            if (!cam)
            {
                var go = new GameObject("Main Camera") { tag = "MainCamera" };
                cam = go.AddComponent<Camera>();
                go.AddComponent<AudioListener>();
            }
            DontDestroyOnLoad(cam.gameObject);
            cam.orthographic = true;
            cam.clearFlags = CameraClearFlags.SolidColor;
            cam.backgroundColor = Pal.Ink;
            cam.nearClipPlane = 0.1f; cam.farClipPlane = 100f;
            cam.transform.position = new Vector3(0, 0, -10);
            if (!cam.GetComponent<AudioListener>() && !FindFirstObjectByType<AudioListener>()) cam.gameObject.AddComponent<AudioListener>();
            UpdateCameraSize();
        }

        public Camera clearCam;
        int lastW, lastH;
        RenderTexture lastTarget;

        /// Portrait game: when the window (or render target) is wider than 9:16 - editor Game view, desktop build,
        /// tablets - render inside a centred 9:16 column with black bars. The canvas is always 1080 units wide.
        void UpdateCameraSize()
        {
            lastW = Screen.width; lastH = Screen.height;
            var tt = cam.targetTexture; lastTarget = tt;
            float tw = tt ? tt.width : Screen.width, th = tt ? tt.height : Screen.height;
            float screenAspect = tw / Mathf.Max(1f, th);
            float w = 1f;
            if (screenAspect > 0.5725f)
            {
                w = 0.5625f / screenAspect;
                if (!clearCam)
                {
                    var go = new GameObject("ClearCamera");
                    DontDestroyOnLoad(go);
                    clearCam = go.AddComponent<Camera>();
                    clearCam.depth = cam.depth - 10; clearCam.clearFlags = CameraClearFlags.SolidColor; clearCam.backgroundColor = Color.black;
                    clearCam.cullingMask = 0; clearCam.orthographic = true;
                }
                clearCam.targetTexture = tt;
                clearCam.enabled = true;
            }
            else if (clearCam) clearCam.enabled = false;
            cam.rect = new Rect((1f - w) / 2f, 0, w, 1);
            float aspect = screenAspect * w;
            cam.orthographicSize = ViewW / 2f / Mathf.Max(0.1f, aspect);
            // CanvasScaler measures the whole display, not the camera's column, so the scale is set here instead
            if (canvas) canvas.scaleFactor = Mathf.Max(0.01f, tw * w / CanvasW);
        }

        /// Re-evaluate the viewport (after the camera target changed).
        public void RefreshViewport()
        {
            float bottom = CameraBottom;
            UpdateCameraSize();
            if (run) run.OnAspectChanged(); else SetCameraBottom(bottom);
        }

        public float ViewH => cam.orthographicSize * 2f;
        /// World tiles per canvas unit.
        public float TilesPerUnit => ViewW / CanvasW;
        /// Place the camera so that the bottom edge of the screen is at world y.
        public void SetCameraBottom(float y) { var p = cam.transform.position; p.y = y + cam.orthographicSize; cam.transform.position = p; }
        public float CameraBottom => cam.transform.position.y - cam.orthographicSize;

        void SetupCanvas()
        {
            var go = new GameObject("Canvas", typeof(RectTransform));
            go.layer = 5;
            DontDestroyOnLoad(go);
            canvas = go.AddComponent<Canvas>();
            canvas.renderMode = RenderMode.ScreenSpaceCamera;
            canvas.worldCamera = cam;
            canvas.planeDistance = 10;
            canvas.sortingOrder = 20000;      // above every world sprite (units 3000+, bars 6000, fx 8000)
            canvas.referencePixelsPerUnit = 100;
            go.AddComponent<GraphicRaycaster>();
            canvasRT = (RectTransform)go.transform;
            worldLayer = UI.Rect(canvasRT, "WorldLayer").Fill();
            screenLayer = UI.Rect(canvasRT, "ScreenLayer").Fill();
            popupLayer = UI.Rect(canvasRT, "PopupLayer").Fill();
            topLayer = UI.Rect(canvasRT, "TopLayer").Fill();

            if (!FindFirstObjectByType<EventSystem>())
            {
                var es = new GameObject("EventSystem");
                DontDestroyOnLoad(es);
                es.AddComponent<EventSystem>();
                es.AddComponent<StandaloneInputModule>();
            }
        }

        void Update()
        {
            if (Screen.width != lastW || Screen.height != lastH || cam.targetTexture != lastTarget) RefreshViewport();
        }

        /// World position -> local position inside a full-screen layer (anchor centre).
        public Vector2 WorldToCanvas(Vector3 w)
        {
            Vector2 sp = cam.WorldToScreenPoint(w);
            RectTransformUtility.ScreenPointToLocalPointInRectangle(canvasRT, sp, cam, out var lp);
            return lp;
        }

        public Vector3 ScreenToWorld(Vector2 screen)
        {
            var w = cam.ScreenToWorldPoint(new Vector3(screen.x, screen.y, 10));
            w.z = 0; return w;
        }

        // ---------------- navigation ----------------
        public void ShowHome()
        {
            Transition(() =>
            {
                Time.timeScale = 1f;
                Tutorial.Clear();
                Popup.CloseAll();
                if (run) { run.Dispose(); run = null; }
                SlotLab.Close();
                if (home) Destroy(home.gameObject);
                home = UI.Rect(screenLayer, "Home").Fill().gameObject.AddComponent<HomeScreen>();
                Sfx.Music("music_home");
            });
        }

        public void StartRun(int camp) => StartRun(camp, false);

        /// Debug: the slot machine with every card effect on demand.
        public void StartSlotLab()
        {
            Transition(() =>
            {
                Tutorial.Clear();
                Popup.CloseAll();
                if (home) { Destroy(home.gameObject); home = null; }
                SlotLab.Begin();
            });
        }

        /// Debug: forget everything and start over with the tutorial, as on the first launch.
        public void ClearDataAndRestart() => StartRun(1, true);

        void StartRun(int camp, bool wipe)
        {
            Transition(() =>
            {
                Time.timeScale = 1f;
                Tutorial.Clear();
                Popup.CloseAll();
                if (home) { Destroy(home.gameObject); home = null; }
                if (run) { run.Dispose(); run = null; }
                SlotLab.Close();
                if (wipe)
                {   // only now: the old screen is gone and cannot write into the new save any more
                    Save.Reset();
                    Meta.CheckDailyReset();
                    Sfx.RefreshMusic();
                }
                run = new GameObject("Run").AddComponent<RunController>();
                run.Begin(camp);
            });
        }

        void Transition(Action mid)
        {
            if (!fade)
            {
                fade = UI.Solid(topLayer, Pal.Ink, true, "fade").Fill();
                fade.color = new Color(Pal.Ink.r, Pal.Ink.g, Pal.Ink.b, 1f);
                mid();
                FadeOut();
                return;
            }
            fade.transform.SetAsLastSibling();
            fade.raycastTarget = true;
            var c = Pal.Ink;
            Tw.To(fade, 0.18f, k => fade.color = new Color(c.r, c.g, c.b, k), null, () => { mid(); FadeOut(); });
        }

        void FadeOut()
        {
            var c = Pal.Ink;
            fade.transform.SetAsLastSibling();
            Tw.To(fade, 0.25f, k => fade.color = new Color(c.r, c.g, c.b, 1 - k), null, () => fade.raycastTarget = false);
        }

        void OnApplicationPause(bool pause) { if (pause) Save.Write(); }
        void OnApplicationQuit() { Save.Write(); }
    }
}
