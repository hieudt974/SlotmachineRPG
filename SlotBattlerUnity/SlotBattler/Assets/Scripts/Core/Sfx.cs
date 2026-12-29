using System.Collections;
using System.Collections.Generic;
using UnityEngine;

namespace SB
{
    /// Sound effects + music from Resources/Audio. Missing clips are ignored.
    public static class Sfx
    {
        static readonly Dictionary<string, AudioClip> clips = new Dictionary<string, AudioClip>();
        static readonly Dictionary<string, float> lastPlay = new Dictionary<string, float>();
        static AudioSource[] pool;
        const float MusicVolume = 0.2f;   // well under the effects
        static readonly Dictionary<AudioClip, float> musicPos = new Dictionary<AudioClip, float>();
        static AudioSource music;
        static AudioClip wanted;
        static Coroutine fade;
        static int next;
        static string curMusic;
        public static bool mute;   // headless simulation

        static void Init()
        {
            if (pool != null && pool[0]) return;
            var host = Runner.I.gameObject;
            pool = new AudioSource[10];
            for (int i = 0; i < pool.Length; i++) { pool[i] = host.AddComponent<AudioSource>(); pool[i].playOnAwake = false; }
            music = host.AddComponent<AudioSource>(); music.loop = true; music.playOnAwake = false;
            wanted = null; fade = null;
        }

        static AudioClip Clip(string name)
        {
            if (!clips.TryGetValue(name, out var c)) { c = Resources.Load<AudioClip>("Audio/" + name); clips[name] = c; }
            return c;
        }

        public static void Play(string name, float vol = 1f, float pitchVar = 0.04f)
        {
            if (mute || Save.D == null || !Save.D.sfxOn) return;
            var c = Clip(name);
            if (!c) return;
            float now = Time.unscaledTime;
            if (lastPlay.TryGetValue(name, out var t) && now - t < 0.05f) return;
            lastPlay[name] = now;
            Init();
            var s = pool[next]; next = (next + 1) % pool.Length;
            s.pitch = 1f + Random.Range(-pitchVar, pitchVar);
            s.volume = vol * 0.8f;
            s.clip = c; s.Play();
        }

        /// Fades to this loop (null = silence). A loop goes on from where it was left: the slot and the battle take turns every wave.
        public static void Music(string name)
        {
            if (mute) return;
            Init();
            curMusic = name;
            var c = Save.D == null || !Save.D.musicOn || string.IsNullOrEmpty(name) ? null : Clip(name);
            if (c == wanted && (!c || music.isPlaying)) return;
            wanted = c;
            if (fade != null) Runner.I.StopCoroutine(fade);
            fade = Runner.I.StartCoroutine(MusicTo(c));
        }

        static IEnumerator MusicTo(AudioClip c)
        {
            if (music.isPlaying && music.clip != c)
            {
                while (music.volume > 0f) { music.volume -= MusicVolume * Time.unscaledDeltaTime / 0.35f; yield return null; }
                musicPos[music.clip] = music.time;
                music.Stop();
            }
            if (!c) yield break;
            if (!music.isPlaying)
            {
                music.clip = c; music.volume = 0f; music.Play();
                if (musicPos.TryGetValue(c, out var t)) music.time = t;
            }
            while (music.volume < MusicVolume) { music.volume = Mathf.Min(MusicVolume, music.volume + MusicVolume * Time.unscaledDeltaTime / 0.8f); yield return null; }
        }

        public static void RefreshMusic() { Music(curMusic); }
    }
}
