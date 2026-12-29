using System;
using System.Collections.Generic;
using UnityEngine;

namespace SB
{
    /// What makes each hero, monster and map different: innate traits, summons, the skills of Bo, Morrow, Otto, Mira and Jinx,
    /// monster traits, the skills of the later elites and bosses, and the map rules.
    public partial class BattleSim
    {
        /// Things that add units run at the start of the next step, so nobody changes a list that is being walked.
        readonly List<Action> later = new List<Action>();
        bool started, dawnUsed;
        float siegeT = 6f;

        void RunLater()
        {
            if (later.Count == 0) return;
            var l = later.ToArray(); later.Clear();
            foreach (var a in l) a();
        }

        bool AnyHero(string perk) { foreach (var h in heroes) if (!h.dead && h.Has(perk)) return true; return false; }

        // =====================================================================================
        // summons
        // =====================================================================================
        public Unit Summon(Unit o, string id, Vector2 pos, float life = -1f)
        {
            var d = Db.Summons[id];
            var u = new Unit
            {
                uid = ++uidSeq, isHero = true, summon = true, owner = o, hero = d, level = o.level, form = 1, spriteId = d.art, role = d.role, melee = d.melee,
                baseAtk = o.baseAtk * d.atk, baseHp = o.baseHp * d.hp, baseAmr = o.baseAmr * d.amr, aspdRate = d.aspd, range = d.range, moveSpd = d.moveSpd,
                radius = Db.RadiusNormal, body = Db.BodySmall, pos = pos, life = life, spawnT = 0.25f, facing = o.facing,
            };
            if (camp.rule == "bog") u.movePct -= 0.25f;
            u.SetHitbox();
            if (id == "S_TITAN" || id == "S_COLOSSUS") { u.perks.Add("cleave"); u.radius = Db.RadiusElite; u.body = Db.BodyElite; }
            if (id == "S_WALL") { u.perks.Add("spikes"); u.taunt = 0.12f; u.radius = 0.8f; u.body = Db.BodyHero; }
            if ((id == "S_TURRET" || id == "S_FLAMER") && o.Has("overclock")) u.aspdPct += 0.6f;
            if (id == "S_SKEL" && o.Has("raise_dead")) u.hpPct += 1f;      // Thick Bones
            if (id == "S_SKEL" && o.Has("grave_guard")) { u.hpPct += 1f; u.atkPct += 0.6f; }
            if (id == "S_TENTACLE") { u.baseHp = 1000000f; u.stealthT = 99f; }
            ClampToField(u);
            u.RecalcMaxHp(); u.hp = u.maxHp;
            u.atkTimer = u.AttackInterval * Rand(0.2f, 0.5f);
            heroes.Add(u);
            onSpawn?.Invoke(u);
            return u;
        }

        int CountOf(Unit owner, params string[] ids)
        {
            int n = 0;
            foreach (var h in heroes) if (h.summon && !h.dead && h.owner == owner && Array.IndexOf(ids, h.hero.id) >= 0) n++;
            return n;
        }
        static int TurretMax(Unit u) => u.Has("twin_turrets") ? 2 : 1;
        static int SkeletonMax(Unit u) => Db.SkeletonsMax + (u.Has("grave_guard") ? 2 : 0) + (u.Has("endless_army") ? 3 : 0);

        void BuildTurret(Unit u)
        {
            float side = CountOf(u, "S_TURRET", "S_FLAMER") == 0 ? 1.2f : -1.2f;
            if (u.pos.x + side > Db.FieldHalfW - 0.6f || u.pos.x + side < -Db.FieldHalfW + 0.6f) side = -side;
            bool flame = u.Has("flame_turret");
            // ahead of him, where its guns reach the fight
            Vector2 at = new Vector2(u.pos.x + side, Mathf.Max(u.pos.y + (flame ? 1.8f : 0.5f), flame ? 5f : 2.8f));
            var t = Summon(u, flame ? "S_FLAMER" : "S_TURRET", at);
            onSfx?.Invoke("shield");
            t.target = null;
        }

        void Raise(Unit u, Vector2 pos)
        {
            if (u.dead || CountOf(u, "S_SKEL") >= SkeletonMax(u)) return;
            Summon(u, "S_SKEL", pos);
            onVfx?.Invoke("magic_circle", pos, 0.6f);
        }

        void SummonDied(Unit t)
        {
            var o = t.owner;
            if (o == null || o.dead) return;
            if (t.hero.id == "S_TURRET" || t.hero.id == "S_FLAMER")
            {
                o.traitT = o.Has("scrap_bombs") ? 2f : 8f;
                if (o.Has("scrap_bombs")) BoomAt(o, t.Center, 1.8f, o.Atk * 3f);
            }
        }

        /// The fire sheet drawn closest to this radius.
        static string Blast(float r) => r < 1.55f ? "blast_s" : r < 2.05f ? "blast_m" : "blast_l";

