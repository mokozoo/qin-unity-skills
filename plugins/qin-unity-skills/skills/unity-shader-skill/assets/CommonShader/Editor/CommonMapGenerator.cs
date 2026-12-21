using System;
using System.IO;
using Qin.Lighting2D.Examples;
using UnityEditor;
using UnityEngine;

namespace Qin.Lighting2D
{
    public static class CommonMapGenerator
    {
        private const string Menu = "Assets/Qin/Generate Common 2D Maps";

        [MenuItem(Menu, true)]
        private static bool CanGenerate() => IsSource(AssetDatabase.GetAssetPath(Selection.activeObject));

        [MenuItem(Menu)]
        private static void GenerateSelected()
        {
            string[] _maps = Generate(AssetDatabase.GetAssetPath(Selection.activeObject));
            EditorGUIUtility.PingObject(AssetDatabase.LoadAssetAtPath<Texture2D>(_maps[0]));
            Debug.Log("Generated Common 2D maps\n" + string.Join("\n", _maps));
        }

        private static bool IsSource(string path)
        {
            if (string.IsNullOrEmpty(path) || !path.StartsWith("Assets/", StringComparison.Ordinal)
                || path.Contains("..") || path.Contains("\\")) return false;
            string _extension = Path.GetExtension(path).ToLowerInvariant();
            return _extension == ".png" || _extension == ".jpg" || _extension == ".jpeg";
        }

        // Read the original file, never change its Read/Write flag, import scale or sprite metadata.
        public static string[] Generate(string source)
        {
            if (!IsSource(source)) throw new ArgumentException("Select a PNG or JPEG under Assets.");
            Texture2D _image = new Texture2D(2, 2, TextureFormat.RGBA32, false, true);
            try
            {
                if (!_image.LoadImage(File.ReadAllBytes(source))) throw new InvalidDataException(source);
                int _width = _image.width, _height = _image.height;
                var _maps = SurfaceMaps.Bake(_image.GetPixels32(), _width, _height);
                string _stem = Path.ChangeExtension(source, null);
                _image.Reinitialize(_width, _height, TextureFormat.RGB24, false);

                string Save(string suffix, Color32[] pixels, bool normal = false)
                {
                    string _path = AssetDatabase.GenerateUniqueAssetPath(_stem + suffix + ".png");
                    _image.SetPixels32(pixels);
                    _image.Apply(false);
                    byte[] _png = _image.EncodeToPNG();
                    using (FileStream _stream = File.Open(_path, FileMode.CreateNew, FileAccess.Write))
                        _stream.Write(_png, 0, _png.Length);
                    AssetDatabase.ImportAsset(_path, ImportAssetOptions.ForceSynchronousImport);
                    TextureImporter _import = (TextureImporter)AssetImporter.GetAtPath(_path);
                    _import.textureType = normal ? TextureImporterType.NormalMap : TextureImporterType.Default;
                    _import.convertToNormalmap = false;
                    _import.sRGBTexture = false;
                    _import.npotScale = TextureImporterNPOTScale.None;
                    _import.wrapMode = TextureWrapMode.Clamp;
                    _import.mipmapEnabled = false;
                    _import.textureCompression = TextureImporterCompression.Uncompressed;
                    _import.maxTextureSize = Mathf.Max(_import.maxTextureSize, Mathf.NextPowerOfTwo(Mathf.Max(_width, _height)));
                    _import.SaveAndReimport();
                    return _path;
                }

                return new[] { Save("_Normal", _maps.normal, true), Save("_Mask", _maps.mask), Save("_Emission", _maps.emission) };
            }
            finally
            {
                UnityEngine.Object.DestroyImmediate(_image);
            }
        }
    }
}
