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
        public bool sfxOn = true, musicOn = true, speed2;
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

        public static SaveData NewGame()
        {
            var d = new SaveData();
            d.gold = 300; d.diamond = 100; d.tokenUp = 3;
            d.energy = Db.EnergyMax; d.energyTs = Now; d.patrolTs = Now;
            foreach (var id in Db.StarterDeck) { d.heroes.Add(new HeroSave { id = id }); d.deck.Add(id); }
            return d;
        }

        static void Fix()
        {
            if (D.heroes == null) D.heroes = new List<HeroSave>();
            if (D.deck == null) D.deck = new List<string>();
            foreach (var id in Db.StarterDeck) if (GetHero(id) == null) D.heroes.Add(new HeroSave { id = id });
            D.deck.RemoveAll(id => GetHero(id) == null);
            foreach (var h in D.heroes) { if (D.deck.Count >= 5) break; if (!D.deck.Contains(h.id)) D.deck.Add(h.id); }
            while (D.campBestWave.Count < Db.Camps.Count) D.campBestWave.Add(0);
            while (D.campChestMask.Count < Db.Camps.Count) D.campChestMask.Add(0);
            if (D.energyTs == 0) D.energyTs = Now;
            if (D.patrolTs == 0) D.patrolTs = Now;
        }

        public static void Write()
        {
            if (!persist || D == null) return;
            PlayerPrefs.SetString(Key, JsonUtility.ToJson(D));
            PlayerPrefs.Save();
        }

        public static void Reset()
        {
            PlayerPrefs.DeleteKey(Key);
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
