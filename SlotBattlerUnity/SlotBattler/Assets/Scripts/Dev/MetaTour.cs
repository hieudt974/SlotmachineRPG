using System;
using System.Collections;
using System.Collections.Generic;
using UnityEngine;
using UnityEngine.EventSystems;
using UnityEngine.UI;

namespace SB
{
    /// Walks through the hero and summon screens by tapping the real buttons, checks the rules behind every tap and takes
    /// pictures. Part of AutoPlay: set SB_AUTOPLAY to an output folder and SB_AUTOPLAY_META=1 (or =summon for the summon only,
    /// =heroes for everything but the summon).
    public static class MetaTour
    {
        static string Mode => Environment.GetEnvironmentVariable("SB_AUTOPLAY_META");
        public static bool On => Mode == "1" || Mode == "summon" || Mode == "heroes";
        static AutoPlay bot;
        static int failed, passed;

        /// A player some days in: nine heroes, one still locked, a jackpot three summons away.
        public static void Profile(SaveData d)
        {
            d.campCleared = 4; d.gold = 48200; d.diamond = 3270; d.keySummon = 12; d.tokenUp = 86; d.tokenBreak = 4;
            d.medalTanker = 12; d.medalAttacker = 34; d.medalSupport = 22; d.summonSinceRare = 7;
            foreach (var f in new[] { "ftue_done", "tut_levelup", "tut_summon" }) d.flags.Add(f);
            foreach (var f in Meta.Features) d.flags.Add("unlock_" + f);
            foreach (var h in Db.Heroes) if (h.unlock <= 4) d.flags.Add("hero_" + h.id);
            d.loginLastClaim = Save.Today;
            d.heroes.Clear(); d.deck.Clear();
            void H(string id, int lv, int star, int souls) => d.heroes.Add(new HeroSave { id = id, level = lv, star = star, souls = souls });
            H("H_KNIGHT", 14, 3, 1); H("H_AXE", 13, 2, 0); H("H_BLADE", 14, 4, 2); H("H_BOW", 12, 2, 0); H("H_MAGE", 13, 3, 1);
            H("H_HOOK", 15, 3, 1); H("H_NECRO", 9, 0, 1); H("H_TINK", 8, 0, 0); H("H_HEAL", 10, 1, 2);
            foreach (var id in new[] { "H_KNIGHT", "H_AXE", "H_BLADE", "H_BOW", "H_MAGE" }) d.deck.Add(id);
        }

        static void Check(string what, bool ok, string more = "")
        {
            if (ok) passed++; else { failed++; AutoPlay.Errors++; }
            bot.Log((ok ? "PASS " : "FAIL ") + what + (more.Length > 0 ? "  (" + more + ")" : ""));
        }

        static Button Find(string text, string sprite = null, int nth = 0)
        {
            foreach (var b in Game.I.canvas.GetComponentsInChildren<Button>())
            {
                if (!b.isActiveAndEnabled) continue;
                if (sprite != null && (!b.image || !b.image.sprite || b.image.sprite.texture.name != sprite)) continue;
                if (text != null)
                {
                    bool hit = false;
                    foreach (var l in b.GetComponentsInChildren<PixelLabel>()) hit |= l.text == text;
                    if (!hit) continue;
                }
                if (nth-- == 0) return b;
            }
            return null;
        }

        /// A finger on the screen: the topmost widget at the middle of the button must be the button itself.
        static bool Tap(string what, Button b)
        {
            if (!b) { Check("tap " + what, false, "button not found"); return false; }
            var rt = (RectTransform)b.transform; var es = EventSystem.current;
            var data = new PointerEventData(es) { position = Game.I.cam.WorldToScreenPoint(rt.TransformPoint(rt.rect.center)) };
            var hits = new List<RaycastResult>();
            foreach (var g in Game.I.canvas.GetComponentsInChildren<GraphicRaycaster>()) g.Raycast(data, hits);
            var top = hits.Count > 0 ? hits[0].gameObject.GetComponentInParent<Button>() : null;
            if (top != b) { Check("tap " + what, false, "covered by " + (hits.Count > 0 ? hits[0].gameObject.name : "nothing hit") + " at " + data.position); return false; }
            ExecuteEvents.Execute(b.gameObject, data, ExecuteEvents.pointerDownHandler);
            ExecuteEvents.Execute(b.gameObject, data, ExecuteEvents.pointerUpHandler);
            ExecuteEvents.Execute(b.gameObject, data, ExecuteEvents.pointerClickHandler);
            return true;
        }

