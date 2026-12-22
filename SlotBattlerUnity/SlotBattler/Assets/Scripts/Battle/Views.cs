using System.Collections.Generic;
using UnityEngine;

namespace SB
{
    /// Sorting orders of the world layer.
    public static class Z
    {
        public const int Bg = -100, Wall = -50, Slots = -40, Ground = -20, Shadow = -10, Bars = 6000, Proj = 7000, Fx = 8000;
        public static int Unit(float y) => 3000 - Mathf.RoundToInt(y * 40f);
    }

    /// One-shot or looping sprite-sheet effect in the world.
    public class FxAnim : MonoBehaviour
    {
        public VfxDef def; public SpriteRenderer sr; public float t; public bool loop; public float life = -1f;
        public Transform follow; public Vector3 offset;
        void Update()
        {
            t += Time.deltaTime;
            if (follow) transform.position = follow.position + offset;
            int f = Mathf.FloorToInt(t * def.fps);
            if (f >= def.frames.Length)
            {
                if (loop) f %= def.frames.Length;
                else { Destroy(gameObject); return; }
            }
            sr.sprite = def.frames[f];
            if (life > 0 && t >= life) Destroy(gameObject);
        }
    }

    public static class Fx
    {
        static readonly Dictionary<string, float> baseScale = new Dictionary<string, float>
        {
            { "hit_spark", 0.55f }, { "hit_slash", 0.6f }, { "crit_hit", 0.7f }, { "axe_whirl", 0.6f }, { "explosion_small", 0.6f }, { "explosion_big", 0.6f },
            { "smoke_poof", 0.9f }, { "merge_burst", 0.75f }, { "summon_beam", 0.6f }, { "heal", 0.7f }, { "heal_ring", 0.8f }, { "shield_up", 0.7f },
            { "sun_zone", 1f }, { "lightning_strike", 0.7f }, { "ice_burst", 0.65f }, { "ice_lance", 0.6f }, { "magic_circle", 1.2f }, { "water_wave", 0.65f },
            { "ground_slam", 0.8f }, { "stun_stars", 0.7f }, { "buff_up", 0.8f }, { "coin_burst", 0.7f }, { "confetti", 1.2f }, { "star_fall", 0.8f },
            { "boulder", 1.2f }, { "devour_chomp", 0.7f }, { "dash_trail", 0.7f }, { "level_up", 0.8f }, { "beam_arcane", 1f },
        };
        public static float BaseScale(string key) => baseScale.TryGetValue(key, out var s) ? s : 0.7f;

        public static FxAnim Play(string key, Vector2 pos, float scale = 1f, bool loop = false, float life = -1f, int order = Z.Fx)
        {
            if (string.IsNullOrEmpty(key) || !Game.I) return null;
            var def = Art.Vfx(key);
            if (def == null) return null;
            var go = new GameObject("fx_" + key);
            go.transform.SetParent(Game.I.world, false);
            go.transform.position = new Vector3(pos.x, pos.y, 0);
            go.transform.localScale = Vector3.one * (BaseScale(key) * scale);
            var sr = go.AddComponent<SpriteRenderer>();
            sr.Set(def.frames[0]); sr.sortingOrder = order;
            var a = go.AddComponent<FxAnim>();
            a.def = def; a.sr = sr; a.loop = loop || (def.loop && life > 0); a.life = life;
            return a;
        }

        /// Floating number / word in the world (drawn on the canvas so the pixel font stays crisp).
        public static void Text(Vector2 world, string text, Color color, int scale = 3, float rise = 90f)
        {
            if (!Game.I) return;
            var l = UI.Label(Game.I.worldLayer, text, scale, color, TextAnchor.MiddleCenter, true, true);
            l.wrap = false;
            var rt = l.RT();
            rt.sizeDelta = new Vector2(400, 60);
            Vector2 start = Game.I.WorldToCanvas(world) + new Vector2(Random.Range(-18f, 18f), 0);
            rt.anchoredPosition = start;
            Tw.To(l, 0.7f, k =>
            {
                rt.anchoredPosition = start + new Vector2(0, rise * Tw.OutCubic(k));
                var c = color; c.a = k < 0.6f ? 1f : 1f - (k - 0.6f) / 0.4f; l.color = c;
                float s = k < 0.15f ? Mathf.Lerp(1.5f, 1f, k / 0.15f) : 1f;
                rt.localScale = new Vector3(s, s, 1);
            }, null, () => Object.Destroy(l.gameObject), false);
        }
    }

