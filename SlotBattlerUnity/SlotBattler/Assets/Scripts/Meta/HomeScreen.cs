using System;
using System.Collections.Generic;
using UnityEngine;
using UnityEngine.UI;

namespace SB
{
    /// Out-of-battle hub: currency bar, 4 tabs (Summon / Heroes / Campaign / Quests) and the onboarding queue
    /// (feature unlock popups -> guided steps -> daily login).
    /// The frame (bars, tabs) is built once; the page between the bars is rebuilt on every refresh.
    public class HomeScreen : MonoBehaviour
    {
        public const int TabSummon = 0, TabHeroes = 1, TabCampaign = 2, TabQuests = 3;
        const float TopH = 150f, BottomH = 200f;

        class Tab
        {
            public string feature, icon, title;
            public RectTransform rt;
            public Image bg;
            public GameObject dot;
        }

        // ---- state shared with the page builders ----
        [NonSerialized] public int tab = TabCampaign;
        [NonSerialized] public int questTab;              // 0 daily, 1 achievements
        [NonSerialized] public int viewCamp;              // camp shown on the campaign page
        [NonSerialized] public string tutStep;            // null | lv_tab | lv_card | lv_btn | sm_tab | sm_btn
        [NonSerialized] public ScrollRect pageScroll;     // set by a page that scrolls (position survives rebuilds)
        [NonSerialized] public RectTransform tutHeroCard; // set by HeroesPage: first deck hero that can level up
        [NonSerialized] public RectTransform tutSummonBtn;// set by SummonPage: the x1 button
        [NonSerialized] public GameObject patrolDot, loginDot;
        [NonSerialized] public bool pageFresh;            // the page is being opened, not just rebuilt

        public const float TabBarH = BottomH;
        /// Canvas units from the top of the screen to the page, and the parts a notch or gesture bar takes.
        public float PageTop => TopH + topInset;
        public float SafeTop => topInset;
        public float SafeBottom => bottomInset;

        RectTransform self, pageRoot, topBar, tabBar, energyIcon, goldIcon, diamondIcon;
        readonly FieldSkin.Frame fieldFrame = new FieldSkin.Frame();
        PixelLabel energyLabel, energyTimer, goldLabel, diamondLabel;
        Tab[] tabs;
        float topInset, bottomInset, secTimer;
        Vector2 builtSize;
        int builtTab = -1, builtSub = -1;
        bool starting, guidePending, guideRan, guidesOff, loginChecked;

        // =================================================================================
        //  lifecycle
        // =================================================================================
        void Awake()
        {
            self = (RectTransform)transform;
            Meta.TickEnergy();
            Meta.CheckDailyReset();
            viewCamp = Meta.CurrentCamp;

            var sa = Screen.safeArea;
            float k = Game.CanvasW / Mathf.Max(1f, Screen.width);
            topInset = Mathf.Clamp((Screen.height - sa.yMax) * k, 0f, 200f);
            bottomInset = Mathf.Clamp(sa.yMin * k, 0f, 200f);

            TeamPage.IsOpen = false;
            BuildFrame();
            Refresh();
        }

        void Start() { RunOnboarding(); }

        void OnEnable() { Meta.Changed += OnMetaChanged; }
        void OnDisable() { Meta.Changed -= OnMetaChanged; tutStep = null; }

        void OnMetaChanged() { if (this && pageRoot) Refresh(); }

        internal readonly RawImage[] partyImages = new RawImage[5];
        int idleFrame = -1;

        void Update()
        {
            if (!pageRoot) return;
            LiftBars();
            int frame = (int)(Time.unscaledTime * 7f) % 6;
            if (tab == TabCampaign && frame != idleFrame)
            {
                idleFrame = frame;
                for (int i = 0; i < partyImages.Length; i++)
                    if (partyImages[i]) partyImages[i].uvRect = new Rect(((frame + 5 * i) % 6) / 6f, 0, 1f / 6, 1);
            }
            secTimer += Time.unscaledDeltaTime;
            if (secTimer >= 1f)
            {
                secTimer = 0f;
                Meta.TickEnergy();
                UpdateTopBar();
                UpdateDots();
            }
            // the canvas can change size (first frame, rotation, editor resize): lay the page out again
            var sz = pageRoot.rect.size;
            if (Mathf.Abs(sz.x - builtSize.x) > 1f || Mathf.Abs(sz.y - builtSize.y) > 1f) BuildPage();

            if (guidePending && string.IsNullOrEmpty(tutStep) && Popup.open.Count == 0)
            {
                guidePending = false;
                StartGuides();
            }
        }

