using System;
using System.Diagnostics;
using System.Globalization;
using System.IO;
using UnityEditor;
using UnityEngine;
using Debug = UnityEngine.Debug;

namespace SB.EditorTools
{
    /// Takes over Resources/Config/*.csv as soon as a file changes (balance dashboard, Excel), without a click into Unity.
    /// While the game runs, the new numbers count from the next wave on. The dashboard reads the note in Temp to show that Unity has the change.
    [InitializeOnLoad]
    public static class ConfigWatch
    {
        static readonly string[] Files = { "campaigns", "enemies", "heroes", "summons", "hitboxes", "levels", "level_rules", "stars", "shop", "waves", "wave_scale", "battle_rules", "slot_rules", "spin_rules" };
        const string Dir = "Assets/Resources/Config/", Note = "Temp/sb_config_loaded.txt", Key = "sb_config_";
        static double next;
        static string written;

        static ConfigWatch()
        {
            if (AssetDatabase.IsAssetImportWorkerProcess()) return;
            EditorApplication.update += Tick;
        }

        [MenuItem("SlotBattler/Balance dashboard")]
        static void Open()
        {
            string cmd = Path.GetFullPath("../../Tools/balance/start.cmd");
            Process.Start(new ProcessStartInfo(cmd) { UseShellExecute = true, WorkingDirectory = Path.GetDirectoryName(cmd) });
        }

        static void Tick()
        {
            if (EditorApplication.timeSinceStartup < next || EditorApplication.isCompiling || EditorApplication.isUpdating) return;
            next = EditorApplication.timeSinceStartup + 0.5;
            long last = 0; string changed = "";
            foreach (var f in Files)
            {
                string path = Dir + f + ".csv";
                if (!File.Exists(path)) continue;
                long t = File.GetLastWriteTimeUtc(path).Ticks; last = Math.Max(last, t);
                string stamp = t.ToString(CultureInfo.InvariantCulture);
                if (SessionState.GetString(Key + f, "") == stamp) continue;      // survives the domain reload of the Play button
                AssetDatabase.ImportAsset(path, ImportAssetOptions.ForceSynchronousImport);
                SessionState.SetString(Key + f, stamp); changed += " " + f + ".csv";
            }
            bool play = EditorApplication.isPlaying;
            if (changed != "" && play) { StatConfig.Reapply(); Debug.Log("Config:" + changed + " taken over, it counts from the next wave on."); }
            string note = last.ToString(CultureInfo.InvariantCulture) + (play ? " play" : " edit");
            if (note == written && changed == "") return;
            try { File.WriteAllText(Note, note); written = note; } catch (IOException) { /* the dashboard is reading it: next time */ }
        }
    }
}