    /// Visual of a hero piece (persistent through the run) or of an enemy (one battle).
    public class UnitView
    {
        public GameObject go;
        public Transform tr;
        public SpriteRenderer body, shadow;
        SpriteRenderer barBg, barHp, barShield, barSkill;
        SpriteRenderer plate; readonly SpriteRenderer[] digits = new SpriteRenderer[2];   // level badge under the feet
        SpriteRenderer xpBg, xpFill;
        UnitArt art;
        readonly HeroDef hero;
        public Unit unit;
        public bool isHero;
        public float height = 1.7f, baseScale = 1f;
        float headTop = 1.7f;        // world height of the top of the idle sprite 
        /// Enemy bars stay hidden until the enemy takes its first hit.
        public bool revealed;

        float animT, deathT, bobT;
        float atkStart, atkDur = 0.3f, lastAtk;   // attack animation: started at animT, lasts atkDur
        MaterialPropertyBlock mpb;
        static readonly int FlashId = Shader.PropertyToID("_Flash");
        public bool faceLeft;
        public float pulse;          // merge hint pulse (0 = off)
        public bool dragging;
        FxAnim stunFx;
        int level = 1, form = 1;
        int xp;
        const float XpW = 0.7f;
        public int Xp => xp;

        public UnitView(HeroDef hero, int xp) : this(hero.Sprite(Db.Form(Db.LevelOf(xp))), true)
        {
            int level = Db.LevelOf(xp);
            xpBg = Bar("xpBg", Pal.Ink, XpW + 0.1f, 0.18f, Z.Bars + 4); xpFill = Bar("xp", Pal.Cyan, XpW, 0.08f, Z.Bars + 5);
            xpBg.transform.localPosition = xpFill.transform.localPosition = new Vector3(0, BadgeY - 0.36f, 0);
            this.hero = hero;
            plate = Child("plate", Art.World("Props/lv_1"), Z.Bars + 4);
            for (int i = 0; i < 2; i++) digits[i] = Child("digit", Art.World("Props/num_0"), Z.Bars + 5);
            form = Db.Form(level);
            SetXp(xp);
        }

        public UnitView(string spriteId, bool isHero, float scale = 1f)
        {
            this.isHero = isHero;
            go = new GameObject("unit_" + spriteId);
            tr = go.transform;
            tr.SetParent(Game.I.world, false);
            art = Art.Unit(spriteId);
            baseScale = scale * art.scale;
            headTop = art.topWorld * baseScale;
            height = headTop + 0.1f;

            shadow = Child("shadow", Art.World("Props/shadow"), Z.Shadow);
            shadow.transform.localScale = Vector3.one * (art.big ? 2f : 1.1f) * scale;
            shadow.color = new Color(1, 1, 1, ShadowA);
            body = Child("body", art.idle[0], 0);
            body.transform.localScale = Vector3.one * baseScale;
            mpb = new MaterialPropertyBlock();

            float w = art.big ? 1.9f : 1.1f;
            barBg = Bar("barBg", Pal.Ink, w + 0.12f, 0.24f, Z.Bars);
            barHp = Bar("barHp", isHero ? Pal.Green : Pal.Red, w, 0.12f, Z.Bars + 1);
            barShield = Bar("barShield", Pal.Light, w, 0.12f, Z.Bars + 2);
            barSkill = Bar("barSkill", Pal.Yellow, w, 0.06f, Z.Bars + 1);
            barW = w;
            SetBarsVisible(false);
            LayoutBars();
        }

        float barW;

        SpriteRenderer Child(string name, Sprite s, int order)
        {
            var g = new GameObject(name);
            g.transform.SetParent(tr, false);
            var sr = g.AddComponent<SpriteRenderer>();
            sr.Set(s); sr.sortingOrder = order;
            return sr;
        }

        SpriteRenderer Bar(string name, Color c, float w, float h, int order)
        {
            var sr = Child(name, Art.WhiteSprite, order);
            sr.color = c;
            sr.transform.localScale = new Vector3(w, h, 1);
            return sr;
        }

