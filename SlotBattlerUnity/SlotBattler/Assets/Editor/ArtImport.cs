using UnityEditor;
using UnityEngine;

namespace SB.EditorTools
{
    /// Import settings for everything under Assets/Resources/Art and Audio.
    public class ArtImport : AssetPostprocessor
    {
        public override uint GetVersion() => 4;   // a bump re-imports every texture of the project (7000 of third parties). For the art alone run ArtSource/toon/touch_meta.py

        void OnPreprocessTexture()
        {
            if (!assetPath.Replace('\\', '/').Contains("/Resources/Art/")) return;
            var ti = (TextureImporter)assetImporter;
            ti.textureType = TextureImporterType.Default;
            ti.textureShape = TextureImporterShape.Texture2D;
            ti.npotScale = TextureImporterNPOTScale.None;
            string p = assetPath.Replace('\\', '/');
            // Icons are drawn much smaller than they are now and then: mipmaps keep their outlines smooth. Only for small files: Unity
            // does not compress a texture with mipmaps unless its sides are powers of two (the unit sheets were 870 MB that way).
            ti.mipmapEnabled = p.Contains("/Art/Icons/") || p.Contains("/Art/Cards/") || p.Contains("/Art/Skills/") || p.Contains("/Art/Slot/") || p.Contains("/Art/UI/home_atlas");
            ti.filterMode = FilterMode.Bilinear;
            ti.wrapMode = TextureWrapMode.Clamp;
            ti.alphaIsTransparency = true;
            ti.sRGBTexture = true;
            ti.maxTextureSize = 4096;
            // Small frames and panels stay raw: their flat edges show every artefact. The rest has sides that divide by 4 (kit.pad4).
            bool raw = p.Contains("/Art/UI/") || p.Contains("/Art/Font/") || p.Contains("/Art/Props/");
            ti.textureCompression = raw ? TextureImporterCompression.Uncompressed : TextureImporterCompression.Compressed;
            if (!raw)
                foreach (var platform in new[] { "Android", "iPhone" })
                {
                    var ps = ti.GetPlatformTextureSettings(platform);
                    ps.overridden = true; ps.maxTextureSize = 4096; ps.compressionQuality = 50;
                    ps.format = p.Contains("/Art/Cutin/") ? TextureImporterFormat.ASTC_8x8 : TextureImporterFormat.ASTC_6x6;     // cut-ins: large, flat colours, always in motion
                    ti.SetPlatformTextureSettings(ps);
                }
            ti.isReadable = false;
            if (assetPath.Replace('\\', '/').Contains("/Art/Font/"))
            {
                // the font atlas is 4 texels per font pixel: mipmaps + bilinear keep it sharp at any label size
                ti.mipmapEnabled = true;
                ti.filterMode = FilterMode.Bilinear;
            }
        }

        void OnPreprocessAudio()
        {
            if (!assetPath.Replace('\\', '/').Contains("/Resources/Audio/")) return;
            var ai = (AudioImporter)assetImporter;
            ai.forceToMono = true;
            var s = ai.defaultSampleSettings;
            bool music = assetPath.Contains("music_");
            s.loadType = music ? AudioClipLoadType.CompressedInMemory : AudioClipLoadType.DecompressOnLoad;
            s.compressionFormat = music ? AudioCompressionFormat.Vorbis : AudioCompressionFormat.ADPCM;
            s.quality = 0.6f;
            ai.defaultSampleSettings = s;
        }
    }
}
