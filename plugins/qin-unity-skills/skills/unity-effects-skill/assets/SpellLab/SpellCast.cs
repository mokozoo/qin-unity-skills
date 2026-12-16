using System;
using UnityEngine;
using UnityEngine.VFX;
using static UnityEngine.Mathf;

namespace Qin.Spells
{
    public enum Ability { Tide, Ward, Gate }
    [Flags]
    public enum Parts { Field = 1, Form = 2, Accents = 4, Particles = 8, All = 15 }

    [DisallowMultipleComponent]
    public sealed partial class SpellCast : MonoBehaviour
    {
        public const int Rate = 60;
        public const int LastTick = 216;
        const float Tau = 2 * PI;
        public Parts layers = Parts.All;
        public bool manual;
        [Range(0, 1)] public float flow = 1;
        public bool disableImpulse;
        public float Radius { get; set; } = 2.24f;
        public float GatherSeconds { get; set; } = 1.04f;
        public event Action<Ability> Activated;
        public Ability Current { get; private set; }
        public int Tick { get; private set; } = LastTick;
        public bool Playing => Tick < LastTick;
        public int Vertices => body.Count + lightMesh.Count + solid.Count;
        public int ParticleCount => particles.aliveParticleCount;

        static readonly int Driver = Shader.PropertyToID("Driver");
        static readonly string[] Graphs = { "Fountain", "Motes", "Embers" };
        static readonly int[] Release = { 56, 59, 67 };
        static readonly int[] Stop = { 81, 66, 55 };
        SpellMesh lightMesh, body, solid;
        VisualEffect particles;
        // Count fractional ticks in double. A float delta may round just below an exact boundary.
        const double TickTolerance = .00002;
        double accumulator;
        float t;
        uint seed;
        int cancel;
        bool emitting;

        void Awake()
        {
            // Twelve six-sided crystals, one water grid or shield, and the largest arc batch.
            solid = new SpellMesh(transform, "Crystal", -3, 512, 320);
            body = new SpellMesh(transform, "Body", -2, N * N, 2 * (N - 1) * (N - 1));
            lightMesh = new SpellMesh(transform, "Light", 2, 12288, 12288);
            GameObject dust = new GameObject("Phase particles") { layer = gameObject.layer };
            dust.transform.SetParent(transform, false);
            dust.SetActive(false);
            particles = dust.AddComponent<VisualEffect>();
        }

        public void Cast(Ability ability, uint randomSeed = 1729)
        {
            ResetCast();
            Current = ability;
            seed = randomSeed;
            Tick = 0;
            cancel = -1;
            if (Has(Parts.Particles))
            {
                var asset = Resources.Load<VisualEffectAsset>("QinSpells/" + Graphs[(int)ability] + "-2");
                if (!asset) throw new InvalidOperationException("Missing generated VFX Graph for " + ability);
                particles.visualEffectAsset = asset;
                particles.resetSeedOnPlay = false;
                particles.startSeed = seed;
                particles.transform.localScale = Vector3.one * (ability == Ability.Gate ? .75f : .85f);
                if (!particles.HasVector3(Driver)) throw new InvalidOperationException("Missing Driver input");
            }
            Draw();
        }

        public void Cancel()
        {
            if (Playing && cancel < 0) cancel = Tick;
        }

        void Update()
        {
            if (manual || !Playing) return;
            Advance(Time.deltaTime);
        }

        public void Advance(float deltaSeconds)
        {
            if (!Playing || !(deltaSeconds > 0) || float.IsInfinity(deltaSeconds)) return;
            accumulator += (double)deltaSeconds * Rate;
            while (Playing && accumulator + TickTolerance >= 1)
            {
                accumulator -= 1;
                AdvanceTick(accumulator + TickTolerance < 1);
            }
        }

        public void Step() => AdvanceTick(true);

