using System.Collections.Generic;
using System.Globalization;
using System.IO;
using System.Text;
using UnityEditor;
using UnityEngine;

namespace SB.EditorTools
{
    /// Menu SlotBattler/Stats: open the CSV files, check them, and list the stats units really have in battle.
    public static class StatConfigMenu
    {
        const string Dir = "Assets/Resources/Config";
        const string OutDir = "StatsPreview";      // next to Assets, not part of the game

        [MenuItem("SlotBattler/Stats/Open config folder")]
        static void OpenFolder() => EditorUtility.RevealInFinder(Dir + "/enemies.csv");

        [MenuItem("SlotBattler/Stats/Check config and export real stats")]
        static void Export()
        {
            if (Application.isPlaying) { Debug.LogWarning("Stop the game first: the config is read when it starts."); return; }
            AssetDatabase.Refresh();
            Db.Reload();
            Write();
            Debug.Log((StatConfig.Problems.Count == 0 ? "Config: no problems." : "Config: " + StatConfig.Problems.Count + " problems, see the warnings above.")
                + " Real stats written to " + Path.GetFullPath(OutDir));
            EditorUtility.RevealInFinder(OutDir + "/real_enemies.csv");
        }

        static string N(float v) => Mathf.Round(v).ToString(CultureInfo.InvariantCulture);

        /// The numbers come from the battle itself, so they cannot drift from the game.
        static BattleSim Sim(CampDef camp, int wave, int unitLevel)
        {
            var run = new RunState(camp, new List<string>(Db.StarterDeck), 1) { wave = wave, deck = Db.Heroes.ToArray() };
            run.deckSave = new HeroSave[run.deck.Length];
            for (int i = 0; i < run.deck.Length; i++)
            {
                run.deckSave[i] = new HeroSave { id = run.deck[i].id, level = Db.RecRank[camp.index - 1] };
                run.PlaceNew(i, unitLevel);
            }
            return new BattleSim(run, true);
        }

        static void Write()
        {
            Directory.CreateDirectory(OutDir);
            var sb = new StringBuilder("camp,id,name,type,armor,hp_wave1,atk_wave1,hp_wave5,atk_wave5,hp_wave10,atk_wave10,hp_last_wave,atk_last_wave\n");
            foreach (var c in Db.Camps)
            {
                var ids = new List<string>(c.slots); ids.AddRange(c.elites); if (c.boss != null) ids.Add(c.boss);
                foreach (var id in new List<string>(ids)) if (Db.Enemy(id).splitInto != null) ids.Add(Db.Enemy(id).splitInto);
                foreach (var id in ids)
                {
                    var d = Db.Enemy(id); string armor = null; var cells = "";
                    foreach (int w in new[] { 1, 5, 10, c.waves })
                    {
                        if (w > c.waves) { cells += ",,"; continue; }
                        var u = Sim(c, w, 1).SpawnTest(d, Vector2.zero);
                        armor = N(u.Amr); cells += "," + N(u.maxHp) + "," + N(u.Atk);
                    }
                    sb.Append(c.index + "," + d.id + "," + d.name + "," + d.type + "," + armor + cells + "\n");
                }
            }
            File.WriteAllText(OutDir + "/real_enemies.csv", sb.ToString());

            // heroes at the recommended rank of the camp, 0 stars, without evolution skills
            sb = new StringBuilder("camp,rank,id,name,armor_lv1,hp_lv1,atk_lv1,hp_lv5,atk_lv5,hp_lv10,atk_lv10,hp_lv20,atk_lv20\n");
            foreach (var c in Db.Camps)
            {
                var sims = new[] { Sim(c, 1, 1), Sim(c, 1, 5), Sim(c, 1, 10), Sim(c, 1, 20) };
                for (int i = 0; i < Db.Heroes.Count; i++)
                {
                    sb.Append(c.index + "," + Db.RecRank[c.index - 1] + "," + Db.Heroes[i].id + "," + Db.Heroes[i].name + "," + N(sims[0].heroes[i].Amr));
                    foreach (var s in sims) sb.Append("," + N(s.heroes[i].maxHp) + "," + N(s.heroes[i].Atk));
                    sb.Append("\n");
                }
            }
            File.WriteAllText(OutDir + "/real_heroes.csv", sb.ToString());
        }
    }
}
