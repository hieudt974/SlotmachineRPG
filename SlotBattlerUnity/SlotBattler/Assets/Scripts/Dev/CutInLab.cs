using System.Collections;
using System.Collections.Generic;
using UnityEngine;
using UnityEngine.EventSystems;
using UnityEngine.UI;

namespace SB
{
    /// Cut-in test (Settings > Cut-in test, scene Assets/Scenes/CutInTest.unity, menu SlotBattler > Open cut-in test scene).
    /// Plays the evolution cut-in of every hero and form over the real field. The timeline can be dragged, - and + go picture by
    /// picture, SPEED slows it down, FREEZE stops it, AUTO goes through all of them, POPUP shows the skill choice after it as in
    /// a run. Every cut has a fixed number, to talk about it. Nothing here is written to the save.
    public class CutInLab : MonoBehaviour
    {
        public const string SceneName = "CutInTest";
        public static CutInLab I;

        static readonly float[] Speeds = { 1f, 0.5f, 0.25f, 0.1f };
        const float BarH = 266f, TextW = 850f, Lead = 0.45f, StepTime = 1f / 30f;
        static int index;                    // the cut on screen; kept while the app runs
        public static int Count => Db.Heroes.Count * (Db.MaxForm - 1);
        static HeroDef Hero(int n) => Db.Heroes[n / (Db.MaxForm - 1)];
        static int Form(int n) => n % (Db.MaxForm - 1) + 2;

        int speedIdx;
        bool frozen, auto, popup, playing;
        float wait = -1f;                    // time until the cut-in begins, the field is seen first
        float seekTo = -1f;                  // begin at this moment and stand still
        float idle, last, len = 1f, beat;    // last: the moment shown, kept when the cut-in is over
        HeroPiece piece;
        RectTransform bar, fill, mark, knob;
        PixelLabel title, note, clock;
        Button autoBtn, speedBtn, freezeBtn, popupBtn;

        bool Busy => wait >= 0f || CutIn.On;

        public static void Begin()
        {
            if (I) return;
            I = UI.Rect(Game.I.screenLayer, "CutInLab").Fill().gameObject.AddComponent<CutInLab>();
            I.Build();
            I.Play(index);
        }

        public static void Close()
        {
            if (!I) return;
            var go = I.gameObject;
            I.Clean();
            I = null;
            Destroy(go);
        }

        void OnDestroy() { if (I == this) { Clean(); I = null; } }

        void Clean()
        {
            StopCut();
            if (bar) Destroy(bar.gameObject);
            Tw.Rate = 1f; Time.timeScale = 1f;
        }

        // ------------------------------------------------------------------ bar
        void Build()
        {
            // a layer above the popups: the cut-in takes every tap below it
            bar = UI.Panel(Game.I.topLayer, "panel_dark", true, "cutlab").BottomBar(Game.I.SafeBottom + 4, BarH, 6, 6).RT();
            bar.gameObject.AddComponent<FieldSkin>();
            var b = bar;
            UI.Btn(b, "btn_blue", "<", () => Play(index - 1), 4).TL(14, 12, 84, 78);
            UI.Btn(b, "btn_blue", ">", () => Play(index + 1), 4).TR(14, 12, 84, 78);
            title = UI.Label(b, "", 3, Pal.Yellow, TextAnchor.MiddleLeft, true, true).TL(112, 8, TextW, 40);
            title.wrap = false;
            note = UI.Label(b, "", 2, Color.white, TextAnchor.MiddleLeft, false, true).TL(112, 50, 560, 38);
            clock = UI.Label(b, "", 2, Pal.Cyan, TextAnchor.MiddleRight, true, true).TR(112, 50, 280, 38);
            note.wrap = clock.wrap = false;

            // timeline: the yellow mark is the blow
            UI.Btn(b, "btn_blue", "-", () => Seek(last - StepTime), 4).TL(14, 100, 84, 72);
            UI.Btn(b, "btn_blue", "+", () => Seek(last + StepTime), 4).TR(14, 100, 84, 72);
            var line = UI.Solid(b, new Color(0f, 0f, 0f, 0.001f), true, "timeline").TopBar(100, 72, 124, 124).RT();
            line.gameObject.AddComponent<CutInTimeline>().onSeek = k => Seek(k * len);
            UI.Solid(line, new Color(0f, 0f, 0f, 0.55f)).Fill(0, 26, 0, 26);
            fill = UI.Solid(line, Pal.Cyan).RT();
            mark = UI.Solid(line, Pal.Yellow).RT();
            knob = UI.Solid(line, Color.white).RT();

            float x = 14;
            Button Add(string skin, string text, System.Action act, float w)
            {
                var btn = UI.Btn(b, skin, text, act, 3).TL(x, 182, w, 72);
                x += w + 8;
                return btn;
            }
            Add("btn_green", "REPLAY", () => Play(index), 184);
            autoBtn = Add("btn_grey", "AUTO", () => { auto = !auto; idle = 0f; if (auto && !Busy) Play(index); else Refresh(); }, 124);
            speedBtn = Add("btn_blue", "x1", () => { speedIdx = (speedIdx + 1) % Speeds.Length; Refresh(); }, 124);
            freezeBtn = Add("btn_grey", "FREEZE", () => { if (frozen) Unfreeze(); else Seek(last); }, 178);
            popupBtn = Add("btn_grey", "POPUP", () => { popup = !popup; Play(index); }, 156);
            Add("btn_yellow", "LIST", ShowList, 120);
            Add("btn_red", "EXIT", () => Game.I.ShowHome(), 112);
        }

