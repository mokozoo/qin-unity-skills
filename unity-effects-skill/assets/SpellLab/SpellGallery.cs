using UnityEngine;
using UnityEngine.UIElements;

namespace Qin.Spells
{
    [RequireComponent(typeof(SpellCast))]
    [RequireComponent(typeof(SpellStage))]
    public sealed class SpellGallery : MonoBehaviour
    {
        static readonly string[] Names={"Tidal Bloom", "Frost Ward", "Storm Gate"};
        static readonly Color[] Tints={new Color(.36f,1,.79f), new Color(.51f,.8f,1), new Color(1,.73f,.29f)};
        [Min(0)] public int seed=1729;
        public bool cycle=true;
        public RenderTexture target;
        public VisualElement Root {get; private set; }
        public int Clicks {get; private set;}
        PanelSettings panel;
        GameObject hud;
        SpellCast cast;
        Label message;
        int next;
        float delay;

#if UNITY_EDITOR
        [UnityEditor.MenuItem("Tools/Qin/Create spell lab")]
        static void Setup()
        {
            GameObject root = new GameObject("Spell Lab");
            GameObject view = new GameObject("Preview camera",typeof(Camera));
            view.transform.SetParent(root.transform,false);
            view.transform.localPosition=Vector3.back*10;
            var camera=view.GetComponent<Camera>();
            camera.orthographic=true;
            camera.orthographicSize=3.35f;
            camera.clearFlags=CameraClearFlags.SolidColor;
            camera.backgroundColor=new Color(.02f,.034f,.08f);
            camera.depth=50;
            camera.allowHDR=false;
            root.AddComponent<SpellGallery>();
            UnityEditor.Undo.RegisterCreatedObjectUndo(root,"Create spell lab");
            UnityEditor.Selection.activeGameObject=root;
        }
#endif

        void OnEnable()
        {
            cast=GetComponent<SpellCast>();
            panel=ScriptableObject.CreateInstance<PanelSettings>();
            panel.themeStyleSheet=Resources.Load<ThemeStyleSheet>("QinSpells/SpellLab");
            panel.targetTexture=target;
            panel.scaleMode=PanelScaleMode.ScaleWithScreenSize;
            panel.referenceResolution=new Vector2Int(960,540);
            panel.match=0;
            hud=new GameObject("Cast controls");
            hud.SetActive(false);
            hud.transform.SetParent(transform,false);
            UIDocument ui=hud.AddComponent<UIDocument>();
            ui.panelSettings=panel;
            hud.SetActive(true);
            Root=ui.rootVisualElement;
            Root.style.flexGrow=1;
            Root.style.alignItems=Align.Center;
            message=new Label("SELECT A CAST");
            message.style.color=new Color(.72f,.84f,1);
            message.style.marginTop=12;
            message.style.fontSize=15;
            message.style.letterSpacing=2;
            Root.Add(message);
            VisualElement row = new VisualElement();
            row.style.position=Position.Absolute;
            row.style.bottom=12;
            row.style.flexDirection=FlexDirection.Row;
            Root.Add(row);
            for (int i=0;i<5;i++)
            {
                int slot=i;
                Button b = new Button(()=>Select(slot)) { name="slot"+slot, text=i<3?Names[i]:i==3?"Cancel":"Play all" };
                b.style.height=36;
                b.style.width=i<3?138:102;
                b.style.marginLeft=5;
                b.style.marginRight=5;
                b.style.fontSize=14;
                b.style.color=i<3?Tints[i]:Color.white;
                b.style.backgroundImage=StyleKeyword.None;
                b.style.backgroundColor=new Color(.047f,.077f,.138f);
                row.Add(b);
            }
            cast.Activated+=Notify;
            // The scene can enable this component before SpellCast.Awake. Let Update start the first cast.
            next=0;
            delay=0;
        }

        void Notify(Ability a) => message.text=Names[(int)a].ToUpperInvariant()+"   /   ACTIVE";

        void Trigger(int i)
        {
            next=(i+1)%3;
            delay=.32f;
            message.text=Names[i].ToUpperInvariant()+"   /   GATHERING";
            message.style.color=Tints[i];
            cast.Cast((Ability)i,(uint)seed);
        }

        void Select(int i)
        {
            Clicks++;
            cycle=i==4;
            if (i==3)
            {
                cast.Cancel();
                message.text="CANCELLED";
            }
            else Trigger(cycle?0:i);
        }

        void Update()
        {
            if (!cast.Playing && cycle && (delay-=Time.deltaTime)<=0) Trigger(next);
            if (!cast.Playing && !cycle) message.text="READY";
        }

        void OnDisable()
        {
            if (cast) cast.Activated-=Notify;
            if (hud) Destroy(hud);
            if (panel) Destroy(panel);
        }
    }
}
