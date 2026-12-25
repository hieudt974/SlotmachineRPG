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
        [NonSerialized] public RectTransform tutHeroCard; // set by HeroesPage: reel of the first team hero that can level up
        [NonSerialized] public RectTransform tutSummonBtn;// set by SummonPage: the x1 button
        [NonSerialized] public GameObject patrolDot, loginDot;
        [NonSerialized] public RectTransform flyLayer;    // claimed rewards on their way (RewardFly)
        [NonSerialized] public int flying;                // pieces in the air
        [NonSerialized] public bool pageFresh;            // the page is being opened, not just rebuilt

        public const float TabBarH = BottomH;
        /// Canvas units from the top of the screen to the page, and the parts a notch or gesture bar takes.
        public float PageTop => TopH + topInset;
        public float SafeTop => topInset;
        public float SafeBottom => bottomInset;

        RectTransform self, pageRoot, subBar;
        readonly FieldSkin.Frame fieldFrame = new FieldSkin.Frame();
        Text energyLabel, energyTimer, goldLabel, diamondLabel;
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
        int walkFrame = -1;

        void Update()
        {
            if (!pageRoot) return;
            int frame = (int)(Time.unscaledTime * 9.44f) % 8;
            if (tab == TabCampaign && frame != walkFrame)
            {
                walkFrame = frame;
                for (int i = 0; i < partyImages.Length; i++)
                    if (partyImages[i]) partyImages[i].uvRect = new Rect(((frame + 3 * i) % 8) / 8f, 0, 1f / 8, 1);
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

            // ---- top bar (contents sit at the bottom of the bar so a notch never covers them) ----
            UI.Solid(self, SubBar.Backing).TopBar(0, TopH + topInset);
            UI.Solid(self, SubBar.Backing).BottomBar(0, BottomH + bottomInset);
            var top = HomeUI.Image(self, "inset", true).TopBar(0, TopH + topInset);
            var tt = top.transform;
            var energy = HomeUI.Image(tt, "inset").BL(16, 22, 330, 106).transform;
            HomeUI.Image(energy, "energy").LC(24, 0, 68, 72);
            energyLabel = HomeUI.Label(energy, "", 36, null, TextAnchor.MiddleLeft).LC(101, 16, 206, 48);
            energyTimer = HomeUI.Label(energy, "", 28, null, TextAnchor.MiddleLeft).LC(101, -19, 206, 36);
            goldLabel = Currency(tt, "gold", 352);
            diamondLabel = Currency(tt, "diamond", 638);
            var gear = HomeUI.Btn(tt, "inset", SettingsPopup.Show).BR(16, 22, 112, 106);
            HomeUI.Image(gear.transform, "gear").C(0, 1, 66, 66);

            var bot = HomeUI.Image(self, "inset", true).BottomBar(0, BottomH + bottomInset);
            string[] feats = { "summon", "heroes", null, "quests" };
            string[] icons = { "key", "helmet", "swords", "scroll" };
            string[] titles = { "Summon", "Heroes", "Campaign", "Quests" };
            tabs = new Tab[4];
            for (int i = 0; i < 4; i++)
            {
                int idx = i;
                var b = HomeUI.Btn(bot.transform, "inset", () => OnTab(idx));
                b.TL(11f + i * 266f, 9, 260, 182);
                tabs[i] = new Tab { feature = feats[i], icon = icons[i], title = titles[i], rt = b.RT(), bg = b.GetComponent<Image>() };
            }
            // Change Team is a sub menu: its bar with Back covers the tabs
            subBar = SubBar.Make(self, bottomInset);
            SubBar.Back(subBar, () => TeamPage.Close(this));
            HomeUI.Label(subBar, "Change Team", 48, Pal.Yellow).TL(345, 9, 700, 182);
            subBar.gameObject.SetActive(false);
            flyLayer = UI.Rect(self, "fly").Fill();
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

        static Text Currency(Transform bar, string icon, float x)
        {
            var chip = HomeUI.Image(bar, "inset").BL(x, 22, 280, 106);
            HomeUI.Image(chip.transform, icon).LC(22, 0, 66, 66);
            return HomeUI.Label(chip.transform, "", 42, null, TextAnchor.MiddleLeft).LC(98, 0, 162, 62);
        }

        public void UpdateTopBar()
        {
            var d = Save.D;
            if (energyLabel) energyLabel.text = d.energy + "/" + Db.EnergyMax;
            if (energyTimer) energyTimer.text = d.energy >= Db.EnergyMax ? "Full" : "+1 in " + MetaUi.Clock(Meta.EnergyCountdown());
            if (goldLabel) goldLabel.text = UI.Num(Math.Max(0, d.gold - heldGold));
            if (diamondLabel) diamondLabel.text = UI.Num(Math.Max(0, d.diamond - heldDiamond));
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
                if (t.bg) t.bg.sprite = HomeUI.Plate(on);
                MetaUi.Clear(t.rt);
                t.dot = null;
                if (TabLocked(i))
                {
                    UI.Icon(t.rt, "lock", 64).TC(0, 14, 64, 64);
                    HomeUI.Label(t.rt, t.title, 32, Pal.Grey).TC(0, 76, 224, 43);
                    HomeUI.Label(t.rt, "After Camp " + Meta.UnlockCamp(t.feature), 23).TC(0, 119, 222, 34);
                }
                else
                {
                    float size = on ? 99 : 90;
                    HomeUI.Image(t.rt, t.icon).TC(0, on ? 16 : 21, size, size);
                    HomeUI.Label(t.rt, t.title, 37, on ? Pal.Yellow : Pal.Cream).TC(0, 108, 226, 54);
                    t.dot = HomeUI.Dot(t.rt);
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
            subBar.gameObject.SetActive(tab == TabHeroes && TeamPage.IsOpen);     // after the page: building it can close Change Team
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
            bool allDone = Meta.AllCampsCleared, playable = camp == cur;
            int best = Mathf.Min(Meta.BestWave(camp), def.waves);
            // The 270 x 480 composition includes the space behind both persistent bars.
            var bg = UI.Rect(page, "landscape").Fill().gameObject.AddComponent<RawImage>();
            bg.raycastTarget = false;
            // Enlarge the distant gate and keep the crest aligned to the formation.
            const float designW = 1080f, designH = 1570f;
            string vista = "Home/March/" + def.theme + " 1";
            if (Art.Has(vista))
            {
                // Square vista across the full width of the 540 x 960 design, 8 rows down so the crest covers its bottom corner. The page shows rows 75..860.
                bg.texture = Art.Tex(vista);
                bg.uvRect = new Rect(0, 1 - 852f / 540, 1, 785f / 540);
            }
            else
            {
                bg.texture = Art.Tex("Home/" + def.theme);
                bg.uvRect = new Rect(.12f, .265f, .76f, .61f);
                bg.color = new Color32(235, 227, 221, 255);
            }
            var road = UI.Rect(page, "march").Fill();
            road.gameObject.AddComponent<RectMask2D>();
            UI.Rect(road, "terrain").Fill().gameObject.AddComponent<HomeMarch>().Bind(def.theme);

            float scale = Mathf.Min(w / designW, h / designH);
            float height = h / scale;
            var box = UI.Rect(page, "campaign").C(0, 0, w / scale, height);
            box.localScale = new Vector3(scale, scale, 1);
            for (int side = -1; side <= 1; side += 2)
            {
                var leaf = HomeUI.Image(box, "leaf").TC(side * 169, 6, 72, 72);
                leaf.transform.localScale = new Vector3(side, 1, 1);
            }
            var band = HomeUI.Image(box, "camp").TC(0, 6, 330, 82);
            HomeUI.Label(band.transform, "CAMP " + camp, 37).Fill(55, 4, 55, 0);
            if (camp <= Save.D.campCleared) HomeUI.Image(band.transform, "check").TR(24, 15, 52, 48);
            HomeUI.Label(box, def.name, 66).TC(0, 86, 750, 88);
            var bar = HomeUI.Image(box, "wave").TC(0, 180, 528, 72);
            // Clip a fixed-size copy so the end caps retain their shape at every wave.
            float progress = best / (float)Mathf.Max(1, def.waves);
            if (progress < 1)
            {
                var clip = UI.Rect(bar.transform, "remaining").Fill();
                clip.anchorMin = new Vector2(progress, 0);
                clip.gameObject.AddComponent<RectMask2D>();
                HomeUI.Image(clip, "wave").RC(0, 0, 528, 72).color = new Color32(192, 145, 167, 255);
            }
            HomeUI.Label(bar.transform, "Wave " + best + "/" + def.waves, 36).Fill(32, 4, 32, 0);

            if (Meta.Unlocked("login"))
            {
                var login = SideButton(box, "calendar", 78, "Check-in", () => DailyLoginPopup.Show());
                login.TL(12, 150, 152, 156);
                home.loginDot = HomeUI.Dot(login.transform);
                home.loginDot.SetActive(Meta.CanClaimLogin());
            }
            SideButton(box, "skull_boss", 78, "Enemies", () => CampInfoPopup.Show(def)).TR(12, 150, 152, 156);
            // Keep the formation centered on the same patch of ground as the landscape scales.
            Party(home, box, Mathf.Round((height - designH) * 1103f / designH));
            var rewards = SideButton(box, "chest_closed", 80, "Rewards", Rewards);
            rewards.BC(-164, 180, 304, 150);
            if (Meta.AnyChestClaimable()) HomeUI.Dot(rewards.transform);
            var patrol = SideButton(box, "patrol", 76, "Patrol", PatrolPopup.Show);
            patrol.BC(164, 180, 304, 150);
            home.patrolDot = HomeUI.Dot(patrol.transform);
            home.patrolDot.SetActive(Meta.PatrolWorthClaiming());

            // ---- browse arrows ----
            if (camp > 1)
            {
                var l = ArrowBtn(box, true, () => home.SetViewCamp(camp - 1));
                l.TL(16, 324, 114, 120);
            }
            if (camp < cur)
            {
                var r = ArrowBtn(box, false, () => home.SetViewCamp(camp + 1));
                r.TR(16, 324, 114, 120);
            }

            // ---- fight ----
            if (playable)
            {
                var b = HomeUI.Btn(box, "blue", () => home.Fight(camp)).BC(0, 10, 632, 164);
                HomeUI.Label(b.transform, allDone ? "REPLAY" : "BATTLE", 50).TC(0, 27, 550, 66);
                HomeUI.Image(b.transform, "energy").BC(-36, 27, 44, 46);
                HomeUI.Label(b.transform, "-" + Db.EnergyPerRun, 34,
                    Save.D.energy >= Db.EnergyPerRun ? Color.white : Pal.Red).BC(24, 27, 76, 46);
            }
            else
            {
                var b = HomeUI.Btn(box, "blue", () => home.SetViewCamp(cur)).BC(0, 12, 632, 162);
                HomeUI.Label(b.transform, "Back to Camp " + cur, 52).Fill(42, 0, 42, 10);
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
            var edit = HomeUI.Btn(box, "frame", () => home.OnTab(HomeScreen.TabHeroes));
            edit.TL(10, 8, 310, 78);
            HomeUI.Image(edit.transform, "swords").LC(32, 2, 46, 46);
            HomeUI.Label(edit.transform, "Power " + team, 34, team >= target ? Pal.Cream : Pal.Yellow)
                .Fill(82, 4, 32, 0);
            var rec = HomeUI.Image(box, "frame").TR(10, 8, 310, 78);
            HomeUI.Label(rec.transform, "Rec. " + target, 36).Fill(26, 4, 26, 0);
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
                var hero = UI.Rect(root, "walk").TC(0, -42 * zoom, 56 * zoom, 48 * zoom).gameObject.AddComponent<RawImage>();
                hero.texture = Art.Tex("Home/Walk/" + ids[i]);
                hero.raycastTarget = false;
                hero.uvRect = new Rect(0, 0, 1f / 8, 1);
                hero.transform.localScale = new Vector3(0.8f, 1, 1);   // slimmer, so the heroes read taller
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
                var b = UI.Btn(ct, "panel_inset", null, () => { popup.Close(); ChestTap(camp, star); });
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

        public static void ChestTap(int camp, int star)
        {
            string title = star + "-STAR CHEST";
            var rw = Meta.ChestRewards(camp, star);
            if (Meta.CanClaimChest(camp, star))
            {
                if (Meta.ClaimChest(camp, star)) RewardPopup.Show(title, rw);
                return;
            }
            RewardPopup.Preview(title, rw, Meta.ChestClaimed(camp, star) ? "Claimed" : "Clear Wave " + Meta.StarWave(camp, star) + " to open");
        }

        static Button SideButton(Transform parent, string icon, float iconSize, string text, Action onClick)
        {
            var b = HomeUI.Btn(parent, "frame", onClick);
            bool wide = icon == "chest_closed" || icon == "patrol";
            HomeUI.Image(b.transform, icon).TC(0, 16, iconSize, iconSize);
            HomeUI.Label(b.transform, text, wide ? 34 : 26).BottomBar(22, 42, 16, 16);
            return b;
        }

        static Button ArrowBtn(Transform parent, bool left, Action onClick)
        {
            var b = HomeUI.Btn(parent, "yellow", onClick);
            var arrow = HomeUI.Image(b.transform, "arrow").C(0, 2, 68, 68);
            if (left) arrow.transform.localScale = new Vector3(-1, 1, 1);
            return b;
        }
    }
}