        public void SetBarsVisible(bool on)
        {
            if (xpBg) xpBg.enabled = xpFill.enabled = !on && level >= 5;     // the XP bar is only for the planning phase
            barBg.enabled = barHp.enabled = on;
            barShield.enabled = false;
            barSkill.enabled = false;
        }

        /// Show a level: the badge, and the sheet of the form it belongs to.
        public void SetXp(int newXp)
        {
            xp = newXp;
            int l = level = Db.LevelOf(xp);
            SetBar(xpFill, Db.LevelProgress(xp), XpW);
            xpBg.enabled = xpFill.enabled = l >= 5;
            int f = Db.Form(l);
            if (f != form)
            {
                form = f; art = Art.Unit(hero.Sprite(f)); body.Set(art.idle[0]);
                headTop = art.topWorld * baseScale; height = headTop + 0.1f;
            }
            plate.Set(Art.World("Props/lv_" + f));
            int n = l >= 10 ? 2 : 1;
            for (int i = 0; i < 2; i++)
            {
                digits[i].enabled = i < n;
                if (i < n) digits[i].Set(Art.World("Props/num_" + (n == 2 && i == 0 ? l / 10 : l % 10)));
                digits[i].transform.localPosition = new Vector3(n == 2 ? (i == 0 ? -0.075f : 0.075f) : 0f, BadgeY, 0);
            }
            plate.transform.localPosition = new Vector3(0, BadgeY, 0);
            LayoutBars();
        }
        const float BadgeY = -0.3f;

        void LayoutBars()
        {
            // just above the head; the bars follow the body (lifted units carry them along)
            float y = headTop + 0.22f;
            barBg.transform.localPosition = new Vector3(0, y - 0.03f, 0);
            barHp.transform.localPosition = new Vector3(0, y, 0);
            barShield.transform.localPosition = new Vector3(0, y, 0);
            barSkill.transform.localPosition = new Vector3(0, y - 0.1f, 0);
        }

        public Vector2 Pos => tr.position;

        public void SetPos(Vector2 p)
        {
            tr.position = new Vector3(p.x, p.y, 0);
            int o = dragging ? Z.Proj - 10 : Z.Unit(p.y);
            body.sortingOrder = o;
        }

        static void SetBar(SpriteRenderer sr, float k, float w)
        {
            k = Mathf.Clamp01(k);
            var s = sr.transform.localScale; s.x = w * k; sr.transform.localScale = s;
            var p = sr.transform.localPosition; p.x = -w * (1 - k) * 0.5f; sr.transform.localPosition = p;
        }

        /// Idle on the board (Ready phase).
        public void TickIdle(float dt)
        {
            animT += dt;
            body.sprite = art.idle[(int)(animT * art.idleFps) % art.idle.Length];
            body.flipX = faceLeft;
            float s = baseScale;
            if (pulse > 0) s *= 1f + 0.08f * Mathf.Abs(Mathf.Sin(Time.unscaledTime * 6f));
            if (dragging) s *= 1.15f;
            body.transform.localScale = Vector3.one * s;
            SetFlash(pulse > 0 ? 0.25f * Mathf.Abs(Mathf.Sin(Time.unscaledTime * 6f)) : 0f, Pal.Yellow);
        }

        void SetBadge(bool on)
        {
            if (!plate) return;
            plate.enabled = on; digits[0].enabled = on; digits[1].enabled = on && level >= 10;
            xpBg.enabled = xpFill.enabled = on && level >= 5;
        }

        void SetFlash(float a, Color c)
        {
            body.GetPropertyBlock(mpb);
            mpb.SetColor(FlashId, new Color(c.r, c.g, c.b, a));
            body.SetPropertyBlock(mpb);
        }

