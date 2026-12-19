using UnityEditor;
using UnityEditor.SceneManagement;
using UnityEngine;

namespace SB.EditorTools
{
    /// Keeps the player settings a portrait mobile game needs, and adds a few developer menu items.
    [InitializeOnLoad]
    public static class ProjectSetup
    {
        static ProjectSetup() { EditorApplication.delayCall += Apply; }

        static void Apply()
        {
            if (PlayerSettings.defaultInterfaceOrientation != UIOrientation.Portrait) PlayerSettings.defaultInterfaceOrientation = UIOrientation.Portrait;
            if (PlayerSettings.defaultScreenWidth != 540 || PlayerSettings.defaultScreenHeight != 960)
            {
                PlayerSettings.defaultScreenWidth = 540; PlayerSettings.defaultScreenHeight = 960;
            }
            if (PlayerSettings.fullScreenMode != FullScreenMode.Windowed) PlayerSettings.fullScreenMode = FullScreenMode.Windowed;
            if (!PlayerSettings.resizableWindow) PlayerSettings.resizableWindow = true;
        }

        [MenuItem("SlotBattler/Reset save (replay from start)")]
        static void ResetSave()
        {
            PlayerPrefs.DeleteKey("slotbattler_save_v1");
            PlayerPrefs.Save();
            Debug.Log("SlotBattler: save deleted. Press Play to start from the tutorial.");
        }

        [MenuItem("SlotBattler/Run balance bot (logs to Console)")]
        static void Balance()
        {
            bool p = Save.persist; Save.persist = false;
            Debug.Log("Balance bot (20 runs per camp, hero level = camp index)\n" + BalanceBot.Report(20));
            Save.persist = p;
        }
    }

    /// Batch entry point: Unity -batchmode -executeMethod SB.EditorTools.AutoTest.Run (with SB_AUTOPLAY=<output folder>).
    public static class AutoTest
    {
        public static void Run()
        {
            EditorSceneManager.OpenScene("Assets/Scenes/SampleScene.unity");
            EditorApplication.EnterPlaymode();
        }

        [InitializeOnLoadMethod]
        static void Hook()
        {
            EditorApplication.update += () =>
            {
                if (AutoPlay.Enabled && AutoPlay.Finished && Application.isBatchMode) EditorApplication.Exit(AutoPlay.Errors > 0 ? 2 : 0);
            };
        }
    }
}
