using System.Collections.Generic;
using UnityEngine;

namespace SB
{
    /// Hero and enemy skills (Heroes DOC / Enemies List).
    public partial class BattleSim
    {
        static readonly Color TeleColor = new Color(0.894f, 0.231f, 0.267f, 1f);
        // =====================================================================================
        // casting entry point
        // =====================================================================================
        bool TryCastSkill(Unit u)
        {
            bool ok = u.isHero ? CastHero(u) : CastEnemy(u);
            if (!ok) return false;
            u.skillTimer = 0; u.skillCount++;
            u.animAttackT = 0.35f;
            onSkill?.Invoke(u);
            return true;
        }

        void BeginCast(Unit u, string id, float time, Vector2 pos, Unit target = null)
        {
            u.casting = id; u.castT = time; u.castPos = pos; u.castTarget = target; u.castStage = 0;
            u.state = UState.Skill;
        }

        void TickCast(Unit u, float dt)
        {
            u.state = UState.Skill;
            u.castT -= dt;
            if (u.castT > 0) return;
            string id = u.casting;
            u.casting = null;
            u.animAttackT = 0.3f;
            if (u.isHero) ResolveHeroCast(u, id); else ResolveEnemyCast(u, id);
        }

        void TickChannel(Unit u, float dt)
        {
            u.state = UState.Skill;
            u.skillActive -= dt;
            u.animAttackT = 0.12f;      // hold the strike pose while channelling
            if (u.hero != null && u.hero.id == "H_LASERBEAM")
            {
                u.tickT -= dt;
                while (u.tickT <= 0)
                {
                    u.tickT += 0.1f;
                    float half = 0.45f * (u.star >= 1 ? 1.25f : 1f);
                    foreach (var e in InLine(enemies, u.pos + new Vector2(0, 0.2f), u.aimDir, 9f, half)) Damage(u, e, u.Atk * 0.2f, DmgKind.Skill);
                }
            }
        }

