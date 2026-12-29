using System;
using System.Collections;
using System.Collections.Generic;
using System.Linq;
using UnityEngine;
using UnityEngine.EventSystems;
using UnityEngine.UI;

namespace SB
{
    /// Walks through the hero and summon screens by tapping the real buttons, checks the rules behind every tap and takes
    /// pictures. Part of AutoPlay: set SB_AUTOPLAY to an output folder and SB_AUTOPLAY_META=1 (or =heroes, =summon, =quests, =guide, =replay, =home, =views, =upgrade, =cutins, =shop, =small, =battletest for one part).
    public static class MetaTour
    {
        static string Mode => Environment.GetEnvironmentVariable("SB_AUTOPLAY_META");
        public static bool On => Mode == "1" || Mode == "heroes" || Mode == "summon" || Mode == "quests" || Mode == "guide" || Mode == "rewards" || Mode == "replay" || Mode == "home" || Mode == "views" || Mode == "upgrade" || Mode == "cutins" || Mode == "shop" || Mode == "small" || Mode == "battletest";
        static AutoPlay bot;
        static int failed, passed, pressed;      // pressed: buttons that shrank around their middle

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
            H("H_KNIGHT", 14, 3, 2); H("H_AXE", 13, 2, 0); H("H_BLADE", 14, 4, 9); H("H_BOW", 12, 2, 4); H("H_MAGE", 13, 3, 6);
            H("H_HOOK", 15, 3, 5); H("H_NECRO", 9, 0, 3); H("H_TINK", 8, 0, 0); H("H_HEAL", 10, 1, 4);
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

        /// Opens a tab of the hero detail, unless it is open.
        static void HeroTab(string name) => Tap("tab " + name, Named("tab " + name));
        static Button Named(string name) { foreach (var b in Game.I.canvas.GetComponentsInChildren<Button>()) if (b.name == name && (Top == null || b.transform.IsChildOf(Top.root))) return b; return null; }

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
            Vector3 mid = rt.TransformPoint(rt.rect.center);
            ExecuteEvents.Execute(b.gameObject, data, ExecuteEvents.pointerDownHandler);
            float slid = Game.I.canvasRT.InverseTransformVector(rt.TransformPoint(rt.rect.center) - mid).magnitude;
            if (slid > 0.5f) Check(what + " shrinks around its middle", false, "it moved by " + slid);
            else if (rt.localScale.x < 1f) pressed++;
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
            if (Mode == "quests") { yield return Quests(home); yield return HomeRewards(); End(finish); yield break; }
            if (Mode == "rewards") { yield return Rewards(home); yield return Quests(home); yield return HomeRewards(); End(finish); yield break; }
            if (Mode == "shop") { yield return Shop(home); End(finish); yield break; }
            if (Mode == "small") { yield return Small(home); End(finish); yield break; }
            if (Mode == "battletest") { yield return BattleTest(home); End(finish); yield break; }
            if (Mode == "views") { yield return Views(home); End(finish); yield break; }
            if (Mode == "cutins") { yield return CutIns(); End(finish); yield break; }
            if (Mode == "upgrade") { yield return Upgrades(home); End(finish); yield break; }
            if (Mode == "home") { yield return Home(home); End(finish); yield break; }
            if (Mode == "replay") { yield return Replay(home); End(finish); yield break; }
            if (Mode == "guide") { yield return Guide(); End(finish); yield break; }
            if (Mode == "summon") { yield return Summons(home); End(finish); yield break; }

            if (Mode != "heroes") yield return Rewards(home);

            // ---------------- hero list ----------------
            Tap("Heroes tab", home.TabButton(HomeScreen.TabHeroes));
            yield return Wait(0.12f); bot.Shot("heroes_enter");
            yield return Wait(1f); bot.Shot("heroes"); Cost("hero list");
            yield return Wait(2f); bot.Shot("heroes_next_panel");
            int rested = Db.Heroes.Count - Save.D.deck.Count;
            Check("a card for every hero outside the team", Cards().Count == rested && NoTeamCards(), Cards().Count + " cards");
            Tap("Support filter", Named("filter Support")); yield return Wait(0.15f);
            int sup = 0; foreach (var h in Db.Heroes) if (h.role == Role.Support && !Meta.InTeam(h.id)) sup++;
            Check("Support filter", Cards().Count == sup && Cards("soon ").Count == 0, Cards().Count + " of " + sup); bot.Shot("heroes_support");
            Tap("Tanker filter", Named("filter Tanker")); yield return Wait(0.15f); bot.Shot("heroes_tanker");
            Check("a role with nobody resting is empty", Cards().Count == 0, Cards().Count + " cards");
            Tap("All filter", Named("filter All")); yield return Wait(0.15f);
            Check("filter off again", Cards().Count == rested);
            Check("shadows of the heroes to come", Cards("soon ").Count == HeroCard.SoonCount, Cards("soon ").Count + " cards");
            Tap("a shadow", Cards("soon ")[0]); yield return Wait(0.1f); Check("a shadow does not open", Popup.open.Count == 0);
            Check("reserves with enough Shards for a star have a dot", Db.Heroes.All(h => !Card(h.name) || (Card(h.name).GetComponentsInChildren<Image>().Any(i => i.name == "dot") == (Save.GetHero(h.id) != null && Meta.EvolveBlock(Save.GetHero(h.id)) == null))));
            Tap("locked card", Card("Jinx")); yield return Wait(0.2f);
            Check("a locked hero does not open", Popup.open.Count == 0);
            var reels = Hots(null, "teamReel");
            Check("five team reels", reels.Count == 5, reels.Count.ToString());
            if (reels.Count != 5) { End(finish); yield break; }
            for (int i = 0; i < 5; i++)
            {
                bool up = false; foreach (var m in reels[i].GetComponentsInChildren<MetaBobber>()) up |= m.name == "arrow_up";
                Check("upgrade arrow on reel " + (i + 1), up == HeroesPage.Upgradable(Save.GetHero(Save.D.deck[i])), up ? "arrow" : "no arrow");
            }
            Tap("reel 5", reels[4]);
            yield return Wait(0.5f);
            Check("one tap opens the hero", Popup.open.Count == 1); bot.Shot("detail_from_panel");
            Tap("back from detail", Named("back")); yield return Wait(0.1f);
            Check("detail closed", Popup.open.Count == 0);

