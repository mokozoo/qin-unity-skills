using System.Collections.Generic;
using UnityEngine;

namespace Qin.NaturalMotion
{
    // Time is expanded to show the two propagation directions at 60 frames per second.
    sealed class Lightning : MotionScene
    {
        sealed class Channel
        {
            public Vector3[] points;
            public float start;
            public float span;
            public int depth;
        }

        readonly List<Channel>[] channels = { new List<Channel>(), new List<Channel>() };
        readonly Strands lines = new Strands(2600);
        readonly System.Random rng;
        int Event => Time < 1.9f ? 0 : 1;
        float Delta => Time - (Event == 0 ? .88f : 2.63f);
        float Leader
        {
            get
            {
                float u = Mathf.Clamp01(1 + Delta / .25f);
                float steps = (u * u * .56f + .44f * u) * 13;
                return (Mathf.Floor(steps) + Smooth(Mathf.Repeat(steps, 1) * 1.46f)) / 13;
            }
        }
        float Return => Control ? 0 : (Pulse(Delta, .14f) + .52f * Pulse(Delta - .18f, .085f))
            * Smooth((.93f - Delta) / .26f);
        float Ground => channels[Event][0].points[128].x;
        public override Vector4 Reading => new Vector4(Leader, Return, Ground, channels[Event].Count);

        public Lightning(int seed, bool control) : base("Lightning", control)
        {
            rng = new System.Random(seed);
            for (int i = 0; i < channels.Length; i++)
            {
                float side = i == 0 ? -1 : 1;
                Vector3 top = new Vector3(side * Range(.49f, .9f), 1.04f, 0);
                Vector3 ground = new Vector3(side * Range(.04f, .52f), -.58f, 0);
                Branch(channels[i], top, ground, 0, 1, 0);
            }
        }

        float Range(float low, float high) => Mathf.Lerp(low, high, Random01(rng));

        void Branch(List<Channel> eventPaths, Vector3 a, Vector3 b, float start, float span, int depth)
        {
            int count = depth == 0 ? 128 : (depth == 1 ? 32 : 8);
            Vector3[] path = new Vector3[count + 1];
            path[0] = a;
            path[count] = b;
            float amplitude = (a - b).magnitude * .246f;
            for (int half = count / 2; half >= 1; half /= 2)
            {
                for (int j = half; j < count; j += 2 * half)
                {
                    Vector3 dir = (path[j + half] - path[j - half]).normalized;
                    Vector3 cross = new Vector3(dir.y, -dir.x, 0);
                    path[j] = (path[j + half] + path[j - half]) * .5f +
                        amplitude * (Range(-1, 1) * cross + Range(-.45f, .45f) * Vector3.forward);
                }
                amplitude *= .63f;
            }
            eventPaths.Add(new Channel { points = path, start = start, span = span, depth = depth });
            if (depth == 2) return;
            int forks = depth == 0 ? rng.Next(11, 16) : rng.Next(1, 4);
            for (int j = 0; j < forks; j++)
            {
                int at = (int)(count * Range(.052f, .79f));
                float u = (float)at / count;
                float length = Range(.32f, .95f) * Mathf.Min(.97f - (start + u * span), .63f * span);
                float side = j % 2 == 0 ? 1 : -1;
                Vector3 end = path[at] + length * new Vector3(side * Range(.85f, 2), Range(-1.47f, .36f), Range(-.3f, .3f));
                end.y = Mathf.Max(-.52f, end.y);
                Branch(eventPaths, path[at], end, start + u * span, length, depth + 1);
            }
        }

        static float Pulse(float time, float decay)
        {
            float age = Mathf.Max(0, time - .032f) / decay;
            return Smooth(time / .032f) * Mathf.Exp(-age * age / (1 + age));
        }

        protected override void Simulate() { } // Channels are sampled analytically at the shared tick.

        protected override void Paint(RenderTexture destination, Layers layers)
        {
            float leader = Leader;
            float dt = Delta;
            float flash = Return;
            float fade = Mathf.Exp(-Mathf.Max(0, dt) * 8) * Smooth((.93f - dt) / .26f);
            surface.SetVector("_Strike", new Vector4(Ground, flash,
                fade * Smooth(leader * 1.8f), channels[Event][0].points[0].x));
            Graphics.Blit(null, destination, surface, 0);
            if (leader <= 0 || fade == 0) return;
            foreach (Channel channel in channels[Event])
            {
                bool main = channel.depth == 0;
                if ((layers & (main ? Layers.Body : Layers.Detail)) == 0 || leader <= channel.start) continue;
                Vector3[] path = channel.points;
                float spread = main ? 1 : (channel.depth == 1 ? .68f : .42f);
                lines.Begin();
                for (int j = 0; j < path.Length; j++)
                {
                    float u = (float)j / (path.Length - 1);
                    float travel = channel.start + u * channel.span;
                    if (travel > leader + .035f) break;
                    float revealed = Smooth((leader - travel + .013f) / .038f);
                    if (leader >= .97f) revealed = Mathf.Lerp(revealed, 1, Smooth((leader - .97f) / .03f));
                    float returnFront = Smooth((1.19f * Smooth(dt / .046f) - (1 - travel)) / .19f);
                    float stroke = flash * returnFront * (main ? 1 : .79f * fade);
                    float taper = main ? 1 : 1 - Smooth((u - .23f) / .77f);
                    float energy = revealed * taper * (.25f * fade + 3.4f * stroke);
                    Vector3 d = path[Mathf.Min(j+1, path.Length-1)] - path[Mathf.Max(j-1, 0)];
                    Vector3 normal = new Vector3(-d.y, d.x, 0).normalized;
                    float width = (.009f + .012f * Mathf.Sqrt(stroke)) * spread * Mathf.Sqrt(revealed * taper);
                    lines.Add(path[j], normal * width, new Color(.49f, .71f, 1.85f) * (spread * energy), u);
                }
            }
            lines.Draw(surface, destination);
        }

        public override void Dispose()
        {
            lines.Dispose();
            base.Dispose();
        }
    }
}
