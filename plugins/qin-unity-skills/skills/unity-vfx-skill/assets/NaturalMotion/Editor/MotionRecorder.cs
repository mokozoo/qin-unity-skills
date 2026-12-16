using System;
using System.Globalization;
using System.IO;
using UnityEditor;
using UnityEngine;
using UnityEngine.Rendering;

namespace Qin.NaturalMotion
{
    public static class MotionRecorder
    {
        [MenuItem("Tools/Qin/Set up motion preview")]
        public static void Preview()
        {
            GameObject host = new GameObject("Natural Motion", typeof(Camera), typeof(NaturalMotionPlayer));
            Undo.RegisterCreatedObjectUndo(host, "Create motion preview");
            Camera camera = host.GetComponent<Camera>();
            camera.cullingMask = 0;
            camera.clearFlags = CameraClearFlags.SolidColor;
            camera.depth = 100;
            Selection.activeGameObject = host;
        }

        // Called by the tagged replay. The runtime and this recorder draw the same state.
        public static void Record()
        {
            CultureInfo.CurrentCulture = CultureInfo.InvariantCulture;
            if (SystemInfo.graphicsDeviceType == GraphicsDeviceType.Null || GraphicsSettings.currentRenderPipeline)
                throw new InvalidOperationException("Use a graphics-enabled Built-in receiver.");
            string directory = Environment.GetEnvironmentVariable("QIN_MOTION_OUTPUT");
            if (string.IsNullOrWhiteSpace(directory) || Directory.Exists(directory)) throw new InvalidOperationException("Select a fresh output directory.");
            Directory.CreateDirectory(directory);
            int width = int.Parse(Environment.GetEnvironmentVariable("QIN_MOTION_WIDTH") ?? "1280");
            int height = width * 9 / 16;
            RenderTexture target = RenderTexture.GetTemporary(width, height, 0, RenderTextureFormat.ARGB32, RenderTextureReadWrite.Linear);
            Texture2D pixels = new Texture2D(width, height, TextureFormat.RGB24, false, true);
            byte[] frame = new byte[width * height * 3];
            try
            {
                File.WriteAllText(Path.Combine(directory, "device.txt"), Application.unityVersion + " " + SystemInfo.graphicsDeviceType + " " + SystemInfo.graphicsDeviceName);
                foreach (Subject shot in Enum.GetValues(typeof(Subject)))
                {
                    string folder = Path.Combine(directory, shot.ToString());
                    Directory.CreateDirectory(folder);
                    int sample = shot switch
                    {
                        Subject.Water => 44,
                        Subject.Feather => 140,
                        Subject.Stream => 136,
                        Subject.Lightning => 56,
                        Subject.Fountain => 183,
                        _ => throw new ArgumentOutOfRangeException()
                    };
                    File.WriteAllText(Path.Combine(folder, "sample.txt"), sample.ToString());
                    using MotionScene scene = MotionScene.Create(shot, 37);
                    using StreamWriter field = shot == Subject.Water ? new StreamWriter(Path.Combine(folder, "field.csv")) : null;
                    using FileStream pulse = shot == Subject.Fountain ? File.Create(Path.Combine(folder, "pulse.rgb")) : null;
                    using FileStream frames = File.Create(Path.Combine(folder, "frames.rgb"));
                    using StreamWriter trace = new StreamWriter(Path.Combine(folder, "trace.csv"));
                    int length = Mathf.RoundToInt(60 * scene.Duration);
                    for (int index = 0; index < length; index++)
                    {
                        if (scene is Water water && index % 3 == 0)
                            field.WriteLine($"{index},{Probe(water)}");
                        if (pulse != null && index >= 141 && index < 261)
                        {
                            Capture(scene, target, pixels, Layers.Body);
                            pixels.GetRawTextureData<byte>().CopyTo(frame);
                            pulse.Write(frame, 0, frame.Length);
                        }
                        if (index == sample)
                        {
                            Capture(scene, target, pixels, Layers.None);
                            File.WriteAllBytes(Path.Combine(folder, "none.png"), pixels.EncodeToPNG());
                            foreach (Layers layer in new[] { Layers.Body, Layers.Detail, Layers.Light })
                            {
                                Capture(scene, target, pixels, layer);
                                File.WriteAllBytes(Path.Combine(folder, "only" + layer + ".png"), pixels.EncodeToPNG());
                                Capture(scene, target, pixels, Layers.All ^ layer);
                                File.WriteAllBytes(Path.Combine(folder, "omit" + layer + ".png"), pixels.EncodeToPNG());
                            }
                        }
                        Capture(scene, target, pixels, Layers.All);
                        if (index == sample) File.WriteAllBytes(Path.Combine(folder, "reference.png"), pixels.EncodeToPNG());
                        pixels.GetRawTextureData<byte>().CopyTo(frame);
                        frames.Write(frame, 0, frame.Length);
                        Vector4 v = scene.Reading;
                        trace.WriteLine($"{index},{v.x:R},{v.y:R},{v.z:R},{v.w:R}");
                        scene.Advance();
                        scene.Advance();
                    }
                    foreach (bool control in new[] { true, false })
                    {
                        using MotionScene other = MotionScene.Create(shot, control ? 37 : 91, control);
                        for (int tick = 0; tick < sample * 2; tick++) other.Advance();
                        if (other is Water pool && control)
                            File.WriteAllText(Path.Combine(folder, "noImpulse.csv"), Probe(pool));
                        Capture(other, target, pixels, Layers.All);
                        File.WriteAllBytes(Path.Combine(folder, control ? "control.png" : "seed.png"), pixels.EncodeToPNG());
                        File.WriteAllText(Path.Combine(folder, control ? "control.txt" : "seed.txt"), other.Reading.ToString("F6"));
                    }
                    Debug.Log($"Recorded {shot} {length} frames");
                }
                foreach (Shader shader in Resources.LoadAll<Shader>("QinMotion"))
                {
                    if (ShaderUtil.ShaderHasError(shader)) throw new InvalidOperationException("Shader compile error " + shader.name);
                }
            }
            finally
            {
                RenderTexture.ReleaseTemporary(target);
                UnityEngine.Object.DestroyImmediate(pixels);
            }
        }

        // Read the physical field before shading. Measurements are Editor-only.
        static string Probe(Water water)
        {
            RenderTexture previous = RenderTexture.active;
            Texture2D row = new Texture2D(128, 1, TextureFormat.RGBAFloat, false, true);
            try
            {
                RenderTexture.active = water.Field;
                row.ReadPixels(new Rect(192, 192, 128, 1), 0, 0, false);
                return $"{row.GetPixel(0, 0).r:R},{row.GetPixel(32, 0).r:R},{row.GetPixel(64, 0).r:R},{row.GetPixel(96, 0).r:R}";
            }
            finally
            {
                RenderTexture.active = previous;
                UnityEngine.Object.DestroyImmediate(row);
            }
        }

        static void Capture(MotionScene scene, RenderTexture target, Texture2D pixels, Layers layers)
        {
            RenderTexture previous = RenderTexture.active;
            try
            {
                scene.Draw(target, layers);
                RenderTexture.active = target;
                pixels.ReadPixels(new Rect(0, 0, target.width, target.height), 0, 0, false);
            }
            finally
            {
                RenderTexture.active = previous;
            }
        }
    }
}
