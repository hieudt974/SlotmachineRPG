using System;
using System.Collections.Generic;
using UnityEngine;

namespace SB
{
    /// Tunable balance knobs on top of the GDD numbers.
    public static class Balance
    {
        public static float EnemyHp = 1.6f, EnemyAtk = 1.25f;
        public static float EliteHp = 0.8f, BossHp = 0.55f;        // the GDD elite/boss HP assumes deeper meta progress than this demo offers
        /// Extra difficulty per camp (HP x m, ATK x (1 + (m - 1) / 2)), tuned with BalanceBot so that each camp asks for about one more hero level.
        public static float[] CampMult = { 1f, 1.8f, 0.62f, 1.3f, 1.4f, 1.8f, 8f };
        public static bool EnemyArmorScalesWithWave = false;
        public static float HeroArmorTierPow = 0.5f;              // armour grows with sqrt(tier coef)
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

        // card timers
        float springT, stormT, manaT, boulderT, starT;
        bool candleDone, hornDone, lastStandDone;
        Unit oathUnit;
        int normalCount;

        /// Battle test scene: no wave spawns, no overtime / rush / end of battle; enemies come from SpawnTest.
        public readonly bool sandbox;

        public float SpeedMult => sandbox ? 1f : time >= (kind == WaveType.Normal ? Db.AutoSpeedNormal : Db.AutoSpeedElite) ? Db.AutoSpeedMult : 1f;
        public int AliveHeroes { get { int n = 0; foreach (var h in heroes) if (!h.dead) n++; return n; } }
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
            int tierSum = 0, maxTier = 0, minTier = 99;
            for (int i = 0; i < run.field.Length; i++)
            {
                var p = run.field[i];
                if (p == null) continue;
                tierSum += p.tier; maxTier = Mathf.Max(maxTier, p.tier); minTier = Mathf.Min(minTier, p.tier);
            }
            Unit champion = null;
            for (int i = 0; i < run.field.Length; i++)
            {
                var p = run.field[i];
                if (p == null) continue;
                var def = run.deck[p.deckIdx]; var sv = run.deckSave[p.deckIdx];
                float m = Db.LevelMult(Mathf.Max(1, sv.level)) * Db.StarMult(sv.star);
                float tc = Db.TierCoef[p.tier];
                var u = new Unit
                {
                    uid = ++uidSeq, isHero = true, hero = def, piece = p, tier = p.tier, star = sv.star, spriteId = def.sprite,
                    role = def.role, melee = def.melee,
                    baseAtk = def.atk * m * tc, baseHp = def.hp * m * tc, baseAmr = def.amr * m * Mathf.Pow(tc, Balance.HeroArmorTierPow),
                    aspdRate = def.aspd, range = def.range, moveSpd = def.moveSpd, radius = Db.RadiusNormal, skillCdBase = def.skillCd,
                    pos = RunState.SlotPos(new Loc(false, i)),
                };
                u.atkPct += p.bonusAtk; u.movePct += p.bonusMove;
                ApplyStaticCards(u, tierSum);
                if (run.Has("rlt_champion_cape") && p.tier == maxTier && champion == null) { champion = u; u.atkPct += 2f; u.hpPct += 2f; }
                if (run.Has("rlt_squire_oath") && p.tier == minTier && oathUnit == null) oathUnit = u;
                u.RecalcMaxHp(); u.hp = u.maxHp;
                u.atkTimer = u.AttackInterval * Rand(0.1f, 0.4f);
                if (u.star >= 1 && def.id == "H_FLAGMAN") u.skillTimer = u.SkillCd * 0.5f;
                if (run.Has("rlt_sundial")) u.skillTimer = Mathf.Max(u.skillTimer, u.SkillCd * 0.5f);
                if (run.Has("rlt_untouched_quiver") && !u.melee) u.AddBuff("quiver", -1, atk: 0.35f);
                p.unit = u; p.kills = 0;
                heroes.Add(u);
            }
            if (oathUnit != null) foreach (var h in heroes) h.AddBuff("oath", -1, aspd: 0.4f, move: 0.4f);
        }

