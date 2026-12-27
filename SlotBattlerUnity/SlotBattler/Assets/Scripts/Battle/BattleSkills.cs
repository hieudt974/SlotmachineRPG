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
            if (u.casting == null && !u.away && u.channelT <= 0) u.Swing(SkillSwing, PoseOf(sk?.def.id));
            onSkill?.Invoke(u);
            if (sk != null) onText?.Invoke(u, sk.def.name, Pal.Yellow);
            return true;
        }

        static Unit.Pose PoseOf(string skill)
        {
            switch (skill)
            {
                case "shield_bash": return Unit.Bash;
                case "power_shot": return Unit.PowerShot;
                case "whirlwind": return Unit.Whirl;
                case "sunfall": return Unit.SunCall;
                case "arrow_rain": return Unit.SkyShot;
                default: return null;
            }
        }

        /// The hero stands still and plays this clip in a loop: no other action until the time is over.
        void Channel(Unit u, string clip, float time) { u.channel = clip; u.channelT = time; u.state = UState.Skill; u.animAttackT = 0; }

        /// The circle under a hero for as long as a spell goes on. It is gone with him.
        void CastCircle(Unit u, float time, float radius, string fx = "cast_circle") => AddZone(new Zone { kind = ZoneKind.Vfx, vfx = fx, follow = u, pos = u.pos, radius = radius, dur = time, tick = 99f, open = 0.15f, close = 0.2f });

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
            if (u.skillActive <= 0) u.channel = null;
            u.animAttackT = 0.12f; u.animDur = 0.2f;      // hold the strike pose while channelling
            u.tickT -= dt;
            while (u.tickT <= 0)
            {
                u.tickT += 0.1f;
                foreach (var e in InLine(enemies, u.Staff, u.aimDir, BeamLength, BeamHalf)) if (e.pos.y < Db.FieldTop + 0.2f) Damage(u, e, u.Atk * 0.3f, DmgKind.Skill);
            }
        }

        // =====================================================================================
        // heroes
        // =====================================================================================
        // Every skill starts from the middle of the body (Unit.Center): its area, its effect and its aim. Skills on an enemy lie on the middle of that enemy.
        // Only what a unit wears or stands on is played on its feet (heal, buff_up, shield_up, summon_beam, star_fall, coin_burst, the magic circle).

        /// How far it is from the middle of u to the nearest point of the hit circle of t: an area of this radius just touches it.
        static float Edge(Unit u, Unit t) => Vector2.Distance(u.Center, t.Center) - t.hit;

        /// Run something a little later (follow-up strikes, falling meteors).
        void After(float t, System.Action a) => AddZone(new Zone { kind = ZoneKind.Vfx, dur = t, tick = 99f, onEnd = z => a() });

        /// The enemies closest to a point, nearest first.
        List<Unit> Closest(Vector2 c, float r, Unit skip = null)
        {
            var l = enemies.FindAll(e => e != skip && e.Targetable && Vector2.Distance(e.Center, c) <= r + e.radius);
            l.Sort((a, b) => (a.Center - c).sqrMagnitude.CompareTo((b.Center - c).sqrMagnitude));
            return l;
        }

        /// The enemy within reach around whom an area catches the most of them.
        Unit BestMark(Unit u, float reach, float r)
        {
            Unit best = u.target ?? u; int bn = -1;
            foreach (var e in enemies)
            {
                if (!e.Targetable || Vector2.Distance(e.pos, u.pos) > reach) continue;
                int n = InRadius(enemies, e.Center, r).Count;
                if (n > bn) { bn = n; best = e; }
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
                Vector2 dir = Aim(u.Center, t.Center, new Vector2(u.facing, 0));
                if (u.Has("cleave"))
                {
                    onConeVfx?.Invoke(u.hero.id == "S_COLOSSUS" ? "cut_bone" : u.hero.id == "S_TITAN" ? "cut_brass" : "cut_steel", u.Center, dir, u.range + 0.9f);
                    foreach (var e in InCone(enemies, u.Center, dir, u.range + 0.9f, 150f)) { Damage(u, e, dmg, DmgKind.Basic); OnHeroHit(u, e); }
                    if (!t.dead && Edge(u, t) > u.range + 0.9f) Damage(u, t, dmg, DmgKind.Basic);
                }
                else
                {
                    Damage(u, t, dmg, DmgKind.Basic); OnHeroHit(u, t);
                    onVfx?.Invoke("hit_spark", t.Struck(u.Center), 1f);      // the swing itself is in the sheet of the hero: no cut on top of it
                }
                onSfx?.Invoke("hit_melee");
                if (u.Has("twin_axes")) After(0.14f, () =>
                {
                    if (u.dead || t.dead) return;
                    ExtraSwing(u, 0.22f, () =>
                    {
                        if (t.dead) return;
                        Damage(u, t, dmg * 0.65f, DmgKind.Basic); OnHeroHit(u, t);
                        onVfx?.Invoke("hit_spark", t.Struck(u.Center) + new Vector2(0.15f, -0.2f), 1f);
                    });
                });
                if (u.Has("fan_of_knives") && u.basicCount % 3 == 0)
                    for (int i = -2; i <= 2; i++)
                    {   // a fan that flies on through whoever it meets
                        float a = Mathf.Atan2(dir.y, dir.x) + i * 14f * Mathf.Deg2Rad;
                        Pierce(u, new Vector2(Mathf.Cos(a), Mathf.Sin(a)), 5.5f, 0.2f, u.Has("venom") ? "knife_venom" : "knife", 13f, e =>
                        {
                            Damage(u, e, dmg * 0.6f, DmgKind.Skill); OnHeroHit(u, e);
                            onVfx?.Invoke("hit_spark", e.Struck(u.Center), 0.8f);
                        }).scale = 1.4f;
                    }
                return;
            }
            // every 4th attack is the big orb, instead of the plain one
            if (u.Has("arcane_focus") && u.basicCount % 4 == 0) { Burst(u, t, dmg); return; }
            if (u.Has("chain_spark")) { Chain(u, t, dmg); return; }
            bool frost = u.Has("frost_arrows");
            string sprite = frost ? "arrow_frost" : u.hero.id == "H_BOW" && u.form >= 3 ? "arrow_leaf" : u.hero.proj;
            if (sprite == "gear") { Shoot(u, t, sprite, 10.5f, p => ArrowHit(u, p, dmg, false, sprite), 1.5f); return; }      // Otto lobs it
            Shoot(u, t, sprite, 14f, p => ArrowHit(u, p, dmg, frost, sprite, u.Has("ricochet") ? new List<Unit>() : null));
        }

        // Whatever a shot blows up is measured from the shot itself (p.pos), not from the feet of its target: that is where the blast is seen.
        void Burst(Unit u, Unit t, float dmg) => Shoot(u, t, "orb_arcane", 11f, p =>
        {
            Vector2 at = p.pos;
            onAreaVfx?.Invoke("blast_arcane", at, 1.4f);
            foreach (var e in DamageRadius(enemies, at, 1.4f)) Damage(u, e, dmg * 1.2f, DmgKind.Skill);
        }).scale = 1.6f;

        const int Bounces = 2;

        /// been: Ricochet Gale, whom this arrow has hit so far (null = it does not bounce).
        void ArrowHit(Unit u, Projectile shot, float dmg, bool frost, string sprite, List<Unit> been = null)
        {
            var t = shot.target;
            if (t == null || t.dead) return;
            float k = 1f;
            if (u.Has("eagle_eye")) k += 0.45f * Mathf.Clamp01((Vector2.Distance(u.pos, t.pos) - 2f) / 6f);
            if (frost && t.slowT > 0) k += 0.2f;
            Vector2 at = t.Center;
            Damage(u, t, dmg * k, DmgKind.Basic); OnHeroHit(u, t);
            if (u.hero.id == "H_MAGE")
            {
                onAreaVfx?.Invoke("blast_arcane_s", shot.pos, 1.1f);
                foreach (var e in DamageRadius(enemies, shot.pos, 1.1f)) if (e != t) Damage(u, e, dmg * 0.25f, DmgKind.Basic);
            }
            else onVfx?.Invoke("hit_spark", t.Struck(shot.pos), 1f);
            if (frost) Slow(t, 0.35f, 2f);
            onSfx?.Invoke("hit_arrow");
            if (been == null || been.Count >= Bounces + 1) return;
            // on to somebody it has not hit yet; when all have had it, back to the first one. A lone enemy is hit once
            been.Add(t);
            if (been.Count > Bounces) return;
            Unit next = Closest(at, 4f, t).Find(e => !been.Contains(e));
            if (next == null && been[0] != t && been[0].Targetable) next = been[0];
            if (next == null) return;
            var pr = Shoot(u, next, sprite, 14f, p => ArrowHit(u, p, been.Count == 1 ? dmg * 0.65f : dmg, frost, sprite, been));
            pr.pos = pr.from = at;
        }

        /// Chain Spark: the lightning leaves the staff and jumps from enemy to enemy, one after the other. Pip keeps the spell going until the last one is hit.
        const float HopTime = 0.2f, HopEnd = 0.24f; const int Hops = 3;
        void Chain(Unit u, Unit t, float dmg)
        {
            Channel(u, "cast", HopEnd);
            Hop(u, t, u.Staff, dmg, new List<Unit>());
        }

        void Hop(Unit u, Unit t, Vector2 from, float dmg, List<Unit> hit)
        {
            Vector2 to = t.Struck(from), at = t.Center;
            hit.Add(t);
            Lightning(from, to); onVfx?.Invoke("chain_hit", to, 1f); onSfx?.Invoke("lightning");
            Damage(u, t, dmg * (hit.Count == 1 ? 1f : 0.55f), DmgKind.Basic);
            if (hit.Count >= Hops || !Closest(at, 3.5f).Exists(e => !hit.Contains(e))) return;
            u.channelT = HopTime + HopEnd;
            After(HopTime, () =>
            {
                if (u.dead) return;
                if (!t.dead) { at = t.Center; to = t.Struck(from); }      // it leaves from where he stands now
                var next = Closest(at, 3.5f).Find(e => !hit.Contains(e));
                if (next != null) Hop(u, next, to, dmg, hit);
            });
        }

        void Lightning(Vector2 a, Vector2 b)
        {
            Vector2 d = b - a;
            AddZone(new Zone { kind = ZoneKind.Spark, vfx = "chain_bolt", pos = a, angle = Mathf.Atan2(d.y, d.x) * Mathf.Rad2Deg, length = Mathf.Max(0.3f, d.magnitude), dur = 0.28f, tick = 99f });
        }

        // ------------------------------------------------------------------ active skills
        // Effects with a wind-up of their own hurt when the picture does: the pillar of light comes down, the ice breaks out, the wave curls over.
        const float BeamHit = 0.13f, IceHit = 0.13f, WaveTime = 0.45f;
        /// The Astral Beam starts at the orb of the staff (Unit.Staff) and runs off the screen. The view draws it from the same point, with the same length and width.
        public const float BeamLength = 26f, BeamHalf = 0.6f, BeamTime = 2f;
        /// Sunfall: the light lands this long after it was called; the sheets sun_zone and sun_ray are drawn for this time.
        public const float SunHit = 0.35f;
        /// Phantom Legion: how long Nyx dances while her shadows strike.
        const float LegionTime = 0.12f + 0.16f * 7 + PhantomTime;

        /// Earthsplitter: Brunn stays on his axe until the crack has run to its end, only then he straightens up.
        const float SplitHold = 0.25f;
        /// Shadowstep: how long Nyx is gone before the smoke rises at her target, and how long that smoke hides her before she stands there and strikes.
        const float StepGone = 0.35f, StepSmoke = 0.15f;
        /// Phantom Legion: length of the swing of a phantom, and when its blade hits.
        public const float PhantomTime = 0.3f; const float PhantomHit = PhantomTime * Unit.StrikeAt;

        bool CastHero(Unit u, string id)
        {
            var t = u.target;
            if (t == null) return false;
            float dist = Vector2.Distance(u.pos, t.pos), edge = Edge(u, t);
            Vector2 dir = Aim(u.Center, t.Center, new Vector2(u.facing, 0));
            // nobody wastes a skill on an enemy that is still marching in
            if (t.pos.y > Db.FieldTop - 1f) return false;
            switch (id)
            {
                // ---- Rowan
                case "shield_bash":
                {
                    if (edge > u.range) return false;
                    u.aimDir = dir;
                    Strike(u, () =>
                    {
                        // The wave follows the actual damage cone.
                        onAimedVfx?.Invoke("shield_bash", u.Center, dir);
                        onSfx?.Invoke("hit_heavy");
                        foreach (var e in InCone(enemies, u.Center, dir, BashRadius, 120f)) { Damage(u, e, u.Atk * 1.8f, DmgKind.Skill); Knockback(e, dir, 0.5f, 0.2f); Stun(e, 1.2f); }
                    });
                    return true;
                }
                case "guardian_banner":
                {
                    if (dist > 5f) return false;
                    foreach (var h in SupportRadius(heroes, u.Center, 4f)) { Shield(u, h, u.maxHp * 0.15f, 4f); h.AddBuff("banner", 4f, atk: 0.15f); }
                    onAreaVfx?.Invoke("banner_ring", u.Center, 4f); onVfx?.Invoke("buff_up", u.pos, 1.2f);
                    onSfx?.Invoke("shield");
                    return true;
                }
                case "sunfall":
                {
                    if (dist > 5f) return false;
                    Vector2 at = BestMark(u, 5f, 2.4f).Center; float dmg = u.Atk * 2.6f;
                    Strike(u, () =>
                    {   // the sword is up: a ray comes down from the sky, and only when it lands the ground lights up and burns
                        onAreaVfx?.Invoke("sun_zone", at, 2.4f); onVfx?.Invoke("sun_ray", at, 1f); onSfx?.Invoke("skill_cast");
                        After(SunHit, () =>
                        {
                            onSfx?.Invoke("explosion");
                            foreach (var e in DamageRadius(enemies, at, 2.4f)) Damage(u, e, dmg, DmgKind.Skill);
                            foreach (var h in SupportRadius(heroes, u.Center, 4f)) { Heal(u, h, u.maxHp * 0.12f); onVfx?.Invoke("heal", h.pos, 0.8f); }
                        });
                    });
                    return true;
                }
                // ---- Brunn
                case "whirlwind":
                {
                    if (edge > 1.4f) return false;
                    float dmg = u.Atk * 0.7f, turn = Unit.Whirl.dur / 3f;
                    onSfx?.Invoke("hit_melee");
                    AddZone(new Zone { kind = ZoneKind.Vfx, vfx = "axe_whirl", follow = u, pos = u.Center, radius = 1.9f, dur = 0.82f, tick = 99f });      // the air goes round with him and dies down after him
                    for (int k = 0; k < 3; k++) After(turn * (k + 0.5f), () =>
                    {
                        if (u.dead) return;
                        onSfx?.Invoke("hit_melee");
                        foreach (var e in DamageRadius(enemies, u.Center, 1.9f)) { Damage(u, e, dmg, DmgKind.Skill); OnHeroHit(u, e); onVfx?.Invoke("hit_spark", e.Struck(u.Center), 0.8f); }
                    });
                    u.atkTimer = Mathf.Max(u.atkTimer, Unit.Whirl.dur);      // no axe swing in the middle of the spin
                    return true;
                }
                case "earthsplitter":
                {
                    if (dist > 4.5f) return false;
                    Strike(u, () =>
                    {   // the crack runs away from him and throws up whoever it reaches
                        u.holdT = SplitHold;
                        Vector2 a = u.Center; float dmg = u.Atk * 2.3f; var done = new HashSet<Unit>();
                        onSfx?.Invoke("hit_heavy");
                        for (int k = 1; k <= 4; k++)
                        {
                            Vector2 at = a + dir * (1.3f * k); float len = k == 4 ? 5.6f : 1.3f * k + 0.4f, size = 0.52f + 0.07f * k;
                            After(0.06f * (k - 1), () =>
                            {
                                onVfx?.Invoke("ground_slam", at, 0.55f); onVfx?.Invoke("earth_spike", at - new Vector2(0, 0.3f), size);      // rock breaks out of the crack, higher the further it runs
                                foreach (var e in InLine(enemies, a, dir, len, 0.8f)) if (done.Add(e)) { Damage(u, e, dmg, DmgKind.Skill); Stun(e, 0.8f); }
                            });
                        }
                    });
                    return true;
                }
                case "meteor_axe":
                {
                    if (dist > 7f) return false;
                    var mark = BestMark(u, 7f, 2.3f); Vector2 at = mark.Center;
                    u.castPos = at; u.airT = 0.45f; u.airMax = 0.45f; u.airFrom = u.pos; u.airTo = mark.pos + new Vector2(at.x > u.pos.x ? -0.5f : 0.5f, 0);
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
                    // she is gone in a cloud of smoke; a moment later a second one rises at her target, and out of it she strikes
                    onVfx?.Invoke("shadow_smoke", u.Center, 1f); onSfx?.Invoke("skill_cast");
                    u.away = true; u.state = UState.Skill; u.animAttackT = 0;
                    After(StepGone, () =>
                    {
                        if (u.dead) return;
                        if (!best.Targetable) best = Nearest(u, enemies);
                        if (best != null)
                        {
                            Vector2 side = new Vector2(best.pos.x >= u.pos.x ? 1 : -1, 0);
                            u.pos = best.pos + side * (u.body + best.body) * 0.95f;      // a step away from it, still inside her own reach
                            ClampToField(u);
                            u.facing = best.pos.x >= u.pos.x ? 1f : -1f; u.target = best;
                        }
                        onVfx?.Invoke("shadow_smoke", u.Center, 1f);
                    });
                    After(StepGone + StepSmoke, () =>
                    {
                        u.away = false;
                        if (u.dead || best == null) return;
                        u.stealthT = 1.2f; u.atkTimer = Mathf.Max(u.atkTimer, 0.2f);
                        u.Swing(SkillSwing);
                        Strike(u, () =>
                        {
                            if (best.dead) return;
                            onVfx?.Invoke("hit_spark", best.Struck(u.Center), 1.5f); onSfx?.Invoke("hit_heavy");
                            Damage(u, best, u.Atk * 2.4f, DmgKind.Skill); OnHeroHit(u, best);
                        });
                    });
                    return true;
                }
                case "phantom_legion":
                {
                    if (dist > 7f) return false;
                    float dmg = u.Atk;
                    Channel(u, "dance", LegionTime); CastCircle(u, LegionTime, 1.5f); onSfx?.Invoke("skill_cast");
                    for (int k = 0; k < 8; k++)
                    {
                        float s = k % 2 == 0 ? 1f : -1f;
                        After(0.12f + 0.16f * k, () =>
                        {   // a shadow of her steps out beside the enemy, its blade goes through him on the contact frame
                            var e = RandomOf(enemies);
                            if (e == null || u.dead) return;
                            onPhantom?.Invoke(u, e.pos + new Vector2(s * Mathf.Max(0.8f, e.hit), 0), -s);
                            After(PhantomHit, () =>
                            {
                                if (e.dead || u.dead) return;
                                onAimedVfx?.Invoke("shadow_cut", e.Struck(e.Center + new Vector2(s, 0)), new Vector2(-s, Rand(-0.7f, 0.1f)));
                                onSfx?.Invoke("hit_melee");
                                Damage(u, e, dmg, DmgKind.Skill); OnHeroHit(u, e);
                            });
                        });
                    }
                    return true;
                }
                // ---- Fern
                case "multishot":
                {
                    if (dist > u.range + 0.5f) return false;
                    if (Closest(u.Center, u.range + 2f).Count == 0) return false;
                    float dmg = u.Atk; bool frost = u.Has("frost_arrows"); string sprite = frost ? "arrow_frost" : u.form >= 3 ? "arrow_leaf" : "arrow";
                    Strike(u, () =>
                    {
                        var l = Closest(u.Center, u.range + 2f);
                        for (int i = 0; i < 5 && l.Count > 0; i++) Shoot(u, l[i % l.Count], sprite, 13f, p => ArrowHit(u, p, dmg, frost, sprite)).bow = 0.65f * (2 - i);      // they fan out, also when all five go for one enemy
                    });
                    onSfx?.Invoke("skill_cast");
                    return true;
                }
                case "power_shot":
                {
                    if (dist > u.range + 1f) return false;
                    float dmg = u.Atk * 2.8f;
                    u.aimDir = dir;
                    After(Unit.PowerShot.until[0], () => { if (!u.dead && u.strike != null) onAimedVfx?.Invoke("power_aim", u.Center, dir); });
                    Strike(u, () =>
                    {
                        Vector2 a = u.Center, d = t.dead ? dir : Aim(a, t.Center, dir);
                        onAimedVfx?.Invoke("power_muzzle", a + d * 0.6f, d); onSfx?.Invoke("hit_arrow");
                        Pierce(u, d, 11f, 0.35f, "arrow_power", 18f, e => { Damage(u, e, dmg, DmgKind.Skill); onVfx?.Invoke("power_hit", e.Struck(u.Center), 1f); onSfx?.Invoke("hit_heavy"); });
                    });
                    onSfx?.Invoke("skill_cast");
                    return true;
                }
                case "arrow_rain":
                {
                    if (dist > u.range + 1.5f) return false;
                    Vector2 at = BestMark(u, u.range + 1.5f, 2.3f).Center; float dmg = u.Atk * 0.45f;
                    string arrow = u.Has("frost_arrows") ? "arrow_frost" : "arrow_leaf";
                    Strike(u, () =>
                    {
                        for (int k = 0; k < Unit.SkyVolleys; k++) After(Unit.SkyShotEach * k, () =>
                        {   // up they go, out of the picture: a small fan
                            if (u.dead) return;
                            Vector2 bow = u.Center + new Vector2(u.facing * 0.75f, 1f);
                            for (int i = 0; i < RainArrows; i++)
                            {
                                var up = ShootAt(u, bow + new Vector2(u.facing * (5f + 1.7f * (i - 2)), 16f), arrow, 32f + 1.5f * (i % 3), null); up.pos = up.from = bow; up.scale = 1.1f;
                            }
                            onSfx?.Invoke("hit_arrow");
                        });
                        After(RainDelay, () => Rain(u, at, arrow, dmg));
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
                    Vector2 at = BestMark(u, u.range + 1f, 2.5f).Center;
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
                    Channel(u, "cast", 2.15f); CastCircle(u, 2.15f, 1.7f); onSfx?.Invoke("skill_cast");      // Pip keeps casting until the last one is down
                    for (int k = 0; k < 7; k++) After(0.1f + 0.26f * k, () =>
                    {
                        var e = RandomOf(enemies);
                        if (e == null) return;
                        Vector2 at = e.Center;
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
                    BeginCast(u, "beam", 0.45f, t.Center, t); u.channel = "cast";
                    CastCircle(u, 0.45f + BeamTime, 1.7f);
                    return true;
                }
            }
            return CastLater(u, id, t, dist, dir);
        }

        void ResolveHeroCast(Unit u, string id)
        {
            if (id != "beam") return;
            Vector2 goal = u.castTarget != null && !u.castTarget.dead ? u.castTarget.Center : u.castPos;
            if (Mathf.Abs(goal.x - u.pos.x) > 0.05f) u.facing = Mathf.Sign(goal.x - u.pos.x);
            // from the orb of the staff; somebody who stands closer than that is aimed at from the body
            Vector2 from = u.Staff, aim = goal - from, body = goal - u.Center;
            if (aim.magnitude < 0.8f || Vector2.Dot(aim, body) < 0f) aim = body;
            if (aim.sqrMagnitude < 0.01f) aim = Vector2.up;
            u.aimDir = aim.normalized;
            u.skillActive = BeamTime; u.tickT = 0f; u.animAttackT = 0; u.channel = "cast";
            AddZone(new Zone
            {
                kind = ZoneKind.Beam, vfx = "beam_arcane", follow = u, pos = from, dur = BeamTime, tick = 99f, open = 0.08f, close = 0.15f,
                angle = Mathf.Atan2(u.aimDir.y, u.aimDir.x) * Mathf.Rad2Deg, length = BeamLength, width = BeamHalf * 2f,
            });
            onSfx?.Invoke("skill_cast");
        }

        /// Arrow Rain: every volley Fern sends up comes down RainDelay later, a little slower one after the other. RainArrows in each.
        const float RainDelay = 0.45f, RainGap = 0.36f, RainRadius = 2.3f; const int RainArrows = 5;

        /// Each arrow hurts only the one enemy it comes down on, so a big body catches more of them than a small one. They are spread evenly over the area: the first of
        /// each volley near its middle, the last near its edge.
        void Rain(Unit u, Vector2 at, string arrow, float dmg)
        {
            AddZone(new Zone { kind = ZoneKind.TelegraphCircle, pos = at, radius = RainRadius, dur = RainGap * (Unit.SkyVolleys - 1) + 0.4f, tick = 99f, color = Pal.Green });
            for (int v = 0; v < Unit.SkyVolleys; v++)
            {
                float turn = Rand(0f, 2f * Mathf.PI);
                for (int k = 0; k < RainArrows; k++)
                {
                    float a = turn + 2.4f * k + Rand(-0.3f, 0.3f), r = RainRadius * Mathf.Sqrt((k + Rand()) / RainArrows);
                    Vector2 q = at + new Vector2(Mathf.Cos(a), Mathf.Sin(a)) * r;
                    After(Mathf.Max(0.01f, RainGap * v + 0.03f * k), () =>
                    {
                        var p = ShootAt(u, q, arrow, 40f, pp => RainHit(u, pp, dmg));
                        p.scale = 1.25f; p.pos = p.from = q + new Vector2(1.6f, 7f);
                    });
                }
            }
        }

        void RainHit(Unit u, Projectile p, float dmg)
        {
            Unit hit = null; float best = float.MaxValue;
            foreach (var e in DamageRadius(enemies, p.to, p.radius * p.scale))
            {   // two stand where it falls: the one it is deeper in
                float d = Vector2.Distance(e.Center, p.to) / e.hit;
                if (d < best) { best = d; hit = e; }
            }
            if (hit == null) { onVfx?.Invoke("smoke_poof", p.to, 0.4f); return; }      // into the ground
            onVfx?.Invoke("hit_spark", p.to, 0.8f); onSfx?.Invoke("hit_arrow");
            Damage(u, hit, dmg, DmgKind.Skill);
        }

        /// Rowan's last stand: once per battle he gets up again in a burst of light.
        void Undying(Unit u)
        {
            u.undyingUsed = true;
            u.hp = u.maxHp * 0.5f;
            onText?.Invoke(u, "UNDYING", Pal.Yellow);
            onAreaVfx?.Invoke("blast_holy", u.Center, 2.4f); onSfx?.Invoke("shield");
            foreach (var e in DamageRadius(enemies, u.Center, 2.4f)) { Damage(u, e, u.Atk * 2.5f, DmgKind.Skill); Knockback(e, (e.pos - u.pos).normalized, 1.2f, 0.25f); }
        }

        // =====================================================================================
        // enemies (elites and bosses)
        // =====================================================================================
        bool CastEnemy(Unit u)
        {
            var t = u.target;
            if (t == null) return false;
            float dist = Vector2.Distance(u.pos, t.pos), edge = Edge(u, t);      // the areas are wanted a little inside their edge, or a step back would be enough to get out
            Vector2 dir = Aim(u.Center, t.Center, Vector2.down);
            bool boss = u.IsBoss;
            switch (u.enemy.skill)
            {
                case "stomp": case "boss_stomp":
                {
                    float r = boss ? 3.4f : 2.6f;
                    if (edge > r - 0.4f) return false;
                    BeginCast(u, "stomp", boss ? 1.0f : u.enemy.id == "mon_sand_golem" ? 0.55f : 0.85f, u.Center);
                    AddZone(new Zone { kind = ZoneKind.TelegraphCircle, pos = u.Center, follow = u, radius = r, dur = u.castT, tick = 99f, color = TeleColor });
                    return true;
                }
                case "thrust": case "boss_thrust":
                {
                    // the drill is levelled at the target, then he runs behind it
                    if (!AimDash(u, t, boss ? 6f : 4.6f, DrillTip)) return false;
                    BeginCast(u, "thrust", boss ? 0.8f : 0.7f, u.pos);
                    DashLane(u, boss ? 1.6f : 1.2f);
                    return true;
                }
                case "boss_charge":
                {
                    // the boar paws the ground, then runs its lane
                    if (!AimDash(u, t, 6.5f, BoarNose)) return false;
                    BeginCast(u, "charge", 0.9f, u.pos);
                    DashLane(u, 1.8f);
                    return true;
                }
                case "sweep": case "boss_sweep":
                {
                    float r = boss ? 3.6f : 2.6f;
                    if (edge > r - 0.4f) return false;
                    u.aimDir = dir;
                    BeginCast(u, "sweep", boss ? 0.9f : 0.75f, u.Center);
                    if (boss) AddZone(new Zone { kind = ZoneKind.TelegraphCircle, pos = u.Center, radius = r, dur = u.castT, tick = 99f, color = TeleColor });      // the anchor goes all the way round
                    else AddZone(new Zone { kind = ZoneKind.TelegraphCone, pos = u.Center, angle = Mathf.Atan2(dir.y, dir.x) * Mathf.Rad2Deg, length = r, arcDeg = 130f, dur = u.castT, tick = 99f, color = TeleColor });
                    return true;
                }
                case "heavy_bolt":
                {
                    // aims at the hero furthest away (back line)
                    Unit far = null; float bd = -1;
                    foreach (var h in heroes) { if (!h.Targetable) continue; float d = Vector2.Distance(h.pos, u.pos); if (d > bd) { bd = d; far = h; } }
                    if (far == null || bd > 12f) return false;
                    BeginCast(u, "heavy_bolt", 0.6f, far.Center, far);
                    Vector2 d2 = Aim(u.Center, far.Center, Vector2.down); bd = Vector2.Distance(u.Center, far.Center);
                    AddZone(new Zone { kind = ZoneKind.TelegraphCone, pos = u.Center, angle = Mathf.Atan2(d2.y, d2.x) * Mathf.Rad2Deg, length = bd, width = 0.5f, arcDeg = 0, dur = 0.6f, tick = 99f, color = TeleColor });
                    return true;
                }
                case "heal_slam":
                {
                    if (edge > 2f) return false;
                    BeginCast(u, "heal_slam", 0.8f, u.Center);
                    AddZone(new Zone { kind = ZoneKind.TelegraphCircle, pos = u.Center, follow = u, radius = 2.4f, dur = 0.8f, tick = 99f, color = TeleColor });
                    return true;
                }
                case "blink": case "boss_blink":
                {
                    // jump onto the weakest hero
                    Unit weak = null;
                    foreach (var h in heroes) if (h.Targetable && (weak == null || h.hp < weak.hp)) weak = h;
                    if (weak == null) return false;
                    onVfx?.Invoke("smoke_poof", u.Center, 1.3f);
                    BeginCast(u, "blink", 0.55f, weak.Center, weak);
                    u.stealthT = 0.55f;
                    AddZone(new Zone { kind = ZoneKind.TelegraphCircle, pos = weak.Center, follow = weak, radius = boss ? 1.8f : 1.3f, dur = 0.55f, tick = 99f, color = TeleColor });
                    return true;
                }
            }
            return CastEnemyLater(u, t, dist, dir);
        }

        /// Runs down a lane (boss_charge, thrust) go from the FEET: from there to the feet of the target, so the lane lies on the ground and the unit stays in its middle.
        /// How far the nose of the boar and the tip of the drill are ahead of the feet, and how fast the two run.
        const float BoarNose = 1.1f, BoarSpeed = 18f, DrillTip = 2.2f, DrillSpeed = 13f;

        bool AimDash(Unit u, Unit t, float len, float nose)
        {
            float far = Vector2.Distance(u.pos, t.pos);
            if (far > len - 0.5f) return false;
            u.aimDir = Aim(u.pos, t.pos, Vector2.down);
            if (Mathf.Abs(u.aimDir.x) > 0.05f) u.facing = Mathf.Sign(u.aimDir.x);
            u.lane = Mathf.Max(RoomAhead(u, u.aimDir, len - nose) + nose, Mathf.Min(len, far + 0.3f));      // it ends where the unit has to stop, but always reaches the target
            return true;
        }

        void DashLane(Unit u, float width) => AddZone(new Zone { kind = ZoneKind.TelegraphCone, pos = u.pos, follow = u, angle = Mathf.Atan2(u.aimDir.y, u.aimDir.x) * Mathf.Rad2Deg, length = u.lane, width = width, arcDeg = 0, dur = u.castT, tick = 99f, color = TeleColor });

        /// How far u can go that way, up to max, before the side of the field would push it out of its lane.
        static float RoomAhead(Unit u, Vector2 dir, float max)
        {
            float side = EdgeX(u);
            if (dir.x > 0.01f) max = Mathf.Min(max, (side - u.pos.x) / dir.x); else if (dir.x < -0.01f) max = Mathf.Min(max, (-side - u.pos.x) / dir.x);
            if (dir.y > 0.01f) max = Mathf.Min(max, (TopY(u) - u.pos.y) / dir.y); else if (dir.y < -0.01f) max = Mathf.Min(max, (BottomY - u.pos.y) / dir.y);
            return Mathf.Max(0f, max);
        }

        /// Starts the run and returns its length.
        float Dash(Unit u, float nose, float speed)
        {
            float run = RoomAhead(u, u.aimDir, u.lane - nose), time = run / speed;
            u.kbVel = u.aimDir * speed; u.kbT = time;
            u.recoverT = Mathf.Max(u.recoverT, time + 0.2f);
            return run;
        }

        /// A blow on the ground: the earth cracks below the units, the blow itself lies above them and reaches exactly as far as the damage. Everyone it hits shows a hit.
        List<Unit> Slam(Unit u, float r)
        {
            onAreaVfx?.Invoke("ground_crack", u.Center, r); onAreaVfx?.Invoke(u.enemy.id, u.Center, r); onSfx?.Invoke("hit_heavy");
            var hit = DamageRadius(heroes, u.Center, r);
            foreach (var h in hit) onVfx?.Invoke(u.enemy.hitFx, h.Struck(u.Center), 1.2f);
            return hit;
        }

        /// Where a blinking unit lands: beside its target, as far away as its arms reach, on the side with more room.
        Vector2 BlinkSpot(Unit u, Unit t)
        {
            float off = Mathf.Max(Gap(u, t), u.range + t.radius - 0.2f), best = float.MinValue; Vector2 spot = u.pos;
            for (int s = -1; s <= 1; s += 2)
            {
                Vector2 p = InField(u, t.pos + new Vector2(s * off, 0.1f));
                float room = 3f * Mathf.Min(0f, Vector2.Distance(p, t.pos) - off), near = 3f;
                foreach (var h in heroes) if (h != t && !h.dead) near = Mathf.Min(near, Apart(h.pos, p));
                room += near - 0.01f * Vector2.Distance(p, u.pos);
                if (room > best) { best = room; spot = p; }
            }
            return spot;
        }

        void ResolveEnemyCast(Unit u, string id)
        {
            bool boss = u.IsBoss;
            if (ResolveEnemyLater(u, id)) return;
            switch (id)
            {
                case "stomp":
                {
                    float r = boss ? 3.4f : 2.6f;
                    foreach (var h in Slam(u, r)) { Damage(u, h, u.Atk * (boss ? 2.5f : 2f), DmgKind.Skill); Stun(h, boss ? 1.5f : 1f); }
                    break;
                }
                case "thrust":
                {
                    // he runs his lane behind the drill: whoever the tip meets is hurt and pushed along in front of it to the end of the lane
                    Vector2 a = u.pos, dir = u.aimDir; float dmg = u.Atk * (boss ? 2.2f : 1.8f), run = Dash(u, DrillTip, DrillSpeed), end = run + DrillTip;
                    u.holdT = u.dashT = run / DrillSpeed + 0.08f;
                    onSfx?.Invoke("hit_heavy");
                    foreach (var h in InLine(heroes, a, dir, u.lane, boss ? 0.8f : 0.6f))
                    {
                        float along = Vector2.Dot(h.Center - a, dir), push = Mathf.Max(0.8f, end + 0.5f * h.hit - along);
                        After(Mathf.Max(0f, along - 0.5f * h.hit - DrillTip) / DrillSpeed, () =>
                        {
                            if (u.dead || h.dead) return;
                            Damage(u, h, dmg, DmgKind.Skill); onVfx?.Invoke(u.enemy.id, h.Center + dir * 0.2f, 0.65f);
                            Knockback(h, dir, push, push / DrillSpeed);
                        });
                    }
                    for (int k = 0; k * 0.8f <= run; k++) { Vector2 at = a + dir * (0.8f * k); After(0.8f * k / DrillSpeed, () => onVfx?.Invoke("smoke_poof", at, 0.55f)); }
                    break;
                }
                case "charge":
                {
                    const float speed = BoarSpeed;
                    Vector2 a = u.pos, dir = u.aimDir; float dmg = u.Atk * 2.2f, run = Dash(u, BoarNose, speed);
                    onSfx?.Invoke("hit_heavy");
                    // it runs its lane and tramples each hero as it gets there
                    foreach (var h in InLine(heroes, a, dir, u.lane, 0.9f))
                        After(Mathf.Max(0f, Vector2.Dot(h.Center - a, dir) - BoarNose) / speed, () =>
                        {
                            if (u.dead || h.dead) return;
                            Damage(u, h, dmg, DmgKind.Skill); onVfx?.Invoke("crit_hit", h.Center, 1f);
                            Knockback(h, new Vector2(-dir.y, dir.x) * (Rand() < 0.5f ? 1 : -1), 1.4f, 0.25f);
                        });
                    for (int k = 0; k * 1.2f <= run; k++) { Vector2 at = a + dir * (1.2f * k); After(1.2f * k / speed, () => onVfx?.Invoke(u.enemy.id, at, 0.9f)); }
                    break;
                }
                case "sweep":
                {
                    float r = boss ? 3.6f : 2.6f;
                    if (boss) onAreaVfx?.Invoke("anchor_spin", u.Center, r);
                    else onVfx?.Invoke(u.enemy.id, u.Center + u.aimDir * 1.2f, 2f);
                    onSfx?.Invoke("hit_heavy");
                    foreach (var h in boss ? DamageRadius(heroes, u.Center, r) : InCone(heroes, u.Center, u.aimDir, r, 130f)) { Damage(u, h, u.Atk * (boss ? 1.8f : 1.5f), DmgKind.Skill); Knockback(h, (h.pos - u.pos).normalized, boss ? 3f : 2f, 0.3f); }
                    break;
                }
                case "heavy_bolt":
                {
                    var t = u.castTarget;
                    if (t == null || t.dead) t = Nearest(u, heroes);
                    if (t == null) break;
                    float dmg = u.Atk * 2.5f;
                    var p = Shoot(u, t, u.enemy.proj, 13f, pr => { if (pr.target != null && !pr.target.dead) { Damage(u, pr.target, dmg, DmgKind.Skill); onVfx?.Invoke(u.enemy.id, pr.target.Struck(pr.pos), 1f); onSfx?.Invoke("hit_heavy"); } });
                    p.scale = 1.8f;
                    break;
                }
                case "heal_slam":
                {
                    foreach (var h in Slam(u, 2.4f)) Damage(u, h, u.Atk * 1.2f, DmgKind.Skill);
                    Heal(u, u, u.maxHp * 0.08f);
                    After(0.35f, () => { if (!u.dead) onVfx?.Invoke("heal", u.pos, 1.5f); });      // first the blow is seen, then what it gives him
                    break;
                }
                case "blink":
                {
                    var t = u.castTarget;
                    if (t == null || t.dead) t = Nearest(u, heroes);
                    if (t == null) break;
                    u.pos = BlinkSpot(u, t);
                    if (Mathf.Abs(t.pos.x - u.pos.x) > 0.05f) u.facing = Mathf.Sign(t.pos.x - u.pos.x);
                    u.target = t; u.stealthT = 0;
                    onVfx?.Invoke("smoke_poof", u.pos + new Vector2(-0.4f * u.facing, 0.4f), 1f);
                    onVfx?.Invoke(u.enemy.id, t.Center, 1.2f); onSfx?.Invoke("hit_heavy");
                    foreach (var h in DamageRadius(heroes, t.Center, boss ? 1.8f : 1.3f)) Damage(u, h, u.Atk * (boss ? 2.5f : 2f), DmgKind.Skill);
                    u.atkTimer = 0.4f;
                    break;
                }
            }
        }
    }
}
