using System.Collections.Generic;
using UnityEngine;
using UnityEngine.UI;

namespace SB
{
    /// Popups about one hero on the field: the evolution (pick 1 of 2 skills) and the hero sheet.
    public partial class RunController
    {
        Popup evolvePop;

        /// Loops while evolutions are open: a big absorb can cross two milestones at once.
        void ShowEvolve(HeroPiece p)
        {
            if (evolvePop != null && evolvePop.root) return;
            if (!p.NeedsPick || !run.units.Contains(p)) { TutorialAfterMerge(); return; }
            var def = run.deck[p.deckIdx];
            int stage = p.picks.Count, form = stage + 2;          // the form this skill belongs to
            var pop = new Popup("EVOLUTION!", 1020, 1360, false);
            evolvePop = pop;
            var body = pop.body;

            // before -> after
            var stageBox = UI.Panel(body, "panel_inset", false, "stage").TC(0, 10, 940, 430);
            int pxA = Art.Unit(def.Sprite(form - 1)).iconPx, pxB = Art.Unit(def.Sprite(form)).iconPx;
            float zoom = Mathf.Max(3, Mathf.FloorToInt(410f / Mathf.Max(pxA, pxB)));   // same pixel size on both sides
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
                var row = UI.Btn(body, sk.Active ? "card_epic" : "card_rare", null, () =>
                {
                    if (!p.NeedsPick || p.picks.Count != stage) return;
                    run.Pick(p, c);
                    Sfx.Play("card_pick");
                    evolvePop = null;
                    pop.Close();
                    Fx.Play("buff_up", p.pos + new Vector2(0, 0.7f), 1.2f);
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
            UI.Img(t, Art.Skill(sk.id)).TL(x, y + 10, 160, 160);
            var n = UI.Label(t, sk.name, 4, Pal.Yellow, TextAnchor.UpperLeft, true, true); n.wrap = false; n.TL(x + 184, y, w - 184, 56);
            var k = UI.Label(t, sk.Kind, 2, sk.Active ? Pal.Cyan : sk.kind == "ATTACK" ? Pal.Orange : Pal.Green, TextAnchor.UpperLeft, true, true); k.wrap = false; k.TL(x + 184, y + 56, w - 184, 34);
            UI.Label(t, sk.desc, 3, Color.white, TextAnchor.UpperLeft, false, true).TL(x + 184, y + 92, w - 184, 150);
        }

        /// Tap on a hero: stats, chosen skills and what the next evolution offers.
        void ShowUnit(HeroPiece p)
        {
            var def = run.deck[p.deckIdx]; var sv = run.deckSave[p.deckIdx];
            float m = Db.LevelMult(Mathf.Max(1, sv.level)) * Db.StarMult(sv.star) * Db.UnitMult(p.level);
            var chosen = run.SkillsOf(p);
            int next = p.Form <= 3 ? Db.EvolveLevel[p.Form - 1] : 0;
            float h = 420 + chosen.Count * 262 + (next > 0 ? 150 : 0) + 130;
            var pop = new Popup(def.name + " " + def.title, 1000, h);
            MetaUi.FitTitle(pop);
            var body = pop.body;
            var well = UI.Panel(body, "panel_inset", false, "well").TL(0, 10, 340, 340);
            string spr = def.Sprite(p.Form);
            MetaUi.Portrait(well.transform, spr, 320f, true).Pin(0.5f, 0f, 0f, 14f);
            int need = p.level < Db.MaxLevel ? Db.XpFor(p.level + 1) - p.xp : 0;
            UI.Label(body, "Lv " + p.level + "  " + def.forms[p.Form - 1], 4, Pal.Yellow, TextAnchor.MiddleLeft, true, true).TL(364, 14, 570, 60);
            UI.Label(body, "<#7fd0f0>" + def.traitName + ":</> " + def.traitDesc, 2, Pal.Light, TextAnchor.UpperLeft, false, true).TL(364, 78, 570, 86);
            string[] sn = { "ATK", "HP", "Range" };
            string[] vs = { UI.Num(Mathf.RoundToInt(def.atk * m)), UI.Num(Mathf.RoundToInt(def.hp * m)), def.melee ? "Melee" : def.range.ToString("0.#") };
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
            if (next > 0)
            {
                var o = run.PickOptions(p);
                UI.Label(body, "Next level: " + need + " XP.  Evolves at Lv " + next + ":  " + o[0].name + "  or  " + o[1].name, 3, Pal.Green, TextAnchor.MiddleCenter, true, true).TL(0, y, 940, 110);
            }
        }
    }
}
