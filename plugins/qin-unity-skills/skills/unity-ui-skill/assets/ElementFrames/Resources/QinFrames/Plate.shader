Shader "Hidden/QinFrames/Plate"
{
    SubShader
    {
        Pass
        {
            Cull Off ZTest Always ZWrite Off
            CGPROGRAM
            #pragma target 3.5
            #pragma vertex vert_img
            #pragma fragment plate
            #include "Field.cginc"
            int _Mode;
            float segment(float2 p,float2 a,float2 b)
            {
                float2 v = b-a;
                return length((p-a)-v*saturate(dot(p-a,v)/dot(v,v)));
            }
            float halfSpace(float2 p, float2 a, float2 b)
            {
                float2 e=b-a;
                return dot(p-a,float2(e.y,-e.x))/length(e);
            }
            float signedTri(float2 p, float2 a, float2 b, float2 c)
            {
                return max(halfSpace(p,a,b),max(halfSpace(p,b,c),halfSpace(p,c,a)));
            }
            float drop(float2 p, float bend)
            {
                p.x += bend*sin(4*p.y);
                return max(length(p*float2(1,.63))-.58,abs(p.x)+.49*p.y-.455);
            }
            float symbol(float2 p)
            {
                if (_Mode==0)
                {
                    float d=drop(p,.14);
                    d=min(d,drop((p-float2(.32,-.24))*float2(1.54,1.46),-.22)/1.5);
                    d=min(d,drop((p-float2(-.35,-.19))*float2(1.8,1.32),.24)/1.5);
                    return max(d,-drop((p-float2(0,-.58))*float2(2.3,1.58),-.105)/2.2);
                }
                if (_Mode==1)
                {
                    float a=frac(atan2(p.x,p.y)*.95492966+.5)-.5;
                    float2 q=length(p)*float2(abs(sin(a*1.047198)),cos(a*1.047198));
                    float branch=segment(q,float2(0,.49),float2(.228,.707));
                    float tip=segment(q,float2(0,.31),float2(.16,.27));
                    return min(min(branch,tip),segment(q,0,float2(0,.89)))-.043;
                }
                if (_Mode==2)
                {
                    return min(signedTri(p,float2(-.66,-.094),float2(.11,-.081),float2(.49,1.01)),
                               signedTri(p,float2(-.49,-1.01),float2(.64,.125),float2(-.079,.14)));
                }
                if (_Mode==3)
                {
                    float d = abs(p.x)*1.29+abs(p.y)-.92;
                    float a = abs(p.x)*1.29+abs(p.y)-.45;
                    return min(abs(d)-.055, a);
                }
                if (_Mode==4)
                {
                    p.y=abs(p.y);
                    return min(segment(p,float2(-.55,.78),float2(.55,.78))-.063,
                        min(segment(abs(p),0,float2(.45,.585))-.048,
                        signedTri(p,float2(0,.205),float2(.315,.56),float2(-.315,.56))));
                }
                float d=abs(signedTri(p,float2(-.865,-.69),float2(.865,-.69),float2(0,.87)))-.059;
                return min(d,min(segment(p,float2(0,-.105),float2(0,.34))-.064,length(p+float2(0,.369))-.074));
            }

            float4 plate(v2f_img i):SV_Target
            {
                float2 p = i.uv-.5;
                float2 q = (p-float2(0,.066))*_Shape.xy;
                float a=atan2(q.y,q.x);
                float r=length(q);
                float3 tint = _Mode==0 ? float3(1,.33,.035) : (_Mode==1 ? float3(.14,.77,1) :
                    (_Mode==2 ? float3(.55,.34,1) : (_Mode==3 ? float3(1,.67,.093) :
                    (_Mode==4 ? float3(.04,.84,.59) : float3(1,.097,.19)))));
                float3 base = float3(.044,.059,.105);
                float grain = turbulence(q*5+2.5*turbulence(q*4));
                float3 c = base*(.75+.44*grain) + tint*(.035+.12*grain*grain+.25*gauss(6*r));
                float outline = edge(p*_Shape.xy);
                c += tint*(.32*stroke(outline+.041,.0023)+.12*stroke(outline+.053,.002));
                float2 diamond = (.5-abs(p))*_Shape.xy;
                c += tint*.66*stroke(abs(diamond.x-.061)+abs(diamond.y-.061)-.026,.0027);
                float ornament = .19+.032*abs(sin(a*4));
                float accent=stroke(r-ornament,.002)*.29+stroke(r-.183,.002)*.23;
                accent+=stroke(r-.162,.008)*pow(abs(cos(32*a)),13)*.32;
                c += tint*accent;
                float glyph=symbol(q*7.65);
                float3 gold=lerp(tint,1,.17+.48*saturate(q.y*6+.4));
                c+=tint*.53*exp(-abs(glyph)*8);
                c=lerp(c,gold,1-smoothstep(-.021,.021,glyph));
                c+=.37*stroke(glyph,.024);
                return float4(c,1);
            }
            ENDCG
        }
    }
}
