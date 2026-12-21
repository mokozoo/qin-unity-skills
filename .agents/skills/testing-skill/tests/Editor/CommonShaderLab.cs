using System;
using System.Collections;
using System.IO;
using NUnit.Framework;
using Qin.Lighting2D;
using Qin.Lighting2D.Examples;
using UnityEditor;
using UnityEngine;
using UnityEngine.Rendering;
using UnityEngine.Rendering.Universal;
using UnityEngine.TestTools;
using Object = UnityEngine.Object;

public sealed partial class CommonShaderCases
{
    private static void WriteLabMap(SpriteRenderer draw, string channel, Texture2D map)
    {
        string _folder = Path.Combine(Environment.GetEnvironmentVariable("UNITY_TASK_RUN"), "lab", "maps");
        Directory.CreateDirectory(_folder);
        string _path = Path.Combine(_folder, draw.name + channel + ".png");
        File.WriteAllBytes(_path, map.EncodeToPNG());
    }

    // Import the same bytes that readers get. Never sample the in-memory painting in the showcase.
    private Texture2D ImportLabMap(SpriteRenderer draw, string channel, bool normal = false)
    {
        string _file = draw.name + channel + ".png";
        string _path = _folder + "/" + _file;
        File.Copy(Path.Combine(Environment.GetEnvironmentVariable("UNITY_TASK_RUN"), "lab", "maps", _file), _path, true);
        AssetDatabase.ImportAsset(_path, ImportAssetOptions.ForceSynchronousImport);
        TextureImporter _import = (TextureImporter)AssetImporter.GetAtPath(_path);
        _import.textureType = normal ? TextureImporterType.NormalMap : TextureImporterType.Default;
        _import.convertToNormalmap = false;
        _import.isReadable = false;
        _import.sRGBTexture = false;
        _import.textureCompression = TextureImporterCompression.Uncompressed;
        _import.mipmapEnabled = draw.sortingOrder != 0;
        _import.npotScale = TextureImporterNPOTScale.None;
        _import.wrapMode = TextureWrapMode.Clamp;
        _import.SaveAndReimport();
        Texture2D _map = AssetDatabase.LoadAssetAtPath<Texture2D>(_path);
        Assert.That(new Vector2(_map.width, _map.height), Is.EqualTo(draw.sprite.rect.size));
        return _map;
    }

    // Draw the hot channel and its soft penumbra into the distant gap between the trees.
    private static void Fork(Color32[] pixels, float core, params Vector2[] path)
    {
        for (int _i = 1; _i < path.Length; ++_i)
        {
            Vector2 _a = path[_i - 1];
            Vector2 _b = path[_i];
            Vector2 _edge = _b - _a;
            for (int _y = (int)Mathf.Min(_a.y, _b.y) - 42; _y <= Mathf.Max(_a.y, _b.y) + 42; ++_y)
            for (int _x = (int)Mathf.Min(_a.x, _b.x) - 42; _x <= Mathf.Max(_a.x, _b.x) + 42; ++_x)
            {
                Vector2 _offset = new Vector2(_x, _y) - _a;
                float _t = Mathf.Clamp01(Vector2.Dot(_offset, _edge) / _edge.sqrMagnitude);
                float _d = (_offset - _t * _edge).magnitude;
                float _radius = core * (1 - 0.8f * (_i - 1 + _t) / (path.Length - 1));
                _radius *= Mathf.Clamp01((_y - 158) / 21f);
                float _glow = Mathf.Clamp01(_radius + 0.6f - _d) + _radius * (0.14f * Mathf.Exp(-_d / 4) + 0.036f * Mathf.Exp(-_d / 16));
                _glow *= Mathf.Clamp01((_y - 158) / 10f);
                int _p = (Height - 1 - _y) * Width + _x;
                if (_glow > pixels[_p].r / 255f) pixels[_p] = Color.white * Mathf.Clamp01(_glow);
            }
        }
    }