        void Refresh()
        {
            var h = Hero(index); int form = Form(index);
            title.text = (index + 1) + "/" + Count + "  " + h.name.ToUpperInvariant() + ": " + h.forms[form - 1];
            title.scale = 3;
            if (title.PreferredWidth() > TextW) title.scale = 2;
            note.text = "Form " + (form - 1) + " to form " + form + ", at level " + Db.EvolveLevel[form - 2];
            void On(Button btn, bool on) => btn.image.sprite = FieldSkin.Panel(on ? "btn_green" : "btn_grey");
            On(autoBtn, auto); On(freezeBtn, frozen); On(popupBtn, popup);
            speedBtn.SetText("x" + Speeds[speedIdx]);
            ApplySpeed(); ShowTime();
        }

        void ShowTime()
        {
            clock.text = last.ToString("0.00") + " / " + len.ToString("0.00") + " s";
            void Put(RectTransform rt, float from, float to, float w, float inset)
            {
                rt.anchorMin = new Vector2(from, 0f); rt.anchorMax = new Vector2(to, 1f); rt.pivot = new Vector2(0.5f, 0.5f);
                rt.offsetMin = new Vector2(-w / 2f, inset); rt.offsetMax = new Vector2(w / 2f, -inset);
            }
            float k = Mathf.Clamp01(last / len), m = Mathf.Clamp01(beat / len);
            Put(fill, 0f, k, 0f, 26f); Put(mark, m, m, 8f, 12f); Put(knob, k, k, 16f, 8f);
        }

        void ShowList()
        {
            auto = false; Refresh();
            var p = new Popup("CUT-INS", 1000, 1480, field: true);
            p.panel.C(0, 118, 1000, 1480);       // the bar below stays free
            for (int h = 0; h < Db.Heroes.Count; h++)
            {
                float y = 4 + h * 134;
                MetaUi.Portrait(p.body, Db.Heroes[h].Sprite(1), 120).TL(0, y, 120, 120);
                for (int f = 0; f < Db.MaxForm - 1; f++)
                {
                    int n = h * (Db.MaxForm - 1) + f;
                    var b = UI.Btn(p.body, n == index ? "btn_green" : "btn_blue", null, () => Play(n));
                    b.TL(136 + f * 270, y, 260, 120);
                    UI.Label(b.transform, (n + 1) + "  " + Db.Heroes[h].forms[f + 1], 2, Color.white, TextAnchor.MiddleCenter, true, true).Fill(10, 14, 10, 8);
                }
            }
        }

        // ------------------------------------------------------------------ playing
        static void StopCut() { if (CutIn.On) DestroyImmediate(CutIn.I.gameObject); }

        /// Every cut starts on a fresh field: whatever the last one was still showing is gone.
        public void Play(int n) { Open(n); wait = Lead; Refresh(); }

        void Open(int n)
        {
            index = (n % Count + Count) % Count;
            idle = 0f; frozen = playing = false; seekTo = -1f; last = 0f; wait = -1f;
            StopCut();
            Popup.CloseAll();
            if (Game.I.run) Game.I.run.Dispose();
            foreach (Transform t in Game.I.topLayer) if (t.name == "banner" || t.name == "toast" || t.name == "fly") Destroy(t.gameObject);
            Game.I.run = new GameObject("Run").AddComponent<RunController>();
            piece = Game.I.run.BeginCutLab(Hero(index), Form(index));
            CutIn.Warm(Hero(index), Form(index));
        }

        void StartCut()
        {
            wait = -1f;
            if (!Game.I.run.LabCutIn(piece, popup && !auto && seekTo < 0f)) { UI.Toast("No cut-in for this hero"); auto = false; Refresh(); return; }
            playing = true; len = CutIn.I.Len; beat = CutIn.I.Beat;
            if (seekTo >= 0f) { CutIn.I.Seek(seekTo); last = seekTo; seekTo = -1f; }
            ShowTime();
        }

