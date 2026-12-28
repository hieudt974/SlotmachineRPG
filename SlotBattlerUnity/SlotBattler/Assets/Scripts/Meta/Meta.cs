using System;
using System.Collections.Generic;
using UnityEngine;

namespace SB
{
    [Serializable]
    public class Reward
    {
        public string type;   // gold, diamond, energy, token_up, token_break, key_summon, medal_tanker, medal_attacker, medal_support, soul, hero
        public int amount;
        public string heroId; // for soul / hero
        public Reward(string type, int amount, string heroId = null) { this.type = type; this.amount = amount; this.heroId = heroId; }
    }

    public class QuestDef
    {
        public string id, desc, stat;
        public int target, points;
        public Reward reward;
    }

    public class SummonResult { public HeroDef hero; public int souls; public bool isNew; }     // isNew: the player did not own the hero before

    /// Out-of-battle rules: currencies, hero growth, summon, quests, daily login, patrol, unlocks.
    /// Pure logic (no UI) so screens only call these methods and refresh.
    public static class Meta
    {
        public static event Action Changed;   // currencies / progress changed -> screens refresh
        public static void NotifyChanged() { Changed?.Invoke(); }

        // ---------------- unlocks (Onboarding Unlock progress) ----------------
        public static readonly string[] Features = { "patrol", "heroes", "speed2", "summon", "bomb", "quests", "login" };
        public static int UnlockCamp(string feature)
        {
            switch (feature)
            {
                case "heroes": return 1;
                case "summon": return 2;
                case "bomb": return Db.BombUnlockCamp - 1;
                case "quests": case "login": return 3;
                default: return 0;
            }
        }
        public static bool Unlocked(string feature) => Save.D.campCleared >= UnlockCamp(feature) || Save.HasFlag("debug_unlock");

        /// Debug: opens every feature at once, without the unlock popups and the guided steps. CLEAR DATA undoes it.
        public static void DebugUnlockAll()
        {
            if (!Save.HasFlag("unlock_summon")) Grant(new Reward("key_summon", 2), false);     // the gift of the skipped popup
            foreach (var f in Features) Save.SetFlag("unlock_" + f);
            foreach (var h in Db.Heroes) Save.SetFlag("hero_" + h.id);
            Save.SetFlag("tut_levelup"); Save.SetFlag("tut_summon"); Save.SetFlag("tut_bomb");
            Save.SetFlag("debug_unlock");
            Save.SyncHeroes(); Save.Write();
        }
        public static string FeatureName(string f)
        {
            switch (f)
            {
                case "heroes": return "Hero Upgrade";
                case "speed2": return "x2 Battle Speed";
                case "summon": return "Hero Summon";
                case "bomb": return "Slot Bomb";
                case "quests": return "Quests";
                case "login": return "7-Day Check-in";
                case "patrol": return "Patrol";
                default: return f;
            }
        }
        /// Heroes that joined and were not presented yet.
        public static List<HeroDef> PendingHeroes()
        {
            Save.SyncHeroes();
            var r = new List<HeroDef>();
            foreach (var h in Db.Heroes) if (h.unlock > 0 && Save.GetHero(h.id) != null && !Save.HasFlag("hero_" + h.id)) r.Add(h);
            return r;
        }

        public static bool InTeam(string id) => Save.D.deck.Contains(id);
        /// Put a hero into the team in place of another one.
        public static void SwapTeam(string outId, string inId)
        {
            int i = Save.D.deck.IndexOf(outId);
            if (i < 0 || Save.GetHero(inId) == null || InTeam(inId)) return;
            Save.D.deck[i] = inId;
            Save.Write(); NotifyChanged();
        }

        /// Features whose unlock popup has not been shown yet.
        public static List<string> PendingUnlocks()
        {
            var r = new List<string>();
            foreach (var f in Features) if (UnlockCamp(f) > 0 && Unlocked(f) && !Save.HasFlag("unlock_" + f)) r.Add(f);
            return r;
        }