        void BoomAt(Unit src, Vector2 at, float r, float dmg, float stun = 0f, string fx = null)
        {
            onAreaVfx?.Invoke(fx ?? Blast(r), at, r); onSfx?.Invoke("explosion");
            foreach (var e in DamageRadius(enemies, at, r)) { Damage(src, e, dmg, DmgKind.Skill); if (stun > 0) Stun(e, stun); }
        }

        // =====================================================================================
        // hero traits
        // =====================================================================================
        void StartTraits()
        {
            foreach (var u in heroes.ToArray())
                if (u.hero.id == "H_TINK") for (int i = 0; i < TurretMax(u); i++) BuildTurret(u);
        }

        /// Every step of a living hero or summon. False = it is gone.
        bool TickTrait(Unit u, float dt)
        {
            if (u.life > 0) { u.life -= dt; if (u.life <= 0) { Kill(u, null); return false; } }
            if (u.summon)
            {   // a turret with nothing in reach for a while is packed up and set up again next to Otto
                if (u.hero.id != "S_TURRET" && u.hero.id != "S_FLAMER") return true;
                bool busy = u.target == null || !u.target.Targetable || u.target.pos.y > Db.MarchY || Vector2.Distance(u.target.pos, u.pos) <= u.range + 0.6f;
                u.traitT = busy ? 0f : u.traitT + dt;
                if (u.traitT > 2.5f && u.owner != null && !u.owner.dead) { onVfx?.Invoke("smoke_poof", u.Center, 0.7f); u.owner.traitT = 0.6f; u.dead = true; onDeath?.Invoke(u); return false; }
                return true;
            }
            if (u.hero.id == "H_AXE") u.crowd = InRadius(enemies, u.Center, 1.9f).Count;
            if (u.hero.id == "H_TINK" && !rush && CountOf(u, "S_TURRET", "S_FLAMER") < TurretMax(u))
            {
                u.traitT -= dt;
                if (u.traitT <= 0) { u.traitT = 8f; later.Add(() => { if (!u.dead) BuildTurret(u); }); }
            }
            return true;
        }

        /// Mira: heal the most wounded ally in reach. False = nobody needs it.
        bool Mend(Unit u)
        {
            Unit worst = null; float wk = 0.93f;
            foreach (var h in heroes)
            {
                if (h.dead || h.spawnT > 0 || h.maxHp > 900000f || Vector2.Distance(h.pos, u.pos) > u.range + 2.5f) continue;
                float k = h.hp / h.maxHp + (h.summon ? 0.25f : 0f);
                if (k < wk) { wk = k; worst = h; }
            }
            if (worst == null) return false;
            var first = worst;
            Strike(u, () => MendHit(u, first));
            return true;
        }

        void MendHit(Unit u, Unit worst)
        {
            if (worst.dead) return;
            float amt = u.Atk;
            Vector2 from = u.Center + new Vector2(u.facing * 0.5f, 0.6f);
            var done = new List<Unit>();
            for (int k = 0; k < (u.Has("chain_light") ? 3 : 1) && worst != null; k++)
            {
                done.Add(worst);
                LightLine(from, worst.Center);
                Heal(u, worst, amt * (k == 0 ? 1f : 0.6f));
                onVfx?.Invoke("heal", worst.pos, 0.7f);
                from = worst.Center;
                Vector2 at = worst.Center; worst = null; float bk = 0.99f;
                foreach (var h in InRadius(heroes, at, 5f)) if (!done.Contains(h) && h.maxHp < 900000f && h.hp / h.maxHp < bk) { bk = h.hp / h.maxHp; worst = h; }
            }
            onSfx?.Invoke("heal");
        }

        void LightLine(Vector2 a, Vector2 b)
        {
            Vector2 d = b - a;
            AddZone(new Zone { kind = ZoneKind.Spark, pos = a, angle = Mathf.Atan2(d.y, d.x) * Mathf.Rad2Deg, length = Mathf.Max(0.1f, d.magnitude), width = 0.1f, dur = 0.16f, tick = 99f, color = Art.Hex("ffd76e") });
        }

        bool SecondDawn(Unit t)
        {
            if (dawnUsed || !AnyHero("second_dawn")) return false;
            dawnUsed = true;
            t.hp = t.maxHp * 0.6f; t.dots.Clear(); t.stunT = t.freezeT = 0;
            onText?.Invoke(t, "SECOND DAWN", Pal.Yellow);
            onVfx?.Invoke("star_fall", t.pos, 1.1f); onVfx?.Invoke("summon_beam", t.pos, 0.8f); onSfx?.Invoke("shield");
            return true;
        }

