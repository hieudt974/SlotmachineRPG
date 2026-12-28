using System.Collections;
using System.Collections.Generic;
using UnityEngine;
using UnityEngine.UI;

namespace SB
{
    /// Slot card test (Settings > Card effects test). The spins themselves are tested in the slot test scene (SlotSandbox).
    /// Plays every situation of LabCase on the real slot machine: the reels are fixed so that the card triggers, all effects are
    /// the ones of the game. SPEED slows them down, FREEZE stops them, AUTO goes through the whole list. After a case the slot
    /// machine can be played by hand with the same cards and real rolls. Nothing here is written to the save.
    public class SlotLab : MonoBehaviour
    {
        /// SB_AUTOPLAY_CASES: "all" or a part of a title, null = the card test is not checked.
        public static string CheckCases
        {
            get { string s = System.Environment.GetEnvironmentVariable("SB_AUTOPLAY_CASES"); return string.IsNullOrEmpty(s) ? null : s; }
        }
        public static SlotLab I;

        static readonly float[] Speeds = { 1f, 0.5f, 0.25f, 0.1f, 2f };
        const float BarH = 178f, TextW = 750f;
        static int index;                    // the case on screen; kept while the app runs
        int speedIdx;
        bool frozen, auto;
        float hurry = 1f;                    // the automated check does not wait for every reel
        float idle;                          // time since the case was over (AUTO)
        Image icon;
        PixelLabel title, note;
        Button autoBtn, speedBtn, freezeBtn;

        static LabCase Case => LabCase.All[index];

        public static void Begin()
        {
            if (I) return;
            Sfx.Music("music_slot");
            I = UI.Rect(Game.I.screenLayer, "SlotLab").Fill().gameObject.AddComponent<SlotLab>();
            I.Build();
            I.Play(index);
        }

        public static void Close()
        {
            if (!I) return;
            var go = I.gameObject;
            I = null;
            Tw.Rate = 1f; Time.timeScale = 1f;
            Destroy(go);
        }

        void OnDestroy() { if (I == this) { I = null; Tw.Rate = 1f; Time.timeScale = 1f; } }

        // ------------------------------------------------------------------ bar
        void Build()
        {
            gameObject.AddComponent<FieldSkin>();
            // over the wall: heroes land on the whole field above it, the slot machine is below
            var bar = UI.Panel(transform, "panel_dark", true, "bar").BottomBar(RunController.PanelH - 4 + Game.I.SafeBottom, BarH, 6, 6);
            var b = bar.transform;
            UI.Btn(b, "btn_blue", "<", () => Play(index - 1), 4).TL(14, 12, 84, 78);
            UI.Btn(b, "btn_blue", ">", () => Play(index + 1), 4).TR(14, 12, 84, 78);
            icon = UI.Img(b, null, false, "card").TL(110, 12, 76, 76);
            title = UI.Label(b, "", 3, Pal.Yellow, TextAnchor.MiddleLeft, true, true).TL(200, 8, TextW, 40);
            title.wrap = false;
            note = UI.Label(b, "", 2, Color.white, TextAnchor.UpperLeft, false, true).TL(200, 48, TextW, 50);

            float x = 14;
            Button Add(string skin, string text, System.Action act, float w)
            {
                var btn = UI.Btn(b, skin, text, act, 3).TL(x, 96, w, 72);
                x += w + 8;
                return btn;
            }
            Add("btn_green", "REPLAY", () => Play(index), 210);
            autoBtn = Add("btn_grey", "AUTO", () => { auto = !auto; idle = 0; Refresh(); }, 150);
            speedBtn = Add("btn_blue", "x1", () => { speedIdx = (speedIdx + 1) % Speeds.Length; Refresh(); }, 150);
            freezeBtn = Add("btn_grey", "FREEZE", () => { frozen = !frozen; Refresh(); }, 200);
            Add("btn_yellow", "LIST", ShowList, 140);
            Add("btn_red", "EXIT", () => Game.I.ShowHome(), 148);
        }

