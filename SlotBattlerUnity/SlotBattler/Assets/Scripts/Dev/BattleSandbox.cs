using System.Collections.Generic;
using UnityEngine;
using UnityEngine.EventSystems;
using UnityEngine.UI;

namespace SB
{
    /// Battle test scene (Assets/Scenes/BattleTest.unity, menu SlotBattler > Open battle test scene).
    /// Put any heroes on the field, spawn any enemies, and watch the real BattleSim / BattleView play them:
    /// tap a hero button to place it, tap a hero on the field to remove it, tap an enemy button to queue it
    /// (or, while fighting, spawn it at once). SKILL fills every skill bar, GOD keeps heroes at full HP,
    /// DUMMY makes new enemies stand still without attacking.
    public class BattleSandbox : MonoBehaviour
    {
        public const string SceneName = "BattleTest";
        public static BattleSandbox I;

        const float PanelH = 770f, TopH = 230f;

        RunState run;
        BattleSim sim;
        BattleView bview;
        Transform worldRoot;
        RectTransform hud;
        PixelLabel statusLabel, logLabel, tierLabel, waveLabel, queueLabel;
        Button startBtn, godBtn, dummyBtn, speedBtn;
        readonly List<Button> heroBtns = new List<Button>();
        readonly List<EnemyDef> queue = new List<EnemyDef>();
        readonly List<string> log = new List<string>();
        int tier = Db.SkillTier, level = 1;   // tier 1 heroes have no skill yet
        bool god, dummy;
        static readonly float[] Speeds = { 1f, 2f, 0.5f, 0.25f };
        int speedIdx;
        bool Fighting => sim != null;

        public static void Begin()
        {
            var go = UI.Rect(Game.I.screenLayer, "BattleSandbox").Fill().gameObject;
            go.AddComponent<BattleSandbox>();
        }

        void Awake()
        {
            I = this;
            var camp = Db.Camp(1);
            run = new RunState(camp, new List<string>(), 12345);
            // every hero of the game in the deck, at the chosen level
            run.deck = Db.Heroes.ToArray();
            run.deckSave = new HeroSave[run.deck.Length];
            for (int i = 0; i < run.deck.Length; i++) run.deckSave[i] = new HeroSave { id = run.deck[i].id, level = level };
            run.wave = 1;
            BuildWorld();
            BuildHud();
            // the wall hides under the panel: more room for the fight
            Game.I.SetCameraBottom(Db.WallY + 1.2f - PanelH * Game.I.TilesPerUnit);
            Sfx.Music("music_battle");
            Log("Tap heroes to place them, enemies to queue them, then FIGHT.");
            Refresh();
        }

        void OnDestroy() { if (I == this) I = null; Time.timeScale = 1f; }

