using System;
using System.Collections;
using System.IO;
using NUnit.Framework;
using UnityEngine;
using UnityEngine.Rendering.Universal;
using UnityEngine.SceneManagement;
using UnityEngine.TestTools;
using UnityEngine.UIElements;
using Qin.Spells;
using Object = UnityEngine.Object;

public sealed partial class SpellCapture
{
    const int W = 960, H = 540;
    Camera camera;
    Texture2D image;
    readonly byte[] readback = new byte[W * H * 3];
    RenderTexture target;
    SpellCast cast;

    void Save(Stream stream)
    {
        RenderTexture previous = RenderTexture.active;
        try
        {
            camera.Render();
            RenderTexture.active = target;
            image.ReadPixels(new Rect(0,0,W,H),0,0,false);
        }
        finally { RenderTexture.active = previous; }
        image.GetRawTextureData<byte>().CopyTo(readback);
        stream.Write(readback, 0, readback.Length);
    }

    IEnumerator Probe(Stream stream,Ability ability,uint seed=1729)
    {
        cast.Cast(ability,seed);
        for (int i=1;i<=115;i++)
        {
            cast.Step();
            yield return null;
            if (i==76 || i==92 || i==115) Save(stream);
        }
    }

    IEnumerator CheckButtons(GameObject root)
    {
        root.SetActive(false);
        SpellGallery gallery=root.AddComponent<SpellGallery>();
        gallery.cycle=false;
        gallery.target=target;
        root.SetActive(true);
        yield return null;
        yield return null;
        yield return Click(gallery);
    }

    IEnumerator Click(SpellGallery gallery)
    {
        foreach(int n in new[] {0,1,2,3,4})
        {
            Button b=gallery.Root.Q<Button>("slot"+n);
            Vector2 p=b.worldBound.center;
            Assert.AreSame(b,b.panel.Pick(p));
            Event mouse=new Event {mousePosition=p, button=0, clickCount=1, type=EventType.MouseDown};
            using (PointerDownEvent down=PointerDownEvent.GetPooled(mouse)) b.SendEvent(down);
            mouse.type=EventType.MouseUp;
            using (PointerUpEvent up=PointerUpEvent.GetPooled(mouse)) b.SendEvent(up);
            yield return null;
            Assert.AreEqual(n+1,gallery.Clicks);
            if (n==3)
            {
                for (int k=0;k<18;k++) cast.Step();
                Assert.IsFalse(cast.Playing);
            }
            else
            {
                Assert.IsTrue(cast.Playing);
                Assert.AreEqual((Ability)(n==4?0:n),cast.Current);
                for(int k=0;k<3;k++) cast.Step();
            }
        }
    }

    [UnityTest, Timeout(180000)]
    public IEnumerator EntryPoint()
    {
        int previous=Time.captureFramerate;
        Time.captureFramerate=60;
        try
        {
            yield return SceneManager.LoadSceneAsync("SpellLab",LoadSceneMode.Single);
            yield return null;
            SpellGallery gallery=Object.FindFirstObjectByType<SpellGallery>();
            Assert.IsNotNull(gallery);
            cast=gallery.GetComponent<SpellCast>();
            Assert.IsTrue(cast.Playing);
            int activated=0;
            cast.Activated+=which=>{ Assert.AreEqual(activated,(int)which); activated++; };
            for (int i=0;i<700;i++) yield return null;
            Assert.AreEqual(3,activated);
            cast.manual=true;
            gallery.cycle=false;
            yield return Click(gallery);
        }
        finally { Time.captureFramerate=previous; }
    }

