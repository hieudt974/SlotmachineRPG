using System.Collections;
using System.Collections.Generic;
using UnityEngine;
using UnityEngine.EventSystems;
using UnityEngine.UI;

namespace SB
{
    public enum RunPhase { Ready, Busy, Battle, WaveEnd, Cards, Result }

    /// Forwards pointer events on the empty part of the screen to the board (drag / tap heroes).
    public class BoardInput : MonoBehaviour, IPointerDownHandler, IDragHandler, IPointerUpHandler
    {
        public RunController run;
        int finger;      // the pointer that holds a hero; a second finger must not take over a running drag
        public void OnPointerDown(PointerEventData e)
        {
            if (run.Dragging && e.pointerId != finger) return;
            finger = e.pointerId;
            run.BoardDown(e.position);
        }
        public void OnDrag(PointerEventData e) { if (e.pointerId == finger) run.BoardDrag(e.position); }
        public void OnPointerUp(PointerEventData e) { if (e.pointerId == finger) run.BoardUp(e.position); }
    }

    /// One campaign run: Ready (slot machine) -> Battle -> Card pick, wave after wave.
    public partial class RunController : MonoBehaviour
    {
        public const float PanelH = 836f;
        const float BarH = 150f;             // top bar and battle bar, without the safe area
        public RunState run;
        public RunPhase phase = RunPhase.Busy;
        public BattleSim sim;
        BattleView bview;
        bool disposed;

        // world
        Transform worldRoot;
        readonly List<SpriteRenderer> zoneMarks = new List<SpriteRenderer>();   // the zone heroes may stand in
        readonly List<float> zoneAlpha = new List<float>();
        float marksAlpha = 1f, marksTarget = 1f, marksGlow;      // glow: the zone lights up while a hero is dragged
        float shakeT;
        SpriteRenderer field;

        // hud
        RectTransform hud, topBar, battleBar, slotPanel;
        PixelLabel waveLabel, gemLabel, essenceLabel, battleInfo;
        readonly List<Image> hearts = new List<Image>();
        readonly List<Image> pips = new List<Image>();
        RectTransform cardStrip;
        Button speedBtn;
        float camBottom;

        float BattleScale => (Save.D.speed2 && Meta.Unlocked("speed2") ? 2f : 1f) * Game.DevSpeed;
        public float ReadyBottom => Db.WallY - 0.4f - (PanelH + Game.I.SafeBottom) * Game.I.TilesPerUnit;
        public float BattleBottom => -8.6f - Game.I.SafeBottom * Game.I.TilesPerUnit;

        /// The camp was cleared before this run: the home screen comes back to it, not to the current camp.
        [System.NonSerialized] public bool replay;

        // ------------------------------------------------------------------ lifecycle
        public void Begin(int campIndex)
        {
            var camp = Db.Camp(campIndex);
            run = new RunState(camp, Save.D.deck, System.Environment.TickCount);
            replay = Meta.CampCleared(campIndex);
            run.tutorial = campIndex == 1 && !Save.HasFlag("ftue_done");
            BuildWorld();
            BuildHud();
            BuildSlotPanel();
            FitScreen();
            run.BeginWave();
            camBottom = ReadyBottom;
            Game.I.SetCameraBottom(camBottom);
            Sfx.Music("music_slot");
            Meta.Track("run");
            EnterReady(true);
        }

        public void OnAspectChanged()
        {
            FitScreen();
            camBottom = battleBar.gameObject.activeSelf ? BattleBottom : ReadyBottom;
            Game.I.SetCameraBottom(camBottom);
        }

        /// Fit the run to the height and the safe area of the screen. The bars reach the edge of the screen, what is on them
        /// stays clear of the camera hole and the gesture bar.
        void FitScreen()
        {
            float top = Game.I.SafeTop, bottom = Game.I.SafeBottom;
            void Height(RectTransform rt, float h) => rt.sizeDelta = new Vector2(rt.sizeDelta.x, h);
            Height(topBar, BarH + top);
            cardStrip.anchoredPosition = new Vector2(cardStrip.anchoredPosition.x, -(BarH + 8f + top));
            Height(battleBar, BarH + bottom);
            Height(slotPanel, PanelH + bottom);
            Tutorial.BubbleFloor = PanelH + bottom;
            // the picture of the field ends below the top of a very tall screen: enlarge it from its lower edge. 0.2 = the shake
            float need = BattleBottom + Game.I.ViewH + 0.2f - field.transform.position.y;
            field.transform.localScale = Vector3.one * Mathf.Max(1f, need / field.sprite.bounds.size.y);
        }

