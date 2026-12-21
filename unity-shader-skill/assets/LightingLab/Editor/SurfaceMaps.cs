using System;
using UnityEngine;

namespace Qin.Lighting2D.Examples
{
    /// <summary>Offline 2D map generation from one untrimmed, bottom-up sRGB sprite.</summary>
    public static class SurfaceMaps
    {
        // Use a larger step on sprites rendered smaller than their source dimensions.
        public static (Color32[] normal, Color32[] mask, Color32[] emission) Bake(
            Color32[] art, int width, int height, int step = 1)
        {
            if (art == null || width <= 0 || height <= 0 || (long)width * height != art.Length
                || step < 1 || step > Math.Max(width, height))
                throw new ArgumentException("Supply a complete sprite and a positive sampling step.");
            float[] relief = new float[art.Length];
            float[] tone = new float[art.Length];
            for (int i = 0; i < art.Length; ++i)
            {
                Color c = art[i];
                float luminance = Vector3.Dot(new Vector3(c.r, c.g, c.b), new Vector3(0.26f, 0.64f, 0.1f));
                tone[i] = luminance * c.a;
                relief[i] = (0.2f + 0.8f * luminance) * c.a;
            }
            int Index(int x, int y) => Mathf.Clamp(y, 0, height - 1) * width + Mathf.Clamp(x, 0, width - 1);
            float H(int x, int y) => relief[Index(x, y)];
            Color32[] normals = new Color32[art.Length];
            Color32[] mask = new Color32[art.Length];
            Color32[] emission = new Color32[art.Length];
            for (int y = 0; y < height; ++y)
            for (int x = 0; x < width; ++x)
            {
                int p = y * width + x;
                Color c = art[p];
                if (c.a <= 0)
                {
                    normals[p] = new Color32(128, 128, 255, 255);
                    continue;
                }
                float Slope(int u, int v) => 2.1f * (H(x - u, y - v) - H(x + u, y + v))
                    + 1.05f * (H(x - 3 * u, y - 3 * v) - H(x + 3 * u, y + 3 * v));
                Vector3 n = new Vector3(Slope(step, 0), Slope(0, step), 1).normalized * 0.5f + Vector3.one * 0.5f;
                normals[p] = new Color(n.x, n.y, n.z);

                // Look for the lit side of painted boundaries as well as the inside of a cutout.
                float drop = 0, facing = 0, silhouette = 0, sum = 0;
                void Sample(int dx, int dy, float bias)
                {
                    int j = Index(x + dx * step, y + dy * step);
                    float d = tone[p] - tone[j];
                    float a = 1f - art[j].a / 255f;
                    drop = Mathf.Max(drop, d);
                    facing = Mathf.Max(facing, d * bias);
                    silhouette = Mathf.Max(silhouette, a * bias);
                    sum += tone[j];
                }
                Sample(-2, 1, 1f);
                Sample(0, 2, 0.94f);
                Sample(2, 0, 0.52f);
                Sample(0, -2, 0.42f);
                float contrast = Mathf.Max(0, tone[p] - sum * 0.25f);
                float rim = Mathf.Max(silhouette * 0.85f,
                    Mathf.SmoothStep(0, 1, Mathf.InverseLerp(0.035f, 0.34f, facing + 0.4f * contrast)));
                float warm = Mathf.InverseLerp(-0.04f, 0.3f, c.r - c.b);
                float leaf = Mathf.InverseLerp(0, 0.12f, c.g - c.r);
                float scarlet = Mathf.InverseLerp(0.15f, 0.55f, c.r - c.g);
                Color frost = Color.Lerp(new Color(0.055f, 0.45f, 1f), new Color(0.028f, 1f, 0.68f), leaf);
                Color sunset = Color.Lerp(new Color(1f, 0.38f, 0.09f), new Color(1f, 0.06f, 0.20f), scarlet);
                Color edge = Color.Lerp(frost, sunset, warm);
                // The back edge keeps a cool flash even on warm materials.
                edge = Color.Lerp(edge, new Color(0.14f, 0.64f, 1f), 0.70f * silhouette);
                mask[p] = edge * (c.a * (0.40f * Mathf.Sqrt(rim) + 0.14f * silhouette));

                // Pick small luminous details without lighting flat paint or transparent texels.
                float ridge = Mathf.InverseLerp(0.04f, 0.28f, contrast + 0.25f * drop);
                float sparkle = Mathf.InverseLerp(0.29f, 0.84f, tone[p]);
                // Keep a trace of emission on dark painted edges such as the sign.
                float energy = 0.035f * rim * rim + (0.028f + 0.21f * sparkle * sparkle) * ridge * ridge
                    + 0.036f * silhouette + 0.06f * scarlet * scarlet * c.r;
                Color glow = Color.Lerp(new Color(0.035f, 0.48f, 1f), new Color(0.05f, 1f, 0.32f), leaf);
                Color fire = Color.Lerp(new Color(1f, 0.40f, 0.065f), new Color(1f, 0.055f, 0.012f), scarlet);
                glow = Color.Lerp(glow, fire, warm);
                emission[p] = glow * (energy * c.a);
            }
            return (normals, mask, emission);
        }
    }
}