    [UnityTest, Timeout(600000)]
    public IEnumerator Render()
    {
        GameObject root = new GameObject("Cast study");
        GameObject lens = new GameObject("View",typeof(Camera),typeof(UniversalAdditionalCameraData));
        lens.transform.SetParent(root.transform);
        lens.transform.localPosition=Vector3.back*10;
        camera=lens.GetComponent<Camera>();
        camera.orthographic=true;
        camera.orthographicSize=3;
        camera.clearFlags=CameraClearFlags.SolidColor;
        camera.backgroundColor=Color.black;
        camera.allowHDR=false;
        camera.enabled=true;
        target=new RenderTexture(W,H,24,RenderTextureFormat.ARGB32);
        target.Create();
        camera.targetTexture=target;
        image=new Texture2D(W,H,TextureFormat.RGB24,false);
        root.AddComponent<SpellStage>();
        cast=root.AddComponent<SpellCast>();
        cast.manual=true;
        int previousRate=Time.captureFramerate;
        Time.captureFramerate=60;
        string output=Environment.GetEnvironmentVariable("QIN_CAST_OUTPUT");
        try
        {
            yield return null;
            foreach (string name in Environment.GetEnvironmentVariable("SPELL_NAMES").Split(','))
            {
                Ability ability=(Ability)Enum.Parse(typeof(Ability),name);
                int activated=0;
                Action<Ability> callback=which=>{Assert.AreEqual(ability,which); ++activated;};
                cast.Activated+=callback;
                int maximum=0, count=0;
                using (var stream=File.Create(Path.Combine(output,name+".rgb")))
                {
                    cast.Cast(ability);
                    for (int i=0;i<=SpellCast.LastTick;i++)
                    {
                        if (i>0) cast.Step();
                        yield return null;
                        Save(stream);
                        maximum=Math.Max(maximum,cast.Vertices);
                        count=Math.Max(count,cast.ParticleCount);
                    }
                }
                File.WriteAllText(Path.Combine(output,name+".txt"),maximum+","+count+","+SystemInfo.graphicsDeviceType+","+SystemInfo.graphicsDeviceName);
                Assert.AreEqual(1,activated);
                Assert.IsFalse(cast.Playing);
                cast.Activated-=callback;
                string motion = Environment.GetEnvironmentVariable("TIDE_INPUT");
                if (ability==Ability.Tide && !string.IsNullOrEmpty(motion))
                {
                    float radius=cast.Radius, duration=cast.GatherSeconds;
                    string[] values=motion.Split(',');
                    cast.Radius=float.Parse(values[0], System.Globalization.CultureInfo.InvariantCulture);
                    cast.GatherSeconds=float.Parse(values[1], System.Globalization.CultureInfo.InvariantCulture);
                    using (var take=File.Create(Path.Combine(output,"Variant.rgb")))
                    {
                        cast.Cast(ability);
                        for (int i=0;i<=SpellCast.LastTick;i++)
                        {
                            if (i>0) cast.Step();
                            yield return null;
                            Save(take);
                        }
                    }
                    cast.Radius=radius;
                    cast.GatherSeconds=duration;
                }
                Assert.Greater(count,0);
                using (var stream=File.Create(Path.Combine(output,name+"-probes.rgb")))
                {
                    foreach (var part in new []{Parts.Field,Parts.Form,Parts.Accents,Parts.Particles})
                    {
                        cast.layers=part;
                        yield return Probe(stream,ability);
                        cast.layers=Parts.All ^ part;
                        yield return Probe(stream,ability);
                    }
                    cast.layers=Parts.All;
                    yield return Probe(stream,ability,9157);
                    cast.flow=0;
                    yield return Probe(stream,ability);
                    cast.flow=1;
                    cast.disableImpulse=true;
                    yield return Probe(stream,ability);
                    cast.disableImpulse=false;
                    yield return Probe(stream,ability);
                    foreach (int stop in new[]{34,87})
                    {
                        activated=0;
                        cast.Activated+=callback;
                        cast.Cast(ability);
                        for (int i=0;i<stop;i++) { cast.Step(); yield return null; }
                        cast.Cancel();
                        Save(stream);
                        for (int i=1;i<=18;i++)
                        {
                            cast.Step();
                            yield return null;
                            if (i%9==0) Save(stream);
                        }
                        Assert.IsFalse(cast.Playing);
                        Assert.AreEqual(stop==34?0:1,activated);
                        cast.Activated-=callback;
                    }
                }
            }
            string pacing = Environment.GetEnvironmentVariable("QIN_SPELL_PACING");
            if (!string.IsNullOrEmpty(pacing)) yield return Pacing(pacing);
            yield return CheckButtons(root);
        }
        finally
        {
            Time.captureFramerate=previousRate;
            camera.targetTexture=null;
            Object.Destroy(image);
            Object.Destroy(target);
            Object.Destroy(root);
        }
        yield return null;
        Assert.IsTrue(root==null);
    }
}
