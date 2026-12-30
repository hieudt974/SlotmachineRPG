using System;
using System.Collections.Generic;
using UnityEngine;

namespace SB
{
    public enum UState { Idle, Move, Attack, Skill, Dead }
    public enum DmgKind { Basic, Skill, Dot, True }

    public class Buff
    {
        public string tag;
        public float atk, aspd, move, dr, dmg, skillDmg;   // additive percentages
        public float time;                                    // seconds left, < 0 = until the wave ends
    }

    /// An active skill of a hero with its own cooldown.
    public class SkillInst { public SkillDef def; public float timer; }

    public class ShieldLayer { public float amount, time; }   // time < 0 = until broken
    public class Dot { public Unit src; public float dps, time, tick, tickT; public string tag; public int stacks = 1; }

    /// A combatant in the battle simulation (hero or enemy). Plain data, no Unity objects except the optional view.
    public class Unit
    {
        public int uid;
        public bool isHero;
        public HeroDef hero; public EnemyDef enemy; public HeroPiece piece;
        public int level = 1, form = 1;
        public string spriteId; public float scale = 1f;
        public Role role; public bool melee;

        // base stats (level / star / tier / camp / wave scaling applied)
        public float baseAtk, baseHp, baseAmr, aspdRate, range, moveSpd, radius, skillCdBase;
        public float ccRes = 1f;
        // wave-static percentage modifiers
        public float atkPct, hpPct, aspdPct, movePct, dr, cdr, cdMult = 1f, basicDmgPct, skillDmgPct, healPowerPct, dmgPct;

        // skills chosen at the evolutions
        public readonly List<SkillInst> actives = new List<SkillInst>();
        public readonly HashSet<string> perks = new HashSet<string>();
        public bool Has(string perk) => perks.Contains(perk);
        public float critChance, critMult = 2.5f, lifesteal;
        public bool undyingUsed;

        /// Half the room the drawn body takes on the field. Only spaces the units out; hits and ranges use radius.
        public float body = Db.BodyHero;
        /// Melee: the place it fights from, measured from the target it belongs to (see BattleSim.FindPlace).
        public Vector2 place; public Unit placeOf; public float placeT, round;
        /// The target it stands in front of and fights. While it does it holds its ground: a small shove does not make it walk again.
        public Unit foe;
        /// The target a hero has set out for (see Db.EngageY).
        public Unit goesFor;
        /// The hero ran off at monsters that were still marching in. Until one is in reach it does not stop, not even with everything on cooldown.
        public bool charging;
        /// A monster that has come down from the edge of the field once.
        public bool entered;
        /// All places around its target are taken: it stands behind the others.
        public bool waits;
        /// How fast the crowd shoves it aside, summed up over one step (see BattleSim.MakeRoom).
        public Vector2 shove;

        /// The circle that is hit by areas and shots: on the middle of the drawn body, about as big as the body (Config/hitboxes.csv, measured from the
        /// art by ArtSource/toon/build_units.py). `pos` stays the feet: walking, standing room and reach of a plain attack count from there.
        public float hitY = 0.8f, hit = 0.7f;
        public Vector2 Center => new Vector2(pos.x, pos.y + hitY);
        public void SetHitbox() { if (Db.HitBoxes.TryGetValue(spriteId, out var h)) { hitY = h.x * scale; hit = h.y * scale; } }
        /// Where the spells of a staff come from while the clip "cast" runs: the orb at its end (hitboxes.csv, staff_x and staff_y). Without a staff right in front of the body.
        public Vector2 Staff => Db.Staffs.TryGetValue(spriteId, out var s) ? pos + new Vector2(s.x * facing, s.y) * scale : Center + new Vector2(facing * 0.5f, 0.4f);
        /// Where a blow or shot from there meets the body: the middle of a small unit, the near side of a big one.
        public Vector2 Struck(Vector2 from) { Vector2 d = from - Center; return Center + d.normalized * Mathf.Min(d.magnitude, Mathf.Max(0f, hit - 0.7f)); }