        // ---------------- rewards ----------------
        public static void Grant(Reward r, bool notify = true)
        {
            var d = Save.D;
            switch (r.type)
            {
                case "gold": d.gold += r.amount; break;
                case "diamond": d.diamond += r.amount; break;
                case "energy": d.energy += r.amount; break;
                case "token_up": d.tokenUp += r.amount; break;
                case "token_break": d.tokenBreak += r.amount; break;
                case "key_summon": d.keySummon += r.amount; break;
                case "medal_tanker": d.medalTanker += r.amount; break;
                case "medal_attacker": d.medalAttacker += r.amount; break;
                case "medal_support": d.medalSupport += r.amount; break;
                case "soul": { var h = Save.GetHero(r.heroId); if (h != null) h.souls += r.amount; break; }
                case "hero":
                    {
                        var h = Save.GetHero(r.heroId);
                        if (h == null) d.heroes.Add(new HeroSave { id = r.heroId }); else h.souls += 1;
                        break;
                    }
            }
            if (notify) { Save.Write(); NotifyChanged(); }
        }
        public static void Grant(IEnumerable<Reward> rs) { foreach (var r in rs) Grant(r, false); Save.Write(); NotifyChanged(); }

        public static string RewardIcon(Reward r)
        {
            switch (r.type)
            {
                case "gold": return "gold";
                case "diamond": return "diamond";
                case "energy": return "energy";
                case "token_up": return "token_upgrade";
                case "token_break": return "token_break";
                case "key_summon": return "key_summon";
                case "medal_tanker": return "medal_tanker";
                case "medal_attacker": return "medal_attacker";
                case "medal_support": return "medal_support";
                default: return "shard";
            }
        }
        public static string RewardName(Reward r)
        {
            switch (r.type)
            {
                case "gold": return "Gold";
                case "diamond": return "Diamonds";
                case "energy": return "Energy";
                case "token_up": return "Upgrade Book";
                case "token_break": return "Breakthrough Stone";
                case "key_summon": return "Summon Key";
                case "medal_tanker": return "Tanker Medal";
                case "medal_attacker": return "Attacker Medal";
                case "medal_support": return "Support Medal";
                case "soul": return "Shard: " + Db.Hero(r.heroId).name;
                case "hero": return Db.Hero(r.heroId).name;
                default: return r.type;
            }
        }

        // ---------------- energy ----------------
        public static void TickEnergy()
        {
            var d = Save.D; long now = Save.Now;
            if (d.energy >= Db.EnergyMax) { d.energyTs = now; return; }
            long gained = (now - d.energyTs) / Db.EnergyRegenSec;
            if (gained <= 0) return;
            d.energy = (int)Math.Min(Db.EnergyMax, d.energy + gained);
            d.energyTs += gained * Db.EnergyRegenSec;
        }
        /// Seconds until the next energy point (0 when full).
        public static int EnergyCountdown()
        {
            var d = Save.D;
            if (d.energy >= Db.EnergyMax) return 0;
            return (int)Math.Max(0, Db.EnergyRegenSec - (Save.Now - d.energyTs));
        }
        public static bool SpendEnergy(int n)
        {
            TickEnergy();
            if (Save.D.energy < n) return false;
            if (Save.D.energy >= Db.EnergyMax) Save.D.energyTs = Save.Now;
            Save.D.energy -= n; Save.Write(); NotifyChanged();
            return true;
        }

        // ---------------- counters / quests ----------------
        public static void Track(string key, int n = 1)
        {
            CheckDailyReset();
            Save.Add(Save.D.stats, key, n);
            Save.Add(Save.D.daily, key, n);
        }
        public static int Stat(string key) => Save.Get(Save.D.stats, key);
        public static int DailyStat(string key) => Save.Get(Save.D.daily, key);

        public static void CheckDailyReset()
        {
            var d = Save.D;
            if (d.dailyDate == Save.Today) return;
            d.dailyDate = Save.Today;
            d.daily.Clear(); d.dailyClaimed.Clear(); d.dailyChestMask = 0;
        }