        // =================================================================================
        //  frame: background, top bar, tab bar
        // =================================================================================
        void BuildFrame()
        {
            var bgSprite = Art.Bg("bg_home");
            var bg = UI.Img(self, bgSprite, false, "bg");
            bg.Fill();
            fieldFrame.Track(bg, Art.Bg("Field/bg_home"));
            var fit = bg.gameObject.AddComponent<AspectRatioFitter>();
            fit.aspectMode = AspectRatioFitter.AspectMode.EnvelopeParent;
            fit.aspectRatio = bgSprite.rect.width / Mathf.Max(1f, bgSprite.rect.height);

            pageRoot = UI.Rect(self, "page");
            pageRoot.Fill(0, BottomH + bottomInset, 0, TopH + topInset);

            // ---- top bar (contents sit at the bottom of the bar so a notch never covers them) ----
            var top = UI.Panel(self, "panel_dark", true, "topbar");
            top.TopBar(0, TopH + topInset);
            topBar = top.RT();
            var tt = top.transform;
            var eChip = UI.Panel(tt, "panel_inset", false, "energy").BL(16, 22, 330, 106);
            energyIcon = Centred(UI.Icon(eChip.transform, "energy", 80), 48f, 80f);
            energyLabel = UI.Label(eChip.transform, "", 3, Color.white, TextAnchor.MiddleLeft, true, true);
            energyLabel.LC(94, 20, 230, 44);
            energyTimer = UI.Label(eChip.transform, "", 2, Pal.Light, TextAnchor.MiddleLeft, false, true);
            energyTimer.LC(94, -24, 230, 32);
            goldLabel = Currency(tt, "gold", 356f, out goldIcon);
            diamondLabel = Currency(tt, "diamond", 646f, out diamondIcon);
            var gear = UI.Btn(tt, "btn_grey", null, SettingsPopup.Show);
            gear.BR(16, 22, 106, 106);
            UI.Icon(gear.transform, "gear", 64).C(0, 4, 64, 64);

            fieldFrame.TrackHeader(tt);

            // ---- bottom tab bar ----
            var bot = UI.Panel(self, "panel_dark", true, "tabbar");
            bot.BottomBar(0, BottomH + bottomInset);
            tabBar = bot.RT();
            fieldFrame.Track(bot, FieldSkin.Panel("panel_dark"));
            string[] feats = { "summon", "heroes", null, "quests" };
            string[] icons = { "bag", "helmet", "swords", "scroll" };
            string[] titles = { "Summon", "Heroes", "Campaign", "Quests" };
            tabs = new Tab[4];
            for (int i = 0; i < 4; i++)
            {
                int idx = i;
                var b = UI.Btn(bot.transform, "tab_off", null, () => OnTab(idx));
                b.TL(3f + i * 270f, 8, 264, 184);
                tabs[i] = new Tab { feature = feats[i], icon = icons[i], title = titles[i], rt = b.RT(), bg = b.GetComponent<Image>() };
            }
        }

        /// Icon on the left of a chip, pivot in its middle so it can pulse in place.
        static RectTransform Centred(Image icon, float x, float size)
        {
            var rt = icon.LC(x, 0, size, size).RT();
            rt.pivot = new Vector2(0.5f, 0.5f);
            return rt;
        }

        static PixelLabel Currency(Transform bar, string icon, float x, out RectTransform iconRt)
        {
            var chip = UI.Panel(bar, "panel_inset", false, icon).BL(x, 22, 280, 106);
            iconRt = Centred(UI.Icon(chip.transform, icon, 64), 44f, 64f);
            var l = UI.Label(chip.transform, "", 3, Color.white, TextAnchor.MiddleLeft, true, true);
            l.LC(88, 0, 184, 60);
            return l;
        }

