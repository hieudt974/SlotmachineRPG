using System;
using System.Collections.Generic;
using UnityEngine;

namespace SB
{
    /// Tunable balance knobs on top of the stat lines (Db.cs / Config/*.csv). Check changes with Tools/dev/profiles.sh and Tools/dev/journey.sh.
    public static class Balance
    {
        /// Stats of a creep, elite or boss = its stat line x these x the camp x the wave.
        /// Creeps come in numbers and fall fast; an elite hits like three of them; a boss takes a third of a hero's HP with one blow.
        public static float CreepHp = 1.4f, CreepAtk = 1.55f;
        public static float EliteHp = 0.38f, EliteAtk = 1.6f;
        public static float BossHp = 0.21f, BossAtk = 1.5f;
        /// Difficulty per camp, on HP and ATK alike, tuned for a team of the recommended rank (Db.RecRank): an average player wins about
        /// three first runs in four in camp 1 and one in three in camps 6-7. A team that lost comes back stronger and gets further.
        public static float[] CampMult = { 0.32f, 0.45f, 0.49f, 0.7f, 0.78f, 0.89f, 0.91f };
        /// Level of the monsters in wave 1, 2, 3 ... The steps get bigger because the team grows faster and faster (absorbing, evolutions, skills):
        /// with even steps the later waves of a camp all felt the same.
        public static float[] WaveLevel = { 1, 2, 4, 5, 6, 8, 10, 12, 14, 17, 20, 23, 26, 29, 32 };
        /// Enemy stats per level: (1 + WaveStep * (level - 1)) ^ pow. The number of enemies grows as well (Db.WaveGroups).
        public static float WaveStep = 0.2f, WaveHpPow = 1.85f, WaveAtkPow = 2.1f;
        public static float HeroArmorPow = 0.5f;              // armour grows with sqrt(level multiplier)
    }

    /// Real-time battle of one wave. Pure simulation: the view listens to the events below.
    public partial class BattleSim
    {
        public readonly RunState run;
        public readonly CampDef camp;
        public readonly int wave;
        public readonly WaveType kind;
        public readonly List<Unit> heroes = new List<Unit>();
        public readonly List<Unit> enemies = new List<Unit>();
        public readonly List<Projectile> projectiles = new List<Projectile>();
        public readonly List<Zone> zones = new List<Zone>();
        public readonly List<SpawnEvent> spawns = new List<SpawnEvent>();
        int spawnIdx, uidSeq;
        public float time;
        public bool finished, won, rush, overtime;
        public int totalEnemies, killed, leaked;
        readonly System.Random rng;

        // presentation hooks
        public Action<Unit> onSpawn, onDeath, onAttack, onSkill, onBossBlow;
        public Action<Unit, float, DmgKind> onDamage;
        public Action<Unit, float> onHeal;
        public Action<Unit, string, Color> onText;
        public Action<string, Vector2, float> onVfx;
        public Action<string, Vector2, Vector2> onAimedVfx;      // key, origin, direction: effects drawn in several directions
        /// Effects that show a damage area: the middle of the picture lies on the middle of the area and it reaches exactly as far as the blow
        /// (sheets with a `radius` in vfx.json, ArtSource/stylea/areas.py). Pass the same numbers as to the damage query.
        public Action<string, Vector2, float> onAreaVfx;                // key, middle, radius
        public Action<string, Vector2, Vector2, float> onConeVfx;       // key, origin, direction, reach
        public const float BashRadius = 2.2f;
        public Action<string> onSfx;
        public Action<Projectile> onProjectile;
        public Action<Zone> onZone;
        public Action<float> onWallHit;
        public Action onRush, onOvertime;

        int normalCount;

        /// Battle test scene: no wave spawns, no overtime / rush / end of battle; enemies come from SpawnTest.
        public readonly bool sandbox;

        public float SpeedMult => sandbox ? 1f : time >= (kind == WaveType.Normal ? Db.AutoSpeedNormal : Db.AutoSpeedElite) ? Db.AutoSpeedMult : 1f;
        public int AliveHeroes { get { int n = 0; foreach (var h in heroes) if (!h.dead && !h.summon) n++; return n; } }
        /// Heroes the player placed, without the things they build or raise.
        public int HeroCount { get { int n = 0; foreach (var h in heroes) if (!h.summon) n++; return n; } }
        public int AliveEnemies { get { int n = 0; foreach (var e in enemies) if (!e.dead) n++; return n; } }
        public int EnemiesLeft => totalEnemies - killed - leaked;

