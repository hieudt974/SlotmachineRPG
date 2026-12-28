using System.Collections.Generic;
using UnityEngine;
using UnityEngine.UI;

namespace SB
{
    /// Popups about one hero on the field: the evolution (pick 1 of 2 skills) and the hero sheet.
    public partial class RunController
    {
        Popup evolvePop;
        const float EvolveDelay = 0.45f;      // lets the absorb effect play before the popup comes up
        float evolveAt = -1f;                 // unscaled time to ask for the open skill picks, < 0 = nothing to ask

        /// A hero just evolved and its cut-in is about to start: the field and the slot panel take no fingers until then.
        bool EvolveDue => evolveAt >= 0f;
        /// The reels, their tools and the heroes take no taps right now.
        bool Locked => phase != RunPhase.Ready || spinning || EvolveDue;

        /// The next hero that still has to choose a skill, first the given one. Null = none.
        HeroPiece NextPick(HeroPiece first = null)
        {
            if (first != null && first.NeedsPick && run.units.Contains(first)) return first;
            foreach (var p in run.units) if (p.NeedsPick) return p;
            return null;
        }

        /// Asks for the open skill picks once the player's hands are free. It looks at the field, not at the absorb that
        /// started it, so no evolution gets lost.
        void TickEvolve()
        {
            if (evolveAt < 0f || Time.unscaledTime < evolveAt) return;
            if (phase != RunPhase.Ready || spinning || downPiece != null || Popup.open.Count > 0 || CutIn.On) return;
            ShowEvolve();
        }

        /// Loops until every pick is made: a big absorb can cross two milestones at once, and several heroes may be waiting.
        void ShowEvolve(HeroPiece first = null)
        {
            if (CutIn.On || evolvePop != null && evolvePop.root) return;
            evolveAt = -1f;
            var p = NextPick(first);
            if (p == null) { TutorialAfterMerge(); return; }
            // the cut-in first, then the choice; without its files the popup comes at once
            if (!CutIn.Play(run.deck[p.deckIdx], p.picks.Count + 2, () => { if (!disposed) EvolvePopup(p); }, () => shakeT = Mathf.Max(shakeT, 0.2f))) EvolvePopup(p);
        }

        void EvolvePopup(HeroPiece p)
        {
            if (!p.NeedsPick || !run.units.Contains(p)) { ShowEvolve(); return; }
            var def = run.deck[p.deckIdx];
            int stage = p.picks.Count, form = stage + 2;          // the form this skill belongs to
            var pop = new Popup("EVOLUTION!", 1020, 1360, false);
            evolvePop = pop;
            var body = pop.body;

            // before -> after
            var stageBox = UI.Panel(body, "panel_inset", false, "stage").TC(0, 10, 940, 430);
            int pxA = Art.Unit(def.Sprite(form - 1)).iconPx, pxB = Art.Unit(def.Sprite(form)).iconPx;
            float zoom = 470f / Mathf.Max(pxA, pxB);   // the same scale on both sides
            var old = MetaUi.Portrait(stageBox.transform, def.Sprite(form - 1), pxA * zoom, true);
            old.Pin(0.5f, 0f, -255f, 14f); old.color = new Color(1f, 1f, 1f, 0.5f);
            UI.Icon(stageBox.transform, "arrow_up", 84).C(-10, -20, 84, 84).transform.localRotation = Quaternion.Euler(0, 0, -90);
            var now = MetaUi.Portrait(stageBox.transform, def.Sprite(form), pxB * zoom, true);
            now.Pin(0.5f, 0f, 240f, 14f);
            Tw.PopIn(now.transform, 0.5f);
            UI.Label(body, def.name + "  -  " + def.forms[form - 1], 5, Pal.Yellow, TextAnchor.MiddleCenter, true, true).TC(0, 454, 940, 70);
            UI.Label(body, "Choose 1 skill", 3, Pal.Cream, TextAnchor.MiddleCenter, true, true).TC(0, 524, 940, 44);

            var opt = run.PickOptions(p);
            for (int i = 0; i < 2; i++)
            {
                int c = i; var sk = opt[i];
                var row = UI.Btn(body, "skill_row", null, () =>
                {
                    if (!p.NeedsPick || p.picks.Count != stage) return;
                    run.Pick(p, c);
                    Sfx.Play("card_pick");
                    evolvePop = null;
                    pop.Close();
                    Fx.Play("buff_up", p.pos, 1.2f);
                    Fx.Text(p.pos + new Vector2(0, 2.2f), sk.name, Pal.Yellow, 4);
                    ShowEvolve(p);
                });
                row.GetComponent<PressFx>().sfx = null;
                row.TC(0, 586 + i * 312, 940, 296);
                SkillRow(row.transform, sk, 40, 34, 860);
            }
        }

