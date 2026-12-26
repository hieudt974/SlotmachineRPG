using System;
using System.IO;
using System.Linq;
using UnityEditor;
using UnityEditor.Build;
using UnityEditor.Build.Reporting;
using UnityEngine;

namespace SB.EditorTools
{
    /// Batch-mode Android build for testing (Tools/dev/build_apk.ps1). Development-signed APK (Unity's debug key).
    /// Env: SB_APK_OUT = output .apk path; SB_ANDROID_SDK / SB_ANDROID_NDK / SB_ANDROID_JDK = tool folders (optional).
    public static class BuildAndroid
    {
        public static void Run()
        {
            int code = 1;
            try { code = Build() ? 0 : 1; }
            catch (Exception e) { Debug.LogError("BuildAndroid: " + e); }
            EditorApplication.Exit(code);
        }

        static void SetTool(string prop, string env)
        {
            var path = Environment.GetEnvironmentVariable(env);
            if (string.IsNullOrEmpty(path)) return;
            // UnityEditor.Android.AndroidExternalToolsSettings lives in the Android module: reach it by reflection so
            // this file still compiles where the module is missing
            var t = AppDomain.CurrentDomain.GetAssemblies().Select(a => a.GetType("UnityEditor.Android.AndroidExternalToolsSettings"))
                .FirstOrDefault(x => x != null);
            var p = t?.GetProperty(prop, System.Reflection.BindingFlags.Static | System.Reflection.BindingFlags.Public);
            if (p == null) { Debug.LogWarning("BuildAndroid: no " + prop); return; }
            p.SetValue(null, path);
            Debug.Log("BuildAndroid: " + prop + " = " + path);
        }

        /// Pictures of ArtSource/toon/build_icon.py: one for old phones and the stores, two layers for the adaptive icon (Android 8+).
        internal static void SetIcons(NamedBuildTarget android)
        {
            Texture2D Load(string n) => AssetDatabase.LoadAssetAtPath<Texture2D>("Assets/AppIcon/" + n + ".png");
            var icon = Load("icon"); var back = Load("icon_back"); var front = Load("icon_front");
            if (!icon || !back || !front) { Debug.LogWarning("BuildAndroid: icon missing in Assets/AppIcon"); return; }
            PlayerSettings.SetIcons(android, new[] { icon }, IconKind.Any);
            // the kinds are named in the Android module, which this file must not need: find them by what they ask for
            foreach (var kind in PlayerSettings.GetSupportedIconKinds(android))
            {
                var icons = PlayerSettings.GetPlatformIcons(android, kind);
                foreach (var i in icons) { if (i.maxLayerCount >= 2) i.SetTextures(back, front); else i.SetTextures(icon); }
                PlayerSettings.SetPlatformIcons(android, kind, icons);
                Debug.Log("BuildAndroid: icon " + kind + " x" + icons.Length);
            }
        }

        static bool Build()
        {
            SetTool("sdkRootPath", "SB_ANDROID_SDK");
            SetTool("ndkRootPath", "SB_ANDROID_NDK");
            SetTool("jdkRootPath", "SB_ANDROID_JDK");
            if (EditorUserBuildSettings.activeBuildTarget != BuildTarget.Android)
                EditorUserBuildSettings.SwitchActiveBuildTarget(BuildTargetGroup.Android, BuildTarget.Android);

            var android = NamedBuildTarget.Android;
            if (string.IsNullOrEmpty(PlayerSettings.GetApplicationIdentifier(android)) ||
                PlayerSettings.GetApplicationIdentifier(android).Contains("DefaultCompany"))
                PlayerSettings.SetApplicationIdentifier(android, "com.slotbattler.dev");
            PlayerSettings.Android.targetArchitectures = AndroidArchitecture.ARM64;
            EditorUserBuildSettings.buildAppBundle = false;

            var outPath = Environment.GetEnvironmentVariable("SB_APK_OUT");
            if (string.IsNullOrEmpty(outPath)) outPath = Path.GetFullPath("Builds/SlotBattler.apk");
            Directory.CreateDirectory(Path.GetDirectoryName(outPath));

            var scenes = EditorBuildSettings.scenes.Where(s => s.enabled).Select(s => s.path).ToArray();
            var report = BuildPipeline.BuildPlayer(new BuildPlayerOptions
            {
                scenes = scenes, locationPathName = outPath, target = BuildTarget.Android, options = BuildOptions.None,
            });
            var s = report.summary;
            Debug.Log($"BuildAndroid: {s.result} {s.totalSize / 1048576f:0.0} MB in {s.totalTime} -> {outPath}");
            return s.result == BuildResult.Succeeded;
        }
    }

    /// Every Android build gets the icon, also one made with the Build button of the editor.
    class IconBeforeBuild : IPreprocessBuildWithReport
    {
        public int callbackOrder => 0;
        public void OnPreprocessBuild(BuildReport report)
        {
            if (report.summary.platform == BuildTarget.Android) BuildAndroid.SetIcons(NamedBuildTarget.Android);
        }
    }
}
