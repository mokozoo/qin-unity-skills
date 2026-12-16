Shader "Hidden/QinMotion/Water"
{
    SubShader
    {
        Pass
        {
            Cull Off ZWrite Off ZTest Always
            CGPROGRAM
            #pragma target 4.5
            #pragma vertex vert_img
            #pragma fragment render
            #include "UnityCG.cginc"

            float _Aspect, _Clock;
            float3 _Show;
            float4 _Drops[23];
            sampler2D _Surface;

            float level(float2 p)
            {
                return _Show.x * tex2Dlod(_Surface, float4(.5 + p / 12, 0, 0)).r;
            }

            float3 sky(float3 d)
            {
                float3 c = float3(.005,.015,.042);
                float u = d.y + .052 * sin(7 * d.x) + .02 * sin(22 * d.x);
                c += float3(.03,.26,.39) * exp(-21 * (u-.47) * (u-.47));
                c += float3(.05,.18,.27) * smoothstep(.33,.75,d.y);
                float edge = u + d.x * .35 - .53;
                c += float3(.72,1.9,2.5) * exp(-1040 * edge * edge - 9 * (d.x+.22)*(d.x+.22));
                c += float3(1.3,.64,.27) * exp(-55 * (d.x-.38)*(d.x-.38) - 14 * (d.y-.36)*(d.y-.36));
                c += float3(8,4.8,2.2) * exp(-1400 * (d.x-.37)*(d.x-.37) - 55 * (d.y-.4)*(d.y-.4));
                return c;
            }

            float3 glass(float3 ray, float3 n)
            {
                float3 r = reflect(ray, n);
                float fr = pow(saturate(1 + dot(ray, n)), 2.7);
                float3 c = sky(r) * (.92 + 1.5 * fr);
                c += float3(.075,.65,.88) * pow(saturate(-n.y), 3);
                c += float3(.18,.8,.96) * pow(fr, 2);
                c += 6 * pow(saturate(dot(r, normalize(float3(-.56,.78,-.6)))), 38);
                return c + float3(.003,.025,.052);
            }

            float4 render(v2f_img i) : SV_Target
            {
                float2 uv = (i.uv * 2 - 1) * float2(_Aspect,1);
                float3 eye = float3(0,2.65,-5);
                float3 axis = normalize(float3(0,-2.25,5));
                float3 ray = normalize(axis + .28 * float3(uv.x,uv.y * axis.z,-uv.y * axis.y));
                float distanceToWater = -eye.y / ray.y;
                float3 p = eye + distanceToWater * ray;
                // Find the frontmost water intersection even when the lip folds across the ray.
                float radius = length(p.xz);
                if (_Clock > .55 && radius < 1.8 * _Clock + .9)
                {
                    float margin = min(.54, .064 + .5 * exp(-2.2 * max(_Clock - .8, 0))) / -ray.y;
                    float a = distanceToWater - margin;
                    float b = distanceToWater + margin;
                    float stride = margin / 16;
                    [loop] for (int j = 0; j < 32; j++)
                    {
                        float3 v = eye + ray * (a + stride);
                        if (v.y < level(v.xz)) { b = a + stride; break; }
                        a += stride;
                    }
                    [unroll] for (int m = 0; m < 6; m++)
                    {
                        float mid = .5 * (a+b);
                        float3 v = eye + mid * ray;
                        if (v.y > level(v.xz)) a = mid;
                        else b = mid;
                    }
                    distanceToWater = .5 * (a+b);
                    p = eye + distanceToWater * ray;
                }
                float2 h = float2(.019,0);
                float2 slope = float2(level(p.xz+h) - level(p.xz-h), level(p.xz+h.yx) - level(p.xz-h.yx)) / (2 * h.x);
                float t = _Clock;
                float2 drift = float2(sin(3*p.x+2*p.z+t),cos(4*p.z-2*p.x-t));
                drift += float2(.52 * cos(6*p.x-11*p.z+1.8*t),.7 * sin(8*p.x+13*p.z+2*t));
                drift += .49 * sin(float2(18*p.x+25*p.z-2*t,34*p.z-11*p.x+3*t)+drift);
                drift += .25 * sin(2.1 * drift + 66 * p.z - 3 * t);
                float3 normal = normalize(float3(-slope.x,1,-slope.y) + .015 * float3(drift.x,0,drift.y));
                float3 r = reflect(ray,normal);
                float3 through = refract(ray, normal, .75);
                float3 c = float3(.001,.006,.016) * (1 + .4 * drift.y);
                c += float3(.001,.025,.038) * saturate(.5+.45 * through.z - .32 * p.x);
                float fr = .024 + .82 * pow(saturate(1 + dot(normal,ray)), 4);
                c += sky(r) * fr * (.22 + .78 * _Show.z);
                float edge = saturate(length(slope) * 1.35);
                c += _Show.z * (float3(.007,.063,.081) * edge + .55 * sky(r) * edge);
                c += float3(.21,.71,.89) * max(0, p.y) * 1.2;
                c += _Show.z * float3(.003,.045,.065) * exp(-.8 * dot(p.xz, p.xz)) * (.9+.2*drift.x);
                [unroll] for (int k = 0; k < 23; k++)
                {
                    float4 s = _Drops[k];
                    float radius = s.w * (k == 0 ? _Show.x : _Show.y);
                    float3 v = eye - s.xyz;
                    float b = dot(ray,v);
                    float3 tangent = v - ray * b;
                    float det = radius * radius - dot(tangent,tangent);
                    if (det > 0 && -b - sqrt(det) < distanceToWater)
                    {
                        distanceToWater = -b - sqrt(det);
                        float3 n = normalize(v + distanceToWater * ray);
                        c = glass(ray,n);
                    }
                }
                return float4(c,1);
            }
            ENDCG
        }
    }
}
