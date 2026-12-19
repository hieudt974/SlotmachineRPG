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
        public void OnPointerDown(PointerEventData e) { run.BoardDown(e.position); }
        public void OnDrag(PointerEventData e) { run.BoardDrag(e.position); }
        public void OnPointerUp(PointerEventData e) { run.BoardUp(e.position); }
    }

    /// One campaign run: Ready (slot machine) -> Battle -> Card pick, wave after wave.
    public partial class RunController : MonoBehaviour
    {
        public const float PanelH = 860f;
        public RunState run;
        public RunPhase phase = RunPhase.Busy;
        public BattleSim sim;
        BattleView bview;
        bool disposed;

        // world
        Transform worldRoot;
        readonly List<SpriteRenderer> slotMarks = new List<SpriteRenderer>();
        float marksAlpha = 1f, marksTarget = 1f;
        float shakeT;

        // hud
        RectTransform hud, topBar, battleBar, slotPanel;
        PixelLabel waveLabel, wallLabel, gemLabel, battleInfo, infoLabel, nudgeLabel;
        Image wallFill;
        readonly List<Image> pips = new List<Image>();
        RectTransform cardStrip;
        Button speedBtn;
        float camBottom;

        float BattleScale => (Save.D.speed2 && Meta.Unlocked("speed2") ? 2f : 1f) * Game.DevSpeed;
        public float ReadyBottom => Db.WallY - 0.4f - PanelH * Game.I.TilesPerUnit;
        public const float BattleBottom = -8.6f;

        // ------------------------------------------------------------------ lifecycle
        public void Begin(int campIndex)
        {
            var camp = Db.Camp(campIndex);
            run = new RunState(camp, Save.D.deck, System.Environment.TickCount);
            run.tutorial = campIndex == 1 && !Save.HasFlag("ftue_done");
            Tutorial.BubbleFloor = 860f;
            BuildWorld();
            BuildHud();
            BuildSlotPanel();
            run.BeginWave();
            camBottom = ReadyBottom;
            Game.I.SetCameraBottom(camBottom);
            Sfx.Music("music_slot");
            Meta.Track("run");
            EnterReady(true);
        }

        public void OnAspectChanged() { Game.I.SetCameraBottom(camBottom); }

        public void Dispose()
        {
            if (disposed) return;
            disposed = true;
            Tutorial.BubbleFloor = 0f;
            Time.timeScale = 1f;
            StopAllCoroutines();
            if (bview != null) { bview.Dispose(); bview = null; }
            foreach (var p in run.AllPieces()) if (p.view != null) { p.view.Destroy(); p.view = null; }
            if (dragPiece != null && dragPiece.view != null) dragPiece.view.Destroy();
            if (worldRoot) Destroy(worldRoot.gameObject);
            if (hud) Destroy(hud.gameObject);
            if (overlay) Destroy(overlay.gameObject);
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
            var bg = WorldSprite(Art.World("Bg/" + run.camp.theme, 0.5f, 0f), new Vector2(0, -10f), Z.Bg);
            bg.name = "bg";
            WorldSprite(Art.World("Bg/wall", 0.5f, 0f), new Vector2(0, Db.WallY - 0.25f), Z.Wall).name = "wall";
            for (int i = 0; i < Db.FieldSlots; i++)
            {
                var p = RunState.SlotPos(new Loc(false, i));
                var m = WorldSprite(Art.World("UI/field_slot"), p + new Vector2(0, 0.45f), Z.Slots);
                m.transform.localScale = Vector3.one * 1.35f;
                slotMarks.Add(m);
            }
            for (int i = 0; i < Db.BenchSlots; i++)
            {
                var p = RunState.SlotPos(new Loc(true, i));
                var m = WorldSprite(Art.World("UI/bench_slot"), p + new Vector2(0, 0.5f), Z.Slots);
                slotMarks.Add(m);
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
            var input = UI.Solid(hud, new Color(0, 0, 0, 0), true, "boardInput").Fill();
            input.gameObject.AddComponent<BoardInput>().run = this;

            // top bar
            var tb = UI.Panel(hud, "panel_dark", true, "top");
            topBar = tb.RT(); tb.TopBar(0, 150);
            var pause = UI.Btn(topBar, "btn_blue", null, OpenPause);
            pause.TL(16, 22, 104, 104);
            UI.Icon(pause.transform, "pause", 56).C(0, 4, 56, 56);
            waveLabel = UI.Label(topBar, "", 4, Pal.Cream, TextAnchor.MiddleCenter, true, true).TC(-60, 10, 600, 60);
            var pipRow = UI.Rect(topBar, "pips").TC(-60, 78, 600, 50);
            int n = run.camp.waves;
            float step = Mathf.Min(40f, 580f / n);
            for (int w = 1; w <= n; w++)
            {
                var t = Db.TypeOfWave(run.camp, w);
                Image im;
                if (t == WaveType.Normal) { im = UI.Solid(pipRow, Pal.Slate, false, "pip"); im.C((w - (n + 1) / 2f) * step, 0, step - 10, step - 10); }
                else { im = UI.Icon(pipRow, t == WaveType.Boss ? "skull_boss" : "skull_elite", step + 6); im.C((w - (n + 1) / 2f) * step, 0, step + 6, step + 6); }
                pips.Add(im);
            }
            UI.Icon(topBar, "wall", 64).TR(246, 14, 64, 64);
            var wf = UI.Bar(topBar, Pal.Green, out var barRoot);
            wallFill = wf; barRoot.TR(16, 22, 224, 48);
            wallLabel = UI.Label(barRoot, "", 2, Color.white, TextAnchor.MiddleCenter, true, true).Fill();
            UI.Icon(topBar, "gem", 52).TR(246, 86, 52, 52);
            gemLabel = UI.Label(topBar, "0", 4, Pal.Cyan, TextAnchor.MiddleLeft, true, true).TR(16, 84, 224, 56);

            // owned roguelike cards
            cardStrip = UI.Rect(hud, "cards").TopBar(158, 70, 12, 12);

            // battle bar
            var bb = UI.Panel(hud, "panel_dark", true, "battleBar");
            battleBar = bb.RT(); bb.BottomBar(0, 150);
            battleInfo = UI.Label(battleBar, "", 3, Pal.Cream, TextAnchor.MiddleLeft, true, true).Fill(30, 10, 320, 10);
            speedBtn = UI.Btn(battleBar, "btn_yellow", "x1", ToggleSpeed, 4);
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
            UI.SetBar(wallFill, run.wallHp / (float)Db.WallHp);
            wallFill.color = run.wallHp > 500 ? Pal.Green : run.wallHp > 250 ? Pal.Gold : Pal.Red;
            wallLabel.text = run.wallHp + "/" + Db.WallHp;
            gemLabel.text = run.gems.ToString();
            if (speedBtn)
            {
                bool unlocked = Meta.Unlocked("speed2");
                speedBtn.SetText(!unlocked ? "LOCKED" : Save.D.speed2 ? "x2" : "x1");
            }
        }

        void RefreshCardStrip()
        {
            for (int i = cardStrip.childCount - 1; i >= 0; i--) Destroy(cardStrip.GetChild(i).gameObject);
            int n = run.cards.Count;
            // two columns over the tree borders (left first, then right) so the cards never cover the board
            for (int i = 0; i < n && i < 18; i++)
            {
                var c = run.cards[i];
                var b = UI.Btn(cardStrip, c.def.rarity == Rarity.Legendary ? "btn_yellow" : c.def.rarity == Rarity.Epic ? "btn_blue" : "btn_grey", null, ShowOwnedCards);
                b.GetComponent<PressFx>().sfx = null;
                b.TL(i < 9 ? 0 : 1080 - 24 - 70, (i % 9) * 74, 70, 70);
                var ic = UI.Img(b.transform, Art.Card(c.def.id)); ic.C(0, 3, 50, 50);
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
            infoLabel.text = "";
            RefreshHud(); RefreshCardStrip(); RefreshBoard(); RefreshSlotUI(true);
            Banner("WAVE " + run.wave, run.WaveKind == WaveType.Boss ? "BOSS!" : run.WaveKind == WaveType.Elite ? "ELITE enemies" : "+" + WaveGemsNow() + " gem", run.WaveKind == WaveType.Normal ? Pal.Cream : Pal.Red);
            TutorialOnReady();
        }

        int WaveGemsNow()
        {
            int g = Db.WaveGems(run.camp, run.wave);
            return run.Has("rlt_lucky_purse") ? Mathf.RoundToInt(g * 1.25f) : g;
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
            if (run.FieldCount == 0) { UI.Toast("You need at least 1 hero on the field!"); Sfx.Play("error"); return; }
            if (run.tutorial && tutStep < TutFreeSpins && run.wave == 1) return;
            Tutorial.Clear();
            CancelDrag();
            phase = RunPhase.Busy;
            marksTarget = 0f;
            foreach (var p in run.AllPieces()) if (p.view != null) p.view.pulse = 0;
            Tw.Move(slotPanel, new Vector2(0, -PanelH - 40), 0.35f, null, () => slotPanel.gameObject.SetActive(false));
            TweenCamera(BattleBottom, 0.4f);
            Sfx.Play("battle_start"); Sfx.Music("music_battle");
            battleBar.gameObject.SetActive(true);
            sim = new BattleSim(run);
            bview = new BattleView(sim);
            bview.onWallHit = d =>
            {
                shakeT = 0.25f;
                Fx.Text(new Vector2(0, Db.WallY + 2.6f), "-" + Mathf.RoundToInt(d), Pal.Red, 4);
                RefreshHud();
            };
            sim.onRush = () => Banner("HEROES DOWN!", "Enemies rush the wall", Pal.Red);
            sim.onOvertime = () => Banner("OVERTIME", "Damage x3", Pal.Orange);
            Tw.Delay(0.4f, () =>
            {
                if (disposed) return;
                phase = RunPhase.Battle;
                Time.timeScale = BattleScale;
                TutorialOnBattle();
            });
        }

        void Update()
        {
            if (disposed) return;
            float dt = Time.deltaTime;
            // slot markers fade
            if (!Mathf.Approximately(marksAlpha, marksTarget))
            {
                marksAlpha = Mathf.MoveTowards(marksAlpha, marksTarget, Time.unscaledDeltaTime * 4f);
                foreach (var m in slotMarks) m.color = new Color(1, 1, 1, marksAlpha);
            }
            if (shakeT > 0)
            {
                shakeT -= Time.unscaledDeltaTime;
                Game.I.world.localPosition = shakeT > 0 ? new Vector3(Random.Range(-0.12f, 0.12f), Random.Range(-0.12f, 0.12f), 0) : Vector3.zero;
            }
            if (phase == RunPhase.Battle && sim != null)
            {
                float sdt = dt * sim.SpeedMult;
                int steps = Mathf.Max(1, Mathf.CeilToInt(sdt / 0.034f));
                for (int i = 0; i < steps && !sim.finished; i++) sim.Step(sdt / steps);
                bview.Tick(dt);
                foreach (var p in run.bench) if (p != null && p.view != null) p.view.TickIdle(dt);
                battleInfo.text = "Enemies left: " + sim.EnemiesLeft + "\n" + Mathf.FloorToInt(sim.time) + "s" + (sim.overtime ? "  OVERTIME" : sim.SpeedMult > 1f ? "  speed up" : "");
                if (sim.finished) EndWave();
            }
            else
            {
                if (bview != null) bview.Tick(dt);
                foreach (var p in run.AllPieces())
                    if (p.view != null && p.view.unit == null) p.view.TickIdle(Time.unscaledDeltaTime);
            }
        }

        const float WaveEndWait = 1.1f;

        void EndWave()
        {
            phase = RunPhase.WaveEnd;
            Time.timeScale = 1f;
            bool lost = run.wallHp <= 0;
            bool heroesDown = sim.AliveHeroes == 0;
            sim.ApplyEndOfWave();
            if (run.WaveKind != WaveType.Normal) run.elitesSeen++;
            Meta.Track("kill", sim.killed);
            RefreshHud();
            // the battle view keeps ticking (death fades, idle heroes) while the last effects play out
            bview.EndBattle();
            var oldView = bview;
            Tw.Delay(WaveEndWait + 0.2f, () => { if (bview == oldView) bview = null; oldView.Dispose(); });

            if (lost)
            {
                Sfx.Play("defeat");
                Tw.Delay(0.9f, () => { if (!disposed) ShowResult(false); });
                return;
            }
            int gold = Db.WaveGold(run.camp, run.wave);
            if (run.Has("rlt_golden_lever")) gold = Mathf.RoundToInt(gold * 1.25f);
            run.goldEarned += gold;
            run.wavesCleared = run.wave;
            run.OnWaveCleared();
            Meta.Track("wave");
            Sfx.Play("wave_clear");
            Banner(heroesDown ? "THE WALL HOLDS" : "WAVE CLEAR!", "+" + gold + " gold", Pal.Gold);
            // wait for the effects to finish, then heroes teleport home, revived and healed
            Tw.Delay(WaveEndWait, () =>
            {
                if (disposed) return;
                Sfx.Play("summon", 0.6f);
                for (int i = 0; i < run.field.Length; i++)
                {
                    var p = run.field[i];
                    if (p == null || p.view == null) continue;
                    var v = p.view;
                    Vector2 from = v.Pos, to = RunState.SlotPos(new Loc(false, i));
                    bool wasDead = v.unit != null && v.unit.dead;
                    v.ResetLook();
                    if (!wasDead && (from - to).sqrMagnitude > 0.01f) Fx.Play("smoke_poof", from + new Vector2(0, 0.5f), 0.8f);
                    v.SetPos(to);
                    Fx.Play("summon_beam", to + new Vector2(0, 0.6f), 0.8f);
                }
            });
            bool last = run.wave >= run.camp.waves;
            Tw.Delay(WaveEndWait + 0.75f, () =>
            {
                if (disposed) return;
                if (last) ShowResult(true); else ShowCards(run.WaveKind != WaveType.Normal);
            });
        }

        void NextWave()
        {
            run.wave++;
            run.BeginWave();
            EnterReady(false);
        }

        // ------------------------------------------------------------------ banner
        void Banner(string title, string sub, Color color)
        {
            var root = UI.Rect(Game.I.topLayer, "banner");
            root.C(0, 260, 1080, 220);
            UI.Solid(root, new Color(0.05f, 0.04f, 0.1f, 0.7f)).Fill();
            var t = UI.Label(root, title, 7, color, TextAnchor.MiddleCenter, true, true);
            t.wrap = false; t.C(0, 36, 1040, 110);
            var s = UI.Label(root, sub, 3, Color.white, TextAnchor.MiddleCenter, false, true);
            s.wrap = false; s.C(0, -56, 1040, 50);
            var cg = root.gameObject.AddComponent<CanvasGroup>(); cg.blocksRaycasts = false;
            Tw.To(root, 1.3f, k =>
            {
                cg.alpha = k < 0.12f ? k / 0.12f : k > 0.8f ? (1 - k) / 0.2f : 1f;
                root.localScale = new Vector3(1, k < 0.12f ? Mathf.Lerp(0.3f, 1f, k / 0.12f) : 1f, 1);
            }, null, () => Destroy(root.gameObject));
        }
    }
}
