using System;
using System.Collections.Generic;
using UnityEngine;

namespace SB
{
    /// Monsters fight with exactly the stats of enemies.csv x the camp's multipliers of campaigns.csv x the scale of the wave in wave_scale.csv (HP and ATK): there is no other factor.
    /// Check changes of the numbers with Tools/dev/profiles.sh and Tools/dev/journey.sh.
    public static class Balance
    {
        public static float HeroArmorPow = 0.5f;              // armour grows with sqrt(level multiplier)
    }

    /// Real-time battle of one wave. Pure simulation: the view listens to the events below.
    public partial class BattleSim
    {
        public readonly RunState run;
        public readonly CampDef camp;
        public readonly int wave;
        public readonly WaveType kind;
        readonly WaveScale scale;
        public readonly BattleRules rules;
        public readonly List<Unit> heroes = new List<Unit>();
        public readonly List<Unit> enemies = new List<Unit>();
        public readonly List<Projectile> projectiles = new List<Projectile>();
        public readonly List<Zone> zones = new List<Zone>();
        public readonly List<SpawnEvent> spawns = new List<SpawnEvent>();
        int spawnIdx, uidSeq;
        public float time;
        public bool finished, won, rush, suddenDeath;
        /// The monsters stormed the wall with nobody left to stop them: the wave is lost. That costs one heart, however many they are.
        public bool overrun;
        public int totalEnemies, killed, leaked;
        readonly System.Random rng;

        // presentation hooks
        public Action<Unit> onSpawn, onDeath, onAttack, onSkill, onBossBlow;
        public Action<Unit, float, DmgKind> onDamage;
        public Action<Unit, float> onHeal;
        public Action<Unit, string, Color> onText;
        public Action<string, Vector2, float> onVfx;
        public Action<Unit, Vector2, float> onPhantom;          // a shadow of the unit strikes there, looking to that side
        public Action<string, Vector2, Vector2> onAimedVfx;      // key, origin, direction: effects drawn in several directions
        /// Effects that show a damage area: the middle of the picture lies on the middle of the area and it reaches exactly as far as the blow
        /// (sheets with a `radius` in vfx.json, ArtSource/stylea/areas.py). Pass the same numbers as to the damage query.
        public Action<string, Vector2, float> onAreaVfx;                // key, middle, radius
        public Action<string, Vector2, Vector2, float> onConeVfx;       // key, origin, direction, reach
        public const float BashRadius = 2.2f;
        public Action<string> onSfx;
        public Action<Projectile> onProjectile;
        public Action<Zone> onZone;
        public Action<bool> onWallHit;      // true = this one cost a heart
        public Action onRush, onSuddenDeath;

        /// Battle test scene: no wave spawns, no Sudden Death / rush / end of battle; enemies come from SpawnTest.
        public readonly bool sandbox;

        public float SpeedMult => sandbox ? 1f : time >= (kind == WaveType.Normal ? Db.AutoSpeedNormal : Db.AutoSpeedElite) ? Db.AutoSpeedMult : 1f;
        public int AliveHeroes { get { int n = 0; foreach (var h in heroes) if (!h.dead && !h.summon) n++; return n; } }
        /// Heroes the player placed, without the things they build or raise.
        public int HeroCount { get { int n = 0; foreach (var h in heroes) if (!h.summon) n++; return n; } }
        /// Monsters that still have to fall (objects do not).
        public int AliveEnemies { get { int n = 0; foreach (var e in enemies) if (!e.dead && !e.IsObject) n++; return n; } }
        public int EnemiesLeft => totalEnemies - killed - leaked;

        float Rand() => (float)rng.NextDouble();
        float Rand(float a, float b) => a + (b - a) * Rand();

        /// entry: how far above the usual line the enemies come in, top: the top edge of the screen, where elites and bosses come from (see RunController.StartBattle).
        public BattleSim(RunState run, bool sandbox = false, float entry = 0f, float top = 0f)
        {
            this.entry = entry; this.top = (top > 0f ? top : Db.ViewEdge + entry) + Db.EdgeGap;
            this.run = run; camp = run.camp; wave = run.wave; kind = run.WaveKind; scale = camp.ScaleOf(wave); rules = Db.Rules;
            this.sandbox = sandbox;
            rng = new System.Random(run.rng.Next());
            BuildHeroes();
            if (!sandbox) BuildSpawns();
        }

        /// Battle test scene: spawn one enemy now, with the stats it would have in this camp and wave.
        public Unit SpawnTest(EnemyDef def, Vector2 pos)
        {
            if (def.type != EnemyType.Object) totalEnemies++;
            return SpawnEnemy(new SpawnEvent { time = time, def = def, pos = pos });
        }

        // =====================================================================================
        // setup
        // =====================================================================================
        void BuildHeroes()
        {
            foreach (var p in run.units)
            {
                var def = run.deck[p.deckIdx]; var sv = run.deckSave[p.deckIdx];
                float m = Db.LevelMult(Mathf.Max(1, sv.level)) * Db.StarMult(sv.star);
                float tc = Db.UnitMult(p.level);
                var u = new Unit
                {
                    uid = ++uidSeq, isHero = true, hero = def, piece = p, level = p.level, form = p.Form, spriteId = def.Sprite(p.Form),
                    role = def.role, melee = def.melee,
                    baseAtk = def.atk * m * tc * camp.heroAtk, baseHp = def.hp * m * tc * camp.heroHp, baseAmr = def.amr * m * Mathf.Pow(tc, Balance.HeroArmorPow) * camp.heroAmr,
                    aspdRate = def.aspd, range = def.range, moveSpd = def.moveSpd, radius = Db.RadiusNormal,
                    body = Db.BodyHero + 0.1f * (p.Form - 1),      // later forms are drawn bigger
                    pos = p.pos,
                };
                u.SetHitbox();
                foreach (var sk in run.SkillsOf(p)) { if (sk.Active) u.actives.Add(new SkillInst { def = sk, timer = sk.cd * 0.5f }); else u.perks.Add(sk.id); }
                if (def.id == "H_NECRO") u.actives.Add(new SkillInst { def = Db.Gravecall, timer = Db.Gravecall.cd });      // ready when the fight begins
                if (def.id == "H_KNIGHT") u.taunt = 0.35f;
                if (camp.rule == "bog") u.movePct -= 0.25f;
                if (camp.rule == "night" && !u.melee) u.range -= 1.2f;
                if (u.Has("high_roller")) u.dmgPct += Mathf.Min(0.6f, run.gold / 1000f);
                if (u.Has("iron_skin")) u.dr += 0.25f;
                if (u.Has("bloodlust")) u.lifesteal += 0.10f;
                if (u.Has("jarl_rage")) u.lifesteal += 0.15f;
                if (u.Has("deadly_precision")) u.critChance = 0.25f;
                if (u.Has("eagle_eye")) u.range += 2.5f;
                if (u.Has("arcane_focus")) { u.cdr += 0.3f; u.skillDmgPct += 0.25f; }
                u.RecalcMaxHp(); u.hp = u.maxHp;
                u.atkTimer = u.AttackInterval * Rand(0.1f, 0.4f);
                p.unit = u; p.kills = 0;
                heroes.Add(u);
            }
        }