        public void Dispose()
        {
            if (disposed) return;
            disposed = true;
            Tutorial.BubbleFloor = 0f;
            Time.timeScale = 1f;
            StopAllCoroutines();
            if (bview != null) { bview.Dispose(); bview = null; }
            foreach (var p in run.units) if (p.view != null) { p.view.Destroy(); p.view = null; }
            if (dragPiece != null && dragPiece.view != null) dragPiece.view.Destroy();
            if (worldRoot) Destroy(worldRoot.gameObject);
            if (hud) Destroy(hud.gameObject);
            if (overlay) Destroy(overlay.gameObject);
            if (warning) Destroy(warning.gameObject);
            var w = Game.I.world;
            for (int i = w.childCount - 1; i >= 0; i--) Destroy(w.GetChild(i).gameObject);
            var wl = Game.I.worldLayer;
            for (int i = wl.childCount - 1; i >= 0; i--) Destroy(wl.GetChild(i).gameObject);
            w.localPosition = Vector3.zero;
            Destroy(gameObject);
        }

        // ------------------------------------------------------------------ world
        void BuildWorld()
        {
            worldRoot = new GameObject("RunWorld").transform;
            worldRoot.SetParent(Game.I.world, false);
            field = WorldSprite(Art.World("Bg/Field/" + run.camp.theme, 0.5f, 0f), new Vector2(0, -10f), Z.Bg);
            field.name = "bg";
            WorldSprite(Art.World("Bg/Field/wall_" + run.camp.theme, 0.5f, 0f), new Vector2(0, Db.WallY - 0.25f), Z.Wall).name = "wall";
            // placement zone: a soft plate with a brighter rim, shown while the slot machine is open
            float x0 = Db.ZoneXMin - 0.7f, x1 = Db.ZoneXMax + 0.7f, y0 = Db.ZoneYMin - 0.35f, y1 = Db.ZoneYMax + 1.7f;
            void Mark(float cx, float cy, float w, float h, float a)
            {
                var m = WorldSprite(Art.WhiteSprite, new Vector2(cx, cy), Z.Slots);
                m.transform.localScale = new Vector3(w, h, 1);
                m.color = new Color(Pal.Cream.r, Pal.Cream.g, Pal.Cream.b, a);
                zoneMarks.Add(m); zoneAlpha.Add(a);
            }
            Mark((x0 + x1) / 2, (y0 + y1) / 2, x1 - x0, y1 - y0, 0.08f);
            foreach (int sx in new[] { -1, 1 })
                foreach (int sy in new[] { -1, 1 })
                {
                    float x = sx < 0 ? x0 : x1, y = sy < 0 ? y0 : y1;
                    Mark(x - sx * 0.32f, y, 0.72f, 0.08f, 0.9f);
                    Mark(x, y - sy * 0.32f, 0.08f, 0.72f, 0.9f);
                }
        }

        SpriteRenderer WorldSprite(Sprite s, Vector2 pos, int order)
        {
            var go = new GameObject("spr");
            go.transform.SetParent(worldRoot, false);
            go.transform.position = pos;
            var sr = go.AddComponent<SpriteRenderer>();
            sr.Set(s); sr.sortingOrder = order;
            return sr;
        }

