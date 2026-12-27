using System.Collections.Generic;
using UnityEngine;
using UnityEngine.EventSystems;

namespace SB
{
    /// Dedicated review stage inside BattleTest. Never changes the sandbox roster.
    /// The three training dummies can be dragged anywhere; every action keeps its own layout until RESET.
    public sealed class AnimationPreview : MonoBehaviour
    {
        sealed class Entry
        {
            public string label, key;
            public int hero, form = 1, pick;
            public EnemyDef enemy;
            public SkillDef skill;
        }

        readonly List<Entry> entries = new List<Entry>();
        readonly HashSet<Transform> original = new HashSet<Transform>();
        readonly string[] tabs = { "HERO", "ENEMY", "CLIPS", "VFX" };
        readonly float[] speeds = { 1, .5f, .25f, 2 };
        const int PageSize = 8;
        int tab, index, speed;
        bool paused, loop = true;
        System.Action back;
        Transform panel;
        PixelLabel clock;
        BattleSim sim;
        BattleView view;
        SpriteRenderer sheet;
        Sprite[] frames;
        float[] frameEnds;
        float elapsed, duration, fps, nextAction;
        int pendingAttacks;
        DamageGizmos gizmos;
        bool showAreas = true;
        string status;
        Vector2 center;
        Entry Current => entries[index];
        /// The training dummies on the stage, the main target first, and where the player left them (per action; null = where they start).
        readonly List<Unit> dummies = new List<Unit>();
        readonly Dictionary<string, Vector2?[]> layouts = new Dictionary<string, Vector2?[]>();
        int held = -1;
        Vector2 grab, heldPos;

        public void Open(System.Action close)
        {
            back = close;
            var input = UI.Solid(transform, new Color(0, 0, 0, 0), true, "input").Fill();
            input.gameObject.AddComponent<DummyDrag>().stage = this;
            gizmos = UI.Rect(transform, "Damage areas").Fill().gameObject.AddComponent<DamageGizmos>();
            gizmos.raycastTarget = false;
            foreach (Transform t in Game.I.world) original.Add(t);
            foreach (Transform t in Game.I.worldLayer) original.Add(t);
            center = new Vector2(0, Game.I.CameraBottom + (Game.I.ViewH + (420 + Game.I.SafeBottom - Game.I.SafeTop) * Game.I.TilesPerUnit) / 2 - 1);
            SelectTab(0);
        }

        void SelectTab(int category)
        {
            tab = category;
            entries.Clear();
            if (tab == 0)
            {
                for (int i = 0; i < Db.Heroes.Count; i++)
                {
                    var h = Db.Heroes[i];
                    for (int f = 1; f <= Db.MaxForm; f++)
                    {
                        string prefix = h.name + " F" + f + " / ";
                        entries.Add(new Entry { hero = i, form = f, label = prefix + "Attack" });
                        if (f == 1) continue;
                        var options = h.skills[f - 2];
                        for (int j = 0; j < options.Length; j++)
                            entries.Add(new Entry { hero = i, form = f, pick = j, skill = options[j], label = prefix + options[j].name });
                    }
                }
            }
            else if (tab == 1)
            {
                foreach (var e in Db.Enemies.Values)
                {
                    entries.Add(new Entry { enemy = e, label = e.name + " / Attack" });
                    if (!string.IsNullOrEmpty(e.skill) && e.skill != "none")
                        entries.Add(new Entry { enemy = e, key = e.skill, label = e.name + " / " + e.skill });
                }
            }
            else if (tab == 2)
            {
                foreach (var u in JsonUtility.FromJson<UnitManifest>(Resources.Load<TextAsset>("Art/units").text).items)
                {
                    foreach (string clip in new[] { "Idle", "Walk", "Attack", "Skill" })
                    {
                        if (clip == "Skill" && (u.skill == null || u.skill.count == 0)) continue;
                        entries.Add(new Entry { key = u.id, label = u.id + " / " + clip });
                    }
                    foreach (var c in u.Own()) entries.Add(new Entry { key = u.id, label = u.id + " / " + c.name });
                }
            }
            else
                foreach (var fx in JsonUtility.FromJson<VfxManifest>(Resources.Load<TextAsset>("Art/vfx").text).items)
                    entries.Add(new Entry { key = fx.key, label = fx.key });
            Select(0);
        }

