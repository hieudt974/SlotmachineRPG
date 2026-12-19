using System.Collections.Generic;
using UnityEngine;

namespace SB
{
    /// One hero standing on the field or the bench during a run.
    public class HeroPiece
    {
        public int deckIdx;
        public int tier = 1;
        public float bonusAtk, bonusMove;   // permanent in-run bonuses (Headhunter's Mark)
        public int kills;                   // kills in the current wave
        public UnitView view;
        public Unit unit;
    }

    public class CardInst { public CardDef def; public int counter; }

    public struct Loc
    {
        public bool bench; public int idx;
        public Loc(bool bench, int idx) { this.bench = bench; this.idx = idx; }
        public bool Valid => idx >= 0;
        public static readonly Loc None = new Loc(false, -1);
        public override string ToString() => (bench ? "B" : "F") + idx;
    }

    public enum PlaceKind { Field, Bench, AutoMerge, Sold }
    public struct PlaceResult { public PlaceKind kind; public Loc loc; public HeroPiece piece; public int gems; }

    /// All state of a campaign run (one camp = one run). Pure data + rules, no Unity objects,
    /// so it can also be driven headlessly by the balance bot.
    public class RunState
    {
        public CampDef camp;
        public int wave = 1;
        public int gems;
        public int wallHp = Db.WallHp;
        public HeroDef[] deck = new HeroDef[5];
        public HeroSave[] deckSave = new HeroSave[5];
        public HeroPiece[] field = new HeroPiece[Db.FieldSlots];
        public HeroPiece[] bench = new HeroPiece[Db.BenchSlots];
        public List<CardInst> cards = new List<CardInst>();
        public SlotMachine slot;
        public System.Random rng;

        public int goldEarned, wavesCleared;
        public int freeSpins, nudgesUsed, holdsUsed;
        public int rerollsLeft = 1;
        public int legendaryMiss;
        public int campfireDeaths;
        public int elitesSeen;
        public int totalSpins, totalMerges, totalKills;
        public bool tutorial;

        public RunState(CampDef camp, List<string> deckIds, int seed)
        {
            this.camp = camp;
            rng = new System.Random(seed);
            for (int i = 0; i < 5; i++)
            {
                string id = i < deckIds.Count ? deckIds[i] : Db.StarterDeck[i];
                deck[i] = Db.Hero(id);
                deckSave[i] = (Save.D != null ? Save.GetHero(id) : null) ?? new HeroSave { id = id };
            }
            slot = new SlotMachine(this);
        }

        public float Rand() => (float)rng.NextDouble();
        public int Rand(int n) => rng.Next(n);

        // ---------------- cards ----------------
        public int CardCount(string id) { int n = 0; foreach (var c in cards) if (c.def.id == id) n++; return n; }
        public bool Has(string id) { foreach (var c in cards) if (c.def.id == id) return true; return false; }
        public CardInst GetCard(string id) { foreach (var c in cards) if (c.def.id == id) return c; return null; }

        // ---------------- wave economy ----------------
        public WaveType WaveKind => Db.TypeOfWave(camp, wave);
        public int NudgeCost => nudgesUsed;      // first nudge of the run free, then 1, 2, ... (never reset per wave)
        public int SpinCost => freeSpins > 0 ? 0 : Db.SpinCost;

        /// Called when a wave's Ready phase begins.
        public void BeginWave()
        {
            int g = Db.WaveGems(camp, wave);
            if (Has("rlt_lucky_purse")) g = Mathf.RoundToInt(g * 1.25f);
            gems += g;
            holdsUsed = 0;              // nudge cost keeps rising for the whole run
            freeSpins = Has("rlt_golden_lever") ? 2 : 0;
            slot.holdCol = -1;
        }

        // ---------------- board ----------------
        public HeroPiece Get(Loc l) => !l.Valid ? null : l.bench ? bench[l.idx] : field[l.idx];
        public void Set(Loc l, HeroPiece p) { if (l.bench) bench[l.idx] = p; else field[l.idx] = p; }
        public Loc Find(HeroPiece p)
        {
            for (int i = 0; i < field.Length; i++) if (field[i] == p) return new Loc(false, i);
            for (int i = 0; i < bench.Length; i++) if (bench[i] == p) return new Loc(true, i);
            return Loc.None;
        }
        public int FieldCount { get { int n = 0; foreach (var p in field) if (p != null) n++; return n; } }
        public int BenchCount { get { int n = 0; foreach (var p in bench) if (p != null) n++; return n; } }
        public IEnumerable<HeroPiece> AllPieces()
        {
            foreach (var p in field) if (p != null) yield return p;
            foreach (var p in bench) if (p != null) yield return p;
        }