        // ------------------------------------------------------------------ hud
        void BuildHud()
        {
            hud = UI.Rect(Game.I.screenLayer, "RunHud").Fill();
            hud.gameObject.AddComponent<FieldSkin>();
            var input = UI.Solid(hud, new Color(0, 0, 0, 0), true, "boardInput").Fill();
            input.gameObject.AddComponent<BoardInput>().run = this;

            // top bar
            var tb = UI.Panel(hud, "panel_dark", true, "top");
            topBar = tb.RT(); tb.TopBar(0, BarH);
            var row = UI.Rect(topBar, "row").BottomBar(0, BarH);      // the lower part of the bar, below a notch
            var pause = UI.Btn(row, "btn_blue", null, OpenPause);
            pause.TL(16, 22, 104, 104);
            UI.Icon(pause.transform, "pause", 56).C(0, 4, 56, 56);
            waveLabel = UI.Label(row, "", 4, Pal.Cream, TextAnchor.MiddleCenter, true, true).TC(-60, 10, 600, 60);
            var pipRow = UI.Rect(row, "pips").TC(-60, 78, 600, 50);
            int n = run.camp.waves;
            float step = Mathf.Min(40f, 580f / n);
            for (int w = 1; w <= n; w++)
            {
                var t = Db.TypeOfWave(run.camp, w);
                Image im;
                if (t == WaveType.Normal)
                {
                    im = UI.Img(pipRow, Art.UI("Field/wave_pin", 0), false, "pip");
                    im.C((w - (n + 1) / 2f) * step, 0, step - 6, step - 6);
                }
                else { im = UI.Icon(pipRow, t == WaveType.Boss ? "skull_boss" : "skull_elite", step + 6); im.C((w - (n + 1) / 2f) * step, 0, step + 6, step + 6); }
                pips.Add(im);
            }
            // the hearts of the run, lost from the right
            float beat = Mathf.Min(76f, 290f / run.maxHearts);
            for (int i = 0; i < run.maxHearts; i++)
                hearts.Add(UI.Icon(row, "heart", 64).TR(18 + (run.maxHearts - 1 - i) * beat, 8, 64, 64));
            // the two purses of the run: gold for spins, Essence for card rerolls
            UI.Icon(row, "gold", 48).TR(254, 77, 48, 48);
            gemLabel = UI.Label(row, "0", 4, Pal.Yellow, TextAnchor.MiddleLeft, true, true).TR(250 - GoldW, 76, GoldW, 50);
            gemLabel.wrap = false;
            UI.Icon(row, "essence", 48).TR(24 + EssenceW, 77, 48, 48);
            essenceLabel = UI.Label(row, "0", 4, Pal.Essence, TextAnchor.MiddleLeft, true, true).TR(20, 76, EssenceW, 50);
            essenceLabel.wrap = false;

            // owned roguelike cards
            cardStrip = UI.Rect(hud, "cards").TopBar(BarH + 8, 70, 12, 12);

            // battle bar
            var bb = UI.Panel(hud, "panel_dark", true, "battleBar");
            battleBar = bb.RT(); bb.BottomBar(0, BarH);
            var low = UI.Rect(battleBar, "row").TopBar(0, BarH);
            battleInfo = UI.Label(low, "", 3, Pal.Cream, TextAnchor.MiddleLeft, true, true).Fill(30, 10, 320, 10);
            speedBtn = UI.Btn(low, "btn_yellow", "x1", ToggleSpeed, 4);
            speedBtn.BR(20, 20, 260, 110);
            battleBar.gameObject.SetActive(false);
            RefreshHud();
        }

        void RefreshHud()
        {
            waveLabel.text = "Camp " + run.camp.index + "  -  Wave " + run.wave + "/" + run.camp.waves;
            for (int i = 0; i < pips.Count; i++)
            {
                int w = i + 1;
                var t = Db.TypeOfWave(run.camp, w);
                Color c;
                if (w < run.wave) c = t == WaveType.Normal ? Pal.Green : new Color(0.5f, 1f, 0.5f);
                else if (w == run.wave) c = t == WaveType.Normal ? Pal.Yellow : Color.white;
                else c = t == WaveType.Normal ? Pal.Slate : new Color(0.6f, 0.6f, 0.7f);
                pips[i].color = c;
                pips[i].transform.localScale = Vector3.one * (w == run.wave ? 1.25f : 1f);
            }
            for (int i = 0; i < hearts.Count; i++) hearts[i].color = i < run.hearts ? Color.white : LostHeart;
            RefreshPurse();
            if (speedBtn)
            {
                bool unlocked = Meta.Unlocked("speed2");
                speedBtn.SetText(!unlocked ? "LOCKED" : Save.D.speed2 ? "x2" : "x1");
            }
        }

