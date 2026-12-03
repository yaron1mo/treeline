Shader "Treeline/VoxelSlice" {
 Properties { _MainTex ("Texture", 2D) = "white" {} _Color ("Color", Color) = (1,1,1,1) _Fade ("Fade", Range(0,1)) = 1 }
 SubShader {
  Tags { "RenderPipeline"="UniversalPipeline" "RenderType"="Opaque" }
  Pass {
   Name "ForwardLit" Tags { "LightMode"="UniversalForward" }
   HLSLPROGRAM
   #pragma vertex vert
   #pragma fragment frag
   #pragma multi_compile_instancing
   #pragma multi_compile _ _MAIN_LIGHT_SHADOWS _MAIN_LIGHT_SHADOWS_CASCADE
   #pragma multi_compile_fragment _ _SHADOWS_SOFT
   #include "Packages/com.unity.render-pipelines.universal/ShaderLibrary/Core.hlsl"
   #include "Packages/com.unity.render-pipelines.universal/ShaderLibrary/Lighting.hlsl"
   TEXTURE2D(_MainTex); SAMPLER(sampler_MainTex);
   CBUFFER_START(UnityPerMaterial) float4 _Color; float _Fade; CBUFFER_END
   struct Attributes { float4 positionOS : POSITION; float3 normalOS : NORMAL; float2 uv : TEXCOORD0; half4 color : COLOR; UNITY_VERTEX_INPUT_INSTANCE_ID };
   struct Varyings { float4 positionCS : SV_POSITION; float3 normalWS : TEXCOORD0; float3 positionWS : TEXCOORD1; float2 uv : TEXCOORD2; half4 color : COLOR; };
   Varyings vert(Attributes i) { UNITY_SETUP_INSTANCE_ID(i); Varyings o; VertexPositionInputs p = GetVertexPositionInputs(i.positionOS.xyz); o.positionCS=p.positionCS; o.positionWS=p.positionWS; o.normalWS=TransformObjectToWorldNormal(i.normalOS); o.uv=i.uv; o.color=i.color; return o; }
   half4 frag(Varyings i) : SV_Target { clip(_Fade - frac(dot(floor(i.positionCS.xy),float2(.75487766,.56984029)))); Light l = GetMainLight(TransformWorldToShadowCoord(i.positionWS)); half n = saturate(dot(normalize(i.normalWS),l.direction)); half3 illumination = SampleSH(normalize(i.normalWS)) + l.color * n * l.shadowAttenuation; return half4(SAMPLE_TEXTURE2D(_MainTex,sampler_MainTex,i.uv).rgb * i.color.rgb * _Color.rgb * illumination,1); }
   ENDHLSL
  }
  Pass {
   Name "ShadowCaster" Tags { "LightMode"="ShadowCaster" }
   ZWrite On ZTest LEqual ColorMask 0 Cull Back
   HLSLPROGRAM
   #pragma vertex vert
   #pragma fragment frag
   #pragma multi_compile_instancing
   #include "Packages/com.unity.render-pipelines.universal/ShaderLibrary/Core.hlsl"
   #include "Packages/com.unity.render-pipelines.universal/ShaderLibrary/Shadows.hlsl"
   float3 _LightDirection;
   struct Attributes { float4 positionOS : POSITION; float3 normalOS : NORMAL; UNITY_VERTEX_INPUT_INSTANCE_ID };
   struct Varyings { float4 positionCS : SV_POSITION; };
   Varyings vert(Attributes i) { UNITY_SETUP_INSTANCE_ID(i); Varyings o; float3 p=TransformObjectToWorld(i.positionOS.xyz); float3 n=TransformObjectToWorldNormal(i.normalOS); o.positionCS=TransformWorldToHClip(ApplyShadowBias(p,n,_LightDirection)); return o; }
   half4 frag(Varyings i) : SV_Target { return 0; }
   ENDHLSL
  }
 }
}
