using System;
using UnityEngine;

namespace Qin.Lighting2D.Examples
{
    /// <summary>Offline 2D map generation from one untrimmed, bottom-up sRGB sprite.</summary>
    public static class SurfaceMaps
    {
        // Use a larger step on sprites rendered smaller than their source dimensions.
        public static (Color32[] normal, Color32[] mask, Color32[] emission) Bake(
            Color32[] art, int width, int height, int step = 1, byte[] maskCoverage = null)
        {
            if (art == null || width <= 0 || height <= 0 || (long)width * height != art.Length
                || (maskCoverage != null && maskCoverage.Length != art.Length)
                || step < 1 || step > Math.Max(width, height))
                throw new ArgumentException("Supply a complete sprite and a positive sampling step.");
            float[] relief = new float[art.Length];
            // The optional matte selects one shape inside an opaque painting.
            byte Coverage(int i) => maskCoverage == null ? art[i].a : maskCoverage[i];
            Color32[] emission = new Color32[art.Length];
            for (int i = 0; i < art.Length; ++i)
            {
                Color c = art[i];
                float luminance = Vector3.Dot(new Vector3(c.r, c.g, c.b), new Vector3(0.26f, 0.64f, 0.1f));
                relief[i] = (0.2f + 0.8f * luminance) * c.a;
                // A conservative fallback. Override this channel for hand-selected emitters.
                float highlight = Mathf.InverseLerp(0.78f, 1, luminance);
                emission[i] = c * (highlight * highlight * c.a);
            }
            int Index(int x, int y) => Mathf.Clamp(y, 0, height - 1) * width + Mathf.Clamp(x, 0, width - 1);
            float H(int x, int y) => relief[Index(x, y)];
            Color32[] normals = new Color32[art.Length];
            Color32[] mask = new Color32[art.Length];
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

                // The flash supplies color. This scalar mask contains only the inner silhouette.
                if (Coverage(p) >= 128)
                {
                    int span = 3 * step;
                    int diagonal = 2 * step;
                    int low = 255;
                    void Sample(int dx, int dy)
                    {
                        int u = x + dx;
                        int v = y + dy;
                        // A tight sprite can touch its texture boundary. An opaque painting can too.
                        if ((uint)u < (uint)width && (uint)v < (uint)height)
                            low = Math.Min(low, Coverage(v * width + u));
                    }
                    Sample(-span, 0);
                    Sample(span, 0);
                    Sample(0, -span);
                    Sample(0, span);
                    Sample(-diagonal, -diagonal);
                    Sample(-diagonal, diagonal);
                    Sample(diagonal, -diagonal);
                    Sample(diagonal, diagonal);
                    // Ignore tiny alpha variations inside the painted shape.
                    byte rim = low < 128 ? (byte)255 : (byte)0;
                    mask[p] = new Color32(rim, rim, rim, 255);
                }
            }
            return (normals, mask, emission);
        }
    }
}
