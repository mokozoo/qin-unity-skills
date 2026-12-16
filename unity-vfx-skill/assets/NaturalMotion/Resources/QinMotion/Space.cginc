#include "UnityCG.cginc"

float _Clock, _Aspect;
float3 _Show;
struct StrandVertex {
    float4 clip : SV_POSITION;
    float2 uv : TEXCOORD0;
    float4 color : TEXCOORD1;
};

StrandVertex projectStrand(float4 position : POSITION, float2 uv : TEXCOORD0, float4 color : COLOR)
{
    StrandVertex o;
    float2 p = position.xy / (float2(_Aspect, 1) * (1 - .17 * position.z));
    #if UNITY_UV_STARTS_AT_TOP
        p.y *= -1;
    #endif
    o.clip = float4(p, .5, 1);
    o.color = color;
    o.uv = uv;
    return o;
}

float hashCell(float2 p)
{
    float3 a = frac(p.xyx * float3(.1031,.11369,.13787));
    a += dot(a, a.yzx + 19.19);
    return frac((a.x+a.y)*a.z);
}

float noise(float2 x)
{
    float2 u = frac(x);
    u = u*u*(3-2*u);
    float2 p = floor(x);
    return lerp(lerp(hashCell(p),hashCell(p+float2(1,0)),u.x),
                lerp(hashCell(p+float2(0,1)),hashCell(p+1),u.x),u.y);
}

float mist(float2 p)
{
    float v = 0;
    float a = .5;
    [unroll] for (int j=0; j<5; j++)
    {
        v += a * noise(p);
        p = mul(float2x2(1.63,1.22,-1.22,1.63),p) + 4.1;
        a *= .5;
    }
    return v;
}
