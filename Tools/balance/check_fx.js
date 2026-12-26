// node Tools/balance/check_fx.js: does the table ui/asset_fx.js still match the battle code and the files? Prints "ok" when it does.
const fs = require('fs'), path = require('path');
const root = path.resolve(__dirname, '../../SlotBattlerUnity/SlotBattler/Assets'), read = f => fs.readFileSync(path.join(root, f), 'utf8');
const { FX } = require('./ui/asset_fx.js');
const code = ['BattleSim', 'BattleSkills', 'BattleTraits'].map(f => read(`Scripts/Battle/${f}.cs`)).join('\n'), db = read('Scripts/Core/Db.cs');
const vfx = new Set(JSON.parse(read('Resources/Art/vfx.json')).items.map(i => i.key)), has = f => fs.existsSync(path.join(root, 'Resources', f)), bad = [];
const lines = [...Object.values(FX.hero).flat(), ...Object.values(FX.skill), ...Object.values(FX.summon), ...Object.values(FX.blow), ...Object.values(FX.foe).map(f => f[1]), ...FX.common.map(c => c[2])], named = new Set();
for (const t of lines.join(' ').split(' ').filter(t => t && !t.includes('@') && t[0] !== 'c')) {
  const [k, n] = [t[0], t.slice(2)]; named.add(t);
  if (k === 'v' && !vfx.has(n) || k === 'p' && !has(`Art/Props/${n}.png`) || k === 's' && !has(`Audio/${n}.wav`) || k === 'u' && !db.includes(`S("${n}"`)) bad.push('no such asset: ' + t);
}
// everything the battle code names must be somewhere in the table
for (const [, s] of code.matchAll(/"([a-z][a-z_]+)"/g)) {
  if (s.startsWith('mon_') || FX.skill[s] || named.has('p:' + s)) continue;      // a monster (@self), a skill or a projectile that shares its name
  if (vfx.has(s) && !named.has('v:' + s)) bad.push('effect not in FX: ' + s);
  else if (has(`Audio/${s}.wav`) && !vfx.has(s) && !named.has('s:' + s)) bad.push('sound not in FX: ' + s);
}
for (const [, id] of db.matchAll(/(?:Act|Pas|Atk)\("([a-z_]+)"/g)) if (!FX.skill[id]) console.log('no effect of its own:', id);
for (const id of Object.keys(FX.skill)) if (!db.includes(`("${id}"`)) bad.push('no such skill: ' + id);
for (const [, , id] of db.matchAll(/E\("(mon_\w+)"[^)]*?"\w+", "(\w+)"\)/g)) if (!FX.foe[id]) bad.push('monster skill not in FX: ' + id);
for (const [, id] of db.matchAll(/ H\("(H_\w+)"/g)) if (!FX.hero[id]) bad.push('hero not in FX: ' + id);
for (const [, id] of db.matchAll(/ S\("(S_\w+)"/g)) if (FX.summon[id] === undefined) bad.push('summon not in FX: ' + id);
console.log([...new Set(bad)].join('\n') || 'ok'); process.exitCode = bad.length ? 1 : 0;