        void Select(int i)
        {
            index = (i + entries.Count) % entries.Count;
            paused = false; held = -1;
            Replay();
            DrawMenu();
        }

        void DrawMenu()
        {
            if (panel) Destroy(panel.gameObject);
            panel = UI.Rect(transform, "Controls").Fill();
            var top = UI.Panel(panel, "panel_dark", true, "title");
            top.RT().TopBar(0, 180 + Game.I.SafeTop);
            var bar = UI.Rect(top.transform, "content").Fill(0, 0, 0, Game.I.SafeTop);
            UI.Btn(bar, "btn_grey", "BACK", Close, 3).TL(24, 20, 180, 70);
            UI.Label(bar, Current.label, 3, Pal.Gold, TextAnchor.MiddleCenter, true, true).TL(214, 12, 840, 90);
            clock = UI.Label(bar, "", 3, Pal.Cream, TextAnchor.MiddleCenter, false, true);
            clock.TL(20, 100, tab < 2 ? 640 : 1040, 60);
            if (tab < 2) UI.Btn(bar, "btn_grey", "RESET", ResetLayout, 3).TL(670, 94, 160, 68);
            if (tab < 2)
                UI.Btn(bar, showAreas ? "btn_green" : "btn_grey", "GIZMOS", () =>
                {
                    showAreas = !showAreas;
                    gizmos.enabled = showAreas;
                    DrawMenu();
                }, 3).TL(840, 94, 214, 68);
            var bottom = UI.Panel(panel, "panel_dark", true, "library");
            bottom.RT().BottomBar(0, 600 + Game.I.SafeBottom);
            void Button(int x, int y, int w, string title, System.Action action, bool active = false, int size = 3)
                => UI.Btn(bottom.transform, active ? "btn_green" : "btn_grey", title, action, size).TL(x, y, w, 70);
            Button(20, 20, 100, "<", () => Select(index - 1));
            Button(130, 20, 146, paused ? "PLAY" : "PAUSE", () => { paused = !paused; ApplySpeed(); });
            Button(286, 20, 164, "REPLAY", () => Select(index));
            Button(460, 20, 184, "ACTION", TriggerAction, true);
            Button(654, 20, 140, speeds[speed] + "x", () => { speed = (speed + 1) % speeds.Length; ApplySpeed(); });
            Button(804, 20, 136, "LOOP", () => { loop = !loop; DrawMenu(); }, loop);
            Button(950, 20, 110, ">", () => Select(index + 1));
            for (int i = 0; i < tabs.Length; i++)
            {
                int k = i;
                Button(20 + k * 262, 104, 254, tabs[k], () => SelectTab(k), k == tab);
            }
            int start = index / PageSize * PageSize;
            for (int j = 0; j < PageSize && start + j < entries.Count; j++)
            {
                int k = start + j;
                Button(20 + j % 2 * 524, 188 + j / 2 * 78, 516, entries[k].label, () => Select(k), index == k, 2);
            }
            int pages = (entries.Count + PageSize - 1) / PageSize;
            Button(20, 508, 250, "PREV", () => Select(start == 0 ? (pages - 1) * PageSize : start - PageSize));
            Button(810, 508, 250, "NEXT", () => Select(start + PageSize >= entries.Count ? 0 : start + PageSize));
            UI.Label(bottom.transform, (start / PageSize + 1) + " / " + pages, 3, Pal.Cream, TextAnchor.MiddleCenter, true, true).TL(280, 508, 520, 70);
        }

        void ApplySpeed()
        {
            Time.timeScale = paused ? 0 : speeds[speed];
            DrawMenu();
        }

        void ClearStage()
        {
            gizmos.Bind(null);
            dummies.Clear();
            view?.Dispose();
            view = null;
            sim = null;
            frames = null;
            frameEnds = null;
            foreach (Transform parent in new Transform[] { Game.I.world, Game.I.worldLayer })
                foreach (Transform t in parent)
                    if (!original.Contains(t)) Destroy(t.gameObject);
        }

        void Close()
        {
            ClearStage();
            Time.timeScale = 1;
            back();
            Destroy(gameObject);
        }

        void TriggerAction()
        {
            if (paused) { paused = false; ApplySpeed(); }
            if (frames != null)
            {
                elapsed = 0;
                sheet.sprite = frames[0];
                return;
            }
            if (Current.skill != null || Current.key != null || sim.previewTarget.dead || sim.previewActor.dead)
            {
                // Restore prerequisites for one-shot passives, summons and displacement skills.
                Replay();
                nextAction = 0;
                return;
            }
            // Finish the current swing before starting the next one, including its hit frame.
            pendingAttacks++;
        }