        public static Vector2 SlotPos(Loc l)
        {
            if (l.bench) return new Vector2(-4.55f + 1.3f * l.idx, Db.BenchY);
            return new Vector2(Db.GridX[l.idx % 3], Db.GridY[l.idx / 3]);
        }

        /// How many of hero h at tier t exist (field + bench).
        public int Count(int deckIdx, int tier)
        {
            int n = 0;
            foreach (var p in AllPieces()) if (p.deckIdx == deckIdx && p.tier == tier) n++;
            return n;
        }

        /// Partner for a 2:1 merge: same hero, same tier; field first, then bench left to right.
        public HeroPiece MergePartner(HeroPiece p)
        {
            if (p == null || p.tier >= Db.MaxTier) return null;
            foreach (var o in field) if (o != null && o != p && o.deckIdx == p.deckIdx && o.tier == p.tier) return o;
            foreach (var o in bench) if (o != null && o != p && o.deckIdx == p.deckIdx && o.tier == p.tier) return o;
            return null;
        }

        /// Merge b into a (a keeps living, one tier higher). Returns the location of the result.
        public Loc Merge(HeroPiece a, HeroPiece b)
        {
            Loc la = Find(a), lb = Find(b);
            Loc res;
            if (!la.bench) res = la;                 // tapped hero is on the field
            else if (!lb.bench) res = lb;            // partner is on the field
            else res = la.idx < lb.idx ? la : lb;    // both on the bench: first free slot from the left
            Set(la, null); Set(lb, null);
            if (la.bench && lb.bench)
                for (int i = 0; i < bench.Length; i++) if (bench[i] == null) { res = new Loc(true, i); break; }
            a.tier++;
            a.bonusAtk = Mathf.Max(a.bonusAtk, b.bonusAtk); a.bonusMove = Mathf.Max(a.bonusMove, b.bonusMove);
            Set(res, a);
            totalMerges++;
            return res;
        }

        public void Swap(Loc a, Loc b)
        {
            var pa = Get(a); var pb = Get(b);
            Set(a, pb); Set(b, pa);
        }

        /// The last hero on the field cannot be sold while the bench is empty.
        public bool CanSell(HeroPiece p)
        {
            var l = Find(p);
            if (!l.Valid) return false;
            if (!l.bench && FieldCount <= 1 && BenchCount == 0) return false;
            return true;
        }

        public int Sell(HeroPiece p)
        {
            var l = Find(p);
            Set(l, null);
            int g = Db.SellPrice(p.tier);
            gems += g;
            return g;
        }

        /// Hero Placement (Slot Machine Logic, section 6).
        public PlaceResult PlaceNew(int deckIdx)
        {
            var piece = new HeroPiece { deckIdx = deckIdx, tier = 1 };
            // 1. field: preferred row by role, then any free slot front -> back, left -> right
            if (FieldCount < Db.FieldSlots)
            {
                int row = deck[deckIdx].role == Role.Tanker ? 0 : deck[deckIdx].role == Role.Attacker ? 1 : 2;
                int[] colOrder = { 1, 0, 2 };
                foreach (int c in colOrder)
                {
                    int i = row * 3 + c;
                    if (field[i] == null) { field[i] = piece; return new PlaceResult { kind = PlaceKind.Field, loc = new Loc(false, i), piece = piece }; }
                }
                for (int i = 0; i < field.Length; i++)
                    if (field[i] == null) { field[i] = piece; return new PlaceResult { kind = PlaceKind.Field, loc = new Loc(false, i), piece = piece }; }
            }
            // 2. bench, first free slot from the left, no auto merge
            for (int i = 0; i < bench.Length; i++)
                if (bench[i] == null) { bench[i] = piece; return new PlaceResult { kind = PlaceKind.Bench, loc = new Loc(true, i), piece = piece }; }
            // 3. everything full: auto merge with the same hero + tier
            HeroPiece partner = null;
            foreach (var o in field) if (o != null && o.deckIdx == deckIdx && o.tier == 1) { partner = o; break; }
            if (partner == null) foreach (var o in bench) if (o != null && o.deckIdx == deckIdx && o.tier == 1) { partner = o; break; }
            if (partner != null)
            {
                partner.tier++; totalMerges++;
                return new PlaceResult { kind = PlaceKind.AutoMerge, loc = Find(partner), piece = partner };
            }
            // 4. converted to gems
            int g = Db.SellPrice(1);
            gems += g;
            return new PlaceResult { kind = PlaceKind.Sold, loc = Loc.None, piece = null, gems = g };
        }