        /// Main-thread time of one redraw of everything that moves on the screen (it happens 30 times a second).
        static void Cost(string what)
        {
            var all = UnityEngine.Object.FindObjectsByType<PxCanvas>(FindObjectsSortMode.None); const int N = 40;
            Canvas.ForceUpdateCanvases();
            var w = System.Diagnostics.Stopwatch.StartNew(); long mem = GC.GetTotalMemory(true);
            double paint = 0;
            for (int i = 0; i < N; i++) { double t0 = w.Elapsed.TotalMilliseconds; foreach (var c in all) c.Redraw(); paint += w.Elapsed.TotalMilliseconds - t0; Canvas.ForceUpdateCanvases(); }
            double ms = w.Elapsed.TotalMilliseconds / N; int layers = 0, verts = 0;
            foreach (var c in all) foreach (var l in c.GetComponentsInChildren<PxLayer>()) { layers++; verts += l.verts.Count; }
            bot.Log("cost " + what + ": " + ms.ToString("0.00") + " ms per redraw (" + (paint / N).ToString("0.00") + " painting), " + layers + " layers, " + verts + " vertices, garbage about " + Mathf.Max(0, (GC.GetTotalMemory(false) - mem) / N / 1024) + " KB");
        }

        static WaitForSecondsRealtime Wait(float s) => new WaitForSecondsRealtime(s);
        static Popup Top => Popup.open.Count > 0 ? Popup.open[Popup.open.Count - 1] : null;
        static bool Showing => Top != null && Top.root && Top.root.GetComponent<SummonResultPopup>();