            // ---------------- hero detail ----------------
            Tap("Nyx reel", Hots(null, "teamReel")[2]); yield return Wait(0.6f); bot.Shot("detail"); Cost("hero detail");
            var nyx = Save.GetHero("H_BLADE"); int lv = nyx.level, star = nyx.star; long gold = Save.D.gold; int books = Save.D.tokenUp, teamWas = Meta.TeamCp();
            Tap("RANK UP", Find("RANK UP")); yield return Wait(0.3f); bot.Shot("detail_rank_up");
            Check("rank up", nyx.level == lv + 1 && Save.D.gold == gold - Db.LevelGold(lv) && Save.D.tokenUp == books - Db.LevelToken(lv), "rank " + nyx.level + ", gold " + Save.D.gold);
            Check("the bubble shows the power of the team", PowerBubble.I && PowerBubble.I.Power == Meta.TeamCp() && PowerBubble.I.Change == Meta.TeamCp() - teamWas, PowerBubble.I ? PowerBubble.I.Power + ", " + PowerBubble.I.Change : "no bubble");
            float bubbleAt = PowerBubble.I ? PowerBubble.I.Y : 0f;
            yield return Wait(0.5f); bot.Shot("detail_rank_up_bubble"); Tap("RANK UP again", Find("RANK UP")); yield return Wait(0.8f); bot.Shot("detail_rank_up_twice");
            Check("a second rank up adds to the same bubble", PowerBubble.I && PowerBubble.I.Change == Meta.TeamCp() - teamWas, PowerBubble.I ? "+" + PowerBubble.I.Change : "no bubble");
            yield return Wait(2f); Check("the bubble is gone", !PowerBubble.I); teamWas = Meta.TeamCp();
            int souls = nyx.souls, medals = Save.D.medalAttacker;
            string ShardText() { foreach (var l in Top.root.GetComponentsInChildren<PixelLabel>()) if (l.transform.parent.name == "shard_bar") return l.text; return ""; }
            HeroTab("Star Up"); yield return Wait(0.3f); bot.Shot("detail_star_tab");
            Check("the star page shows the Shards", ShardText() == souls + "/" + Db.EvolveSoul(star + 1), ShardText());
            Tap("STAR UP", Find("STAR UP"));
            yield return Wait(0.62f); bot.Shot("detail_star_flying"); yield return Wait(0.6f); bot.Shot("detail_star_up");
            var show = Top.root.GetComponentInChildren<StarUpShow>(); Check("star up show", show);
            for (int i = 0; i < 2 && show; i++) { show.Tap(); yield return Wait(0.5f); }      // to the numbers, then back
            Check("star up", nyx.star == star + 1 && nyx.souls == souls - Db.EvolveSoul(star + 1) && Save.D.medalAttacker == medals - Db.EvolveMedal(star + 1), "star " + nyx.star);
            Check("a star up shows the bubble after its show", PowerBubble.I && PowerBubble.I.Change == Meta.TeamCp() - teamWas && Meta.TeamCp() > teamWas && PowerBubble.I.Y == bubbleAt); bot.Shot("detail_star_bubble");
            yield return Wait(2.4f);
            HeroTab("Skills"); yield return Wait(0.3f); bot.Shot("detail_skills");
            Tap("form 4", Named("form 4")); yield return Wait(1f); bot.Shot("detail_form4");
            string About() => Top.root.GetComponentsInChildren<Image>().First(x => x.name == "about").GetComponentInChildren<PixelLabel>().text;
            var def = Db.Hero("H_BLADE"); Check("a look explains its first skill", About() == def.skills[2][0].name, About());
            Tap("a skill", Named("skill " + def.skills[0][1].id)); yield return Wait(0.3f); Check("a skill is explained", About() == def.skills[0][1].name, About());
            Tap("the trait", Named("skill ")); yield return Wait(0.3f); Check("the trait is explained", About() == def.traitName, About());
            HeroTab("Rank Up"); yield return Wait(0.3f);
            Tap("next hero", Named("next")); yield return Wait(0.4f); bot.Shot("detail_next");
            foreach (var h in Db.Heroes)
            {   // every hero has to fit
                if (Save.GetHero(h.id) == null) continue;
                Popup.CloseAll(); HeroDetailPopup.Show(home, h.id); yield return Wait(0.35f); bot.Shot("sheet_" + h.name);
                HeroTab("Star Up"); yield return Wait(0.2f); bot.Shot("star_" + h.name); HeroTab("Skills"); yield return Wait(0.2f);
                for (int f = 1; f <= Db.MaxForm; f++) { Tap(h.name + " form " + f, Named("form " + f)); yield return Wait(0.9f); bot.Shot("form_" + h.name + "_" + f); }      // feet in the middle of the pedestal
            }
            Popup.CloseAll(); HeroDetailPopup.Show(home, "H_HOOK"); yield return Wait(0.4f);
            int alone = Save.GetHero("H_HOOK").level; Tap("RANK UP of a reserve", Find("RANK UP")); yield return Wait(0.3f);
            Check("no bubble for a hero outside the team", Save.GetHero("H_HOOK").level == alone + 1 && !PowerBubble.I); yield return Wait(1.2f);

            // ---------------- change team ----------------
            Tap("Deploy", Find("Deploy")); yield return Wait(0.4f);
            Check("change team opens with that hero", TeamPage.IsOpen && TeamPage.InId == "H_HOOK" && Popup.open.Count == 0); bot.Shot("team"); Cost("change team");
            Tap("back to the hero", Named("back")); yield return Wait(0.3f);
            Check("back returns to the hero", !TeamPage.IsOpen && Popup.open.Count == 1); bot.Shot("team_back");
            Tap("Deploy again", Find("Deploy")); yield return Wait(0.3f);
            Tap("reel 5", Hots(null, "teamReel")[4]); yield return Wait(0.15f); Check("reel picks who rests", TeamPage.OutSlot == 4);
            Tap("Mira card", Card("Mira")); yield return Wait(0.15f); Check("card picks who comes in", TeamPage.InId == "H_HEAL"); bot.Shot("team_picked");
            Check("no team heroes among the cards", NoTeamCards());
            Tap("reel 4", Hots(null, "teamReel")[3]); yield return Wait(0.15f); Check("another reel picks who rests", TeamPage.OutSlot == 3);
            int swapWas = Meta.TeamCp(); Tap("SWAP", Find("SWAP")); yield return Wait(0.25f); bot.Shot("team_swap_spin");
            Check("swap", Save.D.deck[3] == "H_HEAL" && !Meta.InTeam("H_BOW") && Save.D.deck.Count == 5, string.Join(",", Save.D.deck));
            yield return Wait(0.7f); bot.Shot("team_swap_burst"); yield return Wait(0.8f); bot.Shot("team_swap_bubble");
            Check("the bubble shows what the swap did, in the same place", PowerBubble.I && PowerBubble.I.Change == Meta.TeamCp() - swapWas && PowerBubble.I.Y == bubbleAt, swapWas + " to " + Meta.TeamCp()); yield return Wait(1.6f); bot.Shot("team_swap_after");
            Check("the one who left can come back", TeamPage.InId == "H_BOW" && Card("Fern") && NoTeamCards());
            Tap("back from change team", Named("back")); yield return Wait(0.3f);
            Tap("back from the hero", Named("back")); yield return Wait(0.3f);
            Check("back on the list", !TeamPage.IsOpen && Hots(null, "teamReel").Count == 5);
            Tap("Change", Find("Change")); yield return Wait(0.2f); Check("change team button", TeamPage.IsOpen);
            Tap("back to the list", Named("back")); yield return Wait(0.2f); Check("closed", !TeamPage.IsOpen && Popup.open.Count == 0);

            yield return Phones(home);

