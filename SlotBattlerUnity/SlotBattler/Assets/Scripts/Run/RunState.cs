using System.Collections.Generic;
using UnityEngine;

namespace SB
{
    /// One hero standing on the field during a run. It stands wherever the player dropped it.
    public class HeroPiece
    {
        public int deckIdx;
        public int xp = Db.XpFor(1);        // every hero it has absorbed, itself included
        public int level => Db.LevelOf(xp);
        public readonly List<int> picks = new List<int>();   // chosen skill (0 / 1) of each evolution so far
        public Vector2 pos;
        public bool halfXp;                 // Lone Champion: half an XP waits for its other half
        public int kills;                   // kills in the current wave
        public UnitView view;
        public Unit unit;
        public int Form => Db.Form(level);
        /// It evolved but its skill is still to be chosen.
        public bool NeedsPick => picks.Count < Form - 1;
    }

    public class CardInst { public CardDef def; }

    /// All state of a campaign run (one camp = one run). Pure data + rules, no Unity objects,
    /// so it can also be driven headlessly by the balance bot.
    public class RunState
    {
        public CampDef camp;
        public int wave = 1;
        public int gold, essence, essenceEarned;
        /// A lost wave (its monsters storm the wall) costs one heart, however many reach it. The run is lost with the last one.
        public int hearts = Db.Rules.hearts;
        public readonly int maxHearts = Db.Rules.hearts;
        public HeroDef[] deck = new HeroDef[5];
        public HeroSave[] deckSave = new HeroSave[5];
        public readonly List<HeroPiece> units = new List<HeroPiece>();
        public List<CardInst> cards = new List<CardInst>();
        public SlotMachine slot;
        public System.Random rng;
        /// Heroes the field may hold before the slot machine closes.
        public int unitLimit => Db.UnitLimit + Count("slot_rally_horn") - 2 * Count("slot_lone_champion");

        public int goldEarned, wavesCleared;            // goldEarned = camp reward (meta gold), not the run gold
        public int freeSpins, paidSpinsThisWave, spinsThisWave, hitsThisWave;
        public int spinHitsThisWave;                    // spins that hit, without the lines of a Nudge or Bomb (spin_rules.csv)
        public int nudgeCharges, bombCharges, bombsUsed;
        public int stampedHero = -1, favoredHero = -1, contractHero = -1;   // Royal Stamp (this wave) / Old Crown, Royal Contract (whole camp)
        public int lastIncome, speedBonus;              // gold of the wave that just began / bonus earned by the last battle
        public int pickGold;                            // Jinx: gold picked up in the current battle
        public int blankWaves;                          // waves in a row with spins but no hit
        public bool rescuedThisWave;
        // card state
        public int masks;                               // Joker masks in the bar, kept from wave to wave
        public int chalice, spinDiscount, lastHitHero = -1, cloverCell = -1;
        public bool x2Armed;
        public bool copycapUsed, lanternUsed, anvilUsed, fangUsed, lampUsed, kegUsed, contractUsed, bountyUsed, noteUsed;      // cards that act once per wave
        public int leverLines;                          // Golden Lever: winning lines since the last golden one, kept from wave to wave
        public int ledgerSpin;                          // Double Ledger: the spin of this wave that won first, 0 = none yet
        public int interest;                            // Spare Battery: earned by the gold that was not spent, paid with the next income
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
        public int Count(string id) { int n = 0; foreach (var c in cards) if (c.def.id == id) n++; return n; }

        /// The Bomb opens with camp 3 (or with the debug button that opens everything).
        public bool BombUnlocked => camp.index >= Db.BombUnlockCamp || Save.D != null && Save.HasFlag("debug_unlock");

        // ---------------- wave economy ----------------
        public WaveType WaveKind => Db.TypeOfWave(camp, wave);
        public const int X2Cost = 100, EchoMirrorGold = 50, BloodOathXp = 1;
        public const float Interest = 0.2f;

        /// Last hope: with no hero on the field and not enough gold, the spin is free (and always hits).
        public bool LastHope => units.Count == 0 && freeSpins == 0 && gold < PaidSpinCost;
        int PaidSpinCost => Mathf.Max(0, Db.SpinCostAt(paidSpinsThisWave) - spinDiscount);
        /// Price of the next spin inside a wave (Db.SpinCostAt). Free spins cost nothing.
        public int SpinCost => freeSpins > 0 || LastHope ? 0 : PaidSpinCost;
        /// The slot machine is closed only while the field holds more heroes than the limit: 6/6 still spins, 7/6 does not.
        public bool OverLimit => units.Count > unitLimit;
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