        // ------------------------------------------------------------------ world
        void BuildWorld()
        {
            worldRoot = new GameObject("SandboxWorld").transform;
            worldRoot.SetParent(Game.I.world, false);
            WorldSprite(Art.World("Bg/" + run.camp.theme, 0.5f, 0f), new Vector2(0, -10f), Z.Bg);
            WorldSprite(Art.World("Bg/wall", 0.5f, 0f), new Vector2(0, Db.WallY - 0.25f), Z.Wall);
            for (int i = 0; i < grid.Length; i++)
                WorldSprite(Art.World("UI/field_slot"), GridPos(i) + new Vector2(0, 0.45f), Z.Slots).transform.localScale = Vector3.one * 1.35f;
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
            hud = (RectTransform)transform;
            // empty screen area: taps on the field remove heroes
            var input = UI.Solid(hud, new Color(0, 0, 0, 0), true, "input").Fill();
            input.gameObject.AddComponent<SandboxInput>().box = this;

            var top = UI.Solid(hud, new Color(Pal.Ink.r, Pal.Ink.g, Pal.Ink.b, 0.7f), false, "top");
            top.TopBar(0, TopH);
            UI.Label(top.transform, "BATTLE TEST", 4, Pal.Gold, TextAnchor.MiddleLeft, true, true).TL(24, 10, 500, 60);
            statusLabel = UI.Label(top.transform, "", 3, Pal.Cream, TextAnchor.MiddleRight, false, true).TR(24, 10, 560, 60);
            statusLabel.wrap = false;
            logLabel = UI.Label(top.transform, "", 2, Color.white, TextAnchor.UpperLeft, false, true).TL(24, 74, 1032, 150);

            var panel = UI.Panel(hud, "panel_dark", true, "panel");
            panel.RT().BottomBar(0, PanelH);
            var p = panel.transform;

            // heroes
            UI.Label(p, "HEROES", 3, Pal.Cream, TextAnchor.MiddleLeft, true, true).TL(24, 16, 220, 50);
            UI.Btn(p, "btn_grey", "-", () => SetTier(tier - 1), 4).TL(250, 12, 70, 58);
            tierLabel = UI.Label(p, "", 3, Color.white, TextAnchor.MiddleCenter, true, true).TL(320, 16, 260, 50);
            UI.Btn(p, "btn_grey", "+", () => SetTier(tier + 1), 4).TL(580, 12, 70, 58);
            UI.Btn(p, "btn_grey", "LV-", () => SetLevel(level - 1), 3).TL(700, 12, 110, 58);
            UI.Btn(p, "btn_grey", "LV+", () => SetLevel(level + 1), 3).TL(820, 12, 110, 58);
            UI.Btn(p, "btn_red", "X", ClearHeroes, 3).TL(950, 12, 106, 58);
            for (int i = 0; i < run.deck.Length; i++)
            {
                int idx = i;
                var def = run.deck[i];
                var b = UI.Btn(p, "btn_blue", null, () => AddHero(idx));
                b.TL(24 + (i % 6) * 174, 78 + (i / 6) * 122, 166, 116);
                UI.Img(b.transform, Art.UnitIcon(def.sprite), false, "por").C(0, 12, 84, 84);
                var l = UI.Label(b.transform, def.name, 2, Color.white, TextAnchor.LowerCenter, false, true);
                l.RT().Fill(4, 8, 4, 0); l.wrap = false;
                heroBtns.Add(b);
            }

            // enemies
            float ey = 326;
            UI.Label(p, "ENEMIES", 3, Pal.Cream, TextAnchor.MiddleLeft, true, true).TL(24, ey, 220, 50);
            UI.Btn(p, "btn_grey", "-", () => SetWave(run.wave - 1), 4).TL(250, ey - 4, 70, 58);
            waveLabel = UI.Label(p, "", 3, Color.white, TextAnchor.MiddleCenter, true, true).TL(320, ey, 260, 50);
            UI.Btn(p, "btn_grey", "+", () => SetWave(run.wave + 1), 4).TL(580, ey - 4, 70, 58);
            queueLabel = UI.Label(p, "", 2, Pal.Cream, TextAnchor.MiddleLeft, false, true).TL(670, ey, 280, 50);
            UI.Btn(p, "btn_red", "X", () => { queue.Clear(); KillEnemies(); Refresh(); }, 3).TL(950, ey - 4, 106, 58);
            int n = 0;
            foreach (var e in Db.Enemies.Values)
            {
                var def = e;
                string skin = e.type == EnemyType.Boss ? "btn_yellow" : e.type == EnemyType.Elite ? "btn_red" : "btn_grey";
                var b = UI.Btn(p, skin, null, () => AddEnemy(def));
                b.TL(24 + (n % 8) * 130, ey + 64 + (n / 8) * 120, 124, 114);
                UI.Img(b.transform, Art.UnitIcon(e.sprite), false, "por").C(0, 6, 88, 88);
                n++;
            }

            // controls
            float cy = 640f;
            startBtn = UI.Btn(p, "btn_green", "FIGHT", ToggleFight, 4);
            startBtn.TL(24, cy, 290, 96);
            UI.Btn(p, "btn_yellow", "SKILL", ForceSkills, 4).TL(326, cy, 200, 96);
            godBtn = UI.Btn(p, "btn_grey", "GOD", () => { god = !god; Refresh(); }, 4);
            godBtn.TL(538, cy, 170, 96);
            dummyBtn = UI.Btn(p, "btn_grey", "DUMMY", () => { dummy = !dummy; Refresh(); }, 3);
            dummyBtn.TL(720, cy, 170, 96);
            speedBtn = UI.Btn(p, "btn_blue", "x1", CycleSpeed, 4);
            speedBtn.TL(902, cy, 154, 96);
        }

        void SetTier(int t) { tier = Mathf.Clamp(t, 1, Db.MaxTier); Refresh(); }

        void SetLevel(int l)
        {
            level = Mathf.Clamp(l, 1, 30);
            foreach (var s in run.deckSave) s.level = level;
            Refresh();
        }

        void SetWave(int w)
        {
            if (Fighting) { UI.Toast("Stop the fight to change the wave"); return; }
            run.wave = Mathf.Clamp(w, 1, run.camp.waves);
            Refresh();
        }

        void CycleSpeed()
        {
            speedIdx = (speedIdx + 1) % Speeds.Length;
            if (Fighting) Time.timeScale = Speeds[speedIdx];
            Refresh();
        }