        float Rand() => (float)rng.NextDouble();
        float Rand(float a, float b) => a + (b - a) * Rand();

        /// entry: how far above the usual line the enemies come in (see RunController.StartBattle).
        public BattleSim(RunState run, bool sandbox = false, float entry = 0f)
        {
            this.entry = entry;
            this.run = run; camp = run.camp; wave = run.wave; kind = run.WaveKind;
            this.sandbox = sandbox;
            rng = new System.Random(run.rng.Next());
            BuildHeroes();
            if (!sandbox) BuildSpawns();
        }

        /// Battle test scene: spawn one enemy now, with the stats it would have in this camp and wave.
        public Unit SpawnTest(EnemyDef def, Vector2 pos)
        {
            totalEnemies++;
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
                foreach (var sk in run.SkillsOf(p)) { if (sk.Active) u.actives.Add(new SkillInst { def = sk, timer = sk.cd * 0.5f }); else u.perks.Add(sk.id); }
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
        void BuildSpawns()
        {
            float width = camp.rule == "canyon" ? 3.4f : 9.2f; int perRow = camp.rule == "canyon" ? 3 : 5, n = 0;
            foreach (var list in Db.WaveGroups(camp, wave))
            {
                var g = new List<SpawnEvent>();
                var order = new List<EnemyDef>(list);
                order.Sort((a, b) => Rank(a) != Rank(b) ? Rank(a).CompareTo(Rank(b)) : list.IndexOf(a).CompareTo(list.IndexOf(b)));
                float t = 0f;
                for (int i = 0; i < order.Count;)
                {
                    int k = 1;
                    if (order[i].type == EnemyType.Normal) while (k < perRow && i + k < order.Count) k++;      // an elite or a boss walks in alone, ahead of its escort
                    for (int j = 0; j < k; j++, n++)
                    {
                        var d = order[i + j];
                        float x = k == 1 ? 0f : (j / (k - 1f) - 0.5f) * Mathf.Min(width, 2.6f * (k - 1));
                        var e = new SpawnEvent { time = t + Rand(0f, 0.15f), def = d, pos = new Vector2(x + (d.type == EnemyType.Normal ? Rand(-0.35f, 0.35f) : 0f), Db.SpawnY(d) + entry) };
                        if (d.type == EnemyType.Normal) normalCount++;
                        if (camp.rule == "ambush" && n % 3 == 2 && !d.runner && d.type == EnemyType.Normal) e.pos = new Vector2(n % 2 == 0 ? -4.9f : 4.9f, 7f + Rand(-0.6f, 0.6f));
                        g.Add(e);
                    }
                    i += k; t += 0.6f;
                }
                g.Sort((a, b) => a.time.CompareTo(b.time));
                groups.Add(g); totalEnemies += g.Count;
            }
        }
        static int Rank(EnemyDef d) => d.type != EnemyType.Normal ? 0 : d.melee ? 1 : 2;

        /// The groups of this wave: spawn times count from the moment a group is called in.
        readonly List<List<SpawnEvent>> groups = new List<List<SpawnEvent>>();
        /// How far above the usual line the enemies enter: a taller screen shows more of the road.
        readonly float entry;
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
                    groupSize = groups[GroupsOut].Count; GroupsOut++; groupT = 0f;
                }
            }
            while (spawnIdx < spawns.Count && spawns[spawnIdx].time <= time) SpawnEnemy(spawns[spawnIdx++]);
        }
        bool AllSpawned => GroupsOut >= groups.Count && spawnIdx >= spawns.Count;

        Unit SpawnEnemy(SpawnEvent s)
        {
            var d = s.def;
            float cm = Balance.CampMult[Mathf.Clamp(camp.index - 1, 0, Balance.CampMult.Length - 1)] * camp.coef;
            float lv = Db.EnemyLevel(wave), hpK = cm * Db.LevelCoef(lv, Balance.WaveHpPow), atkK = cm * Db.LevelCoef(lv, Balance.WaveAtkPow);
            hpK *= d.type == EnemyType.Elite ? Balance.EliteHp : d.type == EnemyType.Boss ? Balance.BossHp : Balance.CreepHp;
            atkK *= d.type == EnemyType.Elite ? Balance.EliteAtk : d.type == EnemyType.Boss ? Balance.BossAtk : Balance.CreepAtk;
            var u = new Unit
            {
                uid = ++uidSeq, isHero = false, enemy = d, spriteId = d.sprite, scale = d.scale, melee = d.melee,
                baseAtk = d.atk * atkK * camp.enemyAtk, baseHp = d.hp * hpK * camp.enemyHp, baseAmr = d.amr * camp.coef * camp.enemyAmr,
                aspdRate = d.aspd, range = d.range, moveSpd = d.speed, skillCdBase = d.skillCd, ccRes = d.ccRes,
                radius = d.type == EnemyType.Normal ? Db.RadiusNormal : d.type == EnemyType.Elite ? Db.RadiusElite : Db.RadiusBoss,
                body = d.type == EnemyType.Boss ? Db.BodyBoss : d.type == EnemyType.Elite ? Db.BodyElite : d.role == "Swarmer" ? Db.BodySmall : Db.BodyNormal,
                pos = s.pos, spawnT = Db.SpawnEffectTime, facing = -1f,
            };
            if (camp.rule == "bog") u.movePct -= 0.25f;
            u.RecalcMaxHp(); u.hp = u.maxHp;
            u.atkTimer = u.AttackInterval * Rand(0.3f, 0.6f);
            u.skillTimer = u.skillCdBase * 0.4f;
            if (d.spawnShieldPct > 0) u.shields.Add(new ShieldLayer { amount = u.maxHp * d.spawnShieldPct * 0.5f, time = -1 });
            if (d.type == EnemyType.Normal) u.wallDamage = Mathf.Max(1f, Mathf.Round((100f + 70f * wave) / Mathf.Max(1, normalCount)));
            else if (d.type == EnemyType.Elite) u.wallDamage = wave <= 5 ? 300 : 500;
            else u.wallDamage = 5000;
            if (d.runner) u.wallDamage = Mathf.Round(u.wallDamage * 0.5f);
            enemies.Add(u);
            onSpawn?.Invoke(u);
            return u;
        }

        /// Speed on the way down. What enters above the field (tall screens) hurries to its edge first.
        float March(Unit u) => u.pos.y > Db.FieldTop + 0.3f ? Mathf.Max(u.MoveSpeed, 8f) : u.MoveSpeed;

        // =====================================================================================
        // main loop
        // =====================================================================================
        public void Step(float dt)
        {
            if (finished) return;
            time += dt;
            if (!sandbox && !overtime && time >= Db.OvertimeTime) { overtime = true; onOvertime?.Invoke(); }
            if (!started) { started = true; StartTraits(); }
            TickGroups(dt);
            RunLater();
            TickRules(dt);

            if (!sandbox && !rush && (AliveHeroes == 0 || time >= Db.OvertimeTime + 30f)) { rush = true; foreach (var h in heroes.ToArray()) if (h.summon) Kill(h, null); onRush?.Invoke(); }   // also a failsafe: no endless battles

            for (int i = 0; i < heroes.Count; i++) TickUnit(heroes[i], dt);
            for (int i = 0; i < enemies.Count; i++) TickUnit(enemies[i], dt);
            if (previewActor == null) { Separate(heroes); Separate(enemies); SeparateTeams(); foreach (var e in enemies) if (!e.dead) e.pos.x = Mathf.Clamp(e.pos.x, -EdgeX(e), EdgeX(e)); }
            TickProjectiles(dt);
            TickZones(dt);

            if (sandbox) { run.wallHp = Db.WallHp; return; }
            if (AllSpawned && AliveEnemies == 0 && later.Count == 0)
            {
                finished = true; won = run.wallHp > 0;
            }
            else if (run.wallHp <= 0) { finished = true; won = false; }
        }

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
            // timers
            if (u.stunT > 0) { u.stunT -= dt; if (u.stunT <= 0) u.stunMark = false; }
            if (u.freezeT > 0) u.freezeT -= dt;
            if (u.channelT > 0) u.channelT -= dt;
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
            if (u.animAttackT > 0) u.animAttackT -= dt;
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
            if (u.HardCc) { u.state = UState.Idle; return; }

            if (u.casting != null) { TickCast(u, dt); return; }
            if (u.skillActive > 0) { TickChannel(u, dt); return; }
            if (u.channelT > 0) { u.atkTimer -= dt; u.state = UState.Skill; return; }
            if (u.recoverT > 0) { u.recoverT -= dt; u.atkTimer -= dt; u.state = UState.Skill; return; }
            if (u.strike != null || u.PoseFrame >= 0) { u.state = UState.Attack; u.atkTimer -= dt; return; }
            if (u == previewActor || u.dummy)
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
            if (u.target == null || !u.target.Targetable || (u.retargetT <= 0 && u.state != UState.Attack))
            {
                u.target = Nearest(u, u.isHero ? enemies : heroes);
                u.retargetT = 0.5f;
            }
            if (u.target == null)
            {
                u.state = UState.Idle;
                if (!u.isHero)
                {   // walk down until the heroes are reachable
                    u.state = UState.Move; u.pos.y -= March(u) * dt;
                    if (u.pos.y < Db.WallY + 2.4f) u.pos.y = Db.WallY + 2.4f;
                }
                return;
            }
            var t = u.target;
            float dx = t.pos.x - u.pos.x;
            if (Mathf.Abs(dx) > 0.05f) u.facing = Mathf.Sign(dx);

            if (ready && !u.isHero && u.skillCdBase > 0 && u.skillTimer >= u.SkillCd && TryCastSkill(u)) return;
            for (int i = 0; i < u.actives.Count && ready; i++) if (u.actives[i].timer >= u.CdOf(u.actives[i]) && TryCastSkill(u, u.actives[i])) return;

            if (ready && u.isHero && u.atkTimer <= 0 && u.hero.id == "H_HEAL" && Mend(u)) { u.atkTimer = u.AttackInterval; u.Swing(SwingTime); return; }
            float dist = Vector2.Distance(u.pos, t.pos);
            bool inRange = dist <= u.range + t.radius;
            // enemies first walk into the field, only then they may stop and shoot
            if (!u.isHero && u.pos.y > Db.FieldTop - 1.2f) { inRange = false; t = null; }
            // heroes hold their ground until the enemy is well inside the field (or starts attacking),
            // so the fight happens in the middle of the screen instead of at the spawn line
            if (u.isHero && !inRange && t.pos.y > Db.EngageY && t.state != UState.Attack) { u.state = UState.Idle; return; }
            if (inRange)
            {   // in the fight: swing when the attack is ready, stand still until then (the view shows the idle frames)
                u.state = UState.Attack;
                if (u.atkTimer <= 0 && ready) { u.atkTimer = u.AttackInterval; BasicAttack(u, t); }
            }
            // out of reach with everything on cooldown: wait on the spot. Only enemies on their way into the field keep walking.
            else if (t != null && !(ready && u.CanAct)) u.state = UState.Idle;
            else
            {
                u.state = u.moveSpd > 0 ? UState.Move : UState.Idle;
                Vector2 dir = t == null ? Vector2.down : u.melee ? (FlankPos(u, t) - u.pos).normalized : (t.pos - u.pos) / Mathf.Max(0.001f, dist);
                u.pos += dir * (u.isHero ? u.MoveSpeed : March(u)) * dt;
                ClampToField(u);
            }
        }

        /// How far from the middle a unit may stand: big bodies stay further in, so they are never cut off by the side of the screen.
        static float EdgeX(Unit u) => u.IsBoss ? Db.BossHalfW : u.IsBig ? Db.EliteHalfW : Db.FieldHalfW - 0.3f;

        void ClampToField(Unit u)
        {
            u.pos.x = Mathf.Clamp(u.pos.x, -EdgeX(u), EdgeX(u));
            float minY = Db.WallY + 2.4f;
            if (u.pos.y < minY) u.pos.y = minY;
            if (u.isHero && u.pos.y > Db.FieldTop - 0.5f) u.pos.y = Db.FieldTop - 0.5f;
        }

        // Places around a target, in the order they fill up: its two sides first (so a fight reads side-on), then above and below.
        static readonly Vector2[] Flanks =
        {
            new Vector2(1f, 0f), new Vector2(-1f, 0f), new Vector2(0.5f, 0.87f), new Vector2(-0.5f, 0.87f), new Vector2(0.5f, -0.87f), new Vector2(-0.5f, -0.87f),
        };

        /// Where a melee unit stands to hit t: next to it, inside its own reach, with room for both bodies.
        Vector2 FlankPos(Unit u, Unit t)
        {
            float gap = Mathf.Min(u.body + t.body, u.range + t.radius - 0.1f);
            if (u.flankOf != t || u.flank < 0) { u.flank = PickFlank(u, t, gap); u.flankOf = t; }
            return t.pos + Flanks[u.flank] * gap;
        }

        int PickFlank(Unit u, Unit t, float gap)
        {
            int best = 0; float bd = float.MaxValue;
            var team = u.isHero ? heroes : enemies;
            for (int i = 0; i < Flanks.Length; i++)
            {
                Vector2 p = t.pos + Flanks[i] * gap;
                float d = Vector2.Distance(p, u.pos) + (i < 2 ? 0f : 0.8f);
                if (Mathf.Abs(p.x) > EdgeX(u) || p.y < Db.WallY + 2.4f) d += 6f;      // off the field
                if (t.IsBoss && Flanks[i].y > 0) d += 3f;      // a boss is tall and would hide who stands above it
                for (int k = 0; k < team.Count; k++)
                {
                    var o = team[k];
                    if (o != u && !o.dead && o.flankOf == t && o.target == t && o.flank == i) d += 4f;      // taken
                }
                if (d < bd) { bd = d; best = i; }
            }
            return best;
        }

        /// Bodies are drawn upright, so neighbours need less room above each other than side by side.
        const float BodyFlat = 0.85f;

        void Separate(List<Unit> list)
        {
            for (int i = 0; i < list.Count; i++)
                for (int j = i + 1; j < list.Count; j++)
                {
                    var a = list[i]; var b = list[j];
                    // a pack around one target stands closer, or it would push itself out of reach
                    bool pack = a.melee && b.melee && a.target != null && a.target == b.target;
                    PushApart(a, b, pack ? 0.8f : 1f, 0.35f);
                }
        }

        /// Heroes and monsters may close in for a fight, but not stand inside each other.
        void SeparateTeams()
        {
            for (int i = 0; i < heroes.Count; i++)
                for (int j = 0; j < enemies.Count; j++)
                {
                    var e = enemies[j];
                    if (rush || e.enemy.runner || e.enemy.bomber) continue;
                    PushApart(heroes[i], e, 0.75f, 0.2f);
                }
        }

        void PushApart(Unit a, Unit b, float room, float strength)
        {
            if (a.dead || a.spawnT > 0 || a.airMax > 0 || b.dead || b.spawnT > 0 || b.airMax > 0) return;
            float min = (a.body + b.body) * room;
            Vector2 d = b.pos - a.pos; d.y /= BodyFlat;
            float sq = d.sqrMagnitude;
            if (sq >= min * min) return;
            float dist = Mathf.Sqrt(sq);
            Vector2 n = dist > 0.001f ? d / dist : new Vector2(((a.uid * 7 + b.uid) % 2 == 0) ? 1 : -1, 0.3f).normalized;
            // right above each other hides the one behind: slide out to the side
            if (Mathf.Abs(n.x) < 0.5f) n.x = (Mathf.Abs(n.x) > 0.05f ? Mathf.Sign(n.x) : (a.uid + b.uid) % 2 == 0 ? 1f : -1f) * 0.5f;
            n.y *= BodyFlat;
            float push = (min - dist) * 0.5f * strength;
            float wa = a.moveSpd <= 0 || a.PoseFrame >= 0 ? 0f : a.IsBig ? 0.2f : 1f;
            float wb = b.moveSpd <= 0 || b.PoseFrame >= 0 ? 0f : b.IsBig ? 0.2f : 1f;
            a.pos -= n * push * wa; b.pos += n * push * wb;
        }

        Unit Nearest(Unit u, List<Unit> pool)
        {
            Unit best = null; float bd = float.MaxValue;
            for (int i = 0; i < pool.Count; i++)
            {
                var o = pool[i];
                if (!o.Targetable) continue;
                float d = (o.pos - u.pos).sqrMagnitude;
                if (o.taunt < 1f && d < 16f) d *= o.taunt;
                if (d < bd) { bd = d; best = o; }
            }
            return best;
        }

        void HitWall(Unit u)
        {
            run.wallHp = Mathf.Max(0, run.wallHp - Mathf.RoundToInt(u.wallDamage));
            leaked++;
            u.dead = true; u.hp = 0; u.state = UState.Dead;
            onWallHit?.Invoke(u.wallDamage);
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
                onVfx?.Invoke(u.enemy.hitFx, t.pos + new Vector2(0, 0.7f), 1f);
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
                onVfx?.Invoke(u.enemy.hitFx, p.target.pos + new Vector2(0, 0.7f), 1f);
                onSfx?.Invoke("hit_arrow");
            }, u.enemy.projArc);
            if (u.enemy.id == "mon_fort_thrower") shot.from = shot.pos = u.pos + new Vector2(u.facing * 0.6f, 1.75f);      // the rock leaves the raised hand
            }
        }

        /// A boss does not poke like a creep: its plain attack throws the target back and catches everyone in its area.
        /// The hammers hit the ground around the target; the anchor, the jaws and the claws sweep a cone in front of the boss.
        void BossBlow(Unit u, Unit t, float dmg)
        {
            Vector2 dir = (t.pos - u.pos).sqrMagnitude > 0.001f ? (t.pos - u.pos).normalized : Vector2.down;
            List<Unit> Ground(string fx, float r) { onAreaVfx?.Invoke(fx, t.pos, r); return DamageRadius(heroes, t.pos, r); }
            List<Unit> Sweep(string fx, float r, float arc) { onConeVfx?.Invoke(fx, u.pos, dir, r); return InCone(heroes, u.pos, dir, r, arc); }
            List<Unit> hit;
            switch (u.enemy.id)
            {
                case "mon_thorn_boar": hit = Ground("quake_dust", 1.6f); break;
                case "mon_fort_king": hit = Ground("quake_ice", 1.8f); break;
                case "mon_mire_gnash": hit = Sweep("cut_anchor", 3.5f, 130f); break;
                case "mon_rock_cinderjaw": hit = Sweep("cut_fire", 3.3f, 100f); break;
                case "mon_howl_moonfang": hit = Sweep("cut_moon", 3f, 120f); break;
                default: hit = DamageRadius(heroes, t.pos, 1.3f); onVfx?.Invoke(u.enemy.hitFx, t.pos + new Vector2(0, 0.7f), 1.8f); break;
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
                pos = src.pos + new Vector2(src.facing * 0.4f, 0.9f), to = target.pos + new Vector2(0, 0.6f),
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
                pos = src.pos + new Vector2(src.facing * 0.4f, 0.9f), to = to,
            };
            p.from = p.pos;
            projectiles.Add(p);
            onProjectile?.Invoke(p);
            return p;
        }

        static readonly Vector2 PierceLift = new Vector2(0, 0.35f);      // how high a piercing shot flies above the feet; its lane lies at the same height

        /// A shot that flies on through everyone in its lane. Each enemy is hit once, at the moment the shot gets there.
        Projectile Pierce(Unit u, Vector2 dir, float length, float halfWidth, string sprite, float speed, Action<Unit> hit)
        {
            Vector2 a = u.pos + PierceLift; var done = new HashSet<Unit>();
            onDamageArea?.Invoke(AreaShape.Line, a, dir, length, halfWidth);
            var pr = ShootAt(u, a + dir * length, sprite, speed, null);
            pr.from = pr.pos = a + dir * 0.5f;
            pr.onMove = p =>
            {
                float front = Vector2.Dot(p.pos - a, dir);
                foreach (var e in InLine(enemies, a, dir, front, halfWidth, false))
                    if (Vector2.Dot(e.pos - a, dir) >= front - 1.4f && done.Add(e)) hit(e);
            };
            return pr;
        }

        void TickProjectiles(float dt)
        {
            for (int i = projectiles.Count - 1; i >= 0; i--)
            {
                var p = projectiles[i];
                if (p.homing && p.target != null && !p.target.dead) p.to = p.target.pos + new Vector2(0, 0.6f);
                float total = Mathf.Max(0.05f, Vector2.Distance(p.from, p.to));
                p.t += p.speed * dt / total;
                Vector2 flat = Vector2.Lerp(p.from, p.to, Mathf.Clamp01(p.t));
                Vector2 prev = p.pos;
                float swing = Mathf.Sin(Mathf.Clamp01(p.t) * Mathf.PI);
                p.pos = flat + new Vector2(0, p.arc * swing) + Vector2.Perpendicular((p.to - p.from).normalized) * (p.bow * swing);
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
                if (z.follow != null) { if (z.follow.dead) z.t = z.dur; else z.pos = z.follow.pos; }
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

        Zone AddZone(Zone z) { z.tickT = z.tick; zones.Add(z); onZone?.Invoke(z); return z; }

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
                    onVfx?.Invoke("crit_hit", t.pos + new Vector2(0, 0.7f), 0.8f);
                }
            }
            if (overtime) m *= Db.OvertimeDmgMult;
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
            t.dead = true; t.hp = 0; t.state = UState.Dead; t.casting = null; t.skillActive = 0; t.strike = null;
            t.shields.Clear(); t.dots.Clear();
            onDeath?.Invoke(t);
            if (t.summon) { SummonDied(t); return; }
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
            if (overtime) amount *= Db.OvertimeHealMult;
            if (camp.rule == "heat" && t.isHero) amount *= 0.7f;
            float before = t.hp;
            t.hp = Mathf.Min(t.maxHp, t.hp + amount);
            if (t.hp - before >= 1f) onHeal?.Invoke(t, t.hp - before);
            float extra = amount - (t.hp - before), cap = t.maxHp * 0.25f - t.ShieldTotal;
            if (src != null && src.Has("overflow") && extra > 1f && cap > 1f) t.shields.Add(new ShieldLayer { amount = Mathf.Min(extra, cap), time = 6f });
        }

        public void Shield(Unit src, Unit t, float amount, float time)
        {
            if (t == null || t.dead || amount <= 0) return;
            if (src != null) amount *= 1f + src.healPowerPct;
            if (overtime) amount *= Db.OvertimeHealMult;
            t.shields.Add(new ShieldLayer { amount = amount, time = time });
            onVfx?.Invoke("shield_up", t.pos, 1f);
        }

        /// mark = false: no stars, for a blow whose own effect already shows it.
        public void Stun(Unit t, float dur, bool mark = true)
        {
            if (t == null || t.dead || overtime || t.immuneT > 0) return;
            dur *= t.ccRes;
            if (dur > t.stunT) t.stunT = dur;
            t.stunMark |= mark;
        }

        /// A stun in a block of ice.
        public void Freeze(Unit t, float dur)
        {
            if (t == null || t.dead || overtime || t.immuneT > 0) return;
            Stun(t, dur, false);
            t.freezeT = Mathf.Max(t.freezeT, dur * t.ccRes);
        }

        public void Slow(Unit t, float pct, float dur, bool attackToo = false)
        {
            if (t == null || t.dead || overtime || t.immuneT > 0) return;
            t.slowT = Mathf.Max(t.slowT, dur * t.ccRes); t.slowMovePct = pct; t.slowAspdPct = attackToo ? pct : 0f;
        }

        public void Knockback(Unit t, Vector2 dir, float dist, float time)
        {
            if (t == null || t.dead || overtime || t.moveSpd <= 0) return;
            dist *= t.ccRes;
            if (dir.sqrMagnitude < 0.001f) dir = Vector2.up;
            t.kbVel = dir.normalized * (dist / time); t.kbT = time;
            if (t.stunT < time) t.stunT = time;
        }

        public enum AreaShape { Circle, Cone, Line }
        public Action<AreaShape, Vector2, Vector2, float, float> onDamageArea;
        public Action<Vector2, float> onSupportArea;      // heals, shields and buffs around a point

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
                if (o.dead || o.spawnT > 0) continue;
                float rr = r + o.radius;
                if ((o.pos - c).sqrMagnitude <= rr * rr) res.Add(o);
            }
            return res;
        }

        List<Unit> InCone(List<Unit> pool, Vector2 c, Vector2 dir, float r, float arcDeg)
        {
            var res = new List<Unit>();
            onDamageArea?.Invoke(AreaShape.Cone, c, dir, r, arcDeg);
            float cos = Mathf.Cos(arcDeg * 0.5f * Mathf.Deg2Rad);
            foreach (var o in InRadius(pool, c, r))
            {
                Vector2 d = o.pos - c;
                if (d.sqrMagnitude < 0.36f || Vector2.Dot(d.normalized, dir) >= cos) res.Add(o);
            }
            return res;
        }

        List<Unit> InLine(List<Unit> pool, Vector2 a, Vector2 dir, float length, float halfWidth, bool report = true)
        {
            if (report) onDamageArea?.Invoke(AreaShape.Line, a, dir, length, halfWidth);
            var res = new List<Unit>();
            for (int i = 0; i < pool.Count; i++)
            {
                var o = pool[i];
                if (o.dead || o.spawnT > 0) continue;
                Vector2 d = o.pos - a;
                float along = Vector2.Dot(d, dir);
                if (along < -o.radius || along > length + o.radius) continue;
                float side = Mathf.Abs(d.x * dir.y - d.y * dir.x);
                if (side <= halfWidth + o.radius) res.Add(o);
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