            if (Mode != "heroes")
            {
                yield return Quests(home);
                yield return HomeRewards(); home = Game.I.home;
                yield return Summons(home);
            }

            yield return Guide();
            End(finish);
        }

        /// Rank up and star up picture by picture (30 a second), then the special cases: new look, first gold star, first platinum star, tall and short phones.
        static IEnumerator Upgrades(HomeScreen home)
        {
            Save.D.gold = 900000; Save.D.tokenUp = 900; Save.D.tokenBreak = 900; Save.D.medalTanker = Save.D.medalAttacker = Save.D.medalSupport = 900;
            foreach (var h in Save.D.heroes) h.souls = 50;
            IEnumerator Film(string name, float sec, float every)
            {
                float t = 0f, next = 0f; int step = Mathf.RoundToInt(1f / 30f / Tw.Step);
                while (t < sec)
                {
                    for (int i = 0; i < step; i++) { yield return null; t += Tw.Step; }
                    if (t >= next) { bot.Shot(name + "_" + Mathf.RoundToInt(t * 1000f).ToString("0000")); next += every; }
                }
            }
            StarUpShow Show() => Top.root.GetComponentInChildren<StarUpShow>();
            Tw.Step = 1f / 60f;
            HeroDetailPopup.Show(home, "H_KNIGHT"); yield return Film("idle", 0.3f, 1f);
            var hs = Save.GetHero("H_KNIGHT"); int lv = hs.level;
            Tap("RANK UP", Find("RANK UP")); yield return Film("rank", 1.6f, 0f);
            Check("rank up", hs.level == lv + 1);
            for (int i = 0; i < 4; i++) { Tap("RANK UP again", Find("RANK UP")); yield return Film("fast" + i, 0.17f, 0.12f); }
            Check("quick taps all count", hs.level == lv + 5, "rank " + hs.level); yield return Film("fast_end", 1.5f, 9f);
            HeroTab("Star Up"); yield return Film("star_tab", 0.2f, 9f);
            Tap("STAR UP", Find("STAR UP")); yield return Film("star", 3.4f, 0f);
            Check("star up, with a new look", hs.star == 4 && Show(), "star " + hs.star);
            Show().Tap(); yield return Film("back", 1.6f, 0f); Check("the show is over", !Show());
            foreach (var x in new[] { ("H_BLADE", 5), ("H_AXE", 10), ("H_BOW", 1), ("H_MAGE", 2), ("H_HOOK", 6), ("H_NECRO", 7), ("H_TINK", 11), ("H_HEAL", 15) })
            {
                Popup.CloseAll(); Save.GetHero(x.Item1).star = x.Item2; HeroDetailPopup.Show(home, x.Item1); yield return Film(x.Item1, 0.2f, 9f);
                bot.Resize(x.Item1 == "H_BLADE" ? 2400 : x.Item1 == "H_AXE" ? 1800 : 1920); Popup.CloseAll(); yield return Film("resized", 0.2f, 9f); HeroDetailPopup.Show(home, x.Item1); yield return Film(x.Item1 + "_open", 0.2f, 9f);
                HeroTab("Star Up"); yield return Film(x.Item1 + "_tab", 0.2f, 9f);
                Tap("STAR UP " + x.Item1, Find("STAR UP")); yield return Film(x.Item1, 1.3f, 0.12f);
                Show().Tap(); yield return Film(x.Item1 + "_end", 0.3f, 0.2f); Show().Tap(); yield return Film(x.Item1 + "_back", 0.5f, 0.2f);
                Check("one star more " + x.Item1, Save.GetHero(x.Item1).star == x.Item2 + 1 && !Show());
                HeroTab("Rank Up"); yield return Film(x.Item1 + "_ranktab", 0.1f, 9f);
                Tap("RANK UP " + x.Item1, Find("RANK UP")); yield return Film(x.Item1 + "_rank", 0.3f, 0.15f);
            }
            Tw.Step = 0f; Popup.CloseAll();
        }

        /// The hero screens on phones from 16:9 to 22:9.
        static IEnumerator Phones(HomeScreen home)
        {
            int was = bot.Tall;
            foreach (int tall in new[] { 1800, 1920, 2160, 2400, 2640 })
            {
                bot.Resize(tall); yield return Wait(0.3f); bot.Shot("phone" + tall + "_list");
                HeroDetailPopup.Show(home, "H_NECRO"); yield return Wait(0.3f); bot.Shot("phone" + tall + "_detail");
                var pill = (RectTransform)Top.root.GetComponentsInChildren<Image>().First(x => x.name == "power").transform; var canvas = Game.I.canvasRT;
                float at = canvas.rect.yMax - canvas.InverseTransformPoint(pill.TransformPoint(pill.rect.center)).y;
                Check("the bubble knows where the power stands at " + tall, Mathf.Abs(at - HeroDetailPopup.PowerY(home)) < 2f, at + ", " + HeroDetailPopup.PowerY(home));
                HeroTab("Star Up"); yield return Wait(0.2f); bot.Shot("phone" + tall + "_star"); HeroTab("Skills"); yield return Wait(0.2f); bot.Shot("phone" + tall + "_skills");
                foreach (var b in Top.root.GetComponentsInChildren<Button>())
                {   // everything that can be tapped is on the screen
                    var rt = (RectTransform)b.transform;
                    Vector2 lo = Game.I.cam.WorldToScreenPoint(rt.TransformPoint(rt.rect.min)), hi = Game.I.cam.WorldToScreenPoint(rt.TransformPoint(rt.rect.max));
                    if (lo.x < -1 || lo.y < -1 || hi.x > 1081 || hi.y > tall + 1) Check("on screen at " + tall + ": " + b.name, false, lo + " " + hi);
                }
                Tap("Deploy at " + tall, Find("Deploy")); yield return Wait(0.3f); bot.Shot("phone" + tall + "_team");
                Tap("back at " + tall, Named("back")); yield return Wait(0.2f); Tap("back again at " + tall, Named("back")); yield return Wait(0.2f);
                Check("back on the list at " + tall, !TeamPage.IsOpen && Popup.open.Count == 0);
            }
            bot.Resize(was); yield return Wait(0.3f);
        }

        /// The Joker leads a new player to the first rank up and the first summon.
        static IEnumerator Guide()
        {
            Save.D.gold = 5000; Save.D.tokenUp = 20; Save.D.keySummon = 1; Save.D.flags.Remove("tut_levelup"); Save.D.flags.Remove("tut_summon");
            Game.I.ShowHome(); yield return Wait(1.2f); var home = Game.I.home;
            for (int i = 0; i < 9; i++)
            {
                var o = UnityEngine.Object.FindFirstObjectByType<TutorialOverlay>();
                if (!o || !o.target) { yield return Wait(0.4f); if (Popup.open.Count > 0) Popup.CloseAll(); continue; }
                bot.Shot("guide_" + home.tutStep); Tap("guide " + home.tutStep, o.target.GetComponent<Button>()); yield return Wait(0.5f);
            }
            Check("guided rank up and summon done", Save.HasFlag("tut_levelup") && Save.HasFlag("tut_summon"));
        }