        void UpdateTopBar()
        {
            var d = Save.D;
            if (energyLabel) energyLabel.text = Math.Max(0, d.energy - heldEnergy) + "/" + Db.EnergyMax;
            if (energyTimer) energyTimer.text = d.energy >= Db.EnergyMax ? "Full" : "+1 in " + MetaUi.Clock(Meta.EnergyCountdown());
            if (goldLabel) goldLabel.text = UI.Num(Math.Max(0, d.gold - heldGold));
            if (diamondLabel) diamondLabel.text = UI.Num(Math.Max(0, d.diamond - heldDiamond));
        }

        // ---- claimed rewards on their way to the bars (RewardFly) ----
        public const int LiftOrder = 20001;               // just above the main canvas (Game.SetupCanvas)
        internal readonly List<RewardFly> flights = new List<RewardFly>();
        long heldGold, heldDiamond, heldEnergy;           // granted, but not shown in the top bar yet

        internal string GoldShown => goldLabel.text;
        internal string DiamondShown => diamondLabel.text;

        internal void Hold(string type, int amount)
        {
            switch (type)
            {
                case "gold": heldGold += amount; break;
                case "diamond": heldDiamond += amount; break;
                case "energy": heldEnergy += amount; break;
                default: return;
            }
            UpdateTopBar();
        }

        /// The widget a reward flies to. inTopBar: an icon of the top bar, otherwise a tab.
        internal RectTransform RewardTarget(string type, out bool inTopBar)
        {
            inTopBar = true;
            switch (type)
            {
                case "gold": return goldIcon;
                case "diamond": return diamondIcon;
                case "energy": return energyIcon;
            }
            inTopBar = false;
            return tabs[type == "key_summon" ? TabSummon : TabHeroes].rt;
        }

        /// A bar that rewards fly to is drawn above an open popup, which would dim it.
        void LiftBars()
        {
            bool top = false, bottom = false;
            if (Popup.open.Count > 0)
                foreach (var f in flights) if (f.Launched) { top |= f.HitsTop; bottom |= f.HitsTabs; }
            Lift(topBar, top); Lift(tabBar, bottom);
        }

        static void Lift(RectTransform bar, bool on)
        {
            var cv = bar.GetComponent<Canvas>();
            if (on == (bool)cv) return;
            if (!on) { DestroyImmediate(cv); return; }
            cv = bar.gameObject.AddComponent<Canvas>();
            cv.overrideSorting = true; cv.sortingOrder = LiftOrder;
        }

        bool TabLocked(int i) => tabs[i].feature != null && !Meta.Unlocked(tabs[i].feature);

        bool TabHasDot(int i)
        {
            switch (i)
            {
                case TabSummon: return Meta.Unlocked("summon") && Save.D.keySummon > 0;
                case TabHeroes: return Meta.AnyHeroUpgradable();
                case TabQuests: return Meta.QuestsHaveClaim();
                default: return Meta.AnyChestClaimable() || Meta.PatrolWorthClaiming() || Meta.CanClaimLogin();
            }
        }

        /// The tab buttons themselves are never destroyed (the tutorial points at them); only their contents.
        void UpdateTabs()
        {
            bool field = FieldSkin.CampTab(tab);
            fieldFrame.Show(field);
            for (int i = 0; i < tabs.Length; i++)
            {
                var t = tabs[i];
                if (!t.rt) continue;
                bool on = i == tab;
                string plate = on ? "tab_on" : "tab_off";
                if (t.bg) t.bg.sprite = field ? FieldSkin.Panel(plate) : Art.UI(plate);
                MetaUi.Clear(t.rt);
                t.dot = null;
                if (TabLocked(i))
                {
                    UI.Icon(t.rt, "lock", 64).TC(0, 14, 64, 64);
                    UI.Label(t.rt, t.title, 2, Pal.Grey, TextAnchor.MiddleCenter, true, true).TC(0, 86, 256, 34);
                    UI.Label(t.rt, "After Camp " + Meta.UnlockCamp(t.feature), 2, Pal.Light, TextAnchor.MiddleCenter, false, true).TC(0, 124, 256, 34);
                }
                else
                {
                    float isz = on ? 96f : 80f;
                    UI.Icon(t.rt, field ? "Field/" + t.icon : t.icon, isz).TC(0, on ? 8 : 18, isz, isz);
                    UI.Label(t.rt, t.title, 3, on ? Pal.Yellow : Pal.Cream, TextAnchor.MiddleCenter, true, true).TC(0, 114, 262, 50);
                    t.dot = MetaUi.Dot(t.rt);
                    t.dot.SetActive(TabHasDot(i));
                }
            }
        }