        /// A wave comes in groups (Db.WaveGroups). Each group enters at the top of the field in rows: melee in front, ranged behind.
        /// Elites and bosses come down from the top of the map first, their escort appears when they have reached their line.
        void BuildSpawns()
        {
            float width = camp.rule == "canyon" ? 3.4f : 9.2f; int perRow = camp.rule == "canyon" ? 3 : 5, n = 0;
            foreach (var list in Db.WaveGroups(camp, wave))
            {
                var g = new List<SpawnEvent>();
                var order = new List<EnemyDef>(list);
                order.Sort((a, b) => Rank(a) != Rank(b) ? Rank(a).CompareTo(Rank(b)) : list.IndexOf(a).CompareTo(list.IndexOf(b)));
                float t = 0f, arrival = 0f;
                for (int i = 0, row = 0; i < order.Count; row++)
                {
                    int k = 1;
                    if (order[i].IsBig) arrival = t + (top - Db.SpawnY(order[i])) / Db.BigMarchSpeed; else t = Mathf.Max(t, arrival);
                    if (!order[i].IsBig) while (k < perRow && i + k < order.Count && Rank(order[i + k]) / 3 == Rank(order[i]) / 3) k++;      // an elite or a boss walks in alone, ahead of its escort; objects have rows of their own
                    for (int j = 0; j < k; j++, n++)
                    {
                        var d = order[i + j];
                        float x = k == 1 ? 0f : (j / (k - 1f) - 0.5f) * Mathf.Min(width, 2.6f * (k - 1));
                        var e = new SpawnEvent { time = t + Rand(0f, 0.15f), def = d, pos = new Vector2(x + (d.type == EnemyType.Normal ? Rand(-0.35f, 0.35f) : 0f), d.IsBig ? top : Db.SpawnY(d) + (d.type == EnemyType.Object ? 0f : entry)), row = row, slotX = x };
                        if (camp.rule == "ambush" && n % 3 == 2 && !d.runner && d.type == EnemyType.Normal) { e.pos = new Vector2(n % 2 == 0 ? -4.9f : 4.9f, 7f + Rand(-0.6f, 0.6f)); e.slotX = e.pos.x; e.ambush = true; }
                        g.Add(e);
                    }
                    i += k; t += 0.6f;
                }
                g.Sort((a, b) => a.time.CompareTo(b.time));
                groups.Add(g); totalEnemies += Fighters(g);
            }
        }
        static int Rank(EnemyDef d) => d.type == EnemyType.Object ? 3 : d.IsBig ? 0 : d.melee ? 1 : 2;
        static int Fighters(List<SpawnEvent> g) { int n = 0; foreach (var e in g) if (e.def.type != EnemyType.Object) n++; return n; }

        /// The groups of this wave: spawn times count from the moment a group is called in.
        readonly List<List<SpawnEvent>> groups = new List<List<SpawnEvent>>();
        /// For the balance dashboard (Tools/balance).
        public IReadOnlyList<List<SpawnEvent>> Plan => groups;
        /// How far above the usual line the enemies enter: a taller screen shows more of the road.
        readonly float entry;
        /// Elites and bosses walk in from here, out of sight.
        readonly float top;
        int groupSize; float groupT;
        public int Groups => groups.Count;
        /// Groups called in so far.
        public int GroupsOut { get; private set; }

        /// The next group comes when most of the last one has fallen, so a strong team clears a wave fast.
        /// It never waits longer than GroupInterval, so a weak team is overrun by several groups at once.
        void TickGroups(float dt)
        {
            groupT += dt;
            if (GroupsOut < groups.Count && spawnIdx >= spawns.Count)
            {
                float wait = rush ? 0.6f : AliveEnemies <= groupSize * Db.GroupNextAt(wave) ? Db.GroupMinGap : Db.GroupInterval(wave);
                if (GroupsOut == 0 || groupT >= wait)
                {
                    foreach (var e in groups[GroupsOut]) { e.time += time + (GroupsOut == 0 ? Db.FirstGroupTime : 0f); spawns.Add(e); }
                    groupSize = Fighters(groups[GroupsOut]); GroupsOut++; groupT = 0f;
                }
            }
            while (spawnIdx < spawns.Count && spawns[spawnIdx].time <= time) SpawnEnemy(spawns[spawnIdx++]);
        }
        bool AllSpawned => GroupsOut >= groups.Count && spawnIdx >= spawns.Count;

        Unit SpawnEnemy(SpawnEvent s)
        {
            var d = s.def;
            var u = new Unit
            {
                uid = ++uidSeq, isHero = false, enemy = d, spriteId = d.sprite, scale = d.scale, melee = d.melee,
                baseAtk = d.atk * camp.enemyAtk * scale.Atk(d), baseHp = d.hp * camp.enemyHp * scale.Hp(d), baseAmr = d.amr * camp.enemyAmr,
                aspdRate = d.aspd, range = d.range, moveSpd = d.type == EnemyType.Object ? 0f : d.speed, skillCdBase = d.skillCd, ccRes = d.ccRes,
                radius = d.IsBoss ? Db.RadiusBoss : d.IsBig ? Db.RadiusElite : Db.RadiusNormal,
                body = d.IsBoss ? Db.BodyBoss : d.IsBig ? Db.BodyElite : d.role == "Swarmer" ? Db.BodySmall : Db.BodyNormal,
                pos = s.pos, spawnT = Db.SpawnEffectTime, facing = -1f,
            };
            u.SetHitbox();
            if (camp.rule == "bog") u.movePct -= 0.25f;
            u.RecalcMaxHp(); u.hp = u.maxHp;
            u.atkTimer = u.AttackInterval * Rand(0.3f, 0.6f);
            u.skillTimer = u.skillCdBase * 0.4f;
            if (d.spawnShieldPct > 0) AddShield(u, u.maxHp * d.spawnShieldPct * 0.5f, -1);
            enemies.Add(u);
            onSpawn?.Invoke(u);
            return u;
        }

        /// Speed on the way down. What enters above the field (tall screens) hurries to its edge first, elites and bosses to their line.
        float March(Unit u) => u.Marching ? Mathf.Max(u.MoveSpeed, Db.BigMarchSpeed) : u.pos.y > Db.FieldTop + 0.3f ? Mathf.Max(u.MoveSpeed, 8f) : u.MoveSpeed;

        // =====================================================================================
        // main loop
        // =====================================================================================
        public void Step(float dt)
        {
            if (finished) return;
            time += dt;
            if (!sandbox && !suddenDeath && time >= rules.suddenDeathTime) StartSuddenDeath();
            if (!started) { started = true; StartTraits(); }
            TickGroups(dt);
            RunLater();
            TickRules(dt);

            if (!sandbox && !rush && (AliveHeroes == 0 || time >= rules.suddenDeathTime + rules.suddenDeathRushAfter)) { rush = true; foreach (var h in heroes.ToArray()) if (h.summon) Kill(h, null); onRush?.Invoke(); }   // also a failsafe: no endless battles

            for (int i = 0; i < heroes.Count; i++) TickUnit(heroes[i], dt);
            for (int i = 0; i < enemies.Count; i++) TickUnit(enemies[i], dt);
            if (previewActor == null) MakeRoom(dt);
            TickProjectiles(dt);
            TickZones(dt);

            if (sandbox) return;
            if (AllSpawned && AliveEnemies == 0 && later.Count == 0)
            {
                finished = true; won = !overrun;
            }
            else if (run.Lost(overrun)) { finished = true; won = false; }
        }

        /// Cheat: the wave is won on the spot. Everything on the field falls, what falls out of it too, and no group follows.
        public void WinNow()
        {
            GroupsOut = groups.Count; spawnIdx = spawns.Count;
            for (int i = 0; i < enemies.Count; i++) Kill(enemies[i], null);
            later.Clear();
            overrun = false; finished = won = true;
        }

        /// The wave took too long: more damage, hardly any shields and heals, no crowd control, for everybody on the field (battle_rules.csv).
        /// It counts for what is already there too: standing shields shrink and running stuns and slows end.
        public void StartSuddenDeath()
        {
            suddenDeath = true;
            foreach (var team in new[] { heroes, enemies })
                foreach (var u in team)
                {
                    foreach (var s in u.shields) s.amount *= 1f - rules.suddenDeathShieldCut;
                    if (!rules.suddenDeathIgnoreCC) continue;
                    u.stunT = u.freezeT = u.slowT = 0f; u.stunMark = false;
                }
            onSuddenDeath?.Invoke();
        }
        bool IgnoreCC => suddenDeath && rules.suddenDeathIgnoreCC;