        /// The view of every camp on short and tall phones: nothing in it may look stretched.
        static IEnumerator Views(HomeScreen home)
        {
            int was = bot.Tall; Save.D.campCleared = 6; home.SetViewCamp(1);
            foreach (int tall in new[] { 1800, 1920, 2160, 2400, 2640 })
            {
                bot.Resize(tall); yield return Wait(0.3f);
                for (int c = 1; c <= Db.Camps.Count; c++) { home.SetViewCamp(c); yield return Wait(0.2f); bot.Shot("view" + tall + "_camp" + c); }
            }
            bot.Resize(was); yield return Wait(0.2f); Check("all camps shown", Db.Camps.Count == 7 && home.viewCamp == 7);
            Check("no camp after the last", !Named("nextCamp").interactable);
            for (int c = 6; c >= 1; c--) { Tap("previous camp", Named("prevCamp")); yield return Wait(0.1f); Check("on camp " + c, home.viewCamp == c); }
            Check("no camp before the first", !Named("prevCamp").interactable);
            Tap("next camp", Named("nextCamp")); yield return Wait(0.1f); Check("on camp 2", home.viewCamp == 2);
        }

        /// The cut-ins of all evolutions: four moments of each, then one that plays through, one that is tapped, one on every kind of phone.
        /// SB_AUTOPLAY_CUTINS=knight,mage: only these.
        static IEnumerator CutIns()
        {
            var only = Environment.GetEnvironmentVariable("SB_AUTOPLAY_CUTINS"); int seen = 0, want = 0; double worst = 0;
            foreach (var h in Db.Heroes)
            {
                if (!string.IsNullOrEmpty(only) && !("," + only + ",").Contains("," + h.art.Replace("hero_", "") + ",")) continue;
                for (int form = 2; form <= Db.MaxForm; form++)
                {
                    want++;
                    if (!CutIn.Play(h, form, null)) { Check("cut-in of " + h.name + " form " + form, false); continue; }
                    seen++;
                    foreach (float at in new[] { -0.12f, 0.1f, 0.3f, 0.8f })
                    {
                        var w = System.Diagnostics.Stopwatch.StartNew(); CutIn.I.Seek(CutIn.I.Beat + at); Canvas.ForceUpdateCanvases(); worst = Math.Max(worst, w.Elapsed.TotalMilliseconds);
                        yield return null; bot.Shot("cut_" + h.name + "_" + form + "_" + (at < 0 ? "a" : at < 0.2f ? "b" : at < 0.5f ? "c" : "d"));
                    }
                    UnityEngine.Object.Destroy(CutIn.I.gameObject); yield return null;
                }
            }
            Check("every evolution has its cut-in", seen == want && !CutIn.On, seen + " of " + want + ", slowest picture " + worst.ToString("0.0") + " ms");
            // played through, in real time
            var k = Db.Heroes[0]; int beats = 0; bool done = false; float t0 = Time.realtimeSinceStartup;
            CutIn.Play(k, 2, () => done = true, () => beats++); float len = CutIn.I.Len;
            Check("only one at a time", !CutIn.Play(k, 3, null));
            while (!done && Time.realtimeSinceStartup - t0 < 8f) yield return null;
            Check("plays to its end", done && beats == 1 && !CutIn.On, (Time.realtimeSinceStartup - t0).ToString("0.00") + " s for " + len.ToString("0.00"));
            // a tap does not cut it short
            done = false; CutIn.Play(k, 4, () => done = true); float whole = CutIn.I.Len; yield return Wait(0.4f); t0 = Time.realtimeSinceStartup;
            var data = new PointerEventData(EventSystem.current) { position = new Vector2(540, 300) }; var hits = new List<RaycastResult>();
            foreach (var g in Game.I.canvas.GetComponentsInChildren<GraphicRaycaster>()) g.Raycast(data, hits);
            var top = hits.Count > 0 ? hits[0].gameObject.GetComponentInParent<CutIn>() : null; Check("it takes the taps", top);
            if (top) { ExecuteEvents.ExecuteHierarchy(hits[0].gameObject, data, ExecuteEvents.pointerDownHandler); ExecuteEvents.ExecuteHierarchy(hits[0].gameObject, data, ExecuteEvents.pointerClickHandler); }
            while (!done && Time.realtimeSinceStartup - t0 < 8f) yield return null;
            Check("a tap does not skip it", done && Time.realtimeSinceStartup - t0 > whole - 0.6f, (Time.realtimeSinceStartup - t0).ToString("0.00") + " s");
            int was = bot.Tall;
            foreach (int tall in new[] { 1800, 2400, 2640 })
            {
                bot.Resize(tall); yield return Wait(0.2f); CutIn.Play(Db.Heroes[Db.Heroes.Count - 1], 4, null); CutIn.I.Seek(CutIn.I.Beat + 0.7f); yield return null; bot.Shot("cut_tall" + tall); UnityEngine.Object.Destroy(CutIn.I.gameObject); yield return null;
            }
            bot.Resize(was); yield return Wait(0.2f);
        }

        /// Small things of the menus: the marching team is no button, the FPS switch, the pointer of Change Team, the still mouth of the Joker.
        static IEnumerator Small(HomeScreen home)
        {
            // hero detail: at the rank cap, and with nothing left to upgrade
            var knight = Save.GetHero("H_KNIGHT"); int wasLevel = knight.level, wasStar = knight.star;
            foreach (var x in new[] { (50, 3), (100, Db.MaxStar) })
            {
                knight.level = x.Item1; knight.star = x.Item2; HeroDetailPopup.Show(home, "H_KNIGHT"); yield return Wait(0.3f); bot.Shot("detail_full_rank" + x.Item1);
                HeroTab("Star Up"); yield return Wait(0.3f); bot.Shot("detail_full_star" + x.Item2);
                Tap("STAR UP that cannot", Find("STAR UP")); yield return Wait(0.2f); Check("nothing is spent", knight.star == x.Item2); Popup.CloseAll();
            }
            knight.level = wasLevel; knight.star = wasStar; yield return Wait(0.2f);
            var data = new PointerEventData(EventSystem.current) { position = Game.I.cam.WorldToScreenPoint(home.partyImages[0].rectTransform.TransformPoint(home.partyImages[0].rectTransform.rect.center)) };
            var hits = new List<RaycastResult>();
            foreach (var g in Game.I.canvas.GetComponentsInChildren<GraphicRaycaster>()) g.Raycast(data, hits);
            Check("a tap on a marching hero hits no button", !hits.Exists(h => h.gameObject.GetComponentInParent<Button>()));
            // spending energy rebuilds the page: the new road and team go on where the old ones were, in the very same frame
            yield return Wait(0.3f);
            var before = home.GetComponentInChildren<HomeMarch>(); double way = before.Way; int fresh = 0; bool same = true;
            Meta.NotifyChanged();
            foreach (var m in home.GetComponentsInChildren<HomeMarch>()) if (m != before) { fresh++; same &= Math.Abs(m.Way - way) < 32.5 * 0.2; }
            Check("a rebuilt page does not move the road", fresh == 1 && same && way > 32.5 * 0.2, "walked " + way);
            Check("a rebuilt page does not reset the steps", home.partyImages[1].uvRect == HomeScreen.WalkUv(HomeScreen.WalkFrame, 1));
            Button Fps() { foreach (var b in Top.root.GetComponentsInChildren<Button>()) if (b.transform.parent.name == "fpsToggle") return b; return null; }
            Tap("settings", Named("settings")); yield return Wait(0.4f);
            Check("no FPS at first", !UnityEngine.Object.FindFirstObjectByType<FpsCounter>());
            Tap("FPS on", Fps()); yield return Wait(1.2f); bot.Shot("fps_settings");
            Check("FPS shown", UnityEngine.Object.FindFirstObjectByType<FpsCounter>()); Popup.CloseAll(); yield return Wait(0.2f); bot.Shot("fps_home");
            TeamPage.Open(home, null); yield return Wait(0.4f); bot.Shot("team_arrow1");
            Tap("reel 4", Hots(null, "teamReel")[3]); yield return Wait(0.3f); bot.Shot("team_arrow4"); TeamPage.Close(home); yield return Wait(0.2f);
            Tutorial.Message("The Joker speaks,\nhis MOUTH stays still.", null);
            bool still = true;
            for (float t = 0; t < 1.6f; t += Time.unscaledDeltaTime)
            {
                foreach (var im in Game.I.canvas.GetComponentsInChildren<Image>()) if (im.name == "joker" && im.sprite && im.sprite.texture.name.Contains("talk")) still = false;
                yield return null;
            }
            bot.Shot("joker"); Check("the mouth of the Joker stays still", still); Tutorial.Clear();
            Tap("settings again", Named("settings")); yield return Wait(0.3f); Tap("FPS off", Fps()); yield return Wait(0.2f);
            Check("FPS gone", !UnityEngine.Object.FindFirstObjectByType<FpsCounter>()); Popup.CloseAll();
        }