        /// Shows one moment and stays there, also when the cut-in is over already.
        void Seek(float t)
        {
            auto = false;
            t = Mathf.Clamp(t, 0f, len - 0.01f);
            if (!CutIn.On) { Open(index); seekTo = t; StartCut(); }
            else { CutIn.I.Seek(t); last = t; }
            frozen = true;
            Refresh();
        }

        void Unfreeze()
        {
            frozen = false;
            if (CutIn.On) CutIn.I.Release();
            Refresh();
        }

        void ApplySpeed()
        {
            // popups move with the same clock: they must open whatever the speed is
            Tw.Rate = Popup.open.Count > 0 ? 1f : frozen ? 0f : Speeds[speedIdx];
            Time.timeScale = Tw.Rate;
        }

        void Update()
        {
            ApplySpeed();
            if (Popup.open.Count > 0) return;
            if (wait >= 0f && !frozen && (wait -= Time.unscaledDeltaTime) < 0f) StartCut();
            if (CutIn.On) { last = CutIn.I.At; ShowTime(); return; }
            if (playing) { playing = false; frozen = false; last = len; idle = 0f; Refresh(); }
            if (!auto || Busy) return;
            idle += Time.unscaledDeltaTime;
            if (idle > 0.5f) Play(index + 1);
        }

        // ------------------------------------------------------------------ automated check (AutoPlay)
        /// Run by AutoPlay in batch mode (SB_AUTOPLAY_SCENE=CutInTest): four moments of every cut-in, then the controls.
        public static IEnumerator Check(AutoPlay ap, System.Action<string> done)
        {
            void Test(string what, bool ok, string more = "") { ap.Log(what + ": " + (ok ? "ok" : "FAILED") + more); if (!ok) AutoPlay.Errors++; }
            IEnumerator Sleep(float sec) { for (float t = 0; t < sec; t += Time.unscaledDeltaTime) yield return null; }
            IEnumerator Until(System.Func<bool> ok, float max) { for (float t = 0; t < max && !ok(); t += Time.unscaledDeltaTime) yield return null; }
            Test("30 cut-ins", Count == 30, ", " + Count);
            for (int i = 0; i < Count; i++)
            {
                string tag = (i + 1).ToString("00");
                I.Play(i); yield return Until(() => CutIn.On, 3f);
                if (!CutIn.On) { Test("cut " + tag, false, " did not start"); continue; }
                float b = I.beat;
                foreach (float at in new[] { 0.3f, b - 0.04f, b + 0.1f, b + 0.6f })
                {
                    I.Seek(at); yield return null;
                    ap.Shot("cut" + tag + "_" + Mathf.RoundToInt(at * 100f).ToString("000"));
                }
                Test("cut " + tag + " " + Hero(i).name + " " + Form(i), CutIn.On && I.frozen && Mathf.Abs(I.last - (b + 0.6f)) < 0.01f);
            }

            // played through: full speed, then x0.25
            var took = new float[2];
            for (int k = 0; k < 2; k++)
            {
                I.speedIdx = k == 0 ? 0 : 2; I.Play(1); yield return Until(() => CutIn.On, 3f);
                while (CutIn.On && took[k] < 20f) { took[k] += Time.unscaledDeltaTime; yield return null; }
            }
            Test("slow motion", took[1] > took[0] * 3.2f && took[1] < took[0] * 4.8f, ", " + took[0].ToString("0.00") + "s and " + took[1].ToString("0.00") + "s, length " + I.len.ToString("0.00"));
            I.speedIdx = 0;
            // freeze by hand, go on, drag the timeline after the end
            I.Play(6); yield return Until(() => CutIn.On && I.last > 0.5f, 5f);
            I.freezeBtn.onClick.Invoke(); float held = I.last; yield return Sleep(0.6f);
            Test("freeze", CutIn.On && I.last == held); ap.Shot("frozen");
            I.freezeBtn.onClick.Invoke(); yield return Until(() => !CutIn.On, 5f); yield return null;
            Test("freeze ends", !CutIn.On && !I.frozen);
            I.Seek(0.8f); yield return null;
            Test("timeline after the end", CutIn.On && I.frozen && Mathf.Abs(I.last - 0.8f) < 0.01f);
            // a new cut can start in the middle of the last one
            I.Play(2); yield return Until(() => CutIn.On && I.last > 0.3f, 5f); I.Play(3); yield return null;
            Test("interrupted", !CutIn.On && index == 3);
            // AUTO goes on by itself
            I.auto = true; yield return Until(() => index == 4 && CutIn.On, 8f);
            Test("auto", index == 4 && CutIn.On); I.auto = false;
            // with the choice of skills after it, as in a run
            I.popup = true; I.Play(14); yield return Until(() => Popup.open.Count > 0, 8f); yield return Sleep(0.7f);
            ap.Shot("popup"); Test("popup", Popup.open.Count == 1 && !CutIn.On);
            foreach (var b in Popup.open[0].body.GetComponentsInChildren<Button>()) { b.onClick.Invoke(); break; }
            yield return Sleep(0.4f); ap.Shot("picked");
            Test("skill picked", Popup.open.Count == 0 && !I.piece.NeedsPick);
            I.popup = false;
            I.ShowList(); yield return Sleep(0.5f); ap.Shot("list");
            int was = ap.Tall; ap.Resize(2400); yield return null; ap.Shot("list_2400"); I.Play(17); yield return Until(() => CutIn.On, 3f); I.Seek(1.2f); yield return null; ap.Shot("cut_tall"); ap.Resize(was);
            // leave in the middle of a cut-in, come back through the settings
            I.Play(8); yield return Until(() => CutIn.On && I.last > 0.3f, 5f);
            Game.I.ShowHome(); yield return Sleep(1.5f);
            Test("exit", !I && !CutIn.On && !Game.I.run && Game.I.home && Tw.Rate == 1f && Time.timeScale == 1f && Popup.open.Count == 0 && !Game.I.topLayer.Find("cutlab"));
            Test("nothing saved", Meta.Stat("spin") == 0 && Meta.Stat("run") == 0 && Meta.Stat("wave") == 0 && Meta.Stat("merge") == 0);
            SettingsPopup.Show(); yield return Sleep(0.6f); ap.Shot("settings");
            foreach (var b in Popup.open[0].panel.GetComponentsInChildren<Button>()) if (b.LabelOf() && b.LabelOf().text == "Cut-in test") { b.onClick.Invoke(); break; }
            yield return Until(() => I && CutIn.On && I.last > 0.6f, 6f);
            Test("open from the settings", I && CutIn.On && Game.I.run && !Game.I.home);
            ap.Shot("from_settings");
            done("cut-in test done");
        }
    }