        void Refresh()
        {
            var c = Case;
            icon.enabled = c.Card != null;
            if (icon.enabled) icon.sprite = RunController.Relic(c.Card);
            title.text = (index + 1) + "/" + LabCase.All.Count + "  " + c.title;
            title.scale = 3;
            if (title.PreferredWidth() > TextW) title.scale = 2;
            note.text = c.note;
            autoBtn.image.sprite = FieldSkin.Panel(auto ? "btn_green" : "btn_grey");
            freezeBtn.image.sprite = FieldSkin.Panel(frozen ? "btn_green" : "btn_grey");
            speedBtn.SetText("x" + Speeds[speedIdx]);
            ApplySpeed();
        }

        void ShowList()
        {
            auto = false; Refresh();
            var p = new Popup("CARD EFFECTS", 1000, 1640);
            var content = UI.Scroll(p.body, out var sr);
            sr.RT().Fill();
            var list = LabCase.All;
            for (int i = 0; i < list.Count; i++)
            {
                int n = i;
                var c = list[i];
                var b = UI.Btn(content, i == index ? "btn_green" : "btn_blue", null, () => Play(n));
                b.TL(i % 2 * 472, i / 2 * 104, 464, 96);
                if (c.Card != null) UI.Img(b.transform, RunController.Relic(c.Card, true), false, "card").LC(14, 3, 60, 60);
                var l = UI.Label(b.transform, c.title, 2, Color.white, TextAnchor.MiddleLeft, true, true);
                l.Fill(86, 14, 10, 8);
            }
            UI.SetContentHeight(content, (list.Count + 1) / 2 * 104);
        }

        // ------------------------------------------------------------------ playing
        /// Every case starts on a fresh run: whatever the last one was still showing is gone.
        public void Play(int n)
        {
            int count = LabCase.All.Count;
            index = (n % count + count) % count;
            idle = 0; frozen = false;
            Popup.CloseAll();
            if (Game.I.run) Game.I.run.Dispose();
            var top = Game.I.topLayer;
            foreach (Transform t in top) if (t.name == "banner" || t.name == "toast" || t.name == "fly") Destroy(t.gameObject);
            Refresh();
            Game.I.run = new GameObject("Run").AddComponent<RunController>();
            Game.I.run.BeginLab(Case);
            transform.SetAsLastSibling();
        }

        void ApplySpeed()
        {
            // popups move with the same clock: they must open even while the slot machine is frozen
            Tw.Rate = Popup.open.Count > 0 ? 1f : frozen ? 0f : Speeds[speedIdx] * hurry;
            if (Popup.open.Count == 0) Time.timeScale = Tw.Rate;      // the summon effects on the field
        }

        void Update()
        {
            ApplySpeed();
            if (!auto || !Game.I.run || Game.I.run.LabBusy || Popup.open.Count > 0) return;
            idle += Tw.Dt;
            if (idle > 0.9f) Play(index + 1);
        }

