using UnityEngine;

namespace Qin.NaturalMotion
{
    // Passive tracers in a prescribed three-dimensional velocity field.
    sealed class Stream : MotionScene
    {
        const int Count = 480;
        const int History = 96;
        public override float Duration => 5;
        readonly Strands trails = new Strands(Count * (History / 2 + 5));
        readonly Vector3[,] points = new Vector3[Count, History];
        readonly int[] birth = new int[Count];
        readonly float[] radii = new float[Count];
        readonly Color[] colors = new Color[Count];
        readonly float phase;
        int live;
        public override Vector4 Reading
        {
            get
            {
                Vector3 p = points[0, Mathf.Min(Tick, (int)(2.92f * Rate)) % History];
                return new Vector4(p.x, p.y, p.z, live);
            }
        }

        public Stream(int seed, bool control) : base("Stream", control)
        {
            System.Random rng = new System.Random(seed);
            phase = Random01(rng) * 6.28f;
            for (int i = 0; i < Count; i++)
            {
                float u = (float)i / Count;
                birth[i] = Mathf.RoundToInt(2.05f * Rate * Mathf.Pow(u, 1.08f));
                float t = birth[i] * Step;
                float sign = i % 2 == 0 ? 1 : -1;
                bool spark = IsSpark(i);
                float spread = spark ? .46f : .155f;
                float radius = .36f + spread * (Random01(rng) + Random01(rng) - 1);
                float angle = .34f * Mathf.Sin(5 * t + phase) + spread * (Random01(rng) - .5f) * 3;
                float x = -1.67f + .065f * Mathf.Sin(4 * t);
                points[i, birth[i] % History] = new Vector3(x, Axis(x, t) + sign * radius * Mathf.Cos(angle),
                    sign * radius * Mathf.Sin(angle));
                radii[i] = (.0048f + .0055f * Random01(rng)) * (spark ? 1.24f : 1);
                Color tint = sign > 0 ? new Color(.018f, .76f, 1.55f) : new Color(1.65f, .42f, .07f);
                colors[i] = Color.Lerp(tint, new Color(.86f, .94f, 1), .22f * Random01(rng));
            }
        }

        static bool IsSpark(int index) => index % 5 < 2;
        static float Axis(float x, float t) => .29f * Mathf.Sin(2.4f * x - 1.6f * t);

        Vector3 Velocity(Vector3 p, float t)
        {
            float speed = 1.29f + .24f * Mathf.Cos(2.6f * p.x + .85f * t) + .09f * p.z;
            float twist = Control ? 0 : 3.48f + .97f * Mathf.Sin(2.1f * p.x - 1.7f * t + phase);
            float normal = p.y - Axis(p.x, t);
            float slope = .29f * (2.4f * speed - 1.6f) * Mathf.Cos(2.4f * p.x - 1.6f * t);
            return new Vector3(speed, slope - twist * p.z - .045f * normal, twist * normal - .045f * p.z);
        }

        protected override void Simulate()
        {
            live = 0;
            for (int i = 0; i < Count; i++)
            {
                int age = Tick - birth[i];
                if (age <= 0 || age > 2.92f * Rate) continue;
                Vector3 p = points[i, (Tick - 1) % History];
                Vector3 mid = p + .5f * Step * Velocity(p, Time - Step);
                points[i, Tick % History] = p + Step * Velocity(mid, Time - .5f * Step);
                live++;
            }
        }

        protected override void Paint(RenderTexture destination, Layers layers)
        {
            Graphics.Blit(null, destination, surface, 0);
            for (int i = 0; i < Count; i++)
            {
                int age = Tick - birth[i];
                if (age < 2 || age > 2.92f * Rate) continue;
                bool spark = IsSpark(i);
                if ((layers & (spark ? Layers.Detail : Layers.Body)) == 0) continue;
                int length = spark ? 18 : History - 2;
                float gate = Smooth(age * Step / .21f) * Smooth((2.92f - age * Step) / .56f);
                trails.Begin();
                for (int j = 0; j <= Mathf.Min(length, age); j += 2)
                {
                    Vector3 position = points[i, (Tick - j) % History];
                    Vector3 tangent = j == 0 ? position - points[i, (Tick - 1) % History]
                        : points[i, (Tick - j + 1) % History] - position;
                    Vector3 normal = new Vector3(-tangent.y, tangent.x, 0).normalized;
                    float u = (float)j / length;
                    float head = Mathf.Exp(-3500 * u * u);
                    float fade = gate * Smooth(1 - u) * Smooth((age - j) / 8f);
                    float width = radii[i] * Mathf.Sqrt(fade) * (1 + head * .27f);
                    Color tint = colors[i] * (fade * (spark ? .53f + 1.7f * head : .18f + .65f * head));
                    if (j == 0)
                    {
                        Vector3 cap = tangent.normalized * width;
                        trails.Add(position + cap, Vector3.zero, tint * .12f, 0);
                        trails.Add(position + .86f * cap, normal * (.5f * width), tint * .58f, 0);
                        trails.Add(position + .5f * cap, normal * (.86f * width), tint, 0);
                    }
                    trails.Add(position, normal * width, tint, u);
                }
            }
            trails.Draw(surface, destination);
        }

        public override void Dispose()
        {
            trails.Dispose();
            base.Dispose();
        }
    }
}
