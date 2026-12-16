using UnityEngine;
using static UnityEngine.Mathf;

namespace Qin.Spells
{
    public sealed partial class SpellCast
    {
        static readonly Color Ice = new Color(.23f,.81f,1);
        static readonly Color Iris = new Color(.46f,.22f,1);
        static readonly Quaternion Elevation = Quaternion.Euler(-18,0,0);

        void Line(Vector3 a, Vector3 b, float w, Color tint)
        {
            Vector3 n = Vector3.Cross(Vector3.forward, b-a).normalized*w;
            lightMesh.Pair(a,n,tint,0,false);
            lightMesh.Pair(b,n,tint,1,true);
        }

        void Crystal(int j, float a, float strength)
        {
            Vector3 outward = new Vector3(Cos(a),0,Sin(a));
            Vector3 bottom = outward * (1.81f+.07f*Sin(3*t+j)) + Vector3.down*1.36f;
            float h=(1.7f+.47f*Cos(j*2.45f)+.1f*Sin(4*t+j))*strength;
            Vector3 axis=Vector3.up*h+outward*(.26f*strength);
            Vector3 b=Elevation*bottom, tip=Elevation*(bottom+axis);
            Vector3 v=Elevation*axis.normalized;
            Vector3 first = Vector3.Cross(v,Vector3.forward).normalized;
            Vector3 second = Vector3.Cross(v, first);
            float spin=2.6f*j+.41f*Sin(t*3+j);
            for(int k=0;k<6;k++)
            {
                float u=spin+k*Tau/6;
                Vector3 lo=first*Cos(u)+second*Sin(u);
                Vector3 hi=first*Cos(u+Tau/6)+second*Sin(u+Tau/6);
                float width=(.25f+.06f*Sin(j*8.6f))*strength;
                float bevel=.68f+.09f*Sin(j+2*k);
                float nextBevel=.68f+.09f*Sin(j+2*((k+1)%6));
                Vector3 l=b+(tip-b)*bevel+lo*width;
                Vector3 r=b+(tip-b)*nextBevel+hi*width;
                float spec=.5f+.5f*Cos(2*u+2.1f*Sin(t*1.7f));
                Color tint=Color.Lerp(new Color(.025f,.066f,.36f),Ice,.09f+.82f*spec*spec);
                solid.Vertex(b+lo*width*.62f,Color.Lerp(new Color(.004f,.018f,.086f),tint,.36f),0,0,5,u);
                solid.Vertex(b+hi*width*.62f,Color.Lerp(new Color(.004f,.018f,.086f),tint,.36f),0,1,5,u);
                solid.Vertex(l,tint,1,0,5,u);
                solid.Vertex(r,tint,1,1,5,u);
                solid.Stitch();
                solid.Vertex(tip,Ice,0,0,5,u);
                solid.Vertex(tip,Ice,0,1,5,u);
                solid.Stitch();
                Line(l,tip,.016f,Ink(Ice,strength*.85f));
                Line(l,r,.012f,Ink(Ice,strength*.66f));
                Line(b+lo*width*.62f,l,.023f,Ink(Aqua,strength*.6f));
            }
            lightMesh.Spot(tip,.35f*strength,Ink(Ice,.7f),2,1.75f,spin);
            lightMesh.Spot(b,.57f*strength,Ink(Aqua,.46f));
        }

        void Bubble(float f, Vector3 center)
        {
            float radius=1.54f*f*(1+.025f*Sin(t*7));
            for(int j=0;j<=32;j++)
            {
                float y=j/32f, lat=(y-.5f)*PI;
                for(int i=0;i<=64;i++)
                {
                    float x=i/64f, az=x*Tau+.57f*Sin(t*2);
                    Vector3 axis=Elevation*new Vector3(Cos(lat)*Cos(az),Sin(lat),Cos(lat)*Sin(az));
                    body.Vertex(center+axis*radius,Ice,x,y,7,axis.z);
                    if (i>0 && j>0) body.Stitch(65);
                }
            }
            Arc(t,Tau,radius,.076f,Ink(Ice,f),1,center.y);
            lightMesh.Spot(center,radius*1.4f,Ink(Iris,.48f*f));
        }

        void Ward()
        {
            float f=Ease(t,.78f,1.45f)*(1-Ease(t,2.57f,3.2f));
            float turn=.43f*Sin(t*1.5f);
            Vector3 center=Vector3.up*(.21f+.052f*Sin(t*6));
            if (Has(Parts.Field) && f>0) Bubble(f,center);
            if (Has(Parts.Form) && !disableImpulse)
            {
                for (int j=0;j<12;j++)
                {
                    float g=Ease(t,.28f+.04f*j,1.03f+.04f*j)*(1-Ease(t,2.61f+j*.022f,3.38f));
                    if (g>.001f) Crystal(j, j*Tau/12+turn, g);
                }
            }
            if (!Has(Parts.Accents)) return;
            float baseSize=Ease(t,.08f,.86f)*(1-Ease(t,2.72f,3.44f));
            float r=2.19f*baseSize;
            Arc(t,Tau,r,.16f,Ink(Aqua,baseSize),.31f,-1.32f);
            Arc(-t,Tau,r+.09f,.033f,Ink(Iris,baseSize),.31f,-1.32f);
            for (int k=0;k<60;k++)
            {
                float u=(.44f*t+Random01(k))%1;
                float a=k*3.17f+t+.35f*Sin(t*4+k);
                Vector3 p=new Vector3(Cos(a)*r,-1.3f+2.9f*u*u+.4f*Sin(a),1.85f*Sin(a));
                lightMesh.Spot(p,.17f,Ink(k%2==0 ? Ice : Iris,baseSize*baseSize*Sin(PI*u)),2,1.48f,t);
            }
            center.z=-1.59f;
            for (int j=0;j<6;j++)
            {
                float a=j*Tau/6+.42f*Sin(3*t);
                Vector3 n=Radial(a,.8f*f);
                Line(center,center+n,.097f*f,Ink(Ice,f));
                for(int k=-1;k<=1;k+=2)
                {
                    Vector3 branch=center+n*.52f;
                    Line(branch,branch+Radial(a+.88f*k,.29f*f),.067f*f,Ink(Ice,f));
                }
                lightMesh.Spot(center+n,.24f,Ink(Ice,f),2,1,a);
            }
        }
    }
}
