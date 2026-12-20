using System.Collections;
using System.Collections.Generic;
using System.IO;
using NUnit.Framework;
using Qin.ElementFrames;
using UnityEngine;
using UnityEngine.EventSystems;
using UnityEngine.TestTools;
using UnityEngine.UI;

public sealed class CanvasFrameTest
{
    static void Capture(Camera camera, string file)
    {
        RenderTexture previous = RenderTexture.active;
        camera.Render();
        RenderTexture.active = camera.targetTexture;
        Texture2D pixels = new Texture2D(640, 360, TextureFormat.RGB24, false);
        pixels.ReadPixels(new Rect(0, 0, 640, 360), 0, 0, false);
        File.WriteAllBytes(file + ".png", pixels.EncodeToPNG());
        Object.Destroy(pixels);
        RenderTexture.active = previous;
    }

    [UnityTest]
    public IEnumerator MaskAndPick()
    {
        string output = System.Environment.GetEnvironmentVariable("QIN_FRAME_OUTPUT");
        Directory.CreateDirectory(output);
        GameObject root = new GameObject("Canvas test");
        GameObject surface = new GameObject("Canvas", typeof(Canvas), typeof(GraphicRaycaster));
        surface.transform.SetParent(root.transform);
        Canvas canvas = surface.GetComponent<Canvas>();
        Camera camera = root.AddComponent<Camera>();
        camera.clearFlags = CameraClearFlags.SolidColor;
        camera.backgroundColor = new Color(.02f, .03f, .055f);
        camera.targetTexture = new RenderTexture(640, 360, 24, RenderTextureFormat.ARGB32);
        camera.targetTexture.Create();
        canvas.renderMode = RenderMode.ScreenSpaceCamera;
        canvas.worldCamera = camera;
        canvas.planeDistance = 10;
        GameObject button = new GameObject("Receiver", typeof(RectTransform), typeof(Image), typeof(Button));
        RectTransform box = button.GetComponent<RectTransform>();
        box.SetParent(surface.transform, false);
        box.sizeDelta = new Vector2(224, 180);
        button.GetComponent<Image>().color = new Color(.055f,.075f,.14f);
        GameObject child = new GameObject("FX", typeof(RectTransform), typeof(RawImage));
        child.transform.SetParent(box, false);
        CanvasFrame fx = child.AddComponent<CanvasFrame>();
        fx.scrub = true;
        fx.seconds = 1.34f;
        RawImage image = child.GetComponent<RawImage>();
        EventSystem events = root.AddComponent<EventSystem>();
        try
        {
            for (int i = 0; i <= (int)FrameStyle.Halo; i++)
            {
                fx.style = (FrameStyle)i;
                yield return null;
                yield return null;
                Canvas.ForceUpdateCanvases();
                Assert.IsFalse(image.raycastTarget);
                Assert.IsTrue(image.maskable);
                Assert.IsNotNull(image.texture);
                Capture(camera, Path.Combine(output, "canvas" + i));
            }
            fx.style = FrameStyle.Cooldown;
            for (int step = 0; step <= 4; step++)
            {
                fx.fraction = step / 4f;
                yield return null;
                yield return null;
                Capture(camera, Path.Combine(output, "fraction" + step));
            }
            fx.style = FrameStyle.Halo;
            fx.glyph = HaloGlyph.Rune;
            yield return null;
            yield return null;
            Capture(camera, Path.Combine(output, "canvasRune"));
            Vector2 pos = RectTransformUtility.WorldToScreenPoint(camera, box.position);
            List<RaycastResult> hits = new List<RaycastResult>();
            surface.GetComponent<GraphicRaycaster>().Raycast(new PointerEventData(events) { position = pos }, hits);
            Assert.AreEqual(1, hits.Count);
            Assert.AreEqual(button, hits[0].gameObject);
            box.sizeDelta = new Vector2(72, 72);
            fx.glyph = HaloGlyph.Note;
            yield return null;
            yield return null;
            Capture(camera, Path.Combine(output, "smallHalo"));
            RectMask2D clip = button.AddComponent<RectMask2D>();
            yield return null;
            yield return null;
            Capture(camera, Path.Combine(output, "clippedHalo"));
            box.sizeDelta = new Vector2(224, 180);
            fx.style = FrameStyle.Fire;
            yield return null;
            yield return null;
            Capture(camera, Path.Combine(output, "rectMask"));
            clip.enabled = false;
            button.AddComponent<Mask>();
            yield return null;
            yield return null;
            Capture(camera, Path.Combine(output, "stencilMask"));
            fx.enabled = false;
            Assert.IsNull(image.texture);
            Assert.IsFalse(image.enabled);
        }
        finally
        {
            Object.Destroy(camera.targetTexture);
            Object.Destroy(root);
        }
    }
}
