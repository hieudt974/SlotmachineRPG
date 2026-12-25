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
            var icon = AssetDatabase.LoadAssetAtPath<Texture2D>("Assets/AppIcon/icon.png");      // drawn by ArtSource/toon/build_icon.py
            if (icon) PlayerSettings.SetIcons(android, new[] { icon }, IconKind.Any);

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
}