        void Replay()
        {
            ClearStage();
            pendingAttacks = 0;
            Time.timeScale = speeds[speed];
            elapsed = 0;
            status = "";
            var e = Current;
            if (tab >= 2)
            {
                sheet = new GameObject(e.key).AddComponent<SpriteRenderer>();
                sheet.transform.SetParent(Game.I.world, false);
                sheet.transform.position = center;
                sheet.sortingOrder = Z.Fx;
                if (tab == 3)
                {
                    var fx = Art.Vfx(e.key);
                    frames = fx.frames;
                    fps = fx.fps;
                    sheet.transform.localScale = Vector3.one * Fx.BaseScale(e.key);
                    sheet.transform.position += Vector3.up;
                }
                else
                {
                    var a = Art.Unit(e.key);
                    sheet.transform.localScale = Vector3.one * a.scale;
                    frames = a.Own(e.label.Substring(e.label.LastIndexOf(' ') + 1)) ?? (e.label.EndsWith("Idle") ? a.idle : e.label.EndsWith("Walk") ? a.walk :
                        e.label.EndsWith("Skill") ? a.skill : a.attack);
                    fps = frames == a.idle ? a.idleFps : frames == a.walk ? a.walkFps : 12;
                }
                sheet.Set(frames[0]);
                duration = frames.Length / fps + .4f;
                if (tab == 2 && e.label.EndsWith("Skill"))
                {
                    var art = Art.Unit(e.key);
                    frameEnds = (float[])art.skillEnd.Clone();
                    for (int i = art.skillHit; i < frameEnds.Length; i++) frameEnds[i] += frameEnds[art.skillHit - 1];
                    duration = frameEnds[frameEnds.Length - 1] + .4f;
                }
                return;
            }

            var h = Db.Heroes[e.hero];
            var run = new RunState(Db.Camp(1), new List<string>(), 12345)
            {
                deck = new[] { h }, deckSave = new[] { new HeroSave { id = h.id, level = 1 } }, wave = 1
            };
            var piece = new HeroPiece { xp = Db.XpFor(e.form == 1 ? 1 : Db.EvolveLevel[e.form - 2]), pos = center };
            while (piece.NeedsPick) piece.picks.Add(piece.picks.Count == e.form - 2 ? e.pick : 0);
            run.units.Add(piece);
            piece.view = new UnitView(h, piece.xp);
            if (e.skill?.id == "wild_card")
            {
                var ally = new HeroPiece { pos = center + Vector2.left * 3 };
                ally.view = new UnitView(h, ally.xp);
                run.units.Add(ally);
            }
            // more targets for whatever bounces, spreads or hits an area
            if (tab == 1)
                for (int i = 0; i < Others.Length; i++)
                {
                    var extra = new HeroPiece { pos = center };
                    extra.view = new UnitView(h, extra.xp);
                    run.units.Add(extra);
                }
            sim = new BattleSim(run, true);
            view = new BattleView(sim) { suppressSpawnIntro = true };
            var enemy = e.enemy;
            if (enemy == null) foreach (var def in Db.Enemies.Values) { enemy = def; break; }
            var monster = sim.SpawnTest(enemy, center);
            if (tab == 0) for (int i = 0; i < Others.Length; i++) sim.SpawnTest(enemy, center).spawnT = 0;
            view.suppressSpawnIntro = false;
            monster.spawnT = 0;
            Unit actor = sim.previewActor = tab == 0 ? sim.heroes[0] : monster;
            Unit target = sim.previewTarget = tab == 0 ? monster : sim.heroes[0];
            float distance = Mathf.Clamp(actor.range, 1.35f, 4.5f);
            if ((e.key != null || e.skill != null && e.skill.Active) && (actor.melee || e.key == "boss_stomp" || e.key == "wail")) distance = 1.6f;
            // a skill that comes with every 3rd or 4th attack shows on the first one
            if (e.skill?.id == "fan_of_knives" || e.skill?.id == "anchor_smash") actor.basicCount = 2;
            if (e.skill?.id == "arcane_focus" || e.skill?.id == "full_house") actor.basicCount = 3;
            Vector2 offset = new Vector2(.48f, .14f) * distance * (tab == 0 ? 1 : -1);
            actor.pos = center - offset;
            target.pos = center + offset;
            gizmos.Bind(sim);
            actor.facing = tab == 0 ? 1 : -1;
            if (e.key == "shaman" || e.skill?.id == "sanctuary" || e.skill?.id == "jarl_rage") actor.hp *= .45f;
            if (e.skill?.id == "purify") actor.slowT = 3;
            if (e.skill?.id == "wild_card") sim.heroes[1].atkTimer = 99;
            float side = tab == 0 ? 1 : -1;
            var pool = tab == 0 ? sim.enemies : sim.heroes; int k = 0;
            layouts.TryGetValue(e.label, out var layout);
            foreach (var d in pool)
            {
                d.dummy = true; d.hp = d.maxHp = 10000000; d.hitY = .85f; d.hit = .72f;      // the training dummy
                if (d != target) { d.pos = center + offset + new Vector2(Others[k].x * side, Others[k].y); k++; }
                if (layout != null && layout[dummies.Count].HasValue) d.pos = layout[dummies.Count].Value;
                dummies.Add(d);
                d.view.baseScale = 1; d.view.SetPos(d.pos);
            }
            if (e.skill?.id == "execute") target.hp *= .05f;
            ShowDummies();
            actor.view.SetPos(actor.pos);
            target.view.SetPos(target.pos);
            // Run opening traits before the first action, even when stepping through a cast.
            sim.Step(.001f);
            if (e.skill?.id == "corpse_blast")
                foreach (var ally in sim.heroes)
                    if (ally.summon && ally.owner == actor && ally.hero.id == "S_SKEL")
                        ally.pos = target.pos + Vector2.up * .8f;
            if (e.skill?.id == "flame_turret")
                foreach (var ally in sim.heroes) if (ally.summon) { ally.pos = target.pos + new Vector2(-2.3f, .1f); ally.traitT = 0; }      // its flame is short
            duration = e.skill != null && !e.skill.Active ? 10 : 6;
            nextAction = .55f;
            status = "READY";
        }