        /// Called when a wave's Ready phase begins: income, fresh spin price, free spins, tools. Unused ones of the last wave are gone.
        public void BeginWave()
        {
            if (spinsThisWave > 0) blankWaves = hitsThisWave > 0 ? 0 : blankWaves + 1;
            lastIncome = wave > 1 ? Db.WaveGoldBase + Db.WaveGoldWin + speedBonus : Db.StartGold;
            if (Has("slot_echo_mirror")) lastIncome += EchoMirrorGold;
            lastIncome += interest; interest = 0;
            gold += lastIncome;
            speedBonus = 0;
            paidSpinsThisWave = spinsThisWave = hitsThisWave = spinHitsThisWave = 0;
            freeSpins = (Has("slot_rebound_axis") ? 1 : 0) + (Has("slot_golden_crest") ? 2 : 0); spinDiscount = 0;
            nudgeCharges = Db.NudgePerWave;
            bombCharges = BombUnlocked ? Db.BombPerWave : 0;
            stampedHero = -1; pickGold = 0;
            rescuedThisWave = false; x2Armed = false; ledgerSpin = 0;
            copycapUsed = lanternUsed = anvilUsed = fangUsed = lampUsed = kegUsed = contractUsed = bountyUsed = noteUsed = false;
            cloverCell = Has("slot_clover") ? Rand(9) : -1;
        }

        /// A won battle: speed bonus and interest for the next wave, Essence, the Chalice and Jinx's gold pay out.
        /// So does a lost one that did not lose the run (see Lost): it goes on with the next wave.
        /// Returns the Essence gained.
        public int WinBattle(float battleTime)
        {
            speedBonus = Mathf.RoundToInt(Db.WaveGoldSpeedMax * Mathf.Clamp01((Db.SpeedBonusZeroTime - battleTime) / (Db.SpeedBonusZeroTime - Db.SpeedBonusFullTime)));
            interest = Has("slot_spare_battery") ? Mathf.RoundToInt(gold * Interest) : 0;
            gold += chalice; chalice = 0;
            gold += pickGold; pickGold = 0;
            int e = Db.EssenceOf(camp, wave);
            GainEssence(e);
            wavesCleared = wave;
            return e;
        }

        /// The run is lost with its last heart. The last wave has to be won: losing it (overrun) loses the run, however many hearts are left.
        public bool Lost(bool overrun) => hearts <= 0 || overrun && wave >= camp.waves;

        public void NextWave() { wave++; BeginWave(); }

        public void GainEssence(int n) { essence += n; essenceEarned += n; }

        /// Nudge and Bomb need symbols of this wave: on the board of the last wave they wait for the first spin.
        public bool NudgeReady => slot.hasBoard && spinsThisWave > 0 && nudgeCharges > 0;
        public bool BombReady => slot.hasBoard && spinsThisWave > 0 && bombCharges > 0;

        /// A Nudge was used.
        public void NudgeDone(bool madeLine) { if (madeLine) hitsThisWave++; }

