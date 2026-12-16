using UnityEngine;

namespace Qin.WorldSpace
{
    // The camera and projected XY path are identical. Only the right ring travels in depth.
    [RequireComponent(typeof(Camera))]
    public sealed class WorldComparison : MonoBehaviour
    {
        public bool scrub;
        [Range(0, 4)] public float seconds;
        public bool hideGems;
        public bool hideOrbits;
        readonly Mesh[] geometry = new Mesh[4];
        readonly Material[] surfaces = new Material[4];
        readonly MeshRenderer[] pieces = new MeshRenderer[4];
        const float Offset = 1.17f;

#if UNITY_EDITOR
        [UnityEditor.MenuItem("Tools/Qin/Set up 2D and 3D comparison")]
        static void CreatePreview()
        {
            GameObject demo = new GameObject("Orbit comparison", typeof(WorldComparison));
            UnityEditor.Undo.RegisterCreatedObjectUndo(demo, "Create orbit comparison");
            UnityEditor.Selection.activeGameObject = demo;
        }
#endif

        void OnEnable()
        {
            Camera camera = GetComponent<Camera>();
            camera.orthographic = true;
            camera.orthographicSize = Offset * Mathf.Max(1, 2 / camera.aspect);
            camera.clearFlags = CameraClearFlags.SolidColor;
            camera.backgroundColor = new Color(.035f, .055f, .105f);
            camera.depth = 50;
            for (int index = 0; index < 4; index++)
            {
                bool volume = index >= 2;
                bool orbit = index % 2 == 1;
                GameObject part = new GameObject(orbit ? "Orbit" : "Gem", typeof(MeshFilter), typeof(MeshRenderer));
                part.transform.SetParent(transform, false);
                part.transform.localPosition = new Vector3(volume ? Offset : -Offset, 0, 6);
                Mesh mesh = orbit ? Ring(volume) : Gem(volume);
                part.GetComponent<MeshFilter>().sharedMesh = mesh;
                geometry[index] = mesh;
                Material material = new Material(Resources.Load<Shader>("QinSpaces/" + (orbit ? "Ribbon" : "Gem")));
                material.SetFloat("_Volume", volume ? 1 : 0);
                if (orbit) material.SetInt("_Compare", (int)(volume ? UnityEngine.Rendering.CompareFunction.LessEqual : UnityEngine.Rendering.CompareFunction.Always));
                surfaces[index] = material;
                pieces[index] = part.GetComponent<MeshRenderer>();
                pieces[index].sharedMaterial = material;
            }
            Present();
        }

        void Update()
        {
            if (!scrub) seconds = Mathf.Repeat(seconds + Time.deltaTime, 4);
            Present();
        }

        public void Present()
        {
            float phase = seconds * Mathf.PI * .5f;
            float angle = phase + .29f * Mathf.Sin(phase * 2);
            for (int i = 0; i < 4; i++)
            {
                surfaces[i].SetFloat("_Angle", angle);
                pieces[i].enabled = i % 2 == 0 ? !hideGems : !hideOrbits;
            }
            pieces[2].transform.localRotation = Quaternion.Euler(11 * Mathf.Sin(phase), angle * Mathf.Rad2Deg, 5);
        }

        // A flat, unlit fan on the left. A faceted closed surface on the right.
        static Mesh Gem(bool volume)
        {
            const int sides = 14;
            int bands = volume ? 8 : 4;
            Vector3[] points = new Vector3[bands * sides * 6];
            int[] indices = new int[points.Length];
            int cursor = 0;
            for (int j = 0; j < bands; j++)
            for (int k = 0; k < sides; k++)
            {
                Vector3 a = Corner(j, k, volume);
                Vector3 b = Corner(j + 1, k, volume);
                Vector3 c = Corner(j, k + 1, volume);
                Vector3 d = Corner(j + 1, k + 1, volume);
                points[cursor++] = a;
                points[cursor++] = c;
                points[cursor++] = b;
                points[cursor++] = c;
                points[cursor++] = d;
                points[cursor++] = b;
            }
            for (int i = 0; i < indices.Length; i++) indices[i] = i;
            Mesh mesh = new Mesh { vertices = points, triangles = indices };
            mesh.RecalculateNormals();
            return mesh;
        }

        static Vector3 Corner(int row, int column, bool volume)
        {
            float pitch = Mathf.PI * row / 8;
            float yaw = 2 * Mathf.PI * (column + .5f * (row % 2)) / 14;
            float r = Mathf.Sin(pitch);
            return .61f * new Vector3(r * Mathf.Cos(yaw), r * Mathf.Sin(yaw), volume ? -Mathf.Cos(pitch) : 0);
        }

        static Mesh Ring(bool volume)
        {
            const int count = 320;
            Vector3[] points = new Vector3[(count + 1) * 2];
            Vector2[] uv = new Vector2[points.Length];
            int[] triangles = new int[count * 6];
            int cursor = 0;
            for (int i = 0; i <= count; i++)
            {
                float angle = i * Mathf.PI * 2 / count;
                float x = Mathf.Cos(angle);
                float y = Mathf.Sin(angle);
                Vector3 p = new Vector3(.97f * x, .323f * y, volume ? .915f * y : 0);
                Vector3 width = new Vector3(.323f * x, .97f * y, 0).normalized * .108f;
                int n = 2 * i;
                points[n] = p - width;
                points[n+1] = p + width;
                uv[n] = new Vector2(angle, -1);
                uv[n+1] = new Vector2(angle, 1);
                if (i == count) break;
                triangles[cursor++] = n;
                triangles[cursor++] = n + 1;
                triangles[cursor++] = n + 2;
                triangles[cursor++] = n + 1;
                triangles[cursor++] = n + 3;
                triangles[cursor++] = n + 2;
            }
            return new Mesh { vertices = points, uv = uv, triangles = triangles };
        }

        void OnDisable()
        {
            for (int i = 0; i < pieces.Length; i++)
            {
                if (pieces[i]) Destroy(pieces[i].gameObject);
                if (geometry[i]) Destroy(geometry[i]);
                if (surfaces[i]) Destroy(surfaces[i]);
            }
        }
    }
}
