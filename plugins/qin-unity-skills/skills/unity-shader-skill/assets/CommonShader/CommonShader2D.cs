using UnityEngine;
using UnityEngine.Tilemaps;

namespace Qin.Lighting2D
{
    public static class CommonShader2D
    {
        public const string ShaderName = "Qin/2D/Common Shader";

        public static bool IsWorldSurface(Renderer renderer)
        {
            return (renderer is SpriteRenderer || renderer is TilemapRenderer) && !renderer.GetComponentInParent<Canvas>(true);
        }

        // For the receiving game's spawn or pool factory, after assigning the sprite.
        public static void BindNew(Renderer renderer, Material shared, bool animatedSecondaryMaps = false)
        {
            if (!IsWorldSurface(renderer) || !shared || shared.shader.name != ShaderName)
                throw new System.ArgumentException("Expected a world sprite or tilemap and a Common Shader material.");
            renderer.sharedMaterial = shared;
            if (renderer is SpriteRenderer _sprite) EnsureSpriteMaps(_sprite, animatedSecondaryMaps);
        }

        public static bool EnsureSpriteMaps(SpriteRenderer renderer, bool animatedSecondaryMaps)
        {
            if (!animatedSecondaryMaps && (!renderer.sprite || renderer.sprite.GetSecondaryTextureCount() == 0)) return false;
            if (renderer.TryGetComponent<CommonSpriteMaps>(out CommonSpriteMaps _existing)) return false;
            renderer.gameObject.AddComponent<CommonSpriteMaps>();
            return true;
        }

        // Call once after changing any material texture at runtime, including a removal.
        public static void RefreshMaps(Material material)
        {
            Vector4 _maps = new Vector4(material.GetTexture("_NormalMap") ? 1 : 0, material.GetTexture("_MaskTex") ? 1 : 0, material.GetTexture("_EmissionMap") ? 1 : 0, 0);
            if (material.GetVector("_AssignedMaps") != _maps) material.SetVector("_AssignedMaps", _maps);
        }
    }
}
