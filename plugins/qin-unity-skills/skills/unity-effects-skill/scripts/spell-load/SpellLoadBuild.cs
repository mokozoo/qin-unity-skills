using System;
using System.IO;
using UnityEditor;
using UnityEditor.Build.Reporting;
using UnityEditor.Build;
using UnityEditor.SceneManagement;
using UnityEngine;

public static class SpellLoadBuild
{
    public static void Build()
    {
        string root = Environment.GetEnvironmentVariable("QIN_SPELL_PLAYER");
        if (!Application.isBatchMode || string.IsNullOrEmpty(root) ||
            !File.Exists(".qin-spell-load") || !Path.IsPathRooted(root))
            throw new InvalidOperationException("Use the isolated spell load runner.");

        var scene = EditorSceneManager.NewScene(NewSceneSetup.EmptyScene, NewSceneMode.Single);
        new GameObject("Spell load").AddComponent<SpellLoad>();
        string path = "Assets/" + Environment.GetEnvironmentVariable("UNITY_TEST_ASSET_TAG") + "/Load.unity";
        if (!EditorSceneManager.SaveScene(scene, path)) throw new IOException(path);
        PlayerSettings.productName = "SpellLoad";
        PlayerSettings.companyName = "Qin";
        PlayerSettings.runInBackground = true;
        PlayerSettings.defaultScreenWidth = 960;
        PlayerSettings.defaultScreenHeight = 540;
        PlayerSettings.fullScreenMode = FullScreenMode.Windowed;
        bool mobile = Environment.GetEnvironmentVariable("QIN_SPELL_ANDROID") == "1";
        BuildTarget target = mobile ? BuildTarget.Android : BuildTarget.StandaloneOSX;
        if (mobile)
        {
            PlayerSettings.SetApplicationIdentifier(NamedBuildTarget.Android, "com.qin.spellload");
            PlayerSettings.SetScriptingBackend(NamedBuildTarget.Android, ScriptingImplementation.IL2CPP);
            PlayerSettings.Android.targetArchitectures = AndroidArchitecture.ARM64;
            PlayerSettings.Android.minSdkVersion = AndroidSdkVersions.AndroidApiLevel26;
            PlayerSettings.SetUseDefaultGraphicsAPIs(target, false);
            PlayerSettings.SetGraphicsAPIs(target, new[] { UnityEngine.Rendering.GraphicsDeviceType.Vulkan });
            PlayerSettings.defaultInterfaceOrientation = UIOrientation.LandscapeLeft;
            EditorUserBuildSettings.buildAppBundle = false;
        }
        string filename = mobile ? "SpellLoad.apk" : "SpellLoad.app";
        var build = BuildPipeline.BuildPlayer(new[] { path }, Path.Combine(root, filename), target, BuildOptions.None);
        if (build.summary.result != BuildResult.Succeeded) throw new InvalidOperationException("Player build failed.");
        Debug.Log("SPELL_PLAYER_READY");
    }
}
