using UnityEngine;
using UnityEngine.UI;

namespace SB
{
    /// Bot hooks for AutoPlay: plays the run through the same buttons and board input a player uses.
    public partial class RunController
    {
        int botShotWave = -1, botBattleShots;
        float botBattleT;
        RectTransform botOverlay;
        float botOverlayAt;

        // Let the last card or star finish animating before capturing and clicking.
        bool OverlayReady(float seconds)
        {
            if (!overlay) return false;
            if (botOverlay != overlay)
            {
                botOverlay = overlay;
                botOverlayAt = Time.realtimeSinceStartup;
            }
            return Time.realtimeSinceStartup - botOverlayAt >= seconds;
        }
        bool botMoved, botLesson; float botLessonT; int botTwin;
        AutoPlay botAp;      // set while AutoPlay drives the run (screenshots of slot effects)

        Vector2 BotScreen(Vector2 world) => Game.I.cam.WorldToScreenPoint(world + new Vector2(0, 0.6f));

        void BotDrag(Vector2 from, Vector2 to, string shot)
        {
            BoardDown(from); BoardDrag(from + new Vector2(60, 60)); BoardDrag(to);
            BotHeldShot(shot);
            BoardUp(to);
        }

        /// Picture of the held hero, fully lifted.
        void BotHeldShot(string shot)
        {
            if (shot == null || dragPiece == null) return;
            dragPiece.view.TickIdle(0.3f); ShowZone(1f);
            botAp.ShotOnce(shot);
        }

        /// Taps the speed button around, x1 to x2, x4, x1 and x2 again: a new profile must be able to do it in camp 1.
        public bool BotSpeedCheck()
        {
            foreach (int want in new[] { 2, 4, 1, 2 })
            {
                speedBtn.onClick.Invoke();
                if (BattleScale != want * Game.DevSpeed || speedBtn.LabelOf().text != "x" + want) return false;
            }
            return true;
        }

        /// The WIN WAVE and WIN CAMP cheats of the pause menu, on camp 1. True when the check is over.
        int botCheat;
        public bool BotCheatCheck(AutoPlay ap)
        {
            void Check(string what, bool ok) { ap.Log(what + ": " + (ok ? "ok" : "FAILED phase=" + phase + " wave=" + run.wave + " cleared=" + run.wavesCleared + " gold=" + run.goldEarned)); if (!ok) AutoPlay.Errors++; }
            void Press(string label)
            {
                foreach (var b in Popup.open[Popup.open.Count - 1].panel.GetComponentsInChildren<UnityEngine.UI.Button>())
                    if (b.LabelOf() && b.LabelOf().text == label) { b.onClick.Invoke(); return; }
                Check("button " + label, false);
            }
            switch (botCheat)
            {
                case 0: if (phase != RunPhase.Ready) return false; run.PlaceNew(0); RefreshBoard(); StartBattle(); break;
                case 1: if (phase != RunPhase.Battle || sim.AliveEnemies == 0) return false; OpenPause(); break;
                case 2: ap.Shot("cheat_pause"); Press("WIN WAVE"); break;
                case 3: if (phase == RunPhase.WaveEnd) return false; ap.Shot("cheat_win_wave"); Check("win wave", phase == RunPhase.Cards && run.wavesCleared == 1 && Time.timeScale == 1f); NextWave(); Destroy(overlay.gameObject); break;
                case 4: OpenPause(); break;
                case 5: ap.Shot("cheat_pause_ready"); Press("WIN CAMP"); break;
                case 6:
                    ap.Shot("cheat_win_camp");
                    Check("win camp", phase == RunPhase.Result && run.wavesCleared == run.camp.waves && run.goldEarned == run.camp.totalGold && Save.D.campCleared == 1 && Popup.open.Count == 0 && Time.timeScale == 1f);
                    return true;
            }
            botCheat++;
            return false;
        }

        static bool botFastDone;
        int botFast; float botFastT; HeroPiece botVictim, botTarget;

