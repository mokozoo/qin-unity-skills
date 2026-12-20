using UnityEngine;
using UnityEngine.UI;

namespace Qin.ElementFrames
{
    // Optional adapter for existing uGUI projects. Use a dedicated, layout-ignored RawImage.
    [RequireComponent(typeof(RawImage))]
    [DisallowMultipleComponent]
    public sealed class CanvasFrame : MonoBehaviour
    {
        public FrameStyle style;
        public FrameLayers layers = FrameLayers.All;
        public float cornerRadius = 22;
        public int seed = 37;
        [Range(0, 1)] public float visibility = 1;
        [Range(0, 1)] public float fraction = 1;
        public bool scrub;
        public float seconds;
        public bool driverEnabled = true;
        public HaloGlyph glyph;
        public HaloMotion motion = HaloMotion.Both;

        FrameSurface surface;
        RawImage view;
        float currentRadius;
        float elapsed;

        void OnEnable()
        {
            view = GetComponent<RawImage>();
            view.raycastTarget = false;
            view.maskable = true;
            view.enabled = false;
            elapsed = 0;
        }

        void LateUpdate()
        {
            RectTransform rect = view.rectTransform;
            RectTransform parent = rect.parent as RectTransform;
            if (!parent)
            {
                view.enabled = false;
                return;
            }
            if (surface == null || surface.Style != style || currentRadius != cornerRadius)
            {
                surface?.Dispose();
                surface = new FrameSurface(style, cornerRadius);
                currentRadius = cornerRadius;
            }
            elapsed = scrub ? seconds : elapsed + Time.unscaledDeltaTime;
            surface.Seed = seed;
            surface.Layers = layers;
            surface.DriverEnabled = driverEnabled;
            surface.Glyph = glyph;
            surface.Motion = motion;
            RenderTexture pixels = surface.Render(parent.rect.size, elapsed, visibility, fraction);
            view.enabled = pixels != null;
            if (!pixels || view.texture == pixels) return;
            rect.anchorMin = Vector2.zero;
            rect.anchorMax = Vector2.one;
            rect.offsetMin = -Vector2.one * surface.Padding;
            rect.offsetMax = Vector2.one * surface.Padding;
            view.texture = pixels;
        }

        void OnDisable()
        {
            if (view)
            {
                view.enabled = false;
                view.texture = null;
            }
            surface?.Dispose();
            surface = null;
        }
    }
}