        /// Attacks of heroes and summons that do not work like a plain swing or arrow.
        bool LaterHeroAttack(Unit u, Unit t, float dmg)
        {
            switch (u.hero.id)
            {
                case "H_HOOK":
                    Shoot(u, t, "harpoon", 17f, p => HookHit(u, p.target, p.pos, dmg));
                    return true;
                case "H_NECRO":
                    Shoot(u, t, "skull_bolt", 11f, p =>
                    {
                        var e = p.target;
                        if (e == null || e.dead) return;
                        if (u.Has("soul_curse")) { e.vulnT = 4f; e.vulnPct = Mathf.Max(e.vulnPct, 0.25f); e.cursedBy = u; e.curseT = 4f; }
                        Damage(u, e, dmg, DmgKind.Basic);
                        onVfx?.Invoke("hit_spark", e.Struck(p.pos), 1f); onSfx?.Invoke("hit_arrow");
                    });
                    return true;
                case "H_LUCK":
                    if (u.Has("full_house") && u.basicCount % 4 == 0)
                    {
                        var l = Closest(u.Center, u.range + 2f);
                        for (int i = 0; i < 3 && i < l.Count; i++) Shoot(u, l[i], "card_royal", 15f + i, p => CardHit(u, p, dmg * 2f, true));
                    }
                    else { float k = Rand(0.5f, 2f); Shoot(u, t, "card", 15f, p => CardHit(u, p, dmg * k, k > 1.8f)); }
                    return true;
                case "S_FLAMER":
                {
                    // the flame leaves the nozzle, rolls out and burns whoever it reaches
                    Vector2 at = u.Center, dir = Aim(at, t.Center, new Vector2(u.facing, 0)); float reach = u.range + 0.5f;
                    onConeVfx?.Invoke("flame_cone", at, dir, reach); onSfx?.Invoke("explosion");
                    foreach (var e in InCone(enemies, at, dir, reach, 70f))
                        After(0.01f + 0.05f * Mathf.Max(0f, Vector2.Distance(e.Center, at) - e.hit), () => { if (e.dead) return; Damage(u, e, dmg, DmgKind.Skill); AddDot(u, e, "burn", dmg * 0.4f, 2f, 1); });
                    return true;
                }
            }
            return false;
        }

        void HookHit(Unit u, Unit t, Vector2 at, float dmg)
        {
            if (t == null || t.dead) return;
            if (t.enemy.flying) t.groundT = 3f;
            if (u.Has("barbed")) { AddDot(u, t, "bleed", u.Atk * 0.12f, 4f, 4); t.vulnT = 4f; t.vulnPct = Mathf.Max(t.vulnPct, 0.15f); }
            Damage(u, t, dmg, DmgKind.Basic);
            onVfx?.Invoke("hit_spark", t.Struck(at), 1f); onSfx?.Invoke("hit_melee");
            if (Vector2.Distance(t.pos, u.pos) > 1.3f) Knockback(t, u.pos - t.pos, 0.6f, 0.12f);
            if (u.Has("anchor_smash") && u.basicCount % 3 == 0)
            {
                onVfx?.Invoke("ground_slam", at, 0.8f); onSfx?.Invoke("hit_heavy");
                foreach (var e in DamageRadius(enemies, at, 1.5f)) { Damage(u, e, u.Atk * 1.8f, DmgKind.Skill); Stun(e, 1f); }
            }
        }

        void CardHit(Unit u, Projectile card, float dmg, bool lucky)
        {
            var t = card.target;
            if (t == null || t.dead) return;
            Damage(u, t, dmg, DmgKind.Basic);
            onVfx?.Invoke(lucky ? "crit_hit" : "hit_spark", t.Struck(card.pos), 0.9f); onSfx?.Invoke("hit_arrow");
        }

        // =====================================================================================
        // monster traits
        // =====================================================================================
        /// Damage of a hero against a monster. False = the attack passes through.
        bool VersusTraits(Unit src, Unit t, DmgKind kind, ref float m)
        {
            var e = t.enemy;
            if (kind == DmgKind.Dot || kind == DmgKind.True) return true;
            if (kind == DmgKind.Basic && e.dodge > 0 && t.stunT <= 0 && Rand() < e.dodge)
            {
                if (Rand() < 0.5f) onText?.Invoke(t, "MISS", Pal.Grey);
                return false;
            }
            if (e.flying && src.melee && t.groundT <= 0) m *= 0.5f;
            if (e.armored && kind == DmgKind.Basic) m *= 0.5f;
            if (src.isHero)
            {
                if (src.hero.id == "H_BOW" && (e.flying || !e.melee)) m *= 1.4f;
                if (src.hero.id == "H_BLADE" && t.target != null && t.target != src) m *= 1.35f;
                if ((t.stunT > 0 || t.slowT > 0) && AnyHero("captains_orders")) m *= 1.3f;
            }
            return true;
        }