        // ------------------------------------------------------------------ automated check (AutoPlay)
        /// Run by AutoPlay in batch mode (SB_AUTOPLAY_SCENE=SlotTest, SB_AUTOPLAY_CASES=all): every case with a few pictures of each, then the controls.
        public static IEnumerator Check(AutoPlay ap, System.Action<string> done)
        {
            void Test(string what, bool ok, string more = "") { ap.Log(what + ": " + (ok ? "ok" : "FAILED") + more); if (!ok) AutoPlay.Errors++; }
            var list = LabCase.All;
            // SB_AUTOPLAY_CASES=part of a title: only these cases, picture by picture (every 0.05s of the effect)
            string only = CheckCases;
            if (only != null && only != "all")
            {
                for (int i = 0; i < list.Count; i++)
                {
                    if (!list[i].title.Contains(only)) continue;
                    I.Play(i);
                    // the reels at full speed, then slow enough that a picture does not skip anything
                    float begin = Tw.Now, next = begin + 1.2f;
                    while (Game.I.run.LabBusy)
                    {
                        I.hurry = Tw.Now < begin + 1.2f ? 1f : 0.12f;
                        if (Tw.Now >= next) { next += 0.05f; ap.Shot((i + 1).ToString("00") + "_" + Mathf.RoundToInt((Tw.Now - begin) * 100f)); }
                        yield return null;
                    }
                }
                done("cases done");
                yield break;
            }
            I.hurry = 4f;
            for (int i = 0; i < list.Count; i++)
            {
                string tag = (i + 1).ToString("00");
                I.Play(i);
                for (int n = 0; Game.I.run.LabBusy; n++)
                {
                    for (float t = 0; t < 1f && Game.I.run.LabBusy; t += Tw.Dt) yield return null;
                    ap.Shot(tag + "_" + (char)('a' + Mathf.Min(n, 25)));
                }
                int heroes = Game.I.run.run.units.Count;
                Test("case " + tag + " " + list[i].title, list[i].heroes < 0 || heroes == list[i].heroes, ", heroes " + heroes);
            }

            I.hurry = 1f;

            // speed: the same case takes four times as long at x0.25
            var took = new float[2];
            for (int k = 0; k < 2; k++)
            {
                I.speedIdx = k == 0 ? 0 : 2; I.Play(1);
                while (Game.I.run.LabBusy) { took[k] += Time.unscaledDeltaTime; yield return null; }
            }
            Test("slow motion", took[1] > took[0] * 3.4f && took[1] < took[0] * 4.6f, ", " + took[0].ToString("0.0") + "s and " + took[1].ToString("0.0") + "s");
            // freeze in the middle of a bomb, then go on
            I.speedIdx = 0; I.Play(list.FindIndex(c => c.title == "Bomb"));
            while (!Game.I.run.LabAiming) yield return null;
            while (Game.I.run.LabAiming) yield return null;
            for (float t = 0; t < 0.4f; t += Time.unscaledDeltaTime) yield return null;
            I.frozen = true; I.Refresh(); yield return null;
            float at = Tw.Now; ap.Shot("frozen_a");
            for (float t = 0; t < 1f; t += Time.unscaledDeltaTime) yield return null;
            ap.Shot("frozen_b");
            Test("freeze", Tw.Now == at && Game.I.run.LabBusy);
            I.frozen = false; I.Refresh();
            for (float t = 0; Game.I.run.LabBusy && t < 10f; t += Time.unscaledDeltaTime) yield return null;
            Test("freeze ends", !Game.I.run.LabBusy);
            // AUTO goes to the next case, a new case can start in the middle of the last one
            I.Play(1); for (float t = 0; t < 1.6f; t += Time.unscaledDeltaTime) yield return null;
            I.Play(0); I.auto = true;
            for (float t = 0; index == 0 && t < 10f; t += Time.unscaledDeltaTime) yield return null;
            Test("auto", index == 1);
            I.ShowList(); for (float t = 0; t < 0.5f; t += Time.unscaledDeltaTime) yield return null;
            ap.Shot("list");
            // leave, look at the save, come back through the settings
            Game.I.ShowHome(); for (float t = 0; t < 1.5f; t += Time.unscaledDeltaTime) yield return null;
            Test("exit", !I && !Game.I.run && Game.I.home && Tw.Rate == 1f && Time.timeScale == 1f && Popup.open.Count == 0);
            Test("nothing saved", Meta.Stat("spin") == 0 && Meta.Stat("run") == 0 && Meta.Stat("wave") == 0 && !Save.HasFlag("tut_bomb"));
            SettingsPopup.Show(); for (float t = 0; t < 0.6f; t += Time.unscaledDeltaTime) yield return null;
            ap.Shot("settings");
            foreach (var b in Popup.open[0].panel.GetComponentsInChildren<Button>()) if (b.LabelOf() && b.LabelOf().text == "Card effects test") { b.onClick.Invoke(); break; }
            for (float t = 0; t < 1.5f; t += Time.unscaledDeltaTime) yield return null;
            Test("open from the settings", I && Game.I.run && !Game.I.home);
            ap.Shot("from_settings");
            done("slot test done");
        }
    }

