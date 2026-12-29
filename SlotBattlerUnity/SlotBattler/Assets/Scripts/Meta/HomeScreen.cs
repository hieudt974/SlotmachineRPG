using System;
using System.Collections.Generic;
using UnityEngine;
using UnityEngine.UI;

namespace SB
{
    /// Out-of-battle hub: currency bar, 5 tabs (Shop / Heroes / Campaign / Summon / Quests) and the onboarding queue
    /// (feature unlock popups -> guided steps -> daily login).
    /// The frame (bars, tabs) is built once; the page between the bars is rebuilt on every refresh.
    public class HomeScreen : MonoBehaviour
    {
        public const int TabShop = 0, TabHeroes = 1, TabCampaign = 2, TabSummon = 3, TabQuests = 4;      // from left to right, the arrays in BuildFrame have the same order
        const float TopH = 150f, BottomH = 176f;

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
        [NonSerialized] public RectTransform tutHeroCard; // set by HeroesPage: reel of the first team hero that can level up
        [NonSerialized] public RectTransform tutSummonBtn;// set by SummonPage: the x1 button
        [NonSerialized] public GameObject patrolDot, loginDot;
        [NonSerialized] public RectTransform flyLayer;    // claimed rewards on their way (RewardFly)
        [NonSerialized] public int flying;                // pieces in the air
        [NonSerialized] public bool pageFresh;            // the page is being opened, not just rebuilt

        public const float TabBarH = BottomH;
        /// The open tab and its icon reach this far into the page: a list leaves as much room behind its last row.
        public const float TabOver = 44f;
        /// Canvas units from the top of the screen to the page, and the parts a notch or gesture bar takes.
        public float PageTop => TopH + topInset;
        public float SafeTop => topInset;
        public float SafeBottom => bottomInset;

        RectTransform self, pageRoot, tabBar, subBar, topBar;
        readonly FieldSkin.Frame fieldFrame = new FieldSkin.Frame();
        Button swapBtn;                                   // of Change Team, on the sub bar
        PixelLabel energyLabel, energyTimer, goldLabel, diamondLabel;
        Tab[] tabs;
        float topInset, bottomInset, secTimer;
        long heldGold, heldDiamond;                       // granted, but still flying to the top bar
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

            topInset = Game.I.SafeTop;
            bottomInset = Game.I.SafeBottom;

            TeamPage.IsOpen = false;
            BuildFrame();
            Refresh();
        }

        void Start() { RunOnboarding(); }

        void OnEnable() { Meta.Changed += OnMetaChanged; }
        void OnDisable() { Meta.Changed -= OnMetaChanged; tutStep = null; }

        void OnMetaChanged() { if (this && pageRoot) Refresh(); }

        internal readonly RawImage[] partyImages = new RawImage[5];
        int walkFrame = -1;

        internal static int WalkFrame => (int)(Time.unscaledTime * 9.44f) % 8;
        /// The part of the walk sheet for the hero at `place`; everybody is out of step.
        internal static Rect WalkUv(int frame, int place) => new Rect(((frame + 3 * place) % 8) / 8f, 0, 1f / 8, 1);

