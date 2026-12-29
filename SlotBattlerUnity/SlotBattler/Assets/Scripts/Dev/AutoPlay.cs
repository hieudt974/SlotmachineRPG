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
        bool tour, touring;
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
            // SB_AUTOPLAY_FROM = 2..: skip the tutorial and start at that camp
            if (int.TryParse(Environment.GetEnvironmentVariable("SB_AUTOPLAY_FROM"), out int from) && from > 1)
                Save.devProfile = d =>
                {
                    d.campCleared = from - 1;
                    d.flags.Add("ftue_done");
                    foreach (var h in d.heroes) h.level = from;
                    // show the later heroes: the newest ones that already joined take the places at the end of the team
                    var later = new List<string>();
                    foreach (var h in Db.Heroes) if (h.unlock > 0 && h.unlock < from) later.Add(h.id);
                    foreach (var id in later) d.heroes.Add(new HeroSave { id = id, level = from });
                    for (int i = 0; i < 3 && i < later.Count; i++) d.deck[4 - i] = later[later.Count - 1 - i];
                };
            if (MetaTour.On) { Save.devProfile = MetaTour.Profile; Game.DevSpeed = 1f; }
            // SB_AUTOPLAY_INSETS=110,60: a phone with a camera hole of 110 and a gesture bar of 60 canvas units
            var ins = (Environment.GetEnvironmentVariable("SB_AUTOPLAY_INSETS") ?? "").Split(',');
            if (ins.Length == 2 && float.TryParse(ins[0], out float it) && float.TryParse(ins[1], out float ib)) Game.TestInsets = new Vector2(it, ib);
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

        /// Go on with a phone of another height (1080 wide).
        public void Resize(int tall)
        {
            var old = rt;
            rt = new RenderTexture(1080, tall, 24); rt.Create();
            Game.I.cam.targetTexture = rt; Game.I.RefreshViewport();
            if (old) { old.Release(); Destroy(old); }
        }
        public int Tall => rt.height;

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
                int tall = int.TryParse(Environment.GetEnvironmentVariable("SB_AUTOPLAY_TALL"), out int th) ? Mathf.Clamp(th, 1000, 3000) : 1920;   // height of a taller phone
                rt = wide ? new RenderTexture(1920, 1080, 24) : new RenderTexture(1080, tall, 24); rt.Create();
            }
            if (Game.I.cam.targetTexture != rt) { Game.I.cam.targetTexture = rt; Game.I.RefreshViewport(); }
            if (Game.I.loading) { LoadingShots(Game.I.loading); nextAct = Time.realtimeSinceStartup + 0.6f; return; }      // then let the fade finish
            float now = Time.realtimeSinceStartup;
            if (now - startT > 900f) { Finish("timeout"); return; }
            if (now - startT < 3f) return;      // let the first fade finish
            if (MetaTour.On) { if (!touring) { touring = true; StartCoroutine(MetaTour.Run(this, Finish)); } return; }
            string preview = Environment.GetEnvironmentVariable("SB_AUTOPLAY_PREVIEW");
            if (!string.IsNullOrEmpty(preview) && BattleSandbox.I)
            {
                if (!touring) { touring = true; Time.timeScale = 1f; StartCoroutine(BattleSandbox.I.OpenPreview().Tour(this, preview, Finish)); }
                return;
            }
            if (SlotLab.I && !touring) { touring = true; StartCoroutine(SlotLab.Check(this, Finish)); }
            if (CutInLab.I && !touring) { touring = true; StartCoroutine(CutInLab.Check(this, Finish)); }
            if (touring) return;
            if (now < nextAct) return;
            nextAct = now + 0.12f;
            try { Step(); }
            catch (Exception e) { Errors++; Log("EXCEPTION in bot: " + e); Finish("bot exception"); }
        }

        float loadT = -1f; bool loadDone; int loadFrames;
        float loadShots;
        /// The loading screen: half way on every phone height, then full, and how long it took.
        void LoadingShots(LoadingScreen l)
        {
            if (++loadFrames == 3) loadT = Time.realtimeSinceStartup;
            if (l.Progress >= 0.5f && shotKeys.Add("loading"))
            {
                int was = Tall; float t0 = Time.realtimeSinceStartup;
                foreach (int tall in new[] { 1920, 2160, 2400, 2640 }) { Resize(tall); l.Layout(); Shot("loading_" + tall); }
                Resize(was); l.Layout(); loadShots = Time.realtimeSinceStartup - t0;
            }
            if (l.Progress >= 1f && !loadDone) { loadDone = true; Shot("loading_full"); Log("loading took " + (Time.realtimeSinceStartup - loadT).ToString("0.00") + " s, screenshots " + loadShots.ToString("0.00") + " s of it"); }
        }

        void Step()
        {
            var g = Game.I;
            if (clearStage > 0) { ClearDataStep(g); return; }
            if (BattleSandbox.I) { if (BattleSandbox.I.BotStep(this)) Finish("sandbox done"); return; }
            if (SlotSandbox.I) { if (SlotSandbox.I.BotStep(this)) Finish("slot test done"); return; }
            if (g.run && g.run.BotHolds) return;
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
                if (p != seenPopup) { seenPopup = p; seenT = Time.realtimeSinceStartup; }
                if (Time.realtimeSinceStartup - seenT < 0.7f) return;      // let it open before the screenshot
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
                        if (sn == "btn_green" || sn == "btn_yellow" || ((sn.StartsWith("card_") || sn == "skill_row") && g.run)) { b.onClick.Invoke(); return; }
                    }
                if (p.root) p.Close();
                return;
            }
            if (CutIn.On) { ShotOnce("cutin"); return; }                  // it ends by itself, then the popup asks
            if (g.run) { homeT = -1; g.run.BotStep(this); return; }
            if (g.home) HomeStep(g.home);
        }

        Popup seenPopup; float seenT;
        /// SB_AUTOPLAY_QUICK=1: jump to the elite and boss waves with evolved heroes (looks, not balance).
        public static bool Quick => Environment.GetEnvironmentVariable("SB_AUTOPLAY_QUICK") == "1";
        int lastCamp, clearStage;
        float clearT;

        /// Last check: CLEAR DATA from the settings, then from the pause menu of a run.
        void ClearDataStep(Game g)
        {
            float now = Time.realtimeSinceStartup;
            if (now < clearT) return;
            clearT = now + 1.2f;
            string where = clearStage <= 4 ? "settings" : "pause";
            Button b = null;
            if (Popup.open.Count > 0)
                foreach (var x in Popup.open[Popup.open.Count - 1].panel.GetComponentsInChildren<Button>())
                    if (x.image && x.image.sprite && x.LabelOf() && x.image.sprite.texture.name == "btn_red" && (x.LabelOf().text == "CLEAR DATA" || x.LabelOf().text == "SURE? TAP AGAIN")) b = x;
            switch (clearStage)
            {
                case 1: SettingsPopup.Show(); break;
                case 5:
                    bool x2 = g.run.BotSpeedCheck();
                    Log("x2 speed in camp 1: " + (x2 ? "ok" : "FAILED")); if (!x2) Errors++;
                    g.run.OpenPause(); break;
                case 2: case 6: Shot("clear_" + where); b.onClick.Invoke(); break;
                case 3: case 7: Shot("clear_" + where + "_armed"); Save.D.gold = 12345; b.onClick.Invoke(); break;
                case 4: case 8:
                    Shot("clear_" + where + "_after");
                    bool ok = g.run && g.run.run.tutorial && g.run.run.wave == 1 && !g.home && Popup.open.Count == 0 && Time.timeScale == 1f
                        && Save.D.gold == 300 && Save.D.campCleared == 0 && Save.D.flags.Count == 0 && Save.D.heroes.TrueForAll(h => h.level == 1 && h.star == 0 && h.souls == 0);
                    ok &= Meta.Unlocked("speed2") && !Meta.Unlocked("heroes");
                    Log("clear data from " + where + ": " + (ok ? "ok" : "FAILED gold=" + Save.D.gold + " camp=" + Save.D.campCleared + " flags=" + string.Join(",", Save.D.flags) + " time=" + Time.timeScale));
                    if (!ok) Errors++;
                    break;
                // Unlock all features on a fresh profile
                case 9: Save.SetFlag("ftue_done"); g.ShowHome(); break;
                case 10: SettingsPopup.Show(); break;
                case 11:
                    foreach (var x in Popup.open[Popup.open.Count - 1].panel.GetComponentsInChildren<Button>())
                        if (x.LabelOf() && x.LabelOf().text == "Unlock all features") { x.onClick.Invoke(); break; }
                    break;
                case 12:
                    bool all = Save.D.campCleared == 0 && !Tutorial.Active;
                    foreach (var f in Meta.Features) all &= Meta.Unlocked(f);
                    Log("unlock all features: " + (all ? "ok" : "FAILED")); if (!all) Errors++;
                    Shot("unlock_campaign"); Popup.CloseAll(); g.home.OnTab(HomeScreen.TabQuests); break;
                case 13: Shot("unlock_quests"); Save.D.energy = Db.EnergyMax; g.home.Fight(1); break;
                case 14: if (g.run && g.run.BotCheatCheck(this)) Finish("done"); return;
            }
            clearStage++;
        }

        int tourPopup; bool tourDone;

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
                case 3: Shot("home" + visit + "_summon"); home.OnTab(HomeScreen.TabShop); Shot("home" + visit + "_shop"); home.OnTab(HomeScreen.TabQuests); homeStage++; break;
                case 4: Shot("home" + visit + "_quests"); home.OnTab(HomeScreen.TabCampaign); homeStage++; break;
                case 5:
                    if (campsPlayed == 1 || tour) { PatrolPopup.Show(); homeStage++; break; }
                    homeStage = 7; break;
                case 8:   // tour: the sheet of every hero and a summon
                    if (!tour) break;      // the fight is starting
                    if (tourPopup < Db.Heroes.Count) { HeroDetailPopup.Show(home, Db.Heroes[tourPopup].id); if (Popup.open.Count > 0) lookOnly.Add(Popup.open[Popup.open.Count - 1]); tourPopup++; break; }
                    if (tourPopup == Db.Heroes.Count) { tourPopup++; TeamPage.Open(home, null); Shot("home" + visit + "_change_team"); home.OnTab(HomeScreen.TabCampaign); break; }
                    if (tourPopup <= Db.Heroes.Count + 7) { CampInfoPopup.Show(Db.Camp(tourPopup - Db.Heroes.Count)); lookOnly.Add(Popup.open[Popup.open.Count - 1]); tourPopup++; break; }
                    homeStage = 7; tourDone = true; break;
                case 6: SettingsPopup.Show(); if (Popup.open.Count > 0) lookOnly.Add(Popup.open[Popup.open.Count - 1]); homeStage++; break;
                case 7:
                    if (tour && !tourDone) { homeStage = 8; break; }
                    if (campsPlayed >= maxCamps || Meta.AllCampsCleared)
                    {
                        if (!tour)
                        {   // last pass: make sure every early feature is unlocked and walk through all of them once more
                            tour = true;
                            if (Save.D.campCleared < 3) Save.D.campCleared = 3;
                            Save.SyncHeroes();
                            Log("tour: campCleared forced to " + Save.D.campCleared);
                            Game.I.ShowHome();
                            return;
                        }
                        Shot("home_final"); Save.devProfile = null; clearStage = 1; return;
                    }
                    Save.D.energy = Db.EnergyMax;
                    if (lastCamp > 0 && Save.D.campCleared < lastCamp)
                    {   // every camp gets a look, won or lost: move on with the rank a player would have by then
                        Save.D.campCleared = lastCamp; Log("camp progress forced to " + lastCamp);
                        foreach (var h in Save.D.heroes) h.level = Mathf.Max(h.level, lastCamp + 1);
                    }
                    lastCamp = Meta.CurrentCamp;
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
