#!/usr/bin/env node
// Render pixelfx effects to transparent sprite sheets (same output as `tools/render.mjs --sheet --no-actor`),
// but for effects that wrap a character (meta.actor) it passes a "ghost" actor: same geometry as the stock
// dummy, with an empty mask, so nothing body-shaped (tinted dummy, silhouette rim) ends up in the sheet.
//
//   node render_fx.mjs jobs.json <outDir>
// jobs.json: [{ "id": "holy/heal", "variant": "heal@game", "opts": {...}, "seed": 3, "fps": 30, "actor": "ghost",
//              "scale": 0.6, "glowWhite": 0.35, "dropDark": false }]
//   actor: "ghost" (default; empty mask), "tiny" (a 1 px mask at the chest, for effects that need a rim to spawn
//   from), "stock" (the library's dummy mask; body-shaped paint will be in the sheet).
// Ids that exist under ./custom/<category>/<name>.js (this project's own effects, written with the pixelfx API)
// are loaded from there instead of the library.
// writes <outDir>/<category>/<variant>/<name>.png + .json
import { readFileSync, existsSync } from "node:fs";
import { join, dirname } from "node:path";
import { fileURLToPath, pathToFileURL } from "node:url";

const HERE = dirname(fileURLToPath(import.meta.url));
const PIXELFX = process.env.PIXELFX_DIR ?? join(HERE, "..", "..", "Tools", "pixelfx");
const lib = await import(pathToFileURL(join(PIXELFX, "tools", "lib", "fxlib.mjs")).href);
const core = await import(pathToFileURL(join(PIXELFX, "src", "core", "index.js")).href);
const actorMod = await import(pathToFileURL(join(PIXELFX, "src", "core", "actor.js")).href);

function ghostActor(k, tiny) {
  const a = actorMod.stockActor(k), data = new Uint8Array(a.mask.w * a.mask.h), pixels = new Uint32Array(a.pixels.length);
  if (tiny) {
    const i = Math.floor(a.mask.h * 0.45) * a.mask.w + Math.floor(a.mask.w / 2);
    data[i] = 1;
    pixels[i] = a.pixels[i] || 0xffffffff;
  }
  return { ...a, mask: { w: a.mask.w, h: a.mask.h, data }, pixels };
}

// Optional per-job "scale" (0 < s <= 1): renders the effect smaller without resampling pixels. The painter's
// local->frame transform is scaled about the effect's origin, so positions and filled shapes shrink while
// 1 px lines, sparks and single pixels stay 1 px (a resampled sheet would lose them). Light radii shrink too.
// This patches the Painter at run time; the library's files are not modified.
let SCALE = 1;
const PP = core.Painter.prototype, place0 = PP.place, glow0 = PP.glow, glowLine0 = PP.glowLine, glowRing0 = PP.glowRing;
PP.place = function (x, y, flip, angle) {
  place0.call(this, x, y, flip, angle);
  this.cs *= SCALE;
  this.sn *= SCALE;
  return this;
};
PP.fromX = function (sx, sy) { const dx = sx - this.tx, dy = sy - this.ty; return ((dx * this.cs + dy * this.sn) * this.fx) / (SCALE * SCALE); };
PP.fromY = function (sx, sy) { const dx = sx - this.tx, dy = sy - this.ty; return (-dx * this.sn + dy * this.cs) / (SCALE * SCALE); };
PP.glow = function (x, y, r, c, k) { return glow0.call(this, x, y, SCALE < 1 ? Math.max(1.5, r * SCALE) : r, c, k); };
PP.glowLine = function (x0, y0, x1, y1, r, c, k) { return glowLine0.call(this, x0, y0, x1, y1, SCALE < 1 ? Math.max(1.5, r * SCALE) : r, c, k); };
PP.glowRing = function (x, y, R, r, c, k) { return glowRing0.call(this, x, y, R * SCALE, SCALE < 1 ? Math.max(1.5, r * SCALE) : r, c, k); };

// Color + light -> straight-alpha RGBA, like the library's composite(frame, out, null), with two extras:
//  glowWhite (0..1): light that falls on transparency is pulled toward white before it becomes "color with alpha".
//    A saturated glow alpha-blended over a mid-tone or bright background darkens it; a paler one still reads as light.
//  dropDark: near-black color pixels are dropped first (an effect's "the scene darkens" veil is not part of a sprite).
function bake(C, L, n, glowWhite, dropDark) {
  const out = new Uint8ClampedArray(n * 4);
  for (let i = 0; i < n; i++) {
    let c = C[i];
    const l = L[i] & 0xffffff;
    if (dropDark && c && Math.max(c & 255, (c >>> 8) & 255, (c >>> 16) & 255) < 20) c = 0;
    let r = c & 255, g = (c >>> 8) & 255, b = (c >>> 16) & 255, a = c >>> 24;
    if (l) {
      let lr = l & 255, lg = (l >>> 8) & 255, lb = (l >>> 16) & 255;
      if (a < 255) {
        const m = Math.max(lr, lg, lb);
        lr += (m - lr) * glowWhite; lg += (m - lg) * glowWhite; lb += (m - lb) * glowWhite;
        const pa = a / 255, pr = r * pa + lr, pg = g * pa + lg, pb = b * pa + lb, na = Math.min(1, Math.max(pa, m / 255));
        if (na > 0) { r = Math.min(255, pr / na); g = Math.min(255, pg / na); b = Math.min(255, pb / na); a = na * 255; }
      } else {
        r = Math.min(255, r + lr); g = Math.min(255, g + lg); b = Math.min(255, b + lb);
      }
    }
    const j = i * 4;
    out[j] = r; out[j + 1] = g; out[j + 2] = b; out[j + 3] = a;
  }
  return out;
}

const [jobsFile, outDir] = process.argv.slice(2);
const jobs = JSON.parse(readFileSync(jobsFile, "utf8"));
let failed = 0;
for (const job of jobs) {
  try {
    const custom = existsSync(join(HERE, "custom", job.id + ".js"));
    const fx = custom ? await lib.loadEffect(job.id, join(HERE, "custom")) : await lib.loadEffect(job.id);
    const options = { ...(job.opts ?? {}) };
    if (fx.meta.actor && job.actor !== "stock") options.actor = ghostActor(fx.meta.actor === 2 ? 2 : 1, job.actor === "tiny");
    SCALE = job.scale ?? 1;
    const r = lib.renderFrames(fx, { fps: job.fps, seed: job.seed, bg: "none", actor: false, options });
    const [cat, name] = job.id.split("/");
    const dir = join(outDir, cat, job.variant ?? name);
    SCALE = 1;
    for (const f of r.frames) f.clear = bake(f.raw, f.light, r.w * r.h, job.glowWhite ?? 0, !!job.dropDark);
    const s = lib.spriteSheet(fx, r, name);
    s.json.meta.pixelfx.renderScale = job.scale ?? 1;
    lib.save(join(dir, `${name}.png`), s.png);
    lib.save(join(dir, `${name}.json`), JSON.stringify(s.json, null, 1));
    console.log(`${job.id} -> ${job.variant ?? name}  ${r.n} frames ${r.w}x${r.h}`);
  } catch (e) {
    failed++;
    console.error(`${job.id} FAILED: ${e.stack ?? e}`);
  }
}
process.exit(failed ? 1 : 0);
