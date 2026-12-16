Shader "Hidden/QinMotion/Lightning"
{
    SubShader
    {
        Cull Off ZWrite Off ZTest Always
        CGINCLUDE
        #include "Space.cginc"
        float4 _Strike;

        float4 storm(v2f_img i) : SV_Target
        {
            float2 p = (i.uv * 2 - 1) * float2(_Aspect, 1);
            float2 q = p * float2(1.38,2.6) - float2(.086,.038) * (_Clock + .18*sin(2*_Clock));
            float n = mist(q + 2.8*mist(q*.75 + float2(.06,0)*_Clock));
            float cloud = smoothstep(-.48, .79, p.y + n - .5);
            float horizon = exp(-abs(p.y+.39)*3.7);
            float3 c = float3(.012,.019,.062) + float3(.21,.122,.21)*horizon;
            c = lerp(c, float3(.007,.01,.029) + float3(.06,.079,.23)*n*n, cloud);
            float hit = p.x - _Strike.x;
            float from = p.x - _Strike.w;
            float2 halo = float2(1.5 * from, p.y-.87);
            float flash = _Show.z * _Strike.y;
            float distant = _Show.z * _Strike.z;
            float sky = (flash + .18*distant) * exp(-dot(halo,halo)) * (.09 + 2.6*n*n);
            float beam = exp(-2 * abs(lerp(hit, from, smoothstep(-.59,1,p.y))));
            c += float3(.31,.46,1) * (sky + flash*beam*(.28+.5*n));
            float ridge = mist(float2(2.9*p.x, 3.78))*.49 - .651;
            if (p.y < ridge) c = float3(.035,.044,.115) + float3(.18,.19,.36)*flash*beam;
            float near = mist(float2(p.x*3.35+8, .21))*.51 - .763;
            if (p.y < near) c = float3(.008,.013,.034) + float3(.04,.06,.16)*flash*beam;
            float h = p.y + .58;
            c += flash * float3(.89,.89,1.25) * exp(-9 * length(float2(hit,h*1.2)));
            if (h < 0)
            {
                float ripple = mist(float2(p.x*6, h*95 + _Clock*1.33 + .2*sin(_Clock*3 + p.x*24)));
                float x = hit + .6 * h * (ripple-.5);
                c = float3(.014,.018,.047)*(.4 + ripple*horizon*3);
                c += flash * float3(.32,.52,1) * (exp(-abs(12*x)) + .26*beam)
                    * smoothstep(.28,.78,ripple) * exp(h*3);
            }
            float bank = -.97 + .55*pow(saturate(abs(p.x)*.61), 3) + .12*mist(float2(9*p.x,0));
            if (p.y < bank) c = float3(.002,.003,.009);
            return float4(c,1);
        }

        float4 arc(StrandVertex i) : SV_Target
        {
            float r = abs(i.uv.x);
            float aa = max(.035, fwidth(i.uv.x)*.45);
            float core = 1 - smoothstep(.17-aa,.17+aa,r);
            return float4((core + .17*exp(-4*r*r)) * i.color.rgb,1);
        }
        ENDCG
        Pass
        {
            CGPROGRAM
            #pragma vertex vert_img
            #pragma fragment storm
            ENDCG
        }
        Pass
        {
            Blend One One
            CGPROGRAM
            #pragma vertex projectStrand
            #pragma fragment arc
            ENDCG
        }
    }
}
