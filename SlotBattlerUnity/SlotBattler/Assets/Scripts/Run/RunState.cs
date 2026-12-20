using System.Collections.Generic;
using UnityEngine;

namespace SB
{
    /// One hero standing on the field during a run. It stands wherever the player dropped it.
    public class HeroPiece
    {
        public int deckIdx;
        public int tier = 1;
        public Vector2 pos;
        public int kills;                   // kills in the current wave
        public UnitView view;
        public Unit unit;
    }

    public class CardInst { public CardDef def; }

    /// All state of a campaign run (one camp = one run). Pure data + rules, no Unity objects,
    /// so it can also be driven headlessly by the balance bot.
    public class RunState
    {
        public CampDef camp;
        public int wave = 1;
        public int gold, essence;
        public int wallHp = Db.WallHp;
        public HeroDef[] deck = new HeroDef[5];
        public HeroSave[] deckSave = new HeroSave[5];
        public readonly List<HeroPiece> units = new List<HeroPiece>();
        public List<CardInst> cards = new List<CardInst>();
        public SlotMachine slot;
        public System.Random rng;
        public int unitLimit = Db.UnitLimit;

        public int goldEarned, wavesCleared;            // goldEarned = camp reward (meta gold), not the run gold
        public int freeSpins, paidSpinsThisWave, spinsThisWave, hitsThisWave;
        public int nudgeCharges, nudgesUsed, crestRefunds;
        public int bannedHero = -1, favoredHero = -1;   // Ban Stamp (this wave) / Old Crown (whole camp)
        public int lastIncome, speedBonus, keepBonus;   // gold of the wave that just began / bonuses earned by the last battle
        public int blankWaves;                          // waves in a row with spins but no hit
        public bool rescuedThisWave;
        // card state
        public int chalice, spinDiscount, lastHitHero = -1, cloverCell = -1;
        public bool x2Armed, batteryPending, lampUsed, fangReady;
        public int legendaryMiss;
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
        public bool Has(string id) { foreach (var c in cards) if (c.def.id == id) return true; return false; }

        // ---------------- wave economy ----------------
        public WaveType WaveKind => Db.TypeOfWave(camp, wave);
        public const int X2Cost = 200;

        /// Last hope: with no hero on the field and not enough gold, the spin is free (and always hits).
        public bool LastHope => units.Count == 0 && freeSpins == 0 && gold < PaidSpinCost;
        int PaidSpinCost => Mathf.Max(0, Db.SpinCostAt(paidSpinsThisWave) - spinDiscount);
        /// Price of the next spin: 100, 150, 200 ... inside a wave. Free spins cost nothing.
        public int SpinCost => freeSpins > 0 || LastHope ? 0 : PaidSpinCost;
        /// The slot machine is closed while the field holds as many heroes as the limit.
        public bool AtLimit => units.Count >= unitLimit;
        public bool CanAffordSpin => gold >= SpinCost + (x2Armed ? X2Cost : 0);

        /// Pay for the spin that is being rolled. Returns true if it was a paid spin.
        public bool PaySpin()
        {
            spinsThisWave++; totalSpins++;
            if (x2Armed) gold -= X2Cost;
            if (freeSpins > 0) { freeSpins--; return false; }
            if (LastHope) return false;
            gold -= PaidSpinCost; paidSpinsThisWave++; spinDiscount = 0;
            return true;
        }

        /// Called when a wave's Ready phase begins: income, fresh spin price, nudges. Unused free spins are gone.
        public void BeginWave()
        {
            if (spinsThisWave > 0) blankWaves = hitsThisWave > 0 ? 0 : blankWaves + 1;
            lastIncome = Db.WaveGoldBase + (wave > 1 ? Db.WaveGoldWin + speedBonus + keepBonus : 0);
            gold += lastIncome;
            speedBonus = keepBonus = 0;
            paidSpinsThisWave = spinsThisWave = hitsThisWave = 0;
            freeSpins = 0; spinDiscount = 0;
            nudgeCharges = Db.NudgePerWave + (Has("slot_rebound_axis") ? 1 : 0);
            crestRefunds = 0;
            bannedHero = -1;
            rescuedThisWave = false; x2Armed = false; batteryPending = false; lampUsed = false; fangReady = false;
            cloverCell = Has("slot_clover") ? Rand(9) : -1;
        }

        /// A won battle: speed and survival bonuses for the next wave, Essence, the Chalice pays out.
        /// Returns the Essence gained.
        public int WinBattle(float battleTime, int alive, int total)
        {
            speedBonus = Mathf.RoundToInt(Db.WaveGoldSpeedMax * Mathf.Clamp01((Db.SpeedBonusZeroTime - battleTime) / (Db.SpeedBonusZeroTime - Db.SpeedBonusFullTime)));
            keepBonus = total > 0 ? Mathf.RoundToInt(Db.WaveGoldKeepMax * alive / (float)total) : 0;
            gold += chalice; chalice = 0;
            int e = Db.EssencePerWave + Db.EssenceMilestone(wave);
            essence += e;
            wavesCleared = wave;
            return e;
        }

        /// A Nudge was used. Golden Crest gives the charge back when it made a line, Spare Battery after the next spin when it did not.
        public void NudgeDone(bool madeLine)
        {
            nudgesUsed++;
            if (madeLine)
            {
                hitsThisWave++;
                if (Has("slot_golden_crest") && crestRefunds < Db.GoldenCrestRefunds) { crestRefunds++; nudgeCharges++; }
            }
            else if (Has("slot_spare_battery")) batteryPending = true;
        }