        /// Follow the simulated unit (Battle phase). Returns false when the view should be removed.
        public bool TickBattle(float dt)
        {
            var u = unit;
            if (u == null) return true;
            animT += dt;
            if (u.dead)
            {
                deathT += dt;
                SetBarsVisible(false); SetBadge(false);
                if (stunFx) { Object.Destroy(stunFx.gameObject); stunFx = null; }
                float k = Mathf.Clamp01(deathT / 0.35f);
                body.color = new Color(1, 1, 1, 1 - k);
                body.transform.localScale = Vector3.one * baseScale * (1f - 0.3f * k);
                shadow.color = new Color(1, 1, 1, ShadowA * (1 - k));
                SetFlash(1 - k, Color.white);
                return deathT < 0.4f;
            }
            SetPos(u.pos);
            body.sprite = BattleFrame(u);
            body.flipX = u.facing < 0;
            float a = u.spawnT > 0 ? 0.4f : u.stealthT > 0 && !u.summon ? 0.35f : 1f;
            body.color = new Color(1, 1, 1, a);
            float lift = u.airT <= 0 ? 0f : u.airMax > 0 ? 2.6f * Mathf.Sin(Mathf.PI * Mathf.Clamp01(u.airT / u.airMax)) : 0.6f;
            body.transform.localPosition = new Vector3(0, lift, 0);
            if (u.hitFlash > 0) SetFlash(0.8f, Color.white);
            else if (u.slowT > 0) SetFlash(0.3f, Pal.Cyan);
            else if (u.casting != null && !u.isHero) SetFlash(0.25f + 0.2f * Mathf.Sin(animT * 20f), Pal.Red);
            else SetFlash(0, Color.white);

            if (!revealed && (u.hp < u.maxHp - 0.5f || u.hitFlash > 0)) revealed = true;
            bool show = u.spawnT <= 0 && u.maxHp < 900000f && (isHero && !u.summon || revealed);
            barBg.enabled = barHp.enabled = show;
            SetBar(barHp, u.hp / Mathf.Max(1f, u.maxHp), barW);
            float sh = u.ShieldTotal;
            barShield.enabled = show && sh > 0;
            if (sh > 0) SetBar(barShield, sh / Mathf.Max(1f, u.maxHp), barW);
            barSkill.enabled = show && isHero && u.HasSkill;
            if (barSkill.enabled) { SetBar(barSkill, u.skillActive > 0 ? 1f : u.SkillFill, barW); barSkill.color = u.SkillFill >= 1f || u.skillActive > 0 ? Pal.White : Pal.Yellow; }

            if (u.stunT > 0.15f && !stunFx)
            {
                stunFx = Fx.Play("stun_stars", u.pos + new Vector2(0, height), 1f, true, 99f);
                if (stunFx) { stunFx.follow = tr; stunFx.offset = new Vector3(0, height, 0); }
            }
            else if (u.stunT <= 0 && stunFx) { Object.Destroy(stunFx.gameObject); stunFx = null; }
            return true;
        }

        /// The unit sheets draw their own ground shadow.
        float ShadowA => art.ownShadow ? 0f : 0.55f;

        Sprite BattleFrame(Unit u)
        {
            // a new attack starts when the sim raises animAttackT (channelled skills keep it topped up a little each tick)
            if (u.animAttackT > 0 && (lastAtk <= 0 || u.animAttackT > lastAtk + 0.05f)) { atkStart = animT; atkDur = Mathf.Max(0.1f, u.animAttackT); }
            lastAtk = u.animAttackT;
            var a = art.attack;
            if (u.animAttackT > 0)
            {
                float p = Mathf.Clamp01((animT - atkStart) / atkDur);
                return a[Mathf.Min(a.Length - 1, (int)(p * a.Length))];
            }
            if (u.casting != null) return a[0];
            if (u.state == UState.Move) return art.walk[(int)(animT * art.walkFps) % art.walk.Length];
            return art.idle[(int)(animT * art.idleFps) % art.idle.Length];
        }

        /// Back to the board look after a battle.
        public void ResetLook()
        {
            unit = null; deathT = 0; revealed = false;
            body.color = Color.white; shadow.color = new Color(1, 1, 1, ShadowA);
            lastAtk = 0;
            body.transform.localPosition = Vector3.zero;
            body.flipX = false;
            SetFlash(0, Color.white);
            SetBarsVisible(false); SetBadge(true);
            if (stunFx) { Object.Destroy(stunFx.gameObject); stunFx = null; }
        }

        public void Destroy()
        {
            if (stunFx) Object.Destroy(stunFx.gameObject);
            if (go) Object.Destroy(go);
        }
    }

