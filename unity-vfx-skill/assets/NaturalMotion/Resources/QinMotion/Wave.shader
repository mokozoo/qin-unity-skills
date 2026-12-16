Shader "Hidden/QinMotion/Wave"
{
    Properties { _MainTex ("State", 2D) = "black" {} }
    SubShader
    {
        Pass
        {
            Cull Off ZWrite Off ZTest Always
            CGPROGRAM
            #pragma target 4.5
            #pragma vertex vert_img
            #pragma fragment wave
            #include "UnityCG.cginc"
            sampler2D _MainTex;
            int _Count;
            float4 _Impulses[23];
            float4 wave(v2f_img i) : SV_Target
            {
                float2 p = i.uv;
                float2 cell = float2(1.0 / 384, 0);
                float2 state = tex2D(_MainTex, p).rg;
                float lap = tex2D(_MainTex, p + cell).r + tex2D(_MainTex, p - cell).r
                          + tex2D(_MainTex, p + cell.yx).r + tex2D(_MainTex, p - cell.yx).r - 4 * state.x;
                // (c * dt / dx)^2 for c = 1.80 m/s, dt = 1/120, dx = 1/32.
                float velocity = (state.y + .2304 * lap) * .989;
                [loop] for (int k = 0; k < _Count; k++)
                {
                    float4 source = _Impulses[k];
                    float2 d = ((p - .5) * 12 - source.xy) / source.z;
                    float r = dot(d, d);
                    velocity += source.w * (1 - r) * exp(-r);
                }
                float edge = max(abs(p.x - .5), abs(p.y - .5));
                velocity *= 1 - .14 * smoothstep(.418, .5, edge);
                return float4(state.x + velocity, velocity, 0, 1);
            }
            ENDCG
        }
    }
}