        void Explode(Unit u)
        {
            onAreaVfx?.Invoke(u.enemy.id == "mon_fort_sapper" ? u.enemy.id : Blast(1.6f), u.Center, 1.6f); onSfx?.Invoke("explosion");
            float dmg = u.Atk * 3f;
            foreach (var h in DamageRadius(heroes, u.Center, 1.6f)) Damage(u, h, dmg, DmgKind.Skill);
            Kill(u, null);
        }

        void EnemyDied(Unit t)
        {
            foreach (var e in enemies)
                if (!e.dead && e.enemy.pack)
                {
                    int n = 0; foreach (var b in e.buffs) if (b.tag == "pack") n++;
                    if (n < 5) { e.AddBuff("pack", -1f, aspd: 0.15f, move: 0.1f, stack: true); if (n == 0) onVfx?.Invoke("buff_up", e.pos, 0.7f); }
                }
            if (t.enemy.splitInto != null) for (int k = -1; k <= 1; k += 2) Reinforce(t.enemy.splitInto, t.pos + new Vector2(0.5f * k, 0));
            foreach (var u in heroes)
            {
                if (u.dead || u.summon) continue;
                if (u.hero.id == "H_NECRO")
                {
                    if (t.cursedBy == u || u.Has("endless_army")) { Vector2 at = t.pos; var o = u; later.Add(() => Raise(o, at)); }
                }
                else if (u.hero.id == "H_LUCK" && u.Has("pickpocket") && run.pickGold < 80)
                {
                    run.pickGold += 8;
                    onText?.Invoke(t, "+8 GOLD", Pal.Gold); onVfx?.Invoke("coin_burst", t.pos, 0.6f);
                }
            }
        }

        /// A monster that was not part of the wave joins the fight.
        void Reinforce(string id, Vector2 pos)
        {
            if (Db.Enemy(id).type != EnemyType.Object) totalEnemies++;
            pos.x = Mathf.Clamp(pos.x, -Db.FieldHalfW, Db.FieldHalfW);      // one that splits up at the edge stays on the field
            later.Add(() => SpawnEnemy(new SpawnEvent { time = time, def = Db.Enemy(id), pos = pos }));
        }

        // =====================================================================================
        // map rules
        // =====================================================================================
        void TickRules(float dt)
        {
            if (sandbox || camp.rule != "siege" || rush) return;
            siegeT -= dt;
            if (siegeT > 0) return;
            siegeT = 9f;
            var h = RandomOf(heroes);
            if (h != null) Bombard(null, h.Center, 1.5f, 1.2f, o => o.maxHp * 0.14f, 0f);
        }

        /// A marked spot that is hit after a moment.
        void Bombard(Unit src, Vector2 at, float r, float delay, Func<Unit, float> dmg, float stun, string sprite = "boulder")
        {
            AddZone(new Zone { kind = ZoneKind.TelegraphCircle, pos = at, radius = r, dur = delay, tick = 99f, color = TeleColor });
            const float fall = 0.4f;
            After(Mathf.Max(0.01f, delay - fall), () =>
            {
                Vector2 from = at + new Vector2(1.2f, 8f);
                var p = new Projectile { src = src, homing = false, sprite = sprite, speed = Vector2.Distance(from, at) / fall, scale = 1.6f, from = from, pos = from, to = at };
                p.onHit = q =>
                {
                    bool powder = src?.enemy?.id == "mon_band_powder";
                    onVfx?.Invoke("ground_slam", at, r / 2.6f); onAreaVfx?.Invoke(powder ? src.enemy.id : Blast(r), at, r); onSfx?.Invoke("explosion");
                    foreach (var h in DamageRadius(heroes, at, r)) { Damage(src, h, dmg(h), DmgKind.Skill); if (stun > 0) Stun(h, stun); }
                };
                projectiles.Add(p); onProjectile?.Invoke(p);
            });
        }