        void UpdateDots()
        {
            for (int i = 0; i < tabs.Length; i++)
                if (tabs[i].dot) tabs[i].dot.SetActive(TabHasDot(i));
            if (patrolDot) patrolDot.SetActive(Meta.PatrolWorthClaiming());
            if (loginDot) loginDot.SetActive(Meta.CanClaimLogin());
        }

        // =================================================================================
        //  pages
        // =================================================================================
        public void Refresh()
        {
            if (!this || !pageRoot) return;
            UpdateTopBar();
            UpdateTabs();
            BuildPage();
        }

        int SubKey() => tab == TabQuests ? questTab : tab == TabCampaign ? viewCamp : tab == TabHeroes && TeamPage.IsOpen ? 1 : 0;

        void BuildPage()
        {
            float keep = 0f;
            if (pageScroll && pageScroll.content && builtTab == tab && builtSub == SubKey())
                keep = pageScroll.content.anchoredPosition.y;
            pageScroll = null; tutHeroCard = null; tutSummonBtn = null; patrolDot = null; loginDot = null;

            pageFresh = builtTab != tab;
            Array.Clear(partyImages, 0, partyImages.Length);
            idleFrame = -1;
            MetaUi.Clear(pageRoot);
            var sz = pageRoot.rect.size;
            var page = UI.Rect(pageRoot, "content").Fill();
            if (FieldSkin.CampTab(tab)) page.gameObject.AddComponent<FieldSkin>();
            switch (tab)
            {
                case TabSummon: SummonPage.Build(this, page, sz.x, sz.y); break;
                case TabHeroes: HeroesPage.Build(this, page, sz.x, sz.y); break;
                case TabQuests: QuestsPage.Build(this, page, sz.x, sz.y); break;
                default: CampaignPage.Build(this, page, sz.x, sz.y); break;
            }
            builtTab = tab; builtSub = SubKey(); builtSize = sz;
            if (pageScroll && pageScroll.content && keep > 0f)
            {
                var c = pageScroll.content;
                c.anchoredPosition = new Vector2(c.anchoredPosition.x, keep);
            }
            ApplyTutorial();
        }

        public Button TabButton(int i) => tabs[i].rt.GetComponent<Button>();

        public void OnTab(int i)
        {
            if (TabLocked(i))
            {
                UI.Toast("Unlocks after Camp " + Meta.UnlockCamp(tabs[i].feature));
                return;
            }
            if (tab == i)
            {   // a second tap on Heroes leaves Change Team
                if (i == TabHeroes && TeamPage.IsOpen) TeamPage.Close(this);
                return;
            }
            if (tab == TabHeroes) TeamPage.IsOpen = false;
            tab = i;
            if (tutStep == "lv_tab" && i == TabHeroes) tutStep = "lv_card";
            if (tutStep == "sm_tab" && i == TabSummon) tutStep = "sm_btn";
            Refresh();
        }

        public void SetQuestTab(int i)
        {
            if (questTab == i) return;
            questTab = i;
            Refresh();
        }

        public void SetViewCamp(int camp)
        {
            viewCamp = Mathf.Clamp(camp, 1, Meta.CurrentCamp);
            Refresh();
        }

        /// Spend energy and start the run (guarded against double taps during the fade).
        public void Fight(int camp)
        {
            if (starting) return;
            if (!Meta.SpendEnergy(Db.EnergyPerRun)) { UI.Toast("Not enough energy"); return; }
            starting = true;
            Game.I.StartRun(camp);
        }