    // Only the moss and recessed joints in the foreground emit. Coordinates use the source's top left.
    private static Color GroundLight(int x, int y, Color32 art)
    {
        if (y < 734) return Color.black;
        float Patch(float u, float v, float w, float h)
        {
            float _t = Mathf.Clamp01(1 - new Vector2((x - u) / w, (y - v) / h).sqrMagnitude);
            return _t * _t * (3 - 2 * _t);
        }
        float _area = Patch(312, 799, 204, 60) + Patch(515, 845, 140, 43)
            + Patch(709, 823, 205, 61) + Patch(930, 868, 262, 67)
            + Patch(1205, 825, 236, 57) + Patch(1382, 786, 104, 25);
        if (_area <= 0) return Color.black;
        // Exclude the two foreground fern silhouettes in front of the path.
        _area *= Mathf.InverseLerp(172, 224, x) * Mathf.InverseLerp(0, 36, 1315 - x + (836 - y) * 3.6f);
        float _moss = Mathf.InverseLerp(21, 57, art.g - art.b) * Mathf.InverseLerp(-16, -2, art.g - art.r);
        float _crack = Mathf.InverseLerp(78, 42, art.g);
        float _light = Mathf.Max(_moss, _crack * 0.76f) * Mathf.Clamp01(_area);
        float _patches = Mathf.PerlinNoise(x * 0.021f, y * 0.044f);
        float _weight = _light * Mathf.Lerp(0.12f, 1, Mathf.InverseLerp(0.24f, 0.67f, _patches));
        return Color.Lerp(new Color(0.012f, 0.36f, 1), new Color(0.095f, 1, 0.52f), _patches) * _weight;
    }

    private static Sprite PaintLabMaps(SpriteRenderer draw)
    {
        Texture2D _source = new Texture2D(2, 2);
        Assert.That(_source.LoadImage(File.ReadAllBytes(AssetDatabase.GetAssetPath(draw.sprite))));
        int _w = _source.width;
        int _h = _source.height;
        Color32[] _art = _source.GetPixels32();
        Object.DestroyImmediate(_source);
        bool _shop = draw.sortingOrder == 0;
        var (_normals, _mask, _emission) = SurfaceMaps.Bake(_art, _w, _h, _shop ? 1 : 4);
        Color32[] _ground = _shop ? new Color32[_art.Length] : null;
        Color MaxRgb(Color a, Color b) =>
            new Color(Mathf.Max(a.r, b.r), Mathf.Max(a.g, b.g), Mathf.Max(a.b, b.b));
        for (int _p = 0; _p < _art.Length; ++_p)
        {
            int _x = _p % _w;
            int _y = _h - 1 - _p / _w;
            Color _glass = GlassLight(_shop, _x, _y, _art[_p]);
            Color _detail = _emission[_p];
            if (_shop)
            {
                _ground[_p] = GroundLight(_x, _y, _art[_p]);
                // The joints own the strongest emission on the road.
                if (_y > 745 && _x > 240 && _x < 1380) _detail *= 0.26f;
                _detail = MaxRgb(_detail, _ground[_p]);
            }
            _emission[_p] = MaxRgb(_detail, _glass * (_shop ? 0.54f : 0.84f));
        }
        if (_shop)
        {
            Color32[] _strike = new Color32[_mask.Length];
            Fork(_strike, 2.15f, new(520, 150), new(516, 165), new(517, 171), new(510, 178), new(517, 190), new(503, 199), new(499, 209), new(493, 209),
                new(476, 224), new(482, 232), new(480, 245), new(466, 262), new(468, 265), new(459, 280),
                new(477, 267), new(475, 284), new(469, 288), new(471, 297), new(477, 310), new(452, 337), new(454, 340),
                new(444, 352), new(457, 345), new(443, 362), new(444, 370), new(431, 392), new(433, 404), new(419, 411), new(410, 426));
            Fork(_strike, 0.9f, new(476, 224), new(453, 231), new(434, 257), new(416, 260), new(393, 284), new(377, 289), new(367, 316));
            Fork(_strike, 1.1f, new(471, 297), new(503, 310), new(518, 335), new(539, 344), new(542, 368), new(567, 392));
            Fork(_strike, 0.65f, new(518, 335), new(514, 355), new(501, 373), new(504, 396));
            Fork(_strike, 0.62f, new(503, 199), new(525, 205), new(526, 212), new(542, 215), new(560, 237), new(579, 239));
            Fork(_strike, 0.55f, new(416, 260), new(391, 257), new(384, 262), new(365, 261), new(334, 278));
            Fork(_strike, 0.52f, new(452, 337), new(442, 338), new(428, 353), new(414, 359), new(403, 384));
            // The bolt and all colored rims use the same three additive mask channels.
            for (int _p = 0; _p < _mask.Length; ++_p)
                _mask[_p] = MaxRgb(_mask[_p], new Color(0.48f, 0.71f, 1f) * (_strike[_p].r / 255f));
        }
        Texture2D _map = new Texture2D(_w, _h, TextureFormat.RGB24, false, true);
        _map.SetPixels32(_normals);
        WriteLabMap(draw, "Normal", _map);
        _map.SetPixels32(_mask);
        WriteLabMap(draw, "Mask", _map);
        _map.SetPixels32(_emission);
        WriteLabMap(draw, "Emission", _map);
        if (_shop)
        {
            _map.SetPixels32(_ground);
            WriteLabMap(draw, "Ground", _map);
        }
        Object.DestroyImmediate(_map);

        // Keep only coverage and UVs. A neutral receiver reveals normals without painted colors.
        for (int _i = 0; _i < _art.Length; ++_i)
            _art[_i] = new Color32(60, 60, 60, _art[_i].a);
        Texture2D _coverage = new Texture2D(_w, _h, TextureFormat.RGBA32, !_shop, true);
        _coverage.wrapMode = TextureWrapMode.Clamp;
        _coverage.SetPixels32(_art);
        _coverage.Apply();
        return Sprite.Create(_coverage, new Rect(0, 0, _w, _h), Vector2.one * 0.5f, Ppu, 0, SpriteMeshType.FullRect);
    }