        // =====================================================================================
        // hero skills
        // =====================================================================================
        const float KrakenTime = 2.5f;
        bool CastLater(Unit u, string id, Unit t, float dist, Vector2 dir)
        {
            switch (id)
            {
                // ---- Bo
                case "reel_in":
                {
                    Unit far = null; float bd = 2.2f;
                    foreach (var e in enemies)
                    {
                        if (!e.Targetable || e.pos.y > Db.FieldTop - 1.5f) continue;
                        float d = Vector2.Distance(e.pos, u.pos);
                        if (d > bd && d < 10f) { bd = d; far = e; }
                    }
                    if (far == null) { if (dist > 3f) return false; far = t; }
                    var v = far; float dmg = u.Atk * 2f;
                    Strike(u, () => Shoot(u, v, "harpoon", 26f, p =>
                    {
                        if (v.dead) return;
                        Vector2 side = new Vector2(v.pos.x >= u.pos.x ? 1f : -1f, 0.35f).normalized;
                        LightLine(u.Center, v.Center);
                        if (v.enemy.flying) v.groundT = 3f;
                        onVfx?.Invoke("crit_hit", v.Struck(p.pos), 1f); onSfx?.Invoke("hit_heavy");
                        Damage(u, v, dmg, DmgKind.Skill); OnHeroHit(u, v);
                        if (v.dead) return;
                        if (u.Has("barbed")) { AddDot(u, v, "bleed", u.Atk * 0.12f, 4f, 4); v.vulnT = 4f; v.vulnPct = Mathf.Max(v.vulnPct, 0.15f); }
                        if (!v.IsBoss && v.moveSpd > 0 && !IgnoreCC) { v.airFrom = v.pos; v.airTo = u.pos + side * 1.2f; v.airT = v.airMax = 0.35f; v.casting = null; v.strike = null; }
                        Stun(v, 1.5f);
                    }).scale = 1.3f);
                    return true;
                }
                case "tidal_wave":
                {
                    if (dist > 4f) return false;
                    Vector2 c = u.Center; float dmg = u.Atk * 1.6f;
                    onAreaVfx?.Invoke("tide_ring", c, 4.5f); onSfx?.Invoke("skill_cast");
                    // the ring rolls out from him and takes each enemy along when it gets there
                    foreach (var e in DamageRadius(enemies, c, 4.5f))
                        After(WaveTime * Mathf.Clamp01((Vector2.Distance(e.Center, c) - e.hit) / 4.5f), () => { if (e.dead) return; Damage(u, e, dmg, DmgKind.Skill); Knockback(e, (e.Center - c).normalized + new Vector2(0, 0.8f), 2.4f, 0.3f); Slow(e, 0.4f, 3f); });
                    return true;
                }
                case "kraken":
                {
                    if (dist > 7f) return false;
                    Vector2 at = BestMark(u, 7f, 2.6f).Center; float dmg = u.Atk * 0.6f; var arms = new List<Unit>(); int blows = 0;      // two and two strike
                    AddZone(new Zone { kind = ZoneKind.Vfx, vfx = "whirlpool", pos = at, radius = 2.6f, dur = 2.8f, tick = 99f, open = 0.3f, close = 0.3f });
                    Channel(u, "seaCall", KrakenTime); CastCircle(u, KrakenTime, 1.7f, "sea_circle"); onSfx?.Invoke("skill_cast");      // Bo keeps calling as long as they are up
                    for (int k = 0; k < 4; k++)
                    {   // they stand around the hole and lean in over whoever is caught
                        float a = k * Mathf.PI / 2f + 0.7f; Vector2 foot = at + new Vector2(Mathf.Cos(a) * 1.85f, Mathf.Sin(a) * 1.35f - 0.35f);
                        var arm = Summon(u, "S_TENTACLE", foot, KrakenTime); arm.facing = Mathf.Cos(a) > 0 ? -1f : 1f; arms.Add(arm);
                    }
                    AddZone(new Zone
                    {
                        kind = ZoneKind.Vfx, pos = at, dur = 2.52f, tick = 0.5f,
                        onTick = z => { for (int k = blows++ % 2; k < arms.Count; k += 2) if (!arms[k].dead && arms[k].life > 0.3f) arms[k].SwingHit(0.42f); foreach (var e in DamageRadius(enemies, at, 2.6f)) { Damage(u, e, dmg, DmgKind.Skill); Stun(e, 0.8f); } onSfx?.Invoke("hit_melee"); },
                    });
                    return true;
                }
                // ---- Morrow
                case "gravecall":
                {
                    if (CountOf(u, "S_SKEL") >= SkeletonMax(u)) return false;
                    int n = Db.SkeletonsPerCast;
                    for (int k = 0; k < n; k++) Raise(u, u.pos + new Vector2(1.8f * (n == 1 ? 0f : k / (n - 1f) - 0.5f), 1f));
                    onSfx?.Invoke("skill_cast");
                    return true;
                }
                case "corpse_blast":
                {
                    if (CountOf(u, "S_SKEL") == 0 || dist > 8f) return false;
                    bool any = false;
                    foreach (var h in heroes) if (h.summon && !h.dead && h.owner == u && h.hero.id == "S_SKEL" && InRadius(enemies, h.Center, 1.7f).Count > 0) any = true;
                    if (!any) return false;
                    Strike(u, () =>
                    {
                        foreach (var h in heroes.ToArray())
                            if (h.summon && !h.dead && h.owner == u && h.hero.id == "S_SKEL") { BoomAt(u, h.Center, 1.8f, u.Atk * 2.2f, 0f, "blast_bone"); Kill(h, null); }
                    });
                    return true;
                }
                case "bone_colossus":
                {
                    if (CountOf(u, "S_COLOSSUS") > 0) return false;
                    Summon(u, "S_COLOSSUS", u.pos + new Vector2(0, 1.5f));
                    onVfx?.Invoke("magic_circle", u.pos + new Vector2(0, 1.5f), 1.4f); onSfx?.Invoke("skill_cast");
                    return true;
                }
                // ---- Otto
                case "barricade":
                {
                    if (dist > 8f || CountOf(u, "S_WALL") > 1) return false;
                    Vector2 at = u.pos + dir * Mathf.Clamp(dist - 1.5f, 1.5f, 4f);
                    Summon(u, "S_WALL", at, 12f);
                    onVfx?.Invoke("ground_slam", at, 0.7f); onSfx?.Invoke("shield");
                    return true;
                }
                case "titan":
                {
                    Summon(u, "S_TITAN", u.pos + new Vector2(0, 1.4f), 14f);
                    onVfx?.Invoke("ground_slam", u.pos + new Vector2(0, 1.4f), 1f); onSfx?.Invoke("hit_heavy");
                    return true;
                }
                // ---- Mira
                case "sanctuary":
                {
                    Unit w = Wounded(0.75f);
                    if (w == null) return false;
                    Vector2 at = w.Center;
                    AddZone(new Zone { kind = ZoneKind.TelegraphCircle, pos = at, radius = 2.4f, dur = 4f, tick = 99f, color = Pal.Yellow });
                    AddZone(new Zone { kind = ZoneKind.Vfx, pos = at, dur = 4.02f, tick = 0.5f, onTick = z => { foreach (var h in SupportRadius(heroes, at, 2.4f)) { Heal(u, h, u.Atk * 0.4f); onVfx?.Invoke("heal", h.pos, 0.5f); } } });
                    onSfx?.Invoke("heal");
                    return true;
                }
                case "purify":
                {
                    bool need = false; int hurt = 0;
                    foreach (var h in heroes) if (!h.dead && !h.summon) { if (h.HasDebuff) need = true; if (h.hp < h.maxHp * 0.7f) hurt++; }
                    if (!need && hurt < 2) return false;
                    foreach (var h in heroes)
                    {
                        if (h.dead) continue;
                        h.stunT = h.freezeT = h.slowT = h.vulnT = 0; h.dots.Clear(); h.immuneT = 3f;
                        h.AddBuff("purify", 3f, dr: 0.2f);
                        if (!h.summon) onVfx?.Invoke("shield_up", h.pos, 0.7f);
                    }
                    onSfx?.Invoke("shield");
                    return true;
                }
                case "judgement":
                {
                    if (dist > 9f) return false;
                    Strike(u, () =>
                    {
                        float dmg = u.Atk * 1.7f;
                        foreach (var e in enemies.ToArray())
                        {
                            if (!e.Targetable || e.pos.y > Db.FieldTop - 1f) continue;
                            onVfx?.Invoke("summon_beam", e.pos, 0.7f);
                            After(BeamHit, () => Damage(u, e, dmg, DmgKind.Skill));
                        }
                        foreach (var h in heroes.ToArray()) if (!h.dead && h.maxHp < 900000f) { Heal(u, h, u.Atk * 0.8f); if (!h.summon) onVfx?.Invoke("heal", h.pos, 0.7f); }
                        onSfx?.Invoke("lightning");
                    });
                    return true;
                }
                // ---- Jinx
                case "dice_roll":
                {
                    if (dist > u.range + 1.5f) return false;
                    int r = 1 + rng.Next(6);
                    Strike(u, () => Shoot(u, t.dead ? Nearest(u, enemies) ?? t : t, "die", 9f, p => { BoomAt(u, p.pos, 1.7f, u.Atk * 0.6f * r, r == 6 ? 1.2f : 0f); }, 1.6f).scale = 1.3f);
                    onText?.Invoke(u, "ROLLS " + r + (r == 6 ? "!" : ""), r >= 5 ? Pal.Yellow : Color.white);
                    return true;
                }
                case "wild_card":
                {
                    Unit best = null;
                    foreach (var h in heroes) if (!h.dead && !h.summon && h != u && (best == null || h.level + (h.actives.Count > 0 ? 3 : 0) > best.level + (best.actives.Count > 0 ? 3 : 0))) best = h;
                    if (best == null) return false;
                    foreach (var a in best.actives) if (a.def.id == "wild_card") return false;      // two Jinxes do not feed each other
                    best.FillSkills(1f);
                    best.AddBuff("wild", 5f, aspd: 0.3f);
                    onVfx?.Invoke("buff_up", best.pos, 1f); onText?.Invoke(best, "WILD!", Pal.Pink); onSfx?.Invoke("skill_cast");
                    return true;
                }
                case "jackpot":
                {
                    if (dist > 8f) return false;
                    var n = new int[3];
                    for (int k = 0; k < 3; k++) n[rng.Next(3)]++;
                    int three = Array.IndexOf(n, 3);
                    float mul = three >= 0 ? 3f : 1f;
                    string[] w = { "SWORDS", "HEARTS", "STARS" };
                    onText?.Invoke(u, three >= 0 ? "JACKPOT! " + w[three] : "x" + n[0] + " SWORD  x" + n[1] + " HEART  x" + n[2] + " STAR", three >= 0 ? Pal.Yellow : Color.white);
                    onVfx?.Invoke("coin_burst", u.pos, 1.2f); onSfx?.Invoke("skill_cast");
                    Strike(u, () =>
                    {
                        foreach (var e in enemies.ToArray())
                        {
                            if (!e.Targetable || e.pos.y > Db.FieldTop - 1f) continue;
                            if (n[0] > 0) { Damage(u, e, u.Atk * 0.8f * n[0] * mul / (three == 0 ? 1.5f : 1f), DmgKind.Skill); onVfx?.Invoke("hit_slash", e.Center, 0.9f); }
                            if (n[2] > 0) Stun(e, 0.6f * n[2] * mul / (three == 2 ? 2f : 1f));
                        }
                        if (n[1] > 0) foreach (var h in heroes.ToArray()) if (!h.dead && h.maxHp < 900000f) { Heal(u, h, h.maxHp * 0.07f * n[1] * mul / (three == 1 ? 1.5f : 1f)); onVfx?.Invoke("heal", h.pos, 0.6f); }
                    });
                    return true;
                }
            }
            return false;
        }

