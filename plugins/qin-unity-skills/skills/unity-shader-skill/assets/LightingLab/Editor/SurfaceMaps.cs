using System;
using UnityEngine;

namespace Qin.Lighting2D.Examples
{
    /// <summary>Offline 2D map generation from one untrimmed, bottom-up sRGB sprite.</summary>
    public static class SurfaceMaps
    {
        // Use a larger step on sprites rendered smaller than their source dimensions.
        public static (Color32[] normal, Color32[] mask, Color32[] emission) Bake(
            Color32[] art, int width, int height, int step = 1, byte[] maskCoverage = null,
            Vector3? towardFlash = null)
        {
            if (art == null || width <= 0 || height <= 0 || (long)width * height != art.Length
                || (maskCoverage != null && maskCoverage.Length != art.Length)
                || step < 1 || step > Math.Max(width, height))
                throw new ArgumentException("Supply a complete sprite and a positive sampling step.");
            float[] relief = new float[art.Length];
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
            }
            return (normals, MaskFromNormals(normals, art, towardFlash ?? new Vector3(-0.36f, 0.84f, 0.33f),
                maskCoverage), emission);
        }

        // Input is an uncompressed RGB tangent-space normal map, before Unity texture packing.
        // Alpha and the optional selection only limit coverage. Light direction determines the tone.
        public static Color32[] MaskFromNormals(Color32[] normals, Color32[] art, Vector3 towardFlash,
            byte[] selection = null)
        {
            if (normals == null || art == null || normals.Length != art.Length
                || (selection != null && selection.Length != art.Length) || towardFlash.sqrMagnitude < 1e-8f)
                throw new ArgumentException("Supply matching pixels and a nonzero flash direction.");
            Vector3 light = towardFlash.normalized;
            Color32[] mask = new Color32[normals.Length];
            for (int i = 0; i < normals.Length; ++i)
            {
                float coverage = art[i].a / 255f;
                if (selection != null) coverage *= selection[i] / 255f;
                if (coverage <= 0) continue;
                Color32 rgb = normals[i];
                Vector3 normal = new Vector3(rgb.r * 2 - 255, rgb.g * 2 - 255, rgb.b * 2 - 255).normalized;
                float facing = Mathf.Clamp01(Vector3.Dot(normal, light));
                // Reserve headroom for the example's 2.4 intensity additive white light.
                byte value = (byte)Mathf.RoundToInt(255f * coverage * 0.4f * Mathf.Pow(facing, 1.65f));
                mask[i] = new Color32(value, value, value, 255);
            }
            return mask;
        }
    }
}
