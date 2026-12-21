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

    private const int BoltLeft = 288, BoltTop = 110, BoltWidth = 336, BoltHeight = 360;

    private SpriteRenderer ImportBolt()
    {
        const string FileName = "TeaHouseBolt.png";
        string _path = _folder + "/" + FileName;
        File.Copy(Path.Combine(Environment.GetEnvironmentVariable("UNITY_TASK_RUN"), "lab", "maps", FileName), _path, true);
        AssetDatabase.ImportAsset(_path, ImportAssetOptions.ForceSynchronousImport);
        TextureImporter _import = (TextureImporter)AssetImporter.GetAtPath(_path);
        _import.textureType = TextureImporterType.Sprite;
        _import.spriteImportMode = SpriteImportMode.Single;
        _import.spritePixelsPerUnit = Ppu;
        _import.textureCompression = TextureImporterCompression.Uncompressed;
        _import.mipmapEnabled = false;
        _import.npotScale = TextureImporterNPOTScale.None;
        _import.wrapMode = TextureWrapMode.Clamp;
        _import.SaveAndReimport();
        SpriteRenderer _bolt = new GameObject("Sky bolt").AddComponent<SpriteRenderer>();
        _bolt.sprite = AssetDatabase.LoadAssetAtPath<Sprite>(_path);
        Assert.That(_bolt.sprite.rect.size, Is.EqualTo(new Vector2(BoltWidth, BoltHeight)));
        _bolt.sortingOrder = 1;
        _bolt.transform.position = Position(BoltLeft + BoltWidth / 2, BoltTop + BoltHeight / 2);
        Material _material = new Material(_shader);
        AssetDatabase.CreateAsset(_material, _folder + "/Bolt.mat");
        CommonShader2D.BindNew(_bolt, _material);
        return _bolt;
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
        // The hanging lamp is painted into opaque art. Select its glass, excluding the timber.
        byte[] _matte = _shop ? new byte[_art.Length] : null;
        if (_shop)
        {
            for (int _y = 390; _y < 455; ++_y)
            for (int _x = 185; _x < 277; ++_x)
            {
                int _p = (_h - 1 - _y) * _w + _x;
                Color32 _pixel = _art[_p];
                if (_pixel.g > 155 && _pixel.g - _pixel.r > 32 && _pixel.b > 116)
                    _matte[_p] = 255;
            }
        }
        var (_normals, _mask, _emission) = SurfaceMaps.Bake(_art, _w, _h, _shop ? 1 : 4, _matte);
        Color32[] _ground = _shop ? new Color32[_art.Length] : null;
        if (_shop)
        {
            for (int _p = 0; _p < _art.Length; ++_p)
            {
                int _x = _p % _w;
                int _y = _h - 1 - _p / _w;
                _ground[_p] = GroundLight(_x, _y, _art[_p]) * 0.68f;
                // Only the two tree house lights and recessed paving emit. Keep the mint bell dark.
                _emission[_p] = _x > 1100 && _y < 480
                    ? (Color32)(GlassLight(true, _x, _y, _art[_p]) * 0.26f) : _ground[_p];
            }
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
            // A separate unlit sprite draws the sky bolt in the composite only.
            Color32[] _bolt = new Color32[BoltWidth * BoltHeight];
            for (int _y = 0; _y < BoltHeight; ++_y)
            for (int _x = 0; _x < BoltWidth; ++_x)
            {
                byte _a = _strike[(Height - BoltTop - BoltHeight + _y) * Width + BoltLeft + _x].r;
                _bolt[_y * BoltWidth + _x] = new Color32(255, 255, 255, _a);
            }
            Texture2D _sprite = new Texture2D(BoltWidth, BoltHeight, TextureFormat.RGBA32, false);
            _sprite.SetPixels32(_bolt);
            WriteLabMap(draw, "Bolt", _sprite);
            Object.DestroyImmediate(_sprite);
        }
        Texture2D _map = new Texture2D(_w, _h, TextureFormat.RGB24, false, true);
        _map.SetPixels32(_normals);
        WriteLabMap(draw, "Normal", _map);
        _map.SetPixels32(_mask);
        WriteLabMap(draw, "Mask", _map);
        if (_shop)
        {
            _map.SetPixels32(_emission);
            WriteLabMap(draw, "Emission", _map);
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
        // Equal green means equal coverage even with very different X and Z.
        Color32[] _normals = { new(128, 128, 255, 255), new(128, 32, 196, 255),
            new(48, 191, 205, 255), new(185, 191, 223, 255), new(128, 222, 214, 255) };
        Color32 _white = new Color32(255, 255, 255, 255);
        Color32[] _art = { _white, _white, _white, _white, _white };
        Color32[] _mask = SurfaceMaps.MaskFromNormals(_normals, _art);
        Assert.That(_mask[0].r, Is.Zero);
        Assert.That(_mask[1].r, Is.Zero);
        Assert.That(_mask[2].r, Is.InRange(123, 129));
        Assert.That(_mask[3].r, Is.EqualTo(_mask[2].r));
        Assert.That(_mask[4].r, Is.EqualTo(255));
        Assert.That(SurfaceMaps.MaskFromNormals(_normals, _art, new byte[5])[4].r, Is.Zero);
        yield return new EnterPlayMode();
        GameObject _actor = new GameObject("Player lighting");
        SpriteRenderer _player = _actor.AddComponent<SpriteRenderer>();
        Material _shared = new Material(Shader.Find(CommonShader2D.ShaderName));
        CommonShader2D.BindNew(_player, _shared);
        CommonShaderControls _controls = _actor.AddComponent<CommonShaderControls>();
        _controls.SetNormal(true);
        _controls.SetMask(true);
        _controls.SetHDR(true);
        Material _local = _player.sharedMaterial;
        Assert.That(_local, Is.Not.SameAs(_shared));
        Assert.That(_local.GetVector("_AssignedMaps"), Is.EqualTo(Vector4.zero));
        _controls.SetNormalMap(Texture2D.normalTexture);
        _controls.SetMaskMap(Texture2D.whiteTexture);
        _controls.SetEmissionMap(Texture2D.blackTexture);
        Assert.That(_local.GetVector("_AssignedMaps"), Is.EqualTo(new Vector4(1,1,1,0)));
        foreach (string _slot in new[] { "_UseNormalMap", "_UseMaskMap", "_UseHDR" })
        {
            Assert.That(_local.GetFloat(_slot), Is.EqualTo(1));
            Assert.That(_shared.GetFloat(_slot), Is.Zero);
        }
        _controls.SetMask(false);
        Assert.That(_local.GetFloat("_UseMaskMap"), Is.Zero);
        Assert.That(_local.GetTexture("_MaskTex"), Is.SameAs(Texture2D.whiteTexture));
        Assert.That(_local.GetFloat("_UseNormalMap"), Is.EqualTo(1));
        Assert.That(_local.GetFloat("_UseHDR"), Is.EqualTo(1));
        _controls.SetNormalMap(null);
        _controls.SetMaskMap(null);
        _controls.SetEmissionMap(null);
        Assert.That(_local.GetVector("_AssignedMaps"), Is.EqualTo(Vector4.zero));
        _controls.Restore();
        Assert.That(_player.sharedMaterial, Is.SameAs(_shared));
        Object.Destroy(_actor);
        Object.Destroy(_shared);
        GameObject _owner = new GameObject("Storm clock");
        _owner.SetActive(false);
        Light2D _flash = _owner.AddComponent<Light2D>();
        _flash.blendStyleIndex = 3;
        _flash.lightType = Light2D.LightType.Global;
        StormLight _storm = _owner.AddComponent<StormLight>();
        _storm.bolt = _owner.AddComponent<SpriteRenderer>();
        void CheckBolt()
        {
            Assert.That(_storm.bolt.enabled, Is.EqualTo(_flash.intensity > 0));
            Assert.That(_storm.bolt.color.a, Is.EqualTo(_flash.intensity / StormLight.Peak).Within(0.005f));
        }
        _owner.SetActive(true);
        yield return null;
        float _initial = _flash.intensity;
        CheckBolt();
        _storm.Trigger();
        float _peak = _flash.intensity;
        Assert.That(_peak, Is.EqualTo(StormLight.Peak));
        CheckBolt();
        float _end = Time.time + StormLight.Duration + 0.2f;
        while (Time.time < _end)
        {
            yield return null;
            CheckBolt();
            Assert.That(_flash.intensity, Is.InRange(0f, _peak));
        }
        float _rest = _flash.intensity;
        CheckBolt();
        _storm.Trigger();
        yield return null;
        _storm.enabled = false;
        float _disabled = _flash.intensity;
        CheckBolt();
        Debug.Log($"Lab storm clock initial={_initial:F3} peak={_peak:F3} rest={_rest:F3} disabled={_disabled:F3}");
        Object.Destroy(_owner);
        yield return new ExitPlayMode();
        Assert.That(_initial, Is.Zero);
        Assert.That(_peak, Is.GreaterThan(0).And.LessThanOrEqualTo(StormLight.Peak));
        Assert.That(_rest, Is.Zero);
        Assert.That(_disabled, Is.Zero);
    }

    private static void CheckNormalCoverage(Texture2D frame)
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
            for (int _y = _patch.y; _y < _patch.y + _patch.height; ++_y)
            for (int _x = _patch.x; _x < _patch.x + _patch.width; ++_x)
            {
                Color _pixel = frame.GetPixel(_x, Height - 1 - _y);
                if (_pixel.maxColorComponent > 0.012f) ++_lit;
            }
            float _ratio = (float)_lit / (_patch.width * _patch.height);
            _min = Mathf.Min(_min, _ratio);
            Assert.That(_ratio, Is.GreaterThan(0.005f), $"Normal missing on {_patch.name}");
        }
        Debug.Log($"Lab coverage Normal patches={_patches.Length} minimum={_min:F5}");
    }

    private static void CheckSelective(Texture2D frame, bool mask)
    {
        Color[] _pixels = frame.GetPixels();
        int _left = 0, _right = 0, _ground = 0;
        float _leak = 0, _chroma = 0;
        for (int _i = 0; _i < _pixels.Length; ++_i)
        {
            Color _c = _pixels[_i];
            int _x = _i % Width;
            int _y = Height - 1 - _i / Width;
            if (mask)
            {
                _chroma = Mathf.Max(_chroma, Mathf.Max(Mathf.Abs(_c.r - _c.g), Mathf.Abs(_c.g - _c.b)));
                if (_c.maxColorComponent < 0.001f) continue;
                if (_x >= 185 && _x <= 277 && _y >= 390 && _y < 455) ++_left;
                else if (_x >= 407 && _x <= 697 && _y >= 535 && _y <= 825) ++_right;
                else _leak = Mathf.Max(_leak, _c.maxColorComponent);
            }
            else
            {
                if (_c.maxColorComponent < 0.001f) continue;
                if (_x >= 1180 && _x <= 1385 && _y >= 154 && _y <= 358) ++_left;
                else if (_x >= 1470 && _x <= 1568 && _y >= 350 && _y <= 442) ++_right;
                else if (_y >= 734 && _x >= 170 && _x <= 1490) ++_ground;
                else _leak = Mathf.Max(_leak, _c.maxColorComponent);
            }
        }
        Debug.Log($"Lab selective mask={mask} first={_left} second={_right} paving={_ground} leak={_leak:F5} chroma={_chroma:F5}");
        Assert.That(_leak, Is.Zero.Within(0.001f));
        Assert.That(_chroma, Is.Zero.Within(0.001f));
        Assert.That(_left, Is.GreaterThan(120));
        Assert.That(_right, Is.GreaterThan(800));
        if (mask)
        {
            // Keep a few upward-facing ridges, with no fill across the glass or cheek.
            Assert.That(_left, Is.LessThan(400));
            Assert.That(_right, Is.LessThan(18000));
            Assert.That(frame.GetPixel(231, Height - 1 - 420).r, Is.Zero.Within(0.001f));
            Assert.That(frame.GetPixel(573, Height - 1 - 625).r, Is.Zero.Within(0.001f));
        }
        else Assert.That(_ground, Is.GreaterThan(1000));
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
                _mat.SetTexture("_EmissionMap", _i == 0 ? ImportLabMap(_draw, "Emission") : null);
                // Import the optional ground-only example too, without replacing the full emission map.
                if (_draw.sortingOrder == 0) ImportLabMap(_draw, "Ground");
                CommonShader2D.RefreshMaps(_mat);
                Assert.That(_mat.GetVector("_AssignedMaps"), Is.EqualTo(new Vector4(1, 1, _i == 0 ? 1 : 0, 0)));
                CommonShader2D.BindNew(_draw, _mat);
                _mat.SetFloat("_UseMaskMap", 0);
            }
            void SetEmission(float strength)
            {
                _surfaces[0].SetFloat("_UseHDR", strength > 0 ? 1 : 0);
                _surfaces[0].SetFloat("_EmissionStrength", strength);
                _surfaces[1].SetFloat("_UseHDR", 0);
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
                    Assert.That(_mat.GetFloat("_UseHDR") > 0, Is.EqualTo(emission && _i == 0));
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
            Light2D _probe = Point("Sweep", Vector3.zero, new Color(1, 0.64f, 0.3f), 2.6f, 930, 252);
            Light2D _fill = Point("Cool fill", Position(410, 450), new Color(0.22f, 0.68f, 1), 2.35f, 875, 235);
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
                            CheckNormalCoverage(raw);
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
            Light2D _flash = _sky.AddComponent<Light2D>();
            _flash.blendStyleIndex = 3; // URP 17.7 Additive with Mask, R.
            _flash.lightType = Light2D.LightType.Point;
            _flash.pointLightOuterRadius = 3;
            _flash.pointLightInnerRadius = 2;
            _flash.color = Color.white;
            StormLight _storm = _sky.AddComponent<StormLight>();
            _sky.SetActive(true);
            yield return null;
            float[,] _upperEdge = new float[2, 5];
            float[,] _shelf = new float[2, 5];
            for (int _on = 0; _on <= 1; ++_on)
            {
                for (int _i = 0; _i <= 4; ++_i)
                {
                    _storm.Sample(StormLight.Duration * (4 - _i) / 4f);
                    SetBoth("_UseMaskMap", _i == 0 ? 0 : _on);
                    CheckSolo(false, _on == 1 && _i > 0, false, _flash);
                    // The strike must stay dark when the receiver disables its mask.
                    Frame(camera, $"lab/mask-0-{_i}", _on == 1, raw =>
                    {
                        _upperEdge[_on, _i] = raw.GetPixel(231, Height - 1 - 393).r;
                        _shelf[_on, _i] = raw.GetPixel(1030, Height - 1 - 570).b;
                        if (_on == 1 && _i == 4) CheckSelective(raw, true);
                    });
                }
            }
            Debug.Log($"Lab lamp upper edge R rest={_upperEdge[1,0]:F5} peak={_upperEdge[1,4]:F5} shelf B rest={_shelf[1,0]:F5} disabled={_shelf[0,4]:F5} protected={_shelf[1,4]:F5}");
            Assert.That(_upperEdge[1, 0], Is.Zero.Within(0.001f));
            Assert.That(_shelf[1, 4], Is.Zero.Within(0.001f));
            Assert.That(_upperEdge[1, 4], Is.GreaterThan(_upperEdge[1, 0] + 0.03f));
            Assert.That(_shelf[0, 4], Is.Zero.Within(0.001f));
            Assert.That(_upperEdge[0, 4], Is.Zero.Within(0.001f));
            // A deterministic camera sequence samples the same curve as the Play Mode clock.
            void RecordStorm(string view)
            {
                const int Fps = 25;
                int _steps = Mathf.RoundToInt(StormLight.Duration * Fps);
                float _previous = float.PositiveInfinity;
                for (int _i = -1; _i <= _steps; ++_i)
                {
                    _storm.Sample(_i < 0 ? StormLight.Duration : _i / (float)Fps);
                    Frame(camera, $"storm/{view}-{_i + 1:D2}", true, raw =>
                    {
                        if (view != "mask" || _i < 0) return;
                        float _edge = raw.GetPixel(231, Height - 1 - 393).r;
                        if (_i == 0) Assert.That(_edge, Is.GreaterThan(0.3f));
                        Assert.That(_edge, Is.LessThanOrEqualTo(_previous + 0.0001f));
                        _previous = _edge;
                    });
                }
                Assert.That(_flash.intensity, Is.Zero);
            }
            RecordStorm("mask");
            Frame(camera, "After flash", false, raw => Assert.That(raw.GetPixel(231, Height - 1 - 393).r, Is.EqualTo(_upperEdge[1, 0]).Within(0.01f)));
            _sky.SetActive(false);
            _flash.lightType = Light2D.LightType.Global;
            SetBoth("_UseMaskMap", 0);
            SetBoth("_ReceiveLights", 0);
            yield return null;
            const float EmissionStrength = 6;
            const float SceneBloom = 0.75f;
            float[] _stone = new float[5];
            float[] _seam = new float[5];
            for (int _i = 0; _i <= 4; ++_i)
            {
                SetEmission(EmissionStrength * _i / 4);
                CheckSolo(false, false, _i > 0);
                var _road = Frame(camera, $"lab/hdr-0-{_i}", true, raw =>
                {
                    if (_i == 4) CheckSelective(raw, false);
                    _stone[_i] = raw.GetPixel(750, Height - 1 - 825).g;
                    _seam[_i] = raw.GetPixel(947, Height - 1 - 846).g;
                });
                Assert.That(_road.LampRed, Is.Zero.Within(0.001f));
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
            _storm.bolt = ImportBolt();
            SetEmission(EmissionStrength);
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
            _storm.Sample(StormLight.Duration);
            EditorApplication.QueuePlayerLoopUpdate();
            yield return null;
            yield return null;
            void FullScene(string key, int step)
            {
                Assert.That(_ambient.isActiveAndEnabled && _contact.enabled && _data.renderPostProcessing);
                Assert.That(_bloom.intensity.value, Is.EqualTo(SceneBloom));
                for (int _i = 0; _i < _draws.Length; ++_i)
                    Assert.That(_draws[_i].sprite, Is.SameAs(_art[_i]));
                Assert.That(_storm.bolt.enabled, Is.EqualTo(_flash.intensity > 0));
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
                _storm.Sample(StormLight.Duration * (4 - _i) / 4f);
                FullScene("mask", _i);
            }
            RecordStorm("full");
            for (int _i = 0; _i <= 4; ++_i)
            {
                SetEmission(EmissionStrength * _i / 4);
                FullScene("hdr", _i);
            }
            // Vary only the input source. Keep the lit rig, exposure and Bloom fixed.
            // The lamp shares the background sprite, so only its authored matte selects it.
            Texture[] _normals = Array.ConvertAll(_surfaces, m => m.GetTexture("_NormalMap"));
            Texture[] _masks = Array.ConvertAll(_surfaces, m => m.GetTexture("_MaskTex"));
            Texture _emission = _surfaces[0].GetTexture("_EmissionMap");
            for (int _normal = 0; _normal < 3; ++_normal)
            for (int _maskSource = 0; _maskSource < 3; ++_maskSource)
            for (int _hdr = 0; _hdr < 3; ++_hdr)
            {
                SetBoth("_UseNormalMap", _normal > 0 ? 1 : 0);
                SetEmission(_hdr > 0 ? EmissionStrength : 0);
                for (int _i = 0; _i < _surfaces.Length; ++_i)
                {
                    Material _target = _surfaces[_i];
                    _target.SetTexture("_NormalMap", _normal == 2 ? _normals[_i] : null);
                    _target.SetTexture("_MaskTex", _maskSource == 2 ? _masks[_i] : null);
                    _target.SetFloat("_UseMaskMap", _maskSource == 2 || (_maskSource == 1 && _i == 1) ? 1 : 0);
                    _target.SetTexture("_EmissionMap", _hdr == 2 && _i == 0 ? _emission : null);
                    CommonShader2D.RefreshMaps(_target);
                }
                _storm.Sample(_maskSource == 0 ? StormLight.Duration : 0);
                Frame(camera, $"lab/material-{_normal}{_maskSource}{_hdr}", true);
            }
            // The last capture restores all assigned artwork.
            Debug.Log("Lab material sources=27 off/auto/map");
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
                    SetEmission(Enabled(2) ? EmissionStrength : 0);
                    _storm.Sample(Enabled(4) ? 0f : StormLight.Duration);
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
            foreach (Material _mat in _surfaces) if (_mat) Object.DestroyImmediate(_mat);
        }
    }
}