        // Preview keeps timers, strikes and channels running, but supplies its own actions.
        internal Unit previewActor, previewTarget;
        internal bool PreviewAction(SkillInst skill, bool cast)
        {
            previewActor.target = previewTarget;
            float dx = previewTarget.pos.x - previewActor.pos.x;
            if (Mathf.Abs(dx) > 0.05f) previewActor.facing = Mathf.Sign(dx);
            if (cast) return TryCastSkill(previewActor, skill);
            BasicAttack(previewActor, previewTarget);
            return true;
        }

        void TickUnit(Unit u, float dt)
        {
            if (u.dead) { u.deadT += dt; return; }
            if (u.spawnT > 0) { u.spawnT -= dt; return; }
            if (u.IsBig && !u.entered && u.pos.y <= EnterY(u)) u.entered = true;      // whatever it does at that moment: shoved back up later, it does not march in again
            // timers
            if (u.stunT > 0) { u.stunT -= dt; if (u.stunT <= 0) u.stunMark = false; }
            if (u.freezeT > 0) u.freezeT -= dt;
            if (u.dashT > 0) u.dashT -= dt;
            if (u.channelT > 0) { u.channelT -= dt; if (u.channelT <= 0) u.channel = null; }
            if (u.airT > 0)
            {
                u.airT -= dt;
                if (u.airMax > 0) { u.pos = Vector2.Lerp(u.airTo, u.airFrom, Mathf.Clamp01(u.airT / u.airMax)); if (u.airT <= 0) u.airMax = 0; }
            }
            if (u.slowT > 0) u.slowT -= dt;
            if (u.stealthT > 0) { u.stealthT -= dt; if (u.stealthT <= 0) u.RemoveBuff("stealth"); }
            if (u.vulnT > 0) u.vulnT -= dt;
            if (u.immuneT > 0) u.immuneT -= dt;
            if (u.groundT > 0) u.groundT -= dt;
            if (u.curseT > 0) { u.curseT -= dt; if (u.curseT <= 0) u.cursedBy = null; }
            if (u.isHero && !TickTrait(u, dt)) return;
            if (u.hitFlash > 0) u.hitFlash -= dt;
            if (u.holdT > 0 && !u.WindingUp) u.holdT -= dt;
            else if (u.animAttackT > 0) u.animAttackT -= dt;
            if (u.releaseT >= 0) u.releaseT += dt;
            if (u.breathT > 0) { u.breathT -= dt; if (u.releaseT >= 0.4f) u.releaseT -= 0.3f; }      // the frames with the open jaws, over and over
            if (u.strike != null && !u.WindingUp) { FireStrike(u); if (u.dead) return; }
            for (int i = u.buffs.Count - 1; i >= 0; i--)
            {
                var b = u.buffs[i];
                if (b.time < 0) continue;
                b.time -= dt;
                if (b.time <= 0) u.buffs.RemoveAt(i);
            }
            for (int i = u.shields.Count - 1; i >= 0; i--)
            {
                var s = u.shields[i];
                if (s.time >= 0) { s.time -= dt; if (s.time <= 0) { u.shields.RemoveAt(i); continue; } }
                if (s.amount <= 0) u.shields.RemoveAt(i);
            }
            for (int i = u.dots.Count - 1; i >= 0; i--)
            {
                var d = u.dots[i];
                d.time -= dt; d.tickT -= dt;
                if (d.tickT <= 0)
                {
                    d.tickT += d.tick;
                    if (d.dps > 0) Damage(d.src, u, d.dps * d.tick, DmgKind.Dot);
                    else Heal(d.src, u, -d.dps * d.tick);
                    if (u.dead) return;
                }
                if (d.time <= 0) u.dots.RemoveAt(i);
            }
            if (u.kbT > 0)
            {
                u.kbT -= dt;
                u.pos += u.kbVel * dt;
                ClampToField(u);
            }
            // skill cooldown runs unless a channel is active
            if (u.skillCdBase > 0 && u.skillActive <= 0 && u.casting == null) u.skillTimer = Mathf.Min(u.SkillCd, u.skillTimer + dt);
            if (u.skillActive <= 0 && u.casting == null) for (int i = 0; i < u.actives.Count; i++) { var a = u.actives[i]; a.timer = Mathf.Min(u.CdOf(a), a.timer + dt); }
            if (u.away) { u.state = UState.Skill; return; }
            if (u.HardCc) { u.state = UState.Idle; return; }

            if (u.casting != null) { TickCast(u, dt); return; }
            if (u.skillActive > 0) { TickChannel(u, dt); return; }
            if (u.channelT > 0) { u.atkTimer -= dt; u.state = UState.Skill; return; }
            if (u.recoverT > 0) { u.recoverT -= dt; u.atkTimer -= dt; u.state = UState.Skill; return; }
            if (u.strike != null || u.PoseFrame >= 0 || u.holdT > 0) { u.state = UState.Attack; u.atkTimer -= dt; return; }
            if (u == previewActor || u.dummy || u.IsObject)
            {
                u.state = u.animAttackT > 0 ? UState.Attack : UState.Idle;
                return;
            }
            u.atkTimer -= dt;      // the cooldown also runs while there is nobody to fight
            bool ready = u.animAttackT <= u.animDur * 0.4f;      // the contact frames are seen before the next swing starts

            // enemies with nobody left to fight rush the wall, runners never do anything else
            if (!u.isHero && (rush || u.enemy.runner))
            {
                u.state = UState.Move; u.target = null; u.facing = -1f;
                u.pos.y -= (rush ? Mathf.Max(March(u), 3.5f) * 1.4f : March(u)) * dt;
                u.pos.x = Mathf.MoveTowards(u.pos.x, Mathf.Clamp(u.pos.x, -EdgeX(u) + 0.2f, EdgeX(u) - 0.2f), dt * 3f);
                if (u.pos.y <= Db.WallY + 2.4f) HitWall(u);
                return;
            }

            // target
            u.retargetT -= dt;
            if (u.target == null || !u.target.Targetable || (u.retargetT <= 0 && (u.state != UState.Attack || u.target.IsObject)))
            {
                u.target = PickTarget(u);
                u.retargetT = 0.5f;
            }
            if (u.foe != u.target) u.foe = null;
            u.waits = false;
            if (u.target == null)
            {
                u.state = UState.Idle;
                if (!u.isHero)
                {   // walk down until the heroes are reachable
                    u.state = UState.Move; u.pos.y -= March(u) * dt;
                    if (u.pos.y < Db.WallY + 2.4f) u.pos.y = Db.WallY + 2.4f;
                }
                else if (Appearing(u) is Unit next && u.moveSpd > 0 && !AtLine(u, next))
                {   // the next monsters are just appearing: off he goes
                    u.charging = true; u.state = UState.Move; u.facing = next.pos.x < u.pos.x ? -1f : 1f;
                    ChargeTo(u, next, next.pos, dt);
                }
                return;
            }
            var t = u.target;
            float dx = t.pos.x - u.pos.x;
            if (Mathf.Abs(dx) > (u.foe == t ? 0.25f : 0.05f)) u.facing = Mathf.Sign(dx);      // in the fight a small shift does not turn it around

            if (ready && !u.isHero && !u.Marching && u.skillCdBase > 0 && u.skillTimer >= u.SkillCd && TryCastSkill(u)) return;
            for (int i = 0; i < u.actives.Count && ready; i++) if (u.actives[i].timer >= u.CdOf(u.actives[i]) && TryCastSkill(u, u.actives[i])) return;

            if (ready && u.isHero && u.atkTimer <= 0 && u.hero.id == "H_HEAL" && Mend(u)) { u.atkTimer = u.AttackInterval; u.Swing(SwingTime); return; }
            float dist = Vector2.Distance(u.pos, t.pos);
            bool inRange = dist <= u.range + t.radius + (u.foe == t ? Leash : 0f);
            // enemies first walk into the field, only then they may stop and shoot
            if (!u.isHero && !u.entered) { if (u.pos.y > EnterY(u)) { inRange = false; t = null; } else u.entered = true; }
            // heroes charge as soon as monsters appear, but only up to a line: they wait there until the enemy has come below it (or starts attacking),
            // so the fight does not happen on top of the spawn line
            // (one that has gone past the line keeps going: the target stops attacking now and then, but the hero does not stop and start with it)
            bool coming = u.isHero && !inRange && u.goesFor != t && t.pos.y > LineFor(t) && t.state != UState.Attack;
            if (coming) { u.charging = true; if (AtLine(u, t)) { u.state = UState.Idle; u.foe = null; return; } }
            else u.goesFor = t;
            if (inRange) u.charging = false;
            if (inRange && u.foe != t) { if (u.melee && !TakeStand(u, t)) inRange = false; else u.foe = t; }
            if (!inRange) u.foe = null;
            if (inRange)
            {   // in the fight: swing when the attack is ready, stand still until then (the view shows the idle frames)
                u.state = UState.Attack;
                if (u.atkTimer <= 0 && ready) { u.atkTimer = u.AttackInterval; BasicAttack(u, t); }
            }
            // out of reach with everything on cooldown: wait on the spot. Only enemies on their way into the field keep walking.
            else if (t != null && !(ready && u.CanAct) && !u.charging) u.state = UState.Idle;
            // the places around the target are all taken: stand behind the others until one is free
            else if (t != null && u.melee && !HasPlace(u, t, dt) && Queued(u, t, dist)) { u.state = UState.Idle; u.waits = true; }
            else
            {
                u.state = u.moveSpd > 0 ? UState.Move : UState.Idle;
                float step = (u.isHero ? u.MoveSpeed : March(u)) * dt;
                Vector2 to = t == null ? u.pos + Vector2.down * 99f : u.melee && u.placeOf == t ? WayTo(u, t) : t.pos, way = to - u.pos;
                if (coming) { if (u.moveSpd > 0) ChargeTo(u, t, to, dt); return; }
                u.pos += Vector2.ClampMagnitude(way.normalized * step, way.magnitude);
                ClampToField(u);
            }
        }