        void ApplyStaticCards(Unit u, int tierSum)
        {
            int n;
            if ((n = run.CardCount("rlt_war_drum")) > 0) u.atkPct += 0.10f * n;
            if ((n = run.CardCount("rlt_swift_gauntlets")) > 0) u.aspdPct += 0.15f * n;
            if ((n = run.CardCount("rlt_hearty_stew")) > 0) u.hpPct += 0.10f * n;
            if ((n = run.CardCount("rlt_iron_buckler")) > 0) u.dr += 0.05f * n;
            CardInst c;
            if ((c = run.GetCard("rlt_whetstone")) != null) u.atkPct += Mathf.Min(0.35f, 0.07f * c.counter);
            if ((c = run.GetCard("rlt_ration_pack")) != null) u.hpPct += Mathf.Min(0.35f, 0.07f * c.counter);
            if ((c = run.GetCard("rlt_drill_manual")) != null) u.aspdPct += Mathf.Min(0.5f, 0.10f * c.counter);
            if ((c = run.GetCard("rlt_laurel_wreath")) != null) { u.atkPct += 0.02f * c.counter; u.hpPct += 0.02f * c.counter; }
            if (run.Has("rlt_brawler_knuckles")) u.basicDmgPct += 0.3f;
            if (run.Has("rlt_arcane_tome")) u.skillDmgPct += 0.4f;
            if (run.Has("rlt_saint_relic")) u.healPowerPct += 0.6f;
            if (run.Has("rlt_bulwark_plate") && u.role == Role.Tanker) u.hpPct += 0.5f;
            if (run.Has("rlt_war_paint") && u.role == Role.Attacker) { u.atkPct += 0.2f; u.hpPct += 0.2f; }
            if (run.Has("rlt_war_chest")) { u.atkPct += 0.02f * run.cards.Count; u.hpPct += 0.02f * run.cards.Count; }
            if (run.Has("rlt_focus_prism") && u.role == Role.Support) u.cdMult *= 0.75f;
            if (run.Has("rlt_shard_crimson")) u.atkPct += 0.2f;
            if (run.Has("rlt_shard_azure")) u.hpPct += 0.2f;
            if (run.Has("rlt_shard_verdant")) u.aspdPct += 0.3f;
            if (run.Has("rlt_shard_violet")) u.cdr += 0.10f;
            if (run.Has("rlt_four_shard_crown")) { u.atkPct += 0.5f; u.hpPct += 0.5f; u.cdr += 0.3f; u.aspdPct += 1f; }
            if (run.Has("rlt_campfire_pact")) { float v = Mathf.Max(0f, 0.20f - 0.05f * run.campfireDeaths); u.atkPct += v; u.hpPct += v; }
            if (run.Has("rlt_chain_of_command")) { u.atkPct += 0.03f * tierSum; u.hpPct += 0.03f * tierSum; }
        }

