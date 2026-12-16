using System;
using System.IO;
using System.Linq;
using Qin.Spells;
using UnityEditor;
using UnityEditor.SceneManagement;
using UnityEngine;
using UnityEngine.VFX;

public static class SpellExport
{
    public static void Save()
    {
        const string path="Assets/SpellLab.unity";
        if (!File.Exists(".qin-graph-trials") || File.Exists(path))
            throw new InvalidOperationException("Use a fresh isolated spell receiver.");
        var scene=EditorSceneManager.NewScene(NewSceneSetup.EmptyScene,NewSceneMode.Single);
        if (!EditorApplication.ExecuteMenuItem("Tools/Qin/Create spell lab"))
            throw new InvalidOperationException("Gallery setup failed.");
        SpellGallery demo=UnityEngine.Object.FindFirstObjectByType<SpellGallery>();
        if (!demo || !demo.GetComponent<SpellCast>() || !demo.GetComponent<SpellStage>())
            throw new InvalidOperationException("Expected a playable lab.");
        foreach(string name in new[]{"Fountain","Motes","Embers"})
        {
            VisualEffectAsset graph=Resources.Load<VisualEffectAsset>("QinSpells/"+name+"-2");
            if (!graph) throw new InvalidOperationException("Missing "+name);
            string asset=AssetDatabase.GetAssetPath(graph);
            string[] deps=AssetDatabase.GetDependencies(asset, true);
            const string shader="Packages/com.unity.visualeffectgraph/ShaderGraph/VFXDefault.shadergraph";
            string guid=AssetDatabase.AssetPathToGUID(shader);
            bool bound=!string.IsNullOrEmpty(guid) && File.ReadLines(asset).Any(line=>
                line.Contains("shaderGraph:") && line.Contains("guid: "+guid));
            if (!deps.Any(p=>p.EndsWith("-mask.png")) || !bound)
                throw new InvalidOperationException("Missing shader or texture for "+name+" "+string.Join(",",deps));
        }
        if (!EditorSceneManager.SaveScene(scene,path))
            throw new InvalidOperationException("Cannot save preview scene.");
        EditorBuildSettings.scenes=new[]{new EditorBuildSettingsScene(path,true)};
        AssetDatabase.SaveAssets();
        Debug.Log("QIN_SPELL_LAB_SAVED");
    }
}