        /// Where heroes wait for t. An elite or a boss gets some room, or it would walk right through them to reach its own line.
        static float LineFor(Unit t) => t.Marching ? Db.EngageY - 1.8f : Db.EngageY;

        /// The hero has reached the line where it waits for monsters that are still marching in. A small shove does not make it walk again.
        static bool AtLine(Unit u, Unit t) => u.pos.y >= LineFor(t) - (u.state == UState.Move ? 0.02f : 0.4f);

        /// One step towards a monster above the line, never past the line itself.
        void ChargeTo(Unit u, Unit t, Vector2 to, float dt)
        {
            float top = Mathf.Max(u.pos.y, LineFor(t));
            u.pos += Vector2.ClampMagnitude(to - u.pos, u.MoveSpeed * dt);
            u.pos.y = Mathf.Min(u.pos.y, top);
            ClampToField(u);
        }

        /// The closest monster that is on the field but cannot be fought yet, out of u's reach: still in its spawn effect or above the edge.
        Unit Appearing(Unit u)
        {
            Unit best = null; float bd = float.MaxValue;
            foreach (var e in enemies)
            {
                if (e.dead || e.away || e.IsObject || e.stealthT > 0) continue;
                float d = (e.pos - u.pos).sqrMagnitude;
                if (d < bd) { bd = d; best = e; }
            }
            return bd > u.range * u.range ? best : null;
        }

        /// How far from the middle a unit may stand: big bodies stay further in, so they are never cut off by the side of the screen.
        static float EdgeX(Unit u) => u.IsBoss ? Db.BossHalfW : u.IsBig ? Db.EliteHalfW : Db.FieldHalfW - 0.3f;

        void ClampToField(Unit u)
        {
            u.pos.x = Mathf.Clamp(u.pos.x, -EdgeX(u), EdgeX(u));
            u.pos.y = Mathf.Max(u.pos.y, BottomY);
            if (u.isHero || u.entered) u.pos.y = Mathf.Min(u.pos.y, TopY(u));
        }

        // =====================================================================================
        // room to stand: with many units on the field not all of them fit around one target
        // =====================================================================================
        /// Bodies are drawn upright, so neighbours need less room above each other than side by side.
        const float BodyFlat = 0.85f;
        /// Share of the bodies that is kept free between two who fight the same target: normally, and when many want to get at it.
        const float RoomPack = 0.8f, RoomTight = 0.6f, RoomSqueeze = 0.4f;
        /// Who fights keeps fighting until its target is this far out of reach.
        const float Leash = 0.4f;
        const int PlaceDirs = 32;

        /// Distance between two places as it looks on the screen.
        static float Apart(Vector2 a, Vector2 b) { float x = b.x - a.x, y = (b.y - a.y) / BodyFlat; return Mathf.Sqrt(x * x + y * y); }

        List<Unit> TeamOf(Unit u) => u.isHero ? heroes : enemies;

        /// How far from the middle of t a melee unit stands: next to it, inside its own reach, with room for both bodies.
        static float Gap(Unit u, Unit t) => Mathf.Min(u.body + t.body, u.range + t.radius - 0.1f);

        /// Length of the ring around t the melee units stand on.
        static float Ring(Unit u, Unit t) => Mathf.PI * Gap(u, t) * (1f + 1f / BodyFlat);

        /// Share of the bodies to keep free around t: the more want to get at it, the closer they stand.
        float RoomAround(Unit u, Unit t)
        {
            var team = TeamOf(u); int n = 1;
            for (int i = 0; i < team.Count; i++) { var o = team[i]; if (o != u && !o.dead && o.melee && o.target == t) n++; }
            return Mathf.Clamp(0.9f * Ring(u, t) / (n * 2f * u.body), RoomTight, RoomPack);
        }

        /// How much room p leaves to the others of the team who stand there or are about to, as a share of both bodies. It stops counting below `least`.
        /// Who is much further away from its place than u has to look for another one.
        float Clearance(Unit u, Vector2 p, float least)
        {
            var team = TeamOf(u); float mine = Vector2.Distance(u.pos, p), room = 9f;
            for (int i = 0; i < team.Count && room >= least; i++)
            {
                var o = team[i];
                if (o == u || o.dead || o.waits) continue;
                if (o.state != UState.Move) room = Mathf.Min(room, Apart(o.pos, p) / (u.body + o.body));
                else if (o.placeOf != null && o.placeOf == o.target)
                {
                    Vector2 q = o.target.pos + o.place; float r = Apart(q, p) / (u.body + o.body);
                    if (r < room && Vector2.Distance(o.pos, q) <= mine + 1.5f) room = r;
                }
            }
            return room;
        }
        bool Free(Unit u, Vector2 p, float room) => Clearance(u, p, room) >= room;

        /// The closest free place around t to fight it from. When there is none but the ring is not full yet,
        /// the widest gap: the two beside it glide apart (see MakeRoom).
        bool FindPlace(Unit u, Unit t, out Vector2 place)
        {
            if (FindPlace(u, t, RoomAround(u, t), out place)) return true;
            var team = TeamOf(u); int n = 1;
            for (int i = 0; i < team.Count; i++) { var o = team[i]; if (o != u && !o.dead && o.placeOf == t && o.target == t) n++; }
            return n * 2f * u.body * RoomTight <= 0.95f * Ring(u, t) && FindPlace(u, t, RoomSqueeze, out place);
        }