        /// Icon, name, kind and description of a skill.
        static void SkillRow(Transform t, SkillDef sk, float x, float y, float w)
        {
            UI.Img(t, Art.Skill("Field/" + sk.id)).TL(x, y + 10, 160, 160);
            var n = UI.Label(t, sk.name, 4, Pal.Yellow, TextAnchor.UpperLeft, true, true); n.wrap = false; n.TL(x + 184, y, w - 184, 56);
            string mark = sk.Active ? "active" : sk.kind == "ATTACK" ? "attack" : "passive";
            UI.Icon(t, "kind_" + mark, 30).TL(x + 184, y + 57, 30, 30);
            var k = UI.Label(t, sk.Kind, 2, sk.Active ? Pal.Cyan : sk.kind == "ATTACK" ? Pal.Orange : Pal.Green, TextAnchor.UpperLeft, true, true); k.wrap = false; k.TL(x + 220, y + 56, w - 220, 34);
            UI.Label(t, sk.desc, 3, Color.white, TextAnchor.UpperLeft, false, true).TL(x + 184, y + 92, w - 184, 150);
        }

        /// Level 1 to the cap on one line, 940 x 220. The big stops are the evolutions with the face of each form (reached: gold, next: white, later: dark)
        /// and the crown of the cap. The tag over the tip counts the XP to the next level. Art: UI/level_*, drawn by ArtSource/toon/build_ui.py.
        static void LevelBar(Transform body, HeroPiece p, HeroDef def, float y)
        {
            const float x0 = 28f, len = 848f, mid = 124f;
            float At(float level) => x0 + len * level / Db.MaxLevel;
            int lv = p.level; bool max = lv >= Db.MaxLevel;
            float tip = At(max ? lv : lv + Db.LevelProgress(p.xp));
            Transform bar = UI.Rect(body, "levelbar").TL(0, y, 940, 220);
            Image Piece(Transform t, string name) => UI.Img(t, Art.UI("level_" + name, 0), false, name);

            Piece(bar, "track").TL(x0 - 8, mid - 26, 864, 52);
            var fill = Piece(bar, "fill").TL(x0, mid - 18, len, 36);
            fill.type = Image.Type.Filled; fill.fillMethod = Image.FillMethod.Horizontal; fill.fillAmount = (tip - x0) / len;
            for (int l = 1; l < Db.MaxLevel; l++)
                if (System.Array.IndexOf(Db.EvolveLevel, l) < 0) UI.Solid(bar, new Color(0.11f, 0.08f, 0.13f, 0.42f), false, "tick").TL(At(l) - 2, mid - 18, 4, 36);
            if (!max) UI.Solid(bar, Art.Hex("efffdc"), false, "tip").TL(tip - 6, mid - 18, 6, 36);

            for (int i = 0; i <= Db.EvolveLevel.Length; i++)
            {
                bool cap = i == Db.EvolveLevel.Length;
                int at = cap ? Db.MaxLevel : Db.EvolveLevel[i];
                string st = lv >= at ? "done" : !cap && i == p.Form - 1 ? "next" : "later";
                float x = At(at);
                Piece(bar, (cap ? "max_" : "stop_") + st).TL(x - 54, mid - 54, 108, 112);
                if (!cap)
                {
                    var mask = Piece(bar, "mask").TL(x - 70, mid - 94, 140, 140);
                    mask.gameObject.AddComponent<Mask>().showMaskGraphic = false;
                    var face = UI.Img(mask.transform, Art.Face(def.Sprite(i + 2)), false, "face").TL(21, 36, 98, 98);
                    if (st == "later") face.color = new Color(0.32f, 0.32f, 0.38f);
                    Piece(bar, "rim_" + st).TL(x - 54, mid - 54, 108, 112);
                }
                var n = UI.Label(bar, "Lv " + at, 3, st == "done" ? Pal.Yellow : st == "next" ? Color.white : Pal.Grey, TextAnchor.MiddleCenter, true, true);
                n.size = 29f; n.wrap = false; n.TL(x - 60, mid + 54, 120, 40);
            }

            float w = max ? 226f : 160f, left = Mathf.Clamp(tip - w / 2f, 0f, 940f - w);
            string tag = max ? "tagmax" : "tag";
            var box = UI.Img(bar, Art.UI("level_" + tag, 6), false, "tag").TL(left, 0, w, 52);
            box.type = Image.Type.Sliced;
            Piece(bar, tag + "_tail").TL(Mathf.Clamp(tip, left + 28f, left + w - 28f) - 20f, 40, 40, 32);
            int from = Db.XpFor(lv);
            var xp = UI.Label(box.transform, max ? "MAX LEVEL" : (p.xp - from) + "/" + (Db.XpFor(lv + 1) - from) + " XP", 3, Art.Hex("3a2a3c"), TextAnchor.MiddleCenter, true);
            xp.size = 29f; xp.wrap = false; xp.Fill(0, 0, 0, 0);
        }

