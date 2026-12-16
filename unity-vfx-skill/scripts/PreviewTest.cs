using NUnit.Framework;
using System.Collections;
using UnityEngine;
using UnityEngine.TestTools;
using Qin.NaturalMotion;

public sealed class PreviewTest
{
    [UnityTest] public IEnumerator Water() => Preview(Subject.Water, 44);
    [UnityTest] public IEnumerator Feather() => Preview(Subject.Feather, 140);
    [UnityTest] public IEnumerator Stream() => Preview(Subject.Stream, 136);
    [UnityTest] public IEnumerator Lightning() => Preview(Subject.Lightning, 56);
    [UnityTest] public IEnumerator Fountain() => Preview(Subject.Fountain, 183);

    static Color32[] Samples(RenderTexture target)
    {
        RenderTexture previous = RenderTexture.active;
        RenderTexture.active = target;
        Texture2D readback = new Texture2D(target.width, target.height, TextureFormat.RGB24, false, true);
        readback.ReadPixels(new Rect(0, 0, target.width, target.height), 0, 0, false);
        Color32[] colors = readback.GetPixels32();
        Object.Destroy(readback);
        RenderTexture.active = previous;
        return colors;
    }

    static float Difference(Color32[] a, Color32[] b)
    {
        double sum = 0;
        for (int i = 0; i < a.Length; i++)
            sum += Mathf.Abs(a[i].r - b[i].r) + Mathf.Abs(a[i].g - b[i].g) + Mathf.Abs(a[i].b - b[i].b);
        return (float)(sum / (a.Length * 3));
    }

    static IEnumerator Preview(Subject shot, int sample)
    {
        GameObject host = new GameObject("Probe", typeof(Camera), typeof(NaturalMotionPlayer));
        Camera camera = host.GetComponent<Camera>();
        NaturalMotionPlayer player = host.GetComponent<NaturalMotionPlayer>();
        RenderTexture target = RenderTexture.GetTemporary(640, 360, 24, RenderTextureFormat.ARGB32, RenderTextureReadWrite.Linear);
        camera.cullingMask = 0;
        camera.clearFlags = CameraClearFlags.SolidColor;
        camera.targetTexture = target;
        player.subject = shot;
        player.scrub = true;
        try
        {
            using MotionScene expected = MotionScene.Create(shot, 37);
            float phase = (sample * 2 + .2f) / (expected.Duration * MotionScene.Rate);
            player.position = phase;
            yield return null;
            yield return null;
            camera.Render();
            Color32[] full = Samples(target);
            for (int i = 0; i < sample * 2; i++) expected.Advance();
            expected.Draw(target);
            float error = Difference(full, Samples(target));
            Debug.Log($"Preview {shot} {SystemInfo.graphicsDeviceType} error {error}");
            Assert.Less(error,.1f, "camera to reference");
            player.layers = Layers.None;
            camera.Render();
            Assert.Greater(Difference(full, Samples(target)), .1f, "layers");
            player.layers = Layers.All;
            player.control = true;
            yield return null;
            camera.Render();
            Assert.Greater(Difference(full, Samples(target)), .1f, "control");
            player.control = false;
            player.position = .91f;
            yield return null;
            player.position = phase;
            yield return null;
            camera.Render();
            Assert.Less(Difference(full, Samples(target)), .1f, "backwards scrub");
            player.enabled = false;
            yield return null;
            player.enabled = true;
            yield return null;
            camera.Render();
            Assert.Less(Difference(full, Samples(target)), .1f, "reactivate");
        }
        finally
        {
            camera.targetTexture = null;
            Object.Destroy(host);
            RenderTexture.ReleaseTemporary(target);
        }
    }
}
