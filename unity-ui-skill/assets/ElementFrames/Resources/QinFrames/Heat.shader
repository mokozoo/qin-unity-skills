Shader "Hidden/QinFrames/Heat"
{
    Properties { _MainTex ("Previous state", 2D) = "black" {} }
    SubShader
    {
        Pass
        {
            Cull Off ZTest Always ZWrite Off
            CGPROGRAM
            #pragma vertex vert_img
            #pragma fragment heat
            #include "Field.cginc"
            sampler2D _MainTex;
            float4 _MainTex_TexelSize;
            float4 heat(v2f_img i) : SV_Target
            {
                float2 p = panel(i.uv);
                float d = edge(p);
                float t = _Clock;
                float2 n = normalize(float2(edge(p+float2(.003,0))-d,edge(p+float2(0,.003))-d)+1e-6);
                float2 curl = p*float2(21,13) - float2(.3*sin(4*t),t*4);
                float bend = (noise(curl)-.5) + .52*(noise(2.4*curl)-.5);
                float2 here = tex2D(_MainTex,i.uv).rg;
                float2 v = n*(.18 + .16*noise(curl*.64)) + float2(.78*bend,.16+(.29+.36*noise(curl*.52))*here.x);
                float2 uv = fieldUV(p-v/60);
                float2 h = _MainTex_TexelSize.xy;
                float2 state = .68*tex2D(_MainTex,uv).rg + .08*(tex2D(_MainTex,uv+float2(h.x,0)).rg
                    +tex2D(_MainTex,uv-float2(h.x,0)).rg+tex2D(_MainTex,uv+float2(0,h.y)).rg+tex2D(_MainTex,uv-float2(0,h.y)).rg);
                float source = stroke(d,.015)*(.17+1.23*noise(p*21+float2(t*2.3,sin(t*5))));
                float fuel = max(source, state.y*.82);
                float temp = max(source, state.x*(.816+.083*bend+.052*(noise(curl*.56)-.35)) + .086*fuel);
                return float4(saturate(temp),saturate(fuel),0,1);
            }
            ENDCG
        }
    }
}
