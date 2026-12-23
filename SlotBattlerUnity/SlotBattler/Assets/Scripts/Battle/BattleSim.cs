using System;
using System.Collections.Generic;
using UnityEngine;

namespace SB
{
    /// Tunable balance knobs on top of the GDD numbers.
    public static class Balance
    {
        public static float EnemyHp = 1.6f, EnemyAtk = 1.25f;
        /// Waves hold few enemies now, so each normal enemy is much tougher and hits harder than its GDD stat line.
        public static float NormalHp = 3.5f, NormalAtk = 2.1f;
        public static float EliteHp = 0.5f, BossHp = 0.26f;        // the GDD elite/boss HP assumes deeper meta progress than this demo offers
        /// Extra difficulty per camp (HP x m, ATK x (1 + (m - 1) / 2)), tuned for an average player (BalanceBot skill=0.5 focus=0.6)
        /// at hero rank = camp number: about 90% wins in camp 1, 75% in camp 2, down to 45% in camps 6-7 (a good player: 97% down to 82%).
        /// The last camp has only 8 waves, hence its lower number. Check with Tools/dev/profiles.sh.
        public static float[] CampMult = { 0.35f, 0.57f, 0.88f, 1.3f, 1.42f, 1.08f, 0.72f };
        /// Enemy stats per wave: (1 + WaveStep * (wave - 1)) ^ WavePow. Teams grow a few absorbed heroes at a time, so the
        /// waves follow a power curve instead of the old exponential one (which outran any team by wave 15). It has to be this
        /// steep: a fed carry with its skills outgrows a flatter curve, and the waves after the first elite become harmless.
        public static float WaveStep = 0.2f, WavePow = 1.7f;
        public static bool EnemyArmorScalesWithWave = false;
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
        public Action<Unit> onSpawn, onDeath, onAttack, onSkill;
        public Action<Unit, float, DmgKind> onDamage;
        public Action<Unit, float> onHeal;
        public Action<Unit, string, Color> onText;
        public Action<string, Vector2, float> onVfx;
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

