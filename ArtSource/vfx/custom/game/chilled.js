// Slot Battler custom effect (authored with pixelfx): the "slowed / chilled" status, a small loop over a unit.
import { fit, cycle, band, TAU, WHITE } from "../../../../Tools/pixelfx/src/core/index.js";

const D = 1.6;
export const meta = {
  name: "Chilled",
  desc: "Chilled and slowed: a frost ring shimmers round the feet, cold mist creeps along the floor and small snowflakes sway slowly down past the body.",
  tags: ["status", "ice", "slow", "chill", "loop"],
  size: [48, 52],
  origin: [24, 44],
  duration: D,
  loop: true,
  fps: 30,
  bg: "ground",
  options: {
    palette: ["#151a3d", "#1f3a78", "#2f66b8", "#4a9be0", "#7cc8f4", "#b4e6ff", "#e0f6ff", "#ffffff"],
    seed: 4,
  },
};

function flake(p, x, y, size, C, tw) {
  const X = Math.round(x), Y = Math.round(y), hot = tw > 0.6 ? WHITE : C[6];
  p.px(X, Y, hot);
  for (const [dx, dy] of [[1, 0], [-1, 0], [0, 1], [0, -1]]) {
    p.px(X + dx, Y + dy, C[6]);
    if (size >= 2) p.px(X + dx * 2, Y + dy * 2, C[5]);
    if (size >= 3) p.px(X + dx * 3, Y + dy * 3, C[4]);
  }
  if (size >= 2) for (const [dx, dy] of [[1, 1], [-1, 1], [1, -1], [-1, -1]]) p.px(X + dx, Y + dy, C[4]);
  if (size >= 3) for (const [dx, dy] of [[2, 2], [-2, 2], [2, -2], [-2, -2]]) p.px(X + dx, Y + dy, C[3]);
  p.glow(X + 0.5, Y + 0.5, 3 + size * 2, C[4], 0.22 + 0.2 * tw);
}

export function drawBack(p, t, o) {
  const C = fit(o.palette, 8), ph = t / D;
  // cold mist hugging the floor
  cycle(t, D, 7, o.seed + 2, (r) => r.range(0.7, 1.1), (age, life, r) => {
    const u = age / life, x = r.range(-13, 13) + r.range(-6, 6) * u, y = -1 - r.range(0, 2) - 2 * u;
    p.disc(x, y, r.range(2.5, 4) * (0.7 + 0.6 * u), C[5], Math.min(1, u * 6) * (1 - u) * 0.32);
  });
  // the far half of the frost ring
  band(p, 0, 0, 15, 0.32, 1.6, 0.9, [C[2], C[3], C[4], C[5]], (g) => Math.sin(g) < 0);
  void ph;
}

export function draw(p, t, o) {
  const C = fit(o.palette, 8), ph = t / D;
  // the near half of the frost ring, with glints running round it
  band(p, 0, 0, 15, 0.32, 1.6, 1, [C[3], C[4], C[5], C[6]], (g) => Math.sin(g) >= 0);
  for (let i = 0; i < 3; i++) {
    const a = (i / 3) * TAU + ph * TAU;
    if (Math.sin(a) >= -0.2) p.px(Math.cos(a) * 15, Math.sin(a) * 15 * 0.32, WHITE);
  }
  // little icicles standing on the ring
  for (const [x, h] of [[-12, 3], [-6, 4], [7, 4], [12, 3]]) for (let k = 0; k < h; k++) p.px(x, 3 - k, k === h - 1 ? C[7] : k > 0 ? C[5] : C[4]);
  // snowflakes swaying slowly down past the body
  cycle(t, D, 5, o.seed + 7, () => D * 0.9, (age, life, r, i) => {
    const u = age / life, x = r.range(-13, 13) + Math.sin(u * TAU + i * 1.7) * 3, y = -38 + u * 34;
    const fadeIn = Math.min(1, u * 6), fadeOut = Math.min(1, (1 - u) * 5);
    if (fadeIn * fadeOut < 0.5) return p.px(x, y, C[5]);
    flake(p, x, y, i % 3 === 0 ? 3 : 2, C, 0.5 + 0.5 * Math.sin((ph * 2 + i * 0.37) * TAU));
  });
  p.glow(0, 0, 18, C[3], 0.12);
}