    /// Draws the things a BattleSim reports: enemies, projectiles, zones, numbers, sounds.
    public class BattleView
    {
        public readonly BattleSim sim;
        readonly List<UnitView> enemyViews = new List<UnitView>();
        readonly Dictionary<Projectile, SpriteRenderer> projs = new Dictionary<Projectile, SpriteRenderer>();
        readonly Dictionary<Zone, GameObject> zoneViews = new Dictionary<Zone, GameObject>();
        readonly List<Projectile> tmpP = new List<Projectile>();
        readonly List<Zone> tmpZ = new List<Zone>();
        float sfxGate;
        readonly Dictionary<string, float> sfxLast = new Dictionary<string, float>();
        int textBudget;
        public System.Action<float> onWallHit;

        public BattleView(BattleSim sim)
        {
            this.sim = sim;
            foreach (var h in sim.heroes)
            {
                if (h.summon) continue;
                var v = h.piece.view;
                if (v == null) continue;
                v.unit = h; h.view = v;
                v.SetBarsVisible(true);
            }
            sim.onSpawn = u =>
            {
                var v = new UnitView(u.spriteId, u.isHero, u.scale) { unit = u };
                u.view = v;
                v.SetPos(u.pos);
                enemyViews.Add(v);
                Fx.Play("smoke_poof", u.pos + new Vector2(0, 0.5f), u.IsBig ? 1.6f : 0.8f);
                if (u.IsBig) { Sfx.Play("battle_start", 0.8f); Fx.Text(u.pos + new Vector2(0, 3f), u.enemy.type == EnemyType.Boss ? "BOSS!" : "ELITE!", Pal.Red, 5); }
            };
            sim.onDamage = (u, dmg, kind) =>
            {
                if (u.view != null) u.view.revealed = true;
                if (dmg >= 100000f || dmg < 1f) return;
                if (textBudget <= 0) return;
                textBudget--;
                float h = u.view != null ? u.view.height : 1.6f;
                Color c = u.isHero ? Pal.Pink : kind == DmgKind.Skill ? Pal.Yellow : Color.white;
                Fx.Text(u.pos + new Vector2(0, h * 0.8f), UI.Num(Mathf.RoundToInt(dmg)), c, kind == DmgKind.Skill ? 3 : 2, 70f);
            };
            sim.onHeal = (u, amt) =>
            {
                if (amt < 3f || textBudget <= 0) return;
                textBudget--;
                Fx.Text(u.pos + new Vector2(0, 1.5f), "+" + UI.Num(Mathf.RoundToInt(amt)), Pal.Green, 2, 70f);
            };
            sim.onText = (u, s, c) => Fx.Text(u.pos + new Vector2(0, 2f), s, c, 3);
            sim.onVfx = (key, pos, scale) =>
            {
                var a = Fx.Play(key, pos, scale);
                // looping status effects used as one-shots play a single cycle
                if (a != null && a.def.loop) { a.loop = false; }
            };
            sim.onSfx = PlaySfx;
            sim.onProjectile = p =>
            {
                var go = new GameObject("proj");
                go.transform.SetParent(Game.I.world, false);
                var sr = go.AddComponent<SpriteRenderer>();
                sr.Set(Art.World("Props/" + p.sprite)); sr.sortingOrder = Z.Proj;
                go.transform.localScale = Vector3.one * p.scale;
                go.transform.position = p.pos;
                projs[p] = sr;
            };
            sim.onZone = z =>
            {
                GameObject go = null;
                if (z.kind == ZoneKind.TelegraphCircle)
                {
                    go = SpriteGo("Props/telegraph_circle", Z.Ground);
                    FitWidth(go, z.radius * 2f);
                }
                else if (z.kind == ZoneKind.TelegraphCone)
                {
                    if (z.arcDeg > 90f)
                    {   // wide sweep: show the whole reach
                        go = SpriteGo("Props/telegraph_circle", Z.Ground);
                        FitWidth(go, z.length * 2f);
                    }
                    else if (z.arcDeg <= 0)
                    {   // line telegraph
                        go = new GameObject("tele_line");
                        go.transform.SetParent(Game.I.world, false);
                        var sr = go.AddComponent<SpriteRenderer>();
                        sr.Set(Art.WhiteSprite); sr.sortingOrder = Z.Ground;
                        go.transform.localScale = new Vector3(z.length, z.width, 1);
                    }
                    else
                    {
                        go = SpriteGo("Props/telegraph_cone", Z.Ground);
                        FitWidth(go, z.length * 1.1f);
                    }
                    if (z.arcDeg <= 90f) go.transform.rotation = Quaternion.Euler(0, 0, z.angle);
                }
                else if (z.kind == ZoneKind.Beam)
                {
                    var def = Art.Vfx(z.vfx);
                    go = new GameObject("beam");
                    go.transform.SetParent(Game.I.world, false);
                    var sr = go.AddComponent<SpriteRenderer>();
                    sr.sortingOrder = Z.Fx - 5;
                    if (def != null)
                    {
                        sr.Set(def.frames[0]);
                        var a = go.AddComponent<FxAnim>(); a.def = def; a.sr = sr; a.loop = true;
                        float len = def.frames[0].rect.width / Art.VFX_PPU, thick = def.frames[0].rect.height / Art.VFX_PPU;
                        go.transform.localScale = new Vector3(z.length / len, z.width * 2.4f / thick, 1);
                    }
                    else { sr.Set(Art.World("Props/white", 0f, 0.5f)); sr.color = Pal.Cyan; go.transform.localScale = new Vector3(z.length * Art.PPU / 4f, z.width * Art.PPU / 4f, 1); }
                    go.transform.rotation = Quaternion.Euler(0, 0, z.angle);
                }
                else if (z.kind == ZoneKind.Spark) go = SparkGo(z);
                else if (!string.IsNullOrEmpty(z.vfx))
                {
                    var a = Fx.Play(z.vfx, z.pos, z.vfx == "sun_zone" ? z.radius / 2.1f : 1f, true, 999f, z.vfx == "sun_zone" ? Z.Ground + 1 : Z.Fx - 10);
                    if (a) { go = a.gameObject; a.loop = z.vfx != "star_fall"; }
                }
                if (go) { go.transform.position = ZonePos(z); zoneViews[z] = go; }
            };
            sim.onWallHit = d => onWallHit?.Invoke(d);
            sim.onDeath = u =>
            {
                if (!u.isHero || u.summon) Fx.Play("smoke_poof", u.pos + new Vector2(0, 0.5f), u.IsBig ? 1.8f : 0.7f);
            };
        }