        static readonly Color LostHeart = new Color(0.22f, 0.2f, 0.32f, 0.9f);

        /// The heart that was just lost jumps once and goes dark.
        void LoseHeart()
        {
            RefreshHud();
            if (run.hearts >= hearts.Count) return;
            var im = hearts[run.hearts];
            Tw.To(im, 0.6f, k =>
            {
                im.transform.localScale = Vector3.one * (1f + 0.7f * Mathf.Sin(k * Mathf.PI));
                im.color = Color.Lerp(Color.white, LostHeart, Mathf.Clamp01(k * 2f - 1f));
            });
        }

        const float GoldW = 106f, EssenceW = 70f;      // room for the numbers of the two purses

        void RefreshPurse()
        {
            Purse(gemLabel, run.gold, GoldW);
            Purse(essenceLabel, run.essence, EssenceW);
        }

        /// A number that would leave the bar gets a smaller font.
        static void Purse(PixelLabel l, int amount, float room)
        {
            l.text = amount.ToString();
            l.scale = 4;
            while (l.scale > 2 && l.PreferredWidth() > room) l.scale--;
        }

        void RefreshCardStrip()
        {
            for (int i = cardStrip.childCount - 1; i >= 0; i--) Destroy(cardStrip.GetChild(i).gameObject);
            int n = run.cards.Count;
            // two columns over the tree borders (left first, then right) so the cards never cover the board
            for (int i = 0; i < n && i < 18; i++)
            {
                var c = run.cards[i];
                var b = UI.Btn(cardStrip, OfferArt(c.def.rarity, "tile_"), null, () => ShowOwnedCards(c.def));
                b.GetComponent<PressFx>().sfx = null;
                b.TL(i < 9 ? 0 : 1080 - 24 - 70, (i % 9) * 74, 70, 70);
                UI.Img(b.transform, Relic(c.def, true)).C(0, 3, 60, 60);
                RarityMarks(b.transform, c.def.rarity, 13, 56, 6);
            }
        }

        void ToggleSpeed()
        {
            if (!Meta.Unlocked("speed2")) { UI.Toast("x2 speed unlocks after Camp " + Meta.UnlockCamp("speed2")); return; }
            Save.D.speed2 = !Save.D.speed2; Save.Write();
            if (phase == RunPhase.Battle) Time.timeScale = BattleScale;
            RefreshHud();
        }

        // ------------------------------------------------------------------ phases
        void EnterReady(bool first)
        {
            phase = RunPhase.Ready;
            Time.timeScale = 1f;
            marksTarget = 1f;
            battleBar.gameObject.SetActive(false);
            slotPanel.gameObject.SetActive(true);
            if (!first)
            {
                Tw.Move(slotPanel, new Vector2(0, 0), 0.35f);
                TweenCamera(ReadyBottom, 0.35f);
                Sfx.Music("music_slot");
            }
            bombMode = false;
            RefreshHud(); RefreshCardStrip(); RefreshBoard(); RefreshSlotUI(true);
            string income = "+" + run.lastIncome + " gold";
            bool stamp = run.Has("slot_ban_stamp");
            // at once, before the player can spin
            void Go()
            {
                if (stamp) PickHeroPopup("ROYAL STAMP", "Its symbol shows up 10% more often this wave", h => run.stampedHero = h, TutorialOnReady);
                else TutorialOnReady();
            }
            if (run.WaveKind == WaveType.Boss) { BossWarning(Go); return; }
            Banner("WAVE " + run.wave, run.WaveKind == WaveType.Elite ? "ELITE enemy  " + income : income, run.WaveKind == WaveType.Normal ? Pal.Cream : Pal.Red, stamp ? 430 : 260);      // above the Royal Stamp popup
            Go();
        }

