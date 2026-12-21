using System;
using System.Collections;
using NUnit.Framework;
using Qin.Lighting2D;
using UnityEditor;
using UnityEditor.SceneManagement;
using UnityEngine;
using UnityEngine.Rendering;
using UnityEngine.Rendering.Universal;
using UnityEngine.SceneManagement;
using UnityEngine.TestTools;
using UnityEngine.Tilemaps;
using Object = UnityEngine.Object;

public sealed partial class CommonShaderCases
{
    private string _folder;
    private Shader _shader;

    [UnitySetUp]
    public IEnumerator CreateReceiver()
    {
        string _tag = Environment.GetEnvironmentVariable("UNITY_TEST_ASSET_TAG");
        Assert.That(_tag, Does.StartWith("UnityTest_"));
        _folder = "Assets/" + _tag;
        _shader = AssetDatabase.LoadAssetAtPath<Shader>(_folder + "/CommonShader/CommonShader.shader");
        Assert.That(_shader, Is.Not.Null);
        Assert.That(ShaderUtil.ShaderHasError(_shader), Is.False);
        Assert.That(SystemInfo.graphicsDeviceType, Is.Not.EqualTo(GraphicsDeviceType.Null));
        Assert.That(QualitySettings.activeColorSpace, Is.EqualTo(ColorSpace.Linear));
        UniversalRenderPipelineAsset _pipeline = AssetDatabase.LoadAssetAtPath<UniversalRenderPipelineAsset>(_folder + "/Pipeline.asset");
        if (!_pipeline)
        {
            Renderer2DData _data = ScriptableObject.CreateInstance<Renderer2DData>();
            AssetDatabase.CreateAsset(_data, _folder + "/Renderer.asset");
            _pipeline = UniversalRenderPipelineAsset.Create(_data);
            _pipeline.supportsHDR = true;
            _pipeline.msaaSampleCount = 1;
            AssetDatabase.CreateAsset(_pipeline, _folder + "/Pipeline.asset");
        }
        Renderer2DData _renderer = AssetDatabase.LoadAssetAtPath<Renderer2DData>(_folder + "/Renderer.asset");
        SerializedObject _settings = new SerializedObject(_renderer);
        _settings.FindProperty("m_PostProcessData").objectReferenceValue = AssetDatabase.LoadAssetAtPath<PostProcessData>("Packages/com.unity.render-pipelines.universal/Runtime/Data/PostProcessData.asset");
        Assert.That(_settings.FindProperty("m_PostProcessData").objectReferenceValue, Is.Not.Null);
        _settings.FindProperty("m_LightRenderTextureScale").floatValue = 1;
        if (_settings.ApplyModifiedPropertiesWithoutUndo()) _renderer.SetDirty();
        GraphicsSettings.defaultRenderPipeline = _pipeline;
        QualitySettings.renderPipeline = _pipeline;
        AssetDatabase.SaveAssets();
        EditorSceneManager.NewScene(NewSceneSetup.EmptyScene, NewSceneMode.Single);
        ShaderUtil.allowAsyncCompilation = false;
        yield return null;
    }

