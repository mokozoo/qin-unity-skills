using System;
using UnityEngine;
using UnityEngine.UIElements;
using Object = UnityEngine.Object;

namespace Qin.MotionLab
{
    public enum Motif { Press, Heart, Unlock, Coins, Foil, Wings, Life, Mana, Combo }

    // Attach the decoration to a dedicated child host. The receiving control keeps input and state.
    public sealed class MotionTile : IDisposable
    {
        readonly Image image;
        readonly Material paint;
        readonly VisualElement host;
        readonly float[] water = new float[48];
        readonly float[] velocity = new float[48];
        int tick;
        bool disposed;
        RenderTexture texture;
        public bool ReducedMotion {get; set;}
        public bool Accents {get; set;} = true;
        public int Seed {get; set;} = 12;
        public Vector2 Origin {get; set;}
        public Motif Style {get; private set;}
        public RenderTexture Texture => texture;

        public MotionTile(VisualElement owner, Motif style)
        {
            Shader shader = Resources.Load<Shader>("MotionLab/Motion");
            if (!shader || !shader.isSupported) throw new InvalidOperationException("Missing MotionLab shader");
            paint = new Material(shader) { hideFlags=HideFlags.HideAndDontSave };
            host=owner;
            image=new Image { pickingMode=PickingMode.Ignore, scaleMode=ScaleMode.ScaleToFit };
            image.style.position=Position.Absolute;
            image.style.left=image.style.top=Length.Percent(-34);
            image.style.width=image.style.height=Length.Percent(168);
            host.Insert(0,image);
            host.RegisterCallback<DetachFromPanelEvent>(Detach);
            Reset(style);
        }

        public void Reset(Motif style)
        {
            Style=style;
            Origin=Vector2.zero;
            ClearWater();
        }

        void ClearWater()
        {
            tick=0;
            Array.Clear(water,0,water.Length);
            Array.Clear(velocity,0,velocity.Length);
        }

        void Advance(int target)
        {
            if (tick>target) ClearWater();
            while (tick<target)
            {
                ++tick;
                // Reflecting boundaries and equal/opposite impulses keep the average fill unchanged.
                if (tick==21 || tick==70 || tick==176)
                {
                    int side=tick==70?-1:1;
                    for(int i=0;i<7;i++)
                    {
                        float kick=side*(7-i)*.0028f;
                        velocity[i]+=kick;
                        velocity[47-i]-=kick;
                    }
                }
                for(int i=0;i<48;i++)
                {
                    float slope=water[Mathf.Max(0,i-1)]+water[Mathf.Min(47,i+1)]-2*water[i];
                    velocity[i]=(velocity[i]+.34f*slope)*.975f;
                }
                for(int i=0;i<48;i++) water[i]+=velocity[i];
            }
        }

        public void Draw(float seconds,float value=0,float trailing=0,float opacity=1)
        {
            if (disposed) throw new ObjectDisposedException(nameof(MotionTile));
            if (host.panel==null || host.layout.width<=0 || host.layout.height<=0 || opacity<=0)
            {
                image.style.display=DisplayStyle.None;
                return;
            }
            image.style.display=DisplayStyle.Flex;
            if (!texture || !texture.IsCreated())
            {
                DropTexture();
                texture=new RenderTexture(448,448,0,RenderTextureFormat.ARGB32,RenderTextureReadWrite.Linear);
                texture.hideFlags=HideFlags.HideAndDontSave;
                texture.wrapMode=TextureWrapMode.Clamp;
                texture.Create();
                image.image=texture;
            }
            float clock=ReducedMotion?2.45f:Mathf.Clamp(seconds,0,4);
            if (Style==Motif.Mana)
            {
                Advance(Accents && !ReducedMotion ? Mathf.RoundToInt(clock*60) : 0);
                paint.SetFloatArray("_Water",water);
            }
            paint.SetVector("_Touch",new Vector4(Origin.x,Origin.y,0,0));
            paint.SetFloat("_Activity",Accents && !ReducedMotion ? 1 : 0);
            paint.SetFloat("_Seconds",clock);
            paint.SetFloat("_Value",Mathf.Clamp01(value));
            paint.SetFloat("_Lag",Mathf.Clamp01(trailing));
            paint.SetFloat("_Seed",Seed);
            paint.SetFloat("_Amount",Mathf.Clamp01(opacity));
            RenderTexture old=RenderTexture.active;
            try { Graphics.Blit(null,texture,paint,(int)Style); }
            finally { RenderTexture.active=old; }
            image.MarkDirtyRepaint();
        }

        void DropTexture()
        {
            image.image=null;
            if (texture) Object.Destroy(texture);
            texture=null;
        }

        void Detach(DetachFromPanelEvent evt)
        {
            ClearWater();
            DropTexture();
        }

        public void Dispose()
        {
            if (disposed) return;
            disposed=true;
            host.UnregisterCallback<DetachFromPanelEvent>(Detach);
            DropTexture();
            image.RemoveFromHierarchy();
            Object.Destroy(paint);
        }
    }
}
