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
        private Light2D _light;
        private float _elapsed = Duration;

        // Attach to a dedicated Global Light 2D with Additive with Mask (red).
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
            _light.intensity = Peak * _rise * _fade * _fade;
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
