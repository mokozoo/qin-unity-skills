using UnityEngine;
using static UnityEngine.Mathf;

namespace Qin.Spells
{
    public sealed partial class SpellCast
    {
        static readonly Color Sun = new Color(1,.28f,.032f);
        static Vector3 Portal(float angle, float radius)
        {
            return new Vector3(.76f*Cos(angle),Sin(angle),.65f*Cos(angle))*radius;
        }

        float Band(float x, int key)
        {
            int k=FloorToInt(x);
            return Lerp(Random01(key+k),Random01(key+k+1),x-k)-.5f;
        }

        void Discharge(Vector3 start, Vector3 end, float weight, float progress, int key, bool fork)
        {
            Vector3 span=end-start;
            Vector3 n=Vector3.Cross(Vector3.forward,span).normalized;
            int steps=fork?24:76;
            Vector3 p=start;
            float width=fork?.069f:.165f;
            for (int i=0;i<=steps;i++)
            {
                float u=Min(i/(float)steps,progress);
                float waviness=Band(u*6,key)*.27f+Band(u*19,key+94)*.14f+Band(u*62,key+178)*.062f;
                float lateral=(waviness+.018f*Sin(19*t+21*u))*Sqrt(Max(0,Sin(PI*u)));
                p=start+span*u+n*(lateral*span.magnitude);
                float taper=fork ? 1-u : .8f+.2f*Sin(i+key);
                lightMesh.Pair(p,n*(width*taper), Ink(fork?Gold:new Color(1,.78f,.37f),weight),u,i>0);
                if(!fork && i%13==8 && i<65)
                {
                    float sign=Random01(key+i)>.5f?1:-1;
                    Vector3 to=p+span*(.06f+.21f*Random01(key+i+8))+n*(sign*(.39f+.52f*Random01(i+55*key)));
                    // Branches are emitted after the main strip, so their indices never join the trunk.
                    int slot=i/13;
                    branches[slot]=p;
                    ends[slot]=to;
                    birth[slot]=u;
                }
                if (u>=progress) break;
            }
            if (fork) return;
            lightMesh.Spot(p,.61f,Ink(Gold,weight));
            lightMesh.Spot(p,.28f,Ink(Color.white,weight),2,1,t);
            for(int j=0;j<5;j++)
            {
                float f=Ease(progress,birth[j],birth[j]+.26f);
                if(progress>(8+j*13)/76f && f>0)
                    Discharge(branches[j],ends[j],weight*.92f,f,key+352+j*241,true);
            }
        }

        readonly Vector3[] branches=new Vector3[5], ends=new Vector3[5];
        readonly float[] birth=new float[5];

        // Only the leading 23 rings have no seed or per-instance controls.
        // Capture their exact mesh output so cancellation and altered timing cannot change the math.
        static class Vortex
        {
            public static readonly SpellMesh.StripHistory History = new SpellMesh.StripHistory(23, 111);
        }

        void Rift(float r, float w)
        {
            // Nested spatial loops pull material into the moving vanishing point.
            for(int j=0;j<23;j++)
            {
                float u=(t*.76f+j/23f)%1;
                float size=r*(.093f+.91f*(1-u)*(1-u));
                float angle=1.8f*t+Sin(4*t)+u*7.8f;
                float energy=Sin(PI*u);
                Vector3 ctr=new Vector3(-r*.11f*u*u,0,r*u);
                for (int i=0;i<=110;i++)
                {
                    float q=i/110f;
                    float a=q*Tau+angle;
                    float d=size*(1+.054f*Sin(3*a+u*14)+.036f*Sin(7*a-t*5)+.034f*Sin(a*5+7*u));
                    Vector3 axis=Portal(a,1);
                    float glow=.54f+.46f*Cos(3*a+u*10);
                    Color tint=Color.Lerp(Iris,new Color(.17f,.04f,1),q);
                    lightMesh.Pair(ctr+axis*d,axis*(.035f+.115f*(1-u)),Ink(tint,energy*w*glow*.46f),q,i>0,0,j);
                }
            }
        }

        void Gate()
        {
            float w=Ease(t,.12f,1.06f)*(1-Ease(t,2.73f,3.42f));
            if (w<=0) return;
            float r=1.94f*w*(1+.036f*Sin(7*t));
            float phase=2.2f*t+.52f*Sin(3*t);
            if (Has(Parts.Field))
            {
                if (!Vortex.History.Restore(lightMesh, Tick, t))
                {
                    Rift(r,w);
                    Vortex.History.Save(lightMesh, Tick, t);
                }
                lightMesh.Spot(new Vector3(-r*.11f,0,r),r*.39f,Ink(Iris,w*.7f));
            }
            if (Has(Parts.Form))
            {
                for(int j=0;j<3;j++)
                {
                    float a=phase+j*Tau/3;
                    Vector3 head=Portal(a,r);
                    lightMesh.Spot(head,.69f,Ink(Sun,w));
                    lightMesh.Spot(head,.49f,Ink(Gold,w),2,1.45f,a);
                    for (int k=0;k<4;k++)
                    for (int i=0;i<=94;i++)
                    {
                        float u=i/94f;
                        float delta=.019f*Sin(u*26+t*7+k)*u+.025f*Sin(u*14-7*t)*u;
                        float d=r*(1+.043f*k+delta);
                        Vector3 axis=Portal(a-2.05f*u,1);
                        float thick=k==0?.225f:.043f;
                        lightMesh.Pair(axis*d,axis*(thick*(1-.8f*u)),Ink(k==1?Gold:Sun,w*(1-u*u)),u,i>0,0,k);
                    }
                }
                if (!disableImpulse)
                {
                    for(int j=0;j<13;j++)
                    {
                        float u=(t-.65f-.172f*j)/.25f;
                        if (u<=0 || u>=1) continue;
                        float a=phase+j*Tau/3;
                        float energy=Ease(u,0,.28f)*(1-Ease(u,.4f,1))*(.84f+.16f*Cos(15*u));
                        Discharge(Portal(a,r),Portal(a+Tau/3,r),w*energy,Ease(u,0,.38f),1000+j*1973,false);
                    }
                }
            }
            if(!Has(Parts.Accents)) return;
            for(int j=0;j<160;j++)
            {
                float u=(.75f*t+Random01(85+j))%1;
                float a=j*5.8f+phase-.7f*u;
                float d=r*(.82f+.42f*u+.34f*Random01(j)*u*u);
                Vector3 p=Portal(a,d);
                Vector3 v=Portal(a-.035f*u,d+.19f*u);
                Color ink=Ink(j%3==0?Gold:Sun,w*Sin(PI*u));
                Line(p,v,.022f,ink);
                lightMesh.Spot(p,.117f,ink,2,1,a);
            }
        }
    }
}