        public static IEnumerator Run(AutoPlay b, Action<string> finish)
        {
            bot = b; failed = passed = 0;
            while (!Game.I.home) yield return null;
            var home = Game.I.home;
            yield return Wait(0.8f);
            if (Mode == "summon") { yield return Summons(home); End(finish); yield break; }

            yield return Rewards(home);

            // ---------------- hero list ----------------
            Tap("Heroes tab", home.TabButton(HomeScreen.TabHeroes));
            yield return Wait(0.12f); bot.Shot("heroes_enter");
            yield return Wait(1f); bot.Shot("heroes"); Cost("hero list");
            yield return Wait(2f); bot.Shot("heroes_next_panel");
            int rested = Db.Heroes.Count - Save.D.deck.Count;
            Check("a card for every hero outside the team", Cards().Count == rested, Cards().Count + " cards");
            Check("no team hero in the list", Card("Rowan") == null && Card("Nyx") == null && Card("Bo") != null);
            Tap("Support tab", Find(null, "btn_grey", 2)); yield return Wait(0.15f);
            int sup = 0; foreach (var h in Db.Heroes) if (h.role == Role.Support && !Meta.InTeam(h.id)) sup++;
            Check("Support filter", Cards().Count == sup, Cards().Count + " of " + sup); bot.Shot("heroes_support");
            Tap("All tab", Find("All")); yield return Wait(0.15f);
            Check("filter off again", Cards().Count == rested);
            Tap("locked card", Card("Jinx")); yield return Wait(0.2f);
            Check("a locked hero does not open", Popup.open.Count == 0);
            var reels = Hots(null, "teamReel");
            Check("five team reels", reels.Count == 5, reels.Count.ToString());
            if (reels.Count != 5) { End(finish); yield break; }
            Tap("reel 5", reels[4]);
            yield return Wait(0.5f);
            Check("one tap opens the hero", Popup.open.Count == 1); bot.Shot("detail_from_panel");
            Tap("close detail", First(Top, "btn_red")); yield return Wait(0.1f);
            Check("detail closed", Popup.open.Count == 0);

            // ---------------- hero detail ----------------
            Tap("Nyx reel", reels[2]); yield return Wait(0.6f); bot.Shot("detail"); Cost("hero detail");
            var nyx = Save.GetHero("H_BLADE"); int lv = nyx.level, star = nyx.star; long gold = Save.D.gold; int books = Save.D.tokenUp;
            Tap("RANK UP", Find("RANK UP")); yield return Wait(0.3f); bot.Shot("detail_rank_up");
            Check("rank up", nyx.level == lv + 1 && Save.D.gold == gold - Db.LevelGold(lv) && Save.D.tokenUp == books - Db.LevelToken(lv), "rank " + nyx.level + ", gold " + Save.D.gold);
            yield return Wait(1.6f);
            int souls = nyx.souls, medals = Save.D.medalAttacker;
            Tap("STAR UP", Find("STAR UP"));
            yield return Wait(0.62f); bot.Shot("detail_star_flying"); yield return Wait(0.6f); bot.Shot("detail_star_up");
            Check("star up", nyx.star == star + 1 && nyx.souls == souls - Db.EvolveSoul(star + 1) && Save.D.medalAttacker == medals - Db.EvolveMedal(star + 1), "star " + nyx.star);
            yield return Wait(2f);
            var forms = Hots(Top); Check("four forms", forms.Count == 4, forms.Count + ""); if (forms.Count == 4) Tap("form 4", forms[3]);
            yield return Wait(1f); bot.Shot("detail_form4");
            Tap("another skill", All(Top, "btn_grey").Find(x => ((RectTransform)x.transform).sizeDelta == new Vector2(138, 129))); yield return Wait(0.2f);
            Tap("next hero", Find(">")); yield return Wait(0.4f); bot.Shot("detail_next");
            foreach (var h in Db.Heroes)
            {   // every hero has to fit
                if (Save.GetHero(h.id) == null) continue;
                Popup.CloseAll(); HeroDetailPopup.Show(home, h.id); yield return Wait(0.35f); bot.Shot("sheet_" + h.name);
            }
            Popup.CloseAll(); HeroDetailPopup.Show(home, "H_HOOK"); yield return Wait(0.4f);

            // ---------------- change team ----------------
            Tap("+ TEAM", Find("+ TEAM")); yield return Wait(0.4f);
            Check("change team opens with that hero", TeamPage.IsOpen && TeamPage.InId == "H_HOOK" && Popup.open.Count == 0); bot.Shot("team"); Cost("change team");
            Tap("reel 5", Hots()[4]); yield return Wait(0.15f); Check("reel picks who rests", TeamPage.OutSlot == 4);
            Tap("Mira card", Card("Mira")); yield return Wait(0.15f); Check("card picks who comes in", TeamPage.InId == "H_HEAL"); bot.Shot("team_picked");
            Check("no team hero in the change team list", Cards().Count == Db.Heroes.Count - Save.D.deck.Count && Card("Fern") == null);
            Tap("reel 4", Hots()[3]); yield return Wait(0.15f); Check("another reel picks who rests", TeamPage.OutSlot == 3);
            Tap("SWAP", Find("SWAP")); yield return Wait(0.25f); bot.Shot("team_swap_spin");
            Check("swap", Save.D.deck[3] == "H_HEAL" && !Meta.InTeam("H_BOW") && Save.D.deck.Count == 5, string.Join(",", Save.D.deck));
            yield return Wait(0.6f); bot.Shot("team_swap_burst"); yield return Wait(1.1f); bot.Shot("team_swap_after");
            Check("the list follows the swap", Card("Fern") != null && Card("Mira") == null);
            Tap("Tanker tab", Find(null, "btn_grey", 0)); yield return Wait(0.2f); bot.Shot("team_no_tanker"); Check("no tanker outside the team", Cards().Count == 0);
            Tap("All tab", Find("All")); yield return Wait(0.15f);
            Check("the one who left can come back", TeamPage.InId == "H_BOW");
            Tap("Heroes tab again", home.TabButton(HomeScreen.TabHeroes)); yield return Wait(0.3f);
            Check("back on the list", !TeamPage.IsOpen && Hots(null, "teamReel").Count == 5);
            Tap("CHANGE TEAM", Find("CHANGE TEAM")); yield return Wait(0.2f); Check("change team button", TeamPage.IsOpen);
            Tap("close change team", Find(null, "btn_red")); yield return Wait(0.2f); Check("closed", !TeamPage.IsOpen);

            if (Mode != "heroes") yield return Summons(home);

            // ---------------- the first visit is guided ----------------
            Save.D.gold = 5000; Save.D.tokenUp = 20; Save.D.keySummon = 1; Save.D.flags.Remove("tut_levelup"); Save.D.flags.Remove("tut_summon");
            Game.I.ShowHome(); yield return Wait(1.2f); home = Game.I.home;
            for (int i = 0; i < 9; i++)
            {
                var o = UnityEngine.Object.FindFirstObjectByType<TutorialOverlay>();
                if (!o || !o.target) { yield return Wait(0.4f); if (Popup.open.Count > 0) Popup.CloseAll(); continue; }
                bot.Shot("guide_" + home.tutStep); Tap("guide " + home.tutStep, o.target.GetComponent<Button>()); yield return Wait(0.5f);
            }
            Check("guided rank up and summon done", Save.HasFlag("tut_levelup") && Save.HasFlag("tut_summon"));
            End(finish);
        }