        Unit Wounded(float below)
        {
            Unit w = null; float k = below;
            foreach (var h in heroes) if (!h.dead && !h.summon && h.hp / h.maxHp < k) { k = h.hp / h.maxHp; w = h; }
            return w;
        }

        // =====================================================================================
        // elites and bosses of camps 4-7
        // =====================================================================================
        const float WailRadius = 3f;
        /// Cinderjaw's fire: how long it burns, and the time between two hits (at 0, 0.3, 0.6, 0.9 and 1.2 s: five of them).
        const float BreathTime = 1.4f, BreathTick = 0.3f, BreathFade = 0.25f, BreathReach = 5.2f;
        /// The middle of his open jaws while he breathes (`fire` in ArtSource/toon/bosses.py): fire, damage and warning start here.
        static Vector2 Mouth(Unit u) => u.pos + new Vector2(0f, 0.86f * u.scale);

        bool CastEnemyLater(Unit u, Unit t, float dist, Vector2 dir)
        {
            float edge = Edge(u, t);
            switch (u.enemy.skill)
            {
                case "boss_breath":
                    if (Vector2.Distance(Mouth(u), t.Center) - t.hit > 4.6f) return false;
                    dir = u.aimDir = Aim(Mouth(u), t.Center, Vector2.down);
                    BeginCast(u, "breath", 1f, Mouth(u));
                    AddZone(new Zone { kind = ZoneKind.TelegraphCone, pos = Mouth(u), follow = u, angle = Mathf.Atan2(dir.y, dir.x) * Mathf.Rad2Deg, length = 5.4f, arcDeg = 60f, dur = 1f, tick = 99f, color = TeleColor });
                    return true;
                case "wail":
                    if (edge > WailRadius - 0.4f) return false;
                    BeginCast(u, "wail", 0.8f, u.Center);
                    AddZone(new Zone { kind = ZoneKind.TelegraphCircle, pos = u.Center, radius = WailRadius, dur = 0.8f, tick = 99f, color = TeleColor });
                    return true;
                case "barrage":
                {
                    if (dist > 9f) return false;
                    BeginCast(u, "none", 0.5f, u.pos);
                    float dmg = u.Atk * 1.15f;
                    for (int k = 0; k < 3; k++) { var h = RandomOf(heroes); if (h != null) Bombard(u, h.Center + new Vector2(Rand(-0.4f, 0.4f), Rand(-0.3f, 0.3f)), 1.4f, 1f + 0.25f * k, o => dmg, 0f, "bomb"); }
                    return true;
                }
                case "shaman":
                    if (AliveEnemies < 2 && u.hp > u.maxHp * 0.8f) return false;
                    BeginCast(u, "shaman", 0.7f, u.pos);
                    onVfx?.Invoke("magic_circle", u.pos, 1.3f);
                    return true;
                case "boss_howl":
                    if (u.pos.y > Db.FieldTop - 2f) return false;
                    BeginCast(u, "howl", 0.8f, u.pos);
                    onText?.Invoke(u, "HOWL!", Pal.Red);
                    return true;
                case "boss_raid":
                    if (dist > 9f) return false;
                    BeginCast(u, "raid", 0.6f, u.pos);
                    return true;
                case "boss_quake":
                {
                    if (dist > 6f) return false;
                    BeginCast(u, "quake", 1f, u.pos);
                    float dmg = u.Atk * 1.6f;
                    AddZone(new Zone { kind = ZoneKind.TelegraphCircle, pos = u.Center, radius = 3f, dur = 1f, tick = 99f, color = TeleColor });
                    for (int k = 0; k < 2; k++) { var h = RandomOf(heroes); if (h != null) Bombard(u, h.Center, 1.5f, 1.3f + 0.3f * k, o => dmg, 0.8f); }
                    return true;
                }
            }
            return false;
        }