        public static readonly List<QuestDef> DailyQuests = new List<QuestDef>
        {
            new QuestDef { id = "d_run", desc = "Play 1 Campaign battle", stat = "run", target = 1, points = 20, reward = new Reward("gold", 200) },
            new QuestDef { id = "d_wave", desc = "Clear 10 waves", stat = "wave", target = 10, points = 20, reward = new Reward("token_up", 3) },
            new QuestDef { id = "d_spin", desc = "Spin the slot machine 30 times", stat = "spin", target = 30, points = 20, reward = new Reward("gold", 300) },
            new QuestDef { id = "d_merge", desc = "Sacrifice 8 heroes in battle", stat = "merge", target = 8, points = 20, reward = new Reward("token_up", 3) },
            new QuestDef { id = "d_level", desc = "Raise the rank of a hero", stat = "levelup", target = 1, points = 10, reward = new Reward("diamond", 20) },
            new QuestDef { id = "d_summon", desc = "Summon a hero once", stat = "summon", target = 1, points = 10, reward = new Reward("diamond", 20) },
            new QuestDef { id = "d_patrol", desc = "Claim Patrol rewards once", stat = "patrol", target = 1, points = 10, reward = new Reward("gold", 150) },
        };
        public static readonly int[] DailyChestPoints = { 20, 40, 60, 80, 100 };
        public static readonly Reward[][] DailyChestRewards =
        {
            new[] { new Reward("diamond", 20) },
            new[] { new Reward("gold", 400), new Reward("token_up", 3) },
            new[] { new Reward("diamond", 40) },
            new[] { new Reward("token_break", 5), new Reward("token_up", 5) },
            new[] { new Reward("key_summon", 1), new Reward("diamond", 60) },
        };

        public static readonly List<QuestDef> Achievements = BuildAchievements();
        static List<QuestDef> BuildAchievements()
        {
            var l = new List<QuestDef>();
            for (int c = 1; c <= Db.MaxCampAvailable; c++)
                l.Add(new QuestDef { id = "a_camp" + c, desc = "Complete Camp " + c, stat = "camp_cleared", target = c, reward = new Reward("diamond", 50 + 10 * c) });
            foreach (int n in new[] { 100, 500, 2000, 5000 })
                l.Add(new QuestDef { id = "a_kill" + n, desc = "Defeat " + n + " enemies", stat = "kill", target = n, reward = new Reward("gold", n * 2) });
            foreach (int n in new[] { 20, 100, 300 })
                l.Add(new QuestDef { id = "a_merge" + n, desc = "Sacrifice " + n + " heroes in battle", stat = "merge", target = n, reward = new Reward("token_up", n / 5) });
            foreach (int n in new[] { 5, 10, 20 })
                l.Add(new QuestDef { id = "a_lv" + n, desc = "Get a hero to rank " + n, stat = "max_level", target = n, reward = new Reward("token_break", n) });
            foreach (int n in new[] { 5, 20 })
                l.Add(new QuestDef { id = "a_sum" + n, desc = "Summon " + n + " times", stat = "summon", target = n, reward = new Reward("diamond", n * 20) });
            return l;
        }

