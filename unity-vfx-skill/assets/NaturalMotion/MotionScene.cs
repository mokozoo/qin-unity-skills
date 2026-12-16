using System;
using UnityEngine;
using Object = UnityEngine.Object;

namespace Qin.NaturalMotion
{
    public enum Subject { Water, Feather, Stream, Lightning, Fountain }
    [Flags]
    public enum Layers { None = 0, Body = 1, Detail = 2, Light = 4, All = 7 }

    public abstract class MotionScene : IDisposable
    {
        public const int Rate = 120;
        public const float Step = 1f / Rate;
        public int Tick { get; private set; }
        public float Time => Tick * Step;
        public virtual float Duration => 4;
        public bool Control { get; }
        public abstract Vector4 Reading { get; }

        protected readonly Material surface;
        readonly Material finish;
        RenderTexture canvas;
        RenderTexture glow;
        RenderTexture temp;

        public static MotionScene Create(Subject shot, int seed, bool control = false)
        {
            switch (shot)
            {
                case Subject.Water: return new Water(seed, control);
                case Subject.Feather: return new Feather(seed, control);
                case Subject.Stream: return new Stream(seed, control);
                case Subject.Lightning: return new Lightning(seed, control);
                case Subject.Fountain: return new Fountain(seed, control);
                default: throw new ArgumentOutOfRangeException(nameof(shot));
            }
        }

        protected MotionScene(string shader, bool control)
        {
            Control = control;
            surface = MakeMaterial(shader);
            finish = MakeMaterial("Finish");
        }

        internal static Material MakeMaterial(string name)
        {
            Shader shader = Resources.Load<Shader>("QinMotion/" + name);
            if (!shader || !shader.isSupported) throw new InvalidOperationException("Unavailable motion shader " + name);
            return new Material(shader) { hideFlags = HideFlags.HideAndDontSave };
        }

        internal static RenderTexture Target(int width, int height, RenderTextureFormat format)
        {
            RenderTexture texture = new RenderTexture(width, height, 0, format, RenderTextureReadWrite.Linear);
            texture.wrapMode = TextureWrapMode.Clamp;
            texture.hideFlags = HideFlags.HideAndDontSave;
            texture.Create();
            return texture;
        }

        internal static void Release(Object value)
        {
            if (!value) return;
            if (Application.isPlaying) Object.Destroy(value);
            else Object.DestroyImmediate(value);
        }

        public void Advance()
        {
            Tick++;
            Simulate();
        }

        protected abstract void Simulate();
        protected abstract void Paint(RenderTexture destination, Layers layers);

        public void Draw(RenderTexture output, Layers layers = Layers.All)
        {
            int width = output ? output.width : Screen.width;
            int height = output ? output.height : Screen.height;
            if (!canvas || canvas.width != width || canvas.height != height)
            {
                Release(canvas);
                Release(glow);
                Release(temp);
                canvas = Target(width, height, RenderTextureFormat.ARGBHalf);
                glow = Target(Mathf.Max(1, width / 4), Mathf.Max(1, height / 4), RenderTextureFormat.ARGBHalf);
                temp = Target(glow.width, glow.height, RenderTextureFormat.ARGBHalf);
            }

            RenderTexture previous = RenderTexture.active;
            try
            {
                surface.SetFloat("_Clock", Time);
                surface.SetFloat("_Aspect", (float)width / height);
                surface.SetVector("_Show", new Vector4((int)(layers & Layers.Body), (int)(layers & Layers.Detail) / 2, (int)(layers & Layers.Light) / 4, 0));
                Paint(canvas, layers);
                Graphics.Blit(canvas, glow, finish, 0);
                Graphics.Blit(glow, temp, finish, 1);
                Graphics.Blit(temp, glow, finish, 2);
                finish.SetTexture("_Glow", glow);
                finish.SetFloat("_Light", (layers & Layers.Light) != 0 ? 1 : 0);
                finish.SetFloat("_Exposure", Smooth(Time / .19f) * Smooth((Duration - Time) / .26f));
                Graphics.Blit(canvas, output, finish, 3);
            }
            finally
            {
                RenderTexture.active = previous;
            }
        }

        protected static float Smooth(float u) => Mathf.SmoothStep(0, 1, u);
        protected static float Random01(System.Random rng) => (float)rng.NextDouble();

        public virtual void Dispose()
        {
            Release(canvas);
            Release(glow);
            Release(temp);
            Release(surface);
            Release(finish);
        }
    }
}