        /// Quick absorbs: one hero evolves, and before its cut-in comes up the player grabs the next one. That grab must do nothing;
        /// after the skill is picked the field works again, and both heroes are asked for a skill without pressing BATTLE.
        bool BotFastAbsorb(AutoPlay ap)
        {
            float now = Time.realtimeSinceStartup;
            void Check(string what, bool ok) { ap.Log(what + ": " + (ok ? "ok" : "FAILED")); if (!ok) AutoPlay.Errors++; }
            switch (botFast)
            {
                case 0:
                    var a = run.PlaceNew(0, 4); var b = run.PlaceNew(1); botTarget = run.PlaceNew(2, 4); botVictim = run.PlaceNew(3);
                    a.xp = botTarget.xp = Db.XpFor(5) - 1;   // one XP short of evolving
                    a.pos = new Vector2(-4f, 2.5f); b.pos = new Vector2(-1.4f, 2.5f); botTarget.pos = new Vector2(1.4f, 2.5f); botVictim.pos = new Vector2(4f, 2.5f);
                    for (int i = 0; i < run.units.Count - 4; i++) run.units[i].pos = new Vector2(-4f + i * 2f, -3.5f);
                    RefreshBoard();
                    BotDrag(BotScreen(b.pos), BotScreen(a.pos), null);
                    // quick fingers on the slot panel before the cut-in: nothing may start
                    int spins = run.spinsThisWave, gold = run.gold, nudges = run.nudgeCharges;
                    spinBtn.onClick.Invoke(); arrowBtn[0].onClick.Invoke(); x2Tool.onClick.Invoke(); if (run.BombUnlocked) bombTool.onClick.Invoke();
                    Check("no spin, Nudge, X2 or Bomb while an evolution is due", EvolveDue && !spinning && !bombMode && !run.x2Armed && run.spinsThisWave == spins && run.gold == gold && run.nudgeCharges == nudges);
                    Vector2 at = BotScreen(botVictim.pos);
                    BoardDown(at); BoardDrag(at + new Vector2(60, 60)); BoardDrag(BotScreen(botTarget.pos));
                    bool held = dragging || downPiece != null;
                    BoardUp(BotScreen(botTarget.pos));
                    Check("no drag while an evolution is due", a.NeedsPick && !held && run.units.Contains(botVictim) && !botTarget.NeedsPick && Popup.open.Count == 0);
                    botFast = 1; botFastT = now;
                    return true;
                case 1:   // AutoPlay answers the popups; it only comes back here while none is open
                    if (now - botFastT < 2.5f) return true;
                    BotDrag(BotScreen(botVictim.pos), BotScreen(botTarget.pos), "second_absorb_held");
                    botFast = 2; botFastT = now;
                    return true;
                case 2:
                    if (now - botFastT < 2.5f) return true;
                    int open = 0; foreach (var p in run.units) if (p.NeedsPick) open++;
                    Check("two absorbs, two skills", open == 0 && botTarget.picks.Count == 1 && !run.units.Contains(botVictim));
                    // a high level hero dropped on a low one: the high one must stay, on the spot of the low one
                    var low = run.PlaceNew(0); var high = botTarget; int highXp = high.xp;
                    low.pos = new Vector2(0f, -1f); RefreshBoard();
                    BotDrag(BotScreen(high.pos), BotScreen(low.pos), "high_on_low_held");
                    ap.ShotOnce("high_on_low_done");
                    Check("high level dropped on low", run.units.Contains(high) && !run.units.Contains(low) && high.xp > highXp && high.pos == new Vector2(0f, -1f) && high.view != null && low.view == null);
                    botFast = 3; botFastDone = true;
                    return false;
            }
            return false;
        }