    [UnityTest, Timeout(180000)]
    public IEnumerator StormPlayback()
    {
        yield return new EnterPlayMode();
        GameObject _owner = new GameObject("Storm clock");
        _owner.SetActive(false);
        Light2D _flash = _owner.AddComponent<Light2D>();
        _flash.blendStyleIndex = 3;
        _flash.lightType = Light2D.LightType.Global;
        StormLight _storm = _owner.AddComponent<StormLight>();
        Light2D AddChannel(string name, int slot)
        {
            GameObject _item = new GameObject(name);
            _item.transform.SetParent(_owner.transform, false);
            Light2D _light = _item.AddComponent<Light2D>();
            _light.blendStyleIndex = slot;
            return _light;
        }
        _storm.greenChannel = AddChannel("Green", 1);
        _storm.blueChannel = AddChannel("Blue", 2);
        void CheckChannels()
        {
            Assert.That(_storm.greenChannel.intensity, Is.EqualTo(_flash.intensity));
            Assert.That(_storm.blueChannel.intensity, Is.EqualTo(_flash.intensity));
        }
        _owner.SetActive(true);
        yield return null;
        float _initial = _flash.intensity;
        CheckChannels();
        _storm.Trigger();
        float _peak = 0;
        float _end = Time.time + StormLight.Duration + 0.2f;
        while (Time.time < _end)
        {
            yield return null;
            CheckChannels();
            _peak = Mathf.Max(_peak, _flash.intensity);
        }
        float _rest = _flash.intensity;
        CheckChannels();
        _storm.Trigger();
        yield return null;
        _storm.enabled = false;
        float _disabled = _flash.intensity;
        CheckChannels();
        Debug.Log($"Lab storm clock initial={_initial:F3} peak={_peak:F3} rest={_rest:F3} disabled={_disabled:F3}");
        Object.Destroy(_owner);
        yield return new ExitPlayMode();
        Assert.That(_initial, Is.Zero);
        Assert.That(_peak, Is.GreaterThan(0).And.LessThanOrEqualTo(StormLight.Peak));
        Assert.That(_rest, Is.Zero);
        Assert.That(_disabled, Is.Zero);
    }

