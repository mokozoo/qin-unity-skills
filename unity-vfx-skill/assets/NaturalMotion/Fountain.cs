using UnityEngine;

namespace Qin.NaturalMotion
{
    sealed class Fountain : MotionScene
    {
        // Delay (s), aperture offset (m), horizontal and vertical speeds (m/s).
        // Fitted to the short pulse in the repository's own VFX Graph recording.
        static readonly Vector4[] Jets =
        {
            new Vector4(.0100f, -.0065f, -.1085f, 6.1642f),
            new Vector4(.0227f, -.0239f, -.1680f, 7.4352f),
            new Vector4(.0437f, -.0088f, 1.7083f, 6.4978f),
            new Vector4(.0579f, -.0939f, -1.3831f, 7.3230f),
            new Vector4(.0723f, .1100f, .1407f, 7.3774f),
            new Vector4(.0724f, .0667f, 1.0865f, 6.6308f),
            new Vector4(.0964f, .0315f, -.4941f, 6.1696f),
            new Vector4(.1075f, -.0186f, -1.3700f, 7.3972f),
            new Vector4(.1280f, .0906f, 1.5339f, 6.7984f),
            new Vector4(.1384f, .0513f, -1.3413f, 7.1543f),
            new Vector4(.1544f, .0960f, .0607f, 7.1285f),
            new Vector4(.1575f, .0095f, 1.3933f, 6.7874f),
            new Vector4(.1738f, -.0179f, -1.2249f, 6.0647f),
            new Vector4(.1955f, -.1244f, -1.6856f, 6.1826f),
            new Vector4(.2089f, .0286f, 1.0685f, 6.4532f),
            new Vector4(.2258f, .0763f, -.5977f, 7.0018f),
            new Vector4(.2413f, .0363f, -.1379f, 6.3462f),
            new Vector4(.2443f, -.0326f, -1.0735f, 6.8273f),
            new Vector4(.2579f, .0940f, 1.0570f, 6.7343f),
            new Vector4(.2771f, -.0824f, -.1117f, 7.3837f),
            new Vector4(.2971f, .0281f, -1.1337f, 6.7923f)
        };

        // Visible lifetimes inferred from the taper of each track. Flight continues to contact.
        static readonly float[] Visibility =
        {
            1.32f, 1.02f, 1.30f, 1.20f, 1.24f, 1.29f, 1.35f,
            1.27f, 1.24f, 1.13f, 1.16f, 1.25f, 1.12f, 1.25f,
            1.34f, 1.04f, 1.25f, 1.16f, 1.11f, 1.22f, 1.28f
        };

        const int Groups = 4;
        const int Satellites = 5;
        const float Gravity = 9.81f;
        const float Scale = 894f / (Gravity * 217);
        readonly Vector4[] drops = new Vector4[Groups * Jets.Length * (1 + Satellites)];
        readonly Vector4[] impacts = new Vector4[23];
        readonly WaveField pool = new WaveField();
        readonly Strands mesh = new Strands(Groups * Jets.Length * (3 + Satellites) * 2);
        public override float Duration => 5;
        int live;
        int landings;
        float highest;
        float width;
        public override Vector4 Reading => new Vector4(highest, width, live, landings);

        public Fountain(int seed, bool control) : base("Fountain", control)
        {
            System.Random rng = new System.Random(seed);
            int cursor = 0;
            for (int group = 0; group < Groups; group++)
            {
                foreach (Vector4 initial in Jets)
                {
                    Vector4 jet = initial;
                    jet.x += group == 3 ? 2.27f : .02f + group * .3f;
                    if (group < 3)
                    {
                        jet.z = 3.4f * (Random01(rng) - .5f);
                        jet.w = 6 + 1.46f * Random01(rng);
                    }
                    drops[cursor++] = jet;
                    for (int s = 0; s < Satellites; s++)
                    {
                        Vector4 child = jet;
                        child.x += .036f * Random01(rng);
                        child.y += .091f * (Random01(rng) - .5f);
                        child.z += .79f * (Random01(rng) - .5f);
                        child.w *= .47f + .57f * Random01(rng);
                        drops[cursor++] = child;
                    }
                }
            }
        }

        float Acceleration => Control ? 0 : Gravity;

