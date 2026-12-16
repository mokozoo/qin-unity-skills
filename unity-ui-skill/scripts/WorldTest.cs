using System.Collections;
using System.IO;
using NUnit.Framework;
using Qin.WorldSpace;
using UnityEngine;
using UnityEngine.TestTools;

public sealed class WorldTest
{
    [UnityTest]
    public IEnumerator OrbitOcclusion()
    {
        string folder = Path.Combine(System.Environment.GetEnvironmentVariable("QIN_FRAME_OUTPUT"), "World");
        Directory.CreateDirectory(folder);
        GameObject host = new GameObject("World pair");
        host.SetActive(false);
        Camera camera = host.AddComponent<Camera>();
        camera.enabled = false;
        camera.targetTexture = new RenderTexture(1088, 544, 24, RenderTextureFormat.ARGB32);
        camera.targetTexture.Create();
        WorldComparison world = host.AddComponent<WorldComparison>();
        world.scrub = true;
        Texture2D frame = new Texture2D(1088, 544, TextureFormat.RGB24, false);
        byte[] rgb = new byte[1088 * 544 * 3];
        host.SetActive(true);
        yield return null;
        try
        {
            using FileStream stream = File.Create(Path.Combine(folder, "frames.rgb"));
            for (int i = 0; i < 240; i++)
            {
                world.seconds = i/60f;
                Capture(camera, world, frame);
                frame.GetRawTextureData<byte>().CopyTo(rgb);
                stream.Write(rgb, 0, rgb.Length);
                if (i != 60 && i != 180) continue;
                string prefix = Path.Combine(folder, i == 60 ? "back" : "front");
                File.WriteAllBytes(prefix + ".png", frame.EncodeToPNG());
                world.hideGems = true;
                Capture(camera, world, frame);
                File.WriteAllBytes(prefix + "Orbit.png", frame.EncodeToPNG());
                world.hideGems = false;
                world.hideOrbits = true;
                Capture(camera, world, frame);
                File.WriteAllBytes(prefix + "Gem.png", frame.EncodeToPNG());
                world.hideOrbits = false;
            }
        }
        finally
        {
            Object.Destroy(host);
            Object.Destroy(camera.targetTexture);
            Object.Destroy(frame);
        }
    }

    static void Capture(Camera camera, WorldComparison world, Texture2D frame)
    {
        world.Present();
        camera.Render();
        RenderTexture previous = RenderTexture.active;
        RenderTexture.active = camera.targetTexture;
        frame.ReadPixels(new Rect(0, 0, 1088, 544), 0, 0, false);
        RenderTexture.active = previous;
    }
}