        // =====================================================================================
        // heroes
        // =====================================================================================
        bool CastHero(Unit u)
        {
            var t = u.target;
            float dist = t != null ? Vector2.Distance(u.pos, t.pos) : 99f;
            switch (u.hero.id)
            {
                case "H_FLAGMAN":   // Banner Guard: shields for self and nearby allies
                {
                    if (dist > 5f) return false;
                    Shield(u, u, u.maxHp * 0.2f, 3f);
                    foreach (var h in InRadius(heroes, u.pos, 3.2f)) if (h != u) Shield(u, h, u.maxHp * 0.1f, 3f);
                    onVfx?.Invoke("magic_circle", u.pos, 1.6f);
                    onSfx?.Invoke("shield");
                    return true;
                }
                case "H_COMBO":     // Whirl Axe: spin
                {
                    float r = 1.9f * (u.star >= 1 ? 1.25f : 1f);
                    if (dist > r + t.radius) return false;
                    foreach (var e in InRadius(enemies, u.pos, r)) Damage(u, e, u.Atk * 1.5f, DmgKind.Skill);
                    onVfx?.Invoke("axe_whirl", u.pos + new Vector2(0, 0.6f), r / 1.9f);
                    onSfx?.Invoke("skill_cast");
                    return true;
                }
                case "H_SPLASH":    // Blastcap: bomb
                {
                    if (dist > u.range + 1.5f) return false;
                    float r = 1.6f * (u.star >= 1 ? 1.25f : 1f);
                    Vector2 at = t.pos; float dmg = u.Atk * 2f;
                    ShootAt(u, at, "bomb", 9f, p =>
                    {
                        onVfx?.Invoke("explosion_big", at, r / 1.6f); onSfx?.Invoke("explosion");
                        foreach (var e in InRadius(enemies, at, r)) Damage(u, e, dmg, DmgKind.Skill);
                    }, 2.2f).scale = 1.4f;
                    onSfx?.Invoke("skill_cast");
                    return true;
                }
                case "H_LASERBEAM": // Prism Caster: charge, then a 2 s beam
                {
                    if (dist > 8f) return false;
                    BeginCast(u, "beam", 0.45f, t.pos, t);
                    onVfx?.Invoke("magic_circle", u.pos, 1f);
                    return true;
                }
                case "H_RADIANCE":  // Dawn Mystic: sunlight zone, hurts enemies and heals allies
                {
                    if (dist > u.range + 2f) return false;
                    // drop it where the front line fights: between the target and the closest ally to it
                    Vector2 at = t.pos;
                    Unit ally = null; float bd = 6f;
                    foreach (var h in heroes) { if (h.dead) continue; float d = Vector2.Distance(h.pos, t.pos); if (d < bd) { bd = d; ally = h; } }
                    if (ally != null) at = (t.pos + ally.pos) * 0.5f;
                    float dur = 4f + (u.star >= 1 ? 2f : 0f);
                    AddZone(new Zone
                    {
                        kind = ZoneKind.Vfx, vfx = "sun_zone", pos = at, radius = 2.1f, dur = dur, tick = 0.5f,
                        onTick = z =>
                        {
                            foreach (var e in InRadius(enemies, z.pos, z.radius)) Damage(u, e, u.Atk * 0.3f, DmgKind.Skill);
                            foreach (var h in InRadius(heroes, z.pos, z.radius)) Heal(u, h, u.Atk * 0.2f);
                        },
                    });
                    onSfx?.Invoke("heal");
                    return true;
                }
                case "H_SLOW":      // Frost Matron: ice orb that shatters
                {
                    if (dist > u.range + 1.5f) return false;
                    float dmg = u.Atk * 2f; bool slow = u.star >= 1;
                    Shoot(u, t, "orb_ice", 10f, p =>
                    {
                        Vector2 at = p.to - new Vector2(0, 0.6f);
                        onVfx?.Invoke("ice_burst", at, 0.8f); onSfx?.Invoke("ice");
                        var list = InRadius(enemies, at, 2f);
                        list.Sort((a, b) => (a.pos - at).sqrMagnitude.CompareTo((b.pos - at).sqrMagnitude));
                        for (int i = 0; i < list.Count && i < 3; i++)
                        {
                            Damage(u, list[i], dmg, DmgKind.Skill);
                            Stun(list[i], 1.2f);
                            if (slow) Slow(list[i], 0.5f, 3f);
                        }
                    }).scale = 1.5f;
                    onSfx?.Invoke("skill_cast");
                    return true;
                }
                case "H_DEVOURER":  // Gulp Ooze: swallow one enemy
                {
                    if (dist > u.range + t.radius + 0.3f) return false;
                    onVfx?.Invoke("devour_chomp", t.pos + new Vector2(0, 0.6f), 1f);
                    onSfx?.Invoke("skill_cast");
                    if (t.IsBig) Damage(u, t, u.Atk * 2f, DmgKind.Skill);
                    else { onText?.Invoke(t, "GULP!", Pal.Green); Damage(u, t, t.hp + t.ShieldTotal + 999999f, DmgKind.True); }
                    u.stacks++; u.hpPct += 0.01f; u.RecalcMaxHp();
                    Heal(u, u, u.maxHp * 0.05f);
                    return true;
                }
                case "H_ASSASSIN":  // Veilknife: dash to the frailest enemy, then stealth
                {
                    Unit best = null;
                    foreach (var e in enemies) if (e.Targetable && (best == null || e.maxHp < best.maxHp)) best = e;
                    if (best == null) return false;
                    Vector2 from = u.pos;
                    Vector2 side = new Vector2(best.pos.x >= u.pos.x ? -1 : 1, 0);
                    u.pos = best.pos + side * (best.radius + 0.5f);
                    ClampToField(u);
                    u.facing = -side.x; u.target = best;
                    onVfx?.Invoke("dash_trail", from + new Vector2(0, 0.6f), 1f);
                    onVfx?.Invoke("crit_hit", best.pos + new Vector2(0, 0.7f), 1f);
                    onSfx?.Invoke("hit_heavy");
                    Damage(u, best, u.Atk * 2f, DmgKind.Skill);
                    u.stealthT = 1.5f;
                    u.AddBuff("stealth", 1.5f, atk: u.star >= 1 ? 0.5f : 0f);
                    u.atkTimer = Mathf.Min(u.atkTimer, 0.2f);
                    return true;
                }
                case "H_SPLASHPOTION": // Vial Tosser: heal the two weakest allies, splash enemies near them
                {
                    var list = new List<Unit>();
                    foreach (var h in heroes) if (!h.dead) list.Add(h);
                    list.Sort((a, b) => (a.hp / a.maxHp).CompareTo(b.hp / b.maxHp));
                    if (list.Count == 0 || list[0].hp >= list[0].maxHp * 0.95f) return false;
                    float heal = u.Atk, dmg = u.Atk; bool hot = u.star >= 1;
                    for (int i = 0; i < list.Count && i < 2; i++)
                    {
                        var ally = list[i];
                        Shoot(u, ally, "potion", 9f, p =>
                        {
                            if (p.target == null || p.target.dead) return;
                            Heal(u, p.target, heal);
                            if (hot) p.target.dots.Add(new Dot { src = u, dps = -u.Atk * 0.1f, time = 3f, tick = 1f, tickT = 1f, tag = "hot" });
                            onVfx?.Invoke("heal", p.target.pos, 1f); onSfx?.Invoke("heal");
                            foreach (var e in InRadius(enemies, p.target.pos, 1.6f)) Damage(u, e, dmg, DmgKind.Skill);
                        }, 1.6f);
                    }
                    return true;
                }
                case "H_ZEUS":      // Storm Colossus: three lightning strikes
                {
                    if (dist > 9f) return false;
                    float dmg = u.Atk * 0.8f;
                    AddZone(new Zone
                    {
                        kind = ZoneKind.Vfx, vfx = null, pos = u.pos, dur = 0.76f, tick = 0.25f,
                        onTick = z =>
                        {
                            var e = RandomOf(enemies);
                            if (e == null) return;
                            Vector2 at = e.pos;
                            onVfx?.Invoke("lightning_strike", at, 1f); onSfx?.Invoke("lightning");
                            foreach (var o in InRadius(enemies, at, 1.3f)) Damage(u, o, dmg, DmgKind.Skill);
                        },
                    }).tickT = 0.01f;
                    return true;
                }
                case "H_POSEIDON":  // Tidebreaker: wave that pushes enemies back
                {
                    if (dist > 2.6f + t.radius) return false;
                    Vector2 dir = (t.pos - u.pos).normalized;
                    bool up = u.star >= 1;
                    onVfx?.Invoke("water_wave", u.pos + dir * 1.4f, 1f); onSfx?.Invoke("skill_cast");
                    foreach (var e in InCone(enemies, u.pos, dir, 3.4f, 140f))
                    {
                        Damage(u, e, u.Atk * 2.5f, DmgKind.Skill);
                        Knockback(e, Vector2.up * 0.8f + dir * 0.4f, up ? 3.2f : 2f, 0.3f);
                        if (up) Slow(e, 0.5f, 3f);
                    }
                    return true;
                }
                case "H_MISSILE":   // Spark Sage: 10 sparks
                {
                    if (dist > 9f) return false;
                    float coef = 0.4f * (1f + (u.star >= 1 ? 0.06f * Mathf.Min(4, u.stacks) : 0f));
                    u.stacks++;
                    var hitCount = new Dictionary<int, int>();
                    int n = 0;
                    AddZone(new Zone
                    {
                        kind = ZoneKind.Vfx, vfx = null, follow = u, pos = u.pos, dur = 0.72f, tick = 0.07f,
                        onTick = z =>
                        {
                            if (n++ >= 10) return;
                            var e = RandomOf(enemies);
                            if (e == null) return;
                            Shoot(u, e, "spark", 14f, p =>
                            {
                                if (p.target == null || p.target.dead) return;
                                hitCount.TryGetValue(p.target.uid, out int c);
                                hitCount[p.target.uid] = c + 1;
                                Damage(u, p.target, u.Atk * coef * (c > 0 ? 0.5f : 1f), DmgKind.Skill);
                                onVfx?.Invoke("hit_spark", p.target.pos + new Vector2(0, 0.7f), 0.8f);
                            }, 0.8f);
                        },
                    });
                    onSfx?.Invoke("skill_cast");
                    return true;
                }
            }
            return false;
        }