        /// Where the other targets stand, seen from the main one (mirrored for a monster, which looks to the left).
        static readonly Vector2[] Others = { new Vector2(.3f, 1.4f), new Vector2(1.2f, -1.3f) };

        // ------------------------------------------------------------------ dragging the dummies
        const float GrabReach = 1.1f;

        internal void Grab(Vector2 screen)
        {
            held = -1;
            Vector2 w = Game.I.ScreenToWorld(screen); float best = GrabReach;
            for (int i = 0; i < dummies.Count; i++)
            {
                if (dummies[i].dead) continue;
                float d = Vector2.Distance(w, dummies[i].pos + new Vector2(0, .7f));
                if (d < best) { best = d; held = i; }
            }
            if (held < 0) return;
            heldPos = dummies[held].pos; grab = heldPos - w;
        }

        internal void Drag(Vector2 screen)
        {
            if (held < 0) return;
            // anywhere on the free part of the screen, as long as the skills accept it as a target
            float px = Game.I.TilesPerUnit, bottom = Game.I.CameraBottom;
            Vector2 p = (Vector2)Game.I.ScreenToWorld(screen) + grab;
            p.x = Mathf.Clamp(p.x, .3f - Db.FieldHalfW, Db.FieldHalfW - .3f);
            p.y = Mathf.Clamp(p.y, bottom + (600 + Game.I.SafeBottom) * px + .2f, Mathf.Min(Db.FieldTop - 1.1f, bottom + Game.I.ViewH - (180 + Game.I.SafeTop) * px - 1.6f));
            heldPos = p;
            if (!layouts.TryGetValue(Current.label, out var layout)) layouts[Current.label] = layout = new Vector2?[Others.Length + 1];
            layout[held] = p;
            HoldDummy();
            gizmos.SetVerticesDirty();
        }

        internal void Drop() => held = -1;

        /// The dummy in hand stays there, whatever a skill does to it.
        void HoldDummy()
        {
            if (held < 0 || held >= dummies.Count || dummies[held].dead) return;
            var d = dummies[held];
            d.pos = heldPos; d.kbT = 0; d.airT = d.airMax = 0;
            d.view?.SetPos(heldPos);
        }