        static Vector3 ZonePos(Zone z)
        {
            if (z.kind == ZoneKind.Beam) return new Vector3(z.pos.x, z.pos.y + 0.9f, 0);
            if (z.kind == ZoneKind.TelegraphCone && z.arcDeg <= 0)
            {
                float r = z.angle * Mathf.Deg2Rad;
                return new Vector3(z.pos.x + Mathf.Cos(r) * z.length * 0.5f, z.pos.y + Mathf.Sin(r) * z.length * 0.5f, 0);
            }
            return new Vector3(z.pos.x, z.pos.y, 0);
        }

        static void FitWidth(GameObject go, float w) => go.transform.localScale = Vector3.one * (w / go.GetComponent<SpriteRenderer>().sprite.bounds.size.x);

        /// A jagged lightning line: coloured edge with a white core.
        static GameObject SparkGo(Zone z)
        {
            var root = new GameObject("spark");
            root.transform.SetParent(Game.I.world, false);
            int n = Mathf.Max(3, Mathf.RoundToInt(z.length / 0.6f));
            Vector2 prev = Vector2.zero;
            for (int i = 1; i <= n; i++)
            {
                Vector2 p = new Vector2(z.length * i / n, i == n ? 0f : Random.Range(-0.28f, 0.28f)), d = p - prev;
                for (int k = 0; k < 2; k++)
                {
                    var g = new GameObject("seg"); g.transform.SetParent(root.transform, false);
                    var sr = g.AddComponent<SpriteRenderer>();
                    sr.Set(Art.WhiteSprite); sr.color = k == 0 ? z.color : Color.white; sr.sortingOrder = Z.Fx - 6 + k;
                    g.transform.localPosition = (p + prev) * 0.5f;
                    g.transform.localRotation = Quaternion.Euler(0, 0, Mathf.Atan2(d.y, d.x) * Mathf.Rad2Deg);
                    g.transform.localScale = new Vector3(d.magnitude + 0.05f, k == 0 ? 0.2f : 0.08f, 1);
                }
                prev = p;
            }
            root.transform.rotation = Quaternion.Euler(0, 0, z.angle);
            return root;
        }