    // Only the teaching renderer changes. Preserve every original blend style for later tests.
    private Action UseRgbMask()
    {
        Renderer2DData _renderer = AssetDatabase.LoadAssetAtPath<Renderer2DData>(_folder + "/Renderer.asset");
        SerializedObject _settings = new SerializedObject(_renderer);
        SerializedProperty _styles = _settings.FindProperty("m_LightBlendStyles");
        int[] _filters = new int[3];
        int[] _blends = new int[3];
        int[] _slots = { 3, 1, 2 };
        void SetStyles(bool restore)
        {
            _settings.Update();
            for (int _i = 0; _i < _slots.Length; ++_i)
            {
                SerializedProperty _style = _styles.GetArrayElementAtIndex(_slots[_i]);
                SerializedProperty _filter = _style.FindPropertyRelative("maskTextureChannel");
                SerializedProperty _blend = _style.FindPropertyRelative("blendMode");
                if (!restore)
                {
                    _filters[_i] = _filter.intValue;
                    _blends[_i] = _blend.intValue;
                }
                // URP 17.7 uses None, R, G, B in order and Additive = 0.
                _filter.intValue = restore ? _filters[_i] : _i + 1;
                _blend.intValue = restore ? _blends[_i] : 0;
            }
            if (_settings.ApplyModifiedPropertiesWithoutUndo()) _renderer.SetDirty();
        }
        SetStyles(false);
        return () => SetStyles(true);
    }

    private static void CheckCoverage(Texture2D frame, string view)
    {
        // Coordinates use the source's top left. Each patch needs a visible contribution.
        var _patches = new (string name, int x, int y, int width, int height)[] {
            ("leaves", 160, 12, 485, 170), ("bell", 184, 377, 94, 88),
            ("sign", 605, 290, 150, 165), ("roof", 1020, 28, 354, 124),
            ("attic", 1190, 164, 180, 140), ("awning", 811, 370, 363, 85),
            ("cups", 965, 463, 135, 50), ("pot", 999, 533, 94, 64),
            ("cat", 1096, 560, 80, 42), ("door", 1320, 393, 132, 194),
            ("paper lamp", 1470, 338, 109, 123), ("flowers", 1502, 490, 119, 156),
            ("paving", 812, 764, 310, 120), ("mushrooms", 114, 835, 113, 80),
            ("fox", 518, 546, 99, 98), ("scarf", 426, 618, 110, 69),
            ("bag", 507, 689, 70, 69), ("lantern", 644, 653, 35, 68),
            ("boots", 501, 753, 143, 68)
        };
        float _min = 1;
        foreach (var _patch in _patches)
        {
            int _lit = 0;
            int _colored = 0;
            for (int _y = _patch.y; _y < _patch.y + _patch.height; ++_y)
            for (int _x = _patch.x; _x < _patch.x + _patch.width; ++_x)
            {
                Color _pixel = frame.GetPixel(_x, Height - 1 - _y);
                if (_pixel.maxColorComponent > 0.012f) ++_lit;
                if (_pixel.maxColorComponent - Mathf.Min(_pixel.r, Mathf.Min(_pixel.g, _pixel.b)) > 0.015f)
                    ++_colored;
            }
            if (view != "Normal")
                Assert.That(_colored, Is.GreaterThan(_patch.width * _patch.height / 200), $"{view} lacks color on {_patch.name}");
            float _ratio = (float)_lit / (_patch.width * _patch.height);
            _min = Mathf.Min(_min, _ratio);
            Assert.That(_ratio, Is.GreaterThan(0.005f), $"{view} missing on {_patch.name}");
        }
        Debug.Log($"Lab coverage {view} patches={_patches.Length} minimum={_min:F5}");
    }