        // =================================================================================
        //  onboarding: unlock popups -> guided steps -> daily login
        // =================================================================================
        void RunOnboarding()
        {
            ShowNewHeroes(Meta.PendingHeroes(), 0);
        }

        void ShowNewHeroes(List<HeroDef> list, int i)
        {
            if (!this) return;
            if (i >= list.Count) { ShowUnlock(Meta.PendingUnlocks(), 0); return; }
            Save.SetFlag("hero_" + list[i].id);
            NewHeroPopup.Show(list[i], () => ShowNewHeroes(list, i + 1));
        }

        void ShowUnlock(List<string> list, int i)
        {
            if (!this) return;
            if (list == null || i >= list.Count) { StartGuides(); return; }
            string f = list[i];
            Save.SetFlag("unlock_" + f);              // flag first, so the gift below can never be granted twice
            List<Reward> gift = null;
            if (f == "summon")
            {
                gift = new List<Reward> { new Reward("key_summon", 2) };
                Meta.Grant(gift);
            }
            FeaturePopup.Show(f, gift, () => ShowUnlock(list, i + 1));
        }

        static bool AnyDeckLevelUp()
        {
            foreach (var id in Save.D.deck)
            {
                var h = Save.GetHero(id);
                if (h != null && Meta.LevelUpBlock(h) == null) return true;
            }
            return false;
        }

        /// Starts the next guided step that is still pending, or opens the daily login when there is none.
        void StartGuides()
        {
            if (!this) return;
            tutStep = null;
            if (!guidesOff)
            {
                // a guide only starts when its action is actually possible, so the forced step can never dead-end
                if (!Save.HasFlag("tut_levelup") && Meta.Unlocked("heroes") && AnyDeckLevelUp())
                {
                    guideRan = true;
                    tutStep = "lv_tab";
                    ApplyTutorial();
                    return;
                }
                if (!Save.HasFlag("tut_summon") && Meta.Unlocked("summon") && Meta.CanSummon(1))
                {
                    guideRan = true;
                    tutStep = "sm_tab";
                    ApplyTutorial();
                    return;
                }
            }
            if (!loginChecked)
            {
                loginChecked = true;
                if (!guideRan && Meta.CanClaimLogin()) DailyLoginPopup.Show();
            }
        }

        /// (Re)points the tutorial hand at the target of the current step. Called after every page rebuild
        /// because the old target was destroyed with the page.
        void ApplyTutorial()
        {
            if (string.IsNullOrEmpty(tutStep)) return;
            switch (tutStep)
            {
                case "lv_tab":
                    if (tab == TabHeroes) { tutStep = "lv_card"; ApplyTutorial(); return; }
                    Tutorial.Point(tabs[TabHeroes].rt, "Open Heroes to upgrade your team!");
                    break;
                case "lv_card":
                    if (tab != TabHeroes) { tutStep = "lv_tab"; ApplyTutorial(); return; }
                    if (tutHeroCard) Tutorial.Point(tutHeroCard, "Pick a hero in your team.");
                    else AbortGuide();
                    break;
                case "sm_tab":
                    if (tab == TabSummon) { tutStep = "sm_btn"; ApplyTutorial(); return; }
                    Tutorial.Point(tabs[TabSummon].rt, "Open Summon to get new heroes!");
                    break;
                case "sm_btn":
                    if (tab != TabSummon) { tutStep = "sm_tab"; ApplyTutorial(); return; }
                    if (tutSummonBtn && Meta.CanSummon(1)) Tutorial.Point(tutSummonBtn, "Use a Key to summon a hero!");
                    else AbortGuide();
                    break;
                // lv_btn: the hero detail popup points at its own level-up button
            }
        }

        /// Gives up on the guided steps for this visit (the target went away or the action became impossible).
        public void AbortGuide()
        {
            tutStep = null;
            guidesOff = true;
            Tutorial.Clear();
        }