        /// Sides are better than above and below, so a fight reads side-on.
        bool FindPlace(Unit u, Unit t, float room, out Vector2 place)
        {
            float gap = Gap(u, t), bd = float.MaxValue; place = default;
            var foes = u.isHero ? enemies : heroes;
            for (int i = 0; i < PlaceDirs; i++)
            {
                float a = i * 2f * Mathf.PI / PlaceDirs;
                Vector2 dir = new Vector2(Mathf.Cos(a), Mathf.Sin(a)), p = InField(u, t.pos + dir * gap);
                if (Mathf.Abs(Vector2.Distance(p, t.pos) - gap) > 0.08f) continue;      // off the field
                float d = Vector2.Distance(p, u.pos) + 0.8f * Mathf.Abs(dir.y);
                if (t.IsBoss && dir.y > 0.3f) d += 3f;      // a boss is tall and would hide who stands above it
                if (d >= bd) continue;
                for (int k = 0; k < foes.Count; k++) if (foes[k] != t && !foes[k].dead && Apart(foes[k].pos, p) < (u.body + foes[k].body) * 0.6f) d += 1.5f;
                if (d >= bd) continue;
                float free = Clearance(u, p, room);
                if (free < room) continue;
                if (free < RoomTight) d += (RoomTight - free) * 12f;
                if (d >= bd) continue;
                bd = d; place = p - t.pos;
            }
            return bd < float.MaxValue;
        }

        /// Whether u has a place around t. It keeps it while nobody else stands there, and looks again a few times a second.
        bool HasPlace(Unit u, Unit t, float dt)
        {
            if (u.IsBig) { u.place = (u.pos - t.pos).normalized * Gap(u, t); u.placeOf = t; return true; }      // big ones go straight in, the others make way
            u.placeT -= dt;
            if (u.placeT > 0f && (u.placeOf == t || u.placeOf == null)) return u.placeOf == t;
            u.placeT = 0.25f;
            if (u.placeOf == t && Free(u, t.pos + u.place, RoomSqueeze)) return true;
            u.placeOf = FindPlace(u, t, out u.place) ? t : null; u.round = 0f;
            return u.placeOf == t;
        }

        /// u has t in reach: fight from here, unless somebody already stands here and there is still a free place to walk to.
        bool TakeStand(Unit u, Unit t)
        {
            if (!u.IsBig && !Free(u, u.pos, RoomTight) && HasPlace(u, t, 0f) && Vector2.Distance(t.pos + u.place, u.pos) > 0.2f) return false;
            u.place = u.pos - t.pos; u.placeOf = t;
            return true;
        }

        /// The next step to the place around t: a place on the far side is reached around those who fight already.
        Vector2 WayTo(Unit u, Unit t)
        {
            Vector2 from = u.pos - t.pos; float gap = u.place.magnitude, dist = from.magnitude;
            float turn = Vector2.SignedAngle(from, u.place);
            if (Mathf.Abs(turn) < 50f || dist > gap + 2.5f) return t.pos + u.place;
            if (u.round == 0f) u.round = Mathf.Sign(turn);      // it does not change its mind half way
            float a = Mathf.Atan2(from.y, from.x) + u.round * 35f * Mathf.Deg2Rad;
            return t.pos + new Vector2(Mathf.Cos(a), Mathf.Sin(a)) * (gap + 1f);
        }

        /// u waits for a place around t and is close enough: right behind those who fight, or behind others who wait.
        bool Queued(Unit u, Unit t, float dist)
        {
            float slack = u.state == UState.Move ? 0f : 0.4f;      // it does not start again for a hand's breadth
            if (dist <= Gap(u, t) + 1.2f + slack) return true;
            var team = TeamOf(u); Vector2 way = t.pos - u.pos;
            for (int i = 0; i < team.Count; i++)
            {
                var o = team[i];
                if (o == u || o.dead || o.state == UState.Move) continue;
                if (Vector2.Dot(o.pos - u.pos, way) > 0f && Apart(o.pos, u.pos) < (u.body + o.body) * PackRoom(u, o) + slack) return true;
            }
            return false;
        }

        /// Whom to fight: the closest one. A melee unit that finds no place there takes another one close by that still has room.
        Unit PickTarget(Unit u)
        {
            var pool = u.isHero ? enemies : heroes; var t = Nearest(u, pool); var now = u.target;
            if (u.melee && now != null && now != t && now.Targetable && !now.IsObject && u.placeOf == now && Mathf.Sqrt(Pull(u, now)) < Mathf.Sqrt(Pull(u, t)) + 0.75f) return now;      // not worth a new way
            if (t == null || !u.melee || u.IsBig || t.IsObject || u.placeOf == t || FindPlace(u, t, out _)) return t;
            return Nearest(u, pool, Vector2.Distance(u.pos, t.pos) + 5f, true) ?? t;
        }

        /// Moves units apart that stand in each other. It only shifts them: a walking unit always gets on, and one that stands glides aside.
        void MakeRoom(float dt)
        {
            for (int i = 0; i < heroes.Count; i++)
            {
                for (int j = i + 1; j < heroes.Count; j++) if (Near(heroes[i], heroes[j])) Shove(heroes[i], heroes[j], PackRoom(heroes[i], heroes[j]));
                // heroes and monsters may close in for a fight, but not stand inside each other
                if (!rush) for (int j = 0; j < enemies.Count; j++) if (!enemies[j].enemy.runner && !enemies[j].enemy.bomber) Shove(heroes[i], enemies[j], 0.75f);
            }
            for (int i = 0; i < enemies.Count; i++) for (int j = i + 1; j < enemies.Count; j++) if (Near(enemies[i], enemies[j])) Shove(enemies[i], enemies[j], PackRoom(enemies[i], enemies[j]));
            foreach (var u in heroes) Glide(u, dt);
            foreach (var u in enemies) Glide(u, dt);
        }

        /// A pack around one target stands closer, or it would push itself out of reach.
        float PackRoom(Unit a, Unit b) => a.melee && b.melee && a.target != null && a.target == b.target ? RoomAround(a, a.target) : a.foe != null && b.foe != null ? RoomPack : 1f;

        static bool Near(Unit a, Unit b) { float d = a.body + b.body; return !a.dead && !b.dead && Mathf.Abs(a.pos.x - b.pos.x) < d && Mathf.Abs(a.pos.y - b.pos.y) < d; }

        void Shove(Unit a, Unit b, float room)
        {
            if (a.dead || a.away || a.spawnT > 0 || a.airMax > 0 || b.dead || b.away || b.spawnT > 0 || b.airMax > 0) return;
            float min = (a.body + b.body) * room;
            Vector2 d = b.pos - a.pos; d.y /= BodyFlat;
            float sq = d.sqrMagnitude;
            if (sq >= min * min) return;
            float wa = Yields(a), wb = Yields(b), sum = wa + wb;
            if (sum <= 0f) return;
            float dist = Mathf.Sqrt(sq);
            Vector2 n = dist > 0.001f ? d / dist : new Vector2(((a.uid * 7 + b.uid) % 2 == 0) ? 1 : -1, 0.3f).normalized;
            // right above each other hides the one behind: slide out to the side (in a ring around one target they glide along the ring instead)
            if (Mathf.Abs(n.x) < 0.5f && (a.foe == null || a.foe != b.foe)) n.x = (Mathf.Abs(n.x) > 0.05f ? Mathf.Sign(n.x) : (a.uid + b.uid) % 2 == 0 ? 1f : -1f) * 0.5f;
            n.y *= BodyFlat;
            Vector2 v = n * ((min - dist) * 8f / sum);
            a.shove -= v * wa; b.shove += v * wb;
        }

        /// How easily a unit is shoved aside: who walks or waits makes way for who fights, and small ones for big ones.
        static float Yields(Unit u) => u.moveSpd <= 0 || u.PoseFrame >= 0 ? 0f : (u.state == UState.Move || u.waits ? 1f : 0.2f) * (u.IsBig ? 0.15f : 1f);

