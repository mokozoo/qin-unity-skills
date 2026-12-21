using System;
using System.Collections;
using System.IO;
using NUnit.Framework;
using Qin.Lighting2D;
using UnityEditor;
using UnityEditor.SceneManagement;
using UnityEngine;
using UnityEngine.Rendering;
using UnityEngine.Rendering.Universal;
using UnityEngine.TestTools;
using Object = UnityEngine.Object;

public sealed partial class CommonShaderCases
{
    // Coordinates in the native background, measured from the top left.
    private const int Width = 1672;
    private const int Height = 941;
    private const float Ppu = 1000f;

    private static Vector3 Position(float x, float y)
    {
        return new Vector3(x - Width * 0.5f, Height * 0.5f - y, 0) / Ppu;
    }

    private static Light2D Point(string name, Vector3 position, Color color, float intensity, float radius, float distance)
    {
        Light2D _lamp = new GameObject(name).AddComponent<Light2D>();
        _lamp.lightType = Light2D.LightType.Point;
        _lamp.transform.position = position;
        _lamp.color = color;
        _lamp.intensity = intensity;
        _lamp.blendStyleIndex = 0; // Ordinary light must remain independent of the storm mask.
        _lamp.pointLightOuterRadius = radius / Ppu;
        _lamp.pointLightInnerRadius = radius * 0.12f / Ppu;
        _lamp.falloffIntensity = 0.58f;
        SerializedObject _settings = new SerializedObject(_lamp);
        _settings.FindProperty("m_NormalMapQuality").intValue = (int)Light2D.NormalMapQuality.Accurate;
        _settings.FindProperty("m_NormalMapDistance").floatValue = distance / Ppu;
        _settings.ApplyModifiedPropertiesWithoutUndo();
        return _lamp;
    }

    private SpriteRenderer Art(string name, float width, Vector3 position, int order)
    {
        string _path = _folder + "/" + name + ".png";
        TextureImporter _import = (TextureImporter)AssetImporter.GetAtPath(_path);
        _import.textureType = TextureImporterType.Sprite;
        _import.spriteImportMode = SpriteImportMode.Single;
        _import.spritePixelsPerUnit = Ppu;
        _import.textureCompression = TextureImporterCompression.Uncompressed;
        _import.sRGBTexture = true;
        _import.alphaIsTransparency = true;
        _import.mipmapEnabled = order != 0;
        _import.npotScale = TextureImporterNPOTScale.None;
        _import.wrapMode = TextureWrapMode.Clamp;
        _import.filterMode = FilterMode.Bilinear;
        _import.SaveAndReimport();
        Sprite _art = AssetDatabase.LoadAssetAtPath<Sprite>(_path);
        Assert.That(_art.rect.size, Is.EqualTo(order == 0 ? new Vector2(Width, Height) : Vector2.one * 1254));
        SpriteRenderer _draw = new GameObject(name).AddComponent<SpriteRenderer>();
        _draw.sprite = _art;
        _draw.transform.position = position;
        _draw.transform.localScale = Vector3.one * (width / _art.rect.width);
        _draw.sortingOrder = order;
        Material _material = new Material(_shader);
        _material.SetFloat("_NormalStrength", order == 0 ? 1.7f : 1.1f);
        _material.SetFloat("_EmissionStrength", order == 0 ? 3.5f : 5f);
        _material.SetFloat("_EmissionThreshold", 0.52f);
        AssetDatabase.CreateAsset(_material, _folder + "/" + name + ".mat");
        CommonShader2D.BindNew(_draw, _material);
        return _draw;
    }

    private static Color GlassLight(bool shop, int _x, int _y, Color32 _pixel)
    {
        bool _mint = shop && _x > 185 && _x < 277 && _y > 390 && _y < 455;
        bool _gold = shop
            ? (new Vector2(_x - 1283, _y - 256).sqrMagnitude < 9900 || new Vector2((_x - 1519) / 46f, (_y - 396) / 43f).sqrMagnitude < 1)
            : _x > 1040 && _x < 1180 && _y > 635 && _y < 737;
        float _coverage = _mint ? Mathf.InverseLerp(145, 225, _pixel.g) : _gold ? Mathf.InverseLerp(112, 205, _pixel.g) : 0;
        Color _light = _mint ? new Color(0.035f, 0.92f, 0.67f) : new Color(1f, 0.39f, 0.046f);
        return _light * (_coverage * _pixel.a / 255f);
    }

