using System;
using System.IO;
using UnityEngine;
using UnityEngine.UI;
using Object = UnityEngine.Object;

namespace SB.EditorTools
{
    public static class MarchReview
    {
        public static void Run()
        {
            if (!Application.isBatchMode) throw new InvalidOperationException("Batch mode only");
            Save.persist = false;
            Save.D = Save.NewGame();
            foreach (var camp in Db.Camps)
            {
                Save.D.campBestWave.Add(camp.waves / 2);
                Save.D.campChestMask.Add(0);
            }
            foreach (var texture in Resources.LoadAll<Texture2D>("Art/Home/Walk"))
                if (texture.width != 3456 || texture.height != 288) throw new Exception(texture.name);
            if (Resources.LoadAll<Texture2D>("Art/Home/Walk").Length != 40) throw new Exception("Walk count");
            var cam = new GameObject("camera").AddComponent<Camera>();
            var rt = new RenderTexture(540,960,24);
            cam.targetTexture = rt;
            cam.orthographic = true;
            cam.clearFlags = CameraClearFlags.SolidColor;
            var canvas = new GameObject("canvas",typeof(Canvas)).GetComponent<Canvas>();
            canvas.renderMode = RenderMode.ScreenSpaceCamera;
            canvas.worldCamera = cam;
            canvas.scaleFactor = .5f;
            var host = new GameObject("host",typeof(RectTransform));
            host.SetActive(false);
            var home = host.AddComponent<HomeScreen>();
            var path = Path.GetFullPath("Logs");
            for (int i=1;i<=7;i++)
            {
                Save.D.campCleared = i-1;
                home.viewCamp = i;
                if (!Art.Has("Home/March/"+Db.Camp(i).theme)) throw new Exception("atlas "+i);
                var page = UI.Rect(canvas.transform,"page").TC(0,150,1080,1570);
                CampaignPage.Build(home,page,1080,1570);
                var terrain = page.GetComponentInChildren<HomeMarch>();
                if (home.viewCamp != i || !terrain) throw new Exception("Campaign " + i);
                var img = new Texture2D(540,960,TextureFormat.RGB24,false);
                byte[] Render(double time)
                {
                    terrain.Sample(time);
                    Canvas.ForceUpdateCanvases();
                    cam.Render();
                    RenderTexture.active = rt;
                    img.ReadPixels(new Rect(0,0,540,960),0,0);
                    img.Apply();
                    return img.EncodeToPNG();
                }
                var start = Render(0);
                if (System.Linq.Enumerable.SequenceEqual(start,Render(1)))
                    throw new Exception("Stationary terrain in campaign " + i);
                if (!System.Linq.Enumerable.SequenceEqual(start,Render(768.0 / 32.5)))
                    throw new Exception("Terrain loop failed in campaign " + i);
                File.WriteAllBytes(Path.Combine(path,"MarchUnity"+i+".png"),Render(i * 1.4));
                Object.DestroyImmediate(img);
                Object.DestroyImmediate(page.gameObject);
            }
            Debug.Log("March review passed");
        }
    }
}
