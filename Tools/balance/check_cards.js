// node Tools/balance/check_cards.js: does the table ui/cards_data.js still match the cards in Db.cs? Prints "ok" when it does.
const fs = require('fs'), path = require('path');
const root = path.resolve(__dirname, '../../SlotBattlerUnity/SlotBattler/Assets'), db = fs.readFileSync(path.join(root, 'Scripts/Core/Db.cs'), 'utf8');
const { CARDS } = require('./ui/cards_data.js'), bad = [], game = {};
for (const [, id, name, rarity, en] of db.matchAll(/^\s*C\("(\w+)", "([^"]+)", Rarity\.(\w+), "([^"]+)"/gm)) game[id] = { name, rarity, en };
for (const c of CARDS.cards) {
  if (!game[c.id]) { bad.push('not in the game any more: ' + c.id); continue; }
  for (const k of ['name', 'rarity', 'en']) if (game[c.id][k] !== c[k]) bad.push(`${c.id} ${k}: the game says "${game[c.id][k]}"`);
  if (!fs.existsSync(path.join(root, `Resources/Art/Cards/${c.id}.png`))) bad.push('no picture: ' + c.id);
}
for (const id of Object.keys(game)) if (!CARDS.cards.some(c => c.id === id)) bad.push('not on the page: ' + id);
const prices = db.match(/CardPrices = \{ ([\d, ]+) \}/)[1].split(',').map(Number);
if (Object.values(CARDS.price).join() !== prices.join()) bad.push('prices: the game says ' + prices);
console.log(bad.join('\n') || `ok, ${CARDS.cards.length} cards`); process.exitCode = bad.length ? 1 : 0;