        /// Called by the hero detail popup just before a successful level up.
        public void OnHeroLeveled()
        {
            Save.SetFlag("tut_levelup");
            if (!string.IsNullOrEmpty(tutStep) && tutStep.StartsWith("lv_"))
            {
                tutStep = null;
                Tutorial.Clear();
                guidePending = true;   // continue with the next guide once the popups are closed
            }
        }

        /// Called by the summon page just before a successful summon.
        public void OnSummoned()
        {
            Save.SetFlag("tut_summon");
            if (!string.IsNullOrEmpty(tutStep) && tutStep.StartsWith("sm_"))
            {
                tutStep = null;
                Tutorial.Clear();
                guidePending = true;
            }
        }
    }

    // =====================================================================================
    //  Campaign page
    // =====================================================================================
    public static class CampaignPage
    {
        public static void Build(HomeScreen home, RectTransform page, float w, float h)
        {
            if (w < 1 || h < 1) return;
            int cur = Meta.CurrentCamp;
            int camp = home.viewCamp = Mathf.Clamp(home.viewCamp, 1, cur);
            var def = Db.Camp(camp);
            bool allDone = Meta.AllCampsCleared, playable = camp == cur;
            int best = Mathf.Min(Meta.BestWave(camp), def.waves);
            // The 270 x 480 composition includes the space behind both persistent bars.
            var bg = UI.Rect(page, "landscape").Fill().gameObject.AddComponent<RawImage>();
            bg.raycastTarget = false;
            bg.texture = Art.Tex("Home/" + def.theme);
            // Cover the page with the original landscape crop, trimming equally on both sides.
            const float designW = 1080f, designH = 1570f;
            float aspect = (w / h) / (designW / designH);
            float u = Mathf.Min(1f, aspect);
            float v = Mathf.Min(1f, 1f / aspect) * 392.5f / 480f;
            bg.uvRect = new Rect((1f - u) / 2f, 246.25f / 480f - v / 2f, u, v);

            float scale = Mathf.Min(w / designW, h / designH);
            float height = h / scale;
            var box = UI.Rect(page, "campaign").C(0, 0, w / scale, height);
            box.localScale = new Vector3(scale, scale, 1);
            var band = UI.Panel(box, "panel_wood", false, "camp").TC(0, 4, 330, 82);
            UI.Label(band.transform, "CAMP " + camp, 3, Pal.Cream, TextAnchor.MiddleCenter, true, true).Fill();
            if (camp <= Save.D.campCleared) UI.Icon(band.transform, "check", 52).TR(14, 12, 52, 52);
            UI.Label(box, def.name, 5, Color.white, TextAnchor.MiddleCenter, true, true).TC(0, 85, 800, 78);
            var fill = UI.Bar(box, new Color32(30, 190, 182, 255), out var bar);
            bar.TC(0, 172, 490, 62);
            MetaUi.SetBar(fill, best / (float)Mathf.Max(1, def.waves));
            UI.Label(box, "Wave " + best + "/" + def.waves, 3, Color.white, TextAnchor.MiddleCenter, true, true).TC(0, 172, 490, 62);

            if (Meta.Unlocked("login"))
            {
                var login = SideButton(box, "calendar", 78, "Check-in", () => DailyLoginPopup.Show());
                login.TL(16, 150, 142, 148);
                home.loginDot = MetaUi.Dot(login.transform);
                home.loginDot.SetActive(Meta.CanClaimLogin());
            }
            SideButton(box, "skull_boss", 78, "Enemies", () => CampInfoPopup.Show(def)).TR(16, 150, 142, 148);
            // Keep the formation centered on the same patch of ground as the landscape scales.
            Party(home, box, Mathf.Round((height - designH) * 1103f / designH));
            var rewards = SideButton(box, "chest_closed", 80, "Rewards", Rewards);
            rewards.BC(-144, 176, 256, 134);
            if (Meta.AnyChestClaimable()) MetaUi.Dot(rewards.transform);
            var patrol = SideButton(box, "patrol", 76, "Patrol", PatrolPopup.Show);
            patrol.BC(144, 176, 256, 134);
            home.patrolDot = MetaUi.Dot(patrol.transform);
            home.patrolDot.SetActive(Meta.PatrolWorthClaiming());

            // ---- browse arrows ----
            if (camp > 1)
            {
                var l = ArrowBtn(box, true, () => home.SetViewCamp(camp - 1));
                l.TL(16, 330, 96, 120);
            }
            if (camp < cur)
            {
                var r = ArrowBtn(box, false, () => home.SetViewCamp(camp + 1));
                r.TR(16, 330, 96, 120);
            }

            // ---- fight ----
            if (playable)
            {
                var b = UI.Btn(box, "btn_yellow", null, () => home.Fight(camp));
                b.BC(0, 8, 640, 158);
                UI.Label(b.transform, allDone ? "REPLAY" : "BATTLE", 5, Color.white, TextAnchor.MiddleCenter, true, true).TC(0, 9, 620, 76);
                var chip = MetaUi.Chip(b.transform, "energy", "-" + Db.EnergyPerRun,
                    Save.D.energy >= Db.EnergyPerRun ? Color.white : Pal.Red, 3, 48f);
                MetaUi.Row(new List<RectTransform> { chip }, 0f, 0.5f, 0f, 0f, 46f);
            }
            else
            {

                UI.Btn(box, "btn_blue", "Back to Camp " + cur, () => home.SetViewCamp(cur), 4).BC(0, 24, 520, 120);
            }
        }

