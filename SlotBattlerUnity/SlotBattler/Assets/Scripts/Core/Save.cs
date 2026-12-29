using System;
using System.Collections.Generic;
using UnityEngine;

namespace SB
{
    [Serializable] public class HeroSave { public string id; public int level = 1; public int star = 0; public int souls = 0; }
    [Serializable] public class Counter { public string key; public int value; }

    [Serializable]
    public class SaveData
    {
        public int version = 1;
        // currencies
        public long gold = 0, diamond = 0;
        public int energy = Db.EnergyMax;
        public long energyTs;                 // unix seconds of the last regen tick
        public int tokenUp, tokenBreak, keySummon, medalTanker, medalAttacker, medalSupport;
        // heroes
        public List<HeroSave> heroes = new List<HeroSave>();
        public List<string> deck = new List<string>();
        // campaign
        public int campCleared;               // highest cleared camp index (0 = none)
        public List<int> campBestWave = new List<int>();   // waves cleared per camp (index camp-1)
        public List<int> campChestMask = new List<int>();  // claimed star chests per camp (bit 0..2)
        // onboarding
        public List<string> flags = new List<string>();
        // counters
        public List<Counter> stats = new List<Counter>();      // lifetime
        public List<Counter> daily = new List<Counter>();      // reset each day
        public string dailyDate = "";
        public List<string> dailyClaimed = new List<string>();
        public int dailyChestMask;
        public List<string> achClaimed = new List<string>();
        // daily login
        public int loginDay;                  // number of days already claimed
        public string loginLastClaim = "";
        // patrol
        public long patrolTs;
        // summon
        public int summonCount, summonSinceRare;
        // settings
        public bool sfxOn = true, musicOn = true, speed2, showFps;
        public bool speed4;                   // test speed, on top of speed2
    }

    public static class Save
    {
        const string Key = "slotbattler_save_v1";
        public static SaveData D;
        public static bool persist = true; // false in headless simulations

        public static long Now => DateTimeOffset.UtcNow.ToUnixTimeSeconds();
        public static string Today => DateTime.Now.ToString("yyyy-MM-dd");

        public static void Load()
        {
            D = null;
            if (persist && PlayerPrefs.HasKey(Key))
            {
                try { D = JsonUtility.FromJson<SaveData>(PlayerPrefs.GetString(Key)); }
                catch (Exception e) { Debug.LogWarning("Save corrupt, resetting: " + e.Message); }
            }
            if (D == null) D = NewGame();
            Fix();
        }

        /// Automated play-throughs start from a prepared profile (AutoPlay); null in the real game.
        public static Action<SaveData> devProfile;

        public static SaveData NewGame()
        {
            var d = new SaveData();
            d.gold = 300; d.diamond = 100; d.tokenUp = 3;
            d.energy = Db.EnergyMax; d.energyTs = Now; d.patrolTs = Now;
            foreach (var id in Db.StarterDeck) { d.heroes.Add(new HeroSave { id = id }); d.deck.Add(id); }
            devProfile?.Invoke(d);
            return d;
        }

        static void Fix()
        {
            if (D.heroes == null) D.heroes = new List<HeroSave>();
            if (D.deck == null) D.deck = new List<string>();
            // five heroes are there from the start: progress on heroes of an older version moves over, best first
            var old = D.heroes.FindAll(h => !Db.IsHero(h.id));
            D.heroes.RemoveAll(h => !Db.IsHero(h.id));
            old.Sort((a, b) => b.level != a.level ? b.level.CompareTo(a.level) : b.star.CompareTo(a.star));
            int k = 0;
            foreach (var id in Db.StarterDeck)
            {
                if (GetHero(id) != null) continue;
                var n = new HeroSave { id = id };
                if (k < old.Count) { n.level = Mathf.Max(1, old[k].level); n.star = old[k].star; n.souls = old[k].souls; k++; }
                D.heroes.Add(n);
            }
            // the team: 5 different heroes the player owns
            var seen = new HashSet<string>();
            D.deck.RemoveAll(id => GetHero(id) == null || !seen.Add(id));
            if (D.deck.Count > 5) D.deck.RemoveRange(5, D.deck.Count - 5);
            foreach (var id in Db.StarterDeck) if (D.deck.Count < 5 && !D.deck.Contains(id)) D.deck.Add(id);
            SyncHeroes();
            while (D.campBestWave.Count < Db.Camps.Count) D.campBestWave.Add(0);
            while (D.campChestMask.Count < Db.Camps.Count) D.campChestMask.Add(0);
            if (D.energyTs == 0) D.energyTs = Now;
            if (D.patrolTs == 0) D.patrolTs = Now;
        }

        /// Heroes join as camps are cleared. A new one arrives at the average rank of the team, so it can be used right away.
        public static void SyncHeroes()
        {
            foreach (var h in Db.Heroes)
            {
                if (GetHero(h.id) != null || (D.campCleared < h.unlock && !HasFlag("debug_unlock"))) continue;
                int sum = 0; foreach (var id in D.deck) { var o = GetHero(id); sum += o != null ? o.level : 1; }
                D.heroes.Add(new HeroSave { id = h.id, level = Mathf.Clamp(sum / Mathf.Max(1, D.deck.Count), 1, Db.LevelCap(0)) });
            }
        }

        public static void Write()
        {
            if (!persist || D == null) return;
            PlayerPrefs.SetString(Key, JsonUtility.ToJson(D));
            PlayerPrefs.Save();
        }

        public static void Reset()
        {
            if (persist) PlayerPrefs.DeleteKey(Key);      // an automated run must never touch the real save
            D = NewGame(); Fix(); Write();
        }

        public static HeroSave GetHero(string id) { foreach (var h in D.heroes) if (h.id == id) return h; return null; }
        public static bool HasFlag(string f) => D.flags.Contains(f);
        public static void SetFlag(string f) { if (!D.flags.Contains(f)) { D.flags.Add(f); Write(); } }

        public static int Get(List<Counter> list, string key) { foreach (var c in list) if (c.key == key) return c.value; return 0; }
        public static void Add(List<Counter> list, string key, int n)
        {
            foreach (var c in list) if (c.key == key) { c.value += n; return; }
            list.Add(new Counter { key = key, value = n });
        }
        public static void SetMax(List<Counter> list, string key, int v)
        {
            foreach (var c in list) if (c.key == key) { if (v > c.value) c.value = v; return; }
            list.Add(new Counter { key = key, value = v });
        }
    }
}
