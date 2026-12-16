#ifndef QIN_SPELL_SURFACE
#define QIN_SPELL_SURFACE
// The mesh supplies path coordinates, primitive type and a local phase or gradient.
// Stream alpha is the per-feature envelope. Graph opacity is the cast envelope.
float SpellHash(float2 p)
{
    float3 a = frac(p.xyx * float3(.1031,.1030,.0973));
    a += dot(a, a.yzx + 33.33);
    return frac((a.x + a.y) * a.z);
}

float SpellNoise(float2 p)
{
    float2 i=floor(p), f=frac(p);
    f=f*f*(3-2*f);
    return lerp(lerp(SpellHash(i),SpellHash(i+float2(1,0)),f.x),
                lerp(SpellHash(i+float2(0,1)),SpellHash(i+1),f.x),f.y);
}

void SpellSurface_float(float4 UV, float Seconds, float Flow, float4 Tint, out float3 Color, out float Alpha)
{
    float2 p = UV.xy;
    float x=p.x, y=abs(p.y), t=Seconds*Flow, r=length(p);
    float kind = UV.z, phase = UV.w;
    Color = Tint.rgb;
    Alpha = Tint.a;
    if (kind<.5) // Filaments with a bright core and two strands in motion.
    {
        float n=sin(18*x-6*t+phase+2*sin(7*x-4*t));
        float hair=exp(-100*abs(p.y-.33*n));
        float hot=exp(-25*y);
        float rim=exp(-5*y);
        Color = Tint.rgb*(1.6*rim+.42*hair)+hot*lerp(Tint.rgb,1,.65)*1.5;
        Alpha*=saturate(1-y*y);
    }
    else if (kind<1.5)
    {
        Alpha*=pow(saturate(1-r),3);
    }
    else if (kind<2.5)
    {
        float2 a=abs(p);
        float sparkle=exp(-36*min(a.x,a.y))*pow(saturate(1-r),2);
        Alpha*=saturate(2*exp(-9*r)+sparkle);
        Color+=.85*exp(-10*r);
    }
    else if (kind<3.5) // Local eddies driven by simulated water displacement in the mesh.
    {
        float2 bend = float2(sin(4*p.y+t)+sin(2*p.x-1.7*t),cos(3*p.x-1.4*t)+sin(5*p.y+.7*t));
        float2 eddy = p + .18*bend + .075*sin(p.yx*7-2*t);
        float k = .54*SpellNoise(eddy*2)+.29*SpellNoise(eddy*4)+.17*SpellNoise(eddy*9);
        float crest = pow(saturate(1-abs(k-.56)*12),3);
        float glint = pow(saturate(phase*(.7+.6*k)), 2);
        Color=lerp(float3(.001,.005,.033),float3(.001,.04,.106), k) + (.017*crest+.64*glint)*Tint.rgb;
        Alpha*=1-smoothstep(1.58,2.65,r);
    }
    else if (kind<4.5) // Translucent lamina, capillaries, transported specular wash.
    {
        float strand=sin(24*y-14*x+4*t+phase+3*sin(5*x));
        float lit=pow(.5+.5*sin(11*x-4*t+phase+2*y),4);
        float edge=exp(-58*(1-y));
        Color=Tint.rgb*(.12+.09*strand+.19*lit+.28*y+.8*edge+.4*exp(-20*y))
             +float3(.7,1,.82)*edge*.38;
        Alpha*=smoothstep(0,.62,x);
    }
    else if (kind<5.5)
    {
        float beam=pow(.5+.5*cos(5*x-6*t+phase+1.6*y),6);
        Color*=.56 + .40*x + .26*y + .78*beam;
    }
    else if (kind<6.5) // Fixed stage behind the active skill. Never used for its silhouette.
    {
        p.y *= 4;
        float l = exp(-.25*dot(p,p));
        float sky=SpellNoise(p*1.2)*.75 + .25*SpellNoise(p*3.8);
        float2 uv = p*7;
        float2 q=floor(uv);
        float h = SpellHash(q);
        float star = smoothstep(.958,1,h)*exp(-34*length(frac(uv)-.5));
        float dust = smoothstep(.934,1,h)*.012*exp(-5*length(frac(uv)-.5));
        Color = float3(.0012,.002,.007)+float3(.007,.017,.032)*(.35+sky)*l+
                float3(.45,.69,.94)*(star*.35+dust);
    }
    else if (kind<7.5) // Latitude and longitude move with the actual curved barrier.
    {
        float2 cell = p * float2(16,9);
        float2 span = float2(1,1.73205);
        float2 ha = frac(cell/span)-.5;
        float2 hb = frac(cell/span+.5)-.5;
        ha*=span;
        hb*=span;
        float2 h=abs(dot(ha,ha)<dot(hb,hb)?ha:hb);
        float edge = max(dot(h,float2(.5,.866025)),h.x);
        float b = smoothstep(.45,.495,edge);
        float gleam = pow(.5+.5*cos(18*p.y+3*t+2*sin(6*p.x+t)),10);
        float f = pow(saturate(1-abs(phase)),2);
        Color=lerp(float3(.015,.048,.21),Tint.rgb,.13+.53*f+.19*gleam+b*.18);
        Alpha*=saturate(.11+.7*f+.14*b+.45*b*gleam);
    }
}

void SpellSurface_half(half4 uv,half sec,half flow,half4 tint,out half3 c,out half a)
{
    float3 rgb; float alpha;
    SpellSurface_float(uv,sec,flow,tint,rgb,alpha);
    c=rgb; a=alpha;
}
#endif
