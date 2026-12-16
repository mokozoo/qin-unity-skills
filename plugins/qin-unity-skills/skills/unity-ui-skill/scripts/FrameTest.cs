using System;
using System.Collections;
using System.IO;
using NUnit.Framework;
using UnityEngine;
using UnityEngine.TestTools;
using UnityEngine.UIElements;
using Qin.ElementFrames;
using Object = UnityEngine.Object;

public sealed class FrameTest
{
    GameObject host;
    FrameGallery gallery;
    RenderTexture target;
    Texture2D pixels;
    string output;

    [SetUp]
    public void SetUp()
    {
        output = Environment.GetEnvironmentVariable("QIN_FRAME_OUTPUT");
        Directory.CreateDirectory(output);
        host = new GameObject("Frame replay");
        host.SetActive(false);
        gallery = host.AddComponent<FrameGallery>();
        gallery.scrub = true;
        Resize(1280, 720);
        host.SetActive(true);
    }

    void Resize(int w, int h)
    {
        Object.Destroy(target);
        Object.Destroy(pixels);
        target = new RenderTexture(w, h, 24, RenderTextureFormat.ARGB32);
        target.Create();
        gallery.target = target;
        pixels = new Texture2D(w, h, TextureFormat.RGB24, false);
    }

    [TearDown]
    public void Release()
    {
        host.SetActive(false);
        Object.Destroy(host);
        Object.Destroy(target);
        Object.Destroy(pixels);
    }

    void Read()
    {
        RenderTexture previous = RenderTexture.active;
        RenderTexture.active = target;
        pixels.ReadPixels(new Rect(0, 0, target.width, target.height), 0, 0, false);
        RenderTexture.active = previous;
    }

    void Save(string name)
    {
        Read();
        File.WriteAllBytes(Path.Combine(output, name + ".png"), pixels.EncodeToPNG());
    }


    static IEnumerator Settle(int count = 3)
    {
        for (int i = 0; i < count; i++) yield return null;
    }

    void VerifyInput(int slot)
    {
        Button control = gallery.Control(slot);
        Rect hit = control.worldBound;
        IPanel panel = control.panel;
        Assert.AreSame(control, panel.Pick(hit.center), "Center");
        Assert.AreSame(control, panel.Pick(new Vector2(hit.xMin + 4, hit.center.y)), "Inside rim");
        Assert.AreNotSame(control, panel.Pick(new Vector2(hit.xMin - 8, hit.center.y)), "Outside rim");
        Assert.AreEqual(PickingMode.Ignore, control[0].pickingMode);
        Assert.IsFalse(control[0].focusable);
        int before = gallery.Activations;
        Event mouse = new Event { mousePosition = hit.center, button = 0, clickCount = 1, type = EventType.MouseDown };
        using (PointerDownEvent down = PointerDownEvent.GetPooled(mouse)) panel.Pick(hit.center).SendEvent(down);
        mouse.type = EventType.MouseUp;
        using (PointerUpEvent up = PointerUpEvent.GetPooled(mouse)) panel.Pick(hit.center).SendEvent(up);
        Assert.AreEqual(before + 1, gallery.Activations, "One action per click");
        Assert.AreEqual(hit, control.worldBound);
    }

    [UnityTest]
    public IEnumerator HitAndResize()
    {
        gallery.seconds = 1.34f;
        yield return Settle(7);
        Save("landscape");
        for (int i = 0; i < 3; i++) VerifyInput(i);
        gallery.seconds = 1.34f;
        Resize(720, 1280);
        yield return Settle(7);
        Save("portrait");
        for (int i = 0; i < 3; i++)
        {
            Assert.Greater(gallery.Control(i).layout.width, gallery.Control(i).layout.height);
            VerifyInput(i);
        }
        gallery.seconds = 1.34f;
        Resize(1280, 720);
        yield return Settle(7);
        Save("restored");
        gallery.Control(0).style.overflow = Overflow.Hidden;
        yield return Settle();
        Save("clipped");
        gallery.Control(0).style.overflow = Overflow.Visible;
        Button row = gallery.Control(0);
        VisualElement parent = row.parent;
        row.RemoveFromHierarchy();
        Assert.IsNull(gallery.Frame(0).Texture);
        parent.Insert(0, row);
        yield return Settle();
        Assert.IsNotNull(gallery.Frame(0).Texture);
        gallery.feedback = true;
        gallery.seconds = 1.34f;
        yield return Settle();
        for (int i = 0; i < 3; i++) VerifyInput(i);
        gallery.seconds = 1.34f;
        gallery.enabled = false;
        yield return Settle();
        gallery.enabled = true;
        yield return Settle(6);
        VerifyInput(1);
        File.WriteAllText(Path.Combine(output, "clicks.txt"), gallery.Activations.ToString());
    }

    [UnityTest]
    public IEnumerator LayersAndReplay()
    {
        File.WriteAllText(Path.Combine(output, "device.txt"), Application.unityVersion + " " + SystemInfo.graphicsDeviceType + " " + SystemInfo.graphicsDeviceName);
        for (int page = 0; page < 2; page++)
        {
            string name = page == 0 ? "Elements" : "Feedback";
            string folder = Path.Combine(output, name);
            Directory.CreateDirectory(folder);
            gallery.feedback = page == 1;
            gallery.seconds = 0;
            gallery.layers = FrameLayers.All;
            yield return Settle(6);
            yield return GalleryCapture.Record(Path.Combine(folder, "frames.rgb"), pixels, Read, t => gallery.seconds = t);
            gallery.seconds = 1.34f;
            yield return Settle();
            Save(name + "/all");
            gallery.driverEnabled = false;
            yield return Settle();
            Save(name + "/control");
            gallery.driverEnabled = true;
            gallery.seed = 59;
            yield return Settle();
            Save(name + "/seed");
            gallery.seed = 37;
            foreach (FrameLayers layer in new[] { FrameLayers.Edge, FrameLayers.Detail, FrameLayers.Light })
            {
                gallery.layers = layer;
                yield return Settle();
                Save(name + "/only" + layer);
                gallery.layers = FrameLayers.All ^ layer;
                yield return Settle();
                Save(name + "/omit" + layer);
            }
            gallery.layers = FrameLayers.None;
            yield return Settle();
            Save(name + "/none");
            gallery.layers = FrameLayers.All;
            yield return Settle();
            Save(name + "/again");
        }

        if (!GalleryCapture.Portrait) yield break;
        Resize(720, 1280);
        for (int page = 0; page < 2; page++)
        {
            gallery.feedback = page == 1;
            gallery.seconds = 0;
            yield return Settle(7);
            Assert.Greater(gallery.Control(1).worldBound.yMin, gallery.Control(0).worldBound.yMax);
            string folder = Path.Combine(output, page == 0 ? "Elements" : "Feedback");
            yield return GalleryCapture.Record(Path.Combine(folder, "portrait.rgb"), pixels, Read, t => gallery.seconds = t);
        }
    }
}