    [Test]
    public void MigrateAndReopen()
    {
        string _materialPath = _folder + "/CommonShader/CommonShader.mat";
        if (AssetDatabase.LoadAssetAtPath<Material>(_materialPath)) Assert.That(AssetDatabase.DeleteAsset(_materialPath));
        string _world = _folder + "/World";
        if (!AssetDatabase.IsValidFolder(_world)) AssetDatabase.CreateFolder(_folder, "World");
        string _scenePath = _world + "/World.unity";
        string _prefabPath = _world + "/World.prefab";
        Material _original = AssetDatabase.LoadAssetAtPath<Material>("Packages/com.unity.render-pipelines.universal/Runtime/Materials/Sprite-Lit-Default.mat");
        Assert.That(_original, Is.Not.Null);
        Material _custom = new Material(_original);
        AssetDatabase.CreateAsset(_custom, _world + "/Special.mat");
        string _artPath = _world + "/Artwork.mat";
        Material _artwork = new Material(_original) { renderQueue = 3021 };
        _artwork.SetColor("_Color", Color.cyan);
        Texture2D _mask = new Texture2D(2, 2);
        AssetDatabase.CreateAsset(_mask, _world + "/Mask.asset");
        _artwork.SetTexture("_MaskTex", _mask);
        AssetDatabase.CreateAsset(_artwork, _artPath);
        string _artGuid = AssetDatabase.AssetPathToGUID(_artPath);
        GameObject _root = new GameObject("World");
        SpriteRenderer _sprite = _root.AddComponent<SpriteRenderer>();
        _sprite.sharedMaterial = _original;
        GameObject _special = new GameObject("Special");
        _special.transform.SetParent(_root.transform);
        _special.AddComponent<SpriteRenderer>().sharedMaterial = _custom;
        GameObject _painted = new GameObject("Painted");
        _painted.transform.SetParent(_root.transform);
        _painted.AddComponent<SpriteRenderer>().sharedMaterial = _artwork;
        _sprite.flipX = true;
        _sprite.sortingOrder = 7;
        GameObject _tiles = new GameObject("Tiles", typeof(Tilemap), typeof(TilemapRenderer));
        _tiles.transform.SetParent(_root.transform);
        _tiles.GetComponent<TilemapRenderer>().sharedMaterial = _original;
        _tiles.SetActive(false);
        GameObject _hud = new GameObject("HUD", typeof(Canvas));
        _hud.transform.SetParent(_root.transform);
        _hud.AddComponent<SpriteRenderer>().sharedMaterial = _original;
        GameObject _mesh = new GameObject("Mesh");
        _mesh.transform.SetParent(_root.transform);
        _mesh.AddComponent<MeshRenderer>().sharedMaterial = _original;
        Assert.That(PrefabUtility.SaveAsPrefabAsset(_root, _prefabPath), Is.Not.Null);
        Assert.That(EditorSceneManager.SaveScene(SceneManager.GetActiveScene(), _scenePath));
        Environment.SetEnvironmentVariable("QIN_COMMON_2D_ROOTS", _world);
        Environment.SetEnvironmentVariable("QIN_COMMON_2D_LIGHTS", null);
        Environment.SetEnvironmentVariable("QIN_COMMON_2D_MATERIALS", _artPath);
        CommonShaderSetup.Install();
        Material _shared = AssetDatabase.LoadAssetAtPath<Material>(_folder + "/CommonShader/CommonShader.mat");
        Assert.That(_shared.shader, Is.EqualTo(_shader));
        Assert.That(_shared.GetFloat("_ReceiveLights"), Is.Zero);
        string _guid = AssetDatabase.AssetPathToGUID(_prefabPath);
        Environment.SetEnvironmentVariable("QIN_COMMON_2D_LIGHTS", "1");
        CommonShaderSetup.Install();
        Assert.That(_shared.GetFloat("_ReceiveLights"), Is.EqualTo(1));
        Assert.That(AssetDatabase.AssetPathToGUID(_prefabPath), Is.EqualTo(_guid));
        AssetDatabase.ImportAsset(_artPath, ImportAssetOptions.ForceUpdate);
        _artwork = AssetDatabase.LoadAssetAtPath<Material>(_artPath);
        Assert.That(AssetDatabase.AssetPathToGUID(_artPath), Is.EqualTo(_artGuid));
        Assert.That(_artwork.shader, Is.EqualTo(_shader));
        Assert.That(_artwork.GetColor("_Color"), Is.EqualTo(Color.cyan));
        Assert.That(_artwork.GetTexture("_MaskTex"), Is.EqualTo(_mask));
        Assert.That(_artwork.GetFloat("_UseMaskMap"), Is.EqualTo(1));
        Assert.That(_artwork.renderQueue, Is.EqualTo(3021));
        GameObject _saved = EditorSceneManager.OpenScene(_scenePath).GetRootGameObjects()[0];
        foreach (GameObject _owner in new[] { _saved, AssetDatabase.LoadAssetAtPath<GameObject>(_prefabPath) })
        {
            SpriteRenderer _renderer = _owner.GetComponent<SpriteRenderer>();
            Assert.That(_renderer.sharedMaterial, Is.EqualTo(_shared));
            Assert.That(_owner.transform.Find("Special").GetComponent<SpriteRenderer>().sharedMaterial, Is.EqualTo(_custom));
            Assert.That(_owner.transform.Find("Painted").GetComponent<SpriteRenderer>().sharedMaterial, Is.EqualTo(_artwork));
            Assert.That(_renderer.flipX && _renderer.sortingOrder == 7);
            Assert.That(_owner.GetComponentInChildren<TilemapRenderer>(true).sharedMaterial, Is.EqualTo(_shared));
            Assert.That(_owner.transform.Find("HUD").GetComponent<SpriteRenderer>().sharedMaterial, Is.EqualTo(_original));
            Assert.That(_owner.GetComponentInChildren<MeshRenderer>().sharedMaterial, Is.EqualTo(_original));
        }
        Assert.Throws<ArgumentException>(() => CommonShader2D.BindNew(_saved.GetComponentInChildren<MeshRenderer>(), _shared));
        Assert.Throws<ArgumentException>(() => CommonShader2D.BindNew(_saved.transform.Find("HUD").GetComponent<SpriteRenderer>(), _shared));
        CheckMapGenerator();
        SpriteRenderer _newSprite = ObjectFactory.AddComponent<SpriteRenderer>(new GameObject("New sprite"));
        Assert.That(_newSprite.sharedMaterial, Is.EqualTo(_shared));
    }