        void AdvanceTick(bool present)
        {
            if (!Playing) return;
            ++Tick;
            // Arrest growth on cancellation while letting the live tail coast.
            float age = cancel < 0 ? Tick : cancel + 2.8f * (1 - Exp(-.35f * (Tick-cancel)));
            t = age / Rate;
            if (!Playing || (cancel >= 0 && Tick - cancel >= 18))
            {
                ResetCast();
                return;
            }
            if (Current == Ability.Tide) WaveStep();
            if (Has(Parts.Particles)) AdvanceParticles();
            bool notify = Tick == Release[(int)Current] && cancel < 0 && Activated != null;
            // Advance every physical step. Only upload a mesh a frame or an event can observe.
            if (present || notify) Draw();
            if (notify) Activated?.Invoke(Current);
        }

        void AdvanceParticles()
        {
            int start = Current == Ability.Tide ? 48 : 1;
            if (Tick == start && cancel < 0)
            {
                particles.gameObject.SetActive(true);
                particles.Reinit();
                particles.pause = true;
                emitting = true;
            }
            if (!particles.gameObject.activeSelf) return;
            if (emitting && (Tick >= Stop[(int)Current] || cancel >= 0))
            {
                particles.Stop();
                emitting = false;
            }
            if (cancel >= 0)
            {
                float scale = (Current == Ability.Gate ? .75f : .85f) * (1 - Ease(Tick - cancel, 0, 18));
                particles.transform.localScale = Vector3.one * scale;
            }
            particles.Simulate(1f / Rate, 1);
        }

        public void Draw()
        {
            solid.Begin();
            lightMesh.Begin();
            body.Begin();
            if (Playing)
            {
                if (Current == Ability.Tide) Tide();
                else if (Current == Ability.Ward) Ward();
                else Gate();
            }
            float opacity = Ease(t, 0, .42f) * (1 - Ease(t, 2.78f, 3.49f));
            if (cancel >= 0)
            {
                float tail = 1 - Ease(Tick - cancel, 0, 18);
                opacity *= tail * tail;
            }
            solid.Draw(t, flow, opacity);
            body.Draw(t, flow, opacity);
            lightMesh.Draw(t, flow, opacity);
        }

        void ResetCast()
        {
            Tick = LastTick;
            accumulator = 0;
            t = 0;
            Array.Clear(height, 0, height.Length);
            Array.Clear(velocity, 0, velocity.Length);
            if (particles && particles.gameObject.activeSelf)
            {
                particles.Stop();
                particles.gameObject.SetActive(false);
            }
            if (body != null) Draw();
        }

        void OnDisable()
        {
            if (Playing) ResetCast();
        }

        void OnDestroy()
        {
            solid?.Dispose();
            body?.Dispose();
            lightMesh?.Dispose();
        }

        bool Has(Parts layer) => (layers & layer) != 0;
        static float Ease(float value, float start, float end) => SmoothStep(0, 1, (value - start) / (end - start));
        static Vector3 Radial(float angle, float radius) => new Vector3(Cos(angle) * radius, Sin(angle) * radius, 0);
        static Color Ink(Color c, float a) => new Color(c.r, c.g, c.b, c.a * Clamp01(a));

        float Random01(int index)
        {
            unchecked
            {
                uint n = (uint)index * 747796405u + seed * 2891336453u;
                n ^= n >> 16;
                n *= 2246822519u;
                n ^= n >> 13;
                return (n & 65535) / 65535f;
            }
        }

        void Arc(float a, float sweep, float radius, float width, Color ink, float aspect = 1, float y = 0)
        {
            int segments = Max(5, CeilToInt(30 * Abs(sweep)));
            for (int j = 0; j <= segments; j++)
            {
                float u = j / (float)segments;
                Vector3 axis = Radial(a + u * sweep, 1);
                axis.y *= aspect;
                lightMesh.Pair(new Vector3(0, y, 0) + axis * radius, axis * width, ink, u, j > 0);
            }
        }
    }
}
