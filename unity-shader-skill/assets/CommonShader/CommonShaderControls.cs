using UnityEngine;

namespace Qin.Lighting2D
{
    // Optional UnityEvent target for an individual world renderer. No work per frame.
    [DisallowMultipleComponent]
    public sealed class CommonShaderControls : MonoBehaviour
    {
        private Renderer _renderer;
        private Material _original;
        private Material _local;

        public void SetNormal(bool enabled) => Local().SetFloat("_UseNormalMap", enabled ? 1 : 0);
        public void SetMask(bool enabled) => Local().SetFloat("_UseMaskMap", enabled ? 1 : 0);
        public void SetHDR(bool enabled) => Local().SetFloat("_UseHDR", enabled ? 1 : 0);

        // Passing null restores the fallback. Changing a texture never changes a toggle.
        public void SetNormalMap(Texture2D texture) => Assign("_NormalMap", texture);
        public void SetMaskMap(Texture2D texture) => Assign("_MaskTex", texture);
        public void SetEmissionMap(Texture2D texture) => Assign("_EmissionMap", texture);

        private void Assign(string slot, Texture2D texture)
        {
            Material _material = Local();
            _material.SetTexture(slot, texture);
            CommonShader2D.RefreshMaps(_material);
        }

        private Material Local()
        {
            if (!_renderer) _renderer = GetComponent<Renderer>();
            if (_local && _renderer && _renderer.sharedMaterial == _local) return _local;
            Restore();
            if (!CommonShader2D.IsWorldSurface(_renderer) || !_renderer.sharedMaterial ||
                _renderer.sharedMaterial.shader.name != CommonShader2D.ShaderName)
                throw new System.InvalidOperationException("Bind a Common Shader world sprite or tilemap first.");
            _original = _renderer.sharedMaterial;
            _local = new Material(_original) { hideFlags = HideFlags.DontSave };
            CommonShader2D.RefreshMaps(_local);
            _renderer.sharedMaterial = _local;
            return _local;
        }

        // Call on pool release. Do not undo a later material replacement by the game.
        public void Restore()
        {
            if (!_local) return;
            if (_renderer && _renderer.sharedMaterial == _local) _renderer.sharedMaterial = _original;
            if (Application.isPlaying) Destroy(_local);
            else DestroyImmediate(_local);
            _local = null;
            _original = null;
        }

        private void OnDestroy() => Restore();
    }
}