        /// Pick one of the 5 deck heroes (Royal Stamp, Old Crown, Royal Contract). onClose without a pick = no hero.
        void PickHeroPopup(string title, string text, System.Action<int> onPick, System.Action onDone = null)
        {
            var p = new Popup(title, 980, 500, true);
            p.onClose = onDone;
            UI.Label(p.body, text, 3, Pal.Cream, TextAnchor.MiddleCenter).TC(0, 10, 880, 60);
            for (int i = 0; i < 5; i++)
            {
                int h = i;
                var b = UI.Btn(p.body, "btn_green", null, () => { onPick(h); Sfx.Play("card_pick"); p.Close(); RefreshSlotUI(); });
                b.TC((i - 2) * 178, 110, 164, 164);
                UI.Img(b.transform, Art.Symbol(run.deck[h])).C(0, 8, 144, 144);
                var n = UI.Label(p.body, run.deck[h].name, 2, Color.white, TextAnchor.MiddleCenter, true, true);
                n.wrap = false; n.TC((i - 2) * 178, 290, 176, 40);
            }
        }

        void TweenCamera(float toBottom, float dur)
        {
            float from = Game.I.CameraBottom;
            camBottom = toBottom;
            Tw.To(this, dur, k => Game.I.SetCameraBottom(Mathf.Lerp(from, toBottom, k)), Tw.InOut);
        }

        public void StartBattle()
        {
            if (phase != RunPhase.Ready || spinning) return;
            if (lab) { UI.Toast("No battles in the card test"); return; }
            if (run.units.Count == 0) { UI.Toast("You need at least 1 hero on the field!"); Sfx.Play("error"); return; }
            if (run.tutorial && tutStep < TutFreeSpins && run.wave == 1) return;
            if (NextPick() != null) { ShowEvolve(); return; }   // tapped BATTLE before the popup came up
            Tutorial.Clear();
            CancelDrag();
            bombMode = false; run.x2Armed = false;
            phase = RunPhase.Busy;
            marksTarget = 0f;
            foreach (var p in run.units) if (p.view != null) p.view.pulse = 0;
            Tw.Move(slotPanel, new Vector2(0, -PanelH - Game.I.SafeBottom - 40), 0.35f, null, () => slotPanel.gameObject.SetActive(false));
            TweenCamera(BattleBottom, 0.4f);
            Sfx.Play("battle_start"); Sfx.Music("music_battle");
            battleBar.gameObject.SetActive(true);
            // a taller screen shows more of the road: the enemies then enter further up, always right below the top bar
            float entry = Mathf.Max(0f, BattleBottom + Game.I.ViewH - (BarH + Game.I.SafeTop) * Game.I.TilesPerUnit - Db.ViewTop);
            sim = new BattleSim(run, false, entry);
            bview = new BattleView(sim);
            bview.onWallHit = heart =>
            {
                shakeT = 0.25f;
                if (!heart) return;
                Fx.Text(new Vector2(0, Db.WallY + 2.6f), "-1 HEART", Pal.Red, 5);
                LoseHeart();
            };
            sim.onBossBlow = u => shakeT = Mathf.Max(shakeT, 0.14f);
            sim.onRush = () => Banner("HEROES DOWN!", "Enemies rush the wall", Pal.Red);
            sim.onSuddenDeath = () => Banner("SUDDEN DEATH", "Damage x" + sim.rules.suddenDeathDmgMult.ToString("0.##", System.Globalization.CultureInfo.InvariantCulture), Pal.Orange);
            Tw.Delay(0.4f, () =>
            {
                if (disposed || phase != RunPhase.Busy) return;      // the run ended from the pause menu
                phase = RunPhase.Battle;
                Time.timeScale = BattleScale;
                TutorialOnBattle();
            });
        }

