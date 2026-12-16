Shader "Hidden/QinSpaces/Gem"
{
    SubShader
    {
        Pass
        {
            Cull Off ZWrite On ZTest LEqual
            CGPROGRAM
            #pragma vertex vert
            #pragma fragment frag
            #include "UnityCG.cginc"
            float _Volume, _Angle;
            struct V { float4 pos : SV_POSITION; float3 n : TEXCOORD0; float3 p : TEXCOORD1; };
            V vert(appdata_base i)
            {
                V o;
                o.pos = UnityObjectToClipPos(i.vertex);
                o.n = UnityObjectToWorldNormal(i.normal);
                o.p = i.vertex.xyz/.61;
                return o;
            }
            float4 frag(V i) : SV_Target
            {
                float3 light = normalize(float3(-.5,.65,-.5));
                float3 n = normalize(i.n);
                float diffuse = saturate(dot(n,light));
                float rim = pow(saturate(1-abs(n.z)), 2);
                float spec = pow(saturate(dot(n,normalize(light-float3(0,0,1)))),14);
                float3 deep = float3(.03,.105,.27);
                float3 blue = float3(.092,.68,.79);
                float3 c = deep + blue*(diffuse*.86 + rim*.64)+float3(.76,.98,1)*spec*.71;
                if (_Volume<.5)
                {
                    float d=length(i.p.xy);
                    float a=atan2(i.p.x,i.p.y);
                    float u=abs(frac(a*2.228169+.5)-.5);
                    float facet=step(.51+.4*u,d);
                    c = deep + blue*(.21+.27*i.p.y+.17*facet+.16*u);
                    c+=float3(.28,.77,.94)*(1-smoothstep(.008,.022,abs(d-.738-.084*cos(7*a))));
                    c+=blue*.58*(1-smoothstep(.013,.032,abs(abs(i.p.x)*1.41+abs(i.p.y)-.45)));
                    c+=blue*smoothstep(.921,.993,d);
                }
                return float4(c,1);
            }
            ENDCG
        }
    }
}