        // live state
        public float hp, maxHp;
        public readonly List<ShieldLayer> shields = new List<ShieldLayer>();
        public readonly List<Buff> buffs = new List<Buff>();
        public readonly List<Dot> dots = new List<Dot>();
        public Vector2 pos;
        public Unit target;
        public UState state = UState.Idle;
        public float atkTimer, skillTimer, retargetT, idleT;
        public float stunT, airT, slowT, slowMovePct, slowAspdPct, stealthT, vulnT, vulnPct;
        public Vector2 kbVel; public float kbT;
        public float airMax; public Vector2 airFrom, airTo;   // leap (Meteor Axe)
        public float spawnT;
        public bool dead; public float deadT;
        public bool rammed;                // it is gone because it ran into the wall, nobody killed it
        public bool damagedThisWave;
        public int kills, basicCount, skillCount;

        // skill runtime
        public float skillActive;          // remaining time of a channelled skill (CD paused meanwhile)
        public float tickT; public Vector2 aimDir;
        public float castT, castMax; public string casting; public int castStage; public Vector2 castPos; public Unit castTarget;

        public bool away;                  // gone from the field for a moment (Shadowstep): not drawn, cannot be hit or aimed at, does nothing
        public float holdT;                // the pose of a blow that has landed stays this much longer (Earthsplitter)
        public float channelT;             // the hero is busy with a skill that takes a while (Meteor Storm): no other action until it is over
        public string channel;             // the clip that loops meanwhile, also during a cast and a beam
        public float freezeT;              // stunned by ice: the body stops in the middle of its move
        public bool Frozen => freezeT > 0 && stunT > 0;
        public bool stunMark;              // the running stun shows its stars (a knockback or a blow that says it all does not)
        public bool dummy;                 // review stage: stands still and takes hits
        public float lane, dashT;          // running down a lane: its length, and the time the drill stays levelled along it
        public float recoverT;             // a boss stays where it is while its skill plays out
        public float releaseT = -1f;       // time since a skill went off, < 0 = none is playing (the view shows the rest of the clip)

        public float breathT;              // breathing fire: the release clip holds the open jaws this much longer

        // summons (turrets, skeletons, ...)
        public bool summon; public Unit owner; public float life = -1f;      // seconds left, < 0 = until it falls
        public float taunt = 1f;           // enemies see it this much closer than it is
        // hero traits
        public int crowd; public float traitT;
        public float immuneT;              // Purify: no stuns, slows or poison
        public float groundT;              // a flying enemy that was pulled down
        public Unit cursedBy; public float curseT;

        // enemy only
        public bool sieger; public float rushT;

        // presentation hooks (set by the view, ignored in headless mode)
        public UnitView view;
        public float hitFlash, facing = 1f;