    /// The part of a run the slot test needs: starts on the slot machine and presses its buttons.
    public partial class RunController
    {
        bool lab;                             // slot test: no battles, no tutorial, no statistics
        public bool LabBusy { get; private set; }
        public bool LabAiming => bombMode;    // the bomb waits for its symbol

        public void BeginLab(LabCase c)
        {
            lab = LabBusy = true;
            run = c.NewRun(Save.D.deck);
            BuildWorld();
            BuildHud();
            BuildSlotPanel();
            FitScreen();
            camBottom = ReadyBottom;
            Game.I.SetCameraBottom(camBottom);
            phase = RunPhase.Ready;
            RefreshHud(); RefreshCardStrip(); RefreshBoard(); RefreshSlotUI(true);
            StartCoroutine(LabCo(c));
        }

        IEnumerator LabCo(LabCase c)
        {
            // the player's taps must not get between the steps
            var hands = slotPanel.gameObject.AddComponent<CanvasGroup>();
            hands.blocksRaycasts = false;
            yield return Tw.Wait(0.4f);
            foreach (var a in c.acts)
            {
                run.slot.script = a.Script();
                switch (a.what)
                {
                    case LabDo.Spin: yield return SpinCo(); break;
                    case LabDo.Nudge: yield return NudgeCo(a.arg); break;
                    case LabDo.Bomb:
                        ToggleBomb();
                        yield return Tw.Wait(0.8f);
                        yield return BombCo(run.slot.board[a.arg]);
                        break;
                    case LabDo.X2: ToggleX2(); break;
                    case LabDo.Wave:
                        NextWave();
                        if (run.Has("slot_ban_stamp")) yield return LabPick(h => run.stampedHero = h);
                        yield return Tw.Wait(1.3f);
                        break;
                    case LabDo.Win:
                        int stored = run.chalice, essence = run.WinBattle(30f);
                        RefreshPurse();
                        Sfx.Play("wave_clear");
                        WaveEndBanner(false, essence, stored);
                        yield return Tw.Wait(1.3f);
                        break;
                    case LabDo.Crown:
                        PickHeroPopup("OLD CROWN", "Its symbol shows up 5% more often", h => run.favoredHero = h);
                        yield return LabPick(h => run.favoredHero = h);
                        break;
                    case LabDo.Contract:
                        PickHeroPopup("ROYAL CONTRACT", "Its first line each wave summons 2 more", h => run.contractHero = h);
                        yield return LabPick(h => run.contractHero = h);
                        break;
                    case LabDo.Feed:
                    {
                        var v = run.units[1]; var t = run.units[0]; Vector2 from = v.pos;
                        int xp = -t.xp, gain = -t.level; bool same = v.deckIdx == t.deckIdx, evolved = run.Absorb(v, t);
                        v.view.Destroy(); v.view = null; RefreshBoard(); RefreshSlotUI();
                        AbsorbFx(t, from, gain + t.level, xp + t.xp, same, evolved);
                        yield return Tw.Wait(0.8f);
                        break;
                    }
                    case LabDo.Sell:
                    {
                        var s = run.units[0]; run.Sell(s);
                        Fx.Play("coin_burst", s.pos); s.view.Destroy(); s.view = null; Sfx.Play("sell");
                        RefreshBoard(); RefreshSlotUI();
                        yield return Tw.Wait(0.8f);
                        break;
                    }
                }
                run.slot.script = null;
                yield return Tw.Wait(0.6f);
            }
            hands.blocksRaycasts = true;
            LabBusy = false;
        }

        /// The popup that asks for a hero: it can be answered by hand, else the last hero is taken after a while.
        IEnumerator LabPick(System.Action<int> pick)
        {
            var p = Popup.open[Popup.open.Count - 1];
            float t = 0;
            while (p.root && t < 1.8f) { t += Time.unscaledDeltaTime; yield return null; }
            if (!p.root) yield break;
            pick(4);
            Sfx.Play("card_pick");
            p.Close();
            RefreshSlotUI();
        }
    }
}
