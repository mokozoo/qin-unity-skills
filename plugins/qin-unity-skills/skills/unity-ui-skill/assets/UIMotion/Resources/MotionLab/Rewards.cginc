void coin(inout float4 o,float2 x,float a,float scale,float opacity)
{
    float2 q=x/max(.001,scale);
    float ratio=.18+.82*abs(cos(a));
    float l=length(q/float2(ratio,1));
    float edge=length((q+float2(.14,.1))/float2(ratio,1));
    paint(o,float3(.63,.27,.05),cov((edge-1)*scale)*opacity);
    paint(o,metal(q.y+.1*q.x),cov((l-1)*scale)*opacity);
    paint(o,float3(.78,.34,.06),band((l-.75)*scale,.005)*opacity);
    paint(o,float3(1,.98,.75),cov((abs(q.x/ratio)+abs(q.y)*.73-.45)*scale)*opacity);
}

float4 payout(v2f_img v) : SV_Target
{
    float4 o=0;
    float2 p=motionUV(v);
    float t=_Seconds;
    float open=gate(t,.28,.77,3.06,3.66);
    float shake=sin(t*54)*pulse(t,.24,.161);
    float2 q=rotate(p-float2(0,-.31),.062*shake);
    float bounce=max(0,t-.48);
    q.y+=.022*shake-.044*sin(bounce*14)*exp(-3.9*bounce);
    float energy=gate(t,.38,.76,2.32,3.19);
    rays(o,p+.18*float2(0,1),t,gold,energy*_Activity);
    light(o,gold,energy*shine(length(p-float2(0,-.14)),.31)*1.4);
    float2 lid=q-float2(0,.147+.193*open);
    float ld=box(lid,.428,.141,.083);
    float strap=abs(abs(lid.x)-.278)-.037;
    paint(o,lerp(float3(.53,.11,.033),float3(.98,.425,.064),saturate(.47+3*lid.y)),cov(ld));
    paint(o,metal(lid.y*7),cov(ld)*max(cov(strap),band(ld+.02,.024)));
    paint(o,float3(.26,.067,.008),cov(box(lid-float2(0,-.09),.381,.04,.03)));
    light(o,lemon,energy*shine(box(lid-float2(0,-.091),.355,.015,.012),.049));
    [unroll]for(int j=0;j<5;j++)
        coin(o,q-float2((j-2)*.128,.065+.067*open),.37*j+open,.098,open);
    float chest=box(q-float2(0,-.095),.401,.187,.05);
    paint(o,lerp(float3(.42,.085,.037),float3(.83,.265,.048),saturate((q.y+.29)*3)),cov(chest));
    paint(o,float3(.51,.1,.025),cov(chest)*band(abs(q.y+.1)-.049,.008));
    paint(o,metal(4*q.y+.5),cov(chest)*max(band(chest+.018,.016),cov(abs(abs(q.x)-.278)-.032)));
    paint(o,metal(q.x*2),cov(box(q-float2(0,.057),.431,.04,.022)));
    paint(o,ink,cov(box(q,.119,.124,.045)));
    paint(o,metal(q.y*10),cov(box(q,.109,.113,.045)));
    paint(o,float3(.35,.082,.018),max(cov(length(q-float2(0,.02))-.037),cov(box(q-float2(0,-.022),.017,.037,.004))));
    float2 destination=float2(.49,.59);
    float target=gate(t,.25,.52,3.17,3.54);
    coin(o,p-destination,.04,.091,target);
    paint(o,lemon,target*band(length(p-destination)-.125,.005));
    [loop]for(int j=0;j<12;j++)
    {
        float k=hash(2*j+3);
        float u=saturate((t-.48-.091*j)/(1.15+.27*k));
        float a=gate(u,0,.12,.82,1);
        float2 pos=float2((k-.5)*1.17*u*1.8,-.23+2.86*u-3.04*u*u);
        pos=lerp(pos,destination,curve(.49,1,u));
        float scale=(.066+.03*k)*(.48+.52*sin(PI*u));
        light(o,gold,shine(length(p-pos),.09)*a*.47*_Activity);
        coin(o,rotate(p-pos,.55*sin(7*u+j)),8*u+j,scale,a);
        glint(o,p-destination,.32,lemon,pulse(u,.938,.039)*_Activity);
    }
    glint(o,q+float2(.36,-.056),.28,lemon,_Activity*open*(.54+.39*sin(6*t)));
    return done(o,p);
}
float3 moonCard(float2 q,float t)
{
    float r=length(q);
    float sweep=.06*sin(4*t)+.046*sin(8*q.x+2*t);
    float h=saturate(.45+.83*q.y);
    float3 c=lerp(float3(.94,.36,.61),float3(.091,.047,.32),h);
    float aurora=sin(5*q.x+2*t)+.41*cos(16*q.x+2*t)+.34*sin(29*q.x-1.5*t);
    c+=lerp(float3(.22,.82,.78),iris,h)*pulse(q.y,.32+.14*aurora,.19)*.65;
    float2 skyUV=q*17;
    float key=hash(floor(skyUV.x)+43*floor(skyUV.y));
    c+=pulse(length(frac(skyUV)-.5),0,.102)*step(.66,key)*(.57+.42*sin(4*t+87*key));
    float2 m=q-float2(-.068,.203+sweep*.33);
    float d=length(m)-.232;
    float moon=max(d,.206-length(m-float2(.081,.078)));
    c+=.46*lemon*shine(moon,.066);
    c=lerp(c,float3(1,.928,.72),cov(moon));
    float lake=-.245;
    [unroll]for (int j=0;j<3;j++){
        float x=q.x+(.76+j)*.018*sin(t*2);
        float top=lake+.26-.086*j-.74*abs(x-(j%2==0?-.2:.16))
            +.026*sin(x*23+j)+.009*sin(73*x);
        float3 rock=lerp(float3(.29,.13,.49),float3(.037,.028,.215),.45*j);
        c=lerp(c,rock+.15*pulse(q.y-top,0,.023),cov(q.y-top)*step(lake,q.y));
    }
    if(q.y<lake){
        float stream=sin(154*q.y+9*q.x+2.6*t+sin(q.y*50));
        c=lerp(float3(.071,.038,.29),float3(.5,.29,.82),curve(-.62,lake,q.y));
        c+=lemon*pow(saturate(stream),3)*pulse(q.x,-.068+.043*sin(q.y*71+3*t),.082+.06*stream);
        c+=.15*sky*pulse(q.y,lake,.007);
    }
    return c;
}

