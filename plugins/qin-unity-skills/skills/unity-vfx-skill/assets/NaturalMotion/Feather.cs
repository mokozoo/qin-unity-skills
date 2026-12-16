using UnityEngine;

namespace Qin.NaturalMotion
{
    sealed class Feather : MotionScene
    {
        readonly Strands vane = new Strands(8500);
        readonly float[] variations = new float[640];
        readonly float phase;
        Vector2 center = new Vector2(-.25f, 2.14f);
        Vector2 velocity;
        float pitch;
        float omega;
        float roll;
        float flexibility;

        public Feather(int seed, bool control) : base("Feather", control)
        {
            System.Random random = new System.Random(seed);
            phase = (Random01(random) - .5f) * .51f;
            for (int i = 0; i < variations.Length; i++) variations[i] = Random01(random);
        }

        public override float Duration => 5;
        public override Vector4 Reading => new Vector4(center.x, center.y, pitch, roll);

        protected override void Simulate()
        {
            float t = Time;
            float gust = 2.93f * t + .24f * Mathf.Sin(2 * t) + phase;
            Vector2 wind = new Vector2(1.33f * Mathf.Sin(gust - 1.3f) + .24f * Mathf.Cos(5.1f * t),
                                       .25f * Mathf.Sin(gust + .6f) + .18f * Mathf.Sin(5.8f * t));
            // Reduced pitch oscillator, projected quadratic pressure and tangential drag.
            float target = -.53f * Mathf.Sin(gust - .8f);
            omega += (32 * (target - pitch) - 5.6f * omega) * Step;
            pitch += omega * Step;
            roll = .88f * Mathf.Sin(gust + .37f) + .39f * Mathf.Sin(5.3f * t + phase);
            Vector2 normal = new Vector2(-Mathf.Sin(pitch), Mathf.Cos(pitch));
            Vector2 relative = velocity - wind;
            float speed = Vector2.Dot(normal, relative);
            Vector2 pressure = -13 * normal * (speed * Mathf.Abs(speed));
            Vector2 gravity = Control ? Vector2.zero : new Vector2(0, -9.81f);
            velocity += (gravity + pressure - 1.35f * relative) * Step;
            center += velocity * Step;
            flexibility += (omega * .057f - flexibility) * (7 * Step);
        }

        Vector3 Shaft(float u)
        {
            float arc = .11f * Mathf.Sin(3.2f * u - .55f);
            float lag = flexibility * (.4f - u * u) + .037f * Mathf.Sin(4.7f * Time - u * 3.3f);
            return new Vector3(1.34f * (u - .51f), arc + lag, .15f * Mathf.Cos(u * 2.3f + 2.9f * Time));
        }

        protected override void Paint(RenderTexture destination, Layers layers)
        {
            Graphics.Blit(null, destination, surface, 0);
            Vector3 position = center / 3.1f;
            Quaternion pose = Quaternion.Euler(0, 0, pitch * Mathf.Rad2Deg);
            if ((layers & Layers.Body) != 0)
            {
                for (int side = -1; side <= 1; side += 2)
                    for (int i = 0; i < 204; i++) Barb(position, pose, side, i, false);
            }
            if ((layers & Layers.Detail) != 0)
            {
                for (int side = -1; side <= 1; side += 2)
                    for (int i = 0; i < 67; i++) Barb(position, pose, side, i, true);
                vane.Begin();
                for (int i = 0; i <= 72; i++)
                {
                    float u = i / 72f;
                    Vector3 p = position + pose * Shaft(u);
                    vane.Add(p, pose * Vector3.up * (.009f - .0075f * u), new Color(2.15f, 1.23f, .48f, .95f), u);
                }
            }
            vane.Draw(surface, destination);
        }

        void Barb(Vector3 position, Quaternion pose, int side, int index, bool down)
        {
            int key = index + (side == 1 ? 240 : 0) + (down ? 300 : 0);
            float r = variations[key];
            float u = down ? .095f + .23f * index / 67 : .165f + .834f * index / 204;
            float shape = Mathf.Pow(Mathf.Max(0, Mathf.Sin((u - .16f) * 3.74f)), .68f);
            float width = down ? .052f + r * .108f : (.991f + .042f * r) * shape * (side > 0 ? .164f : .21f);
            float strand = down ? .0028f : .0078f;
            float opening = Mathf.Pow(Mathf.Max(0, Mathf.Cos(63 * u + side * 2)), 38);
            float twist = roll + .49f * (u - .5f) + .21f * Mathf.Sin(4 * u - Time * 4);
            Vector3 direction = new Vector3(0, Mathf.Cos(twist), Mathf.Sin(twist));
            Vector3 transverse = new Vector3(0, -direction.z, direction.y);
            float shine = .5f + .5f * Mathf.Sin(twist * 2.5f + 3.5f * u + side * .8f);
            float tint = (.68f + r * .56f) * (.46f + .61f * shine) * (1 - .32f * opening);
            Color root = Color.Lerp(new Color(.055f, .28f, .36f), new Color(.76f, .53f, .28f), u * u);
            Color edge = Color.Lerp(new Color(.81f, 1.56f, 1.72f), new Color(2.8f, 1.74f, .61f), Smooth((u - .46f) * 2));
            Vector3 bend = pose * new Vector3(strand, -side * strand * .42f, 0);
            Vector3 source = Shaft(u);
            vane.Begin();
            for (int j = 0; j <= 12; j++)
            {
                float v = j / 12f;
                float flutter = Mathf.Sin(8 * Time - 4 * v + u * 20 + (down ? 8 * r : 0));
                float sweep = down ? (.18f * r - .10f) * v + .037f * flutter * v : (.47f * shape * (1.08f - u) + .009f * r) * v - .045f * v * v * shape;
                sweep -= opening * v * v * .055f;
                float span = side * width * v * (1 + (down ? .22f : .042f) * flutter);
                Vector3 p = source + new Vector3(sweep, 0, 0) + direction * span;
                p += transverse * ((.033f + .11f * flexibility) * v * v * shape + .017f * flutter * v);
                Color color = Color.Lerp(root, edge, .23f + .77f * v) * tint;
                color.a = (down ? .64f : .99f) * (1 - Smooth((v - .76f) * 4.2f) * .75f);
                vane.Add(position + pose * p, bend * (1 - .76f * v * v), color, v);
            }
        }

        public override void Dispose()
        {
            vane.Dispose();
            base.Dispose();
        }
    }
}
