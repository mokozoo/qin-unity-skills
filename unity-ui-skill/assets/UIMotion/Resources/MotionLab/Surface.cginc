#ifndef QIN_MOTION_PANEL
#define QIN_MOTION_PANEL
#include "UnityCG.cginc"
#define TAU 6.28318530718
#define PI 3.14159265359
float _Seconds, _Value, _Lag, _Seed, _Activity, _Amount, _Water[48];
float2 _Touch;
static const float3 snow=float3(1,.98,.94), gold=float3(1,.62,.14), lemon=float3(1,.91,.47);
static const float3 rose=float3(1,.11,.36), pink=float3(1,.44,.7), mint=float3(.08,1,.83);
static const float3 sky=float3(.13,.65,1), iris=float3(.56,.23,1), ink=float3(.027,.044,.099);
float curve(float a,float b,float x){return smoothstep(a,b,x);}
float gate(float t,float a,float b,float c,float d){return curve(a,b,t)*(1-curve(c,d,t));}
float pulse(float x,float center,float w){float u=(x-center)/w;return exp(-u*u);}
float2 rotate(float2 p,float a){float s=sin(a),c=cos(a);return float2(c*p.x-s*p.y,c*p.y+s*p.x);}
float2 dir(float a){return float2(cos(a),sin(a));}
float hash(float n){n=frac(n*.1031+_Seed*.0123);n*=n+33.33;n*=n+n;return frac(n);}
float box(float2 p,float x,float y,float r){
    float2 b=abs(p)-float2(x,y)+r;
    return min(max(b.x,b.y),0)+length(max(b,0))-r;
}
float segment(float2 p,float2 a,float2 b){
    float2 v=b-a;
    return length(p-a-v*saturate(dot(p-a,v)/max(.000001,dot(v,v))));
}
float cov(float d){return saturate(.5-d*175);}
float band(float d,float w){return cov(abs(d)-w);}
float shine(float d,float size){return exp(-abs(d)/size);}
float2 motionUV(v2f_img v){return v.uv*2-1;}
void paint(inout float4 o,float3 c,float a){o=lerp(o,float4(c,1),saturate(a));}
void light(inout float4 o,float3 c,float a){
    float3 e=max(c*a,0);
    o.rgb+=e;
    o.a=max(o.a,saturate(max(e.r,max(e.g,e.b))*1.15));
}
float4 done(float4 o,float2 uv){
    o *= 1-curve(.865,.997,max(abs(uv.x),abs(uv.y)));
    float3 c=saturate(o.rgb/max(o.a,.00001));
    #ifndef UNITY_COLORSPACE_GAMMA
    c=GammaToLinearSpace(c);
    #endif
    return float4(c,saturate(o.a)*_Amount);
}
void glint(inout float4 o,float2 p,float radius,float3 c,float v){
    float2 x=abs(p)/max(.0001,radius);
    float z=saturate(1-x.x-x.y-17*x.x*x.y);
    light(o,c,(exp(-5*length(x))+.95*z)*v);
    light(o,1,.83*pow(z,2)*v);
}
void rays(inout float4 o,float2 p,float t,float3 c,float amount){
    float r=length(p),a=atan2(p.y,p.x);
    float b=pow(saturate(.5+.5*sin(15*a+t+.6*sin(a*7-t*3))),5);
    float m=.65+.35*sin(4*a-t*3);
    light(o,c,amount*b*gate(r,.08,.27,.29,.87)*m*.45);
}
float heart(float2 p){
    p.y+=.55;p.x=abs(p.x);
    if(p.x+p.y>1)return length(p-float2(.25,.75))-.35355;
    return sqrt(min(dot(p-float2(0,1),p-float2(0,1)),dot(p-.5*min(p.x+p.y,1),p-.5*min(p.x+p.y,1))))*sign(p.x-p.y);
}
float star(float2 p){
    float a=abs(frac((atan2(p.x,p.y)+PI*.2)/(PI*.4))*PI*.4-PI*.2);
    return length(p)*(cos(a)+1.37*sin(a))-1;
}
float3 metal(float y){
    return lerp(lerp(float3(.6,.22,.035),gold,saturate(.73+.68*y)),float3(1,.96,.73),
        saturate(.6*pulse(y,.41,.36)+.65*pulse(y,-.61,.12)+.46*pulse(y,.89,.1)));
}
void gems(inout float4 o,float2 p,float t,float3 c,float a){
    [unroll]for(int j=0;j<13;j++){
        float k=hash(j+15),w=hash(j*8+21);
        float u=frac(t*(.4+w*.17)+k);
        float2 q=dir(j*2.4+.42*sin(t*2+32*k))*(.39+.46*w+.06*sin(t*3+j));
        glint(o,rotate(p-q,j+t),.065+.11*k,c,a*pow(sin(PI*u),3));
    }
}
#endif