float4 prism(v2f_img v) : SV_Target
{
    float2 p=motionUV(v);
    float4 o=0;
    float t=_Seconds;
    float u=gate(t,.23,1.32,2.81,3.84);
    float theta=PI*u+.164*sin(4*t)*u;
    float flip=cos(theta);
    float foil=gate(t,.85,1.32,2.75,3.13);
    float2 local=rotate(p-float2(0,.023*sin(4.71*t)),-.13*sin(t*TAU*.5));
    local/=1+.066*pulse(t,1.31,.24);
    float x=local.x/max(.014,abs(flip));
    float2 q=float2(x,local.y*(1+.32*x*sin(theta)));
    float d=box(q,.413,.619,.051);
    float2 b=abs(q);
    float3 hologram=.57+.42*cos(float3(.37,2.45,4.5)+6*clamp(q.x,-.48,.48)-5*q.y+3*t);
    float beams=gate(t,.56,1.14,1.52,2.54);
    light(o,iris,(.43+.33*foil)*shine(d,.134));
    rays(o,p,2*t,hologram,beams*_Activity);
    gems(o,p,t,float3(.86,.56,1),foil*_Activity);
    float3 c;
    if (flip<0){
        c=moonCard(q,t);
        c+=.22*hologram*pow(.5+.5*cos(12*q.x-6*q.y+t*5),2);
    } else {
        float2 grid=frac(rotate(q,.7854)*9)-.5;
        c=float3(.093,.04,.227)+.095*iris*shine(min(abs(grid.x),abs(grid.y)),.04);
        c+=.18*iris*exp(-4*length(q));
        c=lerp(c,lemon,band(abs(q.x)+.66*abs(q.y)-.222,.007));
        c+=.9*gold*band(length(q)-.15,.003);
        c+=lemon*cov(abs(q.x)+abs(q.y)*.64-.064)*.72;
        c+=.74*gold*band(abs(q.x)+.66*abs(q.y)-.27,.003);
    }
    c=lerp(c,metal(q.y*1.7),max(band(d+.014,.013),band(d+.046,.003)));
    float2 corner=b-float2(.32,.53);
    float2 cradle=float2(q.x,abs(q.y)-.54);
    float filigree=abs(cradle.x)+abs(cradle.y)*1.8;
    float trim=max(band(filigree-.111,.007),band(abs(corner.x)+abs(corner.y)-.048,.005));
    c=lerp(c,lemon,max(trim,cov(filigree-.038)));
    float s=q.x-.56*q.y;
    float spec=1.56*curve(1.04,2.7,t)-.78;
    c+=hologram*(.37*pulse(s,spec,.133)+.39*pulse(s,spec-.16,.024))*_Activity;
    paint(o,c,cov(d));
    glint(o,p-float2(.34,.55),.25,snow,foil*_Activity*(.57+.42*sin(4*t)));
    return done(o,p);
}

