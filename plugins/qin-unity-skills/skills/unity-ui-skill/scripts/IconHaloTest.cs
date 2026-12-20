using System;
using System.Collections;
using System.IO;
using NUnit.Framework;
using Qin.ElementFrames;
using UnityEngine;
using UnityEngine.TestTools;
using UnityEngine.UIElements;
using Object = UnityEngine.Object;

public sealed class IconHaloTest
{
    private static void Read(RenderTexture target, Texture2D pixels)
    {
        RenderTexture previous = RenderTexture.active;
        try
        {
            RenderTexture.active = target;
            pixels.ReadPixels(new Rect(0, 0, target.width, target.height), 0, 0, false);
        }
        finally
        {
            RenderTexture.active = previous;
        }
    }

    [UnityTest]
    public IEnumerator IconHalos()
    {
        string folder = Path.Combine(Environment.GetEnvironmentVariable("QIN_FRAME_OUTPUT"), "Halo");
        Directory.CreateDirectory(folder);
        GameObject host = new GameObject("Icon halo test");
        host.SetActive(false);
        IconHaloPreview preview = host.AddComponent<IconHaloPreview>();
        RenderTexture target = new RenderTexture(640, 320, 24, RenderTextureFormat.ARGB32);
        RenderTexture tall = new RenderTexture(320, 640, 24, RenderTextureFormat.ARGB32);
        Texture2D pixels = new Texture2D(640, 320, TextureFormat.RGB24, false);
        try
        {
            target.Create();
            tall.Create();
            preview.target = target;
            preview.scrub = true;
            host.SetActive(true);
            for (int i = 0; i < 8; i++) yield return null;
            Button button = preview.Notes;
            Rect box = button.worldBound;
            Assert.AreEqual(180, box.width, 1f);
            Assert.AreSame(button, button.panel.Pick(box.center));
            Assert.AreNotSame(button, button.panel.Pick(box.center + Vector2.right * 115));
            Assert.AreEqual(PickingMode.Ignore, button[0].pickingMode);
            Event mouse = new Event { mousePosition = box.center, button = 0, clickCount = 1, type = EventType.MouseDown };
            using (PointerDownEvent down = PointerDownEvent.GetPooled(mouse)) button.SendEvent(down);
            mouse.type = EventType.MouseUp;
            using (PointerUpEvent up = PointerUpEvent.GetPooled(mouse)) button.SendEvent(up);
            Assert.IsFalse(preview.scrub, "Click reaches the icon exactly once");
            preview.scrub = true;
            byte[] buffer = new byte[640 * 320 * 3];
            using (FileStream file = File.Create(Path.Combine(folder, "loop.rgb")))
            {
                for (int tick = 0; tick <= 180; tick++)
                {
                    preview.seconds = tick / 30f;
                    yield return null;
                    yield return null;
                    Read(target, pixels);
                    pixels.GetRawTextureData<byte>().CopyTo(buffer);
                    file.Write(buffer, 0, buffer.Length);
                }
            }
            foreach (HaloMotion motion in new[] { HaloMotion.Orbit, HaloMotion.Flow, HaloMotion.None })
            {
                preview.motion = motion;
                preview.seconds = 1.2f;
                yield return null;
                yield return null;
                Read(target, pixels);
                File.WriteAllBytes(Path.Combine(folder, motion + ".png"), pixels.EncodeToPNG());
            }
            preview.motion = HaloMotion.Both;
            foreach (FrameLayers layer in new[] { FrameLayers.Edge, FrameLayers.Detail, FrameLayers.Light })
            {
                preview.layers = layer;
                yield return null;
                yield return null;
                Read(target, pixels);
                File.WriteAllBytes(Path.Combine(folder, "only" + layer + ".png"), pixels.EncodeToPNG());
                preview.layers = FrameLayers.All ^ layer;
                yield return null;
                yield return null;
                Read(target, pixels);
                File.WriteAllBytes(Path.Combine(folder, "omit" + layer + ".png"), pixels.EncodeToPNG());
            }
            preview.layers = FrameLayers.All;
            preview.visibility = .5f;
            yield return null;
            yield return null;
            Read(target, pixels);
            File.WriteAllBytes(Path.Combine(folder, "half.png"), pixels.EncodeToPNG());
            preview.visibility = 0;
            yield return null;
            yield return null;
            Read(target, pixels);
            File.WriteAllBytes(Path.Combine(folder, "off.png"), pixels.EncodeToPNG());
            preview.visibility = 1;
            preview.target = tall;
            for (int i = 0; i < 6; i++) yield return null;
            Assert.Greater(preview.Runes.worldBound.yMin, button.worldBound.yMax);
            Assert.AreSame(button, button.panel.Pick(button.worldBound.center));
            preview.target = target;
            preview.enabled = false;
            yield return null;
            preview.enabled = true;
            for (int i = 0; i < 8; i++) yield return null;
            Read(target, pixels);
            File.WriteAllBytes(Path.Combine(folder, "again.png"), pixels.EncodeToPNG());
            File.WriteAllText(Path.Combine(folder, "device.txt"), Application.unityVersion + " " + SystemInfo.graphicsDeviceType + " " + SystemInfo.graphicsDeviceName);
        }
        finally
        {
            host.SetActive(false);
            Object.Destroy(host);
            Object.Destroy(pixels);
            Object.Destroy(target);
            Object.Destroy(tall);
        }
    }
}