        static GameObject SpriteGo(string path, int order)
        {
            var go = new GameObject(path);
            go.transform.SetParent(Game.I.world, false);
            var sr = go.AddComponent<SpriteRenderer>();
            bool cone = path.EndsWith("cone");
            sr.Set(cone ? Art.World(path, 0f, 0.5f) : Art.World(path)); sr.sortingOrder = order;
            return go;
        }

        void PlaySfx(string name)
        {
            float now = Time.unscaledTime;
            if (sfxLast.TryGetValue(name, out float last) && now - last < 0.07f) return;
            sfxLast[name] = now;
            Sfx.Play(name, name.StartsWith("hit_") ? 0.45f : 0.75f, 0.08f);
        }

        public void Tick(float dt)
        {
            textBudget = Mathf.Min(10, textBudget + 2);
            foreach (var h in sim.heroes) if (h.view != null && !h.summon) { h.view.TickBattle(dt); if (ended) h.view.SetBarsVisible(false); }
            for (int i = enemyViews.Count - 1; i >= 0; i--)
            {
                if (!enemyViews[i].TickBattle(dt)) { enemyViews[i].Destroy(); enemyViews.RemoveAt(i); }
            }
            tmpP.Clear();
            foreach (var kv in projs)
            {
                var p = kv.Key;
                if (p.done) { Object.Destroy(kv.Value.gameObject); tmpP.Add(p); continue; }
                kv.Value.transform.position = p.pos;
                bool spin = p.sprite == "bomb" || p.sprite == "pot" || p.sprite == "die" || p.sprite == "boulder" || p.sprite == "dynamite" || p.sprite.StartsWith("card");
                kv.Value.transform.localScale = Vector3.one * p.scale;
                kv.Value.transform.rotation = Quaternion.Euler(0, 0, spin ? Time.time * 500f : p.rot);
            }
            foreach (var p in tmpP) projs.Remove(p);
            tmpZ.Clear();
            foreach (var kv in zoneViews)
            {
                var z = kv.Key;
                if (z.done || !kv.Value) { if (kv.Value) Object.Destroy(kv.Value); tmpZ.Add(z); continue; }
                kv.Value.transform.position = ZonePos(z);
                if (z.kind == ZoneKind.TelegraphCircle || z.kind == ZoneKind.TelegraphCone)
                {
                    var sr = kv.Value.GetComponent<SpriteRenderer>();
                    float k = Mathf.Clamp01(z.t / z.dur);
                    var c = z.color; c.a = (z.arcDeg <= 0 && z.kind == ZoneKind.TelegraphCone ? 0.25f : 0.45f) + 0.35f * k;
                    sr.color = c;
                }
            }
            foreach (var z in tmpZ) zoneViews.Remove(z);
        }

        /// Battle over: drop what only lives while the sim runs and let the heroes idle with no bars.
        public void EndBattle()
        {
            foreach (var kv in projs) if (kv.Value) Object.Destroy(kv.Value.gameObject);
            projs.Clear();
            foreach (var kv in zoneViews) if (kv.Value) Object.Destroy(kv.Value);
            zoneViews.Clear();
            foreach (var h in sim.heroes)
            {
                if (h.summon) { h.dead = true; continue; }     // machines and bones go with the battle
                if (h.dead) continue;
                h.state = UState.Idle; h.animAttackT = 0; h.casting = null; h.airT = 0; h.hitFlash = 0; h.stunT = 0; h.slowT = 0;
            }
            ended = true;
        }
        bool ended;

        public void Dispose()
        {
            foreach (var v in enemyViews) v.Destroy();
            enemyViews.Clear();
            foreach (var kv in projs) if (kv.Value) Object.Destroy(kv.Value.gameObject);
            projs.Clear();
            foreach (var kv in zoneViews) if (kv.Value) Object.Destroy(kv.Value);
            zoneViews.Clear();
        }
    }
}