        void Update()
        {
            if (disposed) return;
            float dt = Time.deltaTime;
            TickEvolve(); StepMasks();
            // slot markers fade
            float glow = dragging ? 1f : 0f;
            if (!Mathf.Approximately(marksAlpha, marksTarget) || !Mathf.Approximately(marksGlow, glow))
            {
                marksAlpha = Mathf.MoveTowards(marksAlpha, marksTarget, Time.unscaledDeltaTime * 4f);
                marksGlow = Mathf.MoveTowards(marksGlow, glow, Time.unscaledDeltaTime * 6f);
                for (int i = 0; i < zoneMarks.Count; i++) { var c = zoneMarks[i].color; c.a = Mathf.Min(1f, zoneAlpha[i] * (1f + 1.5f * marksGlow)) * marksAlpha; zoneMarks[i].color = c; }
            }
            if (shakeT > 0 && Tw.Dt > 0)
            {
                shakeT -= Tw.Dt;
                Game.I.world.localPosition = shakeT > 0 ? new Vector3(Random.Range(-0.12f, 0.12f), Random.Range(-0.12f, 0.12f), 0) : Vector3.zero;
            }
            if (phase == RunPhase.Battle && sim != null)
            {
                float sdt = dt * sim.SpeedMult;
                int steps = Mathf.Max(1, Mathf.CeilToInt(sdt / 0.034f));
                for (int i = 0; i < steps && !sim.finished; i++) sim.Step(sdt / steps);
                bview.Tick(dt);
                battleInfo.text = "Enemies left: " + sim.EnemiesLeft + "\n" + "Group " + sim.GroupsOut + "/" + sim.Groups + "   " + Mathf.FloorToInt(sim.time) + "s" + (sim.suddenDeath ? "  SUDDEN DEATH" : sim.SpeedMult > 1f ? "  speed up" : "");
                if (sim.finished) EndWave();
            }
            else
            {
                if (bview != null) bview.Tick(dt);
                foreach (var p in run.units)
                    if (p.view != null && p.view.unit == null) p.view.TickIdle(Tw.Dt);
            }
        }

        const float WaveEndWait = 1.1f;
        const float CheerTime = 1.4f, LastCheerTime = 2.4f;      // the heroes celebrate this long before the banner / before the result of the run
        bool cheering;      // the last wave is won: the team goes on celebrating behind the result

        void EndWave()
        {
            phase = RunPhase.WaveEnd;
            Time.timeScale = 1f;
            bool overrun = sim.overrun, lost = run.Lost(overrun);
            bool heroesDown = sim.AliveHeroes == 0;
            sim.ApplyEndOfWave();
            Meta.Track("kill", sim.killed);
            RefreshHud();
            // the battle view keeps ticking (death fades, idle heroes) while the last effects play out
            bview.EndBattle();
            bool last = !lost && run.wave >= run.camp.waves;
            float cheer = lost || overrun || heroesDown ? 0f : last ? LastCheerTime : CheerTime;
            if (cheer > 0f) bview.Cheer();
            cheering = last;
            var oldView = bview;
            if (!last) Tw.Delay(cheer + WaveEndWait + 0.2f, () => { if (bview == oldView) bview = null; oldView.Dispose(); });

            if (lost)
            {
                Sfx.Play("defeat");
                Tw.Delay(0.9f, () => { if (!disposed) ShowResult(false); });
                return;
            }
            run.goldEarned += Db.WaveGold(run.camp, run.wave);      // camp reward, paid out on the result screen
            int stored = run.chalice;
            int ess = run.WinBattle(sim.time);
            Meta.Track("wave");
            if (!overrun) Sfx.Play("wave_clear");
            if (last)
            {   // the run ends where the heroes stand
                RefreshPurse();
                Tw.Delay(Mathf.Max(cheer, WaveEndWait), () => { if (!disposed && phase == RunPhase.WaveEnd) ShowResult(true); });
                return;
            }
            void Clear() { RefreshPurse(); WaveEndBanner(overrun, ess, stored); }
            if (cheer <= 0f) Clear();
            else Tw.Delay(cheer, () => { if (!disposed && phase == RunPhase.WaveEnd) Clear(); });
            // wait for the banner, then heroes teleport home, revived and healed
            Tw.Delay(cheer + WaveEndWait, () =>
            {
                if (disposed || phase != RunPhase.WaveEnd) return;
                Sfx.Play("summon", 0.6f);
                foreach (var p in run.units)
                {
                    if (p.view == null) continue;
                    var v = p.view;
                    Vector2 from = v.Pos, to = p.pos;
                    bool wasDead = v.unit != null && v.unit.dead;
                    v.ResetLook();
                    if (!wasDead && (from - to).sqrMagnitude > 0.01f) Fx.Play("smoke_poof", from + new Vector2(0, 0.5f), 0.8f);
                    v.SetPos(to);
                    Fx.Play("summon_beam", to, 0.8f);      // its pivot is the ground contact: play it on the feet
                }
            });
            Tw.Delay(cheer + WaveEndWait + 0.75f, () =>
            {
                if (disposed || phase != RunPhase.WaveEnd) return;   // the run ended from the pause menu
                ShowCards(run.WaveKind != WaveType.Normal);
            });
        }

