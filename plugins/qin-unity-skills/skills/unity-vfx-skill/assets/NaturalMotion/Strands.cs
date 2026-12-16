using System.Collections.Generic;
using UnityEngine;
using UnityEngine.Rendering;

namespace Qin.NaturalMotion
{
    // Each sample has a true spatial centre and an independently varying width.
    sealed class Strands : System.IDisposable
    {
        readonly Mesh mesh;
        readonly List<Vector3> positions;
        readonly List<Vector2> coordinates;
        readonly List<Color> colors;
        readonly List<int> indices;
        int start;

        public Strands(int samples)
        {
            positions = new List<Vector3>(samples * 2);
            coordinates = new List<Vector2>(samples * 2);
            colors = new List<Color>(samples * 2);
            indices = new List<int>(samples * 6);
            mesh = new Mesh { indexFormat = IndexFormat.UInt32, hideFlags = HideFlags.HideAndDontSave };
            mesh.MarkDynamic();
        }

        public void Begin() => start = positions.Count;

        public void Add(Vector3 point, Vector3 halfWidth, Color tint, float u)
        {
            int i = positions.Count;
            positions.Add(point - halfWidth);
            positions.Add(point + halfWidth);
            coordinates.Add(new Vector2(-1, u));
            coordinates.Add(new Vector2(1, u));
            colors.Add(tint);
            colors.Add(tint);
            if (i == start) return;
            indices.Add(i - 2);
            indices.Add(i - 1);
            indices.Add(i);
            indices.Add(i);
            indices.Add(i - 1);
            indices.Add(i + 1);
        }

        public void Draw(Material material, RenderTexture canvas)
        {
            if (indices.Count != 0)
            {
                mesh.Clear();
                mesh.SetVertices(positions);
                mesh.SetUVs(0, coordinates);
                mesh.SetColors(colors);
                mesh.SetTriangles(indices, 0, false);
                mesh.bounds = new Bounds(Vector3.zero, Vector3.one * 20);
                RenderTexture.active = canvas;
                if (!material.SetPass(1)) throw new System.InvalidOperationException("Invalid strand pass");
                Graphics.DrawMeshNow(mesh, Matrix4x4.identity);
            }
            positions.Clear();
            coordinates.Clear();
            colors.Clear();
            indices.Clear();
        }

        public void Dispose()
        {
            if (Application.isPlaying) Object.Destroy(mesh);
            else Object.DestroyImmediate(mesh);
        }
    }
}
