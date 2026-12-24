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
        bool TryCastSkill(Unit u, SkillInst sk = null)
        {
            bool ok = sk != null ? CastHero(u, sk.def.id) : CastEnemy(u);
            if (!ok) return false;
            if (sk != null) sk.timer = 0; else u.skillTimer = 0;
            u.skillCount++;
            if (u.casting == null) u.Swing(SkillSwing, sk?.def.id == "shield_bash" ? Unit.Bash : sk?.def.id == "power_shot" ? Unit.PowerShot : null);
            onSkill?.Invoke(u);
            if (sk != null) onText?.Invoke(u, sk.def.name, Pal.Yellow);
            return true;
        }

        void BeginCast(Unit u, string id, float time, Vector2 pos, Unit target = null)
        {
            u.casting = id; u.castT = u.castMax = time; u.releaseT = -1f; u.castPos = pos; u.castTarget = target; u.castStage = 0;
            u.state = UState.Skill;
        }

        void TickCast(Unit u, float dt)
        {
            u.state = UState.Skill;
            u.castT -= dt;
            if (u.castT > 0) return;
            string id = u.casting;
            u.casting = null;
            u.SwingHit(SwingTime);
            u.releaseT = 0f;
            if (u.IsBoss) u.recoverT = BossRecover;
            if (u.isHero) ResolveHeroCast(u, id); else ResolveEnemyCast(u, id);
        }

        void TickChannel(Unit u, float dt)
        {
            u.state = UState.Skill;
            u.skillActive -= dt;
            u.animAttackT = 0.12f; u.animDur = 0.2f;      // hold the strike pose while channelling
            u.tickT -= dt;
            while (u.tickT <= 0)
            {
                u.tickT += 0.1f;
                foreach (var e in InLine(enemies, BeamFrom(u.pos, u.aimDir), u.aimDir, BeamLength, BeamHalf)) Damage(u, e, u.Atk * 0.3f, DmgKind.Skill);
            }
        }

        // =====================================================================================
        // heroes
        // =====================================================================================
        /// Offset for effects that burst from their centre (hits, slashes, smoke). Sheets with their pivot on the ground
        /// (heal, buff_up, star_fall, shield_up, coin_burst, explosions, ice_burst...) are played on the feet, without it.
        static readonly Vector2 Chest = new Vector2(0, 0.7f);

        /// Run something a little later (follow-up strikes, falling meteors).
        void After(float t, System.Action a) => AddZone(new Zone { kind = ZoneKind.Vfx, dur = t, tick = 99f, onEnd = z => a() });

        /// The enemies closest to a point, nearest first.
        List<Unit> Closest(Vector2 c, float r, Unit skip = null)
        {
            var l = InRadius(enemies, c, r);
            l.RemoveAll(e => e == skip || !e.Targetable);
            l.Sort((a, b) => (a.pos - c).sqrMagnitude.CompareTo((b.pos - c).sqrMagnitude));
            return l;
        }

        /// The spot within reach that catches the most enemies.
        Vector2 BestSpot(Unit u, float reach, float r)
        {
            Vector2 best = u.target != null ? u.target.pos : u.pos; int bn = -1;
            foreach (var e in enemies)
            {
                if (!e.Targetable || Vector2.Distance(e.pos, u.pos) > reach) continue;
                int n = InRadius(enemies, e.pos, r).Count;
                if (n > bn) { bn = n; best = e.pos; }
            }
            return best;
        }

        void AddDot(Unit src, Unit t, string tag, float dps, float time, int maxStacks)
        {
            if (t.dead || t.immuneT > 0) return;
            foreach (var d in t.dots)
                if (d.tag == tag && d.src == src)
                {
                    if (d.stacks < maxStacks) { d.stacks++; d.dps += dps; }
                    d.time = time;
                    return;
                }
            t.dots.Add(new Dot { src = src, dps = dps, time = time, tick = 0.5f, tickT = 0.5f, tag = tag });
        }

        /// Things every weapon hit of a hero does on top of its damage.
        void OnHeroHit(Unit u, Unit t)
        {
            if (u.Has("venom")) AddDot(u, t, "venom", u.Atk * 0.14f, 5f, 5);
            if (u.Has("bloodlust"))
            {
                var b = u.AddBuff("bloodlust", 4f, aspd: 0.06f);
                if (b.aspd < 0.6f && b.time >= 4f && u.basicCount > 1) b.aspd += 0.06f;
            }
        }

        // ------------------------------------------------------------------ basic attacks
        void HeroAttack(Unit u, Unit t, float dmg)
        {
            if (LaterHeroAttack(u, t, dmg)) return;
            if (u.melee)
            {
                Vector2 dir = (t.pos - u.pos).sqrMagnitude > 0.001f ? (t.pos - u.pos).normalized : new Vector2(u.facing, 0);
                if (u.Has("cleave"))
                {
                    onConeVfx?.Invoke(u.hero.id == "S_COLOSSUS" ? "cut_bone" : u.hero.id == "S_TITAN" ? "cut_brass" : "cut_steel", u.pos, dir, u.range + 0.9f);
                    foreach (var e in InCone(enemies, u.pos, dir, u.range + 0.9f, 150f)) { Damage(u, e, dmg, DmgKind.Basic); OnHeroHit(u, e); }
                    if (!t.dead && Vector2.Distance(t.pos, u.pos) > u.range + 0.9f + t.radius) Damage(u, t, dmg, DmgKind.Basic);
                }
                else
                {
                    Damage(u, t, dmg, DmgKind.Basic); OnHeroHit(u, t);
                    onVfx?.Invoke("hit_slash", t.pos + Chest, 1f);
                }
                onSfx?.Invoke("hit_melee");
                if (u.Has("twin_axes")) After(0.14f, () =>
                {
                    if (u.dead || t.dead) return;
                    ExtraSwing(u, 0.22f, () =>
                    {
                        if (t.dead) return;
                        Damage(u, t, dmg * 0.65f, DmgKind.Basic); OnHeroHit(u, t);
                        onVfx?.Invoke("hit_slash", t.pos + Chest + new Vector2(0.1f, -0.2f), 1f);
                    });
                });
                if (u.Has("fan_of_knives") && u.basicCount % 3 == 0)
                    for (int i = -2; i <= 2; i++)
                    {   // a fan that flies on through whoever it meets
                        float a = Mathf.Atan2(dir.y, dir.x) + i * 14f * Mathf.Deg2Rad;
                        Pierce(u, new Vector2(Mathf.Cos(a), Mathf.Sin(a)), 5.5f, 0.2f, u.Has("venom") ? "knife_venom" : "knife", 13f, e =>
                        {
                            Damage(u, e, dmg * 0.6f, DmgKind.Skill); OnHeroHit(u, e);
                            onVfx?.Invoke("hit_spark", e.pos + Chest, 0.8f);
                        }).scale = 1.4f;
                    }
                return;
            }
            if (u.Has("chain_spark")) { Chain(u, t, dmg); return; }
            bool frost = u.Has("frost_arrows");
            string sprite = frost ? "arrow_frost" : u.hero.id == "H_BOW" && u.form >= 3 ? "arrow_leaf" : u.hero.proj;
            Shoot(u, t, sprite, 14f, p => ArrowHit(u, p, dmg, frost, sprite, u.Has("ricochet") ? 2 : 0));
            if (u.Has("arcane_focus") && u.basicCount % 4 == 0) Burst(u, t, dmg);
        }

        // Whatever a shot blows up is measured from the shot itself (p.pos), not from the feet of its target: that is where the blast is seen.
        void Burst(Unit u, Unit t, float dmg) => Shoot(u, t, "orb_arcane", 11f, p =>
        {
            Vector2 at = p.pos;
            onAreaVfx?.Invoke("blast_arcane", at, 1.4f);
            foreach (var e in DamageRadius(enemies, at, 1.4f)) Damage(u, e, dmg * 1.2f, DmgKind.Skill);
        }).scale = 1.6f;

        void ArrowHit(Unit u, Projectile shot, float dmg, bool frost, string sprite, int bounces)
        {
            var t = shot.target;
            if (t == null || t.dead) return;
            float k = 1f;
            if (u.Has("eagle_eye")) k += 0.45f * Mathf.Clamp01((Vector2.Distance(u.pos, t.pos) - 2f) / 6f);
            if (frost && t.slowT > 0) k += 0.2f;
            Vector2 at = t.pos;
            Damage(u, t, dmg * k, DmgKind.Basic); OnHeroHit(u, t);
            if (u.hero.id == "H_MAGE")
            {
                onAreaVfx?.Invoke("blast_arcane_s", shot.pos, 1.1f);
                foreach (var e in DamageRadius(enemies, shot.pos, 1.1f)) if (e != t) Damage(u, e, dmg * 0.5f, DmgKind.Basic);
            }
            else onVfx?.Invoke("hit_spark", at + Chest, 1f);
            if (frost) Slow(t, 0.35f, 2f);
            onSfx?.Invoke("hit_arrow");
            if (bounces <= 0) return;
            var l = Closest(at, 4f, t);
            if (l.Count == 0) return;
            var pr = Shoot(u, l[0], sprite, 14f, p => ArrowHit(u, p, dmg * (bounces == 2 ? 0.65f : 1f), frost, sprite, bounces - 1));
            pr.pos = pr.from = at + Chest;
        }

        /// Chain Spark: the bolt lands at once and jumps from enemy to enemy.
        void Chain(Unit u, Unit t, float dmg)
        {
            onSfx?.Invoke("lightning");
            Vector2 from = u.pos + new Vector2(u.facing * 0.5f, 1.2f);
            var hit = new List<Unit>();
            for (int k = 0; k < 3 && t != null; k++)
            {
                hit.Add(t);
                Vector2 to = t.pos + Chest;
                SparkLine(from, to);
                onVfx?.Invoke("hit_spark", to, 1f);
                Vector2 at = t.pos;
                Damage(u, t, dmg * (k == 0 ? 1f : 0.55f), DmgKind.Basic);
                from = to; t = null;
                foreach (var e in Closest(at, 3.5f)) if (!hit.Contains(e)) { t = e; break; }
            }
            if (u.Has("arcane_focus") && u.basicCount % 4 == 0 && hit.Count > 0) Burst(u, hit[0], dmg);
        }

        void SparkLine(Vector2 a, Vector2 b)
        {
            Vector2 d = b - a;
            AddZone(new Zone { kind = ZoneKind.Spark, pos = a, angle = Mathf.Atan2(d.y, d.x) * Mathf.Rad2Deg, length = d.magnitude, width = 0.12f, dur = 0.14f, tick = 99f, color = Art.Hex("b9a4ff") });
        }

        // ------------------------------------------------------------------ active skills
        // Effects with a wind-up of their own hurt when the picture does: the pillar of light comes down, the ice breaks out, the wave curls over.
        const float BeamHit = 0.13f, IceHit = 0.13f, WaveTime = 0.45f;
        /// The Astral Beam starts at the staff, in front of the body. The view draws it from the same point, with the same length and width.
        public const float BeamLength = 8.2f, BeamHalf = 0.6f;
        public static Vector2 BeamFrom(Vector2 feet, Vector2 dir) => feet + dir * 0.9f + new Vector2(0, 0.45f);

        bool CastHero(Unit u, string id)
        {
            var t = u.target;
            if (t == null) return false;
            float dist = Vector2.Distance(u.pos, t.pos);
            Vector2 dir = dist > 0.01f ? (t.pos - u.pos) / dist : new Vector2(u.facing, 0);
            // nobody wastes a skill on an enemy that is still marching in
            if (t.pos.y > Db.FieldTop - 1f) return false;
            switch (id)
            {
                // ---- Rowan
                case "shield_bash":
                {
                    if (dist > u.range + t.radius + 0.4f) return false;
                    u.aimDir = dir;
                    Strike(u, () =>
                    {
                        // The wave follows the actual damage cone.
                        onAimedVfx?.Invoke("shield_bash", u.pos, dir);
                        onSfx?.Invoke("hit_heavy");
                        foreach (var e in InCone(enemies, u.pos, dir, BashRadius, 120f)) { Damage(u, e, u.Atk * 1.8f, DmgKind.Skill); Knockback(e, dir, 0.5f, 0.2f); Stun(e, 1.2f); }
                    });
                    return true;
                }
                case "guardian_banner":
                {
                    if (dist > 5f) return false;
                    foreach (var h in SupportRadius(heroes, u.pos, 4f)) { Shield(u, h, u.maxHp * 0.15f, 4f); h.AddBuff("banner", 4f, atk: 0.15f); }
                    onAreaVfx?.Invoke("banner_ring", u.pos, 4f); onVfx?.Invoke("buff_up", u.pos, 1.2f);
                    onSfx?.Invoke("shield");
                    return true;
                }
                case "sunfall":
                {
                    if (dist > 5f) return false;
                    Vector2 at = BestSpot(u, 5f, 2.4f); float dmg = u.Atk * 2.6f;
                    AddZone(new Zone { kind = ZoneKind.Vfx, vfx = "sun_zone", pos = at, radius = 2.4f, dur = 0.9f, tick = 99f });
                    After(0.3f, () =>
                    {
                        onVfx?.Invoke("ground_slam", at, 1.1f); onSfx?.Invoke("explosion");
                        foreach (var e in DamageRadius(enemies, at, 2.4f)) Damage(u, e, dmg, DmgKind.Skill);
                        foreach (var h in SupportRadius(heroes, u.pos, 4f)) { Heal(u, h, u.maxHp * 0.12f); onVfx?.Invoke("heal", h.pos, 0.8f); }
                    });
                    return true;
                }
                // ---- Brunn
                case "whirlwind":
                {
                    if (dist > 1.9f + t.radius) return false;
                    float dmg = u.Atk * 0.7f;
                    for (int k = 0; k < 3; k++) After(0.01f + 0.2f * k, () =>
                    {
                        if (u.dead) return;
                        onVfx?.Invoke("axe_whirl", u.pos + new Vector2(0, 0.6f), 1f); onSfx?.Invoke("hit_melee");
                        ExtraSwing(u, 0.2f, () => { foreach (var e in DamageRadius(enemies, u.pos, 1.9f)) { Damage(u, e, dmg, DmgKind.Skill); OnHeroHit(u, e); } });
                    });
                    u.atkTimer = Mathf.Max(u.atkTimer, 0.62f);      // no axe swing in the middle of the spin
                    return true;
                }
                case "earthsplitter":
                {
                    if (dist > 4.5f) return false;
                    Strike(u, () =>
                    {   // the crack runs away from him and throws up whoever it reaches
                        Vector2 a = u.pos; float dmg = u.Atk * 2.3f; var done = new HashSet<Unit>();
                        onSfx?.Invoke("hit_heavy");
                        for (int k = 1; k <= 4; k++)
                        {
                            Vector2 at = a + dir * (1.3f * k); float len = k == 4 ? 5.6f : 1.3f * k + 0.4f;
                            After(0.06f * (k - 1), () =>
                            {
                                onVfx?.Invoke("ground_slam", at, 0.55f);
                                foreach (var e in InLine(enemies, a, dir, len, 0.8f)) if (done.Add(e)) { Damage(u, e, dmg, DmgKind.Skill); Stun(e, 0.8f); }
                            });
                        }
                    });
                    return true;
                }
                case "meteor_axe":
                {
                    if (dist > 7f) return false;
                    Vector2 at = BestSpot(u, 7f, 2.3f);
                    u.castPos = at; u.airT = 0.45f; u.airMax = 0.45f; u.airFrom = u.pos; u.airTo = at + new Vector2(at.x > u.pos.x ? -0.5f : 0.5f, 0);
                    float dmg = u.Atk * 3.3f;
                    AddZone(new Zone { kind = ZoneKind.TelegraphCircle, pos = at, radius = 2.3f, dur = 0.45f, tick = 99f, color = Pal.Yellow });
                    After(0.45f, () =>
                    {
                        if (u.dead) return;
                        u.pos = u.airTo; ClampToField(u); u.airT = u.airMax = 0; u.SwingHit(SwingTime);
                        onVfx?.Invoke("ground_slam", at, 0.88f); onAreaVfx?.Invoke("blast_l", at, 2.3f); onSfx?.Invoke("explosion");
                        foreach (var e in DamageRadius(enemies, at, 2.3f)) { Damage(u, e, dmg, DmgKind.Skill); Stun(e, 1.2f, false); }
                    });
                    return true;
                }
                // ---- Nyx
                case "shadowstep":
                {
                    Unit best = null;
                    foreach (var e in enemies)
                    {   // no diving at enemies that are still marching in: they must be deep, stopped by a fight, or right next to Nyx
                        bool ready = e.pos.y < Db.DiveY || e.pos.y < Db.EngageY + 1f && e.state == UState.Attack || Vector2.Distance(e.pos, u.pos) < 2f;
                        if (ready && e.Targetable && (best == null || e.hp < best.hp)) best = e;
                    }
                    if (best == null) return false;
                    Vector2 from = u.pos, side = new Vector2(best.pos.x >= u.pos.x ? 1 : -1, 0);
                    u.pos = best.pos + side * (u.body + best.body) * 0.95f;      // a step away from it, still inside her own reach
                    ClampToField(u);
                    u.facing = -side.x; u.target = best;
                    onVfx?.Invoke("smoke_poof", from + Chest, 0.8f); onVfx?.Invoke("dash_trail", u.pos + Chest, 1f);
                    Strike(u, () =>
                    {
                        if (best.dead) return;
                        onVfx?.Invoke("claw_swipe", best.pos + Chest, 1f); onSfx?.Invoke("hit_heavy");
                        Damage(u, best, u.Atk * 2.4f, DmgKind.Skill); OnHeroHit(u, best);
                    });
                    u.stealthT = 1.2f;
                    u.atkTimer = Mathf.Min(u.atkTimer, 0.2f);
                    return true;
                }
                case "phantom_legion":
                {
                    if (dist > 7f) return false;
                    float dmg = u.Atk;
                    onVfx?.Invoke("magic_circle", u.pos, 1.2f); onSfx?.Invoke("skill_cast");
                    for (int k = 0; k < 8; k++) After(0.12f + 0.16f * k, () =>
                    {
                        var e = RandomOf(enemies);
                        if (e == null || u.dead) return;
                        onVfx?.Invoke("dash_trail", e.pos + Chest + new Vector2(Rand(-0.6f, 0.6f), 0), 0.9f); onVfx?.Invoke("claw_swipe", e.pos + Chest, 1f);
                        onSfx?.Invoke("hit_melee");
                        Damage(u, e, dmg, DmgKind.Skill); OnHeroHit(u, e);
                    });
                    return true;
                }
                // ---- Fern
                case "multishot":
                {
                    if (dist > u.range + 0.5f) return false;
                    if (Closest(u.pos, u.range + 2f).Count == 0) return false;
                    float dmg = u.Atk; bool frost = u.Has("frost_arrows"); string sprite = frost ? "arrow_frost" : u.form >= 3 ? "arrow_leaf" : "arrow";
                    Strike(u, () =>
                    {
                        var l = Closest(u.pos, u.range + 2f);
                        for (int i = 0; i < 5 && l.Count > 0; i++) Shoot(u, l[i % l.Count], sprite, 13f, p => ArrowHit(u, p, dmg, frost, sprite, 0)).bow = 0.65f * (2 - i);      // they fan out, also when all five go for one enemy
                    });
                    onSfx?.Invoke("skill_cast");
                    return true;
                }
                case "power_shot":
                {
                    if (dist > u.range + 1f) return false;
                    float dmg = u.Atk * 2.8f;
                    u.aimDir = dir;
                    After(Unit.PowerShot.until[0], () => { if (!u.dead && u.strike != null) onAimedVfx?.Invoke("power_aim", u.pos + PierceLift, dir); });
                    Strike(u, () =>
                    {
                        Vector2 a = u.pos, d = !t.dead && (t.pos - a).sqrMagnitude > 0.01f ? (t.pos - a).normalized : dir;
                        onAimedVfx?.Invoke("power_muzzle", a + PierceLift + d * 0.6f, d); onSfx?.Invoke("hit_arrow");
                        Pierce(u, d, 11f, 0.35f, "arrow_power", 18f, e => { Damage(u, e, dmg, DmgKind.Skill); onVfx?.Invoke("power_hit", e.pos + Chest, 1f); onSfx?.Invoke("hit_heavy"); });
                    });
                    onSfx?.Invoke("skill_cast");
                    return true;
                }
                case "arrow_rain":
                {
                    if (dist > u.range + 1.5f) return false;
                    Vector2 at = BestSpot(u, u.range + 1.5f, 2.3f); float dmg = u.Atk * 0.45f;
                    AddZone(new Zone { kind = ZoneKind.TelegraphCircle, pos = at, radius = 2.3f, dur = 1.7f, tick = 99f, color = Pal.Green });
                    AddZone(new Zone
                    {
                        kind = ZoneKind.Vfx, pos = at, dur = 1.52f, tick = 0.15f,      // ten volleys
                        onTick = z =>
                        {
                            for (int k = 0; k < 4; k++)
                            {
                                bool first = k == 0;      // the volley hurts when it comes down
                                float a = Rand(0f, 2f * Mathf.PI), r = 2.1f * Mathf.Sqrt(Rand());
                                Vector2 q = at + new Vector2(Mathf.Cos(a), Mathf.Sin(a)) * r;
                                var p = ShootAt(u, q, u.Has("frost_arrows") ? "arrow_frost" : "arrow_leaf", 44f, pp =>
                                {
                                    onVfx?.Invoke("hit_spark", pp.to, 0.7f);
                                    if (!first) return;
                                    onSfx?.Invoke("hit_arrow");
                                    foreach (var e in DamageRadius(enemies, at, 2.3f)) Damage(u, e, dmg, DmgKind.Skill);
                                });
                                p.pos = p.from = q + new Vector2(1.6f, 7f);
                            }
                        },
                    });
                    onSfx?.Invoke("skill_cast");
                    return true;
                }
                // ---- Pip
                case "fireball":
                {
                    if (dist > u.range + 1.5f) return false;
                    float dmg = u.Atk * 2.1f, burn = u.Atk * 0.25f;
                    Strike(u, () => Shoot(u, t.dead ? Nearest(u, enemies) ?? t : t, "fireball", 10f, p =>
                    {
                        Vector2 at = p.pos;
                        onAreaVfx?.Invoke("blast_m", at, 1.7f); onSfx?.Invoke("explosion");
                        foreach (var e in DamageRadius(enemies, at, 1.7f)) { Damage(u, e, dmg, DmgKind.Skill); AddDot(u, e, "burn", burn, 3f, 1); }
                    }));
                    onSfx?.Invoke("skill_cast");
                    return true;
                }
                case "frost_nova":
                {
                    if (dist > u.range + 1f) return false;
                    Vector2 at = BestSpot(u, u.range + 1f, 2.5f);
                    Strike(u, () =>
                    {
                        float dmg = u.Atk * 1.5f;
                        onVfx?.Invoke("ice_burst", at, 1.6f); onSfx?.Invoke("ice");
                        After(IceHit, () =>
                        {
                            onVfx?.Invoke("frost_ground", at, 1.4f);
                            foreach (var e in DamageRadius(enemies, at, 2.5f)) { Damage(u, e, dmg, DmgKind.Skill); Freeze(e, 1.5f); Slow(e, 0.4f, 3f); }
                        });
                    });
                    return true;
                }
                case "meteor_storm":
                {
                    if (dist > 8f) return false;
                    float dmg = u.Atk * 1.4f;
                    onVfx?.Invoke("magic_circle", u.pos, 1.3f); onSfx?.Invoke("skill_cast");
                    u.channelT = 2.15f;      // Pip keeps casting until the last one is down
                    for (int k = 0; k < 7; k++) After(0.1f + 0.26f * k, () =>
                    {
                        var e = RandomOf(enemies);
                        if (e == null) return;
                        Vector2 at = e.pos;
                        var p = ShootAt(u, at, "fireball", 17f, pp =>
                        {
                            onAreaVfx?.Invoke("blast_s", at, 1.4f); onSfx?.Invoke("explosion");
                            foreach (var o in DamageRadius(enemies, at, 1.4f)) Damage(u, o, dmg, DmgKind.Skill);
                        });
                        p.pos = p.from = at + new Vector2(2.4f, 8f); p.scale = 1.3f;
                    });
                    return true;
                }
                case "astral_beam":
                {
                    if (dist > 8f) return false;
                    BeginCast(u, "beam", 0.45f, t.pos, t);
                    onVfx?.Invoke("magic_circle", u.pos, 1f);
                    return true;
                }
            }
            return CastLater(u, id, t, dist, dir);
        }

        void ResolveHeroCast(Unit u, string id)
        {
            if (id != "beam") return;
            Vector2 aim = (u.castTarget != null && !u.castTarget.dead ? u.castTarget.pos : u.castPos) - u.pos;
            if (aim.sqrMagnitude < 0.01f) aim = Vector2.up;
            u.aimDir = aim.normalized;
            u.skillActive = 2f; u.tickT = 0f;
            if (Mathf.Abs(u.aimDir.x) > 0.05f) u.facing = Mathf.Sign(u.aimDir.x);
            AddZone(new Zone
            {
                kind = ZoneKind.Beam, vfx = "beam_arcane", follow = u, pos = u.pos, dur = 2f, tick = 99f,
                angle = Mathf.Atan2(u.aimDir.y, u.aimDir.x) * Mathf.Rad2Deg, length = BeamLength, width = BeamHalf * 2f,
            });
            onSfx?.Invoke("skill_cast");
        }

        /// Rowan's last stand: once per battle he gets up again in a burst of light.
        void Undying(Unit u)
        {
            u.undyingUsed = true;
            u.hp = u.maxHp * 0.5f;
            onText?.Invoke(u, "UNDYING", Pal.Yellow);
            onAreaVfx?.Invoke("blast_holy", u.pos, 2.4f); onSfx?.Invoke("shield");
            foreach (var e in DamageRadius(enemies, u.pos, 2.4f)) { Damage(u, e, u.Atk * 2.5f, DmgKind.Skill); Knockback(e, (e.pos - u.pos).normalized, 1.2f, 0.25f); }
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
                case "boss_charge":
                {
                    // the boar paws the ground, then runs its lane
                    const float len = 6.5f;
                    if (dist > len) return false;
                    u.aimDir = dir;
                    BeginCast(u, "charge", 0.9f, u.pos);
                    AddZone(new Zone { kind = ZoneKind.TelegraphCone, pos = u.pos, angle = Mathf.Atan2(dir.y, dir.x) * Mathf.Rad2Deg, length = len, width = 1.8f, arcDeg = 0, dur = u.castT, tick = 99f, color = TeleColor });
                    return true;
                }
                case "sweep": case "boss_sweep":
                {
                    float r = boss ? 3.6f : 2.6f;
                    if (dist > r) return false;
                    u.aimDir = dir;
                    BeginCast(u, "sweep", boss ? 0.9f : 0.75f, u.pos);
                    if (boss) AddZone(new Zone { kind = ZoneKind.TelegraphCircle, pos = u.pos, radius = r, dur = u.castT, tick = 99f, color = TeleColor });      // the anchor goes all the way round
                    else AddZone(new Zone { kind = ZoneKind.TelegraphCone, pos = u.pos, angle = Mathf.Atan2(dir.y, dir.x) * Mathf.Rad2Deg, length = r, arcDeg = 130f, dur = u.castT, tick = 99f, color = TeleColor });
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
            return CastEnemyLater(u, t, dist, dir);
        }

        void ResolveEnemyCast(Unit u, string id)
        {
            bool boss = u.enemy.type == EnemyType.Boss;
            if (ResolveEnemyLater(u, id)) return;
            switch (id)
            {
                case "stomp":
                {
                    float r = boss ? 3.4f : 2.6f;
                    onVfx?.Invoke(u.enemy.id, u.pos, boss ? 1f : r / 2.6f); onSfx?.Invoke("hit_heavy");
                    foreach (var h in DamageRadius(heroes, u.pos, r)) { Damage(u, h, u.Atk * (boss ? 2.5f : 2f), DmgKind.Skill); Stun(h, boss ? 1.5f : 1f); }
                    break;
                }
                case "thrust":
                {
                    float len = boss ? 6f : 4.2f;
                    onVfx?.Invoke(u.enemy.id, u.pos + new Vector2(0, 0.6f) + u.aimDir * 0.5f, 1.2f); onSfx?.Invoke("hit_heavy");
                    foreach (var h in InLine(heroes, u.pos, u.aimDir, len, boss ? 0.8f : 0.6f)) { Damage(u, h, u.Atk * (boss ? 2.2f : 1.8f), DmgKind.Skill); Knockback(h, u.aimDir, boss ? 1.5f : 1f, 0.25f); }
                    break;
                }
                case "charge":
                {
                    const float speed = 18f, nose = 1f;
                    Vector2 a = u.pos, dir = u.aimDir; float dmg = u.Atk * 2.2f;
                    onSfx?.Invoke("hit_heavy");
                    // it runs its lane and tramples each hero as it gets there
                    foreach (var h in InLine(heroes, a, dir, 6.5f, 0.9f))
                        After(Mathf.Max(0f, Vector2.Dot(h.pos - a, dir) - nose) / speed, () =>
                        {
                            if (u.dead || h.dead) return;
                            Damage(u, h, dmg, DmgKind.Skill); onVfx?.Invoke("crit_hit", h.pos + Chest, 1f);
                            Knockback(h, new Vector2(-dir.y, dir.x) * (Rand() < 0.5f ? 1 : -1), 1.4f, 0.25f);
                        });
                    for (int k = 0; k < 4; k++) { Vector2 at = a + dir * (1.2f * k); After(1.2f * k / speed, () => onVfx?.Invoke(u.enemy.id, at, 0.9f)); }
                    u.kbVel = dir * speed; u.kbT = 0.3f;
                    break;
                }
                case "sweep":
                {
                    float r = boss ? 3.6f : 2.6f;
                    if (boss) onAreaVfx?.Invoke("anchor_spin", u.pos, r);
                    else onVfx?.Invoke(u.enemy.id, u.pos + u.aimDir * 1.2f + new Vector2(0, 0.6f), 2f);
                    onSfx?.Invoke("hit_heavy");
                    foreach (var h in boss ? DamageRadius(heroes, u.pos, r) : InCone(heroes, u.pos, u.aimDir, r, 130f)) { Damage(u, h, u.Atk * (boss ? 1.8f : 1.5f), DmgKind.Skill); Knockback(h, (h.pos - u.pos).normalized, boss ? 3f : 2f, 0.3f); }
                    break;
                }
                case "heavy_bolt":
                {
                    var t = u.castTarget;
                    if (t == null || t.dead) t = Nearest(u, heroes);
                    if (t == null) break;
                    float dmg = u.Atk * 2.5f;
                    var p = Shoot(u, t, u.enemy.proj, 13f, pr => { if (pr.target != null && !pr.target.dead) { Damage(u, pr.target, dmg, DmgKind.Skill); onVfx?.Invoke(u.enemy.id, pr.target.pos + new Vector2(0, 0.7f), 1f); onSfx?.Invoke("hit_heavy"); } });
                    p.scale = 1.8f;
                    break;
                }
                case "heal_slam":
                {
                    Heal(u, u, u.maxHp * 0.08f);
                    onVfx?.Invoke("heal", u.pos, 1.5f);
                    onVfx?.Invoke(u.enemy.id, u.pos, 0.9f); onSfx?.Invoke("hit_heavy");
                    foreach (var h in DamageRadius(heroes, u.pos, 2.4f)) Damage(u, h, u.Atk * 1.2f, DmgKind.Skill);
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
                    onVfx?.Invoke(u.enemy.id, t.pos + new Vector2(0, 0.7f), 1.2f); onSfx?.Invoke("hit_heavy");
                    foreach (var h in DamageRadius(heroes, t.pos, boss ? 1.8f : 1.3f)) Damage(u, h, u.Atk * (boss ? 2.5f : 2f), DmgKind.Skill);
                    u.atkTimer = 0.4f;
                    break;
                }
            }
        }
    }
}
