using System;
using System.Runtime.CompilerServices;
using UnityEngine;

namespace Qin.Spells
{
    // A reused batch of connected paths and surfaces. UV.z selects the local shader calculation.
    internal sealed class SpellMesh : IDisposable
    {
        readonly Vector3[] positions;
        readonly Vector4[] uv;
        readonly Color[] colors;
        readonly ushort[] indices;
        int indexCount;
        bool water, uploadedWater;
        readonly GameObject child;
        readonly Mesh mesh;
        readonly MeshRenderer view;
        readonly Material paint;
        static readonly int Clock = Shader.PropertyToID("_CastSeconds");
        static readonly int Flow = Shader.PropertyToID("_FlowStrength");
        static readonly int Opacity = Shader.PropertyToID("_Opacity");

        public int Count { get; private set; }

        public SpellMesh(Transform root, string pass, int order, int vertices, int triangles)
        {
            positions = new Vector3[vertices];
            uv = new Vector4[vertices];
            colors = new Color[vertices];
            indices = new ushort[triangles * 3];
            child = new GameObject(pass) { layer = root.gameObject.layer };
            child.transform.SetParent(root, false);
            mesh = new Mesh { name = "Cast " + pass, hideFlags = HideFlags.DontSave };
            mesh.MarkDynamic();
            child.AddComponent<MeshFilter>().sharedMesh = mesh;
            view = child.AddComponent<MeshRenderer>();
            view.sortingOrder = order;
            Shader shader = Resources.Load<Shader>("QinSpells/" + pass);
            if (!shader || !shader.isSupported) throw new InvalidOperationException("Missing spell graph " + pass);
            paint = new Material(shader) { hideFlags = HideFlags.DontSave };
            if (!paint.HasProperty(Clock) || !paint.HasProperty(Flow) || !paint.HasProperty(Opacity))
                throw new InvalidOperationException("Unbound spell inputs");
            view.sharedMaterial = paint;
        }

        public void Begin()
        {
            Count = indexCount = 0;
            water = false;
        }

        // This grid is planar. The only changing component is the solver response in UV.w.
        public bool BeginWater(int side)
        {
            water = true;
            if (!uploadedWater) return false;
            Count = side * side;
            indexCount = 6 * (side - 1) * (side - 1);
            return true;
        }

        [MethodImpl(MethodImplOptions.AggressiveInlining)]
        public void WaterResponse(int n, float response) => uv[n].w = response;

        public void Draw(float seconds, float flow, float opacity)
        {
            view.enabled = opacity > 0 && indexCount > 0;
            if (!view.enabled)
            {
                uploadedWater = false;
                return;
            }
            if (!water || !uploadedWater)
            {
                mesh.Clear();
                mesh.SetVertices(positions, 0, Count);
                mesh.SetColors(colors, 0, Count);
                mesh.SetTriangles(indices, 0, indexCount, 0, true);
            }
            mesh.SetUVs(0, uv, 0, Count);
            uploadedWater = water;
            paint.SetFloat(Clock, seconds);
            paint.SetFloat(Flow, flow);
            paint.SetFloat(Opacity, Mathf.Clamp01(opacity));
        }

        [MethodImpl(MethodImplOptions.AggressiveInlining)]
        public void Vertex(Vector3 p, Color color, float x, float y, int kind, float phase = 0)
        {
            int n = Count++;
            positions[n] = p;
            uv[n] = new Vector4(x, y, kind, phase);
            colors[n] = color;
        }

        [MethodImpl(MethodImplOptions.AggressiveInlining)]
        public void Stitch(int offset = 2)
        {
            int a = Count - 2 - offset;
            int i = indexCount;
            indices[i] = (ushort)a;
            indices[i + 1] = (ushort)(a + 1);
            indices[i + 2] = (ushort)(a + offset);
            indices[i + 3] = (ushort)(a + offset);
            indices[i + 4] = (ushort)(a + 1);
            indices[i + 5] = (ushort)(a + offset + 1);
            indexCount += 6;
        }

        [MethodImpl(MethodImplOptions.AggressiveInlining)]
        public void Pair(Vector3 p, Vector3 side, Color tint, float u, bool connect, int kind = 0, float phase = 0)
        {
            Vertex(p - side, tint, u, -1, kind, phase);
            Vertex(p + side, tint, u, 1, kind, phase);
            if (connect) Stitch();
        }

        public void Spot(Vector3 p, float size, Color color, int type = 1, float aspect = 1, float roll = 0)
        {
            if (size <= 0 || color.a <= 0) return;
            Vector3 side = new Vector3(Mathf.Cos(roll), Mathf.Sin(roll), 0) * size;
            Vector3 up = new Vector3(-side.y, side.x, 0) * aspect;
            Pair(p - side, up, color, -1, false, type);
            Pair(p + side, up, color, 1, true, type);
        }

        // Cache a bounded history of fixed-topology ribbons. All slots share indices, UVs and RGB.
        // Each pair has one changing alpha. The cache owns no renderer, material or Unity object.
        internal sealed class StripHistory
        {
            const int Slots = 32;
            readonly float[] times = new float[Slots];
            readonly Vector3[] points;
            readonly float[] alpha;
            readonly Vector4[] coordinates;
            readonly Color[] tints;
            readonly ushort[] triangles;
            bool initialized;

            public StripHistory(int strips, int samples)
            {
                int pairs = strips * samples;
                points = new Vector3[Slots * pairs * 2];
                alpha = new float[Slots * pairs];
                coordinates = new Vector4[pairs * 2];
                tints = new Color[pairs];
                triangles = new ushort[strips * (samples - 1) * 6];
            }

            public void Save(SpellMesh source, int tick, float time)
            {
                if (source.Count != coordinates.Length || source.indexCount != triangles.Length)
                    throw new InvalidOperationException("Unexpected vortex topology");
                if (!initialized)
                {
                    Array.Copy(source.indices, triangles, triangles.Length);
                    Array.Copy(source.uv, coordinates, coordinates.Length);
                    for (int i = 0; i < tints.Length; ++i) tints[i] = source.colors[2*i];
                    initialized = true;
                }
                int slot = tick % Slots;
                Array.Copy(source.positions, 0, points, slot * coordinates.Length, coordinates.Length);
                int start = slot * tints.Length;
                for (int i = 0; i < tints.Length; ++i) alpha[start+i] = source.colors[2*i].a;
                times[slot] = time;
            }

            public bool Restore(SpellMesh dest, int tick, float time)
            {
                int slot = tick % Slots;
                if (!initialized || time <= 0 || times[slot] != time) return false;
                dest.Count = coordinates.Length;
                dest.indexCount = triangles.Length;
                Array.Copy(points, slot * coordinates.Length, dest.positions, 0, dest.Count);
                Array.Copy(coordinates, dest.uv, dest.Count);
                Array.Copy(triangles, dest.indices, dest.indexCount);
                int start = slot * tints.Length;
                for (int i = 0; i < tints.Length; ++i)
                {
                    Color tint = tints[i];
                    tint.a = alpha[start+i];
                    dest.colors[2*i] = dest.colors[2*i+1] = tint;
                }
                return true;
            }
        }

        public void Dispose()
        {
            UnityEngine.Object.Destroy(child);
            UnityEngine.Object.Destroy(mesh);
            UnityEngine.Object.Destroy(paint);
        }
    }
}
