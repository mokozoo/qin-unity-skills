Shader "Hidden/QinSpaces/Ribbon"
{
    Properties { [Enum(UnityEngine.Rendering.CompareFunction)] _Compare ("Depth", Float) = 4 }
    SubShader
    {
        Tags { "Queue"="Transparent" }
        Pass
        {
            Cull Off ZWrite Off ZTest [_Compare] Blend One One
            CGPROGRAM
            #pragma vertex vert
            #pragma fragment frag
            #include "UnityCG.cginc"
            float _Angle;
            struct V { float4 pos : SV_POSITION; float2 uv : TEXCOORD0; };
            V vert(appdata_base i)
            {
                V o;
                o.pos = UnityObjectToClipPos(i.vertex);
                o.uv = i.texcoord.xy;
                return o;
            }
            float4 frag(V i) : SV_Target
            {
                float a = i.uv.x;
                float t = _Angle-a;
                float d = i.uv.y;
                float trail = exp(-4*frac(t/6.283185))*smoothstep(0,.17,frac(t/6.283185)*12);
                float head = exp(-220*(1-cos(t)));
                float pulse = .72+.21*sin(7*a-2*_Angle)+.06*cos(19*a+3*_Angle);
                float w = .053+.075*trail+.22*head;
                float core = exp(-d*d/(w*w));
                float haze = exp(-d*d*5);
                float3 c = float3(1,.47,.12)*(core+.34*haze)*(.7+trail+.34*pulse);
                c += head*float3(1,.76,.54)*(exp(-d*d*12)+.54*haze);
                return float4(c,1);
            }
            ENDCG
        }
    }
}
