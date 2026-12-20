using System;
using UnityEngine;
using Object = UnityEngine.Object;

namespace Qin.ElementFrames
{
    public enum FrameStyle { Fire, Frost, Lightning, Gleam, Cooldown, Warning, Halo }
    public enum HaloGlyph { Note, Rune }

    [Flags]
    public enum HaloMotion { None = 0, Orbit = 1, Flow = 2, Both = Orbit | Flow }

    [Flags]
    public enum FrameLayers { None = 0, Edge = 1, Detail = 2, Light = 4, All = 7 }

    // Render the effect independently of the receiving UI renderer.
    public sealed class FrameSurface : IDisposable
    {
        readonly float radius;
        readonly Material border;
        readonly Material transport;
        readonly int maxSide;
        RenderTexture output;
        RenderTexture heat;
        RenderTexture next;
        int tick;
        int activeSeed;
        bool disposed;
        Vector2 size;

        public FrameStyle Style { get; }
        public FrameLayers Layers { get; set; } = FrameLayers.All;
        public int Seed { get; set; } = 37;
        public bool DriverEnabled { get; set; } = true;
        public HaloGlyph Glyph { get; set; }
        public HaloMotion Motion { get; set; } = HaloMotion.Both;
        public RenderTexture Texture => output;
        public float Padding { get; private set; }

        public FrameSurface(FrameStyle style, float cornerRadius = 22, int resolutionLimit = 640)
        {
            Style = style;
            radius = Mathf.Max(0, cornerRadius);
            maxSide = Mathf.Clamp(resolutionLimit, 64, 2048);
            border = MaterialFor("Border");
            if (style == FrameStyle.Fire) transport = MaterialFor("Heat");
        }

        internal static Material MaterialFor(string path)
        {
            Shader shader = Resources.Load<Shader>("QinFrames/" + path);
            if (!shader || !shader.isSupported) throw new InvalidOperationException("Missing frame shader " + path);
            return new Material(shader) { hideFlags = HideFlags.HideAndDontSave };
        }

        internal static RenderTexture Target(int w, int h, RenderTextureFormat format)
        {
            RenderTexture target = new RenderTexture(w, h, 0, format, RenderTextureReadWrite.Linear);
            target.wrapMode = TextureWrapMode.Clamp;
            target.filterMode = FilterMode.Bilinear;
            target.hideFlags = HideFlags.HideAndDontSave;
            target.Create();
            return target;
        }

        internal static void Release(Object item)
        {
            if (!item) return;
            if (Application.isPlaying) Object.Destroy(item);
            else Object.DestroyImmediate(item);
        }

        void Resize(Vector2 bounds)
        {
            FreeTextures();
            size = bounds;
            float shorter = Mathf.Min(size.x, size.y);
            Padding = Mathf.Ceil(shorter * .29f);
            float w = size.x + 2 * Padding;
            float h = size.y + 2 * Padding;
            float scale = Mathf.Min(1.25f, maxSide / Mathf.Max(w, h));
            int width = Mathf.Max(4, Mathf.RoundToInt(w * scale));
            int height = Mathf.Max(4, Mathf.RoundToInt(h * scale));
            output = Target(width, height, RenderTextureFormat.ARGB32);
            Vector4 shape = new Vector4(size.x / shorter, size.y / shorter,
                Mathf.Min(.5f, radius / shorter), Padding / shorter);
            border.SetVector("_Shape", shape);
            if (transport)
            {
                transport.SetVector("_Shape", shape);
                heat = Target(width / 2, height / 2, RenderTextureFormat.RGHalf);
                next = Target(width / 2, height / 2, RenderTextureFormat.RGHalf);
                tick = -1;
            }
        }

        void Transport(float clock)
        {
            int target = Mathf.FloorToInt(clock * 60 + .0001f);
            if (!heat.IsCreated() || !next.IsCreated()) tick = -1;
            if (tick < 0 || tick > target || activeSeed != Seed || target - tick > 60)
            {
                if (!heat.IsCreated()) heat.Create();
                if (!next.IsCreated()) next.Create();
                RenderTexture.active = heat;
                GL.Clear(false, true, Color.clear);
                tick = Mathf.Max(0, target - 60);
                activeSeed = Seed;
            }
            transport.SetFloat("_Seed", Seed);
            while (tick < target)
            {
                tick++;
                transport.SetFloat("_Clock", tick / 60f);
                Graphics.Blit(heat, next, transport, 0);
                (heat, next) = (next, heat);
            }
            border.SetTexture("_Field", heat);
        }

        // Periodic steady state of drag against a circulating band and a stationary guide.
        // tau * orbit'' + orbit' = flow' / 2. Evaluate once per draw, including random seeks.
        private Vector4 HaloPhases(float seconds)
        {
            const float lag = .4f; // tau times the fundamental angular frequency
            float phase = (seconds % 6f) * (2f * Mathf.PI / 6f);
            float orbit = DriverEnabled && (Motion & HaloMotion.Orbit) != 0 ? phase : 0f;
            float flow = DriverEnabled && (Motion & HaloMotion.Flow) != 0 ? phase : 0f;
            float angle = orbit + .28f * (Mathf.Sin(orbit) - lag * Mathf.Cos(orbit)) / (1f + lag * lag);
            float crest = 2f * (flow + .28f * Mathf.Sin(flow));
            return new Vector4(angle, crest, (float)Glyph, 1f / Mathf.Min(output.width, output.height));
        }

        public RenderTexture Render(Vector2 bounds, float seconds, float visibility = 1, float fraction = 1)
        {
            if (disposed) throw new ObjectDisposedException(nameof(FrameSurface));
            if (!(bounds.x > 0 && bounds.y > 0) || visibility <= 0 || Layers == FrameLayers.None)
                return null;
            float clock = Mathf.Max(0, seconds);
            RenderTexture previous = RenderTexture.active;
            try
            {
                if (!output || !output.IsCreated() || bounds != size) Resize(bounds);
                if (transport && DriverEnabled) Transport(clock);
                if (Style == FrameStyle.Halo) border.SetVector("_Halo", HaloPhases(clock));
                border.SetFloat("_Clock", clock);
                border.SetFloat("_Seed", Seed);
                border.SetFloat("_Driver", DriverEnabled ? 1 : 0);
                border.SetFloat("_Visibility", Mathf.Clamp01(visibility));
                border.SetFloat("_Progress", Mathf.Clamp01(fraction));
                border.SetVector("_Layers", new Vector4((int)(Layers & FrameLayers.Edge),
                    (int)(Layers & FrameLayers.Detail) / 2, (int)(Layers & FrameLayers.Light) / 4, 0));
                Graphics.Blit(null, output, border, (int)Style);
                return output;
            }
            finally
            {
                RenderTexture.active = previous;
            }
        }

        internal void FreeTextures()
        {
            Release(output);
            Release(heat);
            Release(next);
            output = heat = next = null;
        }

        public void Dispose()
        {
            if (disposed) return;
            disposed = true;
            FreeTextures();
            Release(border);
            Release(transport);
        }
    }
}
