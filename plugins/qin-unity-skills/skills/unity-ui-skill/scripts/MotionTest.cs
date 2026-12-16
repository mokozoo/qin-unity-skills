using System;
using System.Collections;
using System.IO;
using NUnit.Framework;
using UnityEngine;
using UnityEngine.TestTools;
using UnityEngine.UIElements;
using Qin.MotionLab;
using Object = UnityEngine.Object;

public sealed class MotionTest
{
    GameObject host;
    MotionGallery gallery;
    RenderTexture target;
    Texture2D pixels;
    string output;

    [SetUp]
    public void SetUp()
    {
        output = Environment.GetEnvironmentVariable("QIN_MOTION_OUTPUT");
        Directory.CreateDirectory(output);
        host = new GameObject("UI Motion");
        host.SetActive(false);
        gallery = host.AddComponent<MotionGallery>();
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


    void Click(string name)
    {
        Button b=gallery.Root.Q<Button>(name);
        Rect hit=b.worldBound;
        Assert.Greater(hit.width,0);
        Assert.IsTrue(gallery.Root.worldBound.Contains(hit.center));
        Vector2 p=hit.center+new Vector2(hit.width*.16f,0);
        Assert.AreSame(b,b.panel.Pick(p),name);
        int before=gallery.Clicks;
        Event mouse=new Event {mousePosition=p, button=0, clickCount=1, type=EventType.MouseDown};
        using (PointerDownEvent down=PointerDownEvent.GetPooled(mouse)) b.SendEvent(down);
        mouse.type=EventType.MouseUp;
        using (PointerUpEvent up=PointerUpEvent.GetPooled(mouse)) b.SendEvent(up);
        Assert.AreEqual(before+1,gallery.Clicks);
    }

    [UnityTest,Timeout(420000)]
    public IEnumerator Capture()
    {
        for(int tab=0;tab<3;tab++)
        {
            gallery.page=tab;
            gallery.seconds=0;
            yield return Settle(6);
            yield return GalleryCapture.Record(Path.Combine(output, "group" + tab + ".rgb"), pixels, Read, t => gallery.seconds = t);
            gallery.seconds=1.07f;
            yield return Settle();
            Save("again"+tab);
            gallery.accents=false;
            yield return Settle();
            Save("quiet"+tab);
            gallery.accents=true;
            gallery.opacity=.5f;
            yield return Settle();
            Save("half"+tab);
            gallery.opacity=0;
            yield return Settle();
            Save("none"+tab);
            gallery.opacity=1;
            gallery.seconds=.22f;
            yield return Settle();
            gallery.seconds=1.07f;
            yield return Settle();
            Save("restart"+tab);
        }
        gallery.reducedMotion=true;
        gallery.testValue=true;
        for (int i=0;i<5;i++)
        {
            gallery.fill=i*.25f;
            yield return Settle();
            Save("level"+i);
        }
        gallery.reducedMotion=gallery.testValue=false;
        foreach (bool tall in new[]{false,true})
        {
            if (tall)
            {
                host.SetActive(false);
                Resize(720,1280);
                host.SetActive(true);
            }
            yield return Settle(6);
            if (tall && GalleryCapture.Portrait)
            {
                for (int group = 0; group < 3; group++)
                {
                    gallery.page = group;
                    gallery.seconds = 0;
                    yield return Settle(6);
                    Assert.Greater(gallery.Root.Q<Button>("second").worldBound.yMin,
                        gallery.Root.Q<Button>("first").worldBound.yMax);
                    string path = Path.Combine(output, "portrait" + group + ".rgb");
                    yield return GalleryCapture.Record(path, pixels, Read, t => gallery.seconds = t);
                }
            }
            foreach (string tab in new[]{"touch","rewards","meters"})
            {
                Click(tab);
                yield return Settle(4);
                foreach(string slot in new[]{"first","second","third"})
                {
                    gallery.seconds=1.87f;
                    yield return Settle();
                    Click(slot);
                    Assert.AreEqual(0f,gallery.seconds);
                    yield return Settle();
                }
                Assert.Greater(gallery.Tile(0).Origin.x,.14f);
                if (tall)
                {
                    gallery.seconds=1.82f;
                    yield return Settle();
                    Save("portrait-"+tab);
                }
            }
        }
        Assert.AreEqual(24,gallery.Clicks);
        MotionTile tile=gallery.Tile(0);
        host.SetActive(false);
        yield return null;
        Assert.IsNull(tile.Texture);
    }
}
