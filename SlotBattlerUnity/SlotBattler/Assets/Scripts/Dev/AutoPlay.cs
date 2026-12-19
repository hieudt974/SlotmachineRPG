using System;
using System.Collections.Generic;
using System.IO;
using UnityEngine;
using UnityEngine.UI;

namespace SB
{
    /// Automated play-through used for verification: plays the FTUE and the following camps by pressing the real
    /// buttons, walks through the home screens and saves screenshots. Enabled only when the environment variable
    /// SB_AUTOPLAY holds an output folder (SB_AUTOPLAY_CAMPS = how many camps to play, default 2).
    public class AutoPlay : MonoBehaviour
    {
        public static bool Enabled, Finished;
        public static int Errors;
        static string outDir;
        static int maxCamps = 2;
        RenderTexture rt;
        int shot;
        float nextAct, startT, homeT = -1;
        readonly HashSet<string> shotKeys = new HashSet<string>();
        readonly Dictionary<object, int> popupClicks = new Dictionary<object, int>();
        readonly HashSet<object> lookOnly = new HashSet<object>();     // popups to screenshot without pressing anything (cheats)
        int campsPlayed, homeStage, lastCampCleared;
        bool tour;
        HomeScreen lastHome;
        StreamWriter log;

        [RuntimeInitializeOnLoadMethod(RuntimeInitializeLoadType.BeforeSceneLoad)]
        static void Init()
        {
            string v = Environment.GetEnvironmentVariable("SB_AUTOPLAY");
            if (string.IsNullOrEmpty(v)) return;
            outDir = v; Enabled = true; Finished = false; Errors = 0;
            int.TryParse(Environment.GetEnvironmentVariable("SB_AUTOPLAY_CAMPS") ?? "2", out maxCamps);
            if (maxCamps < 0) maxCamps = 2;
            Save.persist = false;                 // always a fresh profile, never touches the real save
            Game.DevSpeed = 4f;
            var go = new GameObject("AutoPlay");
            DontDestroyOnLoad(go);
            go.AddComponent<AutoPlay>();
        }

        void Awake()
        {
            Directory.CreateDirectory(outDir);
            log = new StreamWriter(Path.Combine(outDir, "autoplay.log"), false) { AutoFlush = true };
            Application.logMessageReceived += OnLog;
            startT = Time.realtimeSinceStartup;
            Log("autoplay start, camps=" + maxCamps);
            var pf = PixelFont.Get("font_px");
            Log("font: tex=" + (pf.tex ? pf.tex.width + "x" + pf.tex.height : "null") + " glyphs=" + pf.glyphs.Count);
        }

        void OnDestroy() { Application.logMessageReceived -= OnLog; if (log != null) log.Dispose(); }

        void OnLog(string msg, string stack, LogType type)
        {
            if (type == LogType.Error || type == LogType.Exception || type == LogType.Assert)
            {
                Errors++;
                Log("ERROR: " + msg + "\n" + stack);
            }
        }

        public void Log(string s) { if (log != null) log.WriteLine("[" + (Time.realtimeSinceStartup - startT).ToString("0.0") + "] " + s); }

        public bool ShotOnce(string key) { if (!shotKeys.Add(key)) return false; Shot(key); return true; }

        public void Shot(string name)
        {
            var cam = Game.I.cam;
            Canvas.ForceUpdateCanvases();
            if (Game.I.clearCam && Game.I.clearCam.enabled) Game.I.clearCam.Render();
            cam.Render();
            var prev = RenderTexture.active;
            RenderTexture.active = rt;
            var tex = new Texture2D(rt.width, rt.height, TextureFormat.RGB24, false);
            tex.ReadPixels(new Rect(0, 0, rt.width, rt.height), 0, 0);
            tex.Apply();
            RenderTexture.active = prev;
            File.WriteAllBytes(Path.Combine(outDir, (shot++).ToString("000") + "_" + name + ".png"), tex.EncodeToPNG());
            Destroy(tex);
            Log("shot " + name);
        }

        void Finish(string why)
        {
            if (Finished) return;
            Log("finished: " + why + ", errors=" + Errors + ", campCleared=" + Save.D.campCleared + ", gold=" + Save.D.gold);
            Finished = true;
        }

        void Update()
        {
            if (Finished || !Game.I) return;
            if (!rt)
            {   // SB_AUTOPLAY_WIDE=1 renders a landscape frame to check the 9:16 column used on wide windows
                bool wide = Environment.GetEnvironmentVariable("SB_AUTOPLAY_WIDE") == "1";
                rt = wide ? new RenderTexture(1920, 1080, 24) : new RenderTexture(1080, 1920, 24); rt.Create();
            }
            if (Game.I.cam.targetTexture != rt) { Game.I.cam.targetTexture = rt; Game.I.RefreshViewport(); }
            float now = Time.realtimeSinceStartup;
            if (now - startT > 900f) { Finish("timeout"); return; }
            if (now - startT < 3f) return;      // let the first fade finish
            if (now < nextAct) return;
            nextAct = now + 0.12f;
            try { Step(); }
            catch (Exception e) { Errors++; Log("EXCEPTION in bot: " + e); Finish("bot exception"); }
        }

