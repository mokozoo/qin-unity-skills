using UnityEngine;
using UnityEngine.UIElements;

namespace Qin.MotionLab
{
    public sealed class MotionGallery : MonoBehaviour
    {
        static readonly string[] Tabs={"touch","rewards","meters"};
        static readonly string[] Slots={"first","second","third"};
        static readonly string[] Titles={"Touch feedback","Reward reveals","Live meters"};
        static readonly string[] Labels={"Pulse","Favorite","Unlock","Coin rush","Prism card","Rank up","Damage trail","Mana pool","Overcharge"};
        [Range(0,2)] public int page;
        public bool cycle=true;
        public bool scrub;
        public bool accents=true;
        public bool reducedMotion;
        [Range(0,4)] public float seconds;
        [Range(.1f,2)] public float speed=1;
        public int seed=12;
        [Range(0,1)] public float opacity=1;
        public bool testValue;
        [Range(0,1)] public float fill;
        public RenderTexture target;
        public int Clicks {get;private set;}
        public VisualElement Root {get;private set;}
        public MotionTile Tile(int i) => tiles[i];
        readonly MotionTile[] tiles=new MotionTile[3];
        readonly float[] start=new float[3];
        PanelSettings panel;
        GameObject view;
        float time, since;
        int active;

#if UNITY_EDITOR
        [UnityEditor.MenuItem("Tools/Qin/Create UI motion gallery")]
        static void Create()
        {
            GameObject host=new GameObject("UI Motion",typeof(MotionGallery));
            UnityEditor.Undo.RegisterCreatedObjectUndo(host,"Create UI motion gallery");
            UnityEditor.Selection.activeGameObject=host;
        }
#endif

        void OnEnable()
        {
            active=-1;
            time=0;
            panel=ScriptableObject.CreateInstance<PanelSettings>();
            panel.themeStyleSheet=Resources.Load<ThemeStyleSheet>("MotionLab/MotionLab");
            panel.targetTexture=target;
            panel.scaleMode=PanelScaleMode.ConstantPixelSize;
            view=new GameObject("Motion UI");
            view.SetActive(false);
            view.transform.SetParent(transform,false);
            UIDocument ui=view.AddComponent<UIDocument>();
            ui.panelSettings=panel;
            ui.visualTreeAsset=Resources.Load<VisualTreeAsset>("MotionLab/Gallery");
            view.SetActive(true);
            Root=ui.rootVisualElement.Q("screen");
            for(int j=0;j<3;j++)
            {
                int i=j;
                Button control=Root.Q<Button>(Slots[i]);
                tiles[i]=new MotionTile(control,(Motif)i);
                control.RegisterCallback<PointerDownEvent>(evt=>{
                    Vector2 local=evt.localPosition;
                    Vector2 size=control.layout.size;
                    Vector2 offset=(local-size*.5f)/(.84f*size.x);
                    tiles[i].Origin=Vector2.ClampMagnitude(new Vector2(offset.x,-offset.y),.39f);
                },TrickleDown.TrickleDown);
                control.clicked+=()=>{
                    Clicks++;
                    start[i]=time;
                    since=time;
                    cycle=false;
                    if (scrub) seconds=0;
                };
                Root.Q<Button>(Tabs[i]).clicked+=()=>{
                    Clicks++;
                    cycle=false;
                    page=i;
                    active=-1;
                    if (scrub) seconds=0;
                };
            }
        }

        void Select()
        {
            active=page;
            since=time;
            Root.Q<Label>("kicker").text="UI MOTION    /    0"+(page+1);
            Root.Q<Label>("title").text=Titles[page];
            for(int i=0;i<3;i++)
            {
                start[i]=time;
                int index=3*page+i;
                tiles[i].Reset((Motif)index);
                Root.Q<Button>(Tabs[i]).EnableInClassList("selected",i==page);
                Root.Q<Button>(Slots[i]).parent.Q<Label>().text=Labels[index];
            }
        }

        static float Ease(float t,float a,float b) => Mathf.SmoothStep(0,1,(t-a)/(b-a));

        void Update()
        {
            float width=target?target.width:Screen.width;
            float height=target?target.height:Screen.height;
            bool tall=width<height;
            float scale=tall?Mathf.Min(width/720,height/1280):Mathf.Min(width/1280,height/720);
            if (!Mathf.Approximately(panel.scale,scale)) panel.scale=Mathf.Max(.05f,scale);
            if (panel.targetTexture!=target) panel.targetTexture=target;
            Root.EnableInClassList("tall",tall);
            if (!scrub) time+=Time.unscaledDeltaTime*speed;
            if (!scrub && cycle && !reducedMotion && time-since>=4) page=(page+1)%3;
            if (page!=active) Select();
            for(int i=0;i<3;i++)
            {
                float t=scrub?seconds:Mathf.Repeat(time-start[i],4);
                float value=0,lag=0;
                MotionTile tile=tiles[i];
                tile.Accents=accents;
                tile.Seed=seed+i;
                tile.ReducedMotion=reducedMotion;
                switch(tile.Style)
                {
                    case Motif.Unlock: value=Ease(t,.21f,1.45f)*(1-Ease(t,3.02f,3.72f));break;
                    case Motif.Life:
                        value=.92f-.59f*Ease(t,.38f,.67f)+.59f*Ease(t,2.35f,3.78f);
                        lag=Mathf.Max(value,.92f-.59f*Ease(t,.9f,1.96f));
                        break;
                    case Motif.Mana: value=.24f+.56f*Ease(t,.24f,2.15f)*(1-Ease(t,2.9f,3.93f));break;
                    case Motif.Combo: value=Ease(t,.18f,2.18f)*(1-Ease(t,2.84f,3.8f));break;
                }
                if (testValue) value=lag=fill;
                tile.Draw(t,value,lag,opacity);
            }
        }

        void OnDisable()
        {
            foreach (MotionTile tile in tiles) tile?.Dispose();
            if (view) Destroy(view);
            if (panel) Destroy(panel);
        }
    }
}