        void Refresh()
        {
            tierLabel.text = "T" + tier + " " + Db.TierName[tier];
            waveLabel.text = "Camp 1 W" + run.wave;
            queueLabel.text = Fighting ? "spawns now" : queue.Count + " queued";
            startBtn.GetComponentInChildren<PixelLabel>().text = Fighting ? "STOP" : "FIGHT";
            startBtn.image.sprite = Art.UI(Fighting ? "btn_red" : "btn_green");
            godBtn.image.sprite = Art.UI(god ? "btn_green" : "btn_grey");
            dummyBtn.image.sprite = Art.UI(dummy ? "btn_green" : "btn_grey");
            speedBtn.GetComponentInChildren<PixelLabel>().text = "x" + Speeds[speedIdx];
            foreach (var b in heroBtns) b.interactable = !Fighting;
        }

        void Log(string s)
        {
            log.Add(s);
            while (log.Count > 5) log.RemoveAt(0);
            if (logLabel) logLabel.text = string.Join("\n", log);
        }

        // ------------------------------------------------------------------ heroes
        /// The sandbox keeps the 3x3 grid (front, middle, back row) to place its heroes.
        readonly HeroPiece[] grid = new HeroPiece[9];
        static readonly float[] GridX = { -2.5f, 0f, 2.5f };
        static Vector2 GridPos(int i) => new Vector2(GridX[i % 3], Db.RowY[i / 3]);

        public void AddHero(int deckIdx)
        {
            if (Fighting) return;
            var def = run.deck[deckIdx];
            int row = def.role == Role.Tanker ? 0 : def.role == Role.Attacker ? 1 : 2;
            int slot = -1;
            foreach (int c in new[] { 1, 0, 2 }) if (grid[row * 3 + c] == null) { slot = row * 3 + c; break; }
            if (slot < 0) for (int i = 0; i < grid.Length; i++) if (grid[i] == null) { slot = i; break; }
            if (slot < 0) { UI.Toast("Field is full: tap a hero on the field to remove it"); Sfx.Play("error"); return; }
            var p = new HeroPiece { deckIdx = deckIdx, tier = tier, pos = GridPos(slot) };
            grid[slot] = p; run.units.Add(p);
            MakeView(p, slot);
            Sfx.Play("hero_spawn", 0.6f);
        }

        void MakeView(HeroPiece p, int slot)
        {
            p.view = new UnitView(run.deck[p.deckIdx].sprite, true);
            p.view.SetTier(p.tier);
            p.view.SetPos(p.pos);
        }

        void RemoveHero(int slot)
        {
            var p = grid[slot];
            if (p == null) return;
            if (p.view != null) p.view.Destroy();
            grid[slot] = null; run.units.Remove(p);
            Sfx.Play("ui_back");
        }

        public void ClearHeroes()
        {
            if (Fighting) { UI.Toast("Stop the fight first"); return; }
            for (int i = 0; i < grid.Length; i++) RemoveHero(i);
        }

        public void Tap(Vector2 screen)
        {
            if (Fighting) return;
            Vector2 w = Game.I.ScreenToWorld(screen);
            for (int i = 0; i < grid.Length; i++)
                if (grid[i] != null && Vector2.Distance(w, GridPos(i) + new Vector2(0, 0.6f)) < 1.1f) { RemoveHero(i); return; }
        }

        // ------------------------------------------------------------------ enemies
        float SpawnY => Mathf.Min(Db.FieldTop, Game.I.CameraBottom + Game.I.ViewH - (TopH + 120f) * Game.I.TilesPerUnit);

        public void AddEnemy(EnemyDef def)
        {
            if (!Fighting) { queue.Add(def); Log("queued " + def.name); Refresh(); Sfx.Play("ui_click"); return; }
            Spawn(def, Random.Range(-4.5f, 4.5f));
        }

        void Spawn(EnemyDef def, float x)
        {
            var u = sim.SpawnTest(def, new Vector2(x, SpawnY + Random.Range(-0.4f, 0.4f)));
            if (dummy) { u.moveSpd = 0f; u.baseAtk = 0f; u.skillCdBase = 0f; }
            Log("+ " + def.name + "  HP " + UI.Num(Mathf.RoundToInt(u.maxHp)) + "  ATK " + UI.Num(Mathf.RoundToInt(u.Atk)) + (!string.IsNullOrEmpty(u.enemy.skill) ? "  skill " + u.enemy.skill : ""));
        }

        void KillEnemies()
        {
            if (!Fighting) return;
            foreach (var e in sim.enemies) if (!e.dead) { e.dead = true; e.hp = 0; e.state = UState.Dead; sim.onDeath?.Invoke(e); }
        }

