using System;
using System.IO;
using UnityEditor;
using UnityEditor.SceneManagement;
using UnityEngine;
using UnityEngine.Rendering;
using UnityEngine.Rendering.Universal;
using UnityEngine.SceneManagement;

namespace Qin.Lighting2D
{
    [InitializeOnLoad]
    public static class CommonShaderSetup
    {
        private static Material _shared;
        private static Material _lit;
        private static Material _unlit;
        private static Material _builtin;

        static CommonShaderSetup()
        {
            ObjectFactory.componentWasAdded += OnComponentAdded;
        }

        private static void OnComponentAdded(Component component)
        {
            if (EditorApplication.isPlayingOrWillChangePlaymode || component is not Renderer _renderer) return;
            if (!CommonShader2D.IsWorldSurface(_renderer) || EditorUtility.IsPersistent(_renderer)) return;
            if (GraphicsSettings.currentRenderPipeline is not UniversalRenderPipelineAsset _pipeline || _pipeline.GetRenderer(-1)?.GetType().Name != "Renderer2D") return;
            if (!_shared) _shared = ResolveMaterial(false);
            if (_shared) BindDefaults(_renderer, null);
        }

        private static Material ResolveMaterial(bool create)
        {
            Shader _shader = Shader.Find(CommonShader2D.ShaderName);
            string _source = AssetDatabase.GetAssetPath(_shader);
            if (!_shader || !_source.StartsWith("Assets/", StringComparison.Ordinal) || ShaderUtil.ShaderHasError(_shader))
            {
                if (create) throw new InvalidOperationException("Import a working project copy of CommonShader.shader first.");
                return null;
            }
            string _path = Path.ChangeExtension(_source, ".mat");
            Material _material = AssetDatabase.LoadAssetAtPath<Material>(_path);
            if (!_material && create)
            {
                if (File.Exists(_path)) throw new IOException("Occupied material path: " + _path);
                AssetDatabase.CreateAsset(new Material(_shader), _path);
                _material = AssetDatabase.LoadAssetAtPath<Material>(_path);
            }
            if (!_material || _material.shader != _shader)
            {
                if (create) throw new InvalidOperationException("Resolve the material conflict at " + _path);
                return null;
            }

            const string _urp = "Packages/com.unity.render-pipelines.universal/Runtime/Materials/";
            _lit = AssetDatabase.LoadAssetAtPath<Material>(_urp + "Sprite-Lit-Default.mat");
            _unlit = AssetDatabase.LoadAssetAtPath<Material>(_urp + "Sprite-Unlit-Default.mat");
            _builtin = AssetDatabase.GetBuiltinExtraResource<Material>("Sprites-Default.mat");
            return _material;
        }

        private static bool BindDefaults(Renderer renderer, string source)
        {
            Material[] _slots = renderer.sharedMaterials;
            bool _changed = false;
            for (int _index = 0; _index < _slots.Length; ++_index)
            {
                Material _slot = _slots[_index];
                if (_slot && _slot.shader == _shared.shader) continue;
                if (_slot && _slot != _lit && _slot != _unlit && _slot != _builtin)
                {
                    if (source != null) Debug.LogWarning($"Common Shader review {source} / {renderer.name} [{_index}] uses {_slot.name}", renderer);
                    continue;
                }
                _slots[_index] = _shared;
                _changed = true;
            }
            if (_changed)
            {
                renderer.sharedMaterials = _slots;
                if (PrefabUtility.IsPartOfPrefabInstance(renderer)) PrefabUtility.RecordPrefabInstancePropertyModifications(renderer);
            }
            if (renderer is SpriteRenderer _sprite && _sprite.sharedMaterial && _sprite.sharedMaterial.shader == _shared.shader)
                _changed |= CommonShader2D.EnsureSpriteMaps(_sprite, false);
            return _changed;
        }

        private static int MigrateHierarchy(GameObject root, string source)
        {
            int _changed = 0;
            foreach (Renderer _renderer in root.GetComponentsInChildren<Renderer>(true))
            {
                if (CommonShader2D.IsWorldSurface(_renderer) && BindDefaults(_renderer, source)) ++_changed;
            }
            return _changed;
        }

