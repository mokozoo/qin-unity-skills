Shader "Hidden/QinFrames/Border"
{
    SubShader
    {
        Cull Off ZTest Always ZWrite Off
        CGINCLUDE
        #include "Field.cginc"
        float _Visibility, _Progress, _Driver;
        float3 _Layers;
        sampler2D _Field;

        // Emit straight alpha for a regular UI Toolkit Image. Reserve the inner content.
        float4 layer(float d, float3 rim, float3 detail, float3 glow)
        {
            float3 energy = rim*_Layers.x + detail*_Layers.y + glow*_Layers.z;
            float3 c = 1-exp(-max(energy,0));
            float alpha = max(c.r,max(c.g,c.b));
            float coverage = smoothstep(-.125,-.065,d) * (1-smoothstep(.225,.278,d));
            return float4(c/max(.001,alpha),alpha*coverage*_Visibility);
        }

        float4 fire(v2f_img i) : SV_Target
        {
            float2 p = panel(i.uv);
            float d = edge(p);
            float t = _Clock;
            float2 q = p*float2(18,9)-float2(.3*sin(4*t),4*t);
            float n = turbulence(q);
            float2 shift = .018*float2(n-.5,noise(3*q)-.5);
            float h = tex2D(_Field,fieldUV(p+shift)).r*_Driver;
            h *= (.83+.29*noise(float2(p.x*26 + sin(p.y*21+t*4)*.72,p.y*8-t*3)));
            float burning = h+.36*(n-.51)*smoothstep(.02,.12,h);
            float tip = smoothstep(.09,.24,burning);
            float body = smoothstep(.23,.56,h+.32*(n-.5));
            float core = stroke(d,.007+.004*n);
            float3 rim = float3(4.6,1.6,.24)*core + float3(2.4,.38,.018)*stroke(d,.023);
            float3 flame = float3(2.48,.067,.003)*tip + float3(3.5,.62,.028)*body
                + float3(2.8,1.54,.47)*smoothstep(.68,1,h)
                + float3(.32,.22,.037)*stroke(burning-.227,.056)*tip;
            [unroll] for(int k=0;k<2;k++)
            {
                float2 grid = p*(12+k*7);
                float cell = floor(grid.x);
                float phase = t*(.8+hash(cell+k)*.8)+hash(cell+13*k);
                float age = frac(phase);
                float drift = .25*sin(phase*8+cell);
                float2 source = float2((cell+.5)/(12+k*7),.5*_Shape.y);
                if (abs(source.x)<_Shape.x*.5)
                {
                    float2 dp = p-float2(source.x+drift/(12+k*7),.5*_Shape.y+.24*age*age);
                    flame += float3(4,1.9,.32)*exp(-dot(dp*float2(330,156),dp*float2(330,156)))
                        *sin(age*3.14159)*_Driver;
                }
            }
            return layer(d,rim,flame,float3(.78,.087,.007)*(stroke(d,.085)+h*.48));
        }

        float crystal(float2 q, float length, float lean)
        {
            float h = q.y/max(.0001,length);
            float side = abs(q.x-q.y*lean);
            float facet = side - .015*saturate(1-h);
            float fill = (1-smoothstep(-.002,.003,facet))*smoothstep(-.07,.03,h)*(1-smoothstep(.88,1,h));
            return fill*(.48+.9*stroke(facet,.003)+.9*stroke(side,.0027)+.42*step(0,q.x-q.y*lean));
        }

        float4 ice(v2f_img i) : SV_Target
        {
            float2 p = panel(i.uv);
            float d = edge(p);
            float s = perimeter(p);
            float n = turbulence(p*21);
            float freeze = abs(frac(s*4)-.5);
            float growth = smoothstep(0,.55, _Clock - 1.14*freeze - .49*n)
                * smoothstep(0,.85,_Visibility-.14*n)*_Driver;
            float crust = d+.022 - .072*(n-.39)*growth;
            float3 color = float3(.035,.69,1.7);
            float3 rim = color*(stroke(d,.013)+stroke(crust,.013)*growth)
                + float3(1.4,2.5,3.5)*stroke(d,.005);
            float shards = 0;
            [unroll] for(int j=0;j<2;j++)
            {
                float cells = j==0 ? 49:86;
                float u = cells*s + .26*j;
                [unroll] for(int offset=-1;offset<=1;offset++)
                {
                    float id = floor(u)+offset;
                    float rnd = hash(float2(frac(id/cells)*cells,j));
                    float a = (.026+.113*rnd*rnd)*growth*(1-.39*j);
                    float2 q = float2((u-id-.5)*(2*_Shape.x+2*_Shape.y)/cells, d+.015);
                    float lean = (rnd-.55)*.8;
                    float facet = crystal(q,a,lean);
                    float2 limb = q-float2(lean,1)*a*.39;
                    facet += crystal(limb,a*.48,lean-.55) + crystal(limb,a*.41,lean+.62);
                    shards += facet*growth;
                }
            }
            float cut = abs(noise(44*p+6*noise(9*p))-.5);
            float veins = stroke(cut,.035)*stroke(d+.039,.034)*growth;
            float spark = pow(saturate(.5+.5*cos(22*_Clock+80*s)),10)*pow(n,3);
            float frost = smoothstep(.06,.42,n-.36+growth*.36)*stroke(d+.044,.041)*growth;
            float3 detail = float3(.144,.46,.58)*frost + shards*(float3(.31,1.12,1.71)+float3(3,3,3)*spark)
                + veins*float3(.45,1.1,1.45);
            return layer(d,rim,detail,color*(.32+.36*n)*stroke(d,.082)*growth);
        }

        float path(float s, float n, float seed)
        {
            float a = floor(s*n);
            return lerp(hash(float2(fmod(a,n),seed)),hash(float2(fmod(a+1,n),seed)),frac(s*n))-.5;
        }

        float4 lightning(v2f_img i) : SV_Target
        {
            float2 p = panel(i.uv);
            float d = edge(p);
            float s = perimeter(p);
            float3 rim = float3(.36,.12,1.6)*stroke(d,.008);
            float3 detail = 0, glow = float3(.13,.037,.52)*stroke(d,.075);
            [unroll] for (int j=0;j<2;j++)
            {
                float cycle = _Clock*2.05 + j*.5;
                float seed = floor(cycle)*11+j*91;
                float age = frac(cycle);
                float u = frac(s + hash(seed));
                float a = .076*path(u,29,seed) + .047*path(u,87,seed+1)+.024*path(u,261,seed+2);
                float front = smoothstep(0,.31,age);
                float reveal = smoothstep(-.036,.024,front-u)*smoothstep(0,.027,u);
                reveal = lerp(reveal,1,smoothstep(.27,.36,age));
                float power = smoothstep(0,.07,age)*(1-smoothstep(.43,.99,age));
                float strike = gauss((age-.32)/.104)+.42*gauss((age-.62)/.057);
                float arc = d-a;
                float core = stroke(arc,.0044+.0021*strike);
                float branchPhase = frac(u*19);
                float branch = a + .105*branchPhase*(.67+hash(float2(floor(u*19),seed+3))) + .018*path(u,143,seed+5)*branchPhase;
                float fork = stroke(d-branch,.0048)*(1-smoothstep(.12,.91,branchPhase));
                float w = reveal*(.48+strike)*power*_Driver;
                detail += w*(float3(3.7,3.1,5.8)*core+float3(1.8,.96,3.8)*fork);
                glow += w*(float3(.68,.21,2.65)*stroke(arc,.022)+float3(.29,.062,.75)*stroke(arc,.067));
            }
            return layer(d,rim,detail,glow);
        }

        float4 shine(v2f_img i) : SV_Target
        {
            float2 p = panel(i.uv);
            float s = perimeter(p), d = edge(p);
            float head = _Clock*.25 - .109*sin(1.5707963*_Clock);
            float sweep = stroke(band(s,head),.072)+.62*stroke(band(s,head+.5),.078);
            float glint = stroke(band(s,head),.006)+.63*stroke(band(s,head+.5),.005);
            float3 gold = float3(1,.55,.096);
            float3 rim = gold*(1.2*stroke(d,.006)+.56*stroke(d+.026,.003));
            float3 detail = float3(3,2.35,.95)*(sweep*stroke(d,.014)+glint*stroke(d,.048))*_Driver;
            return layer(d,rim,detail,gold*(sweep+.1)*stroke(d,.081)*_Driver);
        }

        float4 cooldown(v2f_img i) : SV_Target
        {
            float2 p = panel(i.uv);
            float d = edge(p), s = perimeter(p);
            float end = _Progress*_Driver;
            float filled = end<=0 ? 0 : (end>=1 ? 1 : 1-smoothstep(end-.001,end+.001,s));
            float needle = stroke(band(s,end),.009)*smoothstep(0,.03,end)*_Driver;
            float3 teal = float3(.017,1.6,1.1);
            float cap = min(band(s,0),band(s,end))*max(1.,2*(_Shape.x+_Shape.y)-1.716815*_Shape.z);
            float endpoint = stroke(cap,.012)*smoothstep(0,.006,end);
            float3 rim = (float3(.021,.095,.12)+max(endpoint,filled)*teal)*stroke(d,.012);
            float3 detail = float3(2.15,3.4,2.6)*needle*stroke(d,.025)
                + teal*filled*stroke(frac(40*s)-.5,.054)*stroke(d+.023,.011);
            return layer(d,rim,detail,teal*(.28*max(filled,stroke(cap,.061)*smoothstep(0,.022,end))+.75*needle)*stroke(d,.068));
        }

        float4 warning(v2f_img i) : SV_Target
        {
            float2 p=panel(i.uv);
            float d=edge(p), s=perimeter(p);
            float age = frac(_Clock*.75);
            float beat = .88*gauss((age-.26)/.128)+.54*gauss((age-.54)/.118);
            float echo = stroke(d-.106*smoothstep(.16,.93,age),.008)*sin(3.14159*age);
            float3 red = float3(1.95,.031,.106);
            float3 detail = red*(_Driver*echo*.73+beat*stroke(d+.018,.015)*_Driver);
            float3 rim = red*(.72+_Driver*beat)*stroke(d,.009)
                + float3(1,.35,.24)*stroke(d,.003);
            return layer(d,rim,detail,red*(.18+beat*_Driver*.81)*stroke(d,.056+.04*beat*_Driver));
        }
        ENDCG
        Pass
        {
            CGPROGRAM
            #pragma target 3.5
            #pragma vertex vert_img
            #pragma fragment fire
            ENDCG
        }
        Pass
        {
            CGPROGRAM
            #pragma target 3.5
            #pragma vertex vert_img
            #pragma fragment ice
            ENDCG
        }
        Pass
        {
            CGPROGRAM
            #pragma target 3.5
            #pragma vertex vert_img
            #pragma fragment lightning
            ENDCG
        }
        Pass
        {
            CGPROGRAM
            #pragma target 3.5
            #pragma vertex vert_img
            #pragma fragment shine
            ENDCG
        }
        Pass
        {
            CGPROGRAM
            #pragma target 3.5
            #pragma vertex vert_img
            #pragma fragment cooldown
            ENDCG
        }
        Pass
        {
            CGPROGRAM
            #pragma target 3.5
            #pragma vertex vert_img
            #pragma fragment warning
            ENDCG
        }
        Pass
        {
            CGPROGRAM
            #pragma target 3.5
            #pragma vertex vert_img
            #pragma fragment halo
            #include "Halo.cginc"
            ENDCG
        }
    }
}
