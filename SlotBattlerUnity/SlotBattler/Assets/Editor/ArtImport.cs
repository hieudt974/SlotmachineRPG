using UnityEditor;
using UnityEngine;

namespace SB.EditorTools
{
    /// Pixel-art import settings for everything under Assets/Resources/Art and Audio.
    public class ArtImport : AssetPostprocessor
    {
        public override uint GetVersion() => 4;   // bump to force a re-import of all art with these settings

        void OnPreprocessTexture()
        {
            if (!assetPath.Replace('\\', '/').Contains("/Resources/Art/")) return;
            var ti = (TextureImporter)assetImporter;
            ti.textureType = TextureImporterType.Default;
            ti.textureShape = TextureImporterShape.Texture2D;
            ti.npotScale = TextureImporterNPOTScale.None;
            ti.mipmapEnabled = false;
            ti.filterMode = FilterMode.Point;
            ti.wrapMode = TextureWrapMode.Clamp;
            ti.alphaIsTransparency = true;
            ti.sRGBTexture = true;
            ti.textureCompression = TextureImporterCompression.Uncompressed;
            ti.maxTextureSize = 4096;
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
