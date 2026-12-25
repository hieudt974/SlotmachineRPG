using System.Collections.Generic;
using UnityEngine;
using UnityEngine.UI;

namespace SB
{
    /// Opt-in skin. Shared controls fall back to their original sprites outside these roots.
    public sealed class FieldSkin : MonoBehaviour
    {
        public static bool Applies(Transform parent) => parent && parent.GetComponentInParent<FieldSkin>(true);
        public static bool InRun => Game.I && Game.I.run;
        public static bool InCamp => Game.I && Game.I.home && CampTab(Game.I.home.tab);
        public static bool CampTab(int tab) => tab == HomeScreen.TabCampaign || tab == HomeScreen.TabQuests;

        public static Sprite Panel(string name)
        {
            string key = "Field/" + name;
            if (!Art.Has("UI/" + key)) return Art.UI(name);
            int border = name == "bar_bg" ? 8 : name.StartsWith("slot_") || name == "badge_red" ? 0 : 12;
            return Art.UI(key, border);
        }

        public static Sprite Icon(string name) =>
            Art.Has("Icons/Field/" + name) ? Art.Icon("Field/" + name) : Art.Icon(name);

        // The home frame persists between tabs. Keep the original references, including any
        // custom art used by the other pages, and only swap the fixed header/footer images.
        public sealed class Frame
        {
            readonly List<(Image image, Sprite original, Sprite field)> pairs = new List<(Image, Sprite, Sprite)>();

            public void Track(Image image, Sprite field) => pairs.Add((image, image.sprite, field));

            public void TrackHeader(Transform header)
            {
                foreach (var image in header.GetComponentsInChildren<Image>(true))
                {
                    if (!image.sprite) continue;
                    string name = image.sprite.texture.name;
                    if (image.type == Image.Type.Sliced && Art.Has("UI/Field/" + name)) Track(image, Panel(name));
                    else if (Art.Has("Icons/Field/" + name)) Track(image, Icon(name));
                }
            }

            public void Show(bool field)
            {
                foreach (var pair in pairs)
                    if (pair.image) pair.image.sprite = field ? pair.field : pair.original;
            }
        }
    }
}