        /// The battle test as on a phone: open it from the settings, place, fight, look at the previews, leave in the middle of a fight, twice.
        static IEnumerator BattleTest(HomeScreen home)
        {
            // the energy clock moves by itself
            string Saved() => System.Text.RegularExpressions.Regex.Replace(JsonUtility.ToJson(Save.D), "\"energyTs\":\\d+", "");
            string before = Saved();
            for (int round = 1; round <= 2; round++)
            {
                Tap("settings", Named("settings")); yield return Wait(0.4f); bot.Shot("settings" + round);
                Tap("battle test", Find("Battle test")); yield return Wait(1.6f);
                Check("battle test opens", BattleSandbox.I && !Game.I.home && Popup.open.Count == 0);
                if (!BattleSandbox.I) yield break;
                foreach (var h in new[] { Db.Heroes[0], Db.Heroes[2], Db.Heroes[4] }) Tap("hero " + h.name, Find(h.name));
                foreach (var e in Db.Enemies.Values) if (e.type == EnemyType.Normal) { BattleSandbox.I.AddEnemy(e); break; }
                yield return Wait(0.2f); bot.Shot("ready" + round);
                Tap("ANIM / VFX", Find("ANIM / VFX")); yield return Wait(1f); bot.Shot("preview" + round);
                Tap("BACK", Find("BACK")); yield return Wait(0.2f);
                Tap("FIGHT", Find("FIGHT")); yield return Wait(1.5f); Tap("SKILL", Find("SKILL")); yield return Wait(0.5f); bot.Shot("fight" + round);
                Check("the fight runs", Find("STOP"));
                Tap("speed", Find("x1")); Tap("speed again", Find("x2")); yield return Wait(0.2f);
                Tap("EXIT", Find("EXIT")); yield return Wait(1f); bot.Shot("home" + round);
                Check("back at home", !BattleSandbox.I && Game.I.home && Time.timeScale == 1f);
                Check("the field is empty", Game.I.world.childCount == 0 && Game.I.worldLayer.childCount == 0, Game.I.world.childCount + " and " + Game.I.worldLayer.childCount + " left");
            }
            Check("nothing saved", Saved() == before);
        }

        /// The home screen: every tab on short and tall phones and below a notch, small and large numbers, the currencies during a summon.
        static IEnumerator Home(HomeScreen home)
        {
            string[] names = { "shop", "heroes", "campaign", "summon", "quests" }; int was = bot.Tall;
            IEnumerator Tabs(string tag)
            {
                for (int i = 0; i < names.Length; i++) { if (home.tab != i) Tap("tab " + names[i] + tag, home.TabButton(i)); yield return Wait(0.35f); bot.Shot("home" + tag + "_" + names[i]); }
                Tap("tab campaign" + tag, home.TabButton(HomeScreen.TabCampaign)); yield return Wait(0.2f);
            }
            Save.D.energy = 12; Save.D.gold = 117; Save.D.diamond = 60; home.Refresh(); yield return Tabs("");
            foreach (var t in new[] { "Check-in", "Enemies", "Rewards", "Patrol" })
            {
                Tap(t, Find(t)); yield return Wait(0.3f); Check(t + " opens", Popup.open.Count > 0); Popup.CloseAll(); yield return Wait(0.1f);
            }
            Tap("settings", Named("settings")); yield return Wait(0.3f); Check("settings open", Popup.open.Count > 0); Popup.CloseAll(); yield return Wait(0.1f);
            Save.D.energy = 130; Save.D.gold = 812400; Save.D.diamond = 888800000;
            for (int c = 1; c <= 5; c++) { home.SetViewCamp(c); yield return Wait(0.3f); bot.Shot("home_camp" + c); }
            foreach (int tall in new[] { 1800, 2160, 2400, 2640 }) { bot.Resize(tall); yield return Wait(0.3f); yield return Tabs(tall.ToString()); }
            // a notch of 110 canvas units: build the frame again below it
            const System.Reflection.BindingFlags any = System.Reflection.BindingFlags.NonPublic | System.Reflection.BindingFlags.Instance;
            void Notch(float v)
            {
                typeof(HomeScreen).GetField("topInset", any).SetValue(home, v);
                for (int i = home.transform.childCount - 1; i >= 0; i--) UnityEngine.Object.DestroyImmediate(home.transform.GetChild(i).gameObject);
                typeof(HomeScreen).GetMethod("BuildFrame", any).Invoke(home, null); home.Refresh();
            }
            bot.Resize(2400); Notch(110f); yield return Wait(0.3f); yield return Tabs("_notch");
            foreach (string tag in new[] { "notch", "9x16" })
            {
                if (tag == "9x16") { bot.Resize(was); Notch(0f); yield return Wait(0.3f); }
                Tap("tab summon", home.TabButton(HomeScreen.TabSummon)); yield return Wait(0.3f);
                Save.D.keySummon = 30; Save.D.summonSinceRare = 9; home.Refresh(); yield return Wait(0.2f);
                Tap("SUMMON x1", Find("SUMMON x1"));
                for (int i = 0; i < 14; i++) { yield return Wait(0.33f); bot.Shot("jackpot_" + tag); }
                yield return Wait(3f); bot.Shot("jackpot_end_" + tag);
                Tap("AGAIN", Find("AGAIN")); yield return Wait(1f); bot.Shot("again_" + tag); yield return Wait(5f); Popup.CloseAll(); yield return Wait(0.2f);
                Tap("SUMMON x10", Find("SUMMON x10")); yield return Wait(1f); bot.Shot("ten_" + tag); yield return Wait(2.5f); bot.Shot("ten_cards_" + tag); yield return Wait(9f); bot.Shot("ten_end_" + tag);
                Popup.CloseAll(); yield return Wait(0.3f); bot.Shot("after_" + tag);
                Check("the currencies are back in the page", !Named("settings").GetComponentInParent<Canvas>().overrideSorting && Named("settings").GetComponentInParent<GraphicRaycaster>().name == "topBar");
                Tap("settings after a summon", Named("settings")); yield return Wait(0.2f); Popup.CloseAll(); yield return Wait(0.1f);
            }
        }