    private void CheckMapGenerator()
    {
        string _source = _folder + "/Input.png";
        // Keep the flat control more than three texels from the transition.
        Texture2D _art = new Texture2D(7, 9, TextureFormat.RGBA32, false, true);
        for (int _y = 0; _y < 9; _y++)
        for (int _x = 0; _x < 7; _x++)
            _art.SetPixel(_x, _y, _y < 4 ? Color.white : Color.black);
        byte[] _input = _art.EncodeToPNG();
        Object.DestroyImmediate(_art);
        System.IO.File.WriteAllBytes(_source, _input);
        AssetDatabase.ImportAsset(_source, ImportAssetOptions.ForceSynchronousImport);
        byte[] _meta = System.IO.File.ReadAllBytes(_source + ".meta");
        string[] _first = CommonMapGenerator.Generate(_source);
        string[] _next = CommonMapGenerator.Generate(_source);
        CollectionAssert.AreEqual(_input, System.IO.File.ReadAllBytes(_source));
        CollectionAssert.AreEqual(_meta, System.IO.File.ReadAllBytes(_source + ".meta"));
        Assert.That(_first.Length, Is.EqualTo(3));
        for (int _i = 0; _i < 3; _i++)
        {
            Assert.That(_next[_i], Is.Not.EqualTo(_first[_i]));
            TextureImporter _settings = (TextureImporter)AssetImporter.GetAtPath(_first[_i]);
            Assert.That(_settings.textureType, Is.EqualTo(_i == 0 ? TextureImporterType.NormalMap : TextureImporterType.Default));
            Assert.That(_settings.sRGBTexture, Is.False);
            Texture2D _result = AssetDatabase.LoadAssetAtPath<Texture2D>(_first[_i]);
            Assert.That(_result.width, Is.EqualTo(7));
            Assert.That(_result.height, Is.EqualTo(9));
            Texture2D _png = new Texture2D(2, 2, TextureFormat.RGBA32, false, true);
            Assert.That(_png.LoadImage(System.IO.File.ReadAllBytes(_first[_i])));
            Assert.That(_png.GetPixel(3, 3).g, Is.GreaterThan(0.8f));
            Assert.That(_png.GetPixel(3, 8).g, Is.LessThan(0.6f));
            Object.DestroyImmediate(_png);
        }
        Debug.Log("Common map generation preserved source, imports and three existing maps.");
    }

