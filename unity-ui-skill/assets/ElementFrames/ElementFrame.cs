using System;
using UnityEngine;
using UnityEngine.UIElements;

namespace Qin.ElementFrames
{
    // Attach to a leaf control. Its real label and input remain on the control.
    public sealed class ElementFrame : IDisposable
    {
        readonly VisualElement owner;
        readonly Image image;
        readonly FrameSurface surface;
        bool disposed;

        public FrameStyle Style => surface.Style;
        public FrameLayers Layers { get => surface.Layers; set => surface.Layers = value; }
        public int Seed { get => surface.Seed; set => surface.Seed = value; }
        public bool DriverEnabled { get => surface.DriverEnabled; set => surface.DriverEnabled = value; }
        public HaloGlyph Glyph { get => surface.Glyph; set => surface.Glyph = value; }
        public HaloMotion Motion { get => surface.Motion; set => surface.Motion = value; }
        public RenderTexture Texture => surface.Texture;
        public float Padding => surface.Padding;

        public ElementFrame(VisualElement control, FrameStyle style, float cornerRadius = 22, int resolutionLimit = 640)
        {
            owner = control ?? throw new ArgumentNullException(nameof(control));
            surface = new FrameSurface(style, cornerRadius, resolutionLimit);
            image = new Image
            {
                name = "frame-" + style,
                pickingMode = PickingMode.Ignore,
                focusable = false,
                scaleMode = ScaleMode.StretchToFill
            };
            image.style.position = Position.Absolute;
            owner.Insert(0, image);
            owner.RegisterCallback<DetachFromPanelEvent>(Detach);
        }

        public void Draw(float seconds, float visibility = 1, float fraction = 1)
        {
            if (disposed) throw new ObjectDisposedException(nameof(ElementFrame));
            if (owner.panel == null) return;
            Rect box = owner.layout;
            IResolvedStyle style = owner.resolvedStyle;
            box.width -= style.borderLeftWidth + style.borderRightWidth;
            box.height -= style.borderTopWidth + style.borderBottomWidth;
            RenderTexture output = surface.Render(box.size, seconds, visibility, fraction);
            if (image.visible != (output != null)) image.visible = output != null;
            if (!output) return;
            if (image.image != output)
            {
                image.style.left = image.style.right = -Padding;
                image.style.top = image.style.bottom = -Padding;
                image.image = output;
            }
            image.MarkDirtyRepaint();
        }

        void Detach(DetachFromPanelEvent evt)
        {
            image.image = null;
            surface.FreeTextures();
        }

        public void Dispose()
        {
            if (disposed) return;
            disposed = true;
            owner.UnregisterCallback<DetachFromPanelEvent>(Detach);
            image.RemoveFromHierarchy();
            surface.Dispose();
        }
    }
}
