// Slot Battler custom effect (authored with pixelfx): a stat buff, arrows rising round a unit, looping.
import { fit, cycle, band, TAU, WHITE } from "../../../../Tools/pixelfx/src/core/index.js";

const D = 1.2;
export const meta = {
  name: "Buff up",
  desc: "A buff takes hold: bright arrows rise past the body one after another, fading in at the feet and out over the head, with sparkles and a warm ring on the floor.",
  tags: ["status", "buff", "arrows", "loop"],
  size: [44, 56],
  origin: [22, 50],
  duration: D,
  loop: true,
  fps: 30,
  bg: "ground",
  options: {
    palette: ["#2a1405", "#6a2c08", "#b8520c", "#f08a14", "#ffc02a", "#ffe36a", "#fff6c4", "#ffffff"],
    seed: 5,
  },
};

const ARROW = [
  "...w...",
  "..whw..",
  ".whhhw.",
  "whhmmmw",
  "wwhmmww",
  ".whmmo.",
  ".whmmo.",
  ".ooooo.",
];

export function drawBack(p, t, o) {
  const C = fit(o.palette, 8);
  band(p, 0, 0, 13, 0.3, 1.4, 0.8, [C[1], C[2], C[3], C[4]], (g) => Math.sin(g) < 0);
}

export function draw(p, t, o) {
  const C = fit(o.palette, 8), ph = t / D, pulse = 0.5 + 0.5 * Math.sin(ph * TAU * 2);
  band(p, 0, 0, 13, 0.3, 1.4, 0.95, [C[2], C[3], C[4], C[5]], (g) => Math.sin(g) >= 0);
  p.glow(0, 0, 16, C[3], 0.14 + 0.08 * pulse);
  const pal = { w: C[2], h: C[6], m: C[4], o: C[2] };
  // three lanes of arrows, each rising once a loop, staggered
  const lanes = [[-12, 0], [0, 0.45], [11, 0.75], [-5, 0.6], [6, 0.2]];
  lanes.forEach(([x, off], i) => {
    const u = (ph + off) % 1, big = i < 3, y = -4 - u * (big ? 34 : 28) - (big ? 0 : 4);
    const a = Math.min(1, u * 5) * Math.min(1, (1 - u) * 3.5);
    if (big) {
      p.sprite(ARROW, pal, Math.round(x) - 3, Math.round(y) - 4, { a });
      if (a > 0.5) p.glow(x + 0.5, y, 6, C[4], 0.25);
      // a short trail under it
      for (let k = 1; k <= 3; k++) p.dot(Math.round(x), Math.round(y) + 4 + k * 2, C[4], a * (0.7 - k * 0.18));
    } else {
      // small chevrons between the lanes
      const X = Math.round(x), Y = Math.round(y);
      p.dot(X, Y, C[6], a); p.dot(X - 1, Y + 1, C[5], a); p.dot(X + 1, Y + 1, C[5], a); p.dot(X - 2, Y + 2, C[4], a); p.dot(X + 2, Y + 2, C[4], a);
    }
  });
  // sparkles
  cycle(t, D, 6, o.seed + 1, (r) => r.range(0.3, 0.5), (age, life, r) => {
    const u = age / life, x = Math.round(r.range(-15, 15)), y = Math.round(-r.range(4, 38) - u * 6);
    p.px(x, y, WHITE);
    if (u > 0.25 && u < 0.75) { p.px(x - 1, y, C[5]); p.px(x + 1, y, C[5]); p.px(x, y - 1, C[5]); p.px(x, y + 1, C[5]); }
  });
}
