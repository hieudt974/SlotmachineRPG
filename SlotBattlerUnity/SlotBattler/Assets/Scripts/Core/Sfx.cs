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
        static AudioSource music;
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

        public static void Music(string name)
        {
            if (mute) return;
            Init();
            curMusic = name;
            if (Save.D == null || !Save.D.musicOn || string.IsNullOrEmpty(name)) { music.Stop(); return; }
            var c = Clip(name);
            if (!c) { music.Stop(); return; }
            if (music.clip == c && music.isPlaying) return;
            music.clip = c; music.volume = 0.35f; music.Play();
        }

        public static void RefreshMusic() { Music(curMusic); }
    }
}
