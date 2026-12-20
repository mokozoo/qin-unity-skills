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
        _import.isReadable = channel == "Mask" && draw.sortingOrder == 0;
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
        float[] _height = new float[_art.Length];
        for (int _i = 0; _i < _height.Length; ++_i)
        {
            Color _linear = ((Color)_art[_i]).linear;
            _height[_i] = _linear.a * (0.25f + 0.75f * Vector3.Dot(new Vector3(_linear.r, _linear.g, _linear.b), new Vector3(0.2126f, 0.7152f, 0.0722f)));
        }
        float H(int x, int y) => _height[Mathf.Clamp(y, 0, _h - 1) * _w + Mathf.Clamp(x, 0, _w - 1)];
        Color32[] _normals = new Color32[_art.Length];
        Color32[] _mask = new Color32[_art.Length];
        int _step = _shop ? 1 : 4;
        for (int _y = 0; _y < _h; _y++)
        for (int _x = 0; _x < _w; _x++)
        {
            int _p = _y * _w + _x;
            float Slope(int u, int v) => 2.4f * (H(_x - u, _y - v) - H(_x + u, _y + v))
                + 1.35f * (H(_x - 3 * u, _y - 3 * v) - H(_x + 3 * u, _y + 3 * v));
            Vector3 _n = new Vector3(Slope(_step, 0), Slope(0, _step), 1).normalized * 0.5f + Vector3.one * 0.5f;
            _normals[_p] = new Color(_n.x, _n.y, _n.z);
            float _top = _h - 1 - _y;
            float _weight;
            if (_shop)
            {
                float _valley = Mathf.Pow(Mathf.Clamp01(1 - new Vector2((_x - 486) / 460f, (_top - 314) / 435f).sqrMagnitude), 2);
                float _sky = Mathf.InverseLerp(-12, 32, _art[_p].b - _art[_p].r);
                float _path = Mathf.Clamp01(1 - new Vector2((_x - 511) / 668f, (_top - 779) / 105f).sqrMagnitude);
                _weight = _valley * (0.006f + 0.058f * _sky * _art[_p].b / 190f) + _path * 0.18f * _height[_p] * _height[_p];
            }
            else
            {
                // The fox faces right. Only the back edge of its scarf and ears catch the flash.
                _weight = _art[_p].a / 255f * (1 - _art[Mathf.Min(_h - 1, _y + 14) * _w + Mathf.Max(0, _x - 13)].a / 255f) * 0.15f;
            }
            _mask[_p] = Color.white * Mathf.Clamp01(_weight);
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
            // Red combines both contributions for the game. Green isolates the bolt, blue the environment.
            for (int _p = 0; _p < _mask.Length; ++_p)
            {
                byte _scene = _mask[_p].r;
                byte _bolt = _strike[_p].r;
                _mask[_p] = new Color32(Math.Max(_scene, _bolt), _bolt, _scene, 255);
            }
        }
        Texture2D _map = new Texture2D(_w, _h, TextureFormat.RGB24, false, true);
        _map.SetPixels32(_normals);
        WriteLabMap(draw, "Normal", _map);
        _map.SetPixels32(_mask);
        WriteLabMap(draw, "Mask", _map);
        if (_shop)
        {
            Color32[] _ground = new Color32[_art.Length];
            for (int _p = 0; _p < _ground.Length; ++_p)
                _ground[_p] = GroundLight(_p % _w, _h - 1 - _p / _w, _art[_p]);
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
        _owner.SetActive(true);
        yield return null;
        float _initial = _flash.intensity;
        _storm.Trigger();
        float _peak = 0;
        float _end = Time.time + StormLight.Duration + 0.2f;
        while (Time.time < _end)
        {
            yield return null;
            _peak = Mathf.Max(_peak, _flash.intensity);
        }
        float _rest = _flash.intensity;
        _storm.Trigger();
        yield return null;
        _storm.enabled = false;
        float _disabled = _flash.intensity;
        Debug.Log($"Lab storm clock initial={_initial:F3} peak={_peak:F3} rest={_rest:F3} disabled={_disabled:F3}");
        Object.Destroy(_owner);
        yield return new ExitPlayMode();
        Assert.That(_initial, Is.Zero);
        Assert.That(_peak, Is.GreaterThan(0).And.LessThanOrEqualTo(StormLight.Peak));
        Assert.That(_rest, Is.Zero);
        Assert.That(_disabled, Is.Zero);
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
        Texture2D _strikeOnly = null;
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
            var _dark = Frame(camera, "Glass off");
            SetBoth("_UseHDR", 1);
            var _hdr = Frame(camera, "Glass on");
            Assert.That(_hdr.LampRed, Is.GreaterThan(1));
            Assert.That(_hdr.FurRed, Is.EqualTo(_dark.FurRed).Within(0.01f));
            SetBoth("_UseHDR", 0);
            _surfaces[0].SetTexture("_EmissionMap", ImportLabMap(_draws[0], "Ground"));
            CommonShader2D.RefreshMaps(_surfaces[0]);
            for (int _i = 0; _i < _draws.Length; ++_i) _draws[_i].sprite = _receivers[_i];
            SetBoth("_ReceiveLights", 1);
            void CheckSolo(bool normal, bool mask, bool ground, Light2D source)
            {
                Assert.That(_data.renderPostProcessing, Is.False);
                Assert.That(_bloom.intensity.value, Is.Zero);
                Assert.That(_contact.enabled, Is.False);
                for (int _i = 0; _i < _draws.Length; ++_i)
                    Assert.That(_draws[_i].sprite, Is.SameAs(_receivers[_i]));
                if (source)
                {
                    Assert.That(source.isActiveAndEnabled, Is.True);
                    Assert.That(source.lightType, Is.EqualTo(Light2D.LightType.Point));
                }
                foreach (Light2D _lamp in Object.FindObjectsByType<Light2D>(FindObjectsSortMode.None))
                    if (_lamp.isActiveAndEnabled) Assert.That(_lamp, Is.SameAs(source));
                foreach (Material _mat in _surfaces)
                {
                    Assert.That(_mat.GetFloat("_UseNormalMap") > 0, Is.EqualTo(normal));
                    Assert.That(_mat.GetFloat("_UseMaskMap") > 0, Is.EqualTo(mask));
                    Assert.That(_mat.GetFloat("_UseHDR") > 0, Is.EqualTo(ground && _mat == _surfaces[0]));
                }
            }
            // The flat pass is a test control. Both published views keep the normal map active.
            Light2D _probe = Point("Sweep", Vector3.zero, new Color(1, 0.64f, 0.3f), 2.6f, 492, 144, 0);
            yield return null;
            yield return null;
            float[] _path = new float[9];
            float[] _wood = new float[2];
            float[] _flat = new float[260 * 130];
            float _difference = 0;
            for (int _x = 0; _x <= 8; ++_x)
            {
                _probe.transform.position = Position(236 + 150 * _x, 621);
                yield return null;
                for (int _on = 0; _on <= 1; ++_on)
                {
                    SetBoth("_UseNormalMap", _on);
                    CheckSolo(_on == 1, false, false, _probe);
                    var _view = Frame(camera, $"lab/normal-0-{_x}", _on == 1, raw =>
                    {
                        // The far corner lies outside the point light at every sweep position.
                        Assert.That(raw.GetPixel(12, Height - 12).grayscale, Is.LessThan(0.001f));
                        if (_x != 6) return;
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

            // Style 3 reads red. Route just the imported green channel into that slot for Off.
            Texture2D _combined = (Texture2D)_surfaces[0].GetTexture("_MaskTex");
            Color32[] _weights = _combined.GetPixels32();
            for (int _i = 0; _i < _weights.Length; ++_i)
            {
                byte _boltWeight = _weights[_i].g;
                _weights[_i] = new Color32(_boltWeight, _boltWeight, _boltWeight, 255);
            }
            _strikeOnly = new Texture2D(Width, Height, TextureFormat.RGB24, false, true);
            _strikeOnly.wrapMode = TextureWrapMode.Clamp;
            _strikeOnly.SetPixels32(_weights);
            _strikeOnly.Apply(false, true);
            _surfaces[0].SetTexture("_MaskTex", _strikeOnly);
            _draws[1].enabled = false;
            GameObject _sky = new GameObject("Storm");
            _sky.SetActive(false);
            Light2D _flash = _sky.AddComponent<Light2D>();
            _flash.blendStyleIndex = 3;
            // Use a constant local light across the mask. No global light may run in effect-only mode.
            _flash.lightType = Light2D.LightType.Point;
            _flash.pointLightOuterRadius = 3;
            _flash.pointLightInnerRadius = 2;
            _flash.color = new Color(0.48f, 0.68f, 1);
            _flash.intensity = 0;
            StormLight _storm = _sky.AddComponent<StormLight>();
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
                    CheckSolo(false, _on == 1 && _i > 0, false, _flash);
                    // Keep the unmasked flash as a negative control only.
                    Frame(camera, $"lab/mask-0-{_i}", _on == 1, raw =>
                    {
                        _bolt[_on, _i] = raw.GetPixel(476, Height - 1 - 224).b;
                        _shelf[_on, _i] = raw.GetPixel(1030, Height - 1 - 570).b;
                        if (_on == 1)
                        {
                            Assert.That(raw.GetPixel(674, Height - 1 - 808).b, Is.Zero.Within(0.001f));
                            Assert.That(raw.GetPixel(330, Height - 1 - 362).b, Is.Zero.Within(0.001f));
                        }
                    });
                }
            }
            Debug.Log($"Lab bolt B rest={_bolt[1,0]:F5} peak={_bolt[1,4]:F5} shelf B rest={_shelf[1,0]:F5} open={_shelf[0,4]:F5} protected={_shelf[1,4]:F5}");
            Assert.That(_bolt[1, 0], Is.Zero.Within(0.001f));
            Assert.That(_shelf[1, 4], Is.Zero.Within(0.001f));
            Assert.That(_bolt[1, 4], Is.GreaterThan(_bolt[1, 0] + 0.3f));
            Assert.That(_shelf[1, 4], Is.EqualTo(_shelf[1, 0]).Within(0.02f));
            Assert.That(_shelf[0, 4], Is.GreaterThan(_shelf[1, 4] + 0.3f));
            _storm.Sample(StormLight.Duration);
            Assert.That(_flash.intensity, Is.Zero);
            Frame(camera, "After flash", false, raw => Assert.That(raw.GetPixel(476, Height - 1 - 224).b, Is.EqualTo(_bolt[1, 0]).Within(0.01f)));
            _sky.SetActive(false);
            _flash.lightType = Light2D.LightType.Global;
            _surfaces[0].SetTexture("_MaskTex", _combined);
            SetBoth("_UseMaskMap", 0);
            SetBoth("_ReceiveLights", 0);
            yield return null;
            const float GroundStrength = 6;
            const float GroundBloom = 0.75f;
            float[] _stone = new float[5];
            float[] _seam = new float[5];
            for (int _i = 0; _i <= 4; ++_i)
            {
                _surfaces[0].SetFloat("_UseHDR", _i == 0 ? 0 : 1);
                _surfaces[0].SetFloat("_EmissionStrength", GroundStrength * _i / 4);
                CheckSolo(false, false, _i > 0, null);
                var _road = Frame(camera, $"lab/hdr-0-{_i}", true, raw =>
                {
                    _stone[_i] = raw.GetPixel(750, Height - 1 - 825).g;
                    _seam[_i] = raw.GetPixel(947, Height - 1 - 846).g;
                });
                Assert.That(_road.LampRed, Is.Zero.Within(0.001f));
                Assert.That(_road.FurRed, Is.Zero.Within(0.001f));
                Assert.That(_stone[_i], Is.Zero.Within(0.001f));
                if (_i > 0) Assert.That(_seam[_i], Is.GreaterThan(_seam[_i - 1] + 0.1f));
            }
            Debug.Log($"Lab ground G off={_seam[0]:F5} on={_seam[4]:F5} stone G off={_stone[0]:F5} on={_stone[4]:F5}");
            Assert.That(_seam[0], Is.Zero.Within(0.001f));
            Assert.That(_seam[4], Is.GreaterThan(1));

            // Restore the full rig before exporting the matching On views and the All combinations.
            for (int _i = 0; _i < _draws.Length; ++_i) _draws[_i].sprite = _art[_i];
            _contact.enabled = true;
            _draws[1].enabled = true;
            SetBoth("_ReceiveLights", 1);
            _surfaces[1].SetFloat("_UseHDR", 1);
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
            _probe.transform.position = Position(1010, 621);
            _ambient.intensity = 0.42f;
            _bloom.intensity.Override(GroundBloom);
            SetBoth("_UseNormalMap", 1);
            SetBoth("_UseMaskMap", 1);
            _storm.Sample(0.08f);
            EditorApplication.QueuePlayerLoopUpdate();
            yield return null;
            yield return null;
            void FullScene(string key, int step)
            {
                Assert.That(_ambient.isActiveAndEnabled && _contact.enabled && _data.renderPostProcessing);
                Assert.That(_bloom.intensity.value, Is.EqualTo(GroundBloom));
                for (int _i = 0; _i < _draws.Length; ++_i)
                    Assert.That(_draws[_i].sprite, Is.SameAs(_art[_i]));
                var _full = Frame(camera, $"lab/{key}-1-{step}", true);
                Assert.That(_full.LampRed, Is.GreaterThan(0.1f));
                Assert.That(_full.BellGreen, Is.GreaterThan(0.1f));
            }
            for (int _x = 0; _x <= 8; ++_x)
            {
                _probe.transform.position = Position(236 + 150 * _x, 621);
                yield return null;
                FullScene("normal", _x);
            }
            _probe.transform.position = Position(1010, 621);
            yield return null;
            for (int _i = 0; _i <= 4; ++_i)
            {
                _storm.Sample(0.08f + 0.18f * (4 - _i));
                FullScene("mask", _i);
            }
            for (int _i = 0; _i <= 4; ++_i)
            {
                _surfaces[0].SetFloat("_EmissionStrength", GroundStrength * _i / 4);
                FullScene("hdr", _i);
            }
            float[,] _spread = new float[2, 32];
            for (int _on = 0; _on <= 1; ++_on)
            {
                _bloom.intensity.Override(_on * GroundBloom);
                EditorApplication.QueuePlayerLoopUpdate();
                yield return null;
                yield return null;
                for (int _state = _on; _state < 64; _state += 2)
                {
                    bool Enabled(int bit) => (_state & bit) != 0;
                    _ambient.intensity = Enabled(32) ? 0.42f : 0.14f;
                    _probe.intensity = Enabled(16) ? 2.6f : 0;
                    SetBoth("_UseNormalMap", Enabled(8) ? 1 : 0);
                    SetBoth("_UseMaskMap", Enabled(4) ? 1 : 0);
                    _surfaces[0].SetFloat("_UseHDR", Enabled(2) ? 1 : 0);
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
            if (_strikeOnly) Object.DestroyImmediate(_strikeOnly);
            foreach (Material _mat in _surfaces) if (_mat) Object.DestroyImmediate(_mat);
        }
    }
}
