#if UNITY_EDITOR
using UnityEngine;
using UnityEngine.UIElements;

namespace Qin.ElementFrames
{
    // Optional Editor fixture. Real controls supply the icon and the selection clock.
    public sealed class IconHaloPreview : MonoBehaviour
    {
        public HaloMotion motion = HaloMotion.Both;
        public FrameLayers layers = FrameLayers.All;
        public bool scrub;
        [Range(0, 12)] public float seconds;
        [Range(0, 1)] public float visibility = 1;
        public RenderTexture target;
        public Button Notes { get; private set; }
        public Button Runes { get; private set; }
        private PanelSettings _panel;
        private UIDocument _document;
        private ElementFrame _notes;
        private ElementFrame _runes;
        private float _clock;

        [UnityEditor.MenuItem("Tools/Qin/Preview icon halos")]
        private static void CreatePreview()
        {
            GameObject preview = new GameObject("Icon halos", typeof(IconHaloPreview));
            UnityEditor.Undo.RegisterCreatedObjectUndo(preview, "Create icon halo preview");
        }

        private void OnEnable()
        {
            _clock = 0;
            _panel = ScriptableObject.CreateInstance<PanelSettings>();
            _panel.themeStyleSheet = Resources.Load<ThemeStyleSheet>("QinFrames/Frames");
            _panel.targetTexture = target;
            _panel.scaleMode = PanelScaleMode.ConstantPixelSize;
            GameObject view = new GameObject("Halo controls");
            view.transform.SetParent(transform, false);
            view.SetActive(false);
            _document = view.AddComponent<UIDocument>();
            _document.panelSettings = _panel;
            view.SetActive(true);
            VisualElement root = _document.rootVisualElement;
            root.style.flexGrow = 1;
            root.style.alignItems = Align.Center;
            root.style.justifyContent = Justify.SpaceAround;
            root.style.backgroundColor = (Color)new Color32(8, 15, 30, 255);
            Notes = AddIcon(root, "notes", new Color32(30, 203, 198, 255));
            Runes = AddIcon(root, "runes", new Color32(152, 114, 245, 255));
            _notes = new ElementFrame(Notes, FrameStyle.Halo);
            _runes = new ElementFrame(Runes, FrameStyle.Halo) { Glyph = HaloGlyph.Rune };
        }

        private Button AddIcon(VisualElement root, string id, Color tint)
        {
            Button button = new Button(TogglePause) { name = id };
            IStyle style = button.style;
            style.width = style.height = 180;
            style.backgroundImage = StyleKeyword.None;
            style.backgroundColor = Color.clear;
            style.borderLeftWidth = style.borderRightWidth = style.borderTopWidth = style.borderBottomWidth = 0;
            style.marginLeft = style.marginRight = style.marginTop = style.marginBottom = 0;
            style.overflow = Overflow.Visible;
            button.generateVisualContent += context => DrawGem(context.painter2D, tint);
            root.Add(button);
            return button;
        }

        private void TogglePause()
        {
            seconds = _clock % 6f;
            scrub = !scrub;
        }

        private static void DrawGem(Painter2D pen, Color tint)
        {
            Vector2 center = new Vector2(90, 90);
            pen.fillColor = new Color32(18, 34, 57, 255);
            pen.strokeColor = new Color32(191, 156, 89, 255);
            pen.lineWidth = 1.6f;
            pen.BeginPath();
            pen.Arc(center, 85, 0, 360);
            pen.Fill();
            pen.Stroke();
            pen.strokeColor = new Color32(57, 76, 98, 255);
            pen.BeginPath();
            pen.Arc(center, 79, 0, 360);
            pen.Stroke();
            Vector2 top = new Vector2(90, 31);
            Vector2 foot = new Vector2(90, 149);
            Vector2 left = new Vector2(48, 84);
            Vector2 right = new Vector2(132, 84);
            Vector2 edge = new Vector2(77, 84);
            Vector2 ridge = new Vector2(106, 84);
            Facet(pen, top, left, edge, Color.Lerp(tint, Color.white, .68f));
            Facet(pen, top, edge, ridge, tint);
            Facet(pen, top, ridge, right, Color.Lerp(tint, Color.white, .32f));
            Facet(pen, foot, left, edge, Color.Lerp(tint, Color.black, .39f));
            Facet(pen, foot, edge, ridge, Color.Lerp(tint, Color.white, .14f));
            Facet(pen, foot, ridge, right, Color.Lerp(tint, Color.black, .16f));
        }

        private static void Facet(Painter2D pen, Vector2 a, Vector2 b, Vector2 c, Color color)
        {
            pen.fillColor = color;
            pen.BeginPath();
            pen.MoveTo(a);
            pen.LineTo(b);
            pen.LineTo(c);
            pen.ClosePath();
            pen.Fill();
        }

        private void Update()
        {
            int width = target ? target.width : Screen.width;
            int height = target ? target.height : Screen.height;
            bool tall = height > width;
            if (_panel.targetTexture != target) _panel.targetTexture = target;
            float scale = Mathf.Max(.01f, Mathf.Min(width / (tall ? 320f : 640f), height / (tall ? 640f : 320f)));
            if (!Mathf.Approximately(scale, _panel.scale)) _panel.scale = scale;
            _document.rootVisualElement.style.flexDirection = tall ? FlexDirection.Column : FlexDirection.Row;
            if (!scrub) _clock += Time.unscaledDeltaTime;
            else _clock = seconds;
            _notes.Motion = _runes.Motion = motion;
            _notes.Layers = _runes.Layers = layers;
            _notes.Draw(_clock, visibility);
            _runes.Draw(_clock, visibility);
        }

        private void OnDisable()
        {
            _notes.Dispose();
            _runes.Dispose();
            Destroy(_document.gameObject);
            Destroy(_panel);
        }
    }
}
#endif
