float4 health(v2f_img v) : SV_Target
{
    float4 o=0;
    float2 p=motionUV(v);
    float t=_Seconds;
    float hit=curve(.35,.41,t)*exp(-max(0,t-.41)*4.3);
    float recover=gate(t,2.27,2.78,3.53,3.96);
    float flash=pulse(t,.51,.054)*_Activity;
    float2 q=p-float2(sin(t*64)*.058,cos(t*48)*.062)*hit;
    float2 u=q-float2(.063,0);
    float d=box(u,.725,.127,.068);
    float3 acid=float3(.67,1,.57);
    float3 hue=lerp(rose,mint,recover);
    light(o,hue,shine(d,.09)*(.17+.38*hit+.29*recover));
    paint(o,float3(.375,.143,.235),cov(d-.02));
    paint(o,metal(u.y*7),band(d-.008,.01));
    paint(o,ink,cov(d));
    float inner=box(u,.699,.097,.042);
    float lane=cov(inner);
    float x=(u.x+.699)/1.398;
    float m=(_Value-x);
    float live=lane*curve(-.003,.003,m);
    paint(o,float3(.237,.08,.142),lane);
    paint(o,float3(1,.763,.33),lane*curve(-.003,.003,_Lag-x));
    float3 red=lerp(float3(.69,.014,.12),float3(1,.182,.252),curve(-.076,.1,u.y));
    red+=float3(.005,.41,.43)*pulse(u.y,.048,.023);
    red+=.17*shine(inner,.026);
    paint(o,lerp(red,snow,flash),live);
    light(o,lemon,live*(.45*shine(m,.039)+.55*band(m,.008)));
    paint(o,ink,.65*lane*band(frac(x*6+.5)-.5,.012));
    float2 head=float2(.063+(_Value*2-1)*.699,0);
    glint(o,q-head,.31,hue,_Activity*(.19+.74*hit+.59*recover));
    float2 icon=q+float2(.642,0);
    float r=length(icon);
    paint(o,ink,cov(r-.211));
    paint(o,metal(icon.y*5),band(r-.19,.016));
    float size=.19+.065*hit+.027*recover*sin(12*t);
    float shape=heart(icon/size);
    paint(o,lerp(rose,snow,.58*flash+.32*pulse(icon.y,.055,.023)),cov(shape));
    light(o,rose,.49*shine(shape,.135));
    [unroll]for(int i=0;i<12;i++){
        float k=hash(i+12),b=hash(2*i+5);
        float h=saturate((t-.41-.19*k)/.81);
        float2 sh=q-float2(.04+.64*b+.14*h*cos(i),.063+(1.31+.51*k)*h-2.1*h*h);
        float e=gate(h,0,.14,.63,1)*_Activity;
        paint(o,lerp(gold,rose,k),cov(box(rotate(sh,h*8+i),.011,.036,.004))*e);
        float j=saturate((t-2.31-.87*b)/.86);
        float2 heal=q-float2(-.38+k+.08*sin(j*3+i),.081+.59*(1-(1-j)*(1-j)));
        float crossD=min(box(heal,.041,.012,.005),box(heal,.012,.041,.005));
        float a=gate(j,0,.31,.56,1)*_Activity;
        light(o,acid,shine(crossD,.022)*a);
        paint(o,mint,cov(crossD)*a);
    }
    return done(o,p);
}