    // Restrict emission to glass in these two illustrations. White fur and china should reflect light.
    private Texture2D Glass(SpriteRenderer draw)
    {
        Texture2D _source = new Texture2D(2, 2);
        Assert.That(_source.LoadImage(File.ReadAllBytes(AssetDatabase.GetAssetPath(draw.sprite))));
        int _width = _source.width;
        int _height = _source.height;
        Color32[] _pixels = _source.GetPixels32();
        Object.DestroyImmediate(_source);
        for (int _i = 0; _i < _pixels.Length; ++_i)
        {
            int _x = _i % _width;
            int _y = _height - 1 - _i / _width;
            Color32 _pixel = _pixels[_i];
            _pixels[_i] = GlassLight(draw.sortingOrder == 0, _x, _y, _pixel);
            _pixels[_i].a = 255;
        }
        Texture2D _map = new Texture2D(_width, _height, TextureFormat.RGBA32, false, true) { wrapMode = TextureWrapMode.Clamp };
        _map.SetPixels32(_pixels);
        _map.Apply(false, true);
        AssetDatabase.CreateAsset(_map, _folder + "/" + draw.name + "Glass.asset");
        return _map;
    }

    private void GroundContact()
    {
        Texture2D _shade = new Texture2D(128, 32, TextureFormat.RGBA32, false);
        for (int _y = 0; _y < 32; _y++)
        for (int _x = 0; _x < 128; _x++)
        {
            Vector2 _uv = new Vector2((_x - 63.5f) / 64, (_y - 15.5f) / 16);
            _shade.SetPixel(_x, _y, new Color(0.04f, 0.03f, 0.06f, 0.75f * Mathf.Pow(Mathf.Clamp01(1 - _uv.sqrMagnitude), 2)));
        }
        _shade.Apply();
        AssetDatabase.CreateAsset(_shade, _folder + "/Contact.asset");
        Sprite _sprite = Sprite.Create(_shade, new Rect(0, 0, 128, 32), Vector2.one * 0.5f, Ppu);
        AssetDatabase.AddObjectToAsset(_sprite, _shade);
        SpriteRenderer _draw = new GameObject("Contact").AddComponent<SpriteRenderer>();
        _draw.sprite = _sprite;
        _draw.transform.position = Position(567, 813);
        _draw.transform.localScale = new Vector3(2f, 1.4f, 1);
        _draw.sortingOrder = 1;
        Material _material = new Material(_shader);
        AssetDatabase.CreateAsset(_material, _folder + "/Contact.mat");
        CommonShader2D.BindNew(_draw, _material);
    }

    private static (float PathRed, float BellGreen, float GlowGreen, float LampRed, float FurRed) Frame(Camera camera, string name, bool export = false, Action<Texture2D> probe = null)
    {
        RenderTexture _frame = camera.targetTexture;
        Assert.That(_frame && _frame.IsCreated(), Is.True);
        Texture2D _raw = new Texture2D(Width, Height, TextureFormat.RGBAFloat, false, true);
        Texture2D _display = new Texture2D(Width, Height, TextureFormat.RGB24, false);
        RenderTexture _previous = RenderTexture.active;
        try
        {
            RenderPipeline.SubmitRenderRequest(camera, new UniversalRenderPipeline.SingleCameraRequest { destination = _frame });
            RenderTexture.active = _frame;
            _raw.ReadPixels(new Rect(0, 0, Width, Height), 0, 0);
            Color Pixel(int x, int y) => _raw.GetPixel(x, Height - 1 - y);
            probe?.Invoke(_raw);
            if (export)
            {
                Color[] _pixels = _raw.GetPixels();
                Color32[] _encoded = new Color32[_pixels.Length];
                for (int _i = 0; _i < _encoded.Length; ++_i) _encoded[_i] = _pixels[_i].gamma;
                _display.SetPixels32(_encoded);
                _display.Apply();
                string _out = Environment.GetEnvironmentVariable("UNITY_TASK_RUN");
                // Preserve faint surface shading in the two isolated views.
                bool _thin = name.StartsWith("lab/mask-0-", StringComparison.Ordinal)
                    || name.StartsWith("lab/hdr-0-", StringComparison.Ordinal);
                int _quality = _thin ? 93 : name.StartsWith("lab/", StringComparison.Ordinal) ? 83 : 96;
                if (name.StartsWith("storm/", StringComparison.Ordinal))
                {
                    Directory.CreateDirectory(Path.Combine(_out, "storm"));
                    File.WriteAllBytes(Path.Combine(_out, name + ".png"), _display.EncodeToPNG());
                }
                else File.WriteAllBytes(Path.Combine(_out, name + ".jpg"), _display.EncodeToJPG(_quality));
            }
            Debug.Log($"Tea House {name} path={Pixel(674, 808).r:F4} bell={Pixel(231, 420).g:F4} halo={Pixel(278, 427).g:F4} lamp={Pixel(664, 694).r:F4} fur={Pixel(573, 625).r:F4}");
            return (Pixel(674, 808).r, Pixel(231, 420).g, Pixel(278, 427).g, Pixel(664, 694).r, Pixel(573, 625).r);
        }
        finally
        {
            RenderTexture.active = _previous;
            Object.DestroyImmediate(_raw);
            Object.DestroyImmediate(_display);
        }
    }