        /// A cleared camp is played again from the campaign page; without gold the slot machine shakes instead of spinning.
        static IEnumerator Replay(HomeScreen home)
        {
            foreach (var f in new[] { "tut_bomb", "tut_sacrifice" }) Save.SetFlag(f);
            Check("the current camp says BATTLE", home.viewCamp == 5 && Find("BATTLE") && !Find("REPLAY") && !Named("currentCamp")); bot.Shot("camp5");
            home.SetViewCamp(2); yield return Wait(0.3f); bot.Shot("camp2");
            Check("a cleared camp says REPLAY", Find("REPLAY") && !Find("BATTLE"));
            Tap("to the current camp", Named("currentCamp")); yield return Wait(0.2f);
            Check("back on camp 5", home.viewCamp == 5);
            home.SetViewCamp(2); yield return Wait(0.2f);
            int energy = Save.D.energy, cleared = Save.D.campCleared;
            Tap("REPLAY", Find("REPLAY")); yield return Wait(1.5f);
            var rc = Game.I.run;
            Check("camp 2 runs", rc && rc.run.camp.index == 2 && rc.replay && !rc.run.tutorial && Save.D.energy == energy - Db.EnergyPerRun, "energy " + energy + " -> " + Save.D.energy);
            if (!rc) yield break;

            // no hero and no gold: the free last hope spin puts a hero on the field, the next tap has to be refused
            rc.run.gold = 0; Tap("SPIN last hope", Find("SPIN")); yield return Wait(6f);
            Tutorial.Clear();
            Check("a hero, no gold left", rc.run.units.Count > 0 && !rc.run.CanAffordSpin, rc.run.units.Count + " heroes, " + rc.run.gold + " gold");
            RectTransform reels = null, lever = null;
            foreach (var t in Game.I.canvas.GetComponentsInChildren<RectTransform>()) { if (t.name == "window") reels = t; if (t.name == "lever") lever = t; }
            Vector2 at = reels.anchoredPosition, leverAt = lever.anchoredPosition; int spins = rc.run.totalSpins;
            for (int tap = 1; tap <= 2; tap++)
            {   // the second time with taps on top of each other
                float far = 0f, leverFar = 0f, t0 = Time.realtimeSinceStartup; bool shot = false, again = tap == 1;
                Tap("SPIN without gold " + tap, Find("SPIN"));
                while (Time.realtimeSinceStartup - t0 < 0.9f)
                {
                    yield return null;
                    float d = Mathf.Abs(reels.anchoredPosition.x - at.x);
                    far = Mathf.Max(far, d); leverFar = Mathf.Max(leverFar, Mathf.Abs(lever.anchoredPosition.x - leverAt.x));
                    if (!shot && d > 6f) { shot = true; bot.Shot("no_gold_shake" + tap); }
                    if (!again && Time.realtimeSinceStartup - t0 > 0.15f) { again = true; Tap("SPIN again", Find("SPIN")); }
                }
                Check("the machine shakes " + tap, far > 6f && leverFar > 6f, "reels " + far.ToString("0.0") + ", lever " + leverFar.ToString("0.0"));
                Check("and stands still again " + tap, reels.anchoredPosition == at && lever.anchoredPosition == leverAt);
            }
            Check("nothing was spun", rc.run.totalSpins == spins && rc.run.gold == 0);
            bot.Shot("no_gold_after");

            rc.OpenPause(); yield return Wait(0.4f); Tap("GIVE UP", Find("GIVE UP")); yield return Wait(1f); bot.Shot("replay_result");
            Tap("BACK TO CAMP", Find("BACK TO CAMP")); yield return Wait(1.2f);
            Check("home on the replayed camp, progress kept", Game.I.home && Game.I.home.viewCamp == 2 && Save.D.campCleared == cleared, "camp " + (Game.I.home ? Game.I.home.viewCamp : 0));
            bot.Shot("home_after_replay");
        }

        /// The Rewards button offers the chests camp by camp, whichever camp the page shows.
        static IEnumerator Rewards(HomeScreen home)
        {
            string Title() => Top != null && Top.title ? Top.title.text : "none";
            Check("page on camp 5, chests of camp 1", home.viewCamp == 5 && Meta.RewardCamp() == 1, "page " + home.viewCamp + ", chests " + Meta.RewardCamp());
            Tap("Rewards", Find("Rewards")); yield return Wait(0.4f); bot.Shot("rewards_camp1");
            for (int star = 1; star <= 3; star++)
            {
                Check("chests of camp 1 before chest " + star, Title() == "CAMP 1 REWARDS", Title());
                Tap("CLAIM! " + star, Find("CLAIM!")); yield return Wait(0.5f);
                Check("chest " + star + " claimed", Meta.ChestClaimed(1, star));
                Tap("GREAT!", Find("GREAT!")); Check("back on the chests after chest " + star, Popup.open.Count == 1 && Title() == "CAMP " + Meta.RewardCamp() + " REWARDS", Title());
                yield return Wait(0.45f); bot.Shot("rewards_back" + star);
                if (star < 3)
                {
                    int popups = Popup.open.Count; var old = Hots(Top, "btn").Find(b => b.LabelOf() && b.LabelOf().text == "Claimed");
                    Tap("claimed chest " + star, old);
                    Check("a claimed chest does nothing", old && !old.interactable && Popup.open.Count == popups && Title() == "CAMP 1 REWARDS", Title());
                }
                yield return Wait(1.25f);
                Check("chest " + star + " landed", home.flying == 0 && Shown(home, "gold") == UI.Num(Save.D.gold) && Shown(home, "diamond") == UI.Num(Save.D.diamond));
            }
            Check("all three claimed: camp 2 is next", Title() == "CAMP 2 REWARDS" && Meta.RewardCamp() == 2, Title()); bot.Shot("rewards_camp2");
            Popup.CloseAll();
            for (int c = 2; c <= 4; c++) for (int s = 1; s <= 3; s++) Meta.ClaimChest(c, s);
            yield return Wait(0.2f);
            Tap("Rewards", Find("Rewards")); yield return Wait(0.4f);
            Check("the camp being played comes last", Title() == "CAMP 5 REWARDS" && !Find("CLAIM!"), Title()); bot.Shot("rewards_camp5");
            Tap("chest without a claim", Hots(Top, "btn").Find(b => b.LabelOf() && b.LabelOf().text.StartsWith("Wave "))); yield return Wait(0.3f);
            Check("a look inside", Find("CLOSE"), Title()); Tap("CLOSE", Find("CLOSE"));
            Check("a look inside comes back too", Title() == "CAMP 5 REWARDS", Title());
            Popup.CloseAll();
            // back to the purse the checks below were written for
            var fresh = new SaveData(); Profile(fresh);
            Save.D.gold = fresh.gold; Save.D.diamond = fresh.diamond; Save.D.keySummon = fresh.keySummon; Save.D.tokenUp = fresh.tokenUp; Save.D.tokenBreak = fresh.tokenBreak;
            Save.D.medalTanker = fresh.medalTanker; Save.D.medalAttacker = fresh.medalAttacker; Save.D.medalSupport = fresh.medalSupport;
            home.Refresh();
        }

