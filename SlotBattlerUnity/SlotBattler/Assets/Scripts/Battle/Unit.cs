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

    public class ShieldLayer { public float amount, time; }   // time < 0 = until broken
    public class Dot { public Unit src; public float dps, time, tick, tickT; public string tag; }

    /// A combatant in the battle simulation (hero or enemy). Plain data, no Unity objects except the optional view.
    public class Unit
    {
        public int uid;
        public bool isHero;
        public HeroDef hero; public EnemyDef enemy; public HeroPiece piece;
        public int tier = 1, star;
        public string spriteId; public float scale = 1f;
        public Role role; public bool melee;

        // base stats (level / star / tier / camp / wave scaling applied)
        public float baseAtk, baseHp, baseAmr, aspdRate, range, moveSpd, radius, skillCdBase;
        public float ccRes = 1f;
        // wave-static percentage modifiers
        public float atkPct, hpPct, aspdPct, movePct, dr, cdr, cdMult = 1f, basicDmgPct, skillDmgPct, healPowerPct, dmgPct;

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
        public float spawnT;
        public bool dead; public float deadT;
        public bool damagedThisWave;
        public int kills, basicCount, skillCount;

        // skill runtime
        public float skillActive;          // remaining time of a channelled skill (CD paused meanwhile)
        public float tickT; public Vector2 aimDir;
        public float castT; public string casting; public int castStage; public Vector2 castPos; public Unit castTarget;
        public int stacks;                 // hero specific counter (Spark Sage, Gulp Ooze...)
        public float regenT;

        // enemy only
        public float wallDamage; public bool sieger; public float rushT;

        // presentation hooks (set by the view, ignored in headless mode)
        public UnitView view;
        public float animAttackT, hitFlash, facing = 1f;

        public bool Alive => !dead;
        public bool Targetable => !dead && spawnT <= 0 && stealthT <= 0 && pos.y < Db.FieldTop + 0.2f;
        public bool HardCc => stunT > 0 || airT > 0;
        public bool HasDebuff => stunT > 0 || airT > 0 || slowT > 0 || vulnT > 0 || dots.Count > 0;
        public bool IsBig => !isHero && enemy.type != EnemyType.Normal;

        float BuffSum(Func<Buff, float> f) { float s = 0; for (int i = 0; i < buffs.Count; i++) s += f(buffs[i]); return s; }
        public float Atk => baseAtk * Mathf.Max(0.05f, 1f + atkPct + BuffSum(b => b.atk));
        public float Amr => baseAmr;
        public float AspdMult => Mathf.Max(0.01f, 1f + aspdPct + BuffSum(b => b.aspd)) * (slowT > 0 ? 1f - slowAspdPct : 1f);
        public float AttackInterval => aspdRate <= 0 ? 999f : 1f / (aspdRate * 0.01f * AspdMult);
        public float MoveSpeed => moveSpd * Mathf.Min(2f, 1f + movePct + BuffSum(b => b.move)) * (slowT > 0 ? 1f - slowMovePct : 1f);
        public float SkillCd => skillCdBase * (1f - Mathf.Min(Db.CdrCap, cdr)) * cdMult;
        public float SkillFill => skillCdBase <= 0 ? 0 : Mathf.Clamp01(skillTimer / SkillCd);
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

        public void FillSkill(float pct) { if (skillCdBase > 0) skillTimer = Mathf.Min(SkillCd, skillTimer + SkillCd * pct); }
    }

    public class Projectile
    {
        public Vector2 pos, from, to;
        public Unit src, target;
        public float speed = 12f, t, arc;       // arc > 0: lobbed (bomb), t = 0..1 progress
        public bool homing = true, vanishIfTargetDead = true;
        public string sprite = "arrow";
        public float scale = 1f;
        public Action<Projectile> onHit;
        public bool done;
        public float rot;
    }

    public enum ZoneKind { Vfx, Beam, TelegraphCircle, TelegraphCone }

    /// A lasting area effect (also used for telegraphs and beams so the view can draw them).
    public class Zone
    {
        public ZoneKind kind;
        public string vfx;
        public Vector2 pos; public float radius = 1f, angle, width = 0.5f, length = 8f, arcDeg = 60f;
        public float t, dur = 1f, tick = 0.5f, tickT;
        public Unit follow;
        public Action<Zone> onTick, onEnd;
        public bool done;
        public Color color = Color.white;
    }

    public class SpawnEvent { public float time; public EnemyDef def; public Vector2 pos; }
}