        /// Tap on a hero: stats, chosen skills and the bar of its levels.
        void ShowUnit(HeroPiece p)
        {
            var def = run.deck[p.deckIdx]; var sv = run.deckSave[p.deckIdx];
            float m = Db.LevelMult(Mathf.Max(1, sv.level)) * Db.StarMult(sv.star) * Db.UnitMult(p.level);
            var chosen = run.SkillsOf(p);
            float h = 90 + 372 + chosen.Count * 262 + 10 + 220 + 40;
            var pop = new Popup(def.name + " " + def.title, 1000, h);
            MetaUi.FitTitle(pop);
            var body = pop.body;
            var well = UI.Panel(body, "panel_inset", false, "well").TL(0, 10, 340, 340);
            string spr = def.Sprite(p.Form);
            MetaUi.Portrait(well.transform, spr, 320f, true).Pin(0.5f, 0f, 0f, 14f);
            UI.Label(body, "Lv " + p.level + "  " + def.forms[p.Form - 1], 4, Pal.Yellow, TextAnchor.MiddleLeft, true, true).TL(364, 14, 570, 60);
            UI.Label(body, "<#7fd0f0>" + def.traitName + ":</> " + def.traitDesc, 2, Pal.Light, TextAnchor.UpperLeft, false, true).TL(364, 78, 570, 86);
            string[] sn = { "ATK", "HP", "Range" };
            string[] vs = { UI.Num(Mathf.RoundToInt(def.atk * m * run.camp.heroAtk)), UI.Num(Mathf.RoundToInt(def.hp * m * run.camp.heroHp)), def.melee ? "Melee" : def.range.ToString("0.#") };
            for (int i = 0; i < 3; i++)
            {
                UI.Label(body, sn[i], 3, Pal.Cream, TextAnchor.MiddleLeft, true, true).TL(364, 172 + i * 58, 180, 50);
                UI.Label(body, vs[i], 4, Color.white, TextAnchor.MiddleLeft, true, true).TL(544, 172 + i * 58, 380, 50);
            }
            float y = 372;
            foreach (var sk in chosen)
            {
                var row = UI.Panel(body, "panel_inset", false, "skill").TL(0, y, 940, 250);
                SkillRow(row.transform, sk, 26, 22, 890);
                y += 262;
            }
            LevelBar(body, p, def, y + 10);
        }
    }
}