        static bool botCardsDone;
        /// YOUR CARDS with a full hand: the bubble in the middle, at both edges and on the last row, closed by a tap on the same card.
        void BotOwnedCards(AutoPlay ap)
        {
            botCardsDone = true;
            var had = run.cards;
            run.cards = new System.Collections.Generic.List<CardInst>();
            for (int i = 0; i < 14; i++) run.cards.Add(new CardInst { def = Db.Cards[i * (Db.Cards.Count - 1) / 13] });
            ShowOwnedCards(run.cards[2].def);
            run.cards = had;
            var p = Popup.open[Popup.open.Count - 1];
            Button Tile(int i) => p.panel.Find("body/plate").GetComponentsInChildren<Button>()[i];
            int Tips() { int n = 0; foreach (Transform t in p.panel) if (t.name == "tip" && t.gameObject.activeSelf) n++; return n; }
            System.Collections.IEnumerator Look()
            {
                BotHolds = true;
                foreach (var (name, i) in new[] { ("middle", -1), ("left", 0), ("right", 9), ("last", 13) })
                {
                    if (i >= 0) Tile(i).onClick.Invoke();
                    yield return new WaitForSecondsRealtime(0.4f);
                    ap.Shot("owned_cards_" + name);
                }
                bool one = Tips() == 1; Tile(13).onClick.Invoke();
                bool ok = one && Tips() == 0; ap.Log("owned cards, one bubble that closes again: " + (ok ? "ok" : "FAILED")); if (!ok) AutoPlay.Errors++;
                p.Close(); BotHolds = false;
            }
            StartCoroutine(Look());
        }
        /// A check of its own is running: AutoPlay keeps its hands off.
        public bool BotHolds { get; private set; }

        /// The reels are grey exactly from the start of a wave to its first spin.
        void BotCheckGrey(AutoPlay ap)
        {
            if (!run.slot.hasBoard || bombMode) return;
            bool want = run.spinsThisWave == 0;
            if (want && (arrowBtn[0].interactable || arrowBtn[1].interactable || arrowBtn[2].interactable || hintCol >= 0)) { ap.Log("wave " + run.wave + ": the Nudge works before the first spin FAILED"); AutoPlay.Errors++; }
            if (want && run.BombUnlocked)
            {   // no Bomb on the symbols of the last wave
                bombTool.onClick.Invoke();
                if (bombMode || bombTool.interactable) { ap.Log("wave " + run.wave + ": the bomb works before the first spin FAILED"); AutoPlay.Errors++; bombMode = false; }
                else if (run.bombCharges > 0) ap.Log("wave " + run.wave + ": the bomb waits for the first spin ok");
            }
            for (int i = 0; i < 9; i++)      // a spent mask is always grey, the held Joker never
                if (run.slot.board[i] != SlotMachine.Mask && (sym[i].material == Art.GreyUI) != (want && !(run.slot.JokerHeld && i == SlotMachine.Center))) { ap.Log("wave " + run.wave + ", spins " + run.spinsThisWave + ": reels " + (want ? "not grey" : "still grey") + " FAILED"); AutoPlay.Errors++; return; }
        }

        RectTransform botWarn; float botWarnT; int botWarnShots;
        /// Four moments of the boss warning, and a finger on SPIN that must not get through.
        void BotWarning(AutoPlay ap)
        {
            float now = Time.realtimeSinceStartup;
            if (botWarn != warning) { botWarn = warning; botWarnT = now; botWarnShots = 0; }
            float[] when = { 0.1f, 0.5f, 1.1f, 1.6f };
            if (botWarnShots >= when.Length || now - botWarnT < when[botWarnShots]) return;
            ap.Shot("run" + run.camp.index + "_boss_warning" + botWarnShots++);
            if (botWarnShots != 2) return;
            var data = new UnityEngine.EventSystems.PointerEventData(UnityEngine.EventSystems.EventSystem.current) { position = Game.I.cam.WorldToScreenPoint(spinBtn.RT().TransformPoint(spinBtn.RT().rect.center)) };
            var hits = new System.Collections.Generic.List<UnityEngine.EventSystems.RaycastResult>();
            foreach (var g in Game.I.canvas.GetComponentsInChildren<GraphicRaycaster>()) g.Raycast(data, hits);
            bool ok = hits.Count > 0 && hits[0].gameObject.transform.IsChildOf(warning);
            ap.Log("boss warning takes the taps: " + (ok ? "ok" : "FAILED")); if (!ok) AutoPlay.Errors++;
        }

