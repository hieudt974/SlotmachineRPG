// Extra hero sprites for the roster options, posed with the PA4 rig: node poses.mjs   ->  roster_art/*.png + roster_art/poses.json
// The joints and part masks stay those of ArtSource/pa4/animate.mjs; only the pose numbers below are new.
import { readFileSync, writeFileSync, mkdirSync, rmSync } from 'node:fs'; import { tmpdir } from 'node:os'; import { join, dirname } from 'node:path'; import { fileURLToPath, pathToFileURL } from 'node:url';
const here = dirname(fileURLToPath(import.meta.url)), pa4 = join(here, '../../../ArtSource/pa4'), out = join(here, 'roster_art');
const { Img, names, bounds } = await import(pathToFileURL(join(pa4, 'pixel.mjs'))), { forms } = await import(pathToFileURL(join(pa4, 'forms.mjs'))), { rigs } = await import(pathToFileURL(join(pa4, 'rig.mjs')));
let code = readFileSync(join(pa4, 'animate.mjs'), 'utf8'); const swap = (a, b) => { if (code.split(a).length !== 2) throw Error('animate.mjs changed near: ' + a); code = code.replace(a, () => b); };
code = code.replace(/from '\.\//g, `from '${pathToFileURL(pa4)}/`);
swap('f<18', 'f<6'); swap('walk=f>=6&&f<12,attack=f>=12', 'walk=!P,attack=typeof P==="function"'); swap('export function animate(id,t,form,height)', 'export function animate(id,t,form,height,P)');
swap('  if(float)dy-=4', '  if(attack)({dx=0,dy=0,headX=0,headY=0,hx=0,hy=0,angle=0,ox=0,oy=0,oa=0,pull=0}=P(f));\n  if(float)dy-=4');
swap('attack?dx*(side>0?.58:-.22):0', 'attack?(side>0?P.r:P.l)||0:0'); swap('if(attack&&a<2){', 'if(attack&&pull>4){'); swap('if(attack&&a<5){', 'if(0){'); swap('else if(!attack&&(caster', 'else if(0&&(caster');
swap('frames.push({world,', 'frames.push({tip:[X(endX),Y(endY)],world,');
const tmp = join(tmpdir(), `pose_rig_${process.pid}.mjs`); writeFileSync(tmp, code); const { animate } = await import(pathToFileURL(tmp)); rmSync(tmp);
// hand (hx, hy), weapon angle, off hand (ox, oy, oa), body (dx, dy), feet l and r
const POSE = {
  knight: { hx: 8, hy: -14, angle: -16, ox: 3, oy: -1, dy: 0, l: -4, r: 5, headY: -1 },
  axe: { hx: 6, hy: -13, angle: -8, dy: 1, l: -5, r: 5 },
  blade: { hx: 9, hy: -10, angle: 8, dx: 4, dy: 4, l: -6, r: 10, headX: 2, headY: 1 },
  bow: { hx: 4, hy: -2, pull: 19, dx: -2, dy: 1, l: -5, r: 5, headX: -1 },
  mage: { hx: 5, hy: -13, angle: 4, dy: 0, l: -4, r: 4, headY: -1 },
  heal: { hx: 5, hy: -10, angle: 6, dy: 0, l: -3, r: 3 },
  tink: { hx: 6, hy: -12, angle: -6, dy: 0, l: -5, r: 5 },
  hook: { hx: 9, hy: -5, angle: 34, dx: 2, dy: 2, l: -6, r: 8 },
  necro: { hx: 5, hy: -11, angle: 2, dy: 0, l: -4, r: 4 },
  luck: { hx: 8, hy: -9, angle: 12, dy: 0, l: -4, r: 5 }
};
mkdirSync(out, { recursive: true }); const meta = {};
// the rotated parts leave a few loose pixels: drop every island under 70
const clean = im => { const seen = new Uint8Array(im.p.length); for (let i = 0; i < im.p.length; i++) { if (seen[i] || !(im.p[i] >>> 24)) continue; const q = [i]; seen[i] = 1; for (let k = 0; k < q.length; k++) { const x = q[k] % im.w, y = (q[k] - x) / im.w; for (const [u, v] of [[1, 0], [-1, 0], [0, 1], [0, -1], [1, 1], [-1, 1], [1, -1], [-1, -1]]) { const a = x + u, b = y + v, j = b * im.w + a; if (a < 0 || b < 0 || a >= im.w || b >= im.h || seen[j] || !(im.p[j] >>> 24)) continue; seen[j] = 1; q.push(j); } } if (q.length < 70) for (const j of q) im.p[j] = 0; } return im; };
const pack = (key, frames) => { frames.forEach(f => clean(f.icon)); const [x, y, w, h] = bounds(frames.map(f => f.icon)); const s = new Img(w * frames.length, h); frames.forEach((f, i) => s.paste(f.icon.crop(x, y, w, h), i * w, 0)); s.save(join(out, key + '.png')); meta[key] = { n: frames.length, w, h, px: 136 - x, py: 192 - y, tip: frames.map(f => [f.tip[0] - x, f.tip[1] - y]) }; };
const only = process.argv.slice(2);
names.forEach((id, n) => { if (only.length && !only.includes(id)) return; const f = forms(n)[0];
  const p = POSE[id], P = fr => { const b = [0, .5, 1][fr] ?? 0; return { ...p, dy: (p.dy || 0) + b * 1.1, headY: (p.headY || 0) + b * .5, hy: p.hy + b * .7 }; }; P.l = p.l; P.r = p.r;
  for (const H of [128, 92]) pack(`act${H}_${id}`, animate(id, 0, f, H, P).slice(0, 3)); pack(`run_${id}`, animate(id, 0, f, 92)); pack(`idle128_${id}`, animate(id, 0, f, 128, 'idle'));
  const H = 99, [axis, jaw] = rigs[id][0]; f(H).outline().crop(Math.round((axis + 1) * H / 64) - 42, Math.max(0, Math.round((jaw - 31) * H / 64) - 1), 84, 64).save(join(out, `bust_${id}.png`)); });
writeFileSync(join(out, 'poses.json'), JSON.stringify(meta)); console.log(Object.keys(meta).length, 'sheets');