        /// Star chests go camp by camp, and what was claimed flies to the bars.
        static IEnumerator Rewards(HomeScreen home)
        {
            string Title() => Top != null && Top.title ? Top.title.text : "none";
            Check("page on camp 5, chests of camp 1", home.viewCamp == 5 && Meta.RewardCamp() == 1, "page " + home.viewCamp + ", chests " + Meta.RewardCamp());
            for (int star = 1; star <= 3; star++)
            {
                if (star == 1) { Tap("Rewards", Find("Rewards")); yield return Wait(0.4f); bot.Shot("rewards_camp1"); }
                Check("chests of camp 1 before chest " + star, Title() == "CAMP 1 REWARDS", Title());
                string gold = home.GoldShown, diamond = home.DiamondShown;
                Tap("CLAIM! " + star, Find("CLAIM!")); yield return Wait(0.8f); if (star == 1) bot.Shot("rewards_popup");
                Check("counters wait for the icons", Meta.ChestClaimed(1, star) && home.GoldShown == gold && home.DiamondShown == diamond);
                Tap("GREAT!", Find("GREAT!"));
                foreach (float w in new[] { 0.2f, 0.25f, 0.25f, 0.2f }) { yield return Wait(w); bot.Shot("fly_chest" + star); }
                yield return Wait(1.2f);
                Check("counters caught up", home.flights.Count == 0 && home.GoldShown == UI.Num(Save.D.gold) && home.DiamondShown == UI.Num(Save.D.diamond), home.GoldShown + " " + home.DiamondShown);
            }
            Check("all three claimed: camp 2 is next", Title() == "CAMP 2 REWARDS" && Meta.RewardCamp() == 2, Title()); bot.Shot("rewards_camp2");
            Tap("CLAIM! camp 2", Find("CLAIM!")); yield return Wait(0.3f);
            Popup.CloseAll(); yield return Wait(0.3f);      // the popup vanishes without its button
            Check("no counter stays behind", home.flights.Count == 0 && home.GoldShown == UI.Num(Save.D.gold));
            for (int c = 2; c <= 4; c++) for (int s = 1; s <= 3; s++) Meta.ClaimChest(c, s);
            yield return Wait(0.2f);
            Tap("Rewards", Find("Rewards")); yield return Wait(0.4f);
            Check("the camp being played comes last", Title() == "CAMP 5 REWARDS" && !Find("CLAIM!"), Title()); bot.Shot("rewards_camp5");
            Popup.CloseAll();
            Tap("Quests tab", home.TabButton(HomeScreen.TabQuests)); home.SetQuestTab(1); yield return Wait(0.3f);
            string was = home.DiamondShown;
            Tap("CLAIM quest", Find("CLAIM")); yield return Wait(0.1f); Check("quest: counter waits", home.DiamondShown == was && UI.Num(Save.D.diamond) != was);
            yield return Wait(0.35f); bot.Shot("fly_quest"); yield return Wait(1.4f);
            Check("quest: counter caught up", home.DiamondShown == UI.Num(Save.D.diamond));
            // back to the purse the checks below were written for
            var fresh = new SaveData(); Profile(fresh);
            Save.D.gold = fresh.gold; Save.D.diamond = fresh.diamond; Save.D.keySummon = fresh.keySummon; Save.D.tokenUp = fresh.tokenUp; Save.D.tokenBreak = fresh.tokenBreak;
            Save.D.medalTanker = fresh.medalTanker; Save.D.medalAttacker = fresh.medalAttacker; Save.D.medalSupport = fresh.medalSupport;
            home.Refresh();
        }

        static void End(Action<string> finish)
        {
            bot.Log("meta tour: " + passed + " passed, " + failed + " failed");
            finish("meta tour done");
        }