        void ResolveHeroCast(Unit u, string id)
        {
            if (id == "beam")
            {
                Vector2 aim = (u.castTarget != null && !u.castTarget.dead ? u.castTarget.pos : u.castPos) - u.pos;
                if (aim.sqrMagnitude < 0.01f) aim = Vector2.up;
                u.aimDir = aim.normalized;
                u.skillActive = 2f; u.tickT = 0f;
                if (Mathf.Abs(u.aimDir.x) > 0.05f) u.facing = Mathf.Sign(u.aimDir.x);
                AddZone(new Zone
                {
                    kind = ZoneKind.Beam, vfx = "beam_arcane", follow = u, pos = u.pos, dur = 2f, tick = 99f,
                    angle = Mathf.Atan2(u.aimDir.y, u.aimDir.x) * Mathf.Rad2Deg, length = 9f, width = 0.9f * (u.star >= 1 ? 1.25f : 1f),
                });
                onSfx?.Invoke("skill_cast");
            }
        }

        // =====================================================================================
        // enemies (elites and bosses)
        // =====================================================================================
        bool CastEnemy(Unit u)
        {
            var t = u.target;
            if (t == null) return false;
            float dist = Vector2.Distance(u.pos, t.pos);
            Vector2 dir = dist > 0.01f ? (t.pos - u.pos) / dist : Vector2.down;
            bool boss = u.enemy.type == EnemyType.Boss;
            switch (u.enemy.skill)
            {
                case "stomp": case "boss_stomp":
                {
                    float r = boss ? 3.4f : 2.6f;
                    if (dist > r) return false;
                    BeginCast(u, "stomp", boss ? 1.0f : 0.85f, u.pos);
                    AddZone(new Zone { kind = ZoneKind.TelegraphCircle, pos = u.pos, radius = r, dur = u.castT, tick = 99f, color = TeleColor });
                    return true;
                }
                case "thrust": case "boss_thrust":
                {
                    float len = boss ? 6f : 4.2f;
                    if (dist > len) return false;
                    u.aimDir = dir;
                    BeginCast(u, "thrust", boss ? 0.8f : 0.7f, u.pos);
                    AddZone(new Zone { kind = ZoneKind.TelegraphCone, pos = u.pos, angle = Mathf.Atan2(dir.y, dir.x) * Mathf.Rad2Deg, length = len, width = boss ? 1.6f : 1.2f, arcDeg = 0, dur = u.castT, tick = 99f, color = TeleColor });
                    return true;
                }
                case "sweep": case "boss_sweep":
                {
                    float r = boss ? 3.6f : 2.6f;
                    if (dist > r) return false;
                    u.aimDir = dir;
                    BeginCast(u, "sweep", boss ? 0.9f : 0.75f, u.pos);
                    AddZone(new Zone { kind = ZoneKind.TelegraphCone, pos = u.pos, angle = Mathf.Atan2(dir.y, dir.x) * Mathf.Rad2Deg, length = r, arcDeg = 130f, dur = u.castT, tick = 99f, color = TeleColor });
                    return true;
                }
                case "heavy_bolt":
                {
                    // aims at the hero furthest away (back line)
                    Unit far = null; float bd = -1;
                    foreach (var h in heroes) { if (!h.Targetable) continue; float d = Vector2.Distance(h.pos, u.pos); if (d > bd) { bd = d; far = h; } }
                    if (far == null || bd > 12f) return false;
                    BeginCast(u, "heavy_bolt", 0.6f, far.pos, far);
                    Vector2 d2 = (far.pos - u.pos).normalized;
                    AddZone(new Zone { kind = ZoneKind.TelegraphCone, pos = u.pos, angle = Mathf.Atan2(d2.y, d2.x) * Mathf.Rad2Deg, length = bd, width = 0.5f, arcDeg = 0, dur = 0.6f, tick = 99f, color = TeleColor });
                    return true;
                }
                case "heal_slam":
                {
                    if (dist > 2.6f) return false;
                    BeginCast(u, "heal_slam", 0.8f, u.pos);
                    AddZone(new Zone { kind = ZoneKind.TelegraphCircle, pos = u.pos, radius = 2.4f, dur = 0.8f, tick = 99f, color = TeleColor });
                    return true;
                }
                case "blink": case "boss_blink":
                {
                    // jump onto the weakest hero
                    Unit weak = null;
                    foreach (var h in heroes) if (h.Targetable && (weak == null || h.hp < weak.hp)) weak = h;
                    if (weak == null) return false;
                    onVfx?.Invoke("smoke_poof", u.pos + new Vector2(0, 0.6f), 1.3f);
                    BeginCast(u, "blink", 0.55f, weak.pos, weak);
                    u.stealthT = 0.55f;
                    AddZone(new Zone { kind = ZoneKind.TelegraphCircle, pos = weak.pos, follow = weak, radius = boss ? 1.8f : 1.3f, dur = 0.55f, tick = 99f, color = TeleColor });
                    return true;
                }
            }
            return false;
        }