        /// A Bomb was used.
        public void BombDone(bool madeLine)
        {
            bombsUsed++;
            if (madeLine) hitsThisWave++;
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
        public HeroPiece PlaceNew(int deckIdx, int level = 1)
        {
            var piece = new HeroPiece { deckIdx = deckIdx, xp = Db.XpFor(Mathf.Clamp(level, 1, Db.MaxLevel)) };
            piece.pos = AutoPos(deckIdx);
            units.Add(piece);
            return piece;
        }

        /// Summon the heroes of the paid lines. Returns the new pieces.
        public List<HeroPiece> PlaceHits(List<LineHit> hits)
        {
            var res = new List<HeroPiece>();
            foreach (var h in hits) for (int k = 0; k < h.count; k++) res.Add(PlaceNew(h.hero, h.level));
            return res;
        }

        /// Any hero can absorb any other one, as long as it is not at the level cap.
        public bool CanAbsorb(HeroPiece victim, HeroPiece target) =>
            victim != null && target != null && victim != target && target.level < Db.MaxLevel;

        /// Bonus XP for absorbing a hero of the same kind.
        public int TwinBonus => Db.SameHeroBonus + (Has("slot_blood_oath") ? BloodOathXp : 0);

        /// XP of the target after the sacrifice, in halves: Lone Champion pays one and a half, and half an XP is kept for the next time.
        int HalfXpAfter(HeroPiece victim, HeroPiece target)
        {
            int gain = victim.xp + (victim.deckIdx == target.deckIdx ? TwinBonus : 0);
            return 2 * target.xp + (target.halfXp ? 1 : 0) + (Has("slot_lone_champion") ? 3 : 2) * gain;
        }

        public int XpAfter(HeroPiece victim, HeroPiece target) => Mathf.Min(Db.XpFor(Db.MaxLevel), HalfXpAfter(victim, target) / 2);
        public int LevelAfter(HeroPiece victim, HeroPiece target) => Db.LevelOf(XpAfter(victim, target));

        /// Who survives when one hero is dropped on another: the higher level one, whichever was dragged. On a tie the one dropped on.
        public static HeroPiece Keeper(HeroPiece dragged, HeroPiece target) => dragged.level > target.level ? dragged : target;

        /// Drop one hero on another. The survivor stands where the drop happened. True when it evolved.
        public bool Merge(HeroPiece dragged, HeroPiece target)
        {
            var keep = Keeper(dragged, target);
            keep.pos = target.pos;
            return Absorb(keep == dragged ? target : dragged, keep);
        }

        /// Sacrifice the victim: the target stays where it stands and takes over its XP. True when it evolved.
        public bool Absorb(HeroPiece victim, HeroPiece target)
        {
            int form = target.Form;
            bool half = HalfXpAfter(victim, target) % 2 == 1;
            target.xp = XpAfter(victim, target); target.halfXp = half;
            units.Remove(victim);
            totalMerges++;
            return target.Form > form;
        }

        public SkillDef[] PickOptions(HeroPiece p) => deck[p.deckIdx].skills[Mathf.Clamp(p.picks.Count, 0, 2)];
        public void Pick(HeroPiece p, int choice) { if (p.NeedsPick) p.picks.Add(choice); }
        /// Skills the hero has chosen so far.
        public List<SkillDef> SkillsOf(HeroPiece p)
        {
            var l = new List<SkillDef>();
            for (int i = 0; i < p.picks.Count && i < 3; i++) l.Add(deck[p.deckIdx].skills[i][p.picks[i]]);
            return l;
        }

        /// The last hero cannot be sold.
        public bool CanSell(HeroPiece p) => units.Contains(p) && units.Count > 1;

        public int Sell(HeroPiece p)
        {
            units.Remove(p);
            int g = Db.SellPrice(p.level);
            gold += g;
            if (Has("slot_bounty") && !bountyUsed) { bountyUsed = true; freeSpins++; }
            return g;
        }

        // ---------------- roguelike cards ----------------
        /// Roll the 3 cards offered after a cleared wave. Each card rolls its own rarity.
        public List<CardDef> RollCards(bool afterElite)
        {
            rerollsThisOffer = 0;
            return RollOffer(afterElite);
        }

        List<CardDef> RollOffer(bool afterElite)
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

        /// Not owned yet (or not as often as allowed), and not the weaker version of an owned one.
        bool CanOffer(CardDef c)
        {
            if (Count(c.id) >= c.maxPick || !BombUnlocked && Db.NeedsBomb(c) || c.upgrades != null && !Has(c.upgrades)) return false;
            foreach (var o in cards) if (o.def.upgrades == c.id) return false;
            return true;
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
                    if ((int)c.rarity == rr && !taken.Contains(c) && CanOffer(c)) pool.Add(c);
                if (pool.Count > 0) return pool[Rand(pool.Count)];
            }
            return null;
        }

        int rerollsThisOffer;
        public int RerollCost => Db.RerollCostAt(rerollsThisOffer);
        public bool CanReroll => essence >= RerollCost;
        public List<CardDef> Reroll(bool afterElite)
        {
            essence -= RerollCost; rerollsThisOffer++;
            return RollOffer(afterElite);
        }

        public bool CanBuy(CardDef def) => essence >= Db.CardPrice(def);
        /// Buy a card of the offer. An upgrade takes the place of the card it improves. False when the Essence does not reach.
        public bool BuyCard(CardDef def)
        {
            if (!CanBuy(def)) return false;
            essence -= Db.CardPrice(def);
            var card = new CardInst { def = def };
            int at = def.upgrades != null ? cards.FindIndex(c => c.def.id == def.upgrades) : -1;
            if (at >= 0) cards[at] = card; else cards.Add(card);
            return true;
        }
    }
}
