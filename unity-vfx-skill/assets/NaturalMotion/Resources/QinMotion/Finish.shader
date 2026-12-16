Shader "Hidden/QinMotion/Finish"
{
    Properties { _MainTex ("Frame", 2D) = "black" {} }
    SubShader
    {
        Cull Off ZWrite Off ZTest Always
        CGINCLUDE
        #include "UnityCG.cginc"
        sampler2D _MainTex, _Glow;
        float4 _MainTex_TexelSize;
        float _Light, _Exposure;

        float4 highlight(v2f_img i) : SV_Target
        {
            float2 d = _MainTex_TexelSize.xy;
            float3 c = tex2D(_MainTex, i.uv + d).rgb + tex2D(_MainTex, i.uv - d).rgb;
            d.x = -d.x;
            c += tex2D(_MainTex, i.uv + d).rgb + tex2D(_MainTex, i.uv - d).rgb;
            return float4(max(0, .25 * c - .37), 1);
        }

        float4 blur(float2 uv, float2 axis)
        {
            float3 sum = 0;
            [unroll] for (int j = -6; j <= 6; j++)
                sum += tex2D(_MainTex, uv + axis * j * 1.8).rgb * exp(-.069 * j * j);
            return float4(sum * .15, 1);
        }

        float4 horizontal(v2f_img i) : SV_Target { return blur(i.uv, float2(_MainTex_TexelSize.x, 0)); }
        float4 vertical(v2f_img i) : SV_Target { return blur(i.uv, float2(0, _MainTex_TexelSize.y)); }
        float4 finish(v2f_img i) : SV_Target
        {
            float3 light = tex2D(_MainTex, i.uv).rgb + .47 * _Light * tex2D(_Glow, i.uv).rgb;
            float2 p = i.uv - .5;
            light *= 1.18 - .78 * dot(p, p);
            float3 color = 1 - exp(-max(light, 0));
            #ifdef UNITY_COLORSPACE_GAMMA
            color = pow(max(0, color), .48);
            #endif
            return float4(color * _Exposure, 1);
        }
        ENDCG
        Pass
        {
            CGPROGRAM
            #pragma vertex vert_img
            #pragma fragment highlight
            ENDCG
        }
        Pass
        {
            CGPROGRAM
            #pragma vertex vert_img
            #pragma fragment horizontal
            ENDCG
        }
        Pass
        {
            CGPROGRAM
            #pragma vertex vert_img
            #pragma fragment vertical
            ENDCG
        }
        Pass
        {
            CGPROGRAM
            #pragma vertex vert_img
            #pragma fragment finish
            ENDCG
        }
    }
}