        void Glide(Unit u, float dt)
        {
            Vector2 v = u.shove; u.shove = Vector2.zero;
            if (u.dead || v == Vector2.zero) return;
            bool walks = u.state == UState.Move;
            if (!walks && v.sqrMagnitude < 0.09f) return;      // hardly in the way: stand still
            Vector2 p = u.pos + Vector2.ClampMagnitude(v, walks ? 0.5f * u.MoveSpeed : 1.5f) * dt;
            p.x = Mathf.Clamp(p.x, -EdgeX(u), EdgeX(u));
            // nobody is shoved off the field; who stands beyond its edge already is not shoved further
            u.pos = new Vector2(p.x, Mathf.Clamp(p.y, Mathf.Min(u.pos.y, BottomY), Mathf.Max(u.pos.y, TopY(u))));
        }

        const float BottomY = Db.WallY + 2.4f;
        /// The highest a unit may stand: a tall monster no higher than where it came in, or the top bar covers it.
        static float TopY(Unit u) => u.isHero ? Db.FieldTop - 0.5f : Mathf.Min(Db.FieldTop - 0.5f, Db.SpawnY(u.enemy));

        /// A monster that has come down to here may stop and fight.
        static float EnterY(Unit u) => Mathf.Min(Db.FieldTop - 1.2f, TopY(u));

        Vector2 InField(Unit u, Vector2 p)
        {
            p.x = Mathf.Clamp(p.x, -EdgeX(u), EdgeX(u));
            p.y = Mathf.Clamp(p.y, BottomY, TopY(u));
            return p;
        }

        Unit Nearest(Unit u, List<Unit> pool, float within = float.MaxValue, bool withRoom = false)
        {
            Unit best = null; float bd = float.MaxValue;
            for (int i = 0; i < pool.Count; i++)
            {
                var o = pool[i];
                if (!o.Targetable) continue;
                float d = Pull(u, o);
                if (d >= bd) continue;
                if (withRoom && (o.IsObject || (o.pos - u.pos).sqrMagnitude > within * within || !FindPlace(u, o, out _))) continue;
                bd = d; best = o;
            }
            return best;
        }

        /// How far away a target is (squared); taunts bring it closer.
        static float Pull(Unit u, Unit o)
        {
            float d = (o.pos - u.pos).sqrMagnitude;
            if (o.taunt < 1f && d < 16f) d *= o.taunt;
            if (o.IsObject) d += 1e6f;      // only when no monster is left to fight
            return d;
        }

        void HitWall(Unit u)
        {
            bool costs = rush && !overrun;      // a runner that slips past heroes who still fight costs nothing
            if (costs) { overrun = true; run.hearts = Mathf.Max(0, run.hearts - 1); }
            leaked++;
            u.dead = true; u.hp = 0; u.state = UState.Dead;
            onWallHit?.Invoke(costs);
            onVfx?.Invoke("explosion_small", u.pos, 1f);
            onSfx?.Invoke("wall_hit");
            onDeath?.Invoke(u);
        }

        // =====================================================================================
        // attacks, damage, healing
        // =====================================================================================
        const float SwingTime = 0.3f, SkillSwing = 0.35f, BossSwing = 0.48f, BossRecover = 0.55f;

        /// Do something on the contact frame of the swing that starts now. Nothing happens if the unit falls before that.
        void Strike(Unit u, Action a)
        {
            if (u.strike != null) FireStrike(u);
            if (u.NoWindUp) a(); else u.strike = a;
        }

        void FireStrike(Unit u) { var a = u.strike; u.strike = null; a(); }

        /// A follow-up blow with a swing of its own, unless the unit is already busy with something else.
        void ExtraSwing(Unit u, float dur, Action a)
        {
            if (u.strike != null || u.casting != null || u.airMax > 0) { a(); return; }
            u.Swing(dur); Strike(u, a);
        }

        /// The target of a swing when it lands: the one it was aimed at, or whoever is in reach if that one is gone.
        Unit InReach(Unit u, Unit t)
        {
            float reach = u.range + 0.8f;
            if (!t.dead && Vector2.Distance(t.pos, u.pos) <= reach + t.radius) return t;
            t = Nearest(u, u.isHero ? enemies : heroes);
            return t != null && Vector2.Distance(t.pos, u.pos) <= reach + t.radius ? t : null;
        }

        void BasicAttack(Unit u, Unit t)
        {
            u.Swing(u.IsBoss ? BossSwing : SwingTime); u.basicCount++;
            onAttack?.Invoke(u);
            Strike(u, () =>
            {
                var at = InReach(u, t);
                float next = u.atkTimer;
                if (at != null) { BasicHit(u, at); u.atkTimer = Mathf.Max(u.atkTimer, next); }      // a kill does not shorten the pause after this swing
                else u.atkTimer = Mathf.Min(u.atkTimer, 0.1f);      // nobody left to hit: the swing does not count
            });
        }

        void BasicHit(Unit u, Unit t)
        {
            float dmg = u.Atk;
            if (u.isHero) { HeroAttack(u, t, dmg); return; }
            if (u.enemy.bomber) { Explode(u); return; }
            if (u.melee)
            {
                if (u.IsBoss) { BossBlow(u, t, dmg); return; }
                Damage(u, t, dmg, DmgKind.Basic);
                onVfx?.Invoke(u.enemy.hitFx, t.Struck(u.Center), 1f);
                onSfx?.Invoke("hit_melee");
                if (u.enemy.knockbackChance > 0 && Rand() < u.enemy.knockbackChance) Knockback(t, (t.pos - u.pos).normalized, 1f, 0.25f);
            }
            else
            {
            var shot = Shoot(u, t, u.enemy.proj, u.enemy.projArc > 0 ? 9f : 13f, p =>
            {
                if (u.enemy.splash > 0)
                {
                    Vector2 at = p.pos;
                    onAreaVfx?.Invoke(u.enemy.id, at, u.enemy.splash);
                    onSfx?.Invoke("hit_heavy");
                    foreach (var h in DamageRadius(heroes, at, u.enemy.splash)) Damage(u, h, dmg, DmgKind.Basic);
                    return;
                }
                if (p.target == null || p.target.dead) return;
                if (u.IsBoss) { BossBlow(u, p.target, dmg); return; }
                Damage(u, p.target, dmg, DmgKind.Basic);
                onVfx?.Invoke(u.enemy.hitFx, p.target.Struck(p.pos), 1f);
                onSfx?.Invoke("hit_arrow");
            }, u.enemy.projArc);
            if (u.enemy.id == "mon_fort_thrower") shot.from = shot.pos = u.pos + new Vector2(u.facing * 0.6f, 1.75f);      // the rock leaves the raised hand
            }
        }

        /// A boss does not poke like a creep: its plain attack throws the target back and catches everyone in its area.
        /// The hammers hit the area around the target; the anchor, the jaws and the claws sweep a cone in front of the boss.
        void BossBlow(Unit u, Unit t, float dmg)
        {
            Vector2 at = t.Center, dir = Aim(u.Center, at, Vector2.down);
            List<Unit> Ground(string fx, float r) { onAreaVfx?.Invoke(fx, at, r); return DamageRadius(heroes, at, r); }
            List<Unit> Sweep(string fx, float r, float arc) { onConeVfx?.Invoke(fx, u.Center, dir, r); return InCone(heroes, u.Center, dir, r, arc); }
            List<Unit> hit;
            switch (u.enemy.id)
            {
                case "mon_thorn_boar": hit = Ground("quake_dust", 1.6f); break;
                case "mon_fort_king": hit = Ground("quake_ice", 1.8f); break;
                case "mon_mire_gnash": hit = Sweep("cut_anchor", 3.5f, 130f); break;
                case "mon_rock_cinderjaw": hit = Sweep("cut_fire", 3.3f, 100f); break;
                case "mon_howl_moonfang": hit = Sweep("cut_moon", 3f, 120f); break;
                default: hit = DamageRadius(heroes, at, 1.3f); onVfx?.Invoke(u.enemy.hitFx, at, 1.8f); break;
            }
            if (!hit.Contains(t)) hit.Add(t);
            foreach (var h in hit)
            {
                Damage(u, h, h == t ? dmg : dmg * 0.6f, DmgKind.Basic);
                if (!h.dead) Knockback(h, h.pos - u.pos, h == t ? 0.8f : 0.5f, 0.18f);
            }
            onSfx?.Invoke("hit_heavy");
            onBossBlow?.Invoke(u);
        }