        void Step()
        {
            var g = Game.I;
            if (BattleSandbox.I) { if (BattleSandbox.I.BotStep(this)) Finish("sandbox done"); return; }
            var tut = FindFirstObjectByType<TutorialOverlay>();
            if (tut)
            {
                if (!tut.hasTarget && !tut.hintOnly)
                {
                    ShotOnce("tut_message_" + Hash(tut.text));
                    var b = tut.GetComponentInChildren<Button>();
                    if (b) { b.onClick.Invoke(); return; }
                }
                else if (tut.hasTarget && !tut.useWorld && tut.target)
                {
                    ShotOnce("tut_point_" + Hash(tut.text));
                    var b = tut.target.GetComponent<Button>();
                    if (b && b.interactable) { b.onClick.Invoke(); return; }
                }
                else if (tut.hintOnly) ShotOnce("tut_hint_" + Hash(tut.text));
            }
            if (Popup.open.Count > 0 && (!g.run || g.run.phase != RunPhase.Result))
            {
                var p = Popup.open[Popup.open.Count - 1];
                string all = "";
                foreach (var l in p.panel.GetComponentsInChildren<PixelLabel>()) all += l.text + "|";
                ShotOnce("popup_" + Hash(all) + "_" + Popup.open.Count);
                if (lookOnly.Contains(p)) { if (p.root) p.Close(); return; }
                popupClicks.TryGetValue(p, out int n);
                popupClicks[p] = n + 1;
                if (n < 2)
                    foreach (var b in p.panel.GetComponentsInChildren<Button>())
                    {
                        if (!b.interactable || !b.image || !b.image.sprite) continue;
                        string sn = b.image.sprite.texture.name;
                        if (sn == "btn_green" || sn == "btn_yellow") { b.onClick.Invoke(); return; }
                    }
                if (p.root) p.Close();
                return;
            }
            if (g.run) { homeT = -1; g.run.BotStep(this); return; }
            if (g.home) HomeStep(g.home);
        }

        static string Hash(string s) { return ((uint)(s ?? "").GetHashCode() % 100000).ToString(); }

        void HomeStep(HomeScreen home)
        {
            float now = Time.realtimeSinceStartup;
            if (home != lastHome) { lastHome = home; homeT = now; homeStage = 0; return; }
            if (now - homeT < 0.7f) return;
            homeT = now;
            string visit = tour ? "T" : campsPlayed.ToString();
            switch (homeStage)
            {
                case 0:
                    Shot("home" + visit + "_campaign");
                    Log("home visit " + visit + ": campCleared=" + Save.D.campCleared + " gold=" + Save.D.gold + " tokens=" + Save.D.tokenUp + " keys=" + Save.D.keySummon);
                    homeStage++; break;
                case 1: Progress(); home.OnTab(HomeScreen.TabHeroes); homeStage++; break;
                case 2: Shot("home" + visit + "_heroes"); home.OnTab(HomeScreen.TabSummon); homeStage++; break;
                case 3: Shot("home" + visit + "_summon"); home.OnTab(HomeScreen.TabQuests); homeStage++; break;
                case 4: Shot("home" + visit + "_quests"); home.OnTab(HomeScreen.TabCampaign); homeStage++; break;
                case 5:
                    if (campsPlayed == 1 || tour) { PatrolPopup.Show(); homeStage++; break; }
                    homeStage = 7; break;
                case 6: SettingsPopup.Show(); if (Popup.open.Count > 0) lookOnly.Add(Popup.open[Popup.open.Count - 1]); homeStage++; break;
                case 7:
                    if (campsPlayed >= maxCamps || Meta.AllCampsCleared)
                    {
                        if (!tour)
                        {   // last pass: make sure every early feature is unlocked and walk through all of them once more
                            tour = true;
                            if (Save.D.campCleared < 3) Save.D.campCleared = 3;
                            Log("tour: campCleared forced to " + Save.D.campCleared);
                            Game.I.ShowHome();
                            return;
                        }
                        Shot("home_final"); Finish("done"); return;
                    }
                    Save.D.energy = Db.EnergyMax;
                    campsPlayed++;
                    Log("start camp " + Meta.CurrentCamp);
                    home.Fight(Meta.CurrentCamp);
                    homeStage++;
                    break;
            }
        }

        /// Spend what the profile has the way a player would: claims, summons, level-ups.
        void Progress()
        {
            for (int c = 1; c <= Db.MaxCampAvailable; c++) for (int s = 1; s <= 3; s++) Meta.ClaimChest(c, s);
            if (Meta.Unlocked("quests"))
            {
                foreach (var q in Meta.DailyQuests) Meta.ClaimQuest(q, true);
                foreach (var q in Meta.Achievements) Meta.ClaimQuest(q, false);
                for (int i = 0; i < Meta.DailyChestPoints.Length; i++) Meta.ClaimDailyChest(i);
            }
            if (Meta.CanClaimLogin()) Meta.ClaimLogin();
            if (Meta.Unlocked("summon")) { int guard = 0; while (Meta.CanSummon(1) && guard++ < 20) Meta.Summon(1); }
            if (Meta.Unlocked("heroes"))
            {
                bool any = true; int guard = 0;
                while (any && guard++ < 200)
                {
                    any = false;
                    HeroSave low = null;
                    foreach (var id in Save.D.deck) { var h = Save.GetHero(id); if (h != null && Meta.LevelUpBlock(h) == null && (low == null || h.level < low.level)) low = h; }
                    if (low != null && Meta.LevelUp(low)) any = true;
                }
            }
            string lv = "";
            foreach (var id in Save.D.deck) { var h = Save.GetHero(id); lv += id + ":L" + h.level + "*" + h.star + " "; }
            Log("after progress: " + lv + " heroes=" + Save.D.heroes.Count + " gold=" + Save.D.gold);
        }
    }
}
