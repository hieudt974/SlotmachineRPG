// Slot Battler custom effect (authored with pixelfx): a boulder rolling right, in place, as a seamless loop.
// Reuses pixelfx's faceted stone (src/fx/nature/_lib.js).
import { Rng, fit, cycle, TAU, hex, mix } from "../../../../Tools/pixelfx/src/core/index.js";
import { stoneShape, drawRock } from "../../../../Tools/pixelfx/src/fx/nature/_lib.js";

const D = 0.8;
export const meta = {
  name: "Boulder roll",
  desc: "A faceted boulder rolls right on the spot: it turns once a loop, hops a little, kicks dust and gravel out behind and trails speed lines.",
  tags: ["nature", "earth", "rock", "projectile", "directional", "loop"],
  size: [72, 44],
  origin: [44, 38],
  duration: D,
  loop: true,
  fps: 30,
  bg: "ground",
  options: {
    palette: ["#100e12", "#1e1a22", "#302a36", "#463e4c", "#5e5464", "#7c7080", "#a0949e", "#cec4c8"],
    size: 11,
    seed: 11,
  },
};

const SHAPES = new Map();
const shapeFor = (seed) => {
  if (!SHAPES.has(seed)) SHAPES.set(seed, stoneShape(new Rng(seed), 8));
  return SHAPES.get(seed);
};
const MOSS = [hex("#1f3a1e"), hex("#3f7a2c"), hex("#7cb83a")];

export function drawBack(p, t, o) {
  const S = fit(o.palette, 8), RAD = o.size, DUST = mix(S[6], hex("#9a8f86"), 0.4);
  // dust rolling out behind, along the floor
  cycle(t, D, 9, o.seed + 3, (r) => r.range(0.35, 0.6), (age, life, r) => {
    const u = age / life, x = -RAD * 0.6 - r.range(0, 4) - (26 * u + 6 * u * u), y = -1.5 - r.range(0, 3) - 7 * u * u;
    const rad = r.range(2.2, 3.6) * (0.6 + 0.8 * u), a = Math.min(1, u * 8) * (1 - u) * 0.55;
    p.disc(x, y, rad, DUST, a);
    p.disc(x - rad * 0.2, y - rad * 0.3, rad * 0.55, mix(DUST, hex("#ffffff"), 0.18), a * 0.6);
  });
}

export function draw(p, t, o) {
  const S = fit(o.palette, 8), RAD = o.size, ph = t / D, ang = ph * TAU;
  const hop = Math.abs(Math.sin(ph * TAU)) * 1.6, x = 0, y = -RAD * 0.92 - hop;
  // speed lines trailing it
  for (let i = 0; i < 4; i++) {
    const off = (i - 1.5) * RAD * 0.5, L = 7 + ((i + Math.floor(ph * 8)) % 3) * 4, x0 = -RAD - 3 - ((i * 5 + Math.floor(ph * 8) * 3) % 5);
    p.line(x0, y + off, x0 - L, y + off, i % 2 ? S[5] : S[6], 0.75);
  }
  drawRock(p, x, y, RAD, ang, shapeFor(o.seed), S);
  // its own surface turning with it: pits and a mossy rim
  const c = Math.cos(ang), s = Math.sin(ang), at = (u, v) => [x + (u * c - v * s) * RAD * 0.8, y + (u * s + v * c) * RAD * 0.8];
  for (const [u, v] of [[0.42, 0.12], [-0.3, 0.38], [0.05, -0.45]]) {
    const [px, py] = at(u, v);
    p.px(px, py, S[3]);
  }
  for (let k = 0; k < 9; k++) {
    const g = 3.6 + (k / 8) * 1.3, rr = k % 3 === 1 ? 0.78 : 0.92, [px, py] = at(Math.cos(g) * rr, Math.sin(g) * rr);
    p.px(px, py, MOSS[k % 3 === 1 ? 0 : py < y ? 2 : 1]);
  }
  p.glow(x, y, RAD * 2, S[6], 0.1);
  // gravel kicked up behind the contact point
  cycle(t, D, 7, o.seed + 9, (r) => r.range(0.25, 0.4), (age, life, r, i) => {
    const vx = -r.range(30, 70), vy = -r.range(40, 90), gx = -RAD * 0.4 + vx * age, gy = -1 + vy * age + 0.5 * 520 * age * age;
    if (gy > 0) return;
    p.px(gx, gy, i % 2 ? S[5] : S[4]);
    if (i % 3 === 0) p.px(gx + 1, gy, S[3]);
  });
}