    private IEnumerator LightingLab(Camera camera)
    {
        Material[] _surfaces = new Material[2];
        string[] _names = { "TeaHouse", "Courier" };
        Volume _volume = GameObject.Find("Lantern glow").GetComponent<Volume>();
        Assert.That(_volume.profile.TryGet(out Bloom _bloom));
        UniversalAdditionalCameraData _data = camera.GetUniversalAdditionalCameraData();
        Light2D _ambient = GameObject.Find("Dusk").GetComponent<Light2D>();
        Light2D[] _lamps = Object.FindObjectsByType<Light2D>(FindObjectsSortMode.None);
        SpriteRenderer _contact = GameObject.Find("Contact").GetComponent<SpriteRenderer>();
        SpriteRenderer[] _draws = Array.ConvertAll(_names, name => GameObject.Find(name).GetComponent<SpriteRenderer>());
        Sprite[] _art = Array.ConvertAll(_draws, draw => draw.sprite);
        Sprite[] _receivers = new Sprite[_draws.Length];
        Action _restore = UseRgbMask();
        try
        {
            for (int _i = 0; _i < _names.Length; ++_i)
            {
                SpriteRenderer _draw = _draws[_i];
                _receivers[_i] = PaintLabMaps(_draw);
                Material _mat = Object.Instantiate(_draw.sharedMaterial);
                _surfaces[_i] = _mat;
                _mat.SetTexture("_NormalMap", ImportLabMap(_draw, "Normal", true));
                _mat.SetTexture("_MaskTex", ImportLabMap(_draw, "Mask"));
                _mat.SetTexture("_EmissionMap", ImportLabMap(_draw, "Emission"));
                // Import the optional ground-only example too, without replacing the full emission map.
                if (_draw.sortingOrder == 0) ImportLabMap(_draw, "Ground");
                CommonShader2D.RefreshMaps(_mat);
                Assert.That(_mat.GetVector("_AssignedMaps"), Is.EqualTo(new Vector4(1, 1, 1, 0)));
                CommonShader2D.BindNew(_draw, _mat);
                _mat.SetFloat("_UseMaskMap", 0);
            }
            void SetBoth(string key, float value)
            {
                foreach (Material _mat in _surfaces) _mat.SetFloat(key, value);
            }
            foreach (Light2D _lamp in _lamps) _lamp.enabled = false;
            _contact.enabled = false;
            _bloom.intensity.Override(0);
            _data.renderPostProcessing = false;
            SetBoth("_UseNormalMap", 0);
            SetBoth("_ReceiveLights", 0);
            SetBoth("_UseHDR", 0);
            yield return null;
            for (int _i = 0; _i < _draws.Length; ++_i) _draws[_i].sprite = _receivers[_i];
            SetBoth("_ReceiveLights", 1);
            void CheckSolo(bool normal, bool mask, bool emission, params Light2D[] sources)
            {
                Assert.That(_data.renderPostProcessing, Is.False);
                Assert.That(_bloom.intensity.value, Is.Zero);
                Assert.That(_contact.enabled, Is.False);
                for (int _i = 0; _i < _draws.Length; ++_i)
                {
                    Assert.That(_draws[_i].enabled, Is.True);
                    Assert.That(_draws[_i].sprite, Is.SameAs(_receivers[_i]));
                    Material _mat = _surfaces[_i];
                    Assert.That(_mat.GetFloat("_UseNormalMap") > 0, Is.EqualTo(normal));
                    Assert.That(_mat.GetFloat("_UseMaskMap") > 0, Is.EqualTo(mask));
                    Assert.That(_mat.GetFloat("_UseHDR") > 0, Is.EqualTo(emission));
                }
                foreach (Light2D _source in sources)
                {
                    Assert.That(_source.isActiveAndEnabled, Is.True);
                    Assert.That(_source.lightType, Is.EqualTo(Light2D.LightType.Point));
                }
                foreach (Light2D _lamp in Object.FindObjectsByType<Light2D>(FindObjectsSortMode.None))
                    if (_lamp.isActiveAndEnabled) Assert.That(sources, Does.Contain(_lamp));
            }
            // The flat pass is a test control. Both published views keep the normal map active.
            Light2D _probe = Point("Sweep", Vector3.zero, new Color(1, 0.64f, 0.3f), 2.6f, 930, 252, 0);
            Light2D _fill = Point("Cool fill", Position(410, 450), new Color(0.22f, 0.68f, 1), 2.35f, 875, 235, 0);
            yield return null;
            yield return null;
            float[] _path = new float[9];
            float[] _wood = new float[2];
            float[] _flat = new float[260 * 130];
            float _difference = 0;
            for (int _x = 0; _x <= 8; ++_x)
            {
                _probe.transform.position = Position(236 + 150 * _x, 535);
                yield return null;
                for (int _on = 0; _on <= 1; ++_on)
                {
                    SetBoth("_UseNormalMap", _on);
                    CheckSolo(_on == 1, false, false, _probe, _fill);
                    var _view = Frame(camera, $"lab/normal-0-{_x}", _on == 1, raw =>
                    {
                        if (_x != 6) return;
                        if (_on == 1)
                        {
                            CheckCoverage(raw, "Normal");
                            Color _cold = raw.GetPixel(410, Height - 1 - 450);
                            Color _warm = raw.GetPixel(1136, Height - 1 - 535);
                            Assert.That(_cold.b, Is.GreaterThan(_cold.r + 0.05f));
                            Assert.That(_warm.r, Is.GreaterThan(_warm.b + 0.05f));
                        }
                        for (int _v = 0; _v < 130; ++_v)
                        for (int _u = 0; _u < 260; ++_u)
                        {
                            float _red = raw.GetPixel(922 + _u, Height - 1 - (601 + _v)).r;
                            int _index = _v * 260 + _u;
                            if (_on == 0) _flat[_index] = _red;
                            else _difference += Mathf.Abs(_flat[_index] - _red) / _flat.Length;
                            _wood[_on] += _red / _flat.Length;
                        }
                    });
                    if (_on == 1) _path[_x] = _view.PathRed;
                }
            }
            Debug.Log($"Lab wood R flat={_wood[0]:F5} normal={_wood[1]:F5} meanAbs={_difference:F5} path near={_path[3]:F5} far={_path[8]:F5}");
            Assert.That(_difference, Is.GreaterThan(0.005f));
            Assert.That(_path[3], Is.GreaterThan(_path[8] + 0.03f));
            _probe.enabled = false;
            _fill.enabled = false;
            SetBoth("_UseNormalMap", 0);

            // Mask is additive and HDR emits directly. Both need a black receiver even with no lights.
            foreach (Sprite _receiver in _receivers)
            {
                Color32[] _pixels = _receiver.texture.GetPixels32();
                for (int _i = 0; _i < _pixels.Length; ++_i)
                    _pixels[_i] = new Color32(0, 0, 0, _pixels[_i].a);
                _receiver.texture.SetPixels32(_pixels);
                _receiver.texture.Apply(true, true);
            }

            GameObject _sky = new GameObject("Storm");
            _sky.SetActive(false);
            Light2D Channel(string name, int slot, Color color)
            {
                GameObject _item = new GameObject(name);
                _item.transform.SetParent(_sky.transform, false);
                Light2D _light = _item.AddComponent<Light2D>();
                _light.blendStyleIndex = slot;
                _light.lightType = Light2D.LightType.Point;
                _light.pointLightOuterRadius = 3;
                _light.pointLightInnerRadius = 2;
                _light.color = color;
                _light.intensity = 0;
                return _light;
            }
            Light2D _flash = Channel("Storm red", 3, Color.red);
            StormLight _storm = _flash.gameObject.AddComponent<StormLight>();
            _storm.greenChannel = Channel("Storm green", 1, Color.green);
            _storm.blueChannel = Channel("Storm blue", 2, Color.blue);
            Light2D[] _channels = { _flash, _storm.greenChannel, _storm.blueChannel };
            _sky.SetActive(true);
            yield return null;
            float[,] _bolt = new float[2, 5];
            float[,] _shelf = new float[2, 5];
            for (int _on = 0; _on <= 1; ++_on)
            {
                _storm.Trigger();
                Assert.That(_flash.intensity, Is.Zero);
                for (int _i = 0; _i <= 4; ++_i)
                {
                    _storm.Sample(0.08f + 0.18f * (4 - _i));
                    SetBoth("_UseMaskMap", _i == 0 ? 0 : _on);
                    CheckSolo(false, _on == 1 && _i > 0, false, _channels);
                    // Keep the unmasked flash as a negative control only.
                    Frame(camera, $"lab/mask-0-{_i}", _on == 1, raw =>
                    {
                        _bolt[_on, _i] = raw.GetPixel(476, Height - 1 - 224).b;
                        _shelf[_on, _i] = raw.GetPixel(1030, Height - 1 - 570).b;
                        if (_on == 1 && _i == 4) CheckCoverage(raw, "Mask");
                    });
                }
            }
            Debug.Log($"Lab bolt B rest={_bolt[1,0]:F5} peak={_bolt[1,4]:F5} shelf B rest={_shelf[1,0]:F5} open={_shelf[0,4]:F5} protected={_shelf[1,4]:F5}");
            Assert.That(_bolt[1, 0], Is.Zero.Within(0.001f));
            Assert.That(_shelf[1, 4], Is.LessThan(_shelf[0, 4] * 0.25f));
            Assert.That(_bolt[1, 4], Is.GreaterThan(_bolt[1, 0] + 0.3f));
            Assert.That(_shelf[0, 4], Is.GreaterThan(_shelf[1, 4] + 0.3f));
            _storm.Sample(StormLight.Duration);
            Assert.That(_flash.intensity, Is.Zero);
            Frame(camera, "After flash", false, raw => Assert.That(raw.GetPixel(476, Height - 1 - 224).b, Is.EqualTo(_bolt[1, 0]).Within(0.01f)));
            _sky.SetActive(false);
            foreach (Light2D _light in _channels) _light.lightType = Light2D.LightType.Global;
            SetBoth("_UseMaskMap", 0);
            SetBoth("_ReceiveLights", 0);
            yield return null;
            const float EmissionStrength = 6;
            const float SceneBloom = 0.75f;
            float[] _stone = new float[5];
            float[] _seam = new float[5];
            for (int _i = 0; _i <= 4; ++_i)
            {
                SetBoth("_UseHDR", _i == 0 ? 0 : 1);
                SetBoth("_EmissionStrength", EmissionStrength * _i / 4);
                CheckSolo(false, false, _i > 0);
                var _road = Frame(camera, $"lab/hdr-0-{_i}", true, raw =>
                {
                    if (_i == 4) CheckCoverage(raw, "HDR");
                    _stone[_i] = raw.GetPixel(750, Height - 1 - 825).g;
                    _seam[_i] = raw.GetPixel(947, Height - 1 - 846).g;
                });
                if (_i == 4) Assert.That(_road.LampRed, Is.GreaterThan(1));
                Assert.That(_stone[_i], Is.LessThan(0.12f));
                if (_i > 0) Assert.That(_seam[_i], Is.GreaterThan(_seam[_i - 1] + 0.1f));
            }
            Debug.Log($"Lab ground G off={_seam[0]:F5} on={_seam[4]:F5} stone G off={_stone[0]:F5} on={_stone[4]:F5}");
            Assert.That(_seam[0], Is.Zero.Within(0.001f));
            Assert.That(_seam[4], Is.GreaterThan(1));

            // Restore the full rig before exporting the matching On views and the All combinations.
            for (int _i = 0; _i < _draws.Length; ++_i) _draws[_i].sprite = _art[_i];
            _contact.enabled = true;
            SetBoth("_ReceiveLights", 1);
            SetBoth("_UseHDR", 1);
            foreach (Light2D _lamp in _lamps)
            {
                _lamp.enabled = true;
                if (_lamp == _ambient) continue;
                _lamp.blendStyleIndex = 0;
                _lamp.intensity *= 0.644f;
            }
            _data.renderPostProcessing = true;
            _sky.SetActive(true);
            _probe.enabled = true;
            _fill.enabled = true;
            _probe.transform.position = Position(1010, 535);
            _ambient.intensity = 0.42f;
            _bloom.intensity.Override(SceneBloom);
            SetBoth("_UseNormalMap", 1);
            SetBoth("_UseMaskMap", 1);
            _storm.Sample(0.08f);
            EditorApplication.QueuePlayerLoopUpdate();
            yield return null;
            yield return null;
            void FullScene(string key, int step)
            {
                Assert.That(_ambient.isActiveAndEnabled && _contact.enabled && _data.renderPostProcessing);
                Assert.That(_bloom.intensity.value, Is.EqualTo(SceneBloom));
                for (int _i = 0; _i < _draws.Length; ++_i)
                    Assert.That(_draws[_i].sprite, Is.SameAs(_art[_i]));
                var _full = Frame(camera, $"lab/{key}-1-{step}", true);
                Assert.That(_full.LampRed, Is.GreaterThan(0.1f));
                Assert.That(_full.BellGreen, Is.GreaterThan(0.1f));
            }
            for (int _x = 0; _x <= 8; ++_x)
            {
                _probe.transform.position = Position(236 + 150 * _x, 535);
                yield return null;
                FullScene("normal", _x);
            }
            _probe.transform.position = Position(1010, 535);
            yield return null;
            for (int _i = 0; _i <= 4; ++_i)
            {
                _storm.Sample(0.08f + 0.18f * (4 - _i));
                FullScene("mask", _i);
            }
            for (int _i = 0; _i <= 4; ++_i)
            {
                SetBoth("_EmissionStrength", EmissionStrength * _i / 4);
                FullScene("hdr", _i);
            }
            float[,] _spread = new float[2, 32];
            for (int _on = 0; _on <= 1; ++_on)
            {
                _bloom.intensity.Override(_on * SceneBloom);
                EditorApplication.QueuePlayerLoopUpdate();
                yield return null;
                yield return null;
                for (int _state = _on; _state < 64; _state += 2)
                {
                    bool Enabled(int bit) => (_state & bit) != 0;
                    _ambient.intensity = Enabled(32) ? 0.42f : 0.14f;
                    _probe.intensity = Enabled(16) ? 2.6f : 0;
                    _fill.intensity = Enabled(16) ? 2.35f : 0;
                    SetBoth("_UseNormalMap", Enabled(8) ? 1 : 0);
                    SetBoth("_UseMaskMap", Enabled(4) ? 1 : 0);
                    SetBoth("_UseHDR", Enabled(2) ? 1 : 0);
                    _storm.Sample(Enabled(4) ? 0.08f : StormLight.Duration);
                    _spread[_on, _state / 2] = Frame(camera, $"lab/all-{_state}", true).GlowGreen;
                }
            }
            for (int _i = 0; _i < 32; ++_i)
                Assert.That(_spread[1, _i], Is.GreaterThan(_spread[0, _i] + 0.005f), $"Bloom pair {_i}");
            Debug.Log($"Lab combined cases=64 Bloom pairs=32, bell halo G off={_spread[0,31]:F5} on={_spread[1,31]:F5}");
        }
        finally
        {
            for (int _i = 0; _i < _draws.Length; ++_i)
            {
                _draws[_i].sprite = _art[_i];
                if (!_receivers[_i]) continue;
                Texture2D _texture = _receivers[_i].texture;
                Object.DestroyImmediate(_receivers[_i]);
                Object.DestroyImmediate(_texture);
            }
            _restore();
            foreach (Material _mat in _surfaces) if (_mat) Object.DestroyImmediate(_mat);
        }
    }
}