        void ResolveEnemyCast(Unit u, string id)
        {
            bool boss = u.enemy.type == EnemyType.Boss;
            switch (id)
            {
                case "stomp":
                {
                    float r = boss ? 3.4f : 2.6f;
                    onVfx?.Invoke("ground_slam", u.pos, r / 2.6f); onSfx?.Invoke("hit_heavy");
                    foreach (var h in InRadius(heroes, u.pos, r)) { Damage(u, h, u.Atk * (boss ? 2.5f : 2f), DmgKind.Skill); Stun(h, boss ? 1.5f : 1f); }
                    break;
                }
                case "thrust":
                {
                    float len = boss ? 6f : 4.2f;
                    onVfx?.Invoke("dash_trail", u.pos + new Vector2(0, 0.6f) + u.aimDir * 0.5f, 1.2f); onSfx?.Invoke("hit_heavy");
                    foreach (var h in InLine(heroes, u.pos, u.aimDir, len, boss ? 0.8f : 0.6f)) { Damage(u, h, u.Atk * (boss ? 2.2f : 1.8f), DmgKind.Skill); Knockback(h, u.aimDir, boss ? 1.5f : 1f, 0.25f); }
                    break;
                }
                case "sweep":
                {
                    float r = boss ? 3.6f : 2.6f;
                    onVfx?.Invoke("hit_slash", u.pos + u.aimDir * 1.2f + new Vector2(0, 0.6f), 2f); onSfx?.Invoke("hit_heavy");
                    foreach (var h in InCone(heroes, u.pos, u.aimDir, r, 130f)) { Damage(u, h, u.Atk * (boss ? 1.8f : 1.5f), DmgKind.Skill); Knockback(h, (h.pos - u.pos).normalized, boss ? 3f : 2f, 0.3f); }
                    break;
                }
                case "heavy_bolt":
                {
                    var t = u.castTarget;
                    if (t == null || t.dead) t = Nearest(u, heroes);
                    if (t == null) break;
                    float dmg = u.Atk * 2.5f;
                    var p = Shoot(u, t, "bolt", 16f, pr => { if (pr.target != null && !pr.target.dead) { Damage(u, pr.target, dmg, DmgKind.Skill); onVfx?.Invoke("crit_hit", pr.target.pos + new Vector2(0, 0.7f), 1f); onSfx?.Invoke("hit_heavy"); } });
                    p.scale = 1.5f;
                    break;
                }
                case "heal_slam":
                {
                    Heal(u, u, u.maxHp * 0.08f);
                    onVfx?.Invoke("heal", u.pos, 1.5f);
                    onVfx?.Invoke("ground_slam", u.pos, 0.9f); onSfx?.Invoke("hit_heavy");
                    foreach (var h in InRadius(heroes, u.pos, 2.4f)) Damage(u, h, u.Atk * 1.2f, DmgKind.Skill);
                    break;
                }
                case "blink":
                {
                    var t = u.castTarget;
                    if (t == null || t.dead) t = Nearest(u, heroes);
                    if (t == null) break;
                    u.pos = t.pos + new Vector2(t.pos.x > 0 ? -0.8f : 0.8f, 0.2f);
                    ClampToField(u);
                    u.target = t; u.stealthT = 0;
                    onVfx?.Invoke("smoke_poof", u.pos + new Vector2(0, 0.6f), 1.3f);
                    onVfx?.Invoke("crit_hit", t.pos + new Vector2(0, 0.7f), 1.2f); onSfx?.Invoke("hit_heavy");
                    foreach (var h in InRadius(heroes, t.pos, boss ? 1.8f : 1.3f)) Damage(u, h, u.Atk * (boss ? 2.5f : 2f), DmgKind.Skill);
                    u.atkTimer = 0.4f;
                    break;
                }
            }
        }
    }
}
