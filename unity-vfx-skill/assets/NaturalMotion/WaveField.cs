using UnityEngine;

namespace Qin.NaturalMotion
{
    // A shared height and velocity field for the two water cases.
    sealed class WaveField : System.IDisposable
    {
        readonly Material solver = MotionScene.MakeMaterial("Wave");
        public RenderTexture Height { get; private set; } = MotionScene.Target(384, 384, RenderTextureFormat.RGFloat);
        RenderTexture next = MotionScene.Target(384, 384, RenderTextureFormat.RGFloat);

        public WaveField()
        {
            RenderTexture previous = RenderTexture.active;
            RenderTexture.active = Height;
            GL.Clear(false, true, Color.clear);
            RenderTexture.active = previous;
        }

        public void Integrate(Vector4[] impacts, int count)
        {
            solver.SetInt("_Count", count);
            if (count != 0) solver.SetVectorArray("_Impulses", impacts);
            RenderTexture previous = RenderTexture.active;
            try
            {
                Graphics.Blit(Height, next, solver);
                (Height, next) = (next, Height);
            }
            finally
            {
                RenderTexture.active = previous;
            }
        }

        public void Dispose()
        {
            MotionScene.Release(solver);
            MotionScene.Release(Height);
            MotionScene.Release(next);
        }
    }
}