        void WaveEndBanner(bool overrun, int ess, int stored)
        {
            string sub = (ess > 0 ? "+" + ess + " Essence" : "") + (stored > 0 ? "   Chalice +" + stored + " gold" : "");
            if (overrun) sub = run.hearts + (run.hearts == 1 ? " heart left" : " hearts left") + "   " + sub;
            Banner(overrun ? "WAVE LOST" : "WAVE CLEAR!", sub, overrun ? Pal.Red : Pal.Gold);
        }

        void NextWave()
        {
            run.NextWave();
            EnterReady(false);
        }

        // ------------------------------------------------------------------ boss warning
        RectTransform warning;
        const float WarnTime = 2.6f;
        static Texture2D hazardTex;

        /// Slanted black and yellow stripes that repeat sideways.
        static Texture2D Hazard()
        {
            if (hazardTex) return hazardTex;
            const int n = 64;
            hazardTex = new Texture2D(n, n, TextureFormat.RGBA32, false) { wrapMode = TextureWrapMode.Repeat, filterMode = FilterMode.Bilinear, hideFlags = HideFlags.DontSave };
            var px = new Color[n * n];
            for (int y = 0; y < n; y++)
                for (int x = 0; x < n; x++)
                {
                    float d = Mathf.Repeat(x + y + 0.5f, n), edge = Mathf.Min(Mathf.Abs(d - n / 2f), Mathf.Min(d, n - d));      // one pixel of blend at each edge
                    float k = Mathf.Clamp01(0.5f + (d < n / 2f ? edge : -edge));
                    px[y * n + x] = Color.Lerp(Pal.Ink, Pal.Gold, k);
                }
            hazardTex.SetPixels(px); hazardTex.Apply();
            return hazardTex;
        }