float4 rankup(v2f_img v) : SV_Target
{
    float2 p=motionUV(v);
    float4 o=0;
    float t=_Seconds;
    float a=gate(t,.29,1.11,2.94,3.82);
    float k=max(0,t-.42);
    float2 q=p-float2(0,-.073+.047*sin(12*k)*exp(-3*k)+.024*sin(4.71*t));
    float2 b=float2(abs(q.x),q.y);
    rays(o,q,t,lemon,a*_Activity);
    light(o,sky,.55*shine(length(q),.42)*a);
    float ring=length(q)-(.23+.282*a);
    paint(o,gold,.57*a*band(ring,.005));
    paint(o,lemon,.37*a*band(ring+.039,.003));
    [unroll]for(int j=3;j>=0;j--){
        float g=gate(t,.21+j*.087,.88+j*.094,2.93+j*.06,3.53+j*.089);
        float2 w=rotate(b-float2(.136,.032-j*.093),-.19-.23*g+.095*j);
        float u=.075+g*(.633-.098*j);
        float x=w.x/u;
        float center=.155*x*x*g;
        float d=max(max(-w.x,w.x-u),abs(w.y-center)-(.097*(1-x)+.014));
        float3 c=metal((w.y-center)*11+.19*x);
        c=lerp(c,snow,saturate((x-.26)*1.23));
        paint(o,float3(.36,.122,.068),cov(d-.016));
        paint(o,c,cov(d));
        paint(o,lemon,band(d,.005));
    }
    float size=.87+.16*a+.08*pulse(t,1.14,.16);
    q/=size;
    float x=abs(q.x),y=q.y;
    float d=max(x+.738*abs(y)-.297,abs(y)-.348);
    float cut=x+.77*abs(y);
    paint(o,float3(.166,.073,.14),cov(d-.033));
    paint(o,metal((x+y)*3),cov(d-.023));
    paint(o,ink,cov(d+.024));
    float fac=step(.09,.57*x+abs(y+.04));
    float3 gem=lerp(float3(.033,.149,.61),float3(.081,.996,1),saturate(.51+1.47*y+.34*sin(5*t+5*y)*fac));
    gem*=.57+.35*step(q.x,.023)+.29*step(x,.87*abs(y));
    gem+=.46*pulse(q.x-.63*y,.32*sin(3.14*t),.033)*_Activity;
    paint(o,gem,cov(d+.047));
    float chevron=min(segment(float2(x,y),float2(0,.078),float2(.099,.005)),segment(float2(x,y),float2(0,-.034),float2(.084,-.104)));
    paint(o,snow,cov(chevron-.022));
    [unroll]for(int j=-1;j<=1;j++){
        float delay=.97+.215*(1+j);
        float progress=gate(t,delay,delay+.257,3.04,3.51);
        float r=(j==0?.152:.117)*(.5+.5*progress+.32*pulse(t,delay+.196,.13));
        float2 local=p-float2(.246*j,(j==0?.572:.465)-.061*(1-progress));
        float dx=star(rotate(local,.74*(1-progress))/r)*r;
        paint(o,metal(local.y/r),progress*cov(dx));
        light(o,gold,progress*shine(dx,.052)*.51);
        glint(o,local,.26,snow,pulse(t,delay+.18,.14)*_Activity);
    }
    gems(o,p,t,gold,a*_Activity*.89);
    return done(o,p);
}
