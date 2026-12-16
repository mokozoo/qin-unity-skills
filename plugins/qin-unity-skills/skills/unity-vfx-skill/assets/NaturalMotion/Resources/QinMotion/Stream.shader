Shader "Hidden/QinMotion/Stream"
{
    SubShader
    {
        Cull Off ZWrite Off ZTest Always
        CGINCLUDE
        #include "Space.cginc"
        float4 night(v2f_img i) : SV_Target
        {
            float2 p = (2 * i.uv - 1) * float2(_Aspect, 1);
            float2 q = p * float2(1.3,2.8);
            q.y += .45 * sin(p.x * 2.4 - 1.6 * _Clock);
            float smoke = mist(q + mist(.6*q - .12*_Clock + .037*sin(2*_Clock)));
            float3 c = float3(.003,.005,.021) + float3(.018,.025,.104) * pow(smoke, 3);
            float2 g = mul(float2x2(12,5,-5,12),p);
            float h = hashCell(floor(g));
            float2 offset = .48 * (float2(hashCell(floor(g)+5),hashCell(floor(g)-9))-.5) + .07 * sin(float2(1.2,.82)*_Clock + h*58);
            float star = exp(-340 * dot(frac(g)-.5-offset,frac(g)-.5-offset));
            c += _Show.z * (float3(.05,.15,.28) * star * pow(h, 8)
               + float3(.017,.032,.044) * pow(smoke, 2) * exp(-q.y*q.y*.47));
            return float4(c,1);
        }
        float4 filament(StrandVertex i) : SV_Target
        {
            float w = i.uv.x * i.uv.x;
            float shine = .43 * exp(-3*w) + 1.31 * exp(-13*w);
            return float4(shine * i.color.rgb,1);
        }
        ENDCG
        Pass
        {
            CGPROGRAM
            #pragma vertex vert_img
            #pragma fragment night
            ENDCG
        }
        Pass
        {
            Blend One One
            CGPROGRAM
            #pragma vertex projectStrand
            #pragma fragment filament
            ENDCG
        }
    }
}
