using UnityEngine;
using UnityEngine.Rendering.Universal;

namespace Qin.Lighting2D.Examples
{
    [RequireComponent(typeof(Light2D))]
    [DisallowMultipleComponent]
    public sealed class StormLight : MonoBehaviour
    {
        public const float Peak = 2.4f;
        public const float Duration = 0.8f;
        [Tooltip("Optional white bolt sprite for the complete scene.")]
        public SpriteRenderer bolt;
        private Light2D _light;
        private float _elapsed = Duration;

        // Attach to the white masked light. The bolt is separate from the receiving surfaces.
        public void Trigger()
        {
            _elapsed = 0;
            Sample(_elapsed);
        }

        public void Sample(float seconds)
        {
            if (!_light) _light = GetComponent<Light2D>();
            float _rise = Mathf.Clamp01(seconds / 0.08f);
            float _fade = Mathf.InverseLerp(Duration, 0.08f, seconds);
            float _strength = Peak * _rise * _fade * _fade;
            _light.intensity = _strength;
            if (bolt)
            {
                Color _tint = bolt.color;
                _tint.a = _strength / Peak;
                bolt.color = _tint;
                bolt.enabled = _strength > 0;
            }
        }

        private void OnEnable()
        {
            Sample(Duration);
        }

        private void Update()
        {
            if (_elapsed >= Duration) return;
            _elapsed += Time.deltaTime;
            Sample(_elapsed);
        }

        private void OnDisable()
        {
            _elapsed = Duration;
            Sample(Duration);
        }
    }
}