        Projectile Shoot(Unit src, Unit target, string sprite, float speed, Action<Projectile> onHit, float arc = 0f)
        {
            var p = new Projectile
            {
                src = src, target = target, sprite = sprite, speed = speed, onHit = onHit, arc = arc,
                pos = src.Center + new Vector2(src.facing * 0.4f, 0f), to = target.Center, radius = ShotRadius(sprite),
            };
            p.from = p.pos;
            projectiles.Add(p);
            onProjectile?.Invoke(p);
            return p;
        }

        Projectile ShootAt(Unit src, Vector2 to, string sprite, float speed, Action<Projectile> onHit, float arc = 0f)
        {
            var p = new Projectile
            {
                src = src, target = null, homing = false, sprite = sprite, speed = speed, onHit = onHit, arc = arc,
                pos = src.Center + new Vector2(src.facing * 0.4f, 0f), to = to, radius = ShotRadius(sprite),
            };
            p.from = p.pos;
            projectiles.Add(p);
            onProjectile?.Invoke(p);
            return p;
        }

        /// The circle of a shot, in tiles at scale 1: thin things are slim, orbs, bombs and rocks are as big as they are drawn.
        static float ShotRadius(string sprite) => sprite == "fireball" ? 0.35f : sprite.StartsWith("orb") || sprite.StartsWith("mon_") || sprite == "skull_bolt" || sprite == "boulder" || sprite == "bomb" || sprite == "pot" || sprite == "die" || sprite == "dynamite" || sprite == "gear" ? 0.28f : 0.18f;

        /// Direction from one point to another; `or` when they are the same.
        static Vector2 Aim(Vector2 from, Vector2 to, Vector2 or) => (to - from).sqrMagnitude > 0.001f ? (to - from).normalized : or;

        /// The way from a to b, as a share of it, after which a circle of radius r around c is met; < 0 = it is not.
        static float Meets(Vector2 a, Vector2 b, Vector2 c, float r)
        {
            Vector2 d = b - a, m = a - c; float cc = m.sqrMagnitude - r * r;
            if (cc <= 0f) return 0f;      // already inside
            float dd = d.sqrMagnitude, bb = Vector2.Dot(m, d), disc = bb * bb - dd * cc;
            if (dd < 1e-8f || bb >= 0f || disc < 0f) return -1f;
            float k = (-bb - Mathf.Sqrt(disc)) / dd;
            return k <= 1f ? k : -1f;
        }

        /// A shot that flies on through everyone it touches. Each enemy is hit once, at the moment the shot gets there. Its lane starts on the middle of the shooter.
        Projectile Pierce(Unit u, Vector2 dir, float length, float halfWidth, string sprite, float speed, Action<Unit> hit)
        {
            Vector2 a = u.Center, last = a; var done = new HashSet<Unit>();
            onDamageArea?.Invoke(AreaShape.Line, a, dir, length, halfWidth);
            var pr = ShootAt(u, a + dir * length, sprite, speed, null);
            pr.from = pr.pos = a + dir * 0.5f; pr.radius = halfWidth;
            pr.onMove = p =>
            {
                foreach (var e in enemies.ToArray()) if (!e.dead && !e.away && e.spawnT <= 0 && !done.Contains(e) && Meets(last, p.pos, e.Center, e.hit + halfWidth) >= 0f) { done.Add(e); hit(e); }
                last = p.pos;
            };
            return pr;
        }

        /// A shot goes this far into the circle of its target: the corners between circle and body are air.
        const float ShotDepth = 0.75f;

        void TickProjectiles(float dt)
        {
            for (int i = projectiles.Count - 1; i >= 0; i--)
            {
                var p = projectiles[i];
                bool aimed = p.homing && p.target != null && !p.target.dead;
                if (aimed) p.to = p.target.Center;
                float total = Mathf.Max(0.05f, Vector2.Distance(p.from, p.to));
                p.t += p.speed * dt / total;
                Vector2 flat = Vector2.Lerp(p.from, p.to, Mathf.Clamp01(p.t));
                Vector2 prev = p.pos;
                float swing = Mathf.Sin(Mathf.Clamp01(p.t) * Mathf.PI);
                p.pos = flat + new Vector2(0, p.arc * swing) + Vector2.Perpendicular((p.to - p.from).normalized) * (p.bow * swing);
                // it lands where the two circles meet, not in the middle of the target (a lobbed one on its way down)
                if (aimed && !p.target.away && (p.arc <= 0f || p.t > 0.5f))
                {
                    float k = Meets(prev, p.pos, p.target.Center, p.target.hit * ShotDepth + p.radius * p.scale);
                    if (k >= 0f) { p.pos = Vector2.Lerp(prev, p.pos, k); p.t = 1f; }
                }
                Vector2 v = p.pos - prev;
                if (v.sqrMagnitude > 0.000001f) p.rot = Mathf.Atan2(v.y, v.x) * Mathf.Rad2Deg;
                p.onMove?.Invoke(p);
                if (p.t >= 1f)
                {
                    p.done = true;
                    projectiles.RemoveAt(i);
                    p.onHit?.Invoke(p);
                }
            }
        }

        void TickZones(float dt)
        {
            for (int i = zones.Count - 1; i >= 0; i--)
            {
                var z = zones[i];
                z.t += dt;
                if (z.follow != null) { if (z.follow.dead) z.t = z.dur; else z.pos = z.follow.pos + z.lift; }
                if (z.onTick != null)
                {
                    z.tickT -= dt;
                    while (z.tickT <= 0 && !z.done) { z.tickT += z.tick; z.onTick(z); }
                }
                if (z.t >= z.dur)
                {
                    z.done = true;
                    zones.RemoveAt(i);
                    z.onEnd?.Invoke(z);
                }
            }
        }

        Zone AddZone(Zone z) { z.tickT = z.tick; if (z.follow != null) z.lift = z.pos - z.follow.pos; zones.Add(z); onZone?.Invoke(z); return z; }

        public void Damage(Unit src, Unit t, float amount, DmgKind kind)
        {
            if (t == null || t.dead || finished || amount <= 0) return;
            float m = 1f;
            if (src != null && !t.isHero && !VersusTraits(src, t, kind, ref m)) return;
            if (kind == DmgKind.Dot && camp.rule == "heat") m *= 1.3f;
            if (src != null)
            {
                m *= src.DmgDealtMult(kind);
                if (src.critChance > 0 && (kind == DmgKind.Basic || kind == DmgKind.Skill) && Rand() < src.critChance)
                {
                    m *= src.critMult;
                    onVfx?.Invoke("crit_hit", t.Struck(src.Center), 0.8f);
                }
            }
            if (suddenDeath) m *= rules.suddenDeathDmgMult;
            if (kind != DmgKind.True) m *= 1f - Mathf.Min(Db.DrCap, t.Amr * Db.DrPerArmor);
            m *= t.DmgTakenMult;
            float dmg = amount * m;

            float left = dmg;
            for (int i = 0; i < t.shields.Count && left > 0; i++)
            {
                var s = t.shields[i];
                float a = Mathf.Min(s.amount, left);
                s.amount -= a; left -= a;
            }
            t.hp -= left;
            t.hitFlash = 0.12f;
            onDamage?.Invoke(t, dmg, kind);
            if (src != null && !src.dead && kind != DmgKind.True)
            {
                if (src.lifesteal > 0 && kind == DmgKind.Basic) Heal(src, src, dmg * src.lifesteal);
                if (!t.isHero && t.enemy.thorns > 0 && kind == DmgKind.Basic && src.melee) Damage(t, src, dmg * t.enemy.thorns, DmgKind.True);
                if ((t.Has("iron_skin") || t.Has("spikes")) && kind == DmgKind.Basic && src.melee) Damage(t, src, dmg * 0.3f, DmgKind.True);
                if (t.hp > 0 && !t.dead && src.Has("execute") && t.hp < t.maxHp * (t.IsBig ? 0.08f : 0.2f)) { onText?.Invoke(t, "EXECUTE", Pal.Pink); t.hp = 0; }
            }
            if (t.dead) return;
            if (t.hp <= 0 && t.Has("undying") && !t.undyingUsed) { Undying(t); return; }
            if (t.hp <= 0 && t.isHero && !t.summon && SecondDawn(t)) return;
            if (t.hp <= 0) Kill(t, src);
        }