    [UnityTest, Timeout(900000)]
    public IEnumerator LightAndMapControls()
    {
        Material _material = new Material(_shader);
        Texture2D _art = new Texture2D(8, 2, TextureFormat.RGBA32, false, true) { filterMode = FilterMode.Point, wrapMode = TextureWrapMode.Clamp };
        Color _clear = new Color(1, 1, 1, 0);
        Color _mid = new Color(0.5f, 0.5f, 0.5f, 1);
        Color[] _row = { _clear, _mid, Color.white, _mid, Color.black, Color.white, _mid, _clear };
        for (int _y = 0; _y < 2; ++_y) _art.SetPixels(0, _y, 8, 1, _row);
        _art.Apply();
        Sprite _sprite = Sprite.Create(_art, new Rect(0, 0, 8, 2), Vector2.one * 0.5f, 4, 0, SpriteMeshType.FullRect);
        Texture2D _paint = new Texture2D(8, 2, TextureFormat.RGBA32, false, true);
        _paint.SetPixels(new Color[16]);
        _paint.Apply();
        SecondarySpriteTexture[] _secondary = { new SecondarySpriteTexture { name = "_MaskTex", texture = _paint } };
        Sprite _masked = Sprite.Create(_art, new Rect(0, 0, 8, 2), Vector2.one * 0.5f, 4, 0, SpriteMeshType.FullRect, Vector4.zero, false, _secondary);
        SpriteRenderer _world = new GameObject("Actor").AddComponent<SpriteRenderer>();
        _world.sprite = _sprite;
        _world.sharedMaterial = _material;
        Light2D _lamp = new GameObject("Light").AddComponent<Light2D>();
        _lamp.lightType = Light2D.LightType.Global;
        _lamp.intensity = 0.25f;
        Camera _camera = new GameObject("Capture").AddComponent<Camera>();
        _camera.transform.position = Vector3.back * 10;
        _camera.orthographic = true;
        _camera.orthographicSize = 1;
        _camera.clearFlags = CameraClearFlags.SolidColor;
        _camera.backgroundColor = Color.clear;
        _camera.allowHDR = true;
        _camera.GetUniversalAdditionalCameraData().renderPostProcessing = false;
        RenderTexture _frame = new RenderTexture(64, 64, 24, RenderTextureFormat.ARGBHalf, RenderTextureReadWrite.Linear);
        Texture2D _pixels = new Texture2D(64, 64, TextureFormat.RGBAFloat, false, true);
        Texture2D _swatch = new Texture2D(1, 1, TextureFormat.RGBA32, false, true);
        RenderTexture _previous = RenderTexture.active;
        float Render(string state)
        {
            RenderPipeline.SubmitRenderRequest(_camera, new UniversalRenderPipeline.SingleCameraRequest { destination = _frame });
            RenderTexture.active = _frame;
            _pixels.ReadPixels(new Rect(0, 0, 64, 64), 0, 0);
            _pixels.Apply();
            Color _sample = _pixels.GetPixel(28, 32);
            Debug.Log($"Common pixels {state} mid={_sample:F3} bright={_pixels.GetPixel(20, 32):F3} clear={_pixels.GetPixel(4, 32):F3}");
            Assert.That(_pixels.GetPixel(4, 32).maxColorComponent, Is.LessThan(0.005f), state);
            Assert.That(_pixels.GetPixel(4, 32).a, Is.LessThan(0.005f), state);
            return _sample.r;
        }
        void Assign(string name, Color color)
        {
            _swatch.SetPixel(0, 0, color);
            _swatch.Apply();
            _material.SetTexture(name, _swatch);
            new CommonShaderGUI().ValidateMaterial(_material);
        }
        try
        {
            Assert.That(_frame.Create());
            _camera.targetTexture = _frame;
            Assert.That(_camera.GetUniversalAdditionalCameraData().scriptableRenderer.GetType().Name, Is.EqualTo("Renderer2D"));
            foreach (string _toggle in new[] { "_ReceiveLights", "_UseNormalMap", "_UseMaskMap", "_UseHDR" }) Assert.That(_material.GetFloat(_toggle), Is.Zero);
            Assert.That(Render("base"), Is.EqualTo(0.5f).Within(0.02f));
            _material.SetFloat("_ReceiveLights", 1);
            float _dim = Render("dim");
            Assert.That(_dim, Is.InRange(0.09f, 0.16f));
            _lamp.intensity = 1;
            float _lit = Render("lit");
            Assert.That(_lit, Is.EqualTo(0.5f).Within(0.02f));
            _material.SetFloat("_UseHDR", 1);
            Assert.That(Render("generated HDR"), Is.EqualTo(_lit).Within(0.01f));
            Assert.That(_pixels.GetPixel(20, 32).r, Is.GreaterThan(2.8f));
            Assign("_EmissionMap", Color.black);
            Render("black emission");
            Assert.That(_pixels.GetPixel(20, 32).r, Is.EqualTo(1).Within(0.02f));
            Assign("_EmissionMap", Color.red);
            _lamp.intensity = 0.25f;
            Assert.That(Render("red emission"), Is.EqualTo(2 + _dim).Within(0.04f));
            _world.color = new Color(1, 1, 1, 0.5f);
            Assert.That(Render("half alpha"), Is.EqualTo(1 + _dim * 0.5f).Within(0.04f));
            Assert.That(_pixels.GetPixel(28, 32).a, Is.EqualTo(0.5f).Within(0.01f));
            _world.color = Color.white;
            _material.SetFloat("_UseHDR", 0);
            _lamp.intensity = 1;
            _lamp.blendStyleIndex = 2;
            _material.SetFloat("_UseMaskMap", 1);
            float _generated = Render("generated mask");
            // Identical rows have no Y slope, even where X changes sharply.
            Assert.That(_generated, Is.Zero.Within(0.005f));
            Assert.That(_pixels.GetPixel(20, 32).r, Is.Zero.Within(0.005f));
            _art.SetPixel(3, 0, Color.white);
            _art.SetPixel(3, 1, new Color(0.25f, 0.25f, 0.25f, 1));
            _art.Apply();
            Assert.That(Render("vertical gradient"), Is.GreaterThan(0.05f));
            _art.SetPixel(3, 0, _mid);
            _art.SetPixel(3, 1, _mid);
            _art.Apply();
            Assign("_NormalMap", new Color(0.1f, 0.5f, 0.8f, 1));
            Assert.That(Render("side normal"), Is.Zero.Within(0.005f));
            Assign("_NormalMap", new Color(0.5f, 0.1f, 0.8f, 1));
            Assert.That(Render("lower edge"), Is.Zero.Within(0.005f));
            Assign("_NormalMap", new Color(0.5f, 0.9f, 0.8f, 1));
            Assert.That(Render("upper edge"), Is.EqualTo(_lit).Within(0.02f));
            Assign("_NormalMap", new Color(0.2f, 0.75f, 0.81f, 1));
            float _slope = Render("half edge");
            Assert.That(_slope, Is.EqualTo(_lit * 0.5f).Within(0.02f));
            Assign("_NormalMap", new Color(0.65f, 0.75f, 0.9f, 1));
            Assert.That(Render("same Y"), Is.EqualTo(_slope).Within(0.005f));
            _material.SetTexture("_NormalMap", null);
            Assign("_MaskTex", Color.white);
            Assert.That(Render("white mask"), Is.EqualTo(_lit).Within(0.02f));
            Assign("_MaskTex", Color.green);
            Assert.That(Render("zero red mask"), Is.LessThan(0.02f));
            _material.SetTexture("_MaskTex", null);
            CommonShader2D.RefreshMaps(_material);
            Assert.That(Render("cleared mask"), Is.EqualTo(_generated).Within(0.01f));
            Assert.That(_world.GetComponent<CommonSpriteMaps>(), Is.Null);
            CommonShader2D.BindNew(_world, _material, true);
            Assert.That(_world.GetComponents<CommonSpriteMaps>().Length, Is.EqualTo(1));
            _world.sprite = _masked;
            Assert.That(Render("sprite mask"), Is.LessThan(0.02f));
            _world.sprite = _sprite;
            Assert.That(Render("sprite swap"), Is.EqualTo(_generated).Within(0.01f));
            _material.SetFloat("_UseMaskMap", 0);
            Assign("_MaskTex", Color.white);
            Assert.That(Render("mask off"), Is.Zero.Within(0.005f));
            _material.SetTexture("_MaskTex", null);
            CommonShader2D.RefreshMaps(_material);
            _lamp.blendStyleIndex = 0;
            Assert.That(Render("ordinary light with mask off"), Is.EqualTo(_lit).Within(0.02f));
            _lamp.lightType = Light2D.LightType.Point;
            _lamp.pointLightOuterRadius = 4;
            _lamp.pointLightInnerRadius = 3;
            _lamp.transform.position = Vector3.right;
            SerializedObject _settings = new SerializedObject(_lamp);
            _settings.FindProperty("m_NormalMapQuality").intValue = (int)Light2D.NormalMapQuality.Accurate;
            _settings.FindProperty("m_NormalMapDistance").floatValue = 0.6f;
            _settings.ApplyModifiedPropertiesWithoutUndo();
            EditorApplication.QueuePlayerLoopUpdate();
            yield return null;
            yield return null;
            float _flat = Render("flat normal");
            Assert.That(_flat, Is.GreaterThan(0.05f), "The point light needs a live mesh and a valid layer.");
            _material.SetFloat("_UseNormalMap", 1);
            float _relief = Render("generated normal");
            Assert.That(Mathf.Abs(_relief - _flat), Is.GreaterThan(0.05f));
            Assign("_NormalMap", new Color(0.5f, 0.5f, 1, 1));
            Assert.That(Render("flat texture"), Is.EqualTo(_flat).Within(0.02f));
            Assign("_NormalMap", new Color(0.1f, 0.5f, 0.8f, 1));
            Assert.That(Render("painted normal"), Is.LessThan(_flat - 0.05f));
            _material.SetTexture("_NormalMap", null);
            CommonShader2D.RefreshMaps(_material);
            Assert.That(Render("cleared normal"), Is.EqualTo(_relief).Within(0.02f));
            _world.flipX = true;
            Render("flipped");
            Assert.That(Mathf.Abs(_pixels.GetPixel(35, 32).r - _relief), Is.GreaterThan(0.08f));
            _world.flipX = false;
            _material.SetFloat("_UseMaskMap", 1);
            _material.SetFloat("_UseHDR", 1);
            _material.SetTexture("_EmissionMap", null);
            CommonShader2D.RefreshMaps(_material);
            Render("all generated");
            Assert.That(_pixels.GetPixel(20, 32).r, Is.GreaterThan(1.8f));
            _material.SetFloat("_UseMaskMap", 0);
            _material.SetFloat("_UseNormalMap", 0);
            _material.SetFloat("_UseHDR", 0);
            _material.SetFloat("_ReceiveLights", 0);
            _world.color = new Color(0.5f, 1, 1, 1);
            _world.sharedMaterial = AssetDatabase.LoadAssetAtPath<Material>("Packages/com.unity.render-pipelines.universal/Runtime/Materials/Sprite-Unlit-Default.mat");
            float _reference = Render("URP tint");
            Assert.That(_reference, Is.EqualTo(_world.color.linear.r * 0.5f).Within(0.01f));
            _world.sharedMaterial = _material;
            Assert.That(Render("tint"), Is.EqualTo(_reference).Within(0.005f));
            _world.color = Color.white;
            Assert.That(Render("base restored"), Is.EqualTo(0.5f).Within(0.01f));
            Assert.That(_world.sharedMaterial, Is.SameAs(_material));
            Assert.That(ShaderUtil.ShaderHasError(_shader), Is.False);
        }
        finally
        {
            _camera.targetTexture = null;
            RenderTexture.active = _previous;
            _frame.Release();
            foreach (Object _owned in new Object[] { _camera.gameObject, _lamp.gameObject, _world.gameObject, _frame, _pixels, _swatch, _sprite, _masked, _paint, _art, _material }) Object.DestroyImmediate(_owned);
        }
    }
}
