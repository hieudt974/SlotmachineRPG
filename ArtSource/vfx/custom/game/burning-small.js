// Slot Battler custom effect (authored with pixelfx): the "burning" status as a small loop over a unit, with no
// body painted in. Built from pixelfx's flame tongue, ember and smoke (src/fx/status/_lib.js).
import { fit, cycle, hex, mix } from "../../../../Tools/pixelfx/src/core/index.js";
import { tongue, ember, smoke, tnoise, travel } from "../../../../Tools/pixelfx/src/fx/status/_lib.js";

const D = 1.2;
export const meta = {
  name: "Burning (small)",
  desc: "On fire: little flames lick up from the feet and from a few spots on the body, flaring twice a loop, sparks stream up and thin smoke drifts off.",
  tags: ["status", "fire", "burn", "dot", "loop"],
  size: [48, 60],
  origin: [24, 52],
  duration: D,
  loop: true,
  fps: 30,
  bg: "ground",
  options: {
    palette: ["#4a1712", "#7a1a14", "#b02a16", "#e0501a", "#f2701f", "#ffa030", "#ffcf5a", "#fff3a6", "#ffffff"],
    smoke: "#5b5566",
    seed: 3,
  },
};

// [x, y (0 = floor), height, half-width, back?]
const SPOTS = [[-9, 0, 9, 2.6, 0], [0, 1, 12, 3.2, 0], [9, 0, 8, 2.4, 0], [-4, 0, 7, 2.2, 1], [5, 0, 8, 2.2, 1], [-8, -15, 6, 1.8, 0], [7, -19, 6, 1.8, 0], [-1, -27, 5, 1.6, 1]];
const flareOf = (t) => Math.exp(-((t % (D / 2)) / 0.14));

export function drawBack(p, t, o) {
  const F = fit(o.palette, 9).reverse(), fl = flareOf(t), smokeC = mix(hex(o.smoke), F[6], 0.2);
  p.glow(0, -1, 20, mix(F[3], F[4], 0.5), 0.2 + 0.16 * fl);
  cycle(t, D, 10, o.seed + 4, (r) => r.range(0.7, 1.1), (age, life, r, i) => {
    const sp = SPOTS[i % SPOTS.length], x = sp[0] + travel(8, 6, 0.8, age) + Math.sin(age * 4 + i) * 1.2, y = sp[1] - sp[2] - 2 - travel(18, 6, 1, age);
    smoke(p, x, y, r.range(1.1, 1.9), age / life, smokeC, 0.85);
  });
  SPOTS.forEach(([x, y, h, w, back], i) => {
    if (!back) return;
    const hh = h * (0.85 + 0.25 * tnoise(t, D, 5, i * 5 + o.seed)) * (1 + 0.5 * fl);
    tongue(p, x, y, hh, w, 1.2 + tnoise(t, D, 3, i * 5 + 9) * 1.2, F, t, D, i * 17 + o.seed);
  });
}

export function draw(p, t, o) {
  const F = fit(o.palette, 9).reverse(), fl = flareOf(t);
  SPOTS.forEach(([x, y, h, w, back], i) => {
    if (back) return;
    const hh = h * (0.85 + 0.25 * tnoise(t, D, 5, i * 5 + o.seed)) * (1 + 0.6 * fl);
    tongue(p, x, y, hh, w * (1 + 0.2 * fl), 1.2 + tnoise(t, D, 3, i * 5 + 9) * 1.4, F, t, D, i * 17 + o.seed);
    p.glow(x, y - 2, 7 + 4 * fl, F[4], 0.2 + 0.25 * fl);
  });
  cycle(t, D, 14, o.seed + 6, (r) => r.range(0.5, 0.9), (age, life, r, i) => {
    const sp = SPOTS[i % SPOTS.length], x = sp[0] + r.range(-1.5, 1.5) + travel(8 + r.range(-10, 6), 5, 1.2, age) + Math.sin(age * 9 + i) * 1.2 * age;
    const y = sp[1] - 2 + travel(-r.range(25, 50), -18, 1.4, age);
    ember(p, x, y, age / life, [F[1], F[3], F[5]], age + i);
  });
}
