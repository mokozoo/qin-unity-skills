using System;
using System.Collections;
using System.IO;
using UnityEngine;

internal static class GalleryCapture
{
    internal static bool Portrait => Environment.GetEnvironmentVariable("QIN_UI_PORTRAIT") == "1";

    internal static IEnumerator Record(string path, Texture2D pixels, Action read, Action<float> seek)
    {
        byte[] buffer = new byte[pixels.width * pixels.height * 3];
        using FileStream movie = File.Create(path);
        for (int frame = 0; frame < 240; frame++)
        {
            seek(frame / 60f);
            // Let the panel present this tick before reading its target.
            yield return null;
            yield return null;
            read();
            pixels.GetRawTextureData<byte>().CopyTo(buffer);
            movie.Write(buffer, 0, buffer.Length);
        }
    }
}
