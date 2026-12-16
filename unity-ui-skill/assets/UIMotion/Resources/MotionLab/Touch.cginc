float4 press(v2f_img v) : SV_Target
{
    float4 o=0;
    float2 p=motionUV(v);
    float t=_Seconds, r=length(p), drive=_Activity;
    float hold=gate(t,.1,.41,.45,.67);
    float kick=max(t-.44,0);
    float radius=.437-.05*hold+.061*sin(17*kick)*exp(-4.6*kick);
    [unroll] for(int j=0;j<3;j++){
        float age=t-.38-j*.43;
        float u=saturate(age/1.7);
        float rad=.08+.84*(1-pow(1-u,2));
        float d=length(p-_Touch*(1-u)) - rad;
        float e=drive*gate(u,0,.13,.38,1);
        light(o,mint,(.44*shine(d,.042)+.65*band(d,.005))*(1-u)*e);
    }
    light(o,mint,shine(r-radius,.077)*(.16+.2*drive));
    float2 q=p/radius;
    float l=length(q);
    float b=length(q+float2(0,.145));
    paint(o,float3(.017,.17,.21),cov(b-1));
    paint(o,float3(.035,.61,.62),band(b-.989,.011));
    float3 c=lerp(float3(.018,.28,.45),float3(.055,.96,.8),saturate(.52+q.y*.64));
    c+=.19*pulse(l,.93,.059)+.2*pulse(q.y-.18*q.x,.74,.19);
    paint(o,c,cov(l-1));
    paint(o,mint,band(l-.83,.006));
    float s=length(q-_Touch/radius);
    float w=s-.05-2.28*curve(.38,1.5,t);
    light(o,mint,(.7*shine(w,.2)+.16*band(w,.035))*cov(l-1)*drive);
    float d=min(segment(q,float2(0,.08),float2(0,.44)),max(abs(length(q+float2(0,.045))-.35),.06-abs(q.x)-step(q.y,0)));
    paint(o,float3(.03,.5,.43),cov(d-.075));
    paint(o,snow,cov(d-.051));
    glint(o,rotate(p-dir(2.15+sin(t*2)*.41)*radius,.3),.182,mint,drive*(.8+.2*sin(6*t)));
    return done(o,p);
}

float4 love(v2f_img v) : SV_Target
{
    float2 p=motionUV(v);
    float4 o=0;
    float t=_Seconds;
    float on=gate(t,.32,.68,3.02,3.76);
    float jolt=max(t-.37,0);
    float size=.568+.095*on+.22*sin(13*jolt)*exp(-3.12*jolt)-.065*gate(t,.07,.29,.3,.45);
    float2 q=p/size;
    q.y+=.018;
    float d=heart(q);
    light(o,rose,shine(d,.177)*(.1+on*.23));
    float3 c=lerp(float3(.71,.018,.21),float3(1,.4,.56),saturate(q.y+.48));
    c+=.28*shine(d+.02,.046)+.21*pulse(q.y,.33,.11);
    c*=.7+.3*saturate(1.6+q.x);
    paint(o,lerp(float3(.19,.073,.173),c,on),cov(d));
    paint(o,lerp(pink,float3(1,.68,.67),on),band(d+.014,.012));
    light(o,snow,on*shine(length((q-float2(-.26,.35))*float2(.58,1))-.036,.031)*cov(d)*.67);
    light(o,snow,pulse(q.x-.36*q.y-lerp(-1,1,curve(1.49,2.58,t)),0,.127)*cov(d)*.5*_Activity);
    [unroll]for(int j=0;j<15;j++){
        float f=hash(j+3),g=hash(j+22);
        float u=saturate((t-.39-.64*f)/1.7);
        float x=(2*g-1)*(.87*(1-exp(-2.55*u))+.044);
        float y=.04+(.45+.34*f)*4*u*(1-u)-.46*u*u;
        float2 b=rotate(p-float2(x,y),j+sin(4*u+j));
        float a=gate(u,0,.18,.64,1)*_Activity;
        if(j%3==1)glint(o,b,.16,lemon,a);
        else paint(o,lerp(pink,rose,g),cov(heart(b/(.056+.109*f)))*a);
    }
    glint(o,p-float2(.27,.27),.26,pink,_Activity*on*(.49+.4*sin(5*t)));
    return done(o,p);
}

float4 unlock(v2f_img v) : SV_Target
{
    float4 o=0;
    float2 p=motionUV(v);
    float t=_Seconds;
    float value=_Value;
    float release=gate(t,1.38,1.68,2.98,3.54)*curve(.92,1,value);
    float r=length(p);
    float a=frac(atan2(p.x,p.y)/TAU+1);
    float3 c=lerp(gold,mint,release);
    paint(o,float3(.11,.13,.203),band(r-.566,.026));
    float e=curve(0,.04,value)*saturate((value-a)*300+.5);
    paint(o,c,e*band(r-.566,.022));
    light(o,c,e*shine(r-.566,.054)*.45);
    glint(o,p-.566*dir(PI/2-value*TAU),.27,c,gate(t,.12,.43,1.76,2.28)*_Activity);
    float2 q=p;
    q.y+=.11+.02*sin(17*t)*pulse(t,1.59,.24);
    float2 u=rotate(q-float2(-.177,.13),-.88*release)-float2(.177,.146);
    float d= u.y>=0 ? abs(length(u)-.178) : max(abs(abs(u.x)-.178),-.23-u.y);
    paint(o,metal(u.y*4),cov(d-.04));
    float b=box(q,.304,.222,.068);
    light(o,c,.3*shine(b,.068));
    paint(o,lerp(metal(q.y*3.8),mint*(.83+.24*q.y),release),cov(b));
    paint(o,snow,.56*band(b+.011,.006));
    float hole=min(length(q-float2(0,.042))-.067,box(q+float2(0,.048),.036,.073,.017));
    paint(o,float3(.25,.1,.064),cov(hole)*(1-release));
    float check=min(segment(q,float2(-.13,.004),float2(-.04,-.08)),segment(q,float2(-.04,-.08),float2(.14,.093)));
    paint(o,float3(.02,.23,.254),cov(check-.032)*release);
    gems(o,p,t,mint,release*_Activity);
    return done(o,p);
}