        void ResetLayout()
        {
            layouts.Remove(Current.label);
            Select(index);
        }

        void ShowDummies()
        {
            foreach (var team in new[] { sim.heroes, sim.enemies })
                foreach (var u in team)
                    if (u.dummy && u.view?.body) u.view.body.Set(Art.World("Props/training_dummy", .5f, 0));
        }

        /// Part of AutoPlay (SB_AUTOPLAY_SCENE=BattleTest, SB_AUTOPLAY_PREVIEW=all or a list of labels, "VFX" for the sheets of the conditions):
        /// plays the actions with the damage areas on and takes three pictures of each. "label@.7;.9@2;-3": pictures at these seconds, the target stands there seen from the middle.
        internal System.Collections.IEnumerator Tour(AutoPlay bot, string wanted, System.Action<string> done)
        {
            if (System.Environment.GetEnvironmentVariable("SB_AUTOPLAY_GIZMOS") == "0") gizmos.enabled = false;
            Time.captureDeltaTime = 1f / 30f;      // the same frames on every machine
            var names = wanted == "all" ? null : wanted.Split(',');
            var played = new HashSet<string>();
            for (int t = 0; t < 2; t++)
            {
                SelectTab(t);
                for (int i = 0; i < entries.Count; i++)
                {
                    string name = entries[i].label;
                    float[] at = { .74f, .9f, 1.15f }, spot = null; string note = "";
                    float[] Numbers(string list) => System.Array.ConvertAll(list.Split(';'), x => float.Parse(x, System.Globalization.CultureInfo.InvariantCulture));
                    if (names != null)
                    {
                        string hit = System.Array.Find(names, n => !played.Contains(name + n) && name.IndexOf(n.Split('@')[0], System.StringComparison.OrdinalIgnoreCase) >= 0);
                        if (hit == null) continue;
                        played.Add(name + hit); var parts = hit.Split('@');
                        if (parts.Length > 1) at = Numbers(parts[1]);
                        if (parts.Length > 2)
                        {   // the same action may be listed for several places
                            spot = Numbers(parts[2]); note = "_to_" + parts[2].Replace(';', '_');
                            var layout = new Vector2?[Others.Length + 1]; layout[0] = center + new Vector2(spot[0], spot[1]); layouts[name] = layout;
                        }
                    }
                    Select(i);
                    foreach (float when in at)
                    {
                        while (elapsed < when) yield return null;
                        yield return null;      // batch mode has no end of frame
                        bot.Shot(name.Replace(" / ", "_").Replace(' ', '-') + note + "_" + when.ToString("0.00", System.Globalization.CultureInfo.InvariantCulture));
                    }
                    if (status == "CAST CONDITION UNMET") { AutoPlay.Errors++; bot.Log("FAIL " + name + ": cast condition unmet"); }
                    if (spot != null) layouts.Remove(name);
                    if (names != null) i--;      // once more, for its other places
                }
            }
            if (System.Environment.GetEnvironmentVariable("SB_AUTOPLAY_DRAG") == "1") yield return DragCheck(bot);
            Time.captureDeltaTime = 0;
            done("preview tour done");
        }

        /// SB_AUTOPLAY_DRAG=1: moves the three dummies with pointer events, lets the action start over and checks that they stay where they were put.
        System.Collections.IEnumerator DragCheck(AutoPlay bot)
        {
            SelectTab(0); Select(entries.FindIndex(x => x.skill?.id == "fireball"));
            yield return null;
            var goal = new[] { center + new Vector2(-3f, 2f), center + new Vector2(-4f, .5f), center + new Vector2(3.5f, -1f) };
            if (dummies.Count != goal.Length) { AutoPlay.Errors++; bot.Log("FAIL drag: " + dummies.Count + " dummies"); yield break; }
            Vector2 Screen(Vector2 w) => Game.I.cam.WorldToScreenPoint(w);
            for (int i = 0; i < goal.Length; i++)
            {
                Vector2 hand = new Vector2(0, .7f), from = Screen(dummies[i].pos + hand);
                var e = new PointerEventData(EventSystem.current) { position = from };
                var hits = new List<RaycastResult>(); EventSystem.current.RaycastAll(e, hits);
                var top = hits.Count > 0 ? hits[0].gameObject : null;
                if (!top || !top.GetComponent<DummyDrag>()) { AutoPlay.Errors++; bot.Log("FAIL drag: the pointer meets " + (top ? top.name : "nothing")); yield break; }
                ExecuteEvents.Execute(top, e, ExecuteEvents.pointerDownHandler);
                e.position = Screen(goal[i] + hand); ExecuteEvents.Execute(top, e, ExecuteEvents.dragHandler);
                yield return null;
                ExecuteEvents.Execute(top, e, ExecuteEvents.pointerUpHandler);
            }
            Replay();
            foreach (float when in new[] { .5f, 1.2f, 1.35f }) { while (elapsed < when) yield return null; yield return null; bot.Shot("drag_" + when.ToString("0.00", System.Globalization.CultureInfo.InvariantCulture)); }
            for (int i = 0; i < goal.Length; i++)
            {
                float off = Vector2.Distance(dummies[i].pos, goal[i]);
                if (off > .05f) AutoPlay.Errors++;
                bot.Log((off > .05f ? "FAIL" : "ok") + " drag: dummy " + i + " is " + off.ToString("0.00") + " from where it was put");
            }
            ResetLayout(); yield return null;
            bot.Log((layouts.Count == 0 && Vector2.Distance(dummies[0].pos, goal[0]) > 1f ? "ok" : "FAIL") + " drag: reset");
        }