        // ---------------- field ----------------
        public static Vector2 ClampToZone(Vector2 p) =>
            new Vector2(Mathf.Clamp(p.x, Db.ZoneXMin, Db.ZoneXMax), Mathf.Clamp(p.y, Db.ZoneYMin, Db.ZoneYMax));

        float Clearance(Vector2 p, HeroPiece ignore = null)
        {
            float d = 99f;
            foreach (var o in units) if (o != ignore) d = Mathf.Min(d, Vector2.Distance(o.pos, p));
            return d;
        }

        /// Where a new hero lands: the row of its role (Tanker front, Attacker middle, Support back), in the first free
        /// spot from the centre outwards; when that row is crowded, the most open spot of the zone.
        public Vector2 AutoPos(int deckIdx)
        {
            var role = deck[deckIdx].role;
            int row = role == Role.Tanker ? 0 : role == Role.Attacker ? 1 : 2;
            float[] xs = { 0f, -1.9f, 1.9f, -3.8f, 3.8f };
            int[] rows = { row, (row + 1) % 3, (row + 2) % 3 };
            Vector2 best = new Vector2(0, Db.RowY[row]); float bd = -1f;
            foreach (int r in rows)
                foreach (float x in xs)
                {
                    var p = new Vector2(x, Db.RowY[r]);
                    float d = Clearance(p);
                    if (d >= Db.UnitSpacing) return p;
                    if (d > bd) { bd = d; best = p; }
                }
            return best;
        }

        /// Summon a hero. It always arrives, even above the limit (the slot machine then stays closed).
        public HeroPiece PlaceNew(int deckIdx, int tier = 1)
        {
            var piece = new HeroPiece { deckIdx = deckIdx, tier = Mathf.Clamp(tier, 1, Db.MaxTier) };
            piece.pos = AutoPos(deckIdx);
            units.Add(piece);
            return piece;
        }

        /// Summon the heroes of the paid lines. Returns the new pieces.
        public List<HeroPiece> PlaceHits(List<LineHit> hits)
        {
            var res = new List<HeroPiece>();
            foreach (var h in hits) for (int k = 0; k < h.count; k++) res.Add(PlaceNew(h.hero, h.tier));
            return res;
        }

        public int Count(int deckIdx, int tier)
        {
            int n = 0;
            foreach (var p in units) if (p.deckIdx == deckIdx && p.tier == tier) n++;
            return n;
        }

        public bool CanMerge(HeroPiece a, HeroPiece b) =>
            a != null && b != null && a != b && a.deckIdx == b.deckIdx && a.tier == b.tier && a.tier < Db.MaxTier;

        /// A hero this one can merge with (same hero, same tier), nearest first.
        public HeroPiece MergePartner(HeroPiece p)
        {
            HeroPiece best = null; float bd = float.MaxValue;
            foreach (var o in units)
            {
                if (!CanMerge(p, o)) continue;
                float d = (o.pos - p.pos).sqrMagnitude;
                if (d < bd) { bd = d; best = o; }
            }
            return best;
        }

        /// Merge the dragged hero into the target: the target stays where it stands, one tier higher.
        public void Merge(HeroPiece dragged, HeroPiece target)
        {
            units.Remove(dragged);
            target.tier++;
            totalMerges++;
        }

        /// The last hero cannot be sold.
        public bool CanSell(HeroPiece p) => units.Contains(p) && units.Count > 1;

        public int Sell(HeroPiece p)
        {
            units.Remove(p);
            int g = Db.SellPrice(p.tier);
            gold += g;
            return g;
        }

        // ---------------- roguelike cards ----------------
        /// Roll the 3 cards offered after a cleared wave. Each card rolls its own rarity.
        public List<CardDef> RollCards(bool afterElite)
        {
            var res = new List<CardDef>();
            bool noLegend = camp.index <= 2;   // camps 1-2: no Legendary yet
            bool legend = false;
            for (int i = 0; i < 3; i++)
            {
                float x = Rand(); int r = 0;
                for (; r < 3; r++) { x -= Db.RarityRate[r]; if (x < 0) break; }
                if (i == 0 && legendaryMiss >= Db.LegendaryPity) r = (int)Rarity.Legendary;
                if (afterElite && r == 0) r = 1;
                if (noLegend && r == (int)Rarity.Legendary) r = (int)Rarity.Rare;
                var c = PickCard((Rarity)r, res);
                if (c == null) continue;
                if (c.rarity == Rarity.Legendary) legend = true;
                res.Add(c);
            }
            if (legend) legendaryMiss = 0; else legendaryMiss++;
            return res;
        }

        /// A card of this rarity that is still open; the nearest rarity when its pool is empty.
        CardDef PickCard(Rarity r, List<CardDef> taken)
        {
            int[] order = { 0, -1, 1, -2, 2, -3, 3 };
            foreach (int o in order)
            {
                int rr = (int)r + o;
                if (rr < 0 || rr > (int)Rarity.Legendary) continue;
                if (rr == (int)Rarity.Legendary && camp.index <= 2) continue;
                var pool = new List<CardDef>();
                foreach (var c in Db.Cards)
                    if ((int)c.rarity == rr && !taken.Contains(c) && !Has(c.id)) pool.Add(c);
                if (pool.Count > 0) return pool[Rand(pool.Count)];
            }
            return null;
        }

        public bool CanReroll => essence >= Db.RerollCost;
        public List<CardDef> Reroll(bool afterElite)
        {
            essence -= Db.RerollCost;
            return RollCards(afterElite);
        }

        public void TakeCard(CardDef def)
        {
            cards.Add(new CardInst { def = def });
        }
    }
}