        void Update()
        {
            if (!pageRoot) return;
            int frame = WalkFrame;
            if (tab == TabCampaign && frame != walkFrame)
            {
                walkFrame = frame;
                for (int i = 0; i < partyImages.Length; i++)
                    if (partyImages[i]) partyImages[i].uvRect = WalkUv(frame, i);
            }
            secTimer += Time.unscaledDeltaTime;
            if (secTimer >= 1f)
            {
                secTimer = 0f;
                if (flying == 0 && Popup.open.Count == 0) heldGold = heldDiamond = 0;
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

            // ---- top bar: nothing behind the pills, every page draws its scene up to the edge of the screen (PageTop above the page).
            //      The pills sit at the bottom of the bar so a notch never covers them. Take A of ArtSource/toon/topbar_lab.py ----
            topBar = UI.Rect(self, "topBar").TopBar(0, TopH + topInset);
            topBar.gameObject.AddComponent<Canvas>(); topBar.gameObject.AddComponent<GraphicRaycaster>();      // a layer of its own for LiftTopBar
            energyLabel = Currency("energy", 62, 238, 104);
            energyTimer = HomeUI.Label(energyLabel.transform.parent, "", 26).TC(9, 64, 260, 36);
            goldLabel = Currency("gold", 384, 212, 96);
            diamondLabel = Currency("diamond", 680, 212, 98);
            var gear = HomeUI.Btn(topBar, "round", SettingsPopup.Show).BR(22, 51, 80, 80);
            gear.name = "settings";
            gear.GetComponent<Image>().raycastPadding = Vector4.one * -20f;      // easy to hit
            HomeUI.Image(gear.transform, "gear").C(0, 0, 62, 62);

            // ---- tab bar: icons and names straight on a plain bar, only the open tab is a plate and stands out above it (UpdateTabs).
            //      Bar B of ArtSource/toon/homenav_lab.py, with five tabs: shop_lab.py ----
            tabBar = HomeUI.Bar(self, "tabBar", BottomH + bottomInset);
            for (int i = 0; i < dividers.Length; i++) dividers[i] = UI.Solid(tabBar, new Color32(69, 77, 140, 255), false, "divider");
            string[] feats = { null, "heroes", null, "summon", "quests" };
            string[] icons = { "shop", "helmet", "swords", "key", "scroll" };
            string[] titles = { "Shop", "Heroes", "Campaign", "Summon", "Quests" };
            tabs = new Tab[titles.Length];
            for (int i = 0; i < tabs.Length; i++)
            {
                int idx = i;
                var b = HomeUI.Btn(tabBar, "tab", () => OnTab(idx));
                b.name = "tab " + titles[i];
                tabs[i] = new Tab { feature = feats[i], icon = icons[i], title = titles[i], rt = b.RT(), bg = b.GetComponent<Image>() };
            }
            // Change Team is a sub menu: its bar with Back covers the tabs
            subBar = SubBar.Make(self, bottomInset);
            SubBar.Back(subBar, () => TeamPage.Close(this));
            swapBtn = HomeUI.Btn(subBar, "fightGreen", () => TeamPage.Swap(this)).TC(0, 28, 460, 126);
            HomeUI.Label(swapBtn.transform, "SWAP", 62, Color.white).Fill(16, 16, 16, 2);
            subBar.gameObject.SetActive(false);
            flyLayer = UI.Rect(self, "fly").Fill();
            // over the popups: the camp chests come back while the pieces are still in the air
            var above = flyLayer.gameObject.AddComponent<Canvas>();
            above.overrideSorting = true; above.sortingOrder = Game.I.canvas.sortingOrder + 10;
        }

        // ---- rewards on their way (RewardFly) ----
        /// Keeps the counter where it is until the pieces land. Call it before the reward is granted, or follow it with UpdateTopBar.
        public void HoldReward(Reward r)
        {
            if (r.type == "gold") heldGold += r.amount;
            else if (r.type == "diamond") heldDiamond += r.amount;
        }

        public void LandReward(Reward r, int share)
        {
            flying--;
            if (r.type == "gold") heldGold = Math.Max(0, heldGold - share);
            else if (r.type == "diamond") heldDiamond = Math.Max(0, heldDiamond - share);
            UpdateTopBar();
            Tw.Punch(FlyTarget(r), 0.22f, 0.16f);
            Sfx.Play("coin", 0.45f, 0.08f);
        }

        /// Where a reward goes: the icon of its counter in the top bar, or of the tab that spends it.
        public RectTransform FlyTarget(Reward r)
        {
            switch (r.type)
            {
                case "gold": return (RectTransform)goldLabel.transform.parent.GetChild(0);
                case "diamond": return (RectTransform)diamondLabel.transform.parent.GetChild(0);
                case "energy": return (RectTransform)energyLabel.transform.parent.GetChild(0);
                case "key_summon": return (RectTransform)tabs[TabSummon].rt.GetChild(0);
                default: return (RectTransform)tabs[TabHeroes].rt.GetChild(0);
            }
        }

        /// A pill with its left end at x; the icon (its first child, see FlyTarget) hangs over that end.
        PixelLabel Currency(string icon, float x, float w, float size)
        {
            var pill = HomeUI.Image(topBar, "pill").BL(x, 60, w, 62);
            HomeUI.Image(pill.transform, icon).LC(-size / 2f, 0, size, size);
            return HomeUI.Label(pill.transform, "", 38, null, TextAnchor.MiddleRight).RC(18, 0, w - 68, 48);
        }

        /// Shows the currencies over the popups, just to look at. For the summon: its scene reaches behind them.
        public void LiftTopBar(bool on)
        {
            var layer = topBar.GetComponent<Canvas>();
            if (layer.overrideSorting == on) return;
            layer.overrideSorting = on; layer.sortingOrder = Game.I.canvas.sortingOrder + (on ? 5 : 0);
            topBar.GetComponent<GraphicRaycaster>().enabled = !on;
        }

        public void UpdateTopBar()
        {
            var d = Save.D;
            if (energyLabel) energyLabel.text = d.energy + "/" + Db.EnergyMax;
            if (energyTimer) energyTimer.text = d.energy >= Db.EnergyMax ? "" : "+1 in " + MetaUi.Clock(Meta.EnergyCountdown());
            if (goldLabel) goldLabel.text = UI.Num(Math.Max(0, d.gold - heldGold));
            if (diamondLabel) diamondLabel.text = UI.Num(Math.Max(0, d.diamond - heldDiamond));
        }

        bool TabLocked(int i) => tabs[i].feature != null && !Meta.Unlocked(tabs[i].feature);

        bool TabHasDot(int i)
        {
            switch (i)
            {
                case TabShop: return false;
                case TabSummon: return Meta.Unlocked("summon") && Save.D.keySummon > 0;
                case TabHeroes: return Meta.AnyHeroUpgradable();
                case TabQuests: return Meta.QuestsHaveClaim();
                default: return Meta.AnyChestClaimable() || Meta.PatrolWorthClaiming() || Meta.CanClaimLogin();
            }
        }

        const float TabW = 196f, OpenW = 296f, OpenUp = 26f;      // a closed tab, the open one, how far that stands out above the bar
        static readonly Color32 TabName = new Color32(185, 193, 234, 255);
        readonly Image[] dividers = new Image[4];

        /// The tab buttons themselves are never destroyed (the tutorial points at them); only their contents. The icon stays the first child (FlyTarget).
        void UpdateTabs()
        {
            bool field = FieldSkin.CampTab(tab);
            fieldFrame.Show(field);
            for (int i = 0; i < dividers.Length; i++)
            {   // between two closed tabs
                if (!dividers[i]) continue;
                dividers[i].gameObject.SetActive(i != tab && i + 1 != tab);
                dividers[i].TL((i + 1) * TabW + (i >= tab ? OpenW - TabW : 0f) - 2f, 48, 4, BottomH - 90f);
            }
            for (int i = 0; i < tabs.Length; i++)
            {
                var t = tabs[i];
                if (!t.rt) continue;
                bool on = i == tab;
                float x = i * TabW + (i > tab ? OpenW - TabW : 0f);
                if (on) t.rt.TL(x + 5f, -OpenUp, OpenW - 10f, BottomH + 18f); else t.rt.TL(x, 0, TabW, BottomH);
                if (t.bg) t.bg.color = on ? Color.white : Color.clear;
                MetaUi.Clear(t.rt);
                t.dot = null;
                if (TabLocked(i))
                {
                    HomeUI.Icon(t.rt, t.icon, 0, 74, 98).color = new Color(1f, 1f, 1f, 0.28f);
                    UI.Icon(t.rt, "lock", 77).TC(0, 33, 77, 77);
                    HomeUI.Label(t.rt, "After Camp " + Meta.UnlockCamp(t.feature), 25, TabName).TC(0, 122, TabW, 36);
                }
                else
                {
                    HomeUI.Icon(t.rt, t.icon, 0, on ? i == TabCampaign ? 36 : 50 : 67, on ? 134 : 98);
                    HomeUI.Label(t.rt, t.title, on ? i == TabCampaign ? 43 : 46 : 31, on ? Color.white : (Color)TabName).TC(0, on ? 107 : 119, on ? OpenW : TabW, on ? 64 : 44);
                    t.dot = HomeUI.Dot(t.rt, on ? 122 : 56, on ? 10 : 34);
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
            walkFrame = -1;
            MetaUi.Clear(pageRoot);
            var sz = pageRoot.rect.size;
            var page = UI.Rect(pageRoot, "content").Fill();
            if (FieldSkin.CampTab(tab)) page.gameObject.AddComponent<FieldSkin>();
            switch (tab)
            {
                case TabShop: ShopPage.Build(this, page, sz.x, sz.y); break;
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
            bool team = tab == TabHeroes && TeamPage.IsOpen;                      // after the page: building it can close Change Team
            swapBtn.image.sprite = HomeUI.Get(TeamPage.Swapping ? "fightGrey" : "fightGreen");
            subBar.gameObject.SetActive(team); tabBar.gameObject.SetActive(!team);      // the open tab would stand out above the sub bar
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
            if (!this || starting) return;            // what is left comes up on the next visit
            if (list == null || i >= list.Count) { StartGuides(); return; }
            string f = list[i];
            Save.SetFlag("unlock_" + f);              // flag first, so the gift below can never be granted twice
            List<Reward> gift = null;
            if (f == "summon")
            {
                gift = new List<Reward> { new Reward("key_summon", 2) };
                Meta.Grant(gift);
            }
            // the gift flies to its tab first: the next popup would cover it
            FeaturePopup.Show(f, gift, () => { if (gift == null) ShowUnlock(list, i + 1); else Tw.Delay(1f, () => ShowUnlock(list, i + 1)); });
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
            bool replay = Meta.CampCleared(camp);
            int best = Mathf.Min(Meta.BestWave(camp), def.waves);
            // The 270 x 480 composition includes the space behind both persistent bars. The sky goes on behind the currencies.
            var bg = UI.Rect(page, "landscape").Fill(0, 0, 0, -home.PageTop).gameObject.AddComponent<RawImage>();
            bg.raycastTarget = false;
            // Enlarge the distant gate and keep the crest aligned to the formation.
            const float designW = 1080f, designH = 1594f;
            string vista = "Home/March/" + def.theme + " 1";
            if (Art.Has(vista))
            {
                bg.texture = Art.Tex(vista);
                bg.uvRect = HomeMarch.ViewUv(bg.texture, w, h, home.PageTop);
            }
            else Debug.LogError("Missing backdrop Art/" + vista + ".png: run ArtSource/toon/build_bg.py home");
            var road = UI.Rect(page, "march").Fill();
            road.gameObject.AddComponent<RectMask2D>();
            UI.Rect(road, "terrain").Fill().gameObject.AddComponent<HomeMarch>().Bind(def.theme);

            float scale = Mathf.Min(w / designW, h / designH);
            float height = h / scale;
            var box = UI.Rect(page, "campaign").C(0, 0, w / scale, height);
            box.localScale = new Vector3(scale, scale, 1);
            // Plain text on the sky (take 2 of ArtSource/toon/camptitle_lab.py, take a of homebtn_lab.py).
            HomeUI.Label(box, "CAMP " + camp, 42).TC(0, 17, 300, 62);
            for (int side = -1; side <= 1; side += 2) HomeUI.Image(box, "dash").TC(side * 138, 41, 72, 15);
            if (replay) HomeUI.Image(box, "check").TC(206, 23, 50, 50);
            HomeUI.Label(box, def.name, 66).TC(0, 86, 750, 88);
            HomeUI.Label(box, "Wave " + best + "/" + def.waves, 42, Pal.Yellow).TC(0, 175, 500, 62);

            if (Meta.Unlocked("login"))
            {
                var login = SideButton(box, "calendar", 78, "Check-in", () => DailyLoginPopup.Show());
                login.TL(12, 150, 152, 156);
                home.loginDot = HomeUI.Dot(login.transform);
                home.loginDot.SetActive(Meta.CanClaimLogin());
            }
            SideButton(box, "skull_boss", 78, "Enemies", () => CampInfoPopup.Show(def)).TR(12, 150, 152, 156);
            // The formation keeps clear of the buttons on a 9:16 screen and moves down with the ground on a taller one.
            Party(home, box, Mathf.Round((height - designH) * 0.765f) - 78f);
            // Rewards and Patrol without plates, one transparent shadow behind both (take B1 of homenav2_lab.py).
            HomeUI.Shadow(box, 0.42f).BC(0, 290, 392, 106);
            var rewards = OpenButton(box, "chest_closed", "Rewards", -94, Rewards);
            if (Meta.AnyChestClaimable()) HomeUI.Dot(rewards.transform, 54, 26);
            var patrol = OpenButton(box, "patrol", "Patrol", 94, PatrolPopup.Show);
            home.patrolDot = HomeUI.Dot(patrol.transform, 54, 26);
            home.patrolDot.SetActive(Meta.PatrolWorthClaiming());

            // ---- browse arrows, beside the name: always at the same place, so that several taps in a row work ----
            if (cur > 1)
            {
                ArrowBtn(box, true, camp > 1, () => home.SetViewCamp(camp - 1));
                ArrowBtn(box, false, camp < cur, () => home.SetViewCamp(camp + 1));
            }

            // ---- fight: the current camp, or any cleared one again ----
            HomeUI.Shadow(box, 0.22f).BC(0, 84, 340, 168);
            var fight = HomeUI.Btn(box, "fight", () => home.Fight(camp)).BC(0, 96, 340, 168);
            HomeUI.Label(fight.transform, replay ? "REPLAY" : "BATTLE", 58).TC(0, 10, 320, 78);
            HomeUI.Icon(fight.transform, "bolt", -24, 110, 44);
            HomeUI.Label(fight.transform, Db.EnergyPerRun.ToString(), 42,
                Save.D.energy >= Db.EnergyPerRun ? Color.white : Pal.Red).TC(20, 82, 76, 56);
            if (camp < cur)
            {   // straight back to the current camp
                HomeUI.Shadow(box, 0.22f).BC(426, 92, 172, 148);
                var b = HomeUI.Btn(box, "camp7", () => home.SetViewCamp(cur)).BC(426, 104, 172, 148);
                b.name = "currentCamp";
                HomeUI.Icon(b.transform, "arrow", 0, 53, 57);
                HomeUI.Label(b.transform, "Camp " + cur, 32).TC(0, 83, 160, 44);
            }
        }

        static readonly Vector2[] feet = {
            new Vector2(0, 985), new Vector2(-290, 1050), new Vector2(290, 1050),
            new Vector2(-150, 1196), new Vector2(150, 1196)
        };

        const float PartyScale = 0.85f;      // size of the marching heroes
        static readonly bool MarchFirstForm = true;      // for now everybody marches in the first form, only that one gets a finished back view; false: the form of the star rank

        static void Party(HomeScreen home, RectTransform box, float offsetY)
        {
            var deck = Save.D.deck;
            int count = Mathf.Min(deck.Count, feet.Length);
            // Star rank is persistent. Run evolution resets every battle.
            var ids = new string[count];
            int zoom = 7;
            for (int i = 0; i < count; i++)
            {
                int form = MarchFirstForm ? 1 : 1 + (Save.GetHero(deck[i])?.star ?? 0) / 4;
                ids[i] = Db.Hero(deck[i]).Sprite(form);
                if (form >= 4) zoom = 6;      // wings and antlers need room
            }
            for (int i = 0; i < count; i++)
            {
                var pos = feet[i];
                var root = UI.Rect(box, ids[i]).TC(pos.x, pos.y + offsetY, 0, 0);
                root.localScale = new Vector3(PartyScale, PartyScale, 1);      // around the feet, with the shadow
                var shadow = UI.Rect(root, "shadow").TC(0, -14, 20 * zoom, 5 * zoom).gameObject.AddComponent<RawImage>();
                shadow.texture = Art.Tex("Props/shadow");
                shadow.color = new Color(1f, 1f, 1f, 0.3f);
                shadow.raycastTarget = false;
                var hero = UI.Rect(root, "walk").TC(0, -42 * zoom, 72 * zoom, 48 * zoom).gameObject.AddComponent<RawImage>();
                hero.texture = Art.Tex("Home/Walk/" + ids[i]);
                hero.raycastTarget = false;
                hero.uvRect = HomeScreen.WalkUv(HomeScreen.WalkFrame, i);      // in step from the first frame of a rebuilt page
                home.partyImages[i] = hero;
            }
        }

        /// The star chests, one camp at a time (Meta.RewardCamp), whichever camp the page shows.
        static void Rewards()
        {
            int camp = Meta.RewardCamp();
            var popup = new Popup("CAMP " + camp + " REWARDS", 1020, 570, field: true);
            var ct = popup.body;
            if (camp < Meta.CurrentCamp)
                UI.Label(ct, "Claim all 3 chests to move on to Camp " + (camp + 1), 3, Pal.Cream, TextAnchor.MiddleCenter, true, true).BottomBar(14, 56, 6, 6);
            // star chests
            int stars = Meta.Stars(camp);
            for (int s = 1; s <= 3; s++)
            {
                int star = s;
                bool claimed = Meta.ChestClaimed(camp, star), can = Meta.CanClaimChest(camp, star);
                var b = UI.Btn(ct, "panel_inset", null, () => { popup.Close(); ChestTap(camp, star, Rewards); });      // and back here afterwards
                b.TC((s - 2) * 300f, 34, 280, 310);
                b.interactable = !claimed;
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

        /// onClose: after the popup with the contents of the chest is closed.
        public static void ChestTap(int camp, int star, Action onClose = null)
        {
            string title = star + "-STAR CHEST";
            var rw = Meta.ChestRewards(camp, star);
            if (Meta.CanClaimChest(camp, star))
            {
                if (Meta.ClaimChest(camp, star)) RewardPopup.Show(title, rw, onClose);
                return;
            }
            RewardPopup.Preview(title, rw, "Clear Wave " + Meta.StarWave(camp, star) + " to open", onClose);
        }

        static Button SideButton(Transform parent, string icon, float iconSize, string text, Action onClick)
        {
            var b = HomeUI.Btn(parent, "frame", onClick);
            HomeUI.Image(b.transform, icon).TC(0, 16, iconSize, iconSize);
            HomeUI.Label(b.transform, text, 26).BottomBar(22, 42, 16, 16);
            return b;
        }

        /// A big icon with its name and no plate; the whole area can be tapped.
        static Button OpenButton(Transform parent, string icon, string text, float x, Action onClick)
        {
            var b = HomeUI.Btn(parent, "blob", onClick).BC(x, 286, 188, 162);
            b.image.color = Color.clear;
            HomeUI.Icon(b.transform, icon, 0, 60, 112);
            HomeUI.Label(b.transform, text, 35).TC(0, 104, 188, 44);
            return b;
        }

        /// A small arrow without a plate, faint when there is no camp on that side. Easier to hit than it looks; it ends where Check-in and Enemies begin.
        static void ArrowBtn(Transform parent, bool left, bool on, Action onClick)
        {
            var b = HomeUI.Btn(parent, "inset", onClick).TC(left ? -322 : 322, 70, 108, 120);
            b.name = left ? "prevCamp" : "nextCamp"; b.image.color = Color.clear; b.interactable = on;
            var arrow = HomeUI.Image(b.transform, "chevron").C(0, 0, 84, 84);
            arrow.transform.localScale = new Vector3(left ? -1 : 1, 1, 1);
            if (!on) arrow.color = new Color(1f, 1f, 1f, 0.35f);
        }
    }
}
