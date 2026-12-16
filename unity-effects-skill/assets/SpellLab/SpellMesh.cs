using System;
using System.Collections.Generic;
using UnityEngine;

namespace Qin.Spells
{
    // A reused batch of connected paths and surfaces. UV.z selects the local shader calculation.
    internal sealed class SpellMesh : IDisposable
    {
        readonly List<Vector3> positions = new List<Vector3>(24000);
        readonly List<Vector4> uv = new List<Vector4>(24000);
        readonly List<Color> colors = new List<Color>(24000);
        readonly List<int> indices = new List<int>(96000);
        readonly GameObject child;
        readonly Mesh mesh;
        readonly MeshRenderer view;
        readonly Material paint;
        static readonly int Clock = Shader.PropertyToID("_CastSeconds");
        static readonly int Flow = Shader.PropertyToID("_FlowStrength");
        static readonly int Opacity = Shader.PropertyToID("_Opacity");

        public int Count => positions.Count;

        public SpellMesh(Transform root, string pass, int order)
        {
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
            positions.Clear();
            colors.Clear();
            uv.Clear();
            indices.Clear();
        }

        public void Draw(float seconds, float flow, float opacity)
        {
            view.enabled = opacity > 0 && indices.Count > 0;
            if (!view.enabled) return;
            mesh.Clear();
            mesh.SetVertices(positions);
            mesh.SetUVs(0, uv);
            mesh.SetColors(colors);
            mesh.SetTriangles(indices, 0, true);
            paint.SetFloat(Clock, seconds);
            paint.SetFloat(Flow, flow);
            paint.SetFloat(Opacity, Mathf.Clamp01(opacity));
        }

        public void Vertex(Vector3 p, Color color, float x, float y, int kind, float phase = 0)
        {
            positions.Add(p);
            uv.Add(new Vector4(x, y, kind, phase));
            colors.Add(color);
        }

        public void Stitch(int offset = 2)
        {
            int a = Count - 2 - offset;
            indices.Add(a);
            indices.Add(a + 1);
            indices.Add(a + offset);
            indices.Add(a + offset);
            indices.Add(a + 1);
            indices.Add(a + offset + 1);
        }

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

        public void Dispose()
        {
            UnityEngine.Object.Destroy(child);
            UnityEngine.Object.Destroy(mesh);
            UnityEngine.Object.Destroy(paint);
        }
    }
}
