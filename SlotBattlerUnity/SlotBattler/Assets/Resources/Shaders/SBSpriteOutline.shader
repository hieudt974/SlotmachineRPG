// The hero in the player's hand: SB/Sprite plus an outline two art pixels wide. The ground shadow painted into the
// unit sheets is left out, because the hero is off the ground. A texel of a unit sheet is 2 art pixels wide, and the frames
// keep one empty texel around the drawing.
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
            fixed Solid(float2 uv, float x, float y) { return step(0.75, tex2D(_MainTex, uv + float2(x, y) * _MainTex_TexelSize.xy / 2).a); }
            fixed4 frag(v2f i) : SV_Target
            {
                fixed4 c = tex2D(_MainTex, i.uv);
                fixed body = step(0.75, c.a);
                fixed near = Solid(i.uv, 1, 0) + Solid(i.uv, -1, 0) + Solid(i.uv, 0, 1) + Solid(i.uv, 0, -1)
                           + Solid(i.uv, 1, 1) + Solid(i.uv, -1, 1) + Solid(i.uv, 1, -1) + Solid(i.uv, -1, -1)
                           + Solid(i.uv, 2, 0) + Solid(i.uv, -2, 0) + Solid(i.uv, 0, 2) + Solid(i.uv, 0, -2);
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