        public static int Progress(QuestDef q, bool daily)
        {
            if (daily) return DailyStat(q.stat);
            switch (q.stat)
            {
                case "camp_cleared": return Save.D.campCleared;
                case "heroes_owned": return Save.D.heroes.Count;
                case "max_level": { int m = 0; foreach (var h in Save.D.heroes) m = Mathf.Max(m, h.level); return m; }
                default: return Stat(q.stat);
            }
        }
        public static bool IsClaimed(QuestDef q, bool daily) => (daily ? Save.D.dailyClaimed : Save.D.achClaimed).Contains(q.id);
        public static bool CanClaim(QuestDef q, bool daily) => !IsClaimed(q, daily) && Progress(q, daily) >= q.target;
        public static bool ClaimQuest(QuestDef q, bool daily)
        {
            if (!CanClaim(q, daily)) return false;
            (daily ? Save.D.dailyClaimed : Save.D.achClaimed).Add(q.id);
            Grant(q.reward);
            return true;
        }
        public static int DailyPoints()
        {
            CheckDailyReset();
            int p = 0;
            foreach (var q in DailyQuests) if (Save.D.dailyClaimed.Contains(q.id)) p += q.points;
            return p;
        }
        public static bool CanClaimDailyChest(int i) => (Save.D.dailyChestMask & (1 << i)) == 0 && DailyPoints() >= DailyChestPoints[i];
        public static bool ClaimDailyChest(int i)
        {
            if (!CanClaimDailyChest(i)) return false;
            Save.D.dailyChestMask |= 1 << i;
            Grant(DailyChestRewards[i]);
            return true;
        }
        /// Claims everything that is ready on one tab: the quests, then (daily) the activity chests, also those their points just opened.
        /// Returns the rewards, one entry per kind; boxes = how many quests and chests were claimed.
        public static List<Reward> ClaimAllQuests(bool daily, out int boxes)
        {
            var got = new List<Reward>(); int n = 0;
            void Add(Reward r)
            {
                if (r == null) return;
                var same = got.Find(x => x.type == r.type && x.heroId == r.heroId);
                if (same != null) same.amount += r.amount; else got.Add(new Reward(r.type, r.amount, r.heroId));
            }
            foreach (var q in daily ? DailyQuests : Achievements)
            {
                if (!CanClaim(q, daily)) continue;
                (daily ? Save.D.dailyClaimed : Save.D.achClaimed).Add(q.id);
                Add(q.reward); n++;
            }
            if (daily)
                for (int i = 0; i < DailyChestPoints.Length; i++)
                {
                    if (!CanClaimDailyChest(i)) continue;
                    Save.D.dailyChestMask |= 1 << i;
                    foreach (var r in DailyChestRewards[i]) Add(r);
                    n++;
                }
            boxes = n;
            if (n > 0) Grant(got);
            return got;
        }
        /// Anything claimable in the quest screen (for the red dot).
        public static bool QuestsHaveClaim()
        {
            if (!Unlocked("quests")) return false;
            CheckDailyReset();
            foreach (var q in DailyQuests) if (CanClaim(q, true)) return true;
            foreach (var q in Achievements) if (CanClaim(q, false)) return true;
            for (int i = 0; i < DailyChestPoints.Length; i++) if (CanClaimDailyChest(i)) return true;
            return false;
        }

        // ---------------- daily login (7 days) ----------------
        public static readonly Reward[] LoginRewards =
        {
            new Reward("gold", 500), new Reward("token_up", 10), new Reward("key_summon", 1), new Reward("diamond", 100),
            new Reward("token_break", 10), new Reward("key_summon", 2), new Reward("soul", 5, "H_KNIGHT"),
        };
        public static bool CanClaimLogin() => Unlocked("login") && Save.D.loginLastClaim != Save.Today;
        /// Index (0..6) of the day that is claimable today / next.
        public static int LoginIndex() => Save.D.loginDay % 7;
        public static Reward ClaimLogin()
        {
            if (!CanClaimLogin()) return null;
            var r = LoginRewards[LoginIndex()];
            Save.D.loginDay++; Save.D.loginLastClaim = Save.Today;
            Grant(r);
            return r;
        }

        // ---------------- patrol (idle rewards) ----------------
        public const int PatrolMaxSec = 8 * 3600, PatrolMinSec = 60;
        public static int PatrolSeconds() => (int)Mathf.Clamp(Save.Now - Save.D.patrolTs, 0, PatrolMaxSec);
        public static List<Reward> PatrolRewards()
        {
            float hours = PatrolSeconds() / 3600f;
            float k = 1f + 0.25f * Save.D.campCleared;
            var r = new List<Reward>();
            int gold = Mathf.FloorToInt(hours * 120f * k);
            int tok = Mathf.FloorToInt(hours * 1.5f * k);
            if (gold > 0) r.Add(new Reward("gold", gold));
            if (tok > 0) r.Add(new Reward("token_up", tok));
            return r;
        }
        public static bool CanClaimPatrol() => PatrolSeconds() >= PatrolMinSec && PatrolRewards().Count > 0;
        /// The red dot only lights up once a worthwhile amount has piled up (10 minutes), not after every minute.
        public static bool PatrolWorthClaiming() => PatrolSeconds() >= 600 && PatrolRewards().Count > 0;
        public static List<Reward> ClaimPatrol()
        {
            if (!CanClaimPatrol()) return null;
            var r = PatrolRewards();
            Save.D.patrolTs = Save.Now;
            Track("patrol");
            Grant(r);
            return r;
        }

