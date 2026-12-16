using System;
using System.IO;
using UnityEditor;
using UnityEditor.SceneManagement;
using UnityEngine;
using Qin.MotionLab;

public static class MotionExport
{
    public static void Save()
    {
        const string name="Assets/UI Motion.unity";
        if (!File.Exists(".motion-preview") || File.Exists(name))
            throw new InvalidOperationException("Use a fresh motion preview receiver.");
        var scene=EditorSceneManager.NewScene(NewSceneSetup.EmptyScene,NewSceneMode.Single);
        if (!EditorApplication.ExecuteMenuItem("Tools/Qin/Create UI motion gallery") ||
            !UnityEngine.Object.FindFirstObjectByType<MotionGallery>() || !EditorSceneManager.SaveScene(scene,name))
            throw new InvalidOperationException("Gallery setup failed.");
        EditorBuildSettings.scenes=new[]{new EditorBuildSettingsScene(name,true)};
        AssetDatabase.SaveAssets();
    }
}
