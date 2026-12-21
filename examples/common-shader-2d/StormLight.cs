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
        [Tooltip("Optional additive lights for the green and blue mask channels.")]
        public Light2D greenChannel;
        public Light2D blueChannel;
        private Light2D _light;
        private float _elapsed = Duration;

        // Attach to the red mask light. One clock drives all assigned channels.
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
            if (greenChannel) greenChannel.intensity = _strength;
            if (blueChannel) blueChannel.intensity = _strength;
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