    [UnityTest, Timeout(900000)]
    public IEnumerator LightTheTeaHouse()
    {
        SpriteRenderer _shop = Art("TeaHouse", Width, Vector3.zero, 0);
        SpriteRenderer _courier = Art("Courier", 285, Position(552, 680), 2);
        GroundContact();
        Texture2D _window = Glass(_shop);
        Texture2D _glass = Glass(_courier);
        Material[] _materials = { _shop.sharedMaterial, _courier.sharedMaterial };
        Light2D _ambient = new GameObject("Dusk").AddComponent<Light2D>();
        _ambient.lightType = Light2D.LightType.Global;
        _ambient.color = new Color(0.28f, 0.56f, 1f);
        _ambient.intensity = 0.42f;
        Color _amber = new Color(1, 0.46f, 0.14f);
        Light2D _lantern = Point("Courier lamp", Position(662, 693), _amber, 4.6f, 349, 175);
        _lantern.transform.SetParent(_courier.transform, true);
        Light2D[] _points = {
            Point("Mint bell", Position(231, 422), new Color(0.11f, 0.97f, 0.83f), 4.5f, 355, 188),
            Point("Attic", Position(1283, 256), _amber, 2.45f, 462, 225),
            Point("Paper lantern", Position(1520, 398), _amber, 5.0f, 435, 230),
            Point("Counter bounce", Position(1030, 520), new Color(1, 0.61f, 0.24f), 1.34f, 385, 220),
            _lantern
        };
        Camera _camera = new GameObject("Tea House").AddComponent<Camera>();
        _camera.transform.position = Vector3.back * 2;
        _camera.orthographic = true;
        _camera.orthographicSize = 0.5f * Height / Ppu;
        _camera.allowHDR = true;
        _camera.backgroundColor = Color.black;
        _camera.clearFlags = CameraClearFlags.SolidColor;
        UniversalAdditionalCameraData _data = _camera.GetUniversalAdditionalCameraData();
        _data.renderPostProcessing = false;
        _data.volumeLayerMask = 1;
        Volume _volume = new GameObject("Lantern glow").AddComponent<Volume>();
        _volume.isGlobal = true;
        _volume.priority = 30;
        VolumeProfile _profile = ScriptableObject.CreateInstance<VolumeProfile>();
        AssetDatabase.CreateAsset(_profile, _folder + "/Lanterns.asset");
        Bloom _bloom = _profile.Add<Bloom>();
        _bloom.threshold.Override(1.05f);
        _bloom.scatter.Override(0.75f);
        _bloom.intensity.Override(0);
        _bloom.highQualityFiltering.Override(true);
        Tonemapping _tone = _profile.Add<Tonemapping>();
        _tone.mode.Override(TonemappingMode.Neutral);
        AssetDatabase.AddObjectToAsset(_bloom, _profile);
        AssetDatabase.AddObjectToAsset(_tone, _profile);
        EditorUtility.SetDirty(_profile);
        _volume.sharedProfile = _profile;
        RenderTexture _frame = new RenderTexture(Width, Height, 24, RenderTextureFormat.ARGBHalf, RenderTextureReadWrite.Linear);
        try
        {
            Assert.That(_frame.Create());
            _camera.targetTexture = _frame;
            foreach (Light2D _point in _points) _point.enabled = false;
            EditorApplication.QueuePlayerLoopUpdate();
            yield return null;
            yield return null;
            var _base = Frame(_camera, "BaseMap", true);
            foreach (Material _material in _materials)
            {
                _material.SetFloat("_ReceiveLights", 1);
                _material.SetFloat("_UseNormalMap", 1);
            }
            var _global = Frame(_camera, "Global", true);
            foreach (Light2D _point in _points) _point.enabled = true;
            EditorApplication.QueuePlayerLoopUpdate();
            yield return null;
            yield return null;
            var _direct = Frame(_camera, "Points");
            foreach (Material _material in _materials) _material.SetFloat("_UseHDR", 1);
            var _generated = Frame(_camera, "Generated");
            _materials[0].SetTexture("_EmissionMap", _window);
            _materials[1].SetTexture("_EmissionMap", _glass);
            foreach (Material _material in _materials)
            {
                CommonShader2D.RefreshMaps(_material);
                EditorUtility.SetDirty(_material);
            }
            var _raw = Frame(_camera, "Emission");
            _data.renderPostProcessing = true;
            var _lights = Frame(_camera, "Light2D", true);
            _bloom.intensity.Override(0.56f);
            EditorUtility.SetDirty(_bloom);
            yield return null;
            var _final = Frame(_camera, "Before reload");
            Assert.That(_global.PathRed, Is.LessThan(_base.PathRed));
            Assert.That(_direct.PathRed, Is.GreaterThan(_global.PathRed + 0.1f));
            Assert.That(_generated.LampRed, Is.GreaterThan(_direct.LampRed + 1));
            Assert.That(_raw.BellGreen, Is.GreaterThan(1));
            Assert.That(_raw.FurRed, Is.EqualTo(_direct.FurRed).Within(0.01f));
            Assert.That(_raw.LampRed, Is.GreaterThan(_direct.LampRed + 1));
            Assert.That(_final.GlowGreen, Is.GreaterThan(_lights.GlowGreen + 0.02f));
            Assert.That(_final.PathRed, Is.EqualTo(_lights.PathRed).Within(0.03f));
            Assert.That(ShaderUtil.ShaderHasError(_shader), Is.False);
            _camera.targetTexture = null;
            _frame.Release();
            Object.DestroyImmediate(_frame);
            AssetDatabase.SaveAssets();
            string _path = _folder + "/TeaHouse.unity";
            Assert.That(EditorSceneManager.SaveScene(_shop.gameObject.scene, _path));
            EditorSceneManager.OpenScene(_path);
            _camera = GameObject.Find("Tea House").GetComponent<Camera>();
            _frame = new RenderTexture(Width, Height, 24, RenderTextureFormat.ARGBHalf, RenderTextureReadWrite.Linear);
            Assert.That(_frame.Create());
            _camera.targetTexture = _frame;
            Assert.That(GameObject.Find("Courier").GetComponent<SpriteRenderer>().sharedMaterial.shader, Is.EqualTo(_shader));
            Assert.That(GameObject.Find("Lantern glow").GetComponent<Volume>().sharedProfile.TryGet(out Bloom _saved), Is.True);
            Assert.That(_saved.intensity.value, Is.EqualTo(0.56f));
            Assert.That(GameObject.Find("Courier lamp").transform.parent.name, Is.EqualTo("Courier"));
            yield return null;
            yield return null;
            var _reopened = Frame(_camera, "Final", true);
            Assert.That(_reopened.GlowGreen, Is.EqualTo(_final.GlowGreen).Within(0.01f));
            Assert.That(_reopened.PathRed, Is.EqualTo(_final.PathRed).Within(0.01f));
            Assert.That(_reopened.LampRed, Is.EqualTo(_final.LampRed).Within(0.01f));
            yield return LightingLab(_camera);
        }
        finally
        {
            if (_camera) _camera.targetTexture = null;
            if (_frame)
            {
                _frame.Release();
                Object.DestroyImmediate(_frame);
            }
        }
    }
}
