Shader "Hidden/QinMotion/Feather"
{
    SubShader
    {
        Cull Off ZWrite Off ZTest Always
        CGINCLUDE
        #include "Space.cginc"

        float dust(float2 p, float size, float drift)
        {
            float2 q = p * size + float2(.34*sin(_Clock*1.3+drift), -.3*_Clock + .095*cos(_Clock*1.8+drift)) * drift;
            float2 id = floor(q);
            float s = hashCell(id);
            float2 d = frac(q) - .25 - .5*float2(s,hashCell(id+42));
            float radius = .01+.078*s*s;
            float r = length(d) / radius;
            return (1-smoothstep(1.8,2.7,r)) * pow(s,5) * (.53+.44*sin(25*s+_Clock*1.4)) * (.52*exp(-r*r) + .25*exp(-.14*r*r));
        }

        float4 air(v2f_img i) : SV_Target
        {
            float2 p = (i.uv * 2 - 1) * float2(_Aspect,1);
            float2 q = p - float2(.025*sin(_Clock),.052*_Clock + .02*sin(1.38*_Clock));
            float haze = mist(q * float2(1.8,.91) + 8);
            float a = saturate(.21 + .25*p.y - .24*p.x);
            float light = a * a * (.28 + haze);
            float2 rays = float2(q.x + .65*q.y, q.y);
            float beams = noise(float2(8*rays.x,.35*q.y)) + .43 * noise(float2(23*rays.x,.15*q.y));
            float3 c = float3(.004,.008,.02) + float3(.012,.065,.066) * haze;
            c += float3(.11,.49,.48) * light * (.24 + .66 * beams);
            c += _Show.z * float3(1.15,.54,.19) * pow(light,2) * beams;
            c += _Show.z * float3(.78,.53,.29) * (dust(p,4,.57) + .52*dust(p,9,1.3) + 1.1*dust(p,1.6,.44));
            return float4(c, 1);
        }

        float4 silk(StrandVertex i) : SV_Target
        {
            float u = abs(i.uv.x);
            float gloss = .74 + .38 * exp(-12*u*u);
            return float4(i.color.rgb * gloss, i.color.a * (1 - smoothstep(.54,1,u)));
        }
        ENDCG
        Pass
        {
            CGPROGRAM
            #pragma vertex vert_img
            #pragma fragment air
            ENDCG
        }
        Pass
        {
            Blend SrcAlpha OneMinusSrcAlpha
            CGPROGRAM
            #pragma vertex projectStrand
            #pragma fragment silk
            ENDCG
        }
    }
}
