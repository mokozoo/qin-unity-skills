using UnityEngine;

namespace Qin.NaturalMotion
{
    // Linearized free-surface elevation and its change per fixed tick. One cell = 12/384 m.
    public sealed class Water : MotionScene
    {
        const int Contact = 67;
        const int Count = 22;
        readonly WaveField pool = new WaveField();
        readonly Vector4[] spheres = new Vector4[Count + 1];
        readonly Vector4[] launches = new Vector4[Count];
        readonly Vector4[] impacts = new Vector4[Count + 1];
#if UNITY_EDITOR
        public RenderTexture Field => pool.Height;
#endif
        int landings;
        float peak;

        public Water(int seed, bool control) : base("Water", control)
        {
            spheres[0].y = .145f + 4.905f * Contact * Step * Contact * Step;
            System.Random random = new System.Random(seed);
            for (int i = 0; i < Count; i++)
            {
                float a = 2.4f * i + Random01(random) * .36f;
                float speed = .62f + 1.19f * Random01(random);
                launches[i] = new Vector4(Mathf.Cos(a) * speed, 1.95f + Random01(random) * 2.36f, Mathf.Sin(a) * speed, .012f + .038f * Random01(random));
            }
        }

        public override Vector4 Reading => new Vector4(spheres[0].y, peak, landings, Tick >= Contact && !Control ? 1 : 0);

        protected override void Simulate()
        {
            float age = (Tick - Contact) * Step;
            float start = Contact * Step;
            float radius = .145f * Smooth(Time * 8) * Smooth((.086f - age) / .086f);
            float drop = .145f + 4.905f * (start * start - Time * Time);
            spheres[0] = new Vector4(0, Mathf.Max(-.145f, drop), 0, radius);
            int hits = 0;
            // Depress the centre, lift the broken lip and return the displaced column.
            if (Tick == Contact) impacts[hits++] = new Vector4(0, 0, .19f, -.087f);
            if (Tick == Contact + 4)
            {
                for (int i = 0; i < 12; i++)
                {
                    float a = Mathf.PI * i / 6;
                    impacts[hits++] = new Vector4(.24f * Mathf.Cos(a), .24f * Mathf.Sin(a), .098f, .022f + .55f * launches[i].w);
                }
            }
            if (Tick == Contact + 18) impacts[hits++] = new Vector4(.008f, -.013f, .135f, .089f);
            for (int i = 0; i < Count; i++)
            {
                Vector4 launch = launches[i];
                float t = age - (i % 6 + 2) * Step;
                if (t <= 0) continue;
                float landing = 2 * launch.y / 9.81f;
                Vector2 velocity = new Vector2(launch.x, launch.z);
                Vector2 origin = velocity.normalized * .17f;
                Vector2 xz = origin + velocity * ((1 - Mathf.Exp(-.88f * t)) / .88f);
                float y = t * (launch.y - 4.905f * t);
                spheres[i + 1] = new Vector4(xz.x, Mathf.Max(0, y), xz.y, launch.w * Smooth(t * 17) * Smooth((landing - t) * 22));
                peak = Mathf.Max(peak, y);
                if (t >= landing && t - Step < landing)
                {
                    impacts[hits++] = new Vector4(xz.x, xz.y, .065f, -.42f * launch.w);
                    landings++;
                }
            }

            pool.Integrate(impacts, Control ? 0 : hits);
        }

        protected override void Paint(RenderTexture destination, Layers layers)
        {
            surface.SetVectorArray("_Drops", spheres);
            surface.SetTexture("_Surface", pool.Height);
            Graphics.Blit(null, destination, surface);
        }

        public override void Dispose()
        {
            pool.Dispose();
            base.Dispose();
        }
    }
}