        int botWaitWave; float botWaitT;
        /// False until this wave's Ready phase has been on screen for some seconds.
        bool BotWait(float sec)
        {
            if (botWaitWave != run.wave) { botWaitWave = run.wave; botWaitT = Time.realtimeSinceStartup; }
            return Time.realtimeSinceStartup - botWaitT >= sec;
        }

        /// The symbol with the most copies on the reels.
        int BotBombCell()
        {
            int best = 0, bn = 0;
            for (int i = 0; i < 9; i++) { int n = 0; foreach (int s in run.slot.board) if (s == run.slot.board[i]) n++; if (n > bn && run.slot.CanBomb(run.slot.board[i])) { bn = n; best = i; } }
            return best;
        }

        public void BotStep(AutoPlay ap)
        {
            botAp = ap;
            switch (phase)
            {
                case RunPhase.Ready:
                {
                    if (spinning || EvolveDue) return;
                    if (warning) { BotWarning(ap); return; }
                    string tag = "run" + run.camp.index;
                    if (!run.tutorial && !botFastDone && BotFastAbsorb(ap)) return;
                    if (!run.tutorial && !botCardsDone) { BotOwnedCards(ap); return; }
                    if (run.wave == 1) ap.ShotOnce(tag + "_ready_start");
                    if (run.wave == 2 && run.spinsThisWave == 0 && !BotWait(1.6f)) return;      // the panel is in place and the banner is gone
                    if (run.wave == 2) ap.ShotOnce(tag + (run.spinsThisWave == 0 ? "_w2_reels_grey" : "_w2_reels_spun"));
                    BotCheckGrey(ap);
                    if (run.units.Count == run.unitLimit) ap.ShotOnce(tag + "_at_limit"); else if (run.OverLimit) ap.ShotOnce(tag + "_over_limit");
                    if (AutoPlay.Quick && !run.tutorial && run.units.Count > 0)
                    {
                        int to = run.camp.waves == 8 ? (run.wave == 3 ? 4 : run.wave == 5 ? 8 : 0) : run.wave == 3 ? 5 : run.wave == 6 ? 10 : run.wave == 11 && run.camp.waves == 15 ? 15 : 0;
                        if (to > run.wave)
                        {
                            run.wave = to;
                            for (int d = 0; d < 5; d++) if (!run.units.Exists(x => x.deckIdx == d)) run.PlaceNew(d);
                            foreach (var p in run.units) { p.xp = Mathf.Max(p.xp, Db.XpFor(to >= 15 || to == 8 ? 15 : to >= 10 ? 10 : 5)); while (p.NeedsPick) p.picks.Add(run.Rand(2)); }
                            RefreshHud(); RefreshBoard(); RefreshSlotUI();
                            if (run.WaveKind == WaveType.Boss) BossWarning(null);
                            return;
                        }
                    }
                    if (bombMode) { cellBtn[BotBombCell()].onClick.Invoke(); return; }
                    // the sacrifice lesson: look at it, and a tap on a hero must not open its sheet
                    if (tutStep == TutMerge && Tutorial.Active && !botLesson)
                    {
                        if (botLessonT == 0f) botLessonT = Time.realtimeSinceStartup;
                        float el = Time.realtimeSinceStartup - botLessonT;
                        if (el > 0.5f) ap.ShotOnce(tag + "_lesson_a");
                        if (el > 0.9f) ap.ShotOnce(tag + "_lesson_b");
                        if (el < 1.8f) return;
                        botLesson = true;
                        int had = Popup.open.Count;
                        Vector2 on = BotScreen(run.units[0].pos);
                        BoardDown(on); BoardUp(on);
                        bool quiet = Popup.open.Count == had && Tutorial.Active;
                        ap.Log("sacrifice lesson at " + run.units.Count + "/" + run.unitLimit + ", tap on a hero opens nothing: " + (quiet ? "ok" : "FAILED")); if (!quiet) AutoPlay.Errors++;
                        ap.ShotOnce(tag + "_lesson_c");
                        return;
                    }
                    // the second half of the lesson: another hero is refused, one of the same kind is taken
                    if (tutStep == TutTwin && Tutorial.Active)
                    {
                        if (botTwin == 0) { botTwin = 1; botLessonT = Time.realtimeSinceStartup; }
                        if (Time.realtimeSinceStartup - botLessonT < 1.2f) return;
                        ap.ShotOnce(tag + "_lesson_twin");
                        var pair = LessonPair(botTwin == 2); int n = run.units.Count;
                        if (botTwin == 1)
                        {
                            botTwin = 2; botLessonT = Time.realtimeSinceStartup;
                            if (pair == null) return;
                            BotDrag(BotScreen(pair.Value.victim.pos), BotScreen(pair.Value.keep.pos), tag + "_lesson_twin_wrong");
                            bool kept = run.units.Count == n && tutStep == TutTwin && Tutorial.Active;
                            ap.Log("twin lesson refuses another hero: " + (kept ? "ok" : "FAILED")); if (!kept) AutoPlay.Errors++;
                            return;
                        }
                        int all = pair.Value.keep.xp + pair.Value.victim.xp + run.TwinBonus; var stays = pair.Value.keep;
                        BotDrag(BotScreen(pair.Value.victim.pos), BotScreen(stays.pos), tag + "_lesson_twin_drag");
                        bool fed = run.units.Count == n - 1 && stays.xp == all && tutTwinDone;
                        ap.Log("twin lesson takes the same hero: " + (fed ? "ok" : "FAILED")); if (!fed) AutoPlay.Errors++;
                        ap.ShotOnce(tag + "_lesson_twin_done");
                        return;
                    }
                    // feed: twins at once, anybody when the field is full
                    if (run.units.Count > 1 && (tutStep == TutMerge || !Tutorial.Active))
                    {
                        // raise one hero to its third form, then the next one
                        HeroPiece top = null;
                        foreach (var p in run.units) if (p.level < 10 && (top == null || p.level > top.level)) top = p;
                        if (top == null || top.level < 2) foreach (var p in run.units) if (p.level >= 10 && p.level < Db.MaxLevel && run.units.Count > 5) top = p;
                        if (top == null) top = run.units[0];
                        HeroPiece v = null;
                        foreach (var p in run.units) if (p != top && p.deckIdx == top.deckIdx && run.units.Count > 3 && Save.HasFlag("tut_sacrifice")) v = p;   // first fill the field once: the lesson starts there
                        if (v == null && (run.OverLimit || tutStep == TutMerge)) foreach (var p in run.units) if (p != top && (v == null || p.level < v.level)) v = p;
                        if (v != null && run.CanAbsorb(v, top))
                        {
                            BotDrag(BotScreen(v.pos), BotScreen(top.pos), tag + "_absorb_drag");
                            ap.ShotOnce(tag + "_absorbed");
                            return;
                        }
                    }
                    if (Tutorial.Active && run.tutorial && tutStep != TutDone && tutStep != TutFreeSpins && tutStep != TutW2Free) return;   // a forced step is handled by AutoPlay
                    var slot = run.slot;
                    bool free = !run.tutorial || tutStep == TutDone;
                    // once per run: move a hero to a free spot of the zone, then look at its sheet
                    if (free && !botMoved && run.units.Count > 0)
                    {
                        botMoved = true;
                        // hold a hero over SELL, then let the drag be cancelled
                        Vector2 at = BotScreen(run.units[0].pos);
                        BoardDown(at); BoardDrag(at + new Vector2(60, 60)); BoardDrag(Game.I.cam.WorldToScreenPoint(spinBtn.RT().TransformPoint(spinBtn.RT().rect.center)));
                        BotHeldShot(tag + "_sell_drag");
                        CancelDrag();
                        BotDrag(BotScreen(run.units[0].pos), BotScreen(new Vector2(Db.ZoneXMin + 0.5f, Db.ZoneYMin + 0.5f)), tag + "_dragging");
                        ap.ShotOnce(tag + "_moved");
                        ShowUnit(run.units[0]);
                        return;
                    }
                    if (free && slot.hasBoard)
                    {
                        if (slot.hintValid && run.NudgeReady) { arrowBtn[slot.hintIndex].onClick.Invoke(); ap.ShotOnce(tag + "_nudge"); return; }
                        if (run.BombReady && !run.CanAffordSpin) { bombTool.onClick.Invoke(); ap.ShotOnce(tag + "_bomb_mode"); return; }
                    }
                    if (run.CanAffordSpin && !run.OverLimit) { spinBtn.onClick.Invoke(); return; }
                    if (botShotWave != run.wave && (run.wave <= 3 || run.wave % 5 == 0)) { botShotWave = run.wave; ap.Shot("run" + run.camp.index + "_w" + run.wave + "_ready_end"); }
                    botBattleShots = 0; botBattleT = Time.realtimeSinceStartup;
                    battleBtn.onClick.Invoke();
                    break;
                }
                case RunPhase.Battle:
                {
                    if (sim != null && sim.overrun) ap.ShotOnce("run" + run.camp.index + "_w" + run.wave + "_heart_lost" + run.hearts);
                    bool key = run.wave == 1 || run.wave % 5 == 0 || run.wave == run.camp.waves;
                    float el = Time.realtimeSinceStartup - botBattleT;
                    if (key && botBattleShots < 5 && el > 0.7f + botBattleShots * 1.2f)
                    {
                        botBattleShots++;
                        ap.Shot("run" + run.camp.index + "_w" + run.wave + "_battle" + botBattleShots);
                    }
                    break;
                }
                case RunPhase.WaveEnd:
                {
                    if (!sim.overrun && run.wave != 1 && run.wave != 5 && run.wave != run.camp.waves) break;
                    // the team celebrates, then the banner, then everybody is back at the start
                    if (botBattleShots < 10) { botBattleShots = 10; botBattleT = Time.realtimeSinceStartup; }
                    float[] when = { 0.35f, 0.6f, 0.85f, 1.1f, CheerTime + 0.4f, CheerTime + WaveEndWait + 0.25f };
                    int shot = botBattleShots - 10;
                    if (shot < when.Length && Time.realtimeSinceStartup - botBattleT > when[shot]) { botBattleShots++; ap.Shot("run" + run.camp.index + "_w" + run.wave + "_end" + shot); }
                    break;
                }
                case RunPhase.Cards:
                {
                    if (!OverlayReady(0.5f)) return;
                    if (run.wave == 1 || run.wave == 5) ap.ShotOnce("run" + run.camp.index + "_w" + run.wave + "_cards");
                    var btns = overlay.GetComponentsInChildren<Button>();
                    if (btns.Length > 0)
                    {
                        ap.Log("camp " + run.camp.index + " wave " + run.wave + " cleared, hearts " + run.hearts + ", gold " + run.gold + ", heroes " + run.units.Count);
                        // the first card it can pay for, else SKIP (the last button)
                        int buy = -1;
                        for (int i = 0; i < botOffer.Count && buy < 0; i++) if (run.CanBuy(botOffer[i])) buy = i;
                        btns[buy >= 0 ? buy : btns.Length - 1].onClick.Invoke();
                    }
                    break;
                }
                case RunPhase.Result:
                {
                    if (!OverlayReady(1f)) return;
                    if (ap.ShotOnce("run" + run.camp.index + "_result_" + run.wavesCleared)) { ap.Log("camp " + run.camp.index + " result: waves " + run.wavesCleared + "/" + run.camp.waves + " hearts " + run.hearts + " gold " + run.goldEarned); return; }
                    var btns = overlay.GetComponentsInChildren<Button>();
                    if (btns.Length > 0) btns[btns.Length - 1].onClick.Invoke();
                    break;
                }
            }
        }
    }
}