        bool ResolveEnemyLater(Unit u, string id)
        {
            switch (id)
            {
                case "none": return true;
                case "breath":
                {
                    const float perUnit = 0.05f;      // the fire rolls out and burns whoever it reaches
                    Vector2 dir = u.aimDir;
                    float dmg = u.Atk * 3.5f / 5f, burn = u.Atk * 0.25f;      // five hits, 350% in all
                    void Scorch(Vector2 a)
                    {
                        foreach (var h in InCone(heroes, a, dir, BreathReach, 60f))
                            After(perUnit * Mathf.Max(0f, Vector2.Distance(h.Center, a) - h.hit - 1f), () => { if (h.dead) return; Damage(u, h, dmg, DmgKind.Skill); AddDot(u, h, "burn", burn, 4f, 1); });
                    }
                    onSfx?.Invoke("explosion");
                    u.breathT = BreathTime - 0.2f; u.recoverT = BreathTime + BreathFade;      // he stands still while he breathes
                    AddZone(new Zone
                    {
                        kind = ZoneKind.Aimed, vfx = "breath_fire", pos = Mouth(u), radius = BreathReach, follow = u, angle = Mathf.Atan2(dir.y, dir.x) * Mathf.Rad2Deg, dur = BreathTime + BreathFade, tick = BreathTick,
                        onTick = z => { if (z.t < BreathTime) Scorch(z.pos); },
                    });
                    Scorch(Mouth(u));
                    return true;
                }
                case "wail":
                {
                    onAreaVfx?.Invoke(u.enemy.id, u.Center, WailRadius); onSfx?.Invoke("lightning");
                    float dmg = u.Atk * 0.9f;
                    // the ring reaches the edge in a third of a second
                    foreach (var h in DamageRadius(heroes, u.Center, WailRadius))
                        After(0.3f * Mathf.Clamp01((Vector2.Distance(h.Center, u.Center) - h.hit) / WailRadius), () => { Damage(u, h, dmg, DmgKind.Skill); Slow(h, 0.4f, 3f, true); });
                    return true;
                }
                case "shaman":
                    onSfx?.Invoke("shield");
                    foreach (var e in SupportRadius(enemies, u.Center, 6f)) { Heal(null, e, e.maxHp * (e.IsBig ? 0.04f : 0.25f)); if (!e.IsBig) Shield(null, e, e.maxHp * 0.25f, 5f); onVfx?.Invoke(u.enemy.id, e.pos, 0.8f); }
                    return true;
                case "howl":
                {
                    onSfx?.Invoke("skill_cast"); onVfx?.Invoke(u.enemy.id, u.pos, 1f);
                    foreach (var e in enemies) if (!e.dead) e.AddBuff("howl", 5f, atk: 0.15f, aspd: 0.3f, move: 0.3f);
                    int wolves = 0; foreach (var e in enemies) if (!e.dead && e.enemy.id == "mon_howl_wolf") wolves++;
                    if (wolves < 3) for (int k = -1; k <= 1; k += 2) Reinforce("mon_howl_wolf", new Vector2(4.6f * k, Mathf.Min(Db.FieldTop, u.pos.y + 2f)));
                    return true;
                }
                case "raid":
                {
                    float dmg = u.Atk * 1.1f;
                    for (int k = 0; k < 5; k++)
                    {
                        var h = RandomOf(heroes);
                        if (h != null) Shoot(u, h, "knife", 13f + k, p => { if (p.target != null && !p.target.dead) { Damage(u, p.target, dmg, DmgKind.Skill); onVfx?.Invoke(u.enemy.hitFx, p.target.Struck(p.pos), 1f); onSfx?.Invoke("hit_arrow"); } }).scale = 1.3f;
                    }
                    u.stealthT = 1.2f; onVfx?.Invoke(u.enemy.id, u.pos, 1f);
                    int rats = 0; foreach (var e in enemies) if (!e.dead && e.enemy.id == "mon_band_looter") rats++;
                    if (rats < 2) for (int k = -1; k <= 1; k += 2) Reinforce("mon_band_looter", new Vector2(3.4f * k, Db.FieldTop - 0.5f));
                    return true;
                }
                case "quake":
                    onVfx?.Invoke(u.enemy.id, u.Center, 1f); onSfx?.Invoke("hit_heavy");
                    foreach (var h in DamageRadius(heroes, u.Center, 3f)) { Damage(u, h, u.Atk * 1.9f, DmgKind.Skill); Knockback(h, h.pos - u.pos, 1.4f, 0.25f); }
                    return true;
            }
            return false;
        }
    }
}