    /// Tap or drag: which part of the width is under the finger.
    public class CutInTimeline : MonoBehaviour, IPointerDownHandler, IDragHandler
    {
        public System.Action<float> onSeek;
        public void OnPointerDown(PointerEventData e) => OnDrag(e);
        public void OnDrag(PointerEventData e)
        {
            var rt = (RectTransform)transform;
            if (RectTransformUtility.ScreenPointToLocalPointInRectangle(rt, e.position, e.pressEventCamera, out var p)) onSeek?.Invoke(Mathf.Clamp01((p.x - rt.rect.xMin) / rt.rect.width));
        }
    }

    /// The part of a run the cut-in test needs.
    public partial class RunController
    {
        /// The field with the hero that has just reached this form, and two others. No battles, no tutorial, no statistics.
        public HeroPiece BeginCutLab(HeroDef hero, int form)
        {
            lab = true;
            var deck = new List<string> { hero.id };
            foreach (var id in Db.StarterDeck) if (id != hero.id && deck.Count < 5) deck.Add(id);
            run = new RunState(Db.Camp(1), deck, 7) { wave = 2 };
            run.BeginWave();
            var p = new HeroPiece { xp = Db.XpFor(Db.EvolveLevel[form - 2]), pos = new Vector2(0f, Db.RowY[1]) };
            while (p.picks.Count < form - 2) p.picks.Add(0);
            run.units.Add(p);
            for (int i = 1; i <= 2; i++) run.units.Add(new HeroPiece { deckIdx = i, pos = new Vector2(i == 1 ? -3f : 3f, Db.RowY[0]) });
            BuildWorld();
            BuildHud();
            BuildSlotPanel();
            FitScreen();
            camBottom = ReadyBottom;
            Game.I.SetCameraBottom(camBottom);
            phase = RunPhase.Ready;
            RefreshHud(); RefreshCardStrip(); RefreshBoard(); RefreshSlotUI(true);
            slotPanel.gameObject.AddComponent<CanvasGroup>().blocksRaycasts = false;
            return p;
        }

        /// The cut-in of the hero alone, or the way it is in a run: with the choice of skills after it.
        public bool LabCutIn(HeroPiece p, bool choice)
        {
            if (choice) { ShowEvolve(p); return CutIn.On; }
            return CutIn.Play(run.deck[p.deckIdx], p.Form, null, () => shakeT = Mathf.Max(shakeT, 0.2f));
        }
    }
}
