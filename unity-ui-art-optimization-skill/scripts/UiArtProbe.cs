using System;
using System.Collections.Generic;
using System.IO;
using System.Linq;
using UnityEditor;
using UnityEngine;
using UnityEngine.Experimental.Rendering;
using UnityEngine.UI;
using Object = UnityEngine.Object;

// Editor-only. Copy to Assets/<asset_tag>/Editor in the disposable replay project.
public static class UiArtProbe
{
    [Serializable]
    private sealed class Layer
    {
        public string file;
        public string type;
        public int[] border;
        public string tint;
        public int side;
    }

    [Serializable]
    private sealed class Sample
    {
        public int width, height;
        public Layer original;
        public Layer[] parts;
    }

    [Serializable]
    private sealed class Group
    {
        public bool keepImports;
        public bool compressParts;
        public Sample[] samples;
    }

    public static void Run()
    {
        string root = Environment.GetEnvironmentVariable("UNITY_TASK_RUN");
        string tag = Environment.GetEnvironmentVariable("UNITY_TEST_ASSET_TAG");
        if (Path.GetFullPath("Assets") != Path.Combine(root, "Project", "Assets") || string.IsNullOrEmpty(tag)) throw new InvalidOperationException("Expected the tagged replay project");
        if (EditorUserBuildSettings.activeBuildTarget != BuildTarget.WebGL || QualitySettings.activeColorSpace != ColorSpace.Gamma) throw new InvalidOperationException("Replay requires WebGL and Gamma");
        string[] plans = Directory.GetFiles("Assets/" + tag, "probe.json", SearchOption.AllDirectories);
        if (plans.Length == 0) throw new InvalidOperationException("No replay cases");
        foreach (string plan in plans)
        {
            string directory = Path.GetDirectoryName(plan);
            Group group = JsonUtility.FromJson<Group>(File.ReadAllText(plan));
            string output = Directory.CreateDirectory(Path.Combine(root, "results", Path.GetFileName(directory))).FullName;
            Dictionary<string, Sprite> sprites = new Dictionary<string, Sprite>();
            foreach (Sample sample in group.samples)
            {
                Load(directory, sample.original, sprites, group.keepImports);
                foreach (Layer layer in sample.parts) Load(directory, layer, sprites, false, group.compressParts);
            }

            Build(output, "before", group.samples.Select(sample => sample.original), sprites);
            Build(output, "after", group.samples.SelectMany(sample => sample.parts), sprites);
            for (int i = 0; i < group.samples.Length; i++)
            {
                Sample sample = group.samples[i];
                string prefix = Path.Combine(output, i + "-");
                Capture(prefix + "before", sample, new[] { sample.original }, sprites);
                Capture(prefix + "after", sample, sample.parts, sprites);
                if (group.keepImports) CaptureSource(prefix + "source", sample, directory);
            }
        }
    }

    private static void Load(string directory, Layer layer, Dictionary<string, Sprite> sprites, bool keep, bool compress = false)
    {
        if (sprites.ContainsKey(layer.file)) return;
        string path = Path.Combine(directory, layer.file);
        if (!keep)
        {
            TextureImporter importer = (TextureImporter)AssetImporter.GetAtPath(path);
            importer.textureType = TextureImporterType.Sprite;
            importer.spriteImportMode = SpriteImportMode.Single;
            TextureImporterSettings settings = new TextureImporterSettings();
            importer.ReadTextureSettings(settings);
            settings.spriteMeshType = SpriteMeshType.FullRect;
            importer.SetTextureSettings(settings);
            importer.spritePixelsPerUnit = 100;
            importer.spriteBorder = new Vector4(layer.border[0], layer.border[1], layer.border[2], layer.border[3]);
            importer.npotScale = TextureImporterNPOTScale.None;
            importer.mipmapEnabled = false;
            importer.alphaIsTransparency = false;
            importer.textureCompression = TextureImporterCompression.Uncompressed;
            importer.wrapMode = layer.type == "Tiled" ? TextureWrapMode.Repeat : TextureWrapMode.Clamp;
            importer.filterMode = FilterMode.Bilinear;
            if (compress)
            {
                TextureImporterPlatformSettings web = importer.GetPlatformTextureSettings("WebGL");
                web.overridden = true;
                web.format = TextureImporterFormat.ASTC_4x4;
                web.compressionQuality = 100;
                importer.SetPlatformTextureSettings(web);
            }
            importer.SaveAndReimport();
        }

        Sprite sprite = AssetDatabase.LoadAllAssetsAtPath(path).OfType<Sprite>().Single();
        Texture2D texture = sprite.texture;
        if ((!keep && sprite.pixelsPerUnit != 100) || sprite.rect != new Rect(0, 0, texture.width, texture.height) || texture.mipmapCount != 1) throw new InvalidDataException($"{path} {sprite.rect} {texture.width}x{texture.height} ppu={sprite.pixelsPerUnit} mips={texture.mipmapCount}");
        uint bytes = GraphicsFormatUtility.ComputeMipmapSize(texture.width, texture.height, texture.graphicsFormat);
        Debug.Log($"UI_ART {path} {texture.width}x{texture.height} {texture.graphicsFormat} level0={bytes} ppu={sprite.pixelsPerUnit} border={sprite.border}");
        sprites.Add(layer.file, sprite);
    }

