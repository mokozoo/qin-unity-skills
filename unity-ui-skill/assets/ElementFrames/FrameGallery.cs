using UnityEngine;
using UnityEngine.UIElements;

namespace Qin.ElementFrames
{
    // Optional fixture. ElementFrame has no dependency on the gallery or its text.
    public sealed class FrameGallery : MonoBehaviour
    {
        static readonly string[] Titles = { "Fire", "Frost", "Lightning", "Gleam", "Cooldown", "Warning" };
        static readonly string[] Names = { "left", "middle", "right" };
        public bool feedback;
        public bool scrub;
        [Range(0, 4)] public float seconds;
        [Range(.1f, 2)] public float speed = 1;
        public int seed = 37;
        public bool driverEnabled = true;
        public FrameLayers layers = FrameLayers.All;
        public RenderTexture target;
        public int Activations { get; private set; }
        public VisualElement Root { get; private set; }
        public ElementFrame Frame(int index) => frames[index];
        public Button Control(int index) => buttons[index];

        readonly Button[] buttons = new Button[3];
        readonly ElementFrame[] frames = new ElementFrame[3];
        readonly RenderTexture[] plates = new RenderTexture[3];
        readonly Vector2[] sizes = new Vector2[3];
        readonly float[] starts = new float[3];
        PanelSettings panel;
        GameObject view;
        Material plate;
        bool showingFeedback;
        float clock;

#if UNITY_EDITOR
        [UnityEditor.MenuItem("Tools/Qin/Set up UI frame gallery")]
        static void CreateGallery()
        {
            GameObject demo = new GameObject("UI frame gallery", typeof(FrameGallery));
            UnityEditor.Undo.RegisterCreatedObjectUndo(demo, "Create frame gallery");
            UnityEditor.Selection.activeGameObject = demo;
        }
#endif

        void OnEnable()
        {
            panel = ScriptableObject.CreateInstance<PanelSettings>();
            panel.themeStyleSheet = Resources.Load<ThemeStyleSheet>("QinFrames/Frames");
            panel.targetTexture = target;
            panel.scaleMode = PanelScaleMode.ConstantPixelSize;
            view = new GameObject("Frame controls");
            view.SetActive(false);
            view.transform.SetParent(transform, false);
            UIDocument document = view.AddComponent<UIDocument>();
            document.panelSettings = panel;
            document.visualTreeAsset = Resources.Load<VisualTreeAsset>("QinFrames/Gallery");
            view.SetActive(true);
            Root = document.rootVisualElement.Q("gallery");
            Root.Q<Button>("elements").clicked += () => feedback = false;
            Root.Q<Button>("states").clicked += () => feedback = true;
            for (int i = 0; i < buttons.Length; i++)
            {
                int slot = i;
                buttons[i] = Root.Q<Button>(Names[i]);
                buttons[i].clicked += () =>
                {
                    Activations++;
                    starts[slot] = clock;
                    if (scrub) seconds = 0;
                };
            }
            plate = FrameSurface.MaterialFor("Plate");
            SetPage();
            Fit();
        }

        void Fit()
        {
            float width = target ? target.width : Screen.width;
            float height = target ? target.height : Screen.height;
            bool tall = width < height;
            float scale = tall ? Mathf.Min(width / 720, height / 1280) : Mathf.Min(width / 1280, height / 720);
            if (!Mathf.Approximately(panel.scale, scale)) panel.scale = Mathf.Max(.05f, scale);
            Root.EnableInClassList("tall", tall);
            if (panel.targetTexture != target) panel.targetTexture = target;
        }

        void SetPage()
        {
            showingFeedback = feedback;
            Root.Q<Label>("series").text = "F R A M E    S T U D I E S     /     " + (feedback ? "0 2" : "0 1");
            Root.Q<Label>("title").text = feedback ? "State feedback" : "Elemental borders";
            Root.Q<Button>("elements").EnableInClassList("selected", !feedback);
            Root.Q<Button>("states").EnableInClassList("selected", feedback);
            for (int i = 0; i < buttons.Length; i++)
            {
                int mode = i + (feedback ? 3 : 0);
                frames[i]?.Dispose();
                frames[i] = new ElementFrame(buttons[i], (FrameStyle)mode);
                buttons[i].Q<Label>().text = Titles[mode];
                sizes[i] = Vector2.zero;
                starts[i] = 0;
            }
            clock = 0;
        }

        void SetPlate(int index)
        {
            Vector2 size = buttons[index].layout.size;
            if (!(size.x > 0 && size.y > 0) || size == sizes[index]) return;
            sizes[index] = size;
            float shortSide = Mathf.Min(size.x, size.y);
            plate.SetVector("_Shape", new Vector4(size.x / shortSide, size.y / shortSide, 22 / shortSide, 0));
            plate.SetInt("_Mode", (int)frames[index].Style);
            FrameSurface.Release(plates[index]);
            plates[index] = FrameSurface.Target(Mathf.RoundToInt(1.5f*size.x), Mathf.RoundToInt(1.5f*size.y), RenderTextureFormat.ARGB32);
            RenderTexture previous = RenderTexture.active;
            Graphics.Blit(null, plates[index], plate);
            RenderTexture.active = previous;
            buttons[index].style.backgroundImage = Background.FromRenderTexture(plates[index]);
        }

        void Update()
        {
            Fit();
            if (showingFeedback != feedback) SetPage();
            clock = scrub ? seconds : clock + Time.unscaledDeltaTime * speed;
            for (int i = 0; i < frames.Length; i++)
            {
                SetPlate(i);
                float t = scrub ? clock : Mathf.Repeat(clock-starts[i], 4);
                float gate = Mathf.SmoothStep(0, 1, t/.32f) * Mathf.SmoothStep(0, 1, (4-t)/.48f);
                ElementFrame frame = frames[i];
                frame.Seed = seed;
                frame.Layers = layers;
                frame.DriverEnabled = driverEnabled;
                // The demo supplies a nonlinear recharge. A game passes its actual fraction.
                frame.Draw(t, gate, 1-Mathf.SmoothStep(0, 1, t*.25f));
            }
        }

        void OnDisable()
        {
            for (int i = 0; i < frames.Length; i++)
            {
                frames[i]?.Dispose();
                FrameSurface.Release(plates[i]);
            }
            FrameSurface.Release(plate);
            FrameSurface.Release(view);
            FrameSurface.Release(panel);
            Root = null;
        }
    }
}