        /// Before the wave of a boss: a red alarm over the whole screen shows who is coming. It takes all taps until it is over, then done runs.
        void BossWarning(System.Action done)
        {
            EnemyDef boss = null;
            foreach (var g in Db.WaveGroups(run.camp, run.wave)) foreach (var e in g) if (boss == null && e.IsBoss) boss = e;
            if (boss == null) { done?.Invoke(); return; }
            var root = UI.Rect(Game.I.topLayer, "bossWarning").Fill();
            warning = root;
            root.gameObject.AddComponent<FieldSkin>();
            var cg = root.gameObject.AddComponent<CanvasGroup>();
            UI.Solid(root, new Color(0.05f, 0.04f, 0.1f, 0.6f), true, "dim").Fill();
            var alarm = UI.Solid(root, Color.clear, false, "alarm").Fill();
            const float w = 1240f, h = 440f, strip = 56f;
            var band = UI.Rect(root, "band").C(0, 200, w, h);
            band.localRotation = Quaternion.Euler(0, 0, 3f);
            UI.Solid(band, Pal.Ink, false, "rim").Fill(0, -8, 0, -8);
            UI.Solid(band, Art.Hex("7d1f35"), false, "plate").Fill();
            var stripes = new RawImage[2];
            for (int i = 0; i < 2; i++)
            {
                var s = UI.Rect(band, "stripes").gameObject.AddComponent<RawImage>();
                s.texture = Hazard(); s.raycastTarget = false;
                if (i == 0) s.TC(0, 0, w, strip); else s.BC(0, 0, w, strip);
                UI.Solid(band, Pal.Ink, false, "line").C(0, (i == 0 ? 1 : -1) * (h / 2f - strip - 4f), w, 8);
                stripes[i] = s;
            }
            var face = MetaUi.Portrait(band, boss.sprite, 400f, true).Pin(0.5f, 0.5f);
            var word = UI.Label(band, "WARNING!", 8, Pal.Yellow, TextAnchor.MiddleCenter, true, true);
            word.wrap = false; while (word.scale > 4 && word.PreferredWidth() > 580f) word.scale--;
            word.C(190, 74, 600, 130);
            var name = UI.Label(band, boss.name, 5, Color.white, TextAnchor.MiddleCenter, true, true);
            name.wrap = false; while (name.scale > 3 && name.PreferredWidth() > 580f) name.scale--;
            name.C(190, -24, 600, 70);
            var sub = UI.Label(band, "Boss wave " + run.wave, 3, Pal.Cream, TextAnchor.MiddleCenter, false, true);
            sub.wrap = false; sub.C(190, -92, 600, 50);

            int beats = 0; bool landed = false;
            Tw.To(root, WarnTime, k =>
            {
                float t = k * WarnTime;
                float open = Tw.OutBack(Mathf.Clamp01(t / 0.25f)), leave = Mathf.Clamp01((t - (WarnTime - 0.25f)) / 0.25f);
                band.localScale = new Vector3(1f, Mathf.Max(0f, open) * (1f - leave), 1f);
                cg.alpha = Mathf.Min(1f, t / 0.1f) * (1f - leave);
                // three slow pulses of the alarm, each with its sound
                float beat = t / 0.8f;
                alarm.color = new Color(Pal.Red.r, Pal.Red.g, Pal.Red.b, 0.34f * Mathf.Pow(Mathf.Max(0f, Mathf.Sin(Mathf.Repeat(beat, 1f) * Mathf.PI)), 2f));
                if (beats < 3 && beat >= beats) { beats++; Sfx.Play("wall_hit", 0.8f); }
                word.transform.localScale = Vector3.one * (1f + 0.08f * Mathf.Sin(Mathf.Repeat(beat, 1f) * Mathf.PI));
                for (int i = 0; i < 2; i++) stripes[i].uvRect = new Rect((i == 0 ? -1f : 1f) * t * 1.2f, 0f, w / strip, 1f);
                float come = Mathf.Clamp01((t - 0.2f) / 0.4f);
                face.RT().anchoredPosition = new Vector2(Mathf.LerpUnclamped(-900f, -315f, Tw.OutBack(come)), 0f);
                if (!landed && come >= 1f) { landed = true; shakeT = Mathf.Max(shakeT, 0.25f); Sfx.Play("hit_heavy"); }
            }, null, () =>
            {
                Destroy(root.gameObject);
                if (disposed) return;
                warning = null;
                done?.Invoke();
            });
        }

        // ------------------------------------------------------------------ banner
        void Banner(string title, string sub, Color color, float y = 260)
        {
            var root = UI.Rect(Game.I.topLayer, "banner");
            root.C(0, y, 1080, 220);
            root.gameObject.AddComponent<FieldSkin>();
            UI.Panel(root, "panel_dark", false, "bannerPlate").Fill(18, 0, 18, 0);
            UI.Icon(root, "flag_" + run.camp.theme, 84).LC(48, 0, 84, 102);
            UI.Icon(root, "flag_" + run.camp.theme, 84).RC(48, 0, 84, 102);
            var t = UI.Label(root, title, 7, color, TextAnchor.MiddleCenter, true, true);
            t.wrap = false; if (t.PreferredWidth() > 780) t.scale = 5;
            t.C(0, 36, 790, 110);
            var s = UI.Label(root, sub, 3, Color.white, TextAnchor.MiddleCenter, false, true);
            s.wrap = false; if (s.PreferredWidth() > 780) s.scale = 2;
            s.C(0, -56, 790, 50);
            var cg = root.gameObject.AddComponent<CanvasGroup>(); cg.blocksRaycasts = false;
            Tw.To(root, 1.3f, k =>
            {
                cg.alpha = k < 0.12f ? k / 0.12f : k > 0.8f ? (1 - k) / 0.2f : 1f;
                root.localScale = new Vector3(1, k < 0.12f ? Mathf.Lerp(0.3f, 1f, k / 0.12f) : 1f, 1);
            }, null, () => Destroy(root.gameObject));
        }
    }
}