    private static void Build(string output, string label, IEnumerable<Layer> layers, Dictionary<string, Sprite> sprites)
    {
        string folder = Directory.CreateDirectory(Path.Combine(output, label)).FullName;
        string[] paths = layers.Select(layer => AssetDatabase.GetAssetPath(sprites[layer.file])).Distinct().OrderBy(path => path).ToArray();
        AssetBundleBuild group = new AssetBundleBuild { assetBundleName = "art", assetNames = paths };
        BuildAssetBundleOptions options = BuildAssetBundleOptions.ChunkBasedCompression | BuildAssetBundleOptions.ForceRebuildAssetBundle | BuildAssetBundleOptions.StrictMode;
        if (BuildPipeline.BuildAssetBundles(folder, new[] { group }, options, BuildTarget.WebGL) == null) throw new InvalidDataException(folder);
        long bytes = new FileInfo(Path.Combine(folder, "art")).Length;
        Debug.Log($"UI_ART {folder} count={paths.Length} bundle={bytes}");
    }

    private static void CaptureSource(string name, Sample sample, string directory)
    {
        Texture2D texture = new Texture2D(2, 2, TextureFormat.RGBA32, false);
        if (!texture.LoadImage(File.ReadAllBytes(Path.Combine(directory, sample.original.file)))) throw new InvalidDataException(sample.original.file);
        texture.wrapMode = TextureWrapMode.Clamp;
        Sprite sprite = Sprite.Create(texture, new Rect(0, 0, texture.width, texture.height), Vector2.one / 2, 100, 0, SpriteMeshType.FullRect);
        Capture(name, sample, new[] { sample.original }, new Dictionary<string, Sprite> { [sample.original.file] = sprite });
        Object.DestroyImmediate(sprite);
        Object.DestroyImmediate(texture);
    }

    private static void Capture(string name, Sample sample, Layer[] layers, Dictionary<string, Sprite> sprites)
    {
        GameObject host = new GameObject("Probe", typeof(RectTransform), typeof(Canvas)) { layer = 31 };
        Camera camera = new GameObject("Probe camera").AddComponent<Camera>();
        RenderTexture target = new RenderTexture(sample.width, sample.height, 24);
        RenderTexture previous = RenderTexture.active;
        Texture2D capture = new Texture2D(sample.width, sample.height, TextureFormat.RGBA32, false);
        try
        {
            camera.enabled = false;
            camera.orthographic = true;
            camera.transform.position = Vector3.back * 10;
            camera.orthographicSize = sample.height / 2f;
            camera.targetTexture = target;
            camera.cullingMask = 1 << 31;
            camera.clearFlags = CameraClearFlags.SolidColor;
            camera.backgroundColor = new Color32(24, 31, 48, 255);
            Canvas canvas = host.GetComponent<Canvas>();
            canvas.renderMode = RenderMode.WorldSpace;
            canvas.referencePixelsPerUnit = 100;
            canvas.worldCamera = camera;
            Vector2 size = new Vector2(sample.width, sample.height);
            ((RectTransform)host.transform).sizeDelta = size;
            foreach (Layer layer in layers)
            {
                GameObject item = new GameObject(layer.file, typeof(RectTransform), typeof(Image)) { layer = 31 };
                Image image = item.GetComponent<Image>();
                image.rectTransform.SetParent(host.transform, false);
                image.rectTransform.sizeDelta = layer.side > 0 ? Vector2.one * layer.side : size;
                image.sprite = sprites[layer.file];
                image.type = Enum.Parse<Image.Type>(layer.type);
                if (!ColorUtility.TryParseHtmlString(layer.tint, out Color tint)) throw new InvalidDataException(layer.tint);
                image.color = tint;
                image.raycastTarget = false;
            }

            Canvas.ForceUpdateCanvases();
            camera.Render();
            int vertices = 0;
            foreach (Image image in host.GetComponentsInChildren<Image>())
            {
                Mesh mesh = image.canvasRenderer.GetMesh();
                if (!mesh || mesh.vertexCount == 0 || image.material.shader.name != "UI/Default") throw new InvalidOperationException(image.name);
                vertices += mesh.vertexCount;
            }
            RenderTexture.active = target;
            capture.ReadPixels(new Rect(0, 0, sample.width, sample.height), 0, 0);
            capture.Apply();
            File.WriteAllBytes(name + ".png", capture.EncodeToPNG());
            Debug.Log($"UI_ART {name} layers={layers.Length} vertices={vertices}");
        }
        finally
        {
            RenderTexture.active = previous;
            camera.targetTexture = null;
            Object.DestroyImmediate(capture);
            Object.DestroyImmediate(target);
            Object.DestroyImmediate(host);
            Object.DestroyImmediate(camera.gameObject);
        }
    }
}
