using UnityEngine;
using static UnityEngine.Mathf;

namespace Qin.Spells
{
    public sealed partial class SpellCast
    {
        const int N = 97;
        readonly float[] height = new float[N * N];
        readonly float[] velocity = new float[N * N];
        static readonly Color Jade = new Color(.018f, .94f, .64f);
        static readonly Color Aqua = new Color(.018f, .55f, 1);
        static readonly Color Gold = new Color(1, .66f, .18f);

        static readonly byte[] Rim = MakeRim();

        static byte[] MakeRim()
        {
            byte[] result = new byte[N * N];
            for (int j = 1; j < N - 1; ++j)
            for (int i = 1; i < N - 1; ++i)
            {
                int rim = Min(Min(i, j), Min(N-1-i, N-1-j));
                result[i + j*N] = (byte)rim;
            }
            return result;
        }

        void WaveStep()
        {
            if (Tick < 56 || disableImpulse) return;
            bool impulse = cancel < 0 && (Tick == 56 || Tick == 71 || Tick == 86);
            // Damped two-dimensional wave equation on a 5.6 m patch. c*dt/dx = .625.
            for (int j = 1; j < N - 1; ++j)
            for (int i = 1; i < N - 1; ++i)
            {
                int n = i + N * j;
                float lap = height[n-1] + height[n+1] + height[n-N] + height[n+N] - 4 * height[n];
                int rim = Rim[n];
                float v = (velocity[n] + .390625f * lap) * (rim < 7 ? .76f + .033f * rim : .987f);
                if (impulse)
                {
                    float x = i - N/2, y = j - N/2;
                    v += (Tick == 56 ? 1 : .65f) * Exp(-(x*x+y*y) / 9);
                }
                velocity[n] = v;
            }
            for (int n = 0; n < height.Length; n++) height[n] += velocity[n];
        }

        void Water()
        {
            if (!body.BeginWater(N))
            {
                for (int j = 0; j < N; ++j)
                for (int i = 0; i < N; ++i)
                {
                    float x = (i - N/2) * (5.6f / (N-1));
                    float y = (j - N/2) * (5.6f / (N-1));
                    body.Vertex(new Vector3(x, y, .2f), Jade, x, y, 3);
                    if (i > 0 && j > 0) body.Stitch(N);
                }
            }
            if (Tick < 56) return;
            for (int j = 1; j < N; ++j)
            for (int i = 1; i < N; ++i)
            {
                int n = i + N * j;
                float slope = height[n] - .64f * height[n-1] - .36f * height[n-N];
                body.WaterResponse(n, 6 * Abs(slope) + 2 * Abs(velocity[n]));
            }
        }

        Vector3 CurrentPoint(float a, float time)
        {
            float r = Lerp(Radius, .27f, Ease(time, 0, GatherSeconds));
            return Radial(a + 4.6f*time + .36f*Sin(3*time) - 1, r);
        }

        readonly Vector3[] path = new Vector3[101], directions = new Vector3[101];
        readonly float[] strandOffsets = new float[4 * 101];

        void Currents()
        {
            float fade = 1 - Ease(t, 1.25f, 1.86f);
            if (fade <= 0) return;
            for (int j = 0; j < 3; j++)
            {
                float a = Tau*j/3;
                for (int k = 0; k < 4; k++)
                for (int i = 0; i <= 100; i++)
                {
                    float u = i/100f;
                    float s = t - .64f*u;
                    if (k == 0)
                    {
                        path[i] = CurrentPoint(a, s);
                        directions[i] = path[i].normalized;
                    }
                    Vector3 p = path[i];
                    Vector3 side = directions[i];
                    float w = k == 0 ? .23f : .036f;
                    float tail = (1-u)*(1-u);
                    int offset = 101*k+i;
                    if (j == 0) strandOffsets[offset] = .043f*k*Sin(10*s+2*k)*Sin(PI*u);
                    p += side * strandOffsets[offset];
                    lightMesh.Pair(p, side*w*(1-.94f*u), Ink(k==3 ? Gold : k==0 ? Aqua : Jade, fade*tail), u, i>0, j);
                }
                Vector3 head = CurrentPoint(a, t);
                float energy = 1 - Ease(t, 1.28f, 1.72f);
                lightMesh.Spot(head,.52f,Ink(Jade,energy));
                lightMesh.Spot(head,.30f,Ink(Gold,energy),2,1.4f,t*2);
                for (int k = 0; k < 42; ++k)
                {
                    float u = Random01(53*j+k);
                    Vector3 p = CurrentPoint(a,t-u*.69f) + Radial(k*7.1f+t, .22f*u*Sin(k));
                    lightMesh.Spot(p,.09f,Ink(Jade,fade*(1-u)),2);
                }
            }
        }

