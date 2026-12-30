using System.Collections.Generic;
using UnityEngine;

namespace SB
{
    /// Sorting orders of the world layer.
    public static class Z
    {
        public const int Bg = -100, Wall = -50, Slots = -40, Ground = -20, GroundFx = -15, Ring = -12, Shadow = -10, Bars = 6000, Proj = 7000, Fx = 8000,
            Held = 20010;      // the hero in the player's hand: above the canvas (20000) too, so the slot panel never hides it on its way to SELL
        public static int Unit(float y) => 3000 - Mathf.RoundToInt(y * 40f);
    }

    /// One-shot or looping sprite-sheet effect in the world.
    public class FxAnim : MonoBehaviour
    {
        public VfxDef def; public SpriteRenderer sr; public float t; public bool loop; public float life = -1f;
        public Transform follow; public Vector3 offset;
        public float speed = 1f;
        /// Repeats the frames holdFrom..holdTo for this long before it plays on to the end.
        public float holdTime; public int holdFrom, holdTo;
        void Update()
        {
            t += Time.deltaTime * speed;
            if (holdTime > 0) { holdTime -= Time.deltaTime * speed; if (t * def.fps >= holdTo + 1) t -= (holdTo + 1 - holdFrom) / def.fps; }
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

    /// A shadow of a hero that swings once and melts away (Phantom Legion): the attack frames of the unit in one dark colour.
    public class Phantom : MonoBehaviour
    {
        const float Fade = 0.16f, Alpha = 0.92f;
        static readonly int FlashId = Shader.PropertyToID("_Flash");
        Sprite[] frames; SpriteRenderer sr; float t, speed, facing; Vector3 at;

        public static void Play(string spriteId, Vector2 pos, float facing, float speed)
        {
            var art = Art.Unit(spriteId);
            var go = new GameObject("phantom"); go.transform.SetParent(Game.I.world, false);
            go.transform.localScale = Vector3.one * art.scale;
            var p = go.AddComponent<Phantom>(); p.frames = art.attack; p.speed = speed; p.facing = facing; p.at = pos;
            p.sr = go.AddComponent<SpriteRenderer>(); p.sr.Set(art.attack[0]); p.sr.flipX = facing < 0; p.sr.sortingOrder = Z.Unit(pos.y) + 1;
            var mpb = new MaterialPropertyBlock(); p.sr.GetPropertyBlock(mpb); mpb.SetColor(FlashId, new Color(0.2f, 0.03f, 0.75f, 0.62f)); p.sr.SetPropertyBlock(mpb);
            p.Show();
        }
        void Update() { t += Time.deltaTime * speed; if (t >= BattleSim.PhantomTime + Fade) Destroy(gameObject); else Show(); }
        void Show()
        {
            float k = t / BattleSim.PhantomTime, slide = Tw.OutCubic(Mathf.Clamp01(k * 2.5f));
            sr.sprite = frames[Mathf.Min(frames.Length - 1, (int)(k * frames.Length))];
            transform.position = at - new Vector3(facing * 0.7f * (1f - slide), 0, 0);      // it rushes in from the side
            sr.color = new Color(1, 1, 1, Alpha * Mathf.Clamp01(0.5f + k * 4f) * Mathf.Clamp01(1f - (t - BattleSim.PhantomTime) / Fade));
        }
    }

    /// The light streak behind a projectile: thin, see-through and fading out towards its tail. Its length is a distance, not a time,
    /// so it looks the same at every battle speed. After the hit the tail catches up with the head.
    public class ProjTrail
    {
        const float Length = 2.5f, Alpha = 0.7f, FadeTime = 0.12f, MinStep = 0.06f;
        /// Colour and width (tiles) per picture in Art/Props. What is not listed gets the white streak of an arrow.
        static readonly Dictionary<string, (Color color, float width)> looks = new Dictionary<string, (Color, float)>();
        static ProjTrail()
        {
            void Look(int rgb, float width, params string[] names)
            {
                var c = new Color((rgb >> 16 & 255) / 255f, (rgb >> 8 & 255) / 255f, (rgb & 255) / 255f);
                foreach (var n in names) looks[n] = (c, width);
            }
            Look(0xA8ECFF, 0.2f, "arrow_frost");
            Look(0xC8F58A, 0.2f, "arrow_leaf", "arrow_thorn", "mon_thorn_archer", "knife_venom", "stinger");
            Look(0xC9A8FF, 0.2f, "mon_band_raven", "mon_mire_dartfly");
            Look(0xFFE08A, 0.2f, "shell", "spark");
            Look(0xFFE9A0, 0.34f, "card_royal", "gear");
            Look(0xFFFFFF, 0.3f, "card", "die");
            Look(0xFFFFFF, 0.42f, "boulder", "pot", "mon_sand_mummy", "mon_fort_thrower");
            Look(0xBFE8FF, 0.42f, "mon_fort_king");
            Look(0xFFC27A, 0.34f, "bomb", "mon_band_powder", "dynamite", "mon_rock_blaster");
            Look(0xFF9A3C, 0.6f, "fireball");
            Look(0xFF9A3C, 0.46f, "orb_fire");
            Look(0xCF8BFF, 0.46f, "orb_arcane");
            Look(0x7FD4FF, 0.46f, "orb_ice", "mon_fort_shaman");
            Look(0xFFE27A, 0.46f, "orb_holy", "orb_sun", "mon_sand_tyrant");
            Look(0x9BE05A, 0.46f, "orb_poison", "mon_mire_hexer");
            Look(0xFF9AD0, 0.46f, "mon_howl_banshee");
            Look(0x6BE8AE, 0.46f, "skull_bolt");
        }

        readonly Projectile p;
        readonly LineRenderer line;
        readonly float width;
        readonly List<Vector2> pts = new List<Vector2>();      // tail first, the last one is the head
        bool ended; float fade = 1f;

        /// Null for a picture with a trail of its own (Power Shot).
        public static ProjTrail For(Projectile p, string graphic) => graphic == "arrow_power" ? null : new ProjTrail(p, graphic);

        ProjTrail(Projectile p, string graphic)
        {
            this.p = p;
            var look = looks.TryGetValue(graphic, out var l) ? l : (color: Color.white, width: 0.2f);
            width = look.width;
            var go = new GameObject("proj_trail");
            go.transform.SetParent(Game.I.world, false);
            line = go.AddComponent<LineRenderer>();
            line.useWorldSpace = false;      // shakes with the world
            line.sharedMaterial = Art.MatFor(Art.WhiteSprite); line.sortingOrder = Z.Proj - 1;
            line.shadowCastingMode = UnityEngine.Rendering.ShadowCastingMode.Off; line.receiveShadows = false;
            line.positionCount = 0;
            var g = new Gradient();      // at its full strength already where it comes out from under the picture
            g.SetKeys(new[] { new GradientColorKey(look.color, 0), new GradientColorKey(look.color, 1) },
                new[] { new GradientAlphaKey(0, 0), new GradientAlphaKey(Alpha, 0.65f), new GradientAlphaKey(Alpha, 1) });
            line.colorGradient = g;
        }

        /// The projectile is gone without a hit (battle over): only the fade is left.
        public void End() => ended = true;

        /// False once nothing is left to draw.
        public bool Tick(float dt)
        {
            if (!ended)
            {
                if (pts.Count == 0) { pts.Add(p.from); pts.Add(p.pos); }      // the start is set after the shot is reported, so it is read here
                else if ((pts[pts.Count - 1] - pts[pts.Count - 2]).sqrMagnitude < MinStep * MinStep) pts[pts.Count - 1] = p.pos;
                else pts.Add(p.pos);
                ended = p.done;
            }
            else fade -= dt / FadeTime;
            if (fade <= 0 || pts.Count < 2) return false;

            float left = Length * p.scale * fade;
            int i = pts.Count - 1;
            for (; i > 0 && left > 0; i--)
            {
                float d = Vector2.Distance(pts[i], pts[i - 1]);
                if (d >= left) { pts[i - 1] = Vector2.Lerp(pts[i], pts[i - 1], left / d); left = 0; } else left -= d;
            }
            if (i > 0) pts.RemoveRange(0, i);
            line.positionCount = pts.Count;
            for (int k = 0; k < pts.Count; k++) line.SetPosition(k, pts[k]);
            line.endWidth = width * p.scale * (0.5f + 0.5f * fade); line.startWidth = line.endWidth * 0.25f;
            return true;
        }

        public void Destroy() { if (line) Object.Destroy(line.gameObject); }
    }

    public static class Fx
    {
        /// Effects worn by one unit have its size; all others cover an area. The sheets (ArtSource/stylea/effects.py, the same list as ON_UNIT)
        /// are drawn so that at these scales one of their pixels is exactly one pixel of a unit.
        const float UnitFxScale = 0.4f, AreaFxScale = 0.6f;
        static readonly HashSet<string> onUnit = new HashSet<string> { "hit_spark", "hit_slash", "crit_hit", "smoke_poof", "merge_burst", "summon_beam", "heal", "shield_up",
            "stun_stars", "burn_status", "slow_status", "buff_up", "coin_burst", "devour_chomp", "dash_trail", "level_up", "claw_swipe",
            "mon_thorn_hit", "mon_mire_hit", "mon_sand_hit", "mon_rock_hit", "mon_howl_hit", "mon_band_hit", "mon_fort_hit",
            "shadow_smoke", "shadow_cut", "power_hit", "poison_status", "bleed_status", "curse_status", "freeze_status" };
        /// First frame shown when an effect marks a blow that lands right now: sheets that build up first skip to where they hit.
        static readonly Dictionary<string, int> hitFrame = new Dictionary<string, int>
        {
            { "claw_swipe", 1 }, { "star_fall", 7 }, { "mon_howl_werewolf", 3 }, { "mon_band_duelist", 3 },
        };
        public static int HitFrame(string key) => hitFrame.TryGetValue(key, out var f) ? f : 0;
        /// Small round hits: turned at random, so a row of blows never shows the same picture twice.
        public static bool AnyTurn(string key) => key == "hit_spark" || key == "crit_hit" || key == "power_hit" || key.StartsWith("mon_") && key.EndsWith("_hit");
        /// Effects that lie on the ground: drawn under the units, so a circle or a shock wave never hides who stands in it.
        static readonly HashSet<string> flat = new HashSet<string> { "magic_circle", "heal_ring", "cast_circle", "sea_circle", "ground_slam", "frost_ground", "sun_zone", "warning_circle",
            "ground_crack", "tide_ring", "whirlpool", "banner_ring", "axe_whirl", "quake_dust", "quake_ice", "anchor_spin",
            "mon_fort_thrower", "mon_howl_banshee" };
        /// Field effects of the bosses (ArtSource/stylea/bosses.py): stored at one texel per drawn pixel.
        static readonly string[] bossFx = { "mon_fort_king", "mon_howl_moonfang", "mon_band_raven", "mon_rock_cinderjaw", "mon_mire_gnash" };
        static bool IsBossFx(string key) { foreach (var b in bossFx) if (key.StartsWith(b)) return true; return false; }
        public static int OrderOf(string key) => flat.Contains(key) ? Z.GroundFx : Z.Fx;
        public static float BaseScale(string key) => onUnit.Contains(key) ? UnitFxScale : IsBossFx(key) ? AreaFxScale * 2f : AreaFxScale;

        /// An effect that shows a damage area: its middle on the middle of the area, its edge on the edge.
        public static FxAnim PlayArea(string key, Vector2 middle, float radius)
        {
            var def = Art.Vfx(key);
            return def == null ? null : Play(key, middle, AreaScale(def, radius), order: OrderOf(key));
        }
        public static float AreaScale(VfxDef def, float radius) => def.radius > 0 ? radius / def.radius : 1f;

        /// The same for a cone: the sheet opens to the right and is turned.
        public static FxAnim PlayCone(string key, Vector2 origin, Vector2 dir, float reach)
        {
            var a = PlayArea(key, origin, reach);
            if (a) a.transform.rotation = Quaternion.Euler(0, 0, Mathf.Atan2(dir.y, dir.x) * Mathf.Rad2Deg);
            return a;
        }

        /// An effect drawn in seven directions, every 30 degrees from straight down (the key itself) to straight up (key_180); the left side is mirrored.
        /// The rest of the way to the true direction is turned, so the picture lies on the area that hits.
        public static FxAnim PlayAimed(string key, Vector2 pos, Vector2 dir)
        {
            if (key == "shadow_cut" || key == "shield_bash" || key == "power_aim" || key == "power_muzzle")
            {
                // One right-facing sheet, turned. The wave of the bash: 58 texels from pivot to rim. All of them lie above the units.
                float scale = key == "shield_bash" ? BattleSim.BashRadius * Art.VFX_PPU / (58f * AreaFxScale) : 1f;
                var wave = Play(key, pos, scale, order: key == "power_aim" ? Z.GroundFx : Z.Fx);
                if (wave) wave.transform.rotation = Quaternion.Euler(0, 0, Mathf.Atan2(dir.y, dir.x) * Mathf.Rad2Deg);
                return wave;
            }
            float exact = Vector2.Angle(Vector2.down, dir); int deg = Mathf.RoundToInt(exact / 30f) * 30;
            // what points away from the player starts behind the boss
            var a = Play(deg == 0 ? key : key + "_" + deg, pos, order: deg < 60 ? Z.Fx : Z.Unit(pos.y + 0.5f));
            if (a) { a.sr.flipX = dir.x < 0; a.transform.rotation = Quaternion.Euler(0, 0, (exact - deg) * (dir.x < 0 ? -1f : 1f)); }
            return a;
        }

        public static FxAnim Play(string key, Vector2 pos, float scale = 1f, bool loop = false, float life = -1f, int order = Z.Fx, int from = 0)
        {
            if (string.IsNullOrEmpty(key) || !Game.I) return null;
            var def = Art.Vfx(key);
            if (def == null) return null;
            var go = new GameObject("fx_" + key);
            go.transform.SetParent(Game.I.world, false);
            go.transform.position = new Vector3(pos.x, pos.y, 0);
            go.transform.localScale = Vector3.one * (BaseScale(key) * scale);
            var sr = go.AddComponent<SpriteRenderer>();
            from = Mathf.Clamp(from, 0, def.frames.Length - 1);
            sr.Set(def.frames[from]); sr.sortingOrder = order;
            var a = go.AddComponent<FxAnim>();
            a.def = def; a.sr = sr; a.t = from / def.fps; a.loop = loop || (def.loop && life > 0); a.life = life;
            return a;
        }

        /// Floating number / word in the world (drawn on the canvas so the letters stay crisp).
        public static void Text(Vector2 world, string text, Color color, int scale = 3, float rise = 90f)
        {
            if (!Game.I) return;
            var l = UI.Label(Game.I.worldLayer, text, scale, color, TextAnchor.MiddleCenter, true, true);
            l.wrap = false;
            var rt = l.RT();
            rt.sizeDelta = new Vector2(400, 60);
            Vector2 start = Game.I.WorldToCanvas(world) + new Vector2(Random.Range(-18f, 18f), 0);
            rt.anchoredPosition = start;
            rt.localRotation = Quaternion.Euler(0, 0, Random.Range(-9f, 9f));
            Tw.To(l, 0.7f, k =>
            {
                rt.anchoredPosition = start + new Vector2(0, rise * Tw.OutCubic(k));
                var c = color; c.a = k < 0.6f ? 1f : 1f - (k - 0.6f) / 0.4f; l.color = c;
                float s = k < 0.1f ? Mathf.Lerp(0.5f, 1.45f, k / 0.1f) : k < 0.24f ? Mathf.Lerp(1.45f, 1f, (k - 0.1f) / 0.14f) : 1f;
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
        readonly SpriteRenderer ring;     // team colour under the feet, battle only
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
        MaterialPropertyBlock mpb;
        static readonly int FlashId = Shader.PropertyToID("_Flash");
        public bool faceLeft;
        public float pulse;          // merge hint pulse (0 = off)
        bool dragging;
        public bool Dragging => dragging;
        const float HeldLift = 0.45f, HeldScale = 0.2f;
        float held;                  // 0 = on the ground, 1 = in the player's hand
        float landT = 1f;            // squash after a drop, runs 0..1
        float hitT;                  // squash of a hit, seconds left
        float popT;                  // time since the unit appeared
        float spin;                  // which way a fallen unit tumbles
        const float HitSquash = 0.2f, DieTime = 0.5f;
        float ringScale;
        SpriteRenderer ghost;        // faint copy left where the dragged hero came from
        Color outline;
        static readonly int OutlineId = Shader.PropertyToID("_Outline");
        /// How a unit shows the conditions it is under: a loop on the body and a tint. The first one that applies gives the tint.
        class Mark { public string fx; public System.Func<Unit, bool> on; public Color tint; public float a; public bool head; }
        static bool Dotted(Unit u, string tag) { for (int i = 0; i < u.dots.Count; i++) if (u.dots[i].tag == tag) return true; return false; }
        static readonly Mark[] marks =
        {
            new Mark { fx = "freeze_status", on = u => u.Frozen, tint = Art.Hex("55ccf2"), a = 0.4f },
            new Mark { fx = "poison_status", on = u => Dotted(u, "venom"), tint = Art.Hex("3fae2a"), a = 0.42f },
            new Mark { fx = "burn_status", on = u => Dotted(u, "burn"), tint = Art.Hex("f07a22"), a = 0.3f },
            new Mark { fx = "bleed_status", on = u => Dotted(u, "bleed"), tint = Art.Hex("cb2a35"), a = 0.28f },
            new Mark { fx = "slow_status", on = u => u.slowT > 0, tint = Pal.Cyan, a = 0.3f },
            new Mark { fx = "stun_stars", on = u => u.stunMark && u.stunT > 0 && !u.Frozen, head = true },
            new Mark { fx = "curse_status", on = u => u.curseT > 0, tint = Art.Hex("b862ea"), a = 0.25f, head = true },
        };
        const int MaxBodyMarks = 2;      // more would hide the unit
        readonly FxAnim[] markFx = new FxAnim[marks.Length];

        /// Starts and ends the loops of the conditions. Returns the one that tints the body.
        Mark TickMarks(Unit u)
        {
            Mark tint = null; int body = 0; float size = Mathf.Clamp(headTop / 1.75f, 0.8f, 2.6f);
            for (int i = 0; i < marks.Length; i++)
            {
                var m = marks[i]; bool on = u != null && !u.dead && !u.away && u.spawnT <= 0 && m.on(u);
                if (on && tint == null && m.a > 0) tint = m;
                if (on && !m.head && ++body > MaxBodyMarks) on = false;
                if (!on) { if (markFx[i]) Object.Destroy(markFx[i].gameObject); markFx[i] = null; continue; }
                if (!markFx[i])
                {
                    var at = new Vector3(0, m.head ? height : 0f, 0);
                    markFx[i] = Fx.Play(m.fx, (Vector2)(tr.position + at), m.head ? 1f : size, true);
                    if (!markFx[i]) continue;
                    markFx[i].follow = tr; markFx[i].offset = at;
                }
                markFx[i].sr.sortingOrder = m.head ? Z.Fx : body == 1 ? this.body.sortingOrder + 1 : this.body.sortingOrder + 2;      // on this unit, but behind whoever stands in front of it
            }
            return tint;
        }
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
            plate = Child("plate", Art.World("Props/Field/lv_1"), Z.Bars + 4);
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
            ring = Child("ring", Art.TeamRing, Z.Ring);
            float rw = (art.big ? 1.9f : 1.25f) * Mathf.Max(1f, scale) / Art.TeamRing.bounds.size.x;
            if (art.skill != null) rw *= 1.45f;      // bosses
            ringScale = rw;
            ring.transform.localScale = new Vector3(rw, rw, 1f);
            ring.color = isHero ? Pal.Cyan : Pal.Red;
            ring.enabled = false;
            body = Child("body", art.idle[0], 0);
            body.transform.localScale = Vector3.one * baseScale;
            mpb = new MaterialPropertyBlock();

            float w = art.skill != null ? 2.6f : art.big ? 1.9f : 1.1f;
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
            var sr = Child(name, Art.RoundBar, order);
            sr.color = c;
            sr.drawMode = SpriteDrawMode.Sliced; sr.size = new Vector2(w, h);
            return sr;
        }

        public void SetBarsVisible(bool on)
        {
            barBg.enabled = barHp.enabled = on;
            if (!on) ring.enabled = false;
            barShield.enabled = false;
            barSkill.enabled = false;
        }

        /// Show a level: the badge, and the sheet of the form it belongs to.
        public void SetXp(int newXp)
        {
            xp = newXp;
            int l = level = Db.LevelOf(xp);
            SetBar(xpFill, Db.LevelProgress(xp), XpW);
            ShowXp(plate.enabled);
            int f = Db.Form(l);
            if (f != form)
            {
                form = f; art = Art.Unit(hero.Sprite(f)); body.Set(art.idle[0]);
                headTop = art.topWorld * baseScale; height = headTop + 0.1f;
            }
            plate.Set(Art.World("Props/Field/lv_" + f));
            int n = l >= 10 ? 2 : 1;
            for (int i = 0; i < 2; i++)
            {
                digits[i].enabled = i < n;
                if (i < n) digits[i].Set(Art.World("Props/num_" + (n == 2 && i == 0 ? l / 10 : l % 10)));
                digits[i].transform.localPosition = new Vector3(n == 2 ? (i == 0 ? -0.085f : 0.085f) : 0f, BadgeY, 0);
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
            body.sortingOrder = dragging ? Z.Held : Z.Unit(p.y);
        }

        /// The player picks the hero up: it rises off the ground with an outline, and a faint copy marks where it came from.
        public void BeginDrag()
        {
            if (dragging) return;
            dragging = true; landT = 1f;
            ghost = new GameObject("dragGhost").AddComponent<SpriteRenderer>();
            ghost.transform.SetParent(Game.I.world, false);
            ghost.transform.position = tr.position;
            ghost.transform.localScale = Vector3.one * baseScale;
            ghost.Set(body.sprite); ghost.flipX = body.flipX;
            ghost.sortingOrder = Z.Unit(tr.position.y);
            ghost.color = new Color(1, 1, 1, 0.35f);
            body.sharedMaterial = Art.OutlineMatFor(body.sprite);
            shadow.color = new Color(1, 1, 1, 0.7f);
            SetBadge(false);         // it would cover the ring and the badge of the hero underneath
            SetPos(Pos);
            DragState(Pos, Pal.White);
        }

        /// What letting go would do now: the outline and the ring take the colour, the ring lies where the hero would end up (null = no ring).
        public void DragState(Vector2? landing, Color c)
        {
            if (!dragging) return;
            outline = c;
            ring.enabled = landing.HasValue;
            ring.color = c;
            if (landing.HasValue) ring.transform.position = landing.Value;
        }

        /// Faded while the held hero would absorb this one.
        public void SetFaded(bool on) => body.color = new Color(1, 1, 1, on ? 0.45f : 1f);

        /// Let go. instant = no landing: the hero is put back at once (a battle or a spin starts).
        public void EndDrag(bool instant = false)
        {
            if (!dragging) return;
            dragging = false;
            if (ghost) Object.Destroy(ghost.gameObject);
            ghost = null;
            body.sharedMaterial = Art.MatFor(body.sprite);
            shadow.color = new Color(1, 1, 1, ShadowA);
            ring.enabled = false;
            ring.color = isHero ? Pal.Cyan : Pal.Red;
            ring.transform.localPosition = Vector3.zero;
            ring.transform.localScale = new Vector3(ringScale, ringScale, 1f);
            SetBadge(true);
            SetPos(Pos);
            if (!instant) return;
            held = 0f; landT = 1f;
            body.transform.localPosition = Vector3.zero;
            body.transform.localScale = Vector3.one * baseScale;
        }

        static void SetBar(SpriteRenderer sr, float k, float w)
        {
            k = Mathf.Clamp01(k);
            sr.size = new Vector2(w * k, sr.size.y);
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
            if (dragging || held > 0f)
            {
                bool wasUp = held > 0f;
                held = Mathf.MoveTowards(held, dragging ? 1f : 0f, dt / (dragging ? 0.16f : 0.09f));
                if (!dragging && wasUp && held <= 0f) landT = 0f;      // touches the ground
                float up = dragging ? Tw.OutBack(held) : held;
                float lift = HeldLift * up + (dragging ? 0.05f * held * Mathf.Sin(Time.unscaledTime * 5f) : 0f);
                s *= 1f + HeldScale * up;
                body.transform.localPosition = new Vector3(0, lift, 0);
                if (dragging)
                {
                    float r = ringScale * (1.25f + 0.1f * Mathf.Sin(Time.unscaledTime * 7f));
                    ring.transform.localScale = new Vector3(r, r, 1f);
                }
            }
            float squash = 0f;
            if (landT < 1f) { landT = Mathf.Min(1f, landT + dt / 0.18f); squash = 0.16f * Mathf.Sin(landT * Mathf.PI); }
            body.transform.localScale = new Vector3(s * (1f + squash), s * (1f - squash), s);
            SetFlash(pulse > 0 ? 0.25f * Mathf.Abs(Mathf.Sin(Time.unscaledTime * 6f)) : 0f, Pal.Yellow);
        }

        const float FlyWait = 0.14f, FlyMax = 1.8f, FlyPuff = 0.06f, FlySpin = 640f;
        static readonly Vector2 FlySpeed = new Vector2(12f, 21f); const float FlyFall = 10f;
        Vector3 flyFrom; float flyPuff;
        /// An elite or a boss dies: it shakes under the last blow, then it is knocked across the field and out of the screen, whirling around its middle.
        /// Returns false once nothing of it can be seen any more.
        bool FlyOff(Unit u)
        {
            var mid = new Vector3(0, u.hitY, 0);
            if (spin == 0f)
            {
                spin = u.pos.x > 0f ? -1f : 1f;      // the long way over the field
                flyFrom = body.transform.localPosition + body.transform.localRotation * mid;
                body.sharedMaterial = Art.OutlineMatFor(body.sprite);      // leaves out the ground shadow painted into the sheet, it would fly along
                outline = Color.clear;
                body.color = Color.white; body.sortingOrder = Z.Fx - 1;
                ring.enabled = false;
            }
            float t = Mathf.Max(0f, deathT - FlyWait), hold = 1f - Mathf.Clamp01(deathT / FlyWait);
            var at = flyFrom + new Vector3(spin * FlySpeed.x * t + 0.12f * hold * Mathf.Sin(deathT * 110f), FlySpeed.y * t - 0.5f * FlyFall * t * t, 0);
            var turn = Quaternion.Euler(0, 0, -spin * FlySpin * t);
            float s = baseScale * (1f + 0.3f * Mathf.Clamp01(t));
            body.transform.localScale = new Vector3(s, s, 1f);
            body.transform.localRotation = turn;
            body.transform.localPosition = at - turn * mid * (s / baseScale);
            SetFlash(0.7f * hold, Color.white);
            if (t <= 0f) return true;
            if (deathT >= flyPuff) { flyPuff = deathT + FlyPuff; Fx.Play("smoke_poof", tr.position + at, 0.9f, order: Z.Fx - 2); }
            var cam = Game.I.cam; float halfH = cam.orthographicSize; Vector2 c = cam.transform.position; var b = body.bounds;
            bool seen = b.min.x < c.x + Game.ViewW / 2f && b.max.x > c.x - Game.ViewW / 2f && b.min.y < c.y + halfH && b.max.y > c.y - halfH;
            return seen && deathT < FlyMax;
        }

        const float RamTime = 0.3f, RamHit = 0.08f, RamStep = 0.5f;
        /// An enemy that ran into the wall: one last step into it, it is squashed by the blow and gone in the smoke. Only a killed one is knocked away.
        bool Ram()
        {
            float go = Mathf.Clamp01(deathT / RamHit), k = Mathf.Clamp01((deathT - RamHit) / (RamTime - RamHit)), sq = 0.22f * Mathf.Sin(Mathf.Min(1f, k * 1.6f) * Mathf.PI);
            body.transform.localRotation = Quaternion.identity;
            body.transform.localPosition = new Vector3(0, -RamStep * go, 0);
            body.transform.localScale = new Vector3(baseScale * (1f + sq), baseScale * (1f - sq), 1f);
            float a = 1f - Mathf.Clamp01((k - 0.35f) / 0.65f);
            body.color = new Color(1, 1, 1, a);
            shadow.color = new Color(1, 1, 1, ShadowA * a);
            ring.enabled = false;
            SetFlash(0.5f * (1f - k), Color.white);
            return deathT < RamTime;
        }

        public void SetBadge(bool on)
        {
            if (!plate) return;
            plate.enabled = on; digits[0].enabled = on; digits[1].enabled = on && level >= 10;
            ShowXp(on);
        }

        /// The XP bar belongs to the level badge. With no XP towards the next level it would be a bare black strip, so it stays hidden.
        void ShowXp(bool on) => xpBg.enabled = xpFill.enabled = on && Db.LevelProgress(xp) > 0f;

        void SetFlash(float a, Color c)
        {
            body.GetPropertyBlock(mpb);
            mpb.SetColor(FlashId, new Color(c.r, c.g, c.b, a));
            mpb.SetColor(OutlineId, outline);      // only the material without the ground shadow reads it
            body.SetPropertyBlock(mpb);
        }

        /// Follow the simulated unit (Battle phase). Returns false when the view should be removed.
        public bool TickBattle(float dt)
        {
            var u = unit;
            if (u == null) return true;
            animT += u.Marching ? dt * 2f : dt;      // quick steps on the way in
            if (u.dead)
            {
                deathT += dt;
                SetBarsVisible(false); SetBadge(false);
                TickMarks(null);
                if (u.rammed) return Ram();
                if (u.IsBig) return FlyOff(u);
                float k = Mathf.Clamp01(deathT / DieTime);
                body.color = new Color(1, 1, 1, 1 - Mathf.Clamp01((k - 0.6f) / 0.4f));
                if (BattleView.FromWater(u)) body.transform.localScale = new Vector3(baseScale, baseScale * Mathf.Max(0.02f, 1f - Tw.OutCubic(k)), 1f);      // it sinks back
                else
                {   // knocked off its feet, it tumbles away
                    if (spin == 0f) spin = body.flipX ? 1f : -1f;
                    body.transform.localPosition = new Vector3(spin * 1.5f * k, 1.9f * Mathf.Sin(k * Mathf.PI * 0.8f), 0);
                    body.transform.localRotation = Quaternion.Euler(0, 0, -spin * 620f * k);
                    body.transform.localScale = Vector3.one * baseScale * (1f - 0.35f * k);
                }
                shadow.color = new Color(1, 1, 1, ShadowA * (1 - k));
                SetFlash(Mathf.Clamp01(1f - k * 4f), Color.white);
                return deathT < DieTime + 0.05f;
            }
            SetPos(u.pos);
            if (!u.Frozen) body.sprite = BattleFrame(u);
            var mark = TickMarks(u);
            body.flipX = u.facing < 0 && !art.front;
            // nobody can aim at her while she is in the shadows, but a blow out of them is seen in full
            float a = u.away ? 0f : u.spawnT > 0 ? 0.4f : u.stealthT > 0 && !u.summon && !Releasing(u) && !(isHero && u.animAttackT > 0) ? 0.45f : 1f;
            body.color = new Color(1, 1, 1, a);
            float lift = u.airT <= 0 ? 0f : u.airMax > 0 ? 2.6f * Mathf.Sin(Mathf.PI * Mathf.Clamp01(u.airT / u.airMax)) : 0.6f;
            body.transform.localPosition = new Vector3(0, lift, 0) + (Vector3)(u.Bashing ? u.aimDir * BashStep(u.SwingT) : Vector2.zero);
            TiltAlongLane(u);
            // a blow squashes the body, a new unit pops up
            if (u.hitFlash > 0 && hitT <= 0f) hitT = HitSquash;
            if (hitT > 0f) hitT -= dt;
            if (u.spawnT <= 0) popT += dt;
            float sq = hitT > 0f ? (art.skill != null ? 0.03f : u.IsBig ? 0.06f : 0.15f) * Mathf.Sin(hitT / HitSquash * Mathf.PI) : 0f;
            float pop = isHero && !u.summon ? 1f : popT <= 0f ? 0.7f : popT < 0.28f ? Mathf.LerpUnclamped(0.7f, 1f, Tw.OutBack(popT / 0.28f)) : 1f;
            body.transform.localScale = new Vector3(baseScale * pop * (1f + sq), baseScale * pop * (1f - sq), 1f);
            if (BattleView.FromWater(u)) { body.color = Color.white; body.transform.localScale = new Vector3(baseScale, baseScale * (popT <= 0f ? 0.02f : Tw.OutBack(Mathf.Clamp01(popT / 0.3f))), 1f); }      // it grows out of the water
            if (u.hitFlash > 0) SetFlash(art.skill != null ? 0.035f : u.IsBig ? 0.25f : 0.5f, Color.white);      // elites and bosses are hit all the time: a strong flash would leave them white
            else if (mark != null && u.casting == null) SetFlash(art.skill != null ? mark.a * 0.4f : mark.a, mark.tint);
            else if (u.casting != null && !u.isHero) SetFlash(art.skill != null ? 0.05f + 0.05f * Mathf.Sin(animT * 20f) : 0.25f + 0.2f * Mathf.Sin(animT * 20f), Pal.Red);      // a boss shows its wind-up, the tint only helps (colours are linear: 0.1 already shows as a third)
            else SetFlash(0, Color.white);
            if (cheering) TickCheer(dt);

            if (!revealed && (u.hp < u.maxHp - 0.5f || u.hitFlash > 0)) revealed = true;
            bool show = !u.away && u.spawnT <= 0 && u.maxHp < 900000f && (isHero && !u.summon || revealed);
            barBg.enabled = barHp.enabled = show;
            ring.enabled = !u.away && u.spawnT <= 0 && u.stealthT <= 0 && u.maxHp < 900000f;
            SetBar(barHp, u.hp / Mathf.Max(1f, u.maxHp), barW);
            float sh = u.ShieldTotal;
            barShield.enabled = show && sh > 0;
            if (sh > 0) SetBar(barShield, sh / Mathf.Max(1f, u.maxHp), barW);
            barSkill.enabled = show && isHero && u.HasSkill;
            if (barSkill.enabled) { SetBar(barSkill, u.skillActive > 0 ? 1f : u.SkillFill, barW); barSkill.color = u.SkillFill >= 1f || u.skillActive > 0 ? Pal.White : Pal.Yellow; }
            return true;
        }

        /// The Drill Foreman points his drill down the lane he is about to run: the body turns around its middle, but never stands on its head.
        void TiltAlongLane(Unit u)
        {
            bool on = !art.front && (u.casting == "thrust" || u.dashT > 0);
            float want = on ? Mathf.Clamp(Mathf.DeltaAngle(u.facing < 0 ? 180f : 0f, Mathf.Atan2(u.aimDir.y, u.aimDir.x) * Mathf.Rad2Deg), -MaxTilt, MaxTilt) : 0f;
            laneTilt = Mathf.MoveTowards(laneTilt, want, 260f * Time.deltaTime);
            var turn = Quaternion.Euler(0, 0, laneTilt); var mid = new Vector3(0, u.hitY, 0);
            body.transform.localRotation = turn; body.transform.localPosition += mid - turn * mid;
        }
        const float MaxTilt = 45f; float laneTilt;

        /// The unit sheets draw their own ground shadow.
        float ShadowA => art.ownShadow ? 0f : 0.55f;

        /// Shield Bash: how far the body is from where the hero stands, along the blow. He pulls back and flies in; the unit itself does not move.
        static float BashStep(float t)
        {
            float hit = Unit.Bash.Hit, coil = Unit.Bash.until[Unit.Bash.hit - 2];
            if (t < coil) return -0.7f * Tw.OutCubic(Mathf.Clamp01(t / 0.12f));
            if (t < hit) return Mathf.Lerp(-0.7f, 0f, (t - coil) / (hit - coil));
            return 0f;
        }

        static readonly int[] castLoop = { 0, 1, 2, 1 }; const float ChannelFps = 15f;

        bool Releasing(Unit u) => art.skill != null && u.releaseT >= 0 && art.SkillRelease(u.releaseT) != null;

        Sprite BattleFrame(Unit u)
        {
            var a = art.attack;
            if (art.skill != null)
            {
                if (u.casting != null) return art.SkillWindup(1f - u.castT / Mathf.Max(0.01f, u.castMax));
                if (Releasing(u)) return art.SkillRelease(u.releaseT);
            }
            var keep = u.channel != null && (u.state == UState.Skill || u.casting != null) && (u.channelT > 0 || u.casting != null || u.skillActive > 0) ? art.Own(u.channel) : null;      // a clip that loops as long as the skill goes on
            if (keep != null) return keep[(int)(animT * ChannelFps) % keep.Length];
            if (u.casting != null) return a[u.castT < 0.06f ? Mathf.Min(1, a.Length - 1) : 0];      // wind-up, raised at the last moment
            if (u.isHero && u.airMax > 0) return a[Mathf.Min(1, a.Length - 1)];            // weapon up during a leap
            if (u.channelT > 0 && u.state == UState.Skill) return a[castLoop[(int)(animT * 9f) % castLoop.Length] % a.Length];      // keeps casting
            if (u.PoseFrame >= 0) { var own = art.Own(u.pose.clip); if (own != null) return own[u.PoseFrame % own.Length]; }
            if (u.animAttackT > 0) return a[Mathf.Min(a.Length - 1, (int)(u.SwingK * a.Length + 0.01f))];
            if (u.state == UState.Move) return art.walk[(int)(animT * art.walkFps) % art.walk.Length];
            return art.idle[(int)(animT * art.idleFps) % art.idle.Length];
        }

        bool cheering; float cheerT;
        const float CheerHop = 0.44f, CheerCrouch = 0.28f, CheerLift = 0.4f, CheerTilt = 9f;      // seconds per hop, the share of it on the ground, tiles, degrees

        /// The wave is won: from now on the hero bounces on the spot. delay = so that the team does not hop as one.
        public void Cheer(float delay) { cheering = true; cheerT = -delay; }

        /// Crouch, jump with a lean to one side, land; every second hop the hero turns around.
        void TickCheer(float dt)
        {
            cheerT += dt;
            if (cheerT < 0f) return;
            int hop = (int)(cheerT / CheerHop);
            float k = cheerT / CheerHop - hop, squash, lift = 0f, tilt = 0f;
            if (k < CheerCrouch) squash = 0.17f * Mathf.Sin(k / CheerCrouch * Mathf.PI);
            else
            {
                float air = Mathf.Sin((k - CheerCrouch) / (1f - CheerCrouch) * Mathf.PI);
                lift = CheerLift * air; squash = -0.08f * air; tilt = (hop % 2 == 0 ? CheerTilt : -CheerTilt) * air;
            }
            body.transform.localPosition = new Vector3(0, lift, 0);
            body.transform.localRotation = Quaternion.Euler(0, 0, tilt);
            body.transform.localScale = new Vector3(baseScale * (1f + squash), baseScale * (1f - squash), 1f);
            if (hop / 2 % 2 == 1 && !art.front) body.flipX = !body.flipX;      // TickBattle has just set it to where the hero looks
        }

        /// Back to the board look after a battle.
        public void ResetLook()
        {
            unit = null; deathT = 0; revealed = false; cheering = false;
            body.color = Color.white; shadow.color = new Color(1, 1, 1, ShadowA);
            body.transform.localPosition = Vector3.zero;
            body.transform.localRotation = Quaternion.identity;
            body.transform.localScale = Vector3.one * baseScale;
            hitT = 0f; spin = 0f;
            body.flipX = false;
            SetFlash(0, Color.white);
            SetBarsVisible(false); SetBadge(true);
            TickMarks(null);
        }

        public void Destroy()
        {
            TickMarks(null);
            if (ghost) Object.Destroy(ghost.gameObject);
            if (go) Object.Destroy(go);
        }
    }

    /// Draws the things a BattleSim reports: enemies, projectiles, zones, numbers, sounds.
    public class BattleView
    {
        public readonly BattleSim sim;
        readonly List<UnitView> enemyViews = new List<UnitView>();
        readonly Dictionary<Projectile, SpriteRenderer> projs = new Dictionary<Projectile, SpriteRenderer>();
        readonly List<ProjTrail> trails = new List<ProjTrail>();
        readonly Dictionary<Zone, GameObject> zoneViews = new Dictionary<Zone, GameObject>();
        readonly Dictionary<Zone, Vector3> scales = new Dictionary<Zone, Vector3>();      // of what opens and closes: its full size
        readonly List<Projectile> tmpP = new List<Projectile>();
        readonly List<Zone> tmpZ = new List<Zone>();
        float sfxGate;
        readonly Dictionary<string, float> sfxLast = new Dictionary<string, float>();
        int textBudget;
        /// Damage a unit took since its last number. The first hit shows at once; the ones right after it read as one sum instead of a pile of digits.
        class HitSum { public float dmg, t; public bool skill; }
        readonly Dictionary<Unit, HitSum> hits = new Dictionary<Unit, HitSum>();
        readonly List<Unit> tmpU = new List<Unit>();
        const float HitMerge = 0.25f, FxMerge = 0.08f, FxAlpha = 0.75f;      // effects let the units behind them show through
        struct RecentFx { public string key; public Vector2 pos; public float scale, t; }
        readonly List<RecentFx> recentFx = new List<RecentFx>();
        public System.Action<bool> onWallHit;

        internal bool suppressSpawnIntro;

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
                v.SetBadge(false);      // level plates would cover whoever fights in front
            }
            sim.onSpawn = u =>
            {
                var v = new UnitView(u.spriteId, u.isHero, u.scale) { unit = u };
                u.view = v;
                v.SetPos(u.pos);
                enemyViews.Add(v);
                if (suppressSpawnIntro) return;
                if (FromWater(u)) { Fx.Play("water_splash", u.pos, 0.8f); return; }
                if (!u.Marching) Fx.Play("smoke_poof", u.Center, u.IsBig ? 1.6f : 0.8f);      // elites and bosses walk in from above the screen
                if (u.IsBig) { Sfx.Play("battle_start", 0.8f); Fx.Text(new Vector2(u.pos.x, Mathf.Min(u.pos.y, Db.SpawnY(u.enemy)) + 3f), u.enemy.type == EnemyType.RaidBoss ? "RAID BOSS!" : u.IsBoss ? "BOSS!" : "ELITE!", Pal.Red, 5); }
            };
            sim.onDamage = (u, dmg, kind) =>
            {
                if (u.view != null) u.view.revealed = true;
                if (dmg >= 100000f) return;
                if (!hits.TryGetValue(u, out var s)) hits[u] = s = new HitSum();
                s.dmg += dmg; s.skill |= kind == DmgKind.Skill;
            };
            sim.onHeal = (u, amt) =>
            {
                if (amt < 3f || textBudget <= 0) return;
                textBudget--;
                Fx.Text(u.pos + new Vector2(0, 1.5f), "+" + UI.Num(Mathf.RoundToInt(amt)), Pal.Green, 3, 80f);
            };
            sim.onText = (u, s, c) => Fx.Text(u.pos + new Vector2(0, (u.view != null ? u.view.height : 1.7f) + 0.6f), s, c, 2);
            sim.onAreaVfx = (key, middle, radius) =>
            {
                if (Shown(key, middle, radius)) return;
                var a = Fx.PlayArea(key, middle, radius);
                if (a) { a.speed = sim.SpeedMult; a.sr.color = new Color(1, 1, 1, 0.85f); }
            };
            sim.onConeVfx = (key, origin, dir, reach) =>
            {
                var a = Fx.PlayCone(key, origin, dir, reach);
                if (a) { a.speed = sim.SpeedMult; a.sr.color = new Color(1, 1, 1, 0.9f); }
            };
            sim.onVfx = (key, pos, scale) =>
            {
                if (Shown(key, pos, scale)) return;
                // the rows of ice and the rocks stand on the field like units: behind who is in front of them
                var a = Fx.Play(key, pos, scale, order: key == "mon_fort_king" ? Z.Unit(pos.y - 3.5f) : key == "earth_spike" ? Z.Unit(pos.y) : Fx.OrderOf(key), from: Fx.HitFrame(key));
                if (a != null && key == "earth_spike") { a.speed = sim.SpeedMult; a.sr.flipX = Random.value < 0.5f; return; }
                if (a != null) a.speed = sim.SpeedMult;
                if (a != null && Fx.AnyTurn(key)) a.transform.rotation = Quaternion.Euler(0, 0, Random.Range(0f, 360f));
                if (a != null && Fx.OrderOf(key) == Z.Fx) a.sr.color = new Color(1, 1, 1, FxAlpha);
                // looping status effects used as one-shots play a single cycle
                if (a != null && a.def.loop) { a.loop = false; }
            };
            sim.onAimedVfx = (key, pos, dir) =>
            {
                var a = Fx.PlayAimed(key, pos, dir);
                if (a) { a.speed = sim.SpeedMult; a.sr.color = new Color(1, 1, 1, 0.85f); }
            };
            sim.onPhantom = (u, at, facing) => Phantom.Play(u.spriteId, at, facing, sim.SpeedMult);
            sim.onSfx = PlaySfx;
            sim.onProjectile = p =>
            {
                var go = new GameObject("proj");
                go.transform.SetParent(Game.I.world, false);
                var sr = go.AddComponent<SpriteRenderer>();
                // Keep p.sprite for trajectory and rotation. Only change the visual.
                string graphic = p.sprite;
                var enemy = p.src?.enemy;
                if (enemy != null)
                {
                    if (enemy.id == "mon_fort_king" && graphic == "boulder") graphic = "mon_fort_king";
                    else if (!enemy.melee && graphic == enemy.proj && Art.Has("Props/" + enemy.id)) graphic = enemy.id;
                }
                sr.Set(graphic == "arrow_power" ? PowerArrow(0) : Art.World("Props/" + graphic)); sr.sortingOrder = Z.Proj;
                go.transform.localScale = Vector3.one * p.scale;
                go.transform.position = p.pos;
                projs[p] = sr;
                var trail = ProjTrail.For(p, graphic);
                if (trail != null) trails.Add(trail);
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
                    // aimed up the field it starts behind the hero, aimed down in front of everyone
                    float rise = Mathf.Sin(z.angle * Mathf.Deg2Rad);
                    sr.sortingOrder = rise > -0.1f ? Z.Unit(z.pos.y - z.lift.y) - 1 : Z.Fx - 5;
                    if (def != null)
                    {
                        sr.Set(def.frames[0]);
                        var a = go.AddComponent<FxAnim>(); a.def = def; a.sr = sr; a.loop = true;
                        var head = Fx.Play("beam_head", ZonePos(z), HeadSize, true, 999f, rise > -0.1f ? sr.sortingOrder + 3 : Z.Fx - 4);      // the burst at the orb: over the staff
                        if (head) { head.speed = sim.SpeedMult; heads[z] = head; }
                        float len = def.frames[0].bounds.size.x, thick = def.frames[0].bounds.size.y;
                        go.transform.localScale = new Vector3(z.length / (len * (1f - def.frames[0].pivot.x / def.frames[0].rect.width)), z.width / (thick * BeamFill), 1);
                    }
                    else { sr.Set(Art.World("Props/white", 0f, 0.5f)); sr.color = Pal.Cyan; var wb = sr.sprite.bounds.size; go.transform.localScale = new Vector3(z.length / wb.x, z.width / wb.y, 1); }
                    go.transform.rotation = Quaternion.Euler(0, 0, z.angle);
                }
                else if (z.kind == ZoneKind.Spark) go = z.vfx != null ? BoltGo(z) : SparkGo(z);
                else if (z.kind == ZoneKind.Aimed)
                {   // the breath: the first third of the sheet starts it, the second one loops until just before the end, the last one lets it die
                    float r = z.angle * Mathf.Deg2Rad;
                    var a = Fx.PlayCone(z.vfx, z.pos, new Vector2(Mathf.Cos(r), Mathf.Sin(r)), z.radius);
                    if (a) { int third = a.def.frames.Length / 3; a.speed = sim.SpeedMult; a.sr.color = new Color(1, 1, 1, 0.92f); a.holdFrom = third; a.holdTo = 2 * third - 1; a.holdTime = z.dur - third / a.def.fps; go = a.gameObject; }
                }
                else if (!string.IsNullOrEmpty(z.vfx))
                {
                    var def = Art.Vfx(z.vfx); bool area = def != null && def.radius > 0;
                    var a = Fx.Play(z.vfx, z.pos, area ? Fx.AreaScale(def, z.radius) : 1f, true, 999f, area ? Fx.OrderOf(z.vfx) : Z.Fx - 10);
                    if (a) { a.speed = sim.SpeedMult; go = a.gameObject; a.loop = def.loop; }
                }
                if (go) { go.transform.position = ZonePos(z); zoneViews[z] = go; }
            };
            sim.onWallHit = heart => onWallHit?.Invoke(heart);
            sim.onDeath = u =>
            {
                if (FromWater(u)) Fx.Play("water_splash", u.pos, 0.7f);
                else if (!u.isHero || u.summon) Fx.Play("smoke_poof", u.Center, u.IsBig ? 1.8f : 0.7f);
            };
        }

        internal static bool FromWater(Unit u) => u.summon && u.hero.id == "S_TENTACLE";

        /// Share of the height of the beam sheet that is beam, the rest is loose sparks (`beam` in ArtSource/stylea/effects.py).
        const float BeamFill = 0.66f;

        /// Several hits on one spot in the same moment show one effect, not a stack of them.
        bool Shown(string key, Vector2 pos, float scale)
        {
            float now = Time.time;
            for (int i = recentFx.Count - 1; i >= 0; i--)
            {
                var q = recentFx[i];
                if (now - q.t > FxMerge || q.t > now) { recentFx.RemoveAt(i); continue; }
                if (q.key == key && q.scale >= scale && (q.pos - pos).sqrMagnitude < 0.36f) return true;
            }
            recentFx.Add(new RecentFx { key = key, pos = pos, scale = scale, t = now });
            return false;
        }

        /// Power Shot: the trail gets longer while the arrow flies, so it never sticks out behind the archer. The pivot is in the head.
        static Sprite PowerArrow(float flown)
        {
            var name = flown > 4.1f ? "arrow_power_long" : flown > 2.4f ? "arrow_power_mid" : "arrow_power";
            return Art.World("Props/" + name, 1f - 12f * Art.K / Art.Tex("Props/" + name).width, 0.5f);
        }

        static Vector3 ZonePos(Zone z)
        {
            if (z.kind == ZoneKind.TelegraphCone && z.arcDeg <= 0)
            {
                float r = z.angle * Mathf.Deg2Rad;
                return new Vector3(z.pos.x + Mathf.Cos(r) * z.length * 0.5f, z.pos.y + Mathf.Sin(r) * z.length * 0.5f, 0);
            }
            return new Vector3(z.pos.x, z.pos.y, 0);
        }

        static void FitWidth(GameObject go, float w) => go.transform.localScale = Vector3.one * (w / go.GetComponent<SpriteRenderer>().sprite.bounds.size.x);

        /// Chain Spark: a drawn bolt, stretched a little to the length it needs. There is a short and a long one, so the stretch stays small.
        GameObject BoltGo(Zone z)
        {
            bool small = z.length < 3.4f; float drawn = (small ? 62f : 134f) * Fx.BaseScale("chain_bolt") / Art.VFX_PPU, k = z.length / drawn;
            var a = Fx.Play(small ? "chain_bolt_s" : "chain_bolt", z.pos, order: Z.Fx - 5);
            if (!a) return null;
            a.speed = sim.SpeedMult; a.sr.flipY = Random.value < 0.5f;
            a.transform.localScale = new Vector3(a.transform.localScale.x * k, a.transform.localScale.y * Mathf.Clamp(k, 0.6f, 1.15f), 1f);
            a.transform.rotation = Quaternion.Euler(0, 0, z.angle);
            return a.gameObject;
        }
        const float HeadSize = 0.62f;      // of the burst at the start of the beam
        readonly Dictionary<Zone, FxAnim> heads = new Dictionary<Zone, FxAnim>();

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

        void ShowDamage(float dt)
        {
            tmpU.Clear();
            foreach (var kv in hits)
            {
                var u = kv.Key; var s = kv.Value;
                s.t -= dt;
                if (s.t > 0 && !u.dead) continue;
                if (s.dmg < 1f || u.dead) tmpU.Add(u);
                if (s.dmg < 1f) continue;
                float dmg = s.dmg; bool skill = s.skill;
                s.dmg = 0; s.skill = false; s.t = HitMerge;
                if (textBudget <= 0) continue;
                textBudget--;
                float h = u.view != null ? u.view.height : 1.6f;
                bool heavy = u.isHero && !u.summon && dmg > u.maxHp * 0.2f;      // an elite or a boss got through
                Color c = heavy ? Pal.Red : u.isHero ? Pal.Pink : skill ? Pal.Yellow : Color.white;
                Fx.Text(u.pos + new Vector2(0, h + 0.3f), UI.Num(Mathf.RoundToInt(dmg)), c, heavy ? 6 : skill ? 5 : 4, 80f);
            }
            foreach (var u in tmpU) hits.Remove(u);
        }

        public void Tick(float dt)
        {
            textBudget = Mathf.Min(10, textBudget + 2);
            ShowDamage(dt);
            foreach (var h in sim.heroes) if (h.view != null && !h.summon) { h.view.TickBattle(dt); if (ended) h.view.SetBarsVisible(false); }
            for (int i = enemyViews.Count - 1; i >= 0; i--)
            {
                if (!enemyViews[i].TickBattle(dt)) { enemyViews[i].Destroy(); enemyViews.RemoveAt(i); }
            }
            tmpP.Clear();
            foreach (var kv in projs)
            {
                var p = kv.Key;
                if (p.done && p.landed) { Object.Destroy(kv.Value.gameObject); tmpP.Add(p); continue; }
                p.landed = p.done;      // seen on the target for one frame, together with the hit
                kv.Value.transform.position = p.pos;
                if (p.sprite == "arrow_power") kv.Value.sprite = PowerArrow((p.pos - p.from).magnitude);
                bool spin = p.sprite == "bomb" || p.sprite == "pot" || p.sprite == "die" || p.sprite == "boulder" || p.sprite == "dynamite" || p.sprite == "gear" || p.sprite.StartsWith("card");
                kv.Value.transform.localScale = Vector3.one * p.scale;
                kv.Value.transform.rotation = Quaternion.Euler(0, 0, spin ? Time.time * 500f : p.t > 0f ? p.rot : Mathf.Atan2(p.to.y - p.pos.y, p.to.x - p.pos.x) * Mathf.Rad2Deg);
            }
            foreach (var p in tmpP) projs.Remove(p);
            for (int i = trails.Count - 1; i >= 0; i--)
                if (!trails[i].Tick(dt)) { trails[i].Destroy(); trails.RemoveAt(i); }
            tmpZ.Clear();
            foreach (var kv in zoneViews)
            {
                var z = kv.Key;
                heads.TryGetValue(z, out var head);
                if (z.done || !kv.Value) { if (kv.Value) Object.Destroy(kv.Value); if (head) Object.Destroy(head.gameObject); heads.Remove(z); tmpZ.Add(z); continue; }
                kv.Value.transform.position = ZonePos(z);
                if (head) head.transform.position = ZonePos(z);
                if (z.open > 0 || z.close > 0)
                {   // the beam opens and closes in its width, what lies on the ground grows and fades
                    float grow = z.open > 0 ? Mathf.Clamp01(z.t / z.open) : 1f, left = z.close > 0 ? Mathf.Clamp01((z.dur - z.t) / z.close) : 1f; var s = kv.Value.transform.localScale;
                    if (!scales.TryGetValue(z, out var full)) scales[z] = full = s;
                    if (z.kind == ZoneKind.Beam) { kv.Value.transform.localScale = new Vector3(full.x, full.y * Tw.OutCubic(grow) * left, 1f); if (head) head.transform.localScale = Vector3.one * HeadSize * Fx.BaseScale("beam_head") * Mathf.Max(0.02f, Tw.OutCubic(grow) * left); }
                    else { kv.Value.transform.localScale = full * Mathf.Lerp(0.35f, 1f, Tw.OutCubic(grow)); kv.Value.GetComponent<SpriteRenderer>().color = new Color(1, 1, 1, grow * left); }
                }
                if (z.kind == ZoneKind.TelegraphCircle || z.kind == ZoneKind.TelegraphCone)
                {
                    var sr = kv.Value.GetComponent<SpriteRenderer>();
                    float k = Mathf.Clamp01(z.t / z.dur);
                    var c = z.color; c.a = (z.arcDeg <= 0 && z.kind == ZoneKind.TelegraphCone ? 0.25f : 0.45f) + 0.35f * k;
                    sr.color = c;
                }
            }
            foreach (var z in tmpZ) { zoneViews.Remove(z); scales.Remove(z); }
        }

        /// Battle over: drop what only lives while the sim runs and let the heroes idle with no bars.
        public void EndBattle()
        {
            foreach (var kv in projs) if (kv.Value) Object.Destroy(kv.Value.gameObject);
            projs.Clear();
            foreach (var t in trails) t.End();
            ClearZones();
            foreach (var h in sim.heroes)
            {
                if (h.summon) { h.dead = true; continue; }     // machines and bones go with the battle
                if (h.dead) continue;
                h.state = UState.Idle; h.animAttackT = 0; h.strike = null; h.casting = null; h.airT = h.airMax = 0; h.away = false; h.holdT = 0; h.hitFlash = 0; h.stunT = h.freezeT = h.slowT = h.vulnT = h.curseT = h.channelT = h.skillActive = 0; h.channel = null; h.stunMark = false; h.dots.Clear();
            }
            ended = true;
        }
        bool ended;

        /// The heroes still standing celebrate where they are, until their look is reset.
        public void Cheer()
        {
            int i = 0;
            foreach (var h in sim.heroes)
                if (!h.dead && !h.summon && h.view != null) { h.stealthT = 0; h.view.Cheer(0.07f * (i++ * 2 % 5)); }
        }

        public void Dispose()
        {
            foreach (var v in enemyViews) v.Destroy();
            enemyViews.Clear();
            foreach (var kv in projs) if (kv.Value) Object.Destroy(kv.Value.gameObject);
            projs.Clear();
            foreach (var t in trails) t.Destroy();
            trails.Clear();
            ClearZones();
        }

        void ClearZones()
        {
            foreach (var kv in zoneViews) if (kv.Value) Object.Destroy(kv.Value);
            foreach (var kv in heads) if (kv.Value) Object.Destroy(kv.Value.gameObject);
            zoneViews.Clear(); heads.Clear(); scales.Clear();
        }
    }
}