float4 mana(v2f_img v) : SV_Target
{
    float4 o=0;
    float2 p=motionUV(v);
    float t=_Seconds;
    float r=length(p);
    float angle=atan2(p.y,p.x);
    float rim=r-.525;
    float k=cos(2*angle+1.1*sin(2*t));
    float3 c=lerp(iris,sky,.5+.5*k);
    light(o,c,shine(rim,.104)*.34);
    paint(o,float3(.045,.061,.208)+.28*c*pow(saturate(r/.517),4),cov(rim));
    float s=saturate(.5+p.x/1.02)*47;
    int idx=min(46,(int)s);
    float wave=lerp(_Water[idx],_Water[idx+1],frac(s));
    float y=1.02*(_Value-.5);
    float surface=y+wave;
    float d=p.y-surface;
    float mask=cov(r-.507);
    float behind=p.y-(y-.72*wave+.016);
    paint(o,float3(.22,.57,.93),cov(behind)*mask*.73);
    float covered=cov(d)*mask;
    float3 water=lerp(float3(.24,.075,.73),float3(.075,.714,1),saturate(1+1.32*d));
    float ripple=sin(18*p.x+4*t+3*sin(5*p.y-t)+13*wave);
    water+=.29*sky*pow(saturate(.46+.54*ripple),4)*shine(d,.21);
    water+=.33*sky*shine(rim,.064);
    paint(o,water,covered);
    light(o,mint,mask*shine(d,.029)*.64);
    paint(o,snow,band(d,.007)*mask*.77);
    [unroll] for(int j=0;j<22;j++){
        float h=hash(j+8);
        float u=frac(h+t*(.44+.28*hash(j+27)));
        float2 b=p-float2((hash(j+3)-.5)*.92+.027*sin(8*u+j),lerp(-.533,y,u*u));
        float a=covered*gate(u,.05,.25,.85,1)*_Activity;
        float radius=(.01+.026*h)*(.64+.42*u);
        float e=length(b)-radius;
        light(o,mint,.67*band(e,.0027)*a);
        light(o,snow,.77*a*shine(length(b-float2(-.41,.37)*radius),.005));
    }
    paint(o,lerp(float3(.318,.355,.86),snow,.5+.5*k),band(rim,.016));
    paint(o,c,band(r-.592,.003));
    float2 q=rotate(p,.81);
    light(o,snow,(.83*pulse(r,.438,.019)+.23*pulse(r,.39,.056))*pulse(q.x,0,.19)*step(0,q.y));
    light(o,sky,.69*shine(r-.457,.024)*pulse(angle,-.69,.62));
    float2 top=float2(abs(p.x),abs(p.y)-.592);
    float jewel=abs(top.x)+.65*abs(top.y);
    paint(o,ink,cov(jewel-.071));
    paint(o,mint,cov(jewel-.052));
    paint(o,lemon,band(jewel-.065,.006));
    glint(o,p-dir(-.68+.32*sin(t*2.1))*.529,.26,sky,_Activity);
    return done(o,p);
}

float jitter(float x,float key){
    float i=floor(x);
    return lerp(hash(key+i),hash(key+i+1),frac(x))-.5;
}

float4 charge(v2f_img v) : SV_Target
{
    float4 o=0;
    float2 p=motionUV(v);
    float t=_Seconds;
    float2 q=p+float2(0,.24);
    float r=length(q);
    float u=_Value;
    float hot=curve(.88,1,u);
    float3 hue=lerp(gold,float3(1,.43,.036),hot);
    float a=saturate(atan2(q.y,-q.x)/PI);
    float ring=r-.603;
    float dial=step(0,q.y);
    float d=max(abs(ring)-.075,(abs(frac(a*15)-.5)-.427)*.127);
    float f=saturate((u*15-floor(a*15))*2.8);
    paint(o,float3(.133,.16,.264),cov(d)*dial);
    paint(o,lerp(float3(1,.855,.237),hue,a),f*dial*cov(d));
    light(o,hue,f*curve(-.082,.07,q.y)*(.47*shine(d,.038)+.36*shine(d,.121)*hot));
    float baseDist=segment(float2(abs(q.x),q.y),float2(.413,-.024),float2(.778,-.024));
    paint(o,metal(q.x),cov(baseDist-.012));
    float arc=(r-.728);
    paint(o,lerp(ink,lemon,.36),band(arc,.0037)*dial);
    paint(o,snow,band(r-.458,.009)*step(a,u)*dial);
    float2 tip=.603*dir((1-u)*PI);
    glint(o,q-tip,.27,lemon,_Activity*curve(0,.11,u));
    float2 icon=q-float2(0,.095);
    float l=length(icon);
    light(o,gold,.39*shine(l-.135,.113));
    float2 z=rotate(icon,-.08+.14*sin(12*t)*hot);
    z/=1+.19*hot+.067*hot*sqrt(abs(sin(8*t)));
    float bolt=min(max(max(abs(z.x-.69*z.y+.068)-.082,-z.y-.033),z.y-.21),
                   max(max(abs(z.x-.69*z.y-.068)-.082,z.y-.033),-z.y-.21));
    bolt=max(bolt,abs(z.x+.4*z.y)-.184);
    paint(o,lemon,cov(bolt));
    light(o,hue,.48*shine(bolt,.033));
    [unroll] for(int j=0;j<2;j++)
    {
        float phase=t*6+j*.46;
        float key=floor(phase)*31+61*j;
        float x=(j==0?1:-1)*q.x;
        float pos=x/.79;
        float lobe=.32*j-.08+sin(PI*pos)*.21;
        float noise=.23*jitter(pos*9,key)+.12*jitter(pos*28,key+408);
        float y=lobe+noise;
        float strength=hot*_Activity*gate(frac(phase),0,.28,.39,1)*gate(pos,0,.17,.81,1);
        float path=abs(y-q.y);
        float branch=abs(y+.39*pos-.217-q.y);
        light(o,gold,strength*(.93*shine(path,.029)+.62*shine(branch,.013)*gate(pos,.47,.56,.68,.88)));
        light(o,snow,strength*band(path,.006));
    }
    rays(o,q,t,gold,hot*.5*_Activity);
    return done(o,p);
}
