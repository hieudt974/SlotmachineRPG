// Rotating cartoon rays: flat wedges that get lighter towards the middle. uv = grid position (360 wide), y down.
Shader "SB/PixelRays"
{
    Properties
    {
        [PerRendererData] _MainTex ("Unused", 2D) = "white" {}
        _C0 ("Ramp 0", Color) = (0,0,0,1)
        _C1 ("Ramp 1", Color) = (0,0,0,1)
        _C2 ("Ramp 2", Color) = (0,0,0,1)
        _C3 ("Ramp 3", Color) = (0,0,0,1)
        _C4 ("Ramp 4", Color) = (0,0,0,1)
        _Ray ("centre x, centre y, count, turn", Vector) = (180,320,12,0)
        _Rad ("Radius", Float) = 250
    }
    SubShader
    {
        Tags { "Queue"="Transparent" "IgnoreProjector"="True" "RenderType"="Transparent" }
        Cull Off
        Lighting Off
        ZWrite Off
        ZTest [unity_GUIZTestMode]
        Blend SrcAlpha OneMinusSrcAlpha
        Pass
        {
            CGPROGRAM
            #pragma vertex vert
            #pragma fragment frag
            #include "UnityCG.cginc"
            struct appdata { float4 vertex : POSITION; float4 color : COLOR; float2 uv : TEXCOORD0; };
            struct v2f { float4 pos : SV_POSITION; fixed4 color : COLOR; float2 uv : TEXCOORD0; };
            float4 _C0, _C1, _C2, _C3, _C4, _Ray;
            float _Rad;
            v2f vert(appdata v) { v2f o; o.pos = UnityObjectToClipPos(v.vertex); o.uv = v.uv; o.color = v.color; return o; }
            float4 Ramp(float k)
            {
                return k < 1 ? lerp(_C0, _C1, saturate(k)) : k < 2 ? lerp(_C1, _C2, k - 1) : k < 3 ? lerp(_C2, _C3, k - 2) : lerp(_C3, _C4, saturate(k - 3));
            }
            fixed4 frag(v2f i) : SV_Target
            {
                float2 v = i.uv - _Ray.xy;
                float r = length(v), d = r / _Rad;
                float a = frac((atan2(v.y, v.x + 0.0001) / 6.2831853 + _Ray.w) * _Ray.z);
                // the edge of a wedge is about one grid pixel soft at every distance
                float soft = clamp(_Ray.z / (6.2831853 * max(r, 1)), 0.001, 0.25);
                float ray = smoothstep(0.0, soft, a) * (1 - smoothstep(0.5, 0.5 + soft, a));
                float4 c = Ramp(3.2 * saturate(1 - d) + ray);
                return fixed4(c.rgb, i.color.a);
            }
            ENDCG
        }
    }
}
