// Rotating rays on the 360-wide pixel grid: hard ramp steps with a dithered rim. uv = grid position, y down.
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
            float Bayer2(float2 a) { a = floor(a); return frac(a.x * 0.5 + a.y * a.y * 0.75); }
            float Bayer4(float2 a) { return Bayer2(a * 0.5) * 0.25 + Bayer2(a); }
            fixed4 frag(v2f i) : SV_Target
            {
                float2 g = floor(i.uv), v = g - _Ray.xy;
                float d = length(v) / _Rad + (Bayer4(g) + 0.03125 - 0.5) * 0.22;
                float a = frac((atan2(v.y, v.x + 0.0001) / 6.2831853 + _Ray.w) * _Ray.z);
                float k = (d < 0.3 ? 3 : d < 0.58 ? 2 : d < 0.95 ? 1 : 0) + (a < 0.5 ? 1 : 0);
                float4 c = k < 0.5 ? _C0 : k < 1.5 ? _C1 : k < 2.5 ? _C2 : k < 3.5 ? _C3 : _C4;
                return fixed4(c.rgb, i.color.a);
            }
            ENDCG
        }
    }
}