        // The attack animation runs on the clock of the sim, so a blow lands on the frame that shows it.
        /// Every attack sheet has 6 frames and makes contact (or lets go of the arrow) on the third.
        public const float StrikeAt = 2f / 6f;
        public float animAttackT, animDur = 0.3f;      // time left and length of the swing
        public Action strike;                          // what the running swing does on its contact frame (see BattleSim.Strike)
        /// A skill with poses of its own (ArtSource/stylea/skills.py). `until`: when each pose ends, in seconds; the blow lands when pose number `hit` starts.
        public class Pose
        {
            public readonly string clip; public readonly float[] until; public readonly float dur; public readonly int hit;      // clip: its frames (UnitArt.own), played over again when there are more poses
            public Pose(string clip, float dur, int hit, params float[] until) { this.clip = clip; this.dur = dur; this.hit = hit; this.until = until; }
            public float Hit => until[hit - 1];
        }
        public static readonly Pose Bash = new Pose("shieldBash", 0.6f, 3, 0.09f, 0.22f, 0.32f, 0.41f, 0.51f, 0.6f);      // duck, coil, fly, slam, press, stand up (rig.bash)
        public static readonly Pose PowerShot = new Pose("powerShot", 0.72f, 2, 0.15f, 0.5f, 0.6f);         // draw, charge, release, then the end of the normal shot
        const float Turn = 0.22f / 6f;
        /// Whirlwind: three turns of six pictures (rig.whirl). The blows land in the middle of each turn (BattleSkills).
        public static readonly Pose Whirl = new Pose("whirl", Turn * 18, 1, Turns(18, Turn));
        static float[] Turns(int n, float each) { var t = new float[n]; for (int i = 0; i < n; i++) t[i] = each * (i + 1); return t; }
        /// Sunfall: gather, raise the sword and hold it up (the light is called when it is up), bring it down as the light lands, stand up (rig.sun_call).
        public static readonly Pose SunCall = new Pose("sunCall", 0.86f, 2, 0.13f, 0.24f, 0.4f, 0.56f, 0.76f, 0.86f);
        /// Arrow Rain: three volleys into the sky, three pictures each: nock, draw, let go (rig.sky_shot).
        public const int SkyVolleys = 3; public const float SkyShotEach = 0.22f;
        public static readonly Pose SkyShot = new Pose("skyShot", SkyShotEach * SkyVolleys, 2, Turns(3 * SkyVolleys, SkyShotEach / 3f));
        public Pose pose;
        float strikeAt = StrikeAt;
        public void Swing(float dur, Pose p = null)
        {
            pose = p; if (p != null) dur = p.dur;
            strikeAt = p != null ? p.Hit / p.dur : StrikeAt;
            animAttackT = animDur = dur; releaseT = -1f; holdT = 0f;
        }
        public float SwingT => animDur - animAttackT;
        /// Which pose shows now, -1 for none. The poses of the hit never start before the blow has landed.
        public int PoseFrame
        {
            get
            {
                if (pose == null || animAttackT <= 0) return -1;
                bool winding = WindingUp; int from = winding ? 0 : pose.hit, to = winding ? pose.hit : pose.until.Length;
                for (int i = from; i < to; i++) if (SwingT < pose.until[i]) return i;
                return winding ? pose.hit - 1 : -1;
            }
        }
        public bool Bashing => pose == Bash && animAttackT > 0;
        public int BashFrame => Bashing ? PoseFrame : -1;
        /// Straight to the contact frame: the wind-up was already shown (a cast, a leap).
        public void SwingHit(float dur) { pose = null; strikeAt = StrikeAt; animDur = dur; animAttackT = dur * (1f - StrikeAt); }
        public float SwingK => 1f - Mathf.Clamp01(animAttackT / animDur);
        public bool WindingUp => animAttackT > animDur * (1f - strikeAt) + 0.0001f;
        /// Turrets fire on their first frame.
        public bool NoWindUp => summon && moveSpd <= 0;

        public bool Alive => !dead;
        public bool Targetable => !dead && !away && spawnT <= 0 && stealthT <= 0 && pos.y < Db.FieldTop + 0.2f;
        public bool HardCc => stunT > 0 || airT > 0;
        public bool HasDebuff => stunT > 0 || airT > 0 || slowT > 0 || vulnT > 0 || dots.Count > 0;
        public bool IsBoss => !isHero && enemy.IsBoss;
        public bool IsBig => !isHero && enemy.IsBig;
        /// An elite or a boss on its way from the top of the map down to its line: it does not fight yet.
        public bool Marching => IsBig && !entered && pos.y > Db.SpawnY(enemy);
        public bool IsObject => !isHero && enemy.type == EnemyType.Object;

        float BuffSum(Func<Buff, float> f) { float s = 0; for (int i = 0; i < buffs.Count; i++) s += f(buffs[i]); return s; }
        public float Atk => baseAtk * Mathf.Max(0.05f, 1f + atkPct + BuffSum(b => b.atk) + 0.08f * Mathf.Min(5, crowd) + (Has("jarl_rage") ? 1f - Mathf.Clamp01(hp / Mathf.Max(1f, maxHp)) : 0f));
        public float Amr => baseAmr;
        public float AspdMult => Mathf.Max(0.01f, 1f + aspdPct + BuffSum(b => b.aspd)) * (slowT > 0 ? 1f - slowAspdPct : 1f);
        public float AttackInterval => aspdRate <= 0 ? 999f : 1f / (aspdRate * 0.01f * AspdMult);
        public float MoveSpeed => moveSpd * Mathf.Min(2f, 1f + movePct + BuffSum(b => b.move)) * (slowT > 0 ? 1f - slowMovePct : 1f);
        public float SkillCd => skillCdBase * (1f - Mathf.Min(Db.CdrCap, cdr)) * cdMult;
        public float CdOf(SkillInst s) => s.def.cd * (1f - Mathf.Min(Db.CdrCap, cdr)) * cdMult;
        public bool HasSkill => isHero ? actives.Count > 0 : skillCdBase > 0;
        /// The basic attack or a skill is off cooldown. Until then a unit holds its ground (see BattleSim.TickUnit).
        public bool CanAct
        {
            get
            {
                if (atkTimer <= 0 || !isHero && skillCdBase > 0 && skillTimer >= SkillCd) return true;
                for (int i = 0; i < actives.Count; i++) if (actives[i].timer >= CdOf(actives[i])) return true;
                return false;
            }
        }
        /// Charge of the skill that is closest to ready.
        public float SkillFill
        {
            get
            {
                if (!isHero) return skillCdBase <= 0 ? 0 : Mathf.Clamp01(skillTimer / SkillCd);
                float f = 0;
                foreach (var s in actives) f = Mathf.Max(f, Mathf.Clamp01(s.timer / CdOf(s)));
                return f;
            }
        }
        public float DmgTakenMult => (1f - Mathf.Clamp(dr + BuffSum(b => b.dr), -1f, 0.9f)) * (vulnT > 0 ? 1f + vulnPct : 1f);
        public float DmgDealtMult(DmgKind k)
        {
            float m = 1f + dmgPct + BuffSum(b => b.dmg);
            if (k == DmgKind.Basic) m *= 1f + basicDmgPct;
            else if (k == DmgKind.Skill) m *= 1f + skillDmgPct + BuffSum(b => b.skillDmg);
            return m;
        }
        public float ShieldTotal { get { float s = 0; for (int i = 0; i < shields.Count; i++) s += shields[i].amount; return s; } }

