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

        RectTransform self, pageRoot;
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

        void Update()
        {
            if (!pageRoot) return;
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
            var tt = top.transform;
            var eChip = UI.Panel(tt, "panel_inset", false, "energy").BL(16, 22, 330, 106);
            UI.Icon(eChip.transform, "energy", 80).LC(8, 0, 80, 80);
            energyLabel = UI.Label(eChip.transform, "", 3, Color.white, TextAnchor.MiddleLeft, true, true);
            energyLabel.LC(94, 20, 230, 44);
            energyTimer = UI.Label(eChip.transform, "", 2, Pal.Light, TextAnchor.MiddleLeft, false, true);
            energyTimer.LC(94, -24, 230, 32);
            goldLabel = Currency(tt, "gold", 356f);
            diamondLabel = Currency(tt, "diamond", 646f);
            var gear = UI.Btn(tt, "btn_grey", null, SettingsPopup.Show);
            gear.BR(16, 22, 106, 106);
            UI.Icon(gear.transform, "gear", 64).C(0, 4, 64, 64);

            fieldFrame.TrackHeader(tt);

            // ---- bottom tab bar ----
            var bot = UI.Panel(self, "panel_dark", true, "tabbar");
            bot.BottomBar(0, BottomH + bottomInset);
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

        static PixelLabel Currency(Transform bar, string icon, float x)
        {
            var chip = UI.Panel(bar, "panel_inset", false, icon).BL(x, 22, 280, 106);
            UI.Icon(chip.transform, icon, 64).LC(12, 0, 64, 64);
            var l = UI.Label(chip.transform, "", 3, Color.white, TextAnchor.MiddleLeft, true, true);
            l.LC(88, 0, 184, 60);
            return l;
        }

        void UpdateTopBar()
        {
            var d = Save.D;
            if (energyLabel) energyLabel.text = d.energy + "/" + Db.EnergyMax;
            if (energyTimer) energyTimer.text = d.energy >= Db.EnergyMax ? "Full" : "+1 in " + MetaUi.Clock(Meta.EnergyCountdown());
            if (goldLabel) goldLabel.text = UI.Num(d.gold);
            if (diamondLabel) diamondLabel.text = UI.Num(d.diamond);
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
            var box = MetaUi.FitBox(page, h, 1480f, 1640f);
            int cur = Meta.CurrentCamp;
            int camp = Mathf.Clamp(home.viewCamp, 1, cur);
            home.viewCamp = camp;
            var def = Db.Camp(camp);
            bool allDone = Meta.AllCampsCleared;
            bool cleared = camp <= Save.D.campCleared;
            bool playable = camp == cur;   // the current camp, or the last camp again once everything is cleared
            int team = Meta.TeamCp();

            // ---- side buttons ----
            var patrol = SideButton(box, "patrol", 72f, "Patrol", PatrolPopup.Show);   // 24 px art x3
            patrol.TL(24, 14, 190, 160);
            home.patrolDot = MetaUi.Dot(patrol.transform);
            home.patrolDot.SetActive(Meta.PatrolWorthClaiming());
            if (Meta.Unlocked("login"))
            {
                var login = SideButton(box, "calendar", 80f, "Check-in", () => DailyLoginPopup.Show());
                login.TR(24, 14, 190, 160);
                home.loginDot = MetaUi.Dot(login.transform);
                home.loginDot.SetActive(Meta.CanClaimLogin());
            }

            // ---- header between the side buttons ----
            {
                UI.Label(box, allDone ? "You have finished the demo!" : "Team Power  <#ffd76e>" + team + "</>", 3, Pal.Cream, TextAnchor.MiddleCenter, true, true).TC(0, 14, 600, 44);
                // the team at a glance: tap to change it
                var tb = UI.Btn(box, "panel_dark", null, () => home.OnTab(HomeScreen.TabHeroes));
                tb.TC(0, 62, 560, 116);
                for (int i = 0; i < Save.D.deck.Count; i++) UI.Img(tb.transform, Art.Face(Db.Hero(Save.D.deck[i]).sprite)).C((i - 2) * 104f, 4, 96, 96);
            }

            // ---- camp card ----
            var card = UI.Panel(box, "panel_parchment", false, "camp").TC(0, 190, 1000, 1090);   // 990 + the taller enemy panel
            var ct = card.transform;
            var band = UI.Panel(ct, "panel_wood", false, "band").TC(0, -24, 440, 100);
            UI.Icon(ct, "flag_" + def.theme, 80).TL(38, 12, 80, 96);
            UI.Label(band.transform, "CAMP " + camp, 5, Pal.Cream, TextAnchor.MiddleCenter, true, true).Fill(10, 10, 10, 6);
            if (cleared) UI.Icon(ct, "check", 64).TR(34, 26, 64, 64);

            UI.Label(ct, def.name, 4, Pal.Ink, TextAnchor.MiddleCenter, true).TC(0, 90, 780, 60);
            UI.Label(ct, def.waves + " Waves" + (def.boss != null ? " - Boss fight" : ""), 3, Pal.Brown, TextAnchor.MiddleCenter).TC(0, 152, 780, 44);
            string cpCol = team >= def.recCp ? "#2f7a4a" : "#8c2f3d";
            UI.Label(ct, "Recommended power: <#6b4238>" + def.recCp + "</>   Yours: <" + cpCol + ">" + team + "</>",
                3, Pal.Ink, TextAnchor.MiddleCenter).TC(0, 204, 920, 44);

            // enemy preview
            const float EnH = 340f, EnBase = 58f;
            var en = UI.Btn(ct, "panel_inset", null, () => CampInfoPopup.Show(def)).TC(0, 262, 920, EnH);
            UI.Label(en.transform, def.ruleName != null ? "<#ffd76e>" + def.ruleName + ":</> " + def.ruleDesc : "ENEMIES", 2, Pal.Light, TextAnchor.MiddleLeft, true, true).TL(28, 14, 800, 34);
            UI.Icon(en.transform, "info", 56).TR(16, 14, 56, 56);
            var ids = new List<string>();
            var kinds = new List<int>();   // 0 normal, 1 elite, 2 boss
            if (def.slots != null) foreach (var s in def.slots) { ids.Add(s); kinds.Add(0); }
            if (def.elites != null) foreach (var s in def.elites) { ids.Add(s); kinds.Add(1); }
            if (def.boss != null) { ids.Add(def.boss); kinds.Add(2); }
            // Packed by the part of each icon that is drawn (icons are square, the characters are not), as large as
            // one row allows: normals up to 192 canvas units, elites / bosses 1.25x that, bottom aligned
            var sprites = new List<string>();
            var arts = new List<UnitArt>();
            float wsum = 0f, nMax = 192f;
            const float EnGap = 18f, EnW = 880f;
            for (int i = 0; i < ids.Count; i++)
            {
                string spr = Db.Enemies.TryGetValue(ids[i], out var ed) ? ed.sprite : ids[i];
                var ua = Art.Unit(spr);
                float mul = kinds[i] == 0 ? 1f : 1.25f;
                sprites.Add(spr); arts.Add(ua);
                wsum += mul * ua.iconContent.width;
                // the drawn part (feet to head) must stay under the ENEMIES label
                nMax = Mathf.Min(nMax, (EnH - EnBase - 50f) / (mul * (1f - ua.iconContent.y)));
            }
            float n = ids.Count > 0 ? Mathf.Min(nMax, (EnW - EnGap * (ids.Count - 1)) / wsum) : 0f;
            var sizes = new List<float>();
            float total = EnGap * Mathf.Max(0, ids.Count - 1);
            for (int i = 0; i < ids.Count; i++)
            {
                float sz = MetaUi.UnitSize(sprites[i], Mathf.Floor(n * (kinds[i] == 0 ? 1f : 1.25f)));
                sizes.Add(sz); total += sz * arts[i].iconContent.width;
            }
            float ex = -total / 2f;
            for (int i = 0; i < ids.Count; i++)
            {
                var c = arts[i].iconContent;
                float dw = sizes[i] * c.width;
                float cx = ex + dw / 2f;                                   // middle of the drawn part
                float x = Mathf.Round(cx - (c.center.x - 0.5f) * sizes[i]);
                MetaUi.Portrait(en.transform, sprites[i], sizes[i]).Pin(0.5f, 0f, x, EnBase);
                if (kinds[i] > 0)
                    UI.Icon(en.transform, kinds[i] == 2 ? "skull_boss" : "skull_elite", 48).Pin(0.5f, 0f, Mathf.Round(cx), 8f);
                else
                {   // what this monster is good at
                    var tr = Db.Enemy(ids[i]).Traits();
                    if (tr.Count > 0) UI.Icon(en.transform, tr[0][0], 48).Pin(0.5f, 0f, Mathf.Round(cx), 8f);
                }
                ex += dw + EnGap;
            }

            // best progress (everything below moves with the enemy panel height)
            const float Dy = EnH - 240f;
            int best = Mathf.Min(Meta.BestWave(camp), def.waves);
            UI.Label(ct, "Best progress: Wave " + best + "/" + def.waves, 3, Pal.Ink, TextAnchor.MiddleCenter, true).TC(0, 516 + Dy, 900, 46);
            var fill = UI.Bar(ct, Pal.Green, out var barRt);
            barRt.TC(0, 566 + Dy, 860, 48);
            MetaUi.SetBar(fill, def.waves > 0 ? best / (float)def.waves : 0f);

            // star chests
            int stars = Meta.Stars(camp);
            for (int s = 1; s <= 3; s++)
            {
                int star = s;
                bool claimed = Meta.ChestClaimed(camp, star), can = Meta.CanClaimChest(camp, star);
                var b = UI.Btn(ct, "panel_inset", null, () => ChestTap(camp, star));
                b.TC((s - 2) * 300f, 634 + Dy, 280, 310);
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

            // ---- browse arrows (earlier camps keep their chests claimable) ----
            if (camp > 1)
            {
                var l = ArrowBtn(box, true, () => home.SetViewCamp(camp - 1));
                l.TL(8, 262, 96, 120);
                if (AnyChest(1, camp - 1)) MetaUi.Dot(l.transform);
            }
            if (camp < cur)
            {
                var r = ArrowBtn(box, false, () => home.SetViewCamp(camp + 1));
                r.TR(8, 262, 96, 120);
                if (AnyChest(camp + 1, cur)) MetaUi.Dot(r.transform);
            }

            // ---- fight ----
            if (playable)
            {
                var b = UI.Btn(box, "btn_green", null, () => home.Fight(camp));
                b.BC(0, 50, 640, 180);
                UI.Label(b.transform, allDone ? "REPLAY" : "BATTLE", 5, Color.white, TextAnchor.MiddleCenter, true, true).TC(0, 18, 620, 84);
                var chip = MetaUi.Chip(b.transform, "energy", "-" + Db.EnergyPerRun,
                    Save.D.energy >= Db.EnergyPerRun ? Color.white : Pal.Red, 3, 48f);
                MetaUi.Row(new List<RectTransform> { chip }, 0f, 0.5f, 0f, 0f, 52f);
            }
            else
            {
                UI.Label(box, "Completed", 4, Pal.Green, TextAnchor.MiddleCenter, true, true).BC(0, 184, 800, 60);
                UI.Btn(box, "btn_blue", "Back to Camp " + cur, () => home.SetViewCamp(cur), 4).BC(0, 50, 520, 120);
            }
        }

        static bool AnyChest(int from, int to)
        {
            for (int c = from; c <= to; c++)
                for (int s = 1; s <= 3; s++)
                    if (Meta.CanClaimChest(c, s)) return true;
            return false;
        }

        static void ChestTap(int camp, int star)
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
            var b = UI.Btn(parent, "btn_blue", null, onClick);
            UI.Icon(b.transform, icon, iconSize).TC(0, 14f + (80f - iconSize) / 2f, iconSize, iconSize);
            UI.Label(b.transform, text, 2, Color.white, TextAnchor.MiddleCenter, true, true).BottomBar(22, 36, 6, 6);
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