        void Kill(Unit t, Unit src)
        {
            if (t.dead) return;
            t.dead = true; t.hp = 0; t.state = UState.Dead; t.casting = null; t.skillActive = 0; t.channelT = 0; t.channel = null; t.strike = null;
            t.shields.Clear(); t.dots.Clear();
            onDeath?.Invoke(t);
            if (t.summon) { SummonDied(t); return; }
            if (t.IsObject) { onSfx?.Invoke("enemy_die"); return; }
            if (!t.isHero)
            {
                EnemyDied(t);
                if (src != null && src.summon) src = src.owner;
                killed++; run.totalKills++;
                onSfx?.Invoke("enemy_die");
                if (src != null && src.isHero)
                {
                    src.kills++; if (src.piece != null) src.piece.kills++;
                    if (src.Has("execute")) { src.FillSkills(0.5f); src.atkTimer = Mathf.Min(src.atkTimer, 0.1f); }
                }
            }
            else
            {
                onSfx?.Invoke("hero_die");
            }
        }

        public void Heal(Unit src, Unit t, float amount)
        {
            if (t == null || t.dead || amount <= 0) return;
            if (src != null) amount *= 1f + src.healPowerPct;
            if (suddenDeath) amount *= 1f - rules.suddenDeathHealCut;
            if (camp.rule == "heat" && t.isHero) amount *= 0.7f;
            float before = t.hp;
            t.hp = Mathf.Min(t.maxHp, t.hp + amount);
            if (t.hp - before >= 1f) onHeal?.Invoke(t, t.hp - before);
            float extra = amount - (t.hp - before), cap = t.maxHp * 0.25f - t.ShieldTotal;
            if (src != null && src.Has("overflow") && extra > 1f && cap > 1f) AddShield(t, Mathf.Min(extra, cap), 6f);
        }

        public void Shield(Unit src, Unit t, float amount, float time)
        {
            if (t == null || t.dead || amount <= 0) return;
            if (src != null) amount *= 1f + src.healPowerPct;
            AddShield(t, amount, time);
            onVfx?.Invoke("shield_up", t.pos, 1f);
        }

        /// Every shield goes through here. time < 0 = until broken.
        void AddShield(Unit t, float amount, float time) => t.shields.Add(new ShieldLayer { amount = suddenDeath ? amount * (1f - rules.suddenDeathShieldCut) : amount, time = time });

        /// mark = false: no stars, for a blow whose own effect already shows it.
        public void Stun(Unit t, float dur, bool mark = true)
        {
            if (t == null || t.dead || IgnoreCC || t.immuneT > 0) return;
            dur *= t.ccRes;
            if (dur > t.stunT) t.stunT = dur;
            t.stunMark |= mark;
        }

        /// A stun in a block of ice.
        public void Freeze(Unit t, float dur)
        {
            if (t == null || t.dead || IgnoreCC || t.immuneT > 0) return;
            Stun(t, dur, false);
            t.freezeT = Mathf.Max(t.freezeT, dur * t.ccRes);
        }

        public void Slow(Unit t, float pct, float dur, bool attackToo = false)
        {
            if (t == null || t.dead || IgnoreCC || t.immuneT > 0) return;
            t.slowT = Mathf.Max(t.slowT, dur * t.ccRes); t.slowMovePct = pct; t.slowAspdPct = attackToo ? pct : 0f;
        }

        public void Knockback(Unit t, Vector2 dir, float dist, float time)
        {
            if (t == null || t.dead || IgnoreCC || t.moveSpd <= 0) return;
            dist *= t.ccRes;
            if (dir.sqrMagnitude < 0.001f) dir = Vector2.up;
            t.kbVel = dir.normalized * (dist / time); t.kbT = time;
            if (t.stunT < time) t.stunT = time;
        }

        public enum AreaShape { Circle, Cone, Line }
        public Action<AreaShape, Vector2, Vector2, float, float> onDamageArea;
        public Action<Vector2, float> onSupportArea;      // heals, shields and buffs around a point

        // All areas test the hit circles of the units (Unit.Center, Unit.hit): what the area touches is hit.
        // Target searches and friendly heals also use InRadius. Only report damage queries.
        List<Unit> DamageRadius(List<Unit> pool, Vector2 c, float r)
        {
            onDamageArea?.Invoke(AreaShape.Circle, c, Vector2.zero, r, 0);
            return InRadius(pool, c, r);
        }

        /// Everyone a heal, shield or buff reaches.
        List<Unit> SupportRadius(List<Unit> pool, Vector2 c, float r)
        {
            onSupportArea?.Invoke(c, r);
            return InRadius(pool, c, r);
        }

        List<Unit> InRadius(List<Unit> pool, Vector2 c, float r)
        {
            var res = new List<Unit>();
            for (int i = 0; i < pool.Count; i++)
            {
                var o = pool[i];
                if (o.dead || o.away || o.spawnT > 0) continue;
                float rr = r + o.hit;
                if ((o.Center - c).sqrMagnitude <= rr * rr) res.Add(o);
            }
            return res;
        }

        List<Unit> InCone(List<Unit> pool, Vector2 c, Vector2 dir, float r, float arcDeg)
        {
            var res = new List<Unit>();
            onDamageArea?.Invoke(AreaShape.Cone, c, dir, r, arcDeg);
            float half = arcDeg * 0.5f * Mathf.Deg2Rad, cos = Mathf.Cos(half), sin = Mathf.Sin(half);
            foreach (var o in InRadius(pool, c, r))
            {
                Vector2 d = o.Center - c; float along = Vector2.Dot(d, dir), side = Mathf.Abs(d.x * dir.y - d.y * dir.x);
                // inside the opening, or its circle reaches over the edge of the cone
                if (along >= cos * d.magnitude || (new Vector2(along, side) - new Vector2(cos, sin) * Mathf.Clamp(along * cos + side * sin, 0f, r)).sqrMagnitude <= o.hit * o.hit) res.Add(o);
            }
            return res;
        }

        List<Unit> InLine(List<Unit> pool, Vector2 a, Vector2 dir, float length, float halfWidth)
        {
            onDamageArea?.Invoke(AreaShape.Line, a, dir, length, halfWidth);
            var res = new List<Unit>();
            for (int i = 0; i < pool.Count; i++)
            {
                var o = pool[i];
                if (o.dead || o.away || o.spawnT > 0) continue;
                Vector2 d = o.Center - a;
                float along = Vector2.Dot(d, dir), side = Mathf.Abs(d.x * dir.y - d.y * dir.x);
                float x = along - Mathf.Clamp(along, 0f, length), y = Mathf.Max(0f, side - halfWidth);
                if (x * x + y * y <= o.hit * o.hit) res.Add(o);
            }
            return res;
        }

        Unit RandomOf(List<Unit> pool)
        {
            int n = 0;
            for (int i = 0; i < pool.Count; i++) if (pool[i].Targetable) n++;
            if (n == 0) return null;
            int k = rng.Next(n);
            for (int i = 0; i < pool.Count; i++) if (pool[i].Targetable && k-- == 0) return pool[i];
            return null;
        }

        /// End-of-wave bookkeeping: the pieces let go of their battle units.
        public void ApplyEndOfWave()
        {
            foreach (var h in heroes) if (h.piece != null) h.piece.unit = null;
        }
    }
}
