#include "UnityCG.cginc"
float4 _Shape;
float _Clock, _Seed;
float2 panel(float2 uv) { return (uv-.5)*(_Shape.xy+2*_Shape.w); }
float2 fieldUV(float2 p) { return .5+p/(_Shape.xy+2*_Shape.w); }
float edge(float2 p)
{
    float2 q = abs(p)-.5*_Shape.xy+_Shape.z;
    return length(max(q,0))+min(max(q.x,q.y),0)-_Shape.z;
}

// Normalized arclength around the rounded rectangle, clockwise from twelve o'clock.
float perimeter(float2 p)
{
    float r = _Shape.z;
    float2 h = .5*_Shape.xy-r;
    float2 q = abs(p)-h;
    float quarter = h.x+h.y+1.57079633*r;
    float s = q.y > q.x ? abs(p.x) : quarter-abs(p.y);
    if (min(q.x,q.y)>0) s = h.x+r*atan2(q.x,q.y);
    s = p.y < 0 ? 2*quarter - s : s;
    return frac((p.x<0 ? -s:s)/max(.001,4*quarter));
}

float hash(float2 p)
{
    float3 v = frac((p.xyx + float3(1.9,8.1,.19)*_Seed)*float3(.1031,.11369,.13787));
    v += dot(v, v.yzx+19.19);
    return frac((v.x+v.y)*v.z);
}
float noise(float2 p)
{
    float2 cell = floor(p);
    float2 f = frac(p);
    f = f*f*(3-2*f);
    return lerp(lerp(hash(cell),hash(cell+float2(1,0)),f.x),
                lerp(hash(cell+float2(0,1)),hash(cell+1),f.x),f.y);
}
float turbulence(float2 p)
{
    float n = 0;
    float a = .54;
    [unroll] for(int k=0;k<4;k++)
    {
        n += a*noise(p);
        p = mul(float2x2(1.62,-1.23,1.23,1.62),p)+2.1;
        a *= .51;
    }
    return n;
}
float gauss(float x) { return exp(-x*x); }
float stroke(float d, float width) { return gauss(d/width); }
float band(float u, float center)
{
    return abs(frac(u-center+.5)-.5);
}