        static readonly Vector2[] feet = {
            new Vector2(0, 1000), new Vector2(-280, 1042), new Vector2(280, 1042),
            new Vector2(-136, 1206), new Vector2(136, 1206)
        };

        static void Party(HomeScreen home, RectTransform box, float offsetY)
        {
            var deck = Save.D.deck;
            int count = Mathf.Min(deck.Count, feet.Length);
            int team = Meta.TeamCp(), target = Db.Camp(home.viewCamp).recCp;
            var edit = UI.Btn(box, "panel_dark", null, () => home.OnTab(HomeScreen.TabHeroes));
            edit.TL(16, 12, 304, 68);
            UI.Icon(edit.transform, "swords", 48).LC(16, 0, 48, 48);
            UI.Label(edit.transform, "Power " + team, 3, team >= target ? Pal.Cream : Pal.Yellow,
                TextAnchor.MiddleCenter, true, true).Fill(60, 0, 8, 0);
            var rec = UI.Panel(box, "panel_dark", false, "recommended").TR(16, 12, 304, 68);
            UI.Label(rec.transform, "Rec. " + target, 3, Pal.Cream, TextAnchor.MiddleCenter, true, true).Fill();
            var hit = UI.Solid(box, Color.clear, true, "editTeam").TC(0, 790 + offsetY, 960, 450);
            hit.gameObject.AddComponent<Button>().onClick.AddListener(() => home.OnTab(HomeScreen.TabHeroes));
            // Star rank is persistent. Run evolution resets every battle.
            var ids = new string[count];
            int zoom = 9;
            for (int i = 0; i < count; i++)
            {
                int form = 1 + (Save.GetHero(deck[i])?.star ?? 0) / 4;
                ids[i] = Db.Hero(deck[i]).Sprite(form);
                if (form >= 4) zoom = 6;
                else if (form >= 3) zoom = Mathf.Min(zoom, 8);
            }
            for (int i = 0; i < count; i++)
            {
                var pos = feet[i];
                var root = UI.Rect(box, ids[i]).TC(pos.x, pos.y + offsetY, 0, 0);
                var shadow = UI.Rect(root, "shadow").TC(0, -10, 18 * zoom, 4 * zoom).gameObject.AddComponent<RawImage>();
                shadow.texture = Art.Tex("Home/shadow");
                shadow.raycastTarget = false;
                var hero = UI.Rect(root, "idle").TC(0, -42 * zoom, 56 * zoom, 48 * zoom).gameObject.AddComponent<RawImage>();
                hero.texture = Art.Tex("Home/" + ids[i]);
                hero.raycastTarget = false;
                hero.uvRect = new Rect(0, 0, 1f / 6, 1);
                home.partyImages[i] = hero;
            }
        }