        // ------------------------------------------------------------------ fight
        public void ToggleFight()
        {
            if (Fighting) { StopFight(); return; }
            if (run.units.Count == 0) { UI.Toast("Place at least 1 hero"); Sfx.Play("error"); return; }
            sim = new BattleSim(run, true);
            bview = new BattleView(sim);
            var onSkill = sim.onSkill;
            sim.onSkill = u =>
            {
                onSkill?.Invoke(u);
                Log(u.isHero ? u.hero.name + ": " + u.hero.skillName : u.enemy.name + ": " + u.enemy.skill);
            };
            var onDeath = sim.onDeath;
            sim.onDeath = u => { onDeath?.Invoke(u); Log((u.isHero ? u.hero.name : u.enemy.name) + " died at " + sim.time.ToString("0.0") + "s"); };
            Time.timeScale = Speeds[speedIdx];
            int n = queue.Count;
            for (int i = 0; i < n; i++) Spawn(queue[i], n == 1 ? 0f : -4.5f + 9f * i / (n - 1));
            queue.Clear();
            Sfx.Play("battle_start");
            Refresh();
        }

        public void StopFight()
        {
            if (!Fighting) return;
            bview.EndBattle();
            bview.Dispose();
            bview = null; sim = null;
            Time.timeScale = 1f;
            // rebuild hero views: dead heroes faded out, living ones walked away from their slots
            for (int i = 0; i < grid.Length; i++)
            {
                var p = grid[i];
                if (p == null) continue;
                if (p.view != null) p.view.Destroy();
                p.unit = null;
                MakeView(p, i);
            }
            Log("fight stopped");
            Refresh();
        }

        public void ForceSkills()
        {
            if (!Fighting) { UI.Toast("Start the fight first"); return; }
            foreach (var u in sim.heroes) if (!u.dead) u.FillSkill(1f);
            foreach (var u in sim.enemies) if (!u.dead) u.FillSkill(1f);
            Sfx.Play("skill_cast", 0.6f);
        }

        void Update()
        {
            if (Fighting)
            {
                float dt = Time.deltaTime;
                int steps = Mathf.Max(1, Mathf.CeilToInt(dt / 0.034f));
                for (int i = 0; i < steps; i++) sim.Step(dt / steps);
                if (god) foreach (var h in sim.heroes) if (!h.dead) h.hp = h.maxHp;
                bview.Tick(dt);
                statusLabel.text = sim.time.ToString("0.0") + "s  heroes " + sim.AliveHeroes + "/" + sim.heroes.Count + "  enemies " + sim.AliveEnemies;
            }
            else
            {
                foreach (var p in grid) if (p != null && p.view != null) p.view.TickIdle(Time.unscaledDeltaTime);
                statusLabel.text = run.units.Count + " heroes  " + queue.Count + " enemies queued";
            }
        }

        // ------------------------------------------------------------------ automated check (AutoPlay)
        int botStage;
        float botT;

        /// Driven by AutoPlay when the battle test scene runs in batch mode. Returns true when done.
        public bool BotStep(AutoPlay ap)
        {
            float now = Time.realtimeSinceStartup;
            if (now < botT) return false;
            var enemies = new List<EnemyDef>(Db.Enemies.Values);
            switch (botStage)
            {
                case 0:   // first 9 heroes against every normal enemy
                    for (int i = 0; i < 9; i++) AddHero(i);
                    foreach (var e in enemies) if (e.type == EnemyType.Normal) AddEnemy(e);
                    ap.Shot("sandbox_ready"); ToggleFight(); botT = now + 2.5f; break;
                case 1: ap.Shot("sandbox_fight1"); ForceSkills(); botT = now + 0.7f; break;
                case 2: ap.Shot("sandbox_skills1"); botT = now + 2f; break;
                case 3: ap.Shot("sandbox_fight1b"); StopFight(); ClearHeroes(); botT = now + 0.5f; break;
                case 4:   // the last heroes against the elites, high tier, god mode
                    SetTier(4); god = true;
                    for (int i = 3; i < run.deck.Length; i++) AddHero(i);
                    foreach (var e in enemies) if (e.type == EnemyType.Elite) AddEnemy(e);
                    ToggleFight(); botT = now + 2.5f; break;
                case 5: ap.Shot("sandbox_elites"); ForceSkills(); botT = now + 0.7f; break;
                case 6: ap.Shot("sandbox_skills2"); botT = now + 2f; break;
                case 7:   // bosses, spawned during the fight
                    KillEnemies();
                    foreach (var e in enemies) if (e.type == EnemyType.Boss) AddEnemy(e);
                    botT = now + 2.5f; break;
                case 8: ap.Shot("sandbox_bosses"); ForceSkills(); botT = now + 1f; break;
                case 9: ap.Shot("sandbox_skills3"); StopFight(); botT = now + 0.5f; break;
                case 10: ap.Shot("sandbox_stopped"); return true;
            }
            botStage++;
            return false;
        }
    }

    /// Full-screen catcher behind the panels: taps on the field go to the sandbox.
    public class SandboxInput : MonoBehaviour, IPointerClickHandler
    {
        public BattleSandbox box;
        public void OnPointerClick(PointerEventData e) => box.Tap(e.position);
    }
}