        // ---------------- campaign ----------------
        public static int CurrentCamp => Mathf.Min(Save.D.campCleared + 1, Db.MaxCampAvailable);
        public static bool CampCleared(int camp) => camp <= Save.D.campCleared;
        public static bool AllCampsCleared => Save.D.campCleared >= Db.MaxCampAvailable;
        public static int BestWave(int camp) => Save.D.campBestWave[camp - 1];
        /// 0..3 stars from the best wave reached: 1/3, 2/3, full clear.
        public static int Stars(int camp)
        {
            if (CampCleared(camp)) return 3;
            var c = Db.Camp(camp); int b = BestWave(camp);
            if (b >= c.waves) return 3;
            if (b >= Mathf.CeilToInt(c.waves * 2f / 3f)) return 2;
            if (b >= Mathf.CeilToInt(c.waves / 3f)) return 1;
            return 0;
        }
        public static int StarWave(int camp, int star)
        {
            var c = Db.Camp(camp);
            return star >= 3 ? c.waves : Mathf.CeilToInt(c.waves * star / 3f);
        }
        public static Reward[] ChestRewards(int camp, int star)
        {
            switch (star)
            {
                case 1: return new[] { new Reward("gold", 150 + 50 * camp), new Reward("token_up", 2 + camp) };
                case 2: return new[] { new Reward("diamond", 50), new Reward("token_up", 3 + camp), new Reward("token_break", 3) };
                default:
                    {
                        string medal = camp % 3 == 1 ? "medal_tanker" : camp % 3 == 2 ? "medal_attacker" : "medal_support";
                        return new[] { new Reward("key_summon", 1), new Reward("diamond", 100), new Reward("token_break", 5 + camp), new Reward(medal, 5) };
                    }
            }
        }
        public static bool ChestClaimed(int camp, int star) => (Save.D.campChestMask[camp - 1] & (1 << (star - 1))) != 0;
        public static bool CanClaimChest(int camp, int star) => !ChestClaimed(camp, star) && Stars(camp) >= star;
        public static bool ClaimChest(int camp, int star)
        {
            if (!CanClaimChest(camp, star)) return false;
            Save.D.campChestMask[camp - 1] |= 1 << (star - 1);
            Grant(ChestRewards(camp, star));
            return true;
        }
        /// The camp whose chests are on offer: the first one with a chest left, never past the current camp. The next
        /// camp only gets its turn once all three chests are claimed.
        public static int RewardCamp()
        {
            int cur = CurrentCamp;
            for (int c = 1; c < cur; c++)
                for (int s = 1; s <= 3; s++) if (!ChestClaimed(c, s)) return c;
            return cur;
        }
        public static bool AnyChestClaimable()
        {
            for (int c = 1; c <= Db.MaxCampAvailable; c++)
                for (int s = 1; s <= 3; s++) if (CanClaimChest(c, s)) return true;
            return false;
        }

        /// Upgrade Books of a run, won or lost: every wave that was cleared brings the team closer to its next rank.
        public static int RunBooks(int wavesCleared) => (wavesCleared + 1) / 3;

        /// Called by the run when it ends.
        public static void ReportRun(int camp, int wavesCleared, bool won, int gold)
        {
            var d = Save.D;
            d.campBestWave[camp - 1] = Mathf.Max(d.campBestWave[camp - 1], wavesCleared);
            if (won && camp > d.campCleared) d.campCleared = camp;
            d.gold += gold;
            d.tokenUp += RunBooks(wavesCleared);
            Save.Write(); NotifyChanged();
        }

        // ---------------- hero growth ----------------
        public static int Medals(Role r) => r == Role.Tanker ? Save.D.medalTanker : r == Role.Attacker ? Save.D.medalAttacker : Save.D.medalSupport;
        static void SpendMedals(Role r, int n)
        {
            if (r == Role.Tanker) Save.D.medalTanker -= n; else if (r == Role.Attacker) Save.D.medalAttacker -= n; else Save.D.medalSupport -= n;
        }