        void Lotus()
        {
            for (int j = 0; j < 12; ++j)
            {
                bool outer = j%2==1;
                float f = Ease(t, outer ? .98f : .92f,outer ? 1.76f : 1.6f)*(1-.85f*Ease(t,2.7f,3.4f));
                if (f <= 0) continue;
                float radius = (outer ? 1.8f : 1.3f)*f*(1+.045f*Sin(t*6+j));
                float a = Tau*j/12 + .18f*Sin(2*t) + .34f*(1-f);
                Color c = outer ? Jade : Aqua;
                for (int i = 0; i <= 42; i++)
                {
                    float u=i/42f;
                    Vector3 side=Radial(a+PI/2,1);
                    Vector3 p=Radial(a,radius*u)+side*(.12f*Sin(PI*u)*Cos(t*4+u*3+j));
                    float wide=.216f*radius*Sin(PI*u)*(.82f+.31f*u);
                    lightMesh.Pair(p, side*wide, Ink(c,.8f*f),u,i>0,4,j);
                }
                lightMesh.Spot(Radial(a,radius),.22f,Ink(outer ? Gold : Jade,f*.9f),2,1,a+t);
            }
            float e=Ease(t,1.08f,1.46f)*(1-Ease(t,2.48f,3.12f));
            if (e <= 0) return;
            float scale=.33f*e*(1+.08f*Sin(7*t));
            lightMesh.Spot(Vector3.zero,.97f,Ink(Jade,e*.58f));
            Arc(t, Tau, scale*1.35f, .034f, Ink(Gold,e));
            for (int j=0; j<2; j++)
            {
                Vector3 v=Radial(j*PI/2,scale);
                Vector3 n=Radial(j*PI/2+PI/2, .07f*e);
                lightMesh.Pair(-v,n,Ink(Gold,e),0,false,5);
                lightMesh.Pair(v,n,Ink(Gold,e),1,true,5);
            }
        }

        void Seal(float r, float phase, float weight, Color c)
        {
            for (int j=0; j<12; ++j)
            {
                float a = phase + j*Tau/12;
                Arc(a+.05f,.42f,r,.019f,Ink(c,weight*.85f));
                Arc(a+.09f,.34f,r-.062f,.032f,Ink(c,weight*.5f));
                lightMesh.Spot(Radial(a,r),.16f,Ink(Gold,weight),2,1.4f,a);
                for (int k=1;k<=6;k++)
                    lightMesh.Spot(Radial(a+k*Tau/84,r+.066f),.04f,Ink(c,.56f*weight));
            }
        }

        void Tide()
        {
            if (Has(Parts.Field)) Water();
            if (Has(Parts.Form))
            {
                Currents();
                Lotus();
            }
            if (!Has(Parts.Accents)) return;
            float f=Ease(t,.73f,1.52f)*(1-Ease(t,2.66f,3.24f));
            if (f <= 0) return;
            Seal(.32f+1.75f*f,.33f*Sin(t*1.42f),f,Jade);
            for (int j=0;j<130;j++)
            {
                float u=(t*.62f+Random01(j))%1;
                float r=.24f+2.41f*(1-(1-u)*(1-u));
                Vector3 p=Radial(j*7.4f+.38f*Sin(t*1.47f+j),r);
                lightMesh.Spot(p, .045f+.16f*Random01(j+88), Ink(j%4==0?Gold:Jade, Sin(PI*u)*f),2,1.2f,t+j);
            }
        }
    }
}