        public void RecalcMaxHp()
        {
            float old = maxHp;
            maxHp = baseHp * Mathf.Max(0.05f, 1f + hpPct);
            if (old > 0 && maxHp > old) hp += maxHp - old;      // max HP gained in battle raises current HP by the same amount
            hp = Mathf.Min(hp, maxHp);
        }

        public Buff AddBuff(string tag, float time, float atk = 0, float aspd = 0, float move = 0, float dr = 0, float dmg = 0, float skillDmg = 0, bool stack = false)
        {
            if (!stack)
                for (int i = 0; i < buffs.Count; i++)
                    if (buffs[i].tag == tag) { buffs[i].time = time; return buffs[i]; }   // refresh, no stacking
            var b = new Buff { tag = tag, time = time, atk = atk, aspd = aspd, move = move, dr = dr, dmg = dmg, skillDmg = skillDmg };
            buffs.Add(b);
            return b;
        }
        public Buff GetBuff(string tag) { for (int i = 0; i < buffs.Count; i++) if (buffs[i].tag == tag) return buffs[i]; return null; }
        public void RemoveBuff(string tag) { buffs.RemoveAll(b => b.tag == tag); }

        public void FillSkills(float pct) { foreach (var s in actives) s.timer = Mathf.Min(CdOf(s), s.timer + CdOf(s) * pct); }
    }

    public class Projectile
    {
        public Vector2 pos, from, to;
        public Unit src, target;
        public float radius = 0.2f;             // it hits when this circle meets the one of its target (Unit.hit)
        public float speed = 12f, t, arc;       // arc > 0: lobbed (bomb), t = 0..1 progress
        public float bow;                       // flies a curve that swings out this far to the left of its line (volleys)
        public bool homing = true, vanishIfTargetDead = true;
        public string sprite = "arrow";
        public float scale = 1f;
        public Action<Projectile> onHit, onMove;
        public bool done, landed;      // landed: the view has drawn it at its goal
        public float rot;
    }

    public enum ZoneKind { Vfx, Aimed, Beam, Spark, TelegraphCircle, TelegraphCone }

    /// A lasting area effect (also used for telegraphs and beams so the view can draw them).
    public class Zone
    {
        public ZoneKind kind;
        public string vfx;
        public Vector2 pos; public float radius = 1f, angle, width = 0.5f, length = 8f, arcDeg = 60f;
        public float t, dur = 1f, tick = 0.5f, tickT;
        public float open, close;                     // seconds it takes to appear and to go
        public Unit follow; public Vector2 lift;      // lift: where it lies seen from the feet of the unit it follows
        public Action<Zone> onTick, onEnd;
        public bool done;
        public Color color = Color.white;
    }

    public class SpawnEvent
    {
        public float time; public EnemyDef def; public Vector2 pos;
        public int row; public float slotX; public bool ambush;      // its place in the group before the random shift, for the balance dashboard
    }
}
