Shader "Qin/2D/Common Shader"
{
    Properties
    {
        [PerRendererData] [MainTexture] _MainTex("Base Map", 2D) = "white" {}
        [MainColor] _Color("Tint", Color) = (1,1,1,1)
        [ToggleUI] _ReceiveLights("Receive 2D Lights", Float) = 0

        [ToggleUI] _UseNormalMap("Normal Map", Float) = 0
        [NoScaleOffset] [Normal] _NormalMap("Normal Texture", 2D) = "bump" {}
        _NormalStrength("Relief", Range(0,4)) = 1

        [ToggleUI] _UseMaskMap("Mask Map", Float) = 0
        [NoScaleOffset] _MaskTex("Light Mask (RGBA)", 2D) = "white" {}

        [ToggleUI] _UseHDR("HDR Emission", Float) = 0
        [NoScaleOffset] _EmissionMap("Emission Texture", 2D) = "black" {}
        [HDR] _EmissionColor("Emission Color", Color) = (1,1,1,1)
        _EmissionStrength("Intensity", Range(0,16)) = 2
        _EmissionThreshold("Generated Highlight Threshold", Range(0,0.99)) = 0.55
        [HideInInspector] [PerRendererData] _SpriteMaps("Sprite Maps", Vector) = (0,0,0,0)
        [HideInInspector] _AssignedMaps("Assigned Maps", Vector) = (0,0,0,0)
    }

    SubShader
    {
        Tags { "Queue"="Transparent" "RenderType"="Transparent" "RenderPipeline"="UniversalPipeline" "CanUseSpriteAtlas"="True" }
        Blend SrcAlpha OneMinusSrcAlpha, One OneMinusSrcAlpha
        Cull Off
        ZWrite Off

        HLSLINCLUDE
        #pragma target 3.5
        #include "Packages/com.unity.render-pipelines.universal/Shaders/2D/Include/Core2D.hlsl"

        CBUFFER_START(UnityPerMaterial)
            half4 _Color, _EmissionColor, _AssignedMaps, _SpriteMaps;
            half _ReceiveLights, _UseNormalMap, _NormalStrength, _UseMaskMap;
            half _UseHDR, _EmissionStrength, _EmissionThreshold;
        CBUFFER_END

        half Brightness(half3 rgb)
        {
            return dot(rgb, half3(0.2126h, 0.7152h, 0.0722h));
        }

        half HeightAt(TEXTURE2D_PARAM(source, sourceSampler), float2 uv)
        {
            half4 texel = SAMPLE_TEXTURE2D(source, sourceSampler, uv);
            return texel.a * (0.25h + 0.75h * Brightness(texel.rgb));
        }

        half VerticalSlope(TEXTURE2D_PARAM(source, sourceSampler), float2 uv, float stepY)
        {
            return HeightAt(TEXTURE2D_ARGS(source, sourceSampler), uv - float2(0, stepY))
                 - HeightAt(TEXTURE2D_ARGS(source, sourceSampler), uv + float2(0, stepY));
        }

        half3 SurfaceNormal(TEXTURE2D_PARAM(source, sourceSampler), TEXTURE2D_PARAM(normals, normalSampler), float2 uv)
        {
            UNITY_BRANCH if (max(_AssignedMaps.x, _SpriteMaps.x) > 0.5h)
            {
                half3 n = UnpackNormal(SAMPLE_TEXTURE2D(normals, normalSampler, uv));
                return normalize(half3(n.xy * _NormalStrength, max(n.z, 0.001h)));
            }

            // SpriteRenderer can override the texture without updating the material texel size.
            uint width, height;
            source.GetDimensions(width, height);
            float2 stepUV = rcp(float2(width, height));
            half dx = HeightAt(TEXTURE2D_ARGS(source, sourceSampler), uv - float2(stepUV.x, 0))
                    - HeightAt(TEXTURE2D_ARGS(source, sourceSampler), uv + float2(stepUV.x, 0));
            half dy = VerticalSlope(TEXTURE2D_ARGS(source, sourceSampler), uv, stepUV.y);
            return normalize(half3(half2(dx, dy) * _NormalStrength, 1.0h));
        }
        ENDHLSL

        Pass
        {
            Name "Common2D"
            Tags { "LightMode"="Universal2D" }

            HLSLPROGRAM
            #pragma vertex SurfaceVertex
            #pragma fragment SurfaceFragment
            #pragma multi_compile_instancing
            #pragma multi_compile _ SKINNED_SPRITE
            #include_with_pragmas "Packages/com.unity.render-pipelines.universal/Shaders/2D/Include/ShapeLightShared.hlsl"

            struct Attributes
            {
                COMMON_2D_INPUTS
                half4 color : COLOR;
                UNITY_SKINNED_VERTEX_INPUTS
            };

            struct Varyings
            {
                COMMON_2D_LIT_OUTPUTS
                half4 color : COLOR;
            };

            #include "Packages/com.unity.render-pipelines.universal/Shaders/2D/Include/Lit2DCommon.hlsl"
            TEXTURE2D(_EmissionMap);
            SAMPLER(sampler_EmissionMap);

            Varyings SurfaceVertex(Attributes input)
            {
                UNITY_SETUP_INSTANCE_ID(input);
                UNITY_SKINNED_VERTEX_COMPUTE(input);
                input.positionOS = UnityFlipSprite(input.positionOS, unity_SpriteProps.xy);
                Varyings output = CommonLitVertex(input);
                output.color = input.color * unity_SpriteColor * _Color;
                return output;
            }

            half4 LightMask(float2 uv, half4 artwork)
            {
                // Ordinary world lights have no mask filter. Block the masked strike when disabled.
                UNITY_BRANCH if (_UseMaskMap < 0.5h) return 0.0h;
                UNITY_BRANCH if (max(_AssignedMaps.y, _SpriteMaps.y) > 0.5h)
                    return SAMPLE_TEXTURE2D(_MaskTex, sampler_MaskTex, uv);

                // Match SurfaceMaps.MaskFromNormals. Point-light relief and X/Z do not affect this mask.
                half normalY;
                UNITY_BRANCH if (max(_AssignedMaps.x, _SpriteMaps.x) > 0.5h)
                    normalY = UnpackNormal(SAMPLE_TEXTURE2D(_NormalMap, sampler_NormalMap, uv)).y;
                else
                {
                    uint width, height;
                    _MainTex.GetDimensions(width, height);
                    half dy = VerticalSlope(TEXTURE2D_ARGS(_MainTex, sampler_MainTex), uv, rcp(float(height)));
                    normalY = dy * rsqrt(1.0h + dy * dy);
                }
                half response = artwork.a * smoothstep(0.30h, 0.70h, normalY);
                return response.xxxx;
            }

            half3 Emission(float2 uv, half3 artwork)
            {
                UNITY_BRANCH if (max(_AssignedMaps.z, _SpriteMaps.z) > 0.5h)
                    return SAMPLE_TEXTURE2D(_EmissionMap, sampler_EmissionMap, uv).rgb;

                half highlight = saturate((Brightness(artwork) - _EmissionThreshold) / max(0.01h, 1.0h - _EmissionThreshold));
                return artwork * highlight;
            }

            half4 SurfaceFragment(Varyings input) : SV_Target
            {
                half4 artwork = SAMPLE_TEXTURE2D(_MainTex, sampler_MainTex, input.uv);
                half4 result = artwork * input.color;
                UNITY_BRANCH if (max(_ReceiveLights, max(_UseNormalMap, _UseMaskMap)) > 0.5h)
                {
                    SurfaceData2D surface;
                    InputData2D lighting;
                    InitializeSurfaceData(result.rgb, result.a, LightMask(input.uv, artwork), surface);
                    InitializeInputData(input.uv, input.lightingUV, lighting);
                    result = CombinedShapeLightShared(surface, lighting);
                }
                UNITY_BRANCH if (_UseHDR > 0.5h)
                    result.rgb += Emission(input.uv, artwork.rgb) * input.color.rgb * _EmissionColor.rgb * _EmissionStrength;
                return result;
            }
            ENDHLSL
        }

        Pass
        {
            Name "CommonNormals"
            Tags { "LightMode"="NormalsRendering" }

            HLSLPROGRAM
            #pragma vertex ReliefVertex
            #pragma fragment ReliefFragment
            #pragma multi_compile_instancing
            #pragma multi_compile _ SKINNED_SPRITE

            struct Attributes
            {
                COMMON_2D_NORMALS_INPUTS
                half4 color : COLOR;
                UNITY_SKINNED_VERTEX_INPUTS
            };

            struct Varyings
            {
                COMMON_2D_NORMALS_OUTPUTS
                half alpha : COLOR;
            };

            #include "Packages/com.unity.render-pipelines.universal/Shaders/2D/Include/Normals2DCommon.hlsl"

            Varyings ReliefVertex(Attributes input)
            {
                UNITY_SETUP_INSTANCE_ID(input);
                UNITY_SKINNED_VERTEX_COMPUTE(input);
                input.positionOS = UnityFlipSprite(input.positionOS, unity_SpriteProps.xy);
                Varyings output = CommonNormalsVertex(input);
                output.alpha = input.color.a * unity_SpriteColor.a * _Color.a;
                return output;
            }

            half4 ReliefFragment(Varyings input) : SV_Target
            {
                half coverage = input.alpha * SAMPLE_TEXTURE2D(_MainTex, sampler_MainTex, input.uv).a;
                half3 n = half3(0,0,1);
                UNITY_BRANCH if (_UseNormalMap > 0.5h)
                    n = SurfaceNormal(TEXTURE2D_ARGS(_MainTex, sampler_MainTex),
                        TEXTURE2D_ARGS(_NormalMap, sampler_NormalMap), input.uv);
                return NormalsRenderingShared(coverage.xxxx, n, input.tangentWS, input.bitangentWS, input.normalWS);
            }
            ENDHLSL
        }
    }
    CustomEditor "Qin.Lighting2D.CommonShaderGUI"
}