        /// Raise a random piece below maxTier by n tiers (Field Promotion / Royal Decree).
        public HeroPiece PromoteRandom(int tiers, int belowTier)
        {
            var pool = new List<HeroPiece>();
            foreach (var p in AllPieces()) if (p.tier < belowTier) pool.Add(p);
            if (pool.Count == 0) return null;
            var pick = pool[Rand(pool.Count)];
            pick.tier = Mathf.Min(Db.MaxTier, pick.tier + tiers);
            return pick;
        }

        // ---------------- roguelike cards ----------------
        /// Roll the 3 cards offered after a cleared wave.
        public List<CardDef> RollCards(bool afterElite)
        {
            Rarity r;
            float x = Rand();
            bool tutorialCamp = camp.index <= 2;   // camps 1-2: Rare and Epic only
            if (!tutorialCamp && (legendaryMiss >= Db.LegendaryPity || x < Db.LegendaryRate)) r = Rarity.Legendary;
            else if (x < Db.LegendaryRate + Db.EpicRate) r = Rarity.Epic;
            else r = Rarity.Rare;
            if (Rand() < Db.RarityUpRate && r != Rarity.Legendary) r = r + 1;
            if (afterElite && r == Rarity.Rare) r = Rarity.Epic;
            if (tutorialCamp && r == Rarity.Legendary) r = Rarity.Epic;
            if (r == Rarity.Legendary) legendaryMiss = 0; else legendaryMiss++;
            return PickCards(r);
        }

        public List<CardDef> PickCards(Rarity r)
        {
            var res = new List<CardDef>();
            for (int rr = (int)r; rr >= 0 && res.Count < 3; rr--)
            {
                var pool = new List<CardDef>();
                foreach (var c in Db.Cards)
                {
                    if ((int)c.rarity != rr || !c.isDefault || res.Contains(c)) continue;
                    if (CardCount(c.id) >= c.maxPick) continue;
                    if (!CardOpen(c)) continue;
                    pool.Add(c);
                }
                while (pool.Count > 0 && res.Count < 3)
                {
                    int i = Rand(pool.Count);
                    res.Add(pool[i]); pool.RemoveAt(i);
                }
            }
            return res;
        }

        bool CardOpen(CardDef c)
        {
            switch (c.id)
            {
                case "rlt_field_promotion": foreach (var p in AllPieces()) if (p.tier < Db.MaxTier) return true; return false;
                case "rlt_royal_decree": foreach (var p in AllPieces()) if (p.tier < 6) return true; return false;
                case "rlt_shard_crimson": case "rlt_shard_azure": case "rlt_shard_verdant": case "rlt_shard_violet": return !Has("rlt_four_shard_crown");
                default: return true;
            }
        }

        /// Add a card and apply its immediate effect. Returns the promoted piece (for VFX) if any.
        public HeroPiece TakeCard(CardDef def)
        {
            HeroPiece promoted = null;
            switch (def.id)
            {
                case "rlt_field_promotion": promoted = PromoteRandom(1, Db.MaxTier); break;
                case "rlt_royal_decree": promoted = PromoteRandom(2, 6); break;
                case "rlt_loaded_dice": slot.forceHits += 2; break;
            }
            cards.Add(new CardInst { def = def });
            if (Has("rlt_shard_crimson") && Has("rlt_shard_azure") && Has("rlt_shard_verdant") && Has("rlt_shard_violet"))
            {
                cards.RemoveAll(c => c.def.id.StartsWith("rlt_shard_"));
                cards.Add(new CardInst { def = Db.Card("rlt_four_shard_crown") });
            }
            return promoted;
        }

        /// End-of-wave card counters (Whetstone, Ration Pack, Drill Manual, Laurel Wreath).
        public void OnWaveCleared()
        {
            foreach (var c in cards)
                if (c.def.id == "rlt_whetstone" || c.def.id == "rlt_ration_pack" || c.def.id == "rlt_drill_manual" || c.def.id == "rlt_laurel_wreath") c.counter++;
        }
    }
}
