using System;
using UnityEngine;

namespace Qin.Lighting2D
{
    // Only needed for Sprite Editor secondary textures. The renderer binds their pixels.
    [ExecuteAlways, DisallowMultipleComponent, RequireComponent(typeof(SpriteRenderer))]
    public sealed class CommonSpriteMaps : MonoBehaviour
    {
        private static readonly int _mapFlags = Shader.PropertyToID("_SpriteMaps");
        private SpriteRenderer _renderer;
        private MaterialPropertyBlock _properties;
        private SecondarySpriteTexture[] _textures = Array.Empty<SecondarySpriteTexture>();

        private void OnEnable()
        {
            _renderer = GetComponent<SpriteRenderer>();
            _properties ??= new MaterialPropertyBlock();
            _renderer.RegisterSpriteChangeCallback(OnSpriteChanged);
            OnSpriteChanged(_renderer);
        }

        private void OnSpriteChanged(SpriteRenderer renderer)
        {
            Sprite _sprite = renderer.sprite;
            int _count = _sprite ? _sprite.GetSecondaryTextureCount() : 0;
            if (_textures.Length < _count) _textures = new SecondarySpriteTexture[_count];
            if (_count > 0) _sprite.GetSecondaryTextures(_textures);
            Vector4 _maps = Vector4.zero;
            for (int _index = 0; _index < _count; ++_index)
            {
                SecondarySpriteTexture _texture = _textures[_index];
                _textures[_index] = default;
                if (!_texture.texture) continue;
                switch (_texture.name)
                {
                    case "_NormalMap": _maps.x = 1; break;
                    case "_MaskTex": _maps.y = 1; break;
                    case "_EmissionMap": _maps.z = 1; break;
                }
            }
            renderer.GetPropertyBlock(_properties);
            if (_properties.GetVector(_mapFlags) == _maps) return;
            _properties.SetVector(_mapFlags, _maps);
            renderer.SetPropertyBlock(_properties);
        }

        private void OnDisable()
        {
            if (!_renderer) return;
            _renderer.UnregisterSpriteChangeCallback(OnSpriteChanged);
            _renderer.GetPropertyBlock(_properties);
            _properties.SetVector(_mapFlags, Vector4.zero);
            _renderer.SetPropertyBlock(_properties);
        }
    }
}