        public BattleSim(RunState run, bool sandbox = false)
        {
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
                    baseAtk = def.atk * m * tc, baseHp = def.hp * m * tc, baseAmr = def.amr * m * Mathf.Pow(tc, Balance.HeroArmorPow),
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

        /// Wave composition from the Level Design table: few enemies, one every half second, spread over the columns.
        void BuildSpawns()
        {
            var list = Db.WaveEnemies(camp, wave);
            normalCount = list.Count;
            float[] cols = camp.rule == "canyon" ? new[] { 0f, -0.9f, 0.9f, -1.6f, 1.6f } : new[] { 0f, -2.5f, 2.5f, -4.6f, 4.6f };
            for (int i = 0; i < list.Count; i++)
            {
                var d = list[i];
                spawns.Add(new SpawnEvent
                {
                    time = Db.FirstBatchTime + i * 0.5f,
                    def = d,
                    pos = new Vector2(Mathf.Clamp(cols[i % cols.Length] + Rand(-0.5f, 0.5f), -Db.FieldHalfW + 0.3f, Db.FieldHalfW - 0.3f), Db.FieldTop + (d.melee ? 0f : 0.6f)),
                });
                if (camp.rule == "ambush" && i % 3 == 2 && !d.runner) spawns[spawns.Count - 1].pos = new Vector2(i % 2 == 0 ? -4.9f : 4.9f, 7f + Rand(-0.6f, 0.6f));
            }
            if (kind == WaveType.Elite || kind == WaveType.Boss)
            {
                string id = kind == WaveType.Boss ? camp.boss : Db.EliteOfWave(camp, wave);
                spawns.Add(new SpawnEvent { time = Db.FirstEliteTime, def = Db.Enemy(id), pos = new Vector2(0, Db.FieldTop) });
            }
            spawns.Sort((x, y) => x.time.CompareTo(y.time));
            totalEnemies = spawns.Count;
        }

        Unit SpawnEnemy(SpawnEvent s)
        {
            var d = s.def;
            float coef = camp.coef * Db.WaveCoef(wave);
            float cm = Balance.CampMult[Mathf.Clamp(camp.index - 1, 0, Balance.CampMult.Length - 1)];
            float atkK = Balance.EnemyAtk * (1f + (cm - 1f) * 0.5f), hpK = Balance.EnemyHp * cm;
            if (d.type == EnemyType.Elite)
            {
                int block = camp.waves == 8 ? 0 : (wave - 1) / 5;
                atkK *= block == 0 ? 0.85f : block == 1 ? 0.9f : 0.95f;
                hpK *= Balance.EliteHp;
            }
            else if (d.type == EnemyType.Boss) hpK *= Balance.BossHp;
            else { hpK *= Balance.NormalHp; atkK *= Balance.NormalAtk; }
            var u = new Unit
            {
                uid = ++uidSeq, isHero = false, enemy = d, spriteId = d.sprite, scale = d.scale, melee = d.melee,
                baseAtk = d.atk * coef * atkK, baseHp = d.hp * coef * hpK,
                baseAmr = d.amr * camp.coef * (Balance.EnemyArmorScalesWithWave ? Db.WaveCoef(wave) : 1f),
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
            if (d.type == EnemyType.Normal) u.wallDamage = Mathf.Round((100f + 70f * wave) / Mathf.Max(1, normalCount));
            else if (d.type == EnemyType.Elite) u.wallDamage = wave <= 5 ? 300 : 500;
            else u.wallDamage = 5000;
            if (d.runner) u.wallDamage = Mathf.Round(u.wallDamage * 0.5f);
            enemies.Add(u);
            onSpawn?.Invoke(u);
            return u;
        }

        // =====================================================================================
        // main loop
        // =====================================================================================
        public void Step(float dt)
        {
            if (finished) return;
            time += dt;
            if (!sandbox && !overtime && time >= Db.OvertimeTime) { overtime = true; onOvertime?.Invoke(); }
            if (!started) { started = true; StartTraits(); }
            while (spawnIdx < spawns.Count && spawns[spawnIdx].time <= time) SpawnEnemy(spawns[spawnIdx++]);
            RunLater();
            TickRules(dt);

            if (!sandbox && !rush && (AliveHeroes == 0 || time >= Db.OvertimeTime + 40f)) { rush = true; foreach (var h in heroes.ToArray()) if (h.summon) Kill(h, null); onRush?.Invoke(); }   // also a failsafe: no endless battles

            for (int i = 0; i < heroes.Count; i++) TickUnit(heroes[i], dt);
            for (int i = 0; i < enemies.Count; i++) TickUnit(enemies[i], dt);
            Separate(heroes); Separate(enemies); SeparateTeams();
            TickProjectiles(dt);
            TickZones(dt);

            if (sandbox) { run.wallHp = Db.WallHp; return; }
            if (spawnIdx >= spawns.Count && AliveEnemies == 0 && later.Count == 0)
            {
                finished = true; won = run.wallHp > 0;
            }
            else if (run.wallHp <= 0) { finished = true; won = false; }
        }

        void TickUnit(Unit u, float dt)
        {
            if (u.dead) { u.deadT += dt; return; }
            if (u.spawnT > 0) { u.spawnT -= dt; return; }
            // timers
            if (u.stunT > 0) u.stunT -= dt;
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
            if (u.strike != null) { u.state = UState.Attack; u.atkTimer -= dt; return; }      // feet planted until the blow lands
            u.atkTimer -= dt;      // the cooldown also runs while there is nobody to fight
            bool ready = u.animAttackT <= u.animDur * 0.4f;      // the contact frames are seen before the next swing starts

            // enemies with nobody left to fight rush the wall, runners never do anything else
            if (!u.isHero && (rush || u.enemy.runner))
            {
                u.state = UState.Move; u.target = null; u.facing = -1f;
                u.pos.y -= (rush ? Mathf.Max(u.MoveSpeed, 3.5f) * 1.4f : u.MoveSpeed) * dt;
                u.pos.x = Mathf.MoveTowards(u.pos.x, Mathf.Clamp(u.pos.x, -Db.FieldHalfW + 0.5f, Db.FieldHalfW - 0.5f), dt * 3f);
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
                    u.state = UState.Move; u.pos.y -= u.MoveSpeed * dt;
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
            // heroes hold their ground until the enemy comes down to mid-field (or starts attacking),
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
                u.pos += dir * u.MoveSpeed * dt;
                ClampToField(u);
            }
        }

        void ClampToField(Unit u)
        {
            u.pos.x = Mathf.Clamp(u.pos.x, -Db.FieldHalfW + 0.3f, Db.FieldHalfW - 0.3f);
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
                if (Mathf.Abs(p.x) > Db.FieldHalfW - 0.3f || p.y < Db.WallY + 2.4f) d += 6f;      // off the field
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
            float wa = a.moveSpd <= 0 ? 0f : a.IsBig ? 0.2f : 1f, wb = b.moveSpd <= 0 ? 0f : b.IsBig ? 0.2f : 1f;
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
        const float SwingTime = 0.3f, SkillSwing = 0.35f;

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
            u.Swing(SwingTime); u.basicCount++;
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
                Damage(u, t, dmg, DmgKind.Basic);
                onVfx?.Invoke(u.enemy.hitFx, t.pos + new Vector2(0, 0.7f), 1f);
                onSfx?.Invoke("hit_melee");
                if (u.enemy.knockbackChance > 0 && Rand() < u.enemy.knockbackChance) Knockback(t, (t.pos - u.pos).normalized, 1f, 0.25f);
            }
            else Shoot(u, t, u.enemy.proj, u.enemy.projArc > 0 ? 9f : 13f, p =>
            {
                if (u.enemy.splash > 0)
                {
                    Vector2 at = p.to - new Vector2(0, 0.6f);
                    // the thrower's rocks rise from the ground, the others burst in the air
                    onVfx?.Invoke(u.enemy.id, u.enemy.id == "mon_fort_thrower" ? at : at + Chest, u.enemy.splash);
                    onSfx?.Invoke("hit_heavy");
                    foreach (var h in InRadius(heroes, at, u.enemy.splash)) Damage(u, h, dmg, DmgKind.Basic);
                    return;
                }
                if (p.target == null || p.target.dead) return;
                Damage(u, p.target, dmg, DmgKind.Basic);
                onVfx?.Invoke(u.enemy.hitFx, p.target.pos + new Vector2(0, 0.7f), 1f);
                onSfx?.Invoke("hit_arrow");
            }, u.enemy.projArc);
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
                p.pos = flat + new Vector2(0, p.arc * Mathf.Sin(Mathf.Clamp01(p.t) * Mathf.PI));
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

        public void Stun(Unit t, float dur)
        {
            if (t == null || t.dead || overtime || t.immuneT > 0) return;
            dur *= t.ccRes;
            if (dur > t.stunT) t.stunT = dur;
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
            float cos = Mathf.Cos(arcDeg * 0.5f * Mathf.Deg2Rad);
            foreach (var o in InRadius(pool, c, r))
            {
                Vector2 d = o.pos - c;
                if (d.sqrMagnitude < 0.36f || Vector2.Dot(d.normalized, dir) >= cos) res.Add(o);
            }
            return res;
        }

        List<Unit> InLine(List<Unit> pool, Vector2 a, Vector2 dir, float length, float halfWidth)
        {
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
