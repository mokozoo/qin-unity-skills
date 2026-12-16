Shader "Hidden/QinMotion/Fountain"
{
    SubShader
    {
        Cull Off ZWrite Off ZTest Always
        CGINCLUDE
        #include "Space.cginc"
        sampler2D _Surface;
        float _Pressure;

        float3 shore(float2 p)
        {
            float haze = mist(float2(p.x, p.y * 1.57) * 2 + .13 * sin(.58 * _Clock + p.x));
            float3 color = float3(.002,.006,.021) + float3(.017,.083,.17)*haze*haze;
            color += float3(.037,.16,.19) * exp(-3*abs(p.y+.42)) * haze;
            float2 q = float2(p.x*14, p.y);
            [unroll] for (int j = -2; j <= 2; j++)
            {
                float cell = floor(q.x) + j;
                float h = hashCell(cell + 8);
                float2 d = float2((q.x-cell-.12-.76*hashCell(cell+2))/14, q.y+.33-.14*h*h);
                float r = length(d) / (.008 + .021*h);
                float3 lamp = lerp(float3(.16,.58,.84), float3(1,.48,.17), smoothstep(.52,.61,h));
                float glare = (.13+.68*pow(h,3)) * smoothstep(.28,.83,abs(p.x)) * (.91+.09*sin(_Clock*2+h*36));
                color += lamp * glare * (.36*(1-smoothstep(.68,1.1,r)) + .39*exp(-r*r*.24));
            }
            return color;
        }

        float4 night(v2f_img i) : SV_Target
        {
            if (_Show.z == 0) return float4(0,0,0,1);
            float2 p = (i.uv*2-1)*float2(_Aspect,1);
            float3 c = shore(p);
            float y = p.y + 104.5/217;
            if (y < .073)
            {
                float2 q = .5 + float2(p.x, y * 6) / (12*.42);
                float2 h = float2(1./384,0);
                float2 slope = float2(tex2D(_Surface,q+h).r - tex2D(_Surface,q-h).r,
                                      tex2D(_Surface,q+h.yx).r - tex2D(_Surface,q-h.yx).r) * 16;
                float ripples = mist(p*float2(3,121) + float2(.25*sin(_Clock*2),_Clock+.24*sin(_Clock*3)));
                float2 reflection = float2(p.x,-.412+( .073-y)*1.95) + slope*.71 + (ripples-.5)*float2(.18,.41);
                float3 pool = shore(reflection) * (.32+1.01*ripples);
                pool += float3(.03,.69,1.24) * pow(saturate(-6*slope.y),2) * (.69 + ripples);
                pool += float3(.027,.41,.58) * exp(-10*abs(reflection.x)) * ripples * (.21+_Pressure);
                c = lerp(pool, c, smoothstep(.022,.073,y));
            }
            float2 glow = float2(p.x, y);
            c += float3(.011,.27,.53) * _Pressure * exp(-13*length(glow));
            c += float3(.034,.57,.81) * _Pressure * exp(-21*abs(p.x)-4*abs(y));
            return float4(c,1);
        }
        float4 bead(StrandVertex i) : SV_Target
        {
            float r = dot(i.uv,i.uv);
            float a = 1 - smoothstep(.27,1,r);
            float band = .13 + .69 * exp(-2.3*r) + .24*smoothstep(.31,.68,r);
            float2 p = i.uv - float2(-.27,.31);
            float3 c = i.color.rgb * band + i.color.b * float3(.36,.47,.53) * exp(-18*dot(p,p));
            return float4(c * a, 1);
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
            #pragma fragment bead
            ENDCG
        }
    }
}