        /// null when the hero can level up, otherwise the reason (shown on the button / toast).
        public static string LevelUpBlock(HeroSave h)
        {
            if (h.level >= 100) return "Max rank reached";
            if (h.level >= Db.LevelCap(h.star)) return "Star up to raise the rank cap";
            if (Save.D.gold < Db.LevelGold(h.level)) return "Not enough gold";
            if (Save.D.tokenUp < Db.LevelToken(h.level)) return "Not enough Upgrade Books";
            if (Db.NeedsBreakthrough(h.level) && Save.D.tokenBreak < Db.BreakthroughCost(h.level)) return "Not enough Breakthrough Stones";
            return null;
        }
        public static bool LevelUp(HeroSave h)
        {
            if (LevelUpBlock(h) != null) return false;
            Save.D.gold -= Db.LevelGold(h.level);
            Save.D.tokenUp -= Db.LevelToken(h.level);
            if (Db.NeedsBreakthrough(h.level)) Save.D.tokenBreak -= Db.BreakthroughCost(h.level);
            h.level++;
            Track("levelup");
            Save.Write(); NotifyChanged();
            return true;
        }
        public static string EvolveBlock(HeroSave h)
        {
            if (h.star >= Db.MaxStar) return "Max stars reached";
            int soul = Db.EvolveSoul(h.star + 1), medal = Db.EvolveMedal(h.star + 1);
            if (h.souls < soul) return "Not enough hero Shards";
            if (Medals(Db.Hero(h.id).role) < medal) return "Not enough Medals";
            return null;
        }
        public static bool Evolve(HeroSave h)
        {
            if (EvolveBlock(h) != null) return false;
            h.souls -= Db.EvolveSoul(h.star + 1);
            SpendMedals(Db.Hero(h.id).role, Db.EvolveMedal(h.star + 1));
            h.star++;
            Track("evolve");
            Save.Write(); NotifyChanged();
            return true;
        }
        public static bool AnyHeroUpgradable()
        {
            if (!Unlocked("heroes")) return false;
            foreach (var id in Save.D.deck) { var h = Save.GetHero(id); if (h != null && (LevelUpBlock(h) == null || EvolveBlock(h) == null)) return true; }
            return false;
        }
        public static int TeamCp()
        {
            int sum = 0, n = 0;
            foreach (var id in Save.D.deck) { var h = Save.GetHero(id); if (h != null) { sum += Db.HeroCp(h.level, h.star); n++; } }
            return n > 0 ? sum / n : 0;
        }
        // ---------------- summon ----------------
        public const int SummonDiamondCost = 300;
        /// The luck of the summons. The balance bot puts one with a seed here.
        public static System.Random SummonRng = new System.Random();
        public static bool CanSummon(int n) => Save.D.keySummon >= n || Save.D.diamond >= (long)SummonDiamondCost * (n - Mathf.Min(n, Save.D.keySummon));
        public static List<SummonResult> Summon(int n)
        {
            if (!CanSummon(n)) return null;
            var d = Save.D;
            int keys = Mathf.Min(n, d.keySummon);
            d.keySummon -= keys; d.diamond -= (long)SummonDiamondCost * (n - keys);
            var res = new List<SummonResult>();
            for (int i = 0; i < n; i++)
            {
                // heroes join by clearing camps: a summon brings Souls for one of yours, every 10th a big bundle
                d.summonCount++; d.summonSinceRare++;
                var pick = Db.Hero(d.heroes[SummonRng.Next(d.heroes.Count)].id);
                int souls = SummonRng.NextDouble() < 0.15 ? 2 : 1;
                if (d.summonSinceRare >= 10) { souls = 4; d.summonSinceRare = 0; }
                bool isNew = Save.GetHero(pick.id) == null;     // never today: only owned heroes are in the pool
                Grant(new Reward("soul", souls, pick.id), false);
                res.Add(new SummonResult { hero = pick, souls = souls, isNew = isNew });
                Track("summon");
            }
            Save.Write(); NotifyChanged();
            return res;
        }
    }
}