        static void End(Action<string> finish)
        {
            bot.Log("meta tour: " + passed + " passed, " + failed + " failed, " + pressed + " buttons shrank around their middle");
            finish("meta tour done");
        }

        static Button Claim(string quest) => Hots(null, "btn").Find(b => b.transform.parent.name == quest && b.LabelOf() && b.LabelOf().text == "CLAIM");
        static string Shown(HomeScreen home, string type) => home.FlyTarget(new Reward(type, 1)).parent.GetComponentInChildren<PixelLabel>().text;

        /// A claim: the counter waits for the flight and then shows the full amount.
        static IEnumerator ClaimFlight(HomeScreen home, string what, string type, Action claim)
        {
            bool top = type == "gold" || type == "diamond";
            Func<long> has = () => type == "gold" ? Save.D.gold : type == "diamond" ? Save.D.diamond : type == "token_up" ? Save.D.tokenUp : Save.D.tokenBreak;
            long had = has(); claim();
            Check(what + " granted at once", has() > had, had + " -> " + has());
            Check(what + " takes off", home.flying > 0, home.flying + " pieces");
            Check(what + " shows no toast", Game.I.topLayer.Find("toast") == null);
            if (top) Check(what + " counter waits", Shown(home, type) == UI.Num(had), Shown(home, type));
            yield return Wait(0.25f); bot.Shot(what + "_burst"); yield return Wait(0.45f); bot.Shot(what + "_fly");
            yield return Wait(0.2f); bot.Shot(what + "_land"); yield return Wait(0.8f);
            Check(what + " landed", home.flying == 0 && home.flyLayer.childCount == 0, home.flying + " left");
            if (top) Check(what + " counter is right", Shown(home, type) == UI.Num(has()), Shown(home, type));
        }

        /// The Shop: every tab open once, every pack bought, quick taps, all phones, a new player with locked tabs.
        static IEnumerator Shop(HomeScreen home)
        {
            int was = bot.Tall;
            Button Pack(string type, int i) => Named("pack " + type + " " + i);
            Tap("Shop tab", home.TabButton(HomeScreen.TabShop)); yield return Wait(0.4f); bot.Shot("shop"); Cost("shop");
            Check("the Shop is the first tab", home.tab == 0 && home.TabButton(0).transform.position.x < home.TabButton(1).transform.position.x);
            Check("12 packs, no problem in the config", Db.ShopPacks.Count == 12 && StatConfig.Problems.Count == 0, Db.ShopPacks.Count + " packs, " + string.Join("; ", StatConfig.Problems));
            foreach (var type in new[] { "diamond", "gold" })
                for (int i = 1; i <= 6; i++)
                {
                    var p = Db.ShopPacks.FindAll(q => q.type == type)[i - 1]; long had = type == "gold" ? Save.D.gold : Save.D.diamond;
                    if (i == 1 || i == 6) yield return ClaimFlight(home, "buy_" + type + i, type, () => Tap("pack " + type + i, Pack(type, i)));
                    else { Tap("pack " + type + i, Pack(type, i)); yield return Wait(1.6f); }
                    Check(type + " " + i + " gives " + p.amount, (type == "gold" ? Save.D.gold : Save.D.diamond) == had + p.amount && Shown(home, type) == UI.Num(had + p.amount) && home.tab == HomeScreen.TabShop, Shown(home, type));
                }
            long d0 = Save.D.diamond, g0 = Save.D.gold;
            for (int i = 0; i < 5; i++) { Tap("quick tap", Pack("diamond", 2)); yield return Wait(0.05f); Tap("quick tap gold", Pack("gold", 3)); yield return Wait(0.1f); }
            bot.Shot("quick_taps"); yield return Wait(2.2f);
            Check("five quick taps on two packs", Save.D.diamond == d0 + 5 * 550 && Save.D.gold == g0 + 5 * 24000 && home.flying == 0 && Shown(home, "diamond") == UI.Num(Save.D.diamond) && Shown(home, "gold") == UI.Num(Save.D.gold));
            string[] names = { "shop", "heroes", "campaign", "summon", "quests" };
            for (int i = 1; i < 5; i++) { Tap("tab " + names[i], home.TabButton(i)); yield return Wait(0.35f); Check(names[i] + " opens", home.tab == i); bot.Shot("tab_" + names[i]); }
            Tap("leave in the middle of a flight", home.TabButton(0)); yield return Wait(0.3f); Tap("pack", Pack("gold", 6)); yield return Wait(0.2f);
            Tap("Heroes in between", home.TabButton(HomeScreen.TabHeroes)); yield return Wait(1.6f); Check("landed on another tab", home.flying == 0 && Shown(home, "gold") == UI.Num(Save.D.gold), Shown(home, "gold"));
            Tap("Shop again", home.TabButton(0)); yield return Wait(0.2f);
            foreach (int tall in new[] { 1800, 1920, 2160, 2400, 2640 }) { bot.Resize(tall); yield return Wait(0.4f); bot.Shot("shop" + tall); Tap("pack on " + tall, Pack("gold", 6)); yield return Wait(1.5f); }
            bot.Resize(was); yield return Wait(0.3f);
            Save.D.campCleared = 0; home.Refresh(); yield return Wait(0.2f); bot.Shot("locked_tabs"); Tap("campaign, others locked", home.TabButton(HomeScreen.TabCampaign)); yield return Wait(0.3f); bot.Shot("locked_tabs_campaign");
            Check("the Shop is open from the start", home.TabButton(0)); Tap("Shop of a new player", home.TabButton(0)); yield return Wait(0.2f); Check("it opens", home.tab == HomeScreen.TabShop);
        }