        protected override void Simulate()
        {
            int hits = 0;
            live = 0;
            highest = 0;
            width = 0;
            for (int i = 0; i < drops.Length; i += Satellites + 1)
            {
                Vector4 jet = drops[i];
                float t = Time - jet.x;
                if (t < 0) continue;
                float end = 2 * jet.w / Gravity;
                float x = jet.y + jet.z * t;
                if (t < end)
                {
                    live++;
                    highest = Mathf.Max(highest, t * (jet.w - .5f * Acceleration * t));
                    width = Mathf.Max(width, Mathf.Abs(x));
                }
                else if (!Control && t - Step < end)
                {
                    impacts[hits++] = new Vector4(x, .33f * Mathf.Sin(i), .095f, -.013f);
                    landings++;
                }
            }
            pool.Integrate(impacts, hits);
        }

        protected override void Paint(RenderTexture destination, Layers layers)
        {
            float pressure = Smooth(Time * 7) * Smooth((1.22f - Time) * 3.5f)
                + Smooth((Time - 2.25f) * 9) * Smooth((2.85f - Time) * 3.5f);
            surface.SetFloat("_Pressure", pressure);
            surface.SetTexture("_Surface", pool.Height);
            Graphics.Blit(null, destination, surface, 0);
            for (int i = 0; i < drops.Length; i++)
            {
                bool bead = i % (Satellites + 1) == 0;
                if ((layers & (bead ? Layers.Body : Layers.Detail)) == 0) continue;
                Vector4 d = drops[i];
                float t = Time - d.x;
                float landing = 2 * d.w / Gravity;
                float taper = Visibility[i / (Satellites + 1) % Jets.Length];
                float life = Mathf.Min(landing, bead ? taper : 1.49f);
                if (t <= 0 || t >= life) continue;
                float gate = Smooth(t / .079f) * Smooth(((bead ? taper : life) - t) / .45f)
                    * Smooth((landing - t) / .095f);
                float y = t * (d.w - .5f * Acceleration * t);
                Vector3 center = new Vector3((d.y + t * d.z) * Scale, Scale * y - 104.5f / 217, 0);
                Vector3 axis = new Vector3(d.z, d.w - Acceleration * t, 0).normalized;
                float size = (bead ? .84f : .28f + .15f * Mathf.Sin(i * 17)) * (.84f + .16f * Mathf.Cos(1.31f * t));
                float r = size * Mathf.Sqrt(gate) / 217;
                Vector3 normal = new Vector3(-axis.y, axis.x, 0) * (r * 3.89f);
                Vector3 length = axis * (r * (7.9f + .36f * Mathf.Abs(d.w - Acceleration * t)));
                Color tint = new Color(.18f, .88f, 1.48f) * ((bead ? 1 : .87f) * Smooth((life - t) / .12f) * Smooth(t / .06f));
                mesh.Begin();
                mesh.Add(center - length, normal, tint, -1);
                mesh.Add(center + length, normal, tint, 1);
            }
            if (!Control && (layers & Layers.Detail) != 0) DrawLandings();
            mesh.Draw(surface, destination);
        }

        void DrawLandings()
        {
            for (int i = 0; i < drops.Length; i += Satellites + 1)
            {
                Vector4 jet = drops[i];
                float impact = 2 * jet.w / Gravity;
                float age = Time - jet.x - impact;
                if (age <= 0 || age > .29f) continue;
                for (int side = -1; side <= 1; side += 2)
                {
                    float up = 1.12f + .25f * Mathf.Sin(i + side);
                    float y = age * (up - .5f * Gravity * age);
                    if (y <= 0) continue;
                    float gate = Smooth(y * 43);
                    float x = jet.y + jet.z * impact + side * (1 - Mathf.Exp(-3 * age)) * .36f;
                    Vector3 p = new Vector3(x * Scale, Scale * y - 104.5f / 217 + .023f * Mathf.Sin(i), 0);
                    float r = .0049f * gate;
                    Color tint = new Color(.29f, 1.4f, 2.23f) * gate;
                    mesh.Begin();
                    mesh.Add(p - r * Vector3.up, r * Vector3.right, tint, -1);
                    mesh.Add(p + r * Vector3.up, r * Vector3.right, tint, 1);
                }
            }
        }

        public override void Dispose()
        {
            pool.Dispose();
            mesh.Dispose();
            base.Dispose();
        }
    }
}
