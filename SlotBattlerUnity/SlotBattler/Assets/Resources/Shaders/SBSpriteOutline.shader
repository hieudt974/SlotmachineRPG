// The hero in the player's hand: SB/Sprite plus an outline 6 texels wide. The ground shadow painted into the unit sheets is
// left out, because the hero is off the ground. The frames of heroes keep 7 empty texels around the drawing (build_units.py).
Shader "SB/SpriteOutline"
{
    Properties
    {
        [PerRendererData] _MainTex ("Sprite Texture", 2D) = "white" {}
        _Color ("Tint", Color) = (1,1,1,1)
        _Flash ("Flash (rgb, a=amount)", Color) = (1,1,1,0)
        _Outline ("Outline", Color) = (1,1,1,1)
    }
    SubShader
    {
        Tags { "Queue"="Transparent" "IgnoreProjector"="True" "RenderType"="Transparent" "PreviewType"="Plane" "CanUseSpriteAtlas"="True" }
        Cull Off
        Lighting Off
        ZWrite Off
        Blend One OneMinusSrcAlpha
        Pass
        {
            CGPROGRAM
            #pragma vertex vert
            #pragma fragment frag
            #include "UnityCG.cginc"
            struct appdata { float4 vertex : POSITION; float4 color : COLOR; float2 uv : TEXCOORD0; };
            struct v2f { float4 pos : SV_POSITION; fixed4 color : COLOR; float2 uv : TEXCOORD0; };
            sampler2D _MainTex;
            float4 _MainTex_TexelSize;
            fixed4 _Color;
            fixed4 _Flash;
            fixed4 _Outline;
            v2f vert(appdata v)
            {
                v2f o;
                o.pos = UnityObjectToClipPos(v.vertex);
                o.uv = v.uv;
                o.color = v.color * _Color;
                return o;
            }
            fixed Solid(float2 uv, float x, float y) { return smoothstep(0.55, 0.85, tex2Dlod(_MainTex, float4(uv + float2(x, y) * _MainTex_TexelSize.xy, 0, 0)).a); }
            fixed4 frag(v2f i) : SV_Target
            {
                fixed4 c = tex2D(_MainTex, i.uv);
                fixed body = smoothstep(0.55, 0.85, c.a);
                fixed near = Solid(i.uv, 6, 0) + Solid(i.uv, -6, 0) + Solid(i.uv, 0, 6) + Solid(i.uv, 0, -6)
                           + Solid(i.uv, 4.2, 4.2) + Solid(i.uv, -4.2, 4.2) + Solid(i.uv, 4.2, -4.2) + Solid(i.uv, -4.2, -4.2)
                           + Solid(i.uv, 3, 0) + Solid(i.uv, -3, 0) + Solid(i.uv, 0, 3) + Solid(i.uv, 0, -3);
                c *= i.color;
                c.rgb = lerp(c.rgb, _Flash.rgb, _Flash.a);
                c = lerp(fixed4(_Outline.rgb, _Outline.a * i.color.a * saturate(near)), c, body);
                c.rgb *= c.a;
                return c;
            }
            ENDCG
        }
    }
}