        // Only for verified, exclusively world-owned materials. Preserve the asset, tint and map references.
        private static void ConvertMaterials(string paths, bool receiveLights)
        {
            if (string.IsNullOrEmpty(paths)) return;
            string[] _paths = paths.Split(';');
            Material[] _materials = new Material[_paths.Length];
            for (int _index = 0; _index < _paths.Length; ++_index)
            {
                string _path = _paths[_index];
                if (!_path.StartsWith("Assets/", StringComparison.Ordinal) || !_path.EndsWith(".mat", StringComparison.OrdinalIgnoreCase) || _path.Contains(".."))
                    throw new ArgumentException("Expected a game material asset: " + _path);
                Material _material = AssetDatabase.LoadAssetAtPath<Material>(_path);
                if (!_material || _material.isVariant || !_material.shader || (_material.shader != _shared.shader && _material.shader != _lit.shader && _material.shader != _unlit.shader && _material.shader != _builtin.shader))
                    throw new InvalidOperationException("Adapt this custom material in its owning feature: " + _path);
                if ((_material.HasProperty("_ZWrite") && _material.GetFloat("_ZWrite") != 0) || _material.IsKeywordEnabled("PIXELSNAP_ON") || _material.IsKeywordEnabled("ETC1_EXTERNAL_ALPHA"))
                    throw new InvalidOperationException("Preserve special rendering in a game-owned Common Shader variant: " + _path);
                _materials[_index] = _material;
            }
            foreach (Material _material in _materials)
            {
                if (_material.shader != _shared.shader)
                {
                    bool _wasLit = _material.shader == _lit.shader;
                    int _queue = _material.renderQueue;
                    _material.shader = _shared.shader;
                    _material.renderQueue = _queue;
                    _material.SetFloat("_ReceiveLights", _wasLit ? 1 : 0);
                    if (_material.GetTexture("_NormalMap")) _material.SetFloat("_UseNormalMap", 1);
                    if (_material.GetTexture("_MaskTex")) _material.SetFloat("_UseMaskMap", 1);
                    if (_material.GetTexture("_EmissionMap")) _material.SetFloat("_UseHDR", 1);
                    EditorUtility.SetDirty(_material);
                }
                if (receiveLights && _material.GetFloat("_ReceiveLights") < 0.5f)
                {
                    _material.SetFloat("_ReceiveLights", 1);
                    EditorUtility.SetDirty(_material);
                }
                CommonShader2D.RefreshMaps(_material);
                AssetDatabase.SaveAssetIfDirty(_material);
            }
        }

        // Called from a clean batch receiver. Project folders are explicit to exclude packages and vendor samples.
        public static void Install()
        {
            if (!Application.isBatchMode || EditorApplication.isPlayingOrWillChangePlaymode) throw new InvalidOperationException("Run Common Shader installation in an Edit Mode batch.");
            if (GraphicsSettings.currentRenderPipeline is not UniversalRenderPipelineAsset _pipeline || _pipeline.GetRenderer(-1)?.GetType().Name != "Renderer2D")
                throw new InvalidOperationException("Configure the game's URP 2D Renderer before migration.");
            string _roots = Environment.GetEnvironmentVariable("QIN_COMMON_2D_ROOTS");
            if (string.IsNullOrWhiteSpace(_roots)) throw new ArgumentException("Provide game-owned folders in QIN_COMMON_2D_ROOTS.");
            string[] _folders = _roots.Split(';');
            foreach (string _folder in _folders)
            {
                if (!_folder.StartsWith("Assets/", StringComparison.Ordinal) || _folder.Contains("..") || !AssetDatabase.IsValidFolder(_folder))
                    throw new ArgumentException("Invalid project folder: " + _folder);
            }
            _shared = ResolveMaterial(true);
            bool _receiveLights = Environment.GetEnvironmentVariable("QIN_COMMON_2D_LIGHTS") == "1";
            string _materials = Environment.GetEnvironmentVariable("QIN_COMMON_2D_MATERIALS");
            if (_receiveLights) _materials = string.IsNullOrEmpty(_materials) ? AssetDatabase.GetAssetPath(_shared) : _materials + ";" + AssetDatabase.GetAssetPath(_shared);
            ConvertMaterials(_materials, _receiveLights);

            int _changed = 0;
            foreach (string _guid in AssetDatabase.FindAssets("t:Prefab", _folders))
            {
                string _path = AssetDatabase.GUIDToAssetPath(_guid);
                if (!_path.EndsWith(".prefab", StringComparison.OrdinalIgnoreCase)) continue;
                GameObject _root = PrefabUtility.LoadPrefabContents(_path);
                try
                {
                    int _count = MigrateHierarchy(_root, _path);
                    if (_count == 0) continue;
                    PrefabUtility.SaveAsPrefabAsset(_root, _path, out bool _saved);
                    if (!_saved) throw new IOException("Could not save " + _path);
                    _changed += _count;
                }
                finally
                {
                    PrefabUtility.UnloadPrefabContents(_root);
                }
            }
            foreach (string _guid in AssetDatabase.FindAssets("t:Scene", _folders))
            {
                string _path = AssetDatabase.GUIDToAssetPath(_guid);
                Scene _scene = EditorSceneManager.OpenScene(_path, OpenSceneMode.Single);
                int _count = 0;
                foreach (GameObject _root in _scene.GetRootGameObjects()) _count += MigrateHierarchy(_root, _path);
                if (_count == 0) continue;
                if (!EditorSceneManager.SaveScene(_scene)) throw new IOException("Could not save " + _path);
                _changed += _count;
            }
            Debug.Log($"Common Shader changed {_changed} world renderers. Shared material at {AssetDatabase.GetAssetPath(_shared)}.");
        }
    }
}