        static IEnumerator Summons(HomeScreen home)
        {
            // ---------------- summon ----------------
            Tap("Summon tab", home.TabButton(HomeScreen.TabSummon)); yield return Wait(0.5f); bot.Shot("summon"); Cost("summon");
            int keys = Save.D.keySummon, all = Souls();
            Tap("SUMMON x1", Find("SUMMON x1"));
            Check("one key spent", Save.D.keySummon == keys - 1); Check("souls granted", Souls() > all, all + " -> " + Souls());
            Check("the show is on", Showing);
            yield return Wait(0.25f); bot.Shot("pull_key"); yield return Wait(0.5f); bot.Shot("pull_spin");
            Tap("SKIP", Find("SKIP")); yield return Wait(1.4f); bot.Shot("pull_result");
            keys = Save.D.keySummon;
            Tap("AGAIN", Find("AGAIN")); yield return Wait(0.3f); Check("again starts a new summon", Save.D.keySummon == keys - 1 && Showing);
            Popup.CloseAll(); yield return Wait(0.2f);
            // summon after summon: the machine has to be there on every pull and on the page afterwards (look at the pictures)
            Save.D.keySummon = 9; home.Refresh(); yield return Wait(0.2f);
            for (int i = 0; i < 3; i++)
            {
                Tap("SUMMON x1 round " + i, Find("SUMMON x1")); yield return Wait(0.9f); bot.Shot("round" + i + "_spin");
                Tap("SKIP", Find("SKIP")); yield return Wait(1.6f); bot.Shot("round" + i + "_result");
                Tap("AGAIN", Find("AGAIN")); yield return Wait(0.9f); bot.Shot("round" + i + "_again_spin");
                Tap("SKIP", Find("SKIP")); yield return Wait(1.6f);
                Tap("OK", Find("OK")); yield return Wait(0.3f); bot.Shot("round" + i + "_page");
            }

            // each tier, picture by picture
            foreach (int n in new[] { 1, 2, 4 })
            {
                var k = SummonTier.Of(n); string id = n == 1 ? "H_KNIGHT" : n == 2 ? "H_HOOK" : "H_BLADE";
                SummonResultPopup.Show(home, new List<SummonResult> { new SummonResult { hero = Db.Hero(id), souls = n } }, 9);
                float t0 = PxCanvas.Now, white = k.s3 + 1.15f;
                // a plain result follows the reels at once, the jackpot keeps its light show
                var at = n == 4 ? new List<float> { k.s2 + 1.2f, k.s3 + 0.06f, k.s3 + 0.85f, white + 0.8f, white + 1.2f, white + 1.52f, white + 1.95f, white + 3.2f }
                    : new List<float> { k.s3 + 0.06f, k.s3 + 0.4f, k.s3 + 0.48f, k.s3 + 0.7f, k.s3 + 1.7f };
                foreach (float a in at) { while (PxCanvas.Now - t0 < a) yield return null; bot.Shot("tier_" + k.key + "_" + a.ToString("0.00").Replace('.', '_')); }
                Cost("result " + k.key);
                Popup.CloseAll(); yield return Wait(0.1f);
            }

            // ---------------- ten at once ----------------
            Save.D.keySummon = 7; Save.D.diamond = 1000; Save.D.summonSinceRare = 7; home.Refresh(); yield return Wait(0.2f); bot.Shot("summon_mixed_price");
            Tap("SUMMON x10", Find("SUMMON x10"));
            Check("7 keys + 900 diamonds", Save.D.keySummon == 0 && Save.D.diamond == 100, Save.D.keySummon + " keys, " + Save.D.diamond + " diamonds");
            float s0 = PxCanvas.Now;
            foreach (float a in new[] { 1.95f, 2.6f, 3.6f, 5.5f, 8.4f, 11.2f }) { while (PxCanvas.Now - s0 < a) yield return null; bot.Shot("ten_" + a.ToString("0.0").Replace('.', '_')); }
            while (PxCanvas.Now - s0 < 13.4f) yield return null; bot.Shot("ten_result"); Cost("ten");
            Tap("OK", Find("OK")); yield return Wait(0.2f); Check("ten closed", Popup.open.Count == 0);
            Tap("SUMMON x10 without money", Find("SUMMON x10")); yield return Wait(0.2f);
            Check("too expensive: nothing happens", Popup.open.Count == 0 && Save.D.diamond == 100); bot.Shot("summon_refused");
            Check("one jackpot in ten", Save.D.summonSinceRare == 7, "since the last: " + Save.D.summonSinceRare);
        }

        static int Souls() { int n = 0; foreach (var h in Save.D.heroes) n += h.souls; return n; }
        static List<Button> Hots(Popup p = null, string buttonName = "hot")
        {
            var r = new List<Button>();
            foreach (var b in (p != null ? p.root : Game.I.screenLayer).GetComponentsInChildren<Button>()) if (b.name == buttonName) r.Add(b);
            return r;
        }
        static List<Button> Cards()
        {
            var r = new List<Button>();
            foreach (var s in Game.I.screenLayer.GetComponentsInChildren<ScrollRect>()) r.AddRange(s.content.GetComponentsInChildren<Button>());
            return r;
        }
        static Button Card(string hero) => Cards().Find(b => { foreach (var l in b.GetComponentsInChildren<PixelLabel>()) if (l.text == hero) return true; return false; });
        static List<Button> All(Popup p, string sprite)
        {
            var r = new List<Button>();
            if (p != null) foreach (var b in p.panel.GetComponentsInChildren<Button>()) if (b.image && b.image.sprite && b.image.sprite.texture.name == sprite) r.Add(b);
            return r;
        }
        static Button First(Popup p, string sprite) { var l = All(p, sprite); return l.Count > 0 ? l[0] : null; }
    }
}