        void Update()
        {
            if (paused || !clock) return;
            float dt = Time.deltaTime;
            elapsed += dt;
            if (pendingAttacks > 0 && sim.previewActor.animAttackT <= 0 && sim.previewActor.strike == null)
            {
                pendingAttacks--;
                elapsed = nextAction = 0;
            }
            if (elapsed >= duration && loop && pendingAttacks == 0) { Replay(); return; }
            if (frames != null)
            {
                int frame = Mathf.Min(frames.Length - 1, (int)(elapsed * fps));
                if (frameEnds != null)
                {
                    frame = 0;
                    while (frame + 1 < frames.Length && elapsed >= frameEnds[frame]) frame++;
                }
                sheet.sprite = frames[frame];
                status = "FRAME " + (frame + 1) + " / " + frames.Length;
            }
            else
            {
                var e = Current;
                var actor = sim.previewActor;
                if (elapsed >= nextAction && !sim.previewTarget.dead)
                {
                    if (e.skill?.id == "undying" || e.skill?.id == "second_dawn")
                    {
                        sim.Damage(sim.previewTarget, actor, actor.maxHp * 2, DmgKind.True);
                        status = "PASSIVE";
                        nextAction = float.PositiveInfinity;
                    }
                    else if (e.skill?.id == "scrap_bombs")
                    {   // it takes a broken turret to see it
                        var turret = sim.heroes.Find(x => x.summon && !x.dead);
                        if (turret != null) { turret.pos = sim.previewTarget.pos + new Vector2(-.9f, .2f); sim.Damage(sim.previewTarget, turret, turret.maxHp * 10, DmgKind.True); }
                        status = "PASSIVE";
                        nextAction = float.PositiveInfinity;
                    }
                    else
                    {
                        bool cast = e.key != null || e.skill != null && e.skill.Active;
                        bool ok = sim.PreviewAction(e.skill != null && cast ? new SkillInst { def = e.skill } : null, cast);
                        status = !ok ? "CAST CONDITION UNMET" : cast ? "SKILL" : e.skill != null ? "PASSIVE / ATTACK" : "ATTACK";
                        nextAction = e.skill != null && !cast ? elapsed + actor.AttackInterval : float.PositiveInfinity;
                    }
                }
                int steps = Mathf.Max(1, Mathf.CeilToInt(dt / .033f));
                for (int i = 0; i < steps; i++) sim.Step(dt / steps);
                HoldDummy();
                view.Tick(dt);
                ShowDummies();
            }
            clock.text = status + (pendingAttacks > 0 ? " +" + pendingAttacks : "") + "    " + elapsed.ToString("0.00") + "s";
        }
    }

    /// Full-screen catcher behind the buttons of the stage: drags the training dummies.
    public sealed class DummyDrag : MonoBehaviour, IPointerDownHandler, IDragHandler, IPointerUpHandler
    {
        public AnimationPreview stage;
        public void OnPointerDown(PointerEventData e) => stage.Grab(e.position);
        public void OnDrag(PointerEventData e) => stage.Drag(e.position);
        public void OnPointerUp(PointerEventData e) => stage.Drop();
    }
}