        /// The star chests, one camp at a time (Meta.RewardCamp), whichever camp the page shows.
        static void Rewards()
        {
            var popup = new Popup("CAMP REWARDS", 1020, 570, field: true);
            BuildRewards(popup, Meta.RewardCamp());
        }

        static void BuildRewards(Popup popup, int camp)
        {
            var ct = popup.body;
            MetaUi.Clear(ct);
            popup.title.text = "CAMP " + camp + " REWARDS";
            if (camp < Meta.CurrentCamp)
                UI.Label(ct, "Claim all 3 chests to move on to Camp " + (camp + 1), 3, Pal.Cream, TextAnchor.MiddleCenter, true, true).BottomBar(14, 56, 6, 6);
            // star chests
            int stars = Meta.Stars(camp);
            for (int s = 1; s <= 3; s++)
            {
                int star = s;
                bool claimed = Meta.ChestClaimed(camp, star), can = Meta.CanClaimChest(camp, star);
                var b = UI.Btn(ct, "panel_inset", null, () => ChestTap(popup, camp, star));
                b.TC((s - 2) * 300f, 34, 280, 310);
                var bt = b.transform;
                var row = new List<RectTransform>();
                for (int k = 0; k < star; k++)
                {
                    var st = UI.Icon(bt, "star_gold", 48);
                    if (stars < star) st.color = MetaUi.Dim;
                    row.Add(st.RT());
                }
                MetaUi.Row(row, -4f, 0.5f, 1f, 0f, -46f);
                var chest = UI.Icon(bt, claimed ? "chest_open" : "chest_closed", 120);
                chest.C(0, -6, 120, 120);
                if (!claimed && !can)
                {
                    chest.color = new Color(0.62f, 0.62f, 0.68f, 1f);
                    UI.Icon(bt, "lock", 50).C(45, -38, 50, 50);
                }
                string cap = claimed ? "Claimed" : can ? "CLAIM!" : "Wave " + Meta.StarWave(camp, star);
                UI.Label(bt, cap, 3, claimed ? Pal.Grey : can ? Pal.Yellow : Color.white, TextAnchor.MiddleCenter, true, true).BottomBar(20, 46, 6, 6);
                if (claimed) UI.Icon(bt, "check", 64).C(52, -44, 64, 64);
                if (can)
                {
                    chest.gameObject.AddComponent<MetaBobber>();
                    MetaUi.Dot(bt);
                }
            }

        }

        static void ChestTap(Popup popup, int camp, int star)
        {
            string title = star + "-STAR CHEST";
            var rw = Meta.ChestRewards(camp, star);
            if (Meta.CanClaimChest(camp, star))
            {
                if (Meta.ClaimChest(camp, star)) RewardPopup.Show(title, rw, () =>
                {
                    if (!popup.root) return;
                    int next = Meta.RewardCamp();
                    BuildRewards(popup, next);
                    if (next == camp) return;
                    Tw.PopIn(popup.panel); Sfx.Play("card_show", 0.6f);
                });
                return;
            }
            RewardPopup.Preview(title, rw, Meta.ChestClaimed(camp, star) ? "Claimed" : "Clear Wave " + Meta.StarWave(camp, star) + " to open");
        }

        static Button SideButton(Transform parent, string icon, float iconSize, string text, Action onClick)
        {
            var b = UI.Btn(parent, "panel_dark", null, onClick);
            UI.Icon(b.transform, icon, iconSize).TC(0, 14f + (80f - iconSize) / 2f, iconSize, iconSize);
            UI.Label(b.transform, text, 2, Color.white, TextAnchor.MiddleCenter, true, true).BottomBar(8, 36, 6, 6);
            return b;
        }

        static Button ArrowBtn(Transform parent, bool left, Action onClick)
        {
            var b = UI.Btn(parent, "btn_yellow", null, onClick);
            var ic = UI.Icon(b.transform, "arrow_up", 64);
            ic.C(0, 4, 64, 64);
            ic.RT().localEulerAngles = new Vector3(0f, 0f, left ? 90f : -90f);
            return b;
        }
    }
}
