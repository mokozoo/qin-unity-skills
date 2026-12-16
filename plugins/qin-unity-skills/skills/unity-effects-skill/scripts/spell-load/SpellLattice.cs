using UnityEngine;

// The comparison player includes this file only for the texture variant.
public static class SpellLattice
{
    [RuntimeInitializeOnLoadMethod]
    static void Bake()
    {
        Texture2D texture = new Texture2D(128, 128, TextureFormat.RFloat, false, true);
        float[] pixels = new float[128 * 128];
        for (int j = 0; j < 128; j++)
        for (int i = 0; i < 128; i++)
        {
            float x = Frac((i - 64) * .1031f), y = Frac((j - 64) * .1030f), z = Frac((i - 64) * .0973f);
            float d = x * (y + 33.33f) + y * (z + 33.33f) + z * (x + 33.33f);
            pixels[i + j * 128] = Frac(((x + d) + (y + d)) * (z + d));
        }
        texture.SetPixelData(pixels, 0);
        texture.filterMode = FilterMode.Bilinear;
        texture.wrapMode = TextureWrapMode.Clamp;
        texture.Apply(false, true);
        Shader.SetGlobalTexture("_SpellLattice", texture);
    }

    static float Frac(float value) => value - Mathf.Floor(value);
}