        /// Wave composition from the Level Design budget: count = MAX(1, ROUND(budget * pct / weight)).
        void BuildSpawns()
        {
            var b = Db.Budget(camp, wave);
            var list = new List<EnemyDef>();
            for (int s = 0; s < b.pct.Length && s < camp.slots.Length; s++)
            {
                var def = Db.Enemy(camp.slots[s]);
                int count = Mathf.Max(1, Mathf.RoundToInt(b.budget * b.pct[s] / 100f / def.weight));
                for (int i = 0; i < count; i++) list.Add(def);
            }
            normalCount = list.Count;
            // shuffle lightly so turns mix enemy kinds but keep melee in front
            int turns = Mathf.Max(1, Db.SpawnTurns(camp, wave));
            var perTurn = new List<EnemyDef>[turns];
            for (int t = 0; t < turns; t++) perTurn[t] = new List<EnemyDef>();
            for (int i = 0; i < list.Count; i++) perTurn[i % turns].Add(list[i]);
            float[] cols = { -5f, -2.5f, 0f, 2.5f, 5f };
            for (int t = 0; t < turns; t++)
            {
                float t0 = Db.FirstBatchTime + t * Db.BatchInterval;
                var q = perTurn[t];
                int idx = 0; int pack = 0;
                while (idx < q.Count)
                {
                    // one pack per column, max 6 light or 3 heavy enemies; next packs follow 1.2 s later
                    for (int c = 0; c < cols.Length && idx < q.Count; c++)
                    {
                        int col = (c * 2 + pack) % cols.Length;
                        var def = q[idx];
                        int size = def.weight < 2f ? 3 : 2;
                        for (int k = 0; k < size && idx < q.Count; k++, idx++)
                        {
                            var d = q[idx];
                            spawns.Add(new SpawnEvent
                            {
                                time = t0 + pack * 1.6f + k * 0.35f,
                                def = d,
                                pos = new Vector2(Mathf.Clamp(cols[col] + Rand(-0.5f, 0.5f), -Db.FieldHalfW + 0.3f, Db.FieldHalfW - 0.3f), Db.FieldTop + (d.melee ? 0f : 0.6f)),
                            });
                        }
                    }
                    pack++;
                }
            }
            if (kind == WaveType.Elite || kind == WaveType.Boss)
            {
                string id = kind == WaveType.Boss ? camp.boss : Db.EliteOfWave(camp, wave);
                spawns.Add(new SpawnEvent { time = run.elitesSeen == 0 ? Db.FirstEliteTime : Db.EliteBossTime, def = Db.Enemy(id), pos = new Vector2(0, Db.FieldTop) });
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
            var u = new Unit
            {
                uid = ++uidSeq, isHero = false, enemy = d, spriteId = d.sprite, scale = d.scale, melee = d.melee,
                baseAtk = d.atk * coef * atkK, baseHp = d.hp * coef * hpK,
                baseAmr = d.amr * camp.coef * (Balance.EnemyArmorScalesWithWave ? Db.WaveCoef(wave) : 1f),
                aspdRate = d.aspd, range = d.range, moveSpd = d.speed, skillCdBase = d.skillCd, ccRes = d.ccRes,
                radius = d.type == EnemyType.Normal ? Db.RadiusNormal : d.type == EnemyType.Elite ? Db.RadiusElite : Db.RadiusBoss,
                pos = s.pos, spawnT = Db.SpawnEffectTime, facing = -1f,
            };
            u.RecalcMaxHp(); u.hp = u.maxHp;
            u.atkTimer = u.AttackInterval * Rand(0.3f, 0.6f);
            u.skillTimer = u.skillCdBase * 0.4f;
            if (d.spawnShieldPct > 0) u.shields.Add(new ShieldLayer { amount = u.maxHp * d.spawnShieldPct * 0.5f, time = -1 });
            if (d.type == EnemyType.Normal) u.wallDamage = Mathf.Round((100f + 70f * wave) / Mathf.Max(1, normalCount));
            else if (d.type == EnemyType.Elite) u.wallDamage = run.elitesSeen == 0 ? 300 : 500;
            else u.wallDamage = 5000;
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
            while (spawnIdx < spawns.Count && spawns[spawnIdx].time <= time) SpawnEnemy(spawns[spawnIdx++]);

            if (!sandbox && !rush && (AliveHeroes == 0 || time >= Db.OvertimeTime + 40f)) { rush = true; onRush?.Invoke(); }   // also a failsafe: no endless battles

            TickCards(dt);
            for (int i = 0; i < heroes.Count; i++) TickUnit(heroes[i], dt);
            for (int i = 0; i < enemies.Count; i++) TickUnit(enemies[i], dt);
            Separate(heroes); Separate(enemies);
            TickProjectiles(dt);
            TickZones(dt);

            if (sandbox) { run.wallHp = Db.WallHp; return; }
            if (spawnIdx >= spawns.Count && AliveEnemies == 0)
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
            if (u.airT > 0) u.airT -= dt;
            if (u.slowT > 0) u.slowT -= dt;
            if (u.stealthT > 0) { u.stealthT -= dt; if (u.stealthT <= 0) u.RemoveBuff("stealth"); }
            if (u.vulnT > 0) u.vulnT -= dt;
            if (u.hitFlash > 0) u.hitFlash -= dt;
            if (u.animAttackT > 0) u.animAttackT -= dt;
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
            if (u.isHero && u.star >= 1 && u.hero.id == "H_DEVOURER")
            {
                u.regenT += dt;
                if (u.regenT >= 5f) { u.regenT -= 5f; Heal(u, u, u.maxHp * 0.025f); }
            }

            // skill cooldown runs unless a channel is active
            if (u.skillCdBase > 0 && u.skillActive <= 0 && u.casting == null) u.skillTimer = Mathf.Min(u.SkillCd, u.skillTimer + dt);
            if (u.HardCc) { u.state = UState.Idle; return; }

            if (u.casting != null) { TickCast(u, dt); return; }
            if (u.skillActive > 0) { TickChannel(u, dt); return; }

            // enemies with nobody left to fight rush the wall
            if (!u.isHero && rush)
            {
                u.state = UState.Move; u.target = null; u.facing = -1f;
                u.pos.y -= Mathf.Max(u.MoveSpeed, 3.5f) * 1.4f * dt;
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

            if (u.skillCdBase > 0 && u.skillTimer >= u.SkillCd && TryCastSkill(u)) return;

            u.atkTimer -= dt;
            float dist = Vector2.Distance(u.pos, t.pos);
            bool inRange = dist <= u.range + t.radius;
            // enemies first walk into the field, only then they may stop and shoot
            if (!u.isHero && u.pos.y > Db.FieldTop - 1.2f) { inRange = false; t = null; }
            // heroes hold their ground until the enemy comes down to mid-field (or starts attacking),
            // so the fight happens in the middle of the screen instead of at the spawn line
            if (u.isHero && !inRange && t.pos.y > Db.EngageY && t.state != UState.Attack) { u.state = UState.Idle; return; }
            if (inRange)
            {
                u.state = UState.Attack;
                if (u.atkTimer <= 0) { BasicAttack(u, t); u.atkTimer = u.AttackInterval; }
            }
            else
            {
                u.state = UState.Move;
                Vector2 dir = t != null ? (t.pos - u.pos) / Mathf.Max(0.001f, dist) : Vector2.down;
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

        void Separate(List<Unit> list)
        {
            for (int i = 0; i < list.Count; i++)
            {
                var a = list[i];
                if (a.dead || a.spawnT > 0) continue;
                for (int j = i + 1; j < list.Count; j++)
                {
                    var b = list[j];
                    if (b.dead || b.spawnT > 0) continue;
                    float min = (a.radius + b.radius) * 1.15f;
                    Vector2 d = b.pos - a.pos;
                    float sq = d.sqrMagnitude;
                    if (sq >= min * min) continue;
                    float dist = Mathf.Sqrt(sq);
                    Vector2 n = dist > 0.001f ? d / dist : new Vector2(((a.uid * 7 + b.uid) % 2 == 0) ? 1 : -1, 0.3f).normalized;
                    float push = (min - dist) * 0.5f * 0.35f;
                    float wa = a.IsBig ? 0.2f : 1f, wb = b.IsBig ? 0.2f : 1f;
                    a.pos -= n * push * wa; b.pos += n * push * wb;
                }
            }
        }

        Unit Nearest(Unit u, List<Unit> pool)
        {
            Unit best = null; float bd = float.MaxValue;
            for (int i = 0; i < pool.Count; i++)
            {
                var o = pool[i];
                if (!o.Targetable) continue;
                float d = (o.pos - u.pos).sqrMagnitude;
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
        void BasicAttack(Unit u, Unit t)
        {
            u.animAttackT = 0.3f; u.basicCount++;
            onAttack?.Invoke(u);
            float dmg = u.Atk;
            if (u.melee)
            {
                Damage(u, t, dmg, DmgKind.Basic);
                onVfx?.Invoke(u.isHero ? "hit_slash" : "hit_spark", t.pos + new Vector2(0, 0.7f), 1f);
                onSfx?.Invoke("hit_melee");
                if (!u.isHero && u.enemy.knockbackChance > 0 && Rand() < u.enemy.knockbackChance) Knockback(t, (t.pos - u.pos).normalized, 1f, 0.25f);
            }
            else
            {
                string sprite = !u.isHero ? "arrow" : ProjectileSprite(u.hero.id);
                Shoot(u, t, sprite, 13f, p =>
                {
                    if (p.target == null || p.target.dead) return;
                    Damage(u, p.target, dmg, DmgKind.Basic);
                    onVfx?.Invoke("hit_spark", p.target.pos + new Vector2(0, 0.7f), 1f);
                    onSfx?.Invoke("hit_arrow");
                });
            }
        }

        static string ProjectileSprite(string heroId)
        {
            switch (heroId)
            {
                case "H_SPLASH": return "bomb";
                case "H_LASERBEAM": return "orb_arcane";
                case "H_RADIANCE": return "orb_holy";
                case "H_SLOW": return "orb_ice";
                case "H_SPLASHPOTION": return "potion";
                case "H_ZEUS": return "lightning_small";
                case "H_MISSILE": return "spark";
                default: return "arrow";
            }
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
            if (src != null)
            {
                m *= src.DmgDealtMult(kind);
                if (src.isHero)
                {
                    if (t.HasDebuff && run.Has("rlt_opportunist_blade")) m *= 1.3f;
                    if (t.ShieldTotal > 0 && run.Has("rlt_siege_pick")) src.AddBuff("siege", 4f, dmg: 0.5f);
                }
            }
            if (overtime) m *= Db.OvertimeDmgMult;
            if (kind != DmgKind.True) m *= 1f - Mathf.Min(Db.DrCap, t.Amr * Db.DrPerArmor);
            m *= t.DmgTakenMult;
            float dmg = amount * m;

            if (t.isHero && !t.damagedThisWave)
            {
                t.damagedThisWave = true;
                if (!t.melee)
                {
                    t.RemoveBuff("quiver");
                    if (run.Has("rlt_guardian_mantle")) Shield(t, t, t.Atk * 2f, -1);
                }
            }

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
            if (t.hp <= 0) Kill(t, src);
        }

        void Kill(Unit t, Unit src)
        {
            if (t.dead) return;
            t.dead = true; t.hp = 0; t.state = UState.Dead; t.casting = null; t.skillActive = 0;
            t.shields.Clear(); t.dots.Clear();
            onDeath?.Invoke(t);
            if (!t.isHero)
            {
                killed++; run.totalKills++;
                onSfx?.Invoke("enemy_die");
                if (src != null && src.isHero)
                {
                    src.kills++; if (src.piece != null) src.piece.kills++;
                    if (run.Has("rlt_bloodthirst_blade"))
                    {
                        var b = src.GetBuff("blood");
                        if (b == null) b = src.AddBuff("blood", -1);
                        if (b.atk < 1f) { b.atk += 0.1f; b.aspd += 0.1f; }
                    }
                    if (src.star >= 1 && src.hero.id == "H_ZEUS") src.AddBuff("zeus", 5f, atk: 0.2f);
                }
            }
            else
            {
                onSfx?.Invoke("hero_die");
                OnHeroDeath(t);
            }
        }

        void OnHeroDeath(Unit dead)
        {
            if (run.Has("rlt_campfire_pact")) run.campfireDeaths++;
            if (run.Has("rlt_martyr_charm"))
            {
                onVfx?.Invoke("explosion_big", dead.pos + new Vector2(0, 0.5f), 1.3f);
                onSfx?.Invoke("explosion");
                foreach (var e in InRadius(enemies, dead.pos, 2.5f)) Damage(null, e, dead.maxHp * 1.5f, DmgKind.Skill);
            }
            if (run.Has("rlt_fallen_banner"))
                foreach (var h in heroes)
                {
                    if (h.dead) continue;
                    h.atkPct += 0.15f; h.hpPct += 0.15f; h.RecalcMaxHp();
                    onVfx?.Invoke("buff_up", h.pos, 1f);
                }
            if (run.Has("rlt_avenger_horn") && !hornDone)
            {
                hornDone = true;
                foreach (var h in heroes)
                {
                    if (h.dead) continue;
                    Heal(null, h, h.maxHp * 0.2f);
                    h.AddBuff("horn", -1, aspd: 0.3f);
                }
            }
            if (dead == oathUnit) foreach (var h in heroes) h.RemoveBuff("oath");
            if (run.Has("rlt_last_stand_sigil") && !lastStandDone && AliveHeroes == 1)
            {
                lastStandDone = true;
                foreach (var h in heroes)
                {
                    if (h.dead) continue;
                    h.AddBuff("laststand", -1, aspd: 2f, dr: 0.6f);
                    h.cdMult *= 0.4f;
                    onVfx?.Invoke("buff_up", h.pos, 1.3f);
                    onText?.Invoke(h, "LAST STAND!", Pal.Gold);
                }
            }
        }

        public void Heal(Unit src, Unit t, float amount)
        {
            if (t == null || t.dead || amount <= 0) return;
            if (src != null) amount *= 1f + src.healPowerPct;
            if (overtime) amount *= Db.OvertimeHealMult;
            float before = t.hp;
            t.hp = Mathf.Min(t.maxHp, t.hp + amount);
            if (t.hp - before >= 1f) onHeal?.Invoke(t, t.hp - before);
        }

        public void Shield(Unit src, Unit t, float amount, float time)
        {
            if (t == null || t.dead || amount <= 0) return;
            if (src != null) amount *= 1f + src.healPowerPct;
            if (overtime) amount *= Db.OvertimeHealMult;
            t.shields.Add(new ShieldLayer { amount = amount, time = time });
            onVfx?.Invoke("shield_up", t.pos + new Vector2(0, 0.6f), 1f);
        }

        public void Stun(Unit t, float dur)
        {
            if (t == null || t.dead || overtime) return;
            dur *= t.ccRes;
            if (dur > t.stunT) t.stunT = dur;
        }

        public void Slow(Unit t, float pct, float dur, bool attackToo = false)
        {
            if (t == null || t.dead || overtime) return;
            t.slowT = Mathf.Max(t.slowT, dur * t.ccRes); t.slowMovePct = pct; t.slowAspdPct = attackToo ? pct : 0f;
        }

        public void Knockback(Unit t, Vector2 dir, float dist, float time)
        {
            if (t == null || t.dead || overtime) return;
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

        // =====================================================================================
        // roguelike cards with timers
        // =====================================================================================
        void TickCards(float dt)
        {
            if (run.cards.Count == 0) return;
            if (run.Has("rlt_healing_spring"))
            {
                springT += dt;
                if (springT >= 5f) { springT -= 5f; foreach (var h in heroes) if (!h.dead) { Heal(null, h, h.maxHp * 0.06f); onVfx?.Invoke("heal", h.pos + new Vector2(0, 0.5f), 1f); } }
            }
            if (run.Has("rlt_storm_charm"))
            {
                stormT += dt;
                if (stormT >= 10f) { stormT -= 10f; foreach (var h in heroes) if (!h.dead) { h.AddBuff("storm", 5f, aspd: 0.8f); onVfx?.Invoke("buff_up", h.pos, 1f); } }
            }
            if (run.Has("rlt_mana_crystal"))
            {
                manaT += dt;
                if (manaT >= 10f) { manaT -= 10f; foreach (var h in heroes) if (!h.dead) h.FillSkill(0.4f); }
            }
            if (run.Has("rlt_patience_candle") && !candleDone && time >= 15f)
            {
                candleDone = true;
                foreach (var h in heroes) if (!h.dead) { h.atkPct += 1f; h.hpPct += 1f; h.RecalcMaxHp(); onVfx?.Invoke("buff_up", h.pos, 1.3f); }
            }
            if (run.Has("rlt_boulder_trap"))
            {
                boulderT += dt;
                if (boulderT >= 8f && AliveEnemies > 0)
                {
                    boulderT = 0;
                    var e = RandomOf(enemies);
                    float x = e != null ? e.pos.x : 0f;
                    float atk = AvgHeroAtk();
                    var hit = new HashSet<int>();
                    AddZone(new Zone
                    {
                        kind = ZoneKind.Vfx, vfx = "boulder", pos = new Vector2(x, Db.WallY + 2.4f), radius = 1f, dur = 1.6f, tick = 0.05f,
                        onTick = z =>
                        {
                            z.pos.y += 12f * 0.05f;
                            foreach (var o in InRadius(enemies, z.pos, 1.1f))
                                if (hit.Add(o.uid)) { Damage(null, o, atk * 1.5f, DmgKind.Skill); Knockback(o, Vector2.up, 2.5f, 0.3f); }
                        },
                    });
                }
            }
            if (run.Has("rlt_starfall_altar"))
            {
                starT += dt;
                if (starT >= 4f)
                {
                    var e = RandomOf(enemies);
                    if (e != null)
                    {
                        starT = 0;
                        Vector2 at = e.pos; float atk = MaxHeroAtk();
                        AddZone(new Zone
                        {
                            kind = ZoneKind.Vfx, vfx = "star_fall", pos = at, radius = 1.5f, dur = 0.45f, tick = 99f,
                            onEnd = z =>
                            {
                                onVfx?.Invoke("explosion_big", at + new Vector2(0, 0.4f), 1.2f); onSfx?.Invoke("explosion");
                                foreach (var o in InRadius(enemies, at, 1.5f)) Damage(null, o, atk * 3f, DmgKind.Skill);
                            },
                        });
                    }
                }
            }
        }

        float AvgHeroAtk() { float s = 0; int n = 0; foreach (var h in heroes) { s += h.Atk; n++; } return n > 0 ? s / n : 0; }
        float MaxHeroAtk() { float s = 0; foreach (var h in heroes) s = Mathf.Max(s, h.Atk); return s; }

        /// End-of-wave bookkeeping (Headhunter's Mark).
        public void ApplyEndOfWave()
        {
            if (run.Has("rlt_headhunter_mark"))
            {
                Unit best = null;
                foreach (var h in heroes) if (h.kills > 0 && (best == null || h.kills > best.kills)) best = h;
                if (best != null && best.piece != null) { best.piece.bonusAtk += 0.10f; best.piece.bonusMove += 0.03f; }
            }
            foreach (var h in heroes) if (h.piece != null) h.piece.unit = null;
        }
    }
}