        static IEnumerator Quests(HomeScreen home)
        {
            Save.D.gold = 4200; Save.D.diamond = 3270;
            Meta.Track("run"); Meta.Track("levelup"); for (int i = 0; i < 10; i++) Meta.Track("wave");
            Tap("Quests tab", home.TabButton(HomeScreen.TabQuests)); yield return Wait(0.4f); bot.Shot("quests");
            // one tap claims the three quests and the chests of 20 and 40 points they open
            int books = Save.D.tokenUp;
            yield return PopupFlight(home, "quests_all", "gold", 600, () => Tap("claim one, get all", Claim("d_level")));
            Check("everything claimed", Meta.DailyPoints() == 50 && Save.D.dailyChestMask == 3 && !Meta.DailyQuests.Exists(q => Meta.CanClaim(q, true)) && Save.D.diamond == 3270 + 40 && Save.D.tokenUp == books + 6,
                Meta.DailyPoints() + " pts, chests " + Save.D.dailyChestMask + ", diamonds " + Save.D.diamond);
            bot.Shot("quests_all_done");
            // two more quests and the chest of 60 points
            Meta.Track("summon"); Meta.Track("merge", 8); for (int i = 0; i < 20; i++) Meta.Track("spin"); home.Refresh(); yield return Wait(0.2f);
            yield return PopupFlight(home, "quests_two", "diamond", 60, () => Tap("claim one of two", Claim("d_merge")));
            // a single reward flies at once
            Meta.Track("patrol"); Save.D.dailyChestMask = 31; home.Refresh(); yield return Wait(0.2f);
            yield return ClaimFlight(home, "quest_single", "gold", () => Tap("claim a single quest", Claim("d_patrol")));
            // a chest that is ready
            Save.D.dailyChestMask = 29; home.Refresh(); yield return Wait(0.2f);
            var chests = Hots(null, "btn").FindAll(b => b.transform.parent.name == "points");
            yield return PopupFlight(home, "quest_chest", "gold", 400, () => Tap("chest 2", chests[1]));
            RewardPopup.Show("FIVE KINDS", new[] { new Reward("gold", 0), new Reward("diamond", 0), new Reward("token_up", 3), new Reward("token_break", 5), new Reward("key_summon", 1) });
            yield return Wait(0.8f); bot.Shot("five_kinds"); Tap("GREAT! five", Find("GREAT!")); yield return Wait(0.2f); bot.Shot("five_kinds_burst"); yield return Wait(1.4f);
            Tap("Achievements", Find("Achievements")); yield return Wait(0.3f); bot.Shot("achievements");
            yield return PopupFlight(home, "achievements_all", "diamond", 300, () => Tap("claim one achievement, get all", Claim("a_camp1")));
            Check("no achievement left to claim", !Meta.Achievements.Exists(q => Meta.CanClaim(q, false)));
        }

        /// The rewards of the campaign page, the check-in and the gift of a new feature: each one flies when its popup closes.
        static IEnumerator HomeRewards()
        {
            Save.D.gold = 4200; Save.D.diamond = 3270; Save.D.patrolTs = Save.Now - 4 * 3600; Save.D.loginDay = 3; Save.D.loginLastClaim = "";
            Save.D.campBestWave[0] = Db.Camp(1).waves; Save.D.campChestMask[0] = 0; Save.D.flags.Remove("unlock_summon"); Save.D.flags.Remove("unlock_bomb");
            int keys = Save.D.keySummon;
            Game.I.ShowHome(); yield return Wait(1.4f); var home = Game.I.home;
            bot.Shot("gift_popup"); Tap("GREAT! gift", Find("GREAT!"));
            Check("unlock gift takes off", Save.D.keySummon == keys + 2 && home.flying == 2 && Popup.open.Count == 0, home.flying + " pieces");
            yield return Wait(0.5f); bot.Shot("gift_fly"); yield return Wait(0.9f);
            Check("unlock gift landed, the next popup follows", home.flying == 0 && Popup.open.Count == 1, home.flying + " left, " + Popup.open.Count + " popups");
            Popup.CloseAll(); yield return Wait(0.2f);

            DailyLoginPopup.Show(); yield return Wait(0.4f); bot.Shot("login_calendar");
            yield return PopupFlight(home, "login", "diamond", 100, () => Tap("claim login", Find("CLAIM")));
            // day 7 gives Shards of Rowan
            Save.D.loginDay = 6; Save.D.loginLastClaim = ""; int shards = Save.GetHero("H_KNIGHT").souls;
            DailyLoginPopup.Show(); yield return Wait(0.4f); Tap("claim day 7", Find("CLAIM")); yield return Wait(0.6f); bot.Shot("login_day7_popup");
            Check("day 7 gives 5 Shards", Save.GetHero("H_KNIGHT").souls == shards + 5); Tap("GREAT! day 7", Find("GREAT!"));
            yield return Wait(0.4f); bot.Shot("login_day7_fly"); yield return Wait(1.4f); Popup.CloseAll(); yield return Wait(0.2f);
            PatrolPopup.Show(); yield return Wait(0.4f); int gold = Meta.PatrolRewards()[0].amount;
            yield return PopupFlight(home, "patrol", "gold", gold, () => Tap("claim patrol", Find("CLAIM")));
            foreach (int star in new[] { 1, 3 })
            {
                CampaignPage.ChestTap(1, star);
                yield return PopupFlight(home, "camp_chest" + star, star == 1 ? "gold" : "diamond", star == 1 ? 200 : 100, null);
            }
        }

        /// A claim that shows its popup first: the counter waits for the popup and for the flight after it.
        static IEnumerator PopupFlight(HomeScreen home, string what, string type, int amount, Action claim)
        {
            claim?.Invoke();
            long has = type == "gold" ? Save.D.gold : Save.D.diamond;
            Check(what + " popup, counter waits", Popup.open.Count == 1 && Shown(home, type) == UI.Num(has - amount), Shown(home, type) + " of " + UI.Num(has));
            yield return Wait(0.6f); bot.Shot(what + "_popup");
            Tap("GREAT! " + what, Find("GREAT!")); Check(what + " takes off", home.flying > 0, home.flying + " pieces");
            yield return Wait(0.25f); bot.Shot(what + "_burst"); yield return Wait(0.4f); bot.Shot(what + "_fly"); yield return Wait(1.1f);
            Check(what + " landed", home.flying == 0 && Shown(home, type) == UI.Num(has), Shown(home, type));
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
                Tap("Tap to continue", Find("Tap to continue")); yield return Wait(0.3f); Check("a tap closes the result", Popup.open.Count == 0); bot.Shot("round" + i + "_page");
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
            return buttonName == "teamReel" ? r.OrderBy(b => b.transform.position.x).ToList() : r;      // the picked card is the last child
        }
        /// Cards of the list: heroes, or with "soon " the shadows of the heroes to come.
        static List<Button> Cards(string kind = "card ")
        {
            var r = new List<Button>();
            foreach (var s in Game.I.screenLayer.GetComponentsInChildren<ScrollRect>()) r.AddRange(s.content.GetComponentsInChildren<Button>().Where(b => b.name.StartsWith(kind)));
            return r;
        }
        static Button Card(string hero) => Cards().Find(b => b.name == "card " + hero);
        static bool NoTeamCards() { foreach (var id in Save.D.deck) if (Card(Db.Hero(id).name)) return false; return true; }
    }
}
