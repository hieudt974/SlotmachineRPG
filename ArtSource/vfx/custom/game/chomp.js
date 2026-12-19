// Slot Battler custom effect (authored with pixelfx): a devouring bite. Jaws open round the point, snap shut and fade.
import { Particles, Lights, P, Rng, fit, sparkle, clamp, ease, hex, WHITE, mix } from "../../../../Tools/pixelfx/src/core/index.js";

const OPEN = 0.1, SNAP = 0.2, HOLD = 0.36, END = 0.7;
export const meta = {
  name: "Chomp",
  desc: "A devouring bite: two rows of fangs gape open round the target, slam shut in a white flash with a spray of red, grind for a beat and dither away.",
  tags: ["melee", "bite", "jaws", "devour", "one-shot"],
  size: [72, 64],
  origin: [36, 32],
  duration: END,
  loop: false,
  fps: 30,
  bg: "dark",
  options: {
    palette: ["#14040a", "#3a0a14", "#6a101c", "#a01824", "#d42a30", "#ff5a50", "#ff9a8a", "#ffffff"],
    bone: ["#6a5a66", "#b8ad96", "#e4dcc8", "#fffaf0"],
    width: 34,
    seed: 6,
  },
};

const UP = [[-14, 6], [-7, 9], [0, 10], [7, 9], [14, 6]], LOW = [[-10.5, 7], [-3.5, 9], [3.5, 9], [10.5, 7]];

export function create(o) {
  const C = fit(o.palette, 8), Bn = fit(o.bone, 4), R = new Rng(o.seed), K = o.width / 34;
  const ps = new Particles({ rng: R, ground: () => 40, sparks: [WHITE, C[6], C[5], C[4]] }), lights = new Lights();
  let t = 0, snapped = false;
  // half the gap between the two rows of tips: wide open, then shut (the rows interlock past each other)
  const gap = (tt) => (tt < OPEN ? 17 - 2 * ease.outCubic(tt / OPEN) + 0 : tt < SNAP ? 15 - 18.5 * Math.pow((tt - OPEN) / (SNAP - OPEN), 2.2) : -3.5 + (tt < HOLD ? Math.sin((tt - SNAP) * 70) * 0.8 * (1 - (tt - SNAP) / (HOLD - SNAP)) : 0));
  const alpha = (tt) => (tt < 0.05 ? tt / 0.05 : tt < HOLD ? 1 : clamp(1 - (tt - HOLD) / (END - HOLD - 0.04)));
  function jaw(p, dir, g, a, white) {
    const teeth = dir < 0 ? UP : LOW;
    // the gum: a dark arch the teeth hang from
    for (let x = -19; x <= 19; x++) {
      const arch = 5 * (1 - (x / 19) * (x / 19)), base = g + 8 + arch;
      for (let k = 0; k < 4; k++) {
        const y = dir * (base + k);
        p.dot(x * K, y, white ? WHITE : k === 0 ? C[4] : k === 1 ? C[3] : k === 2 ? C[2] : C[1], a);
      }
    }
    for (const [tx, h] of teeth) {
      const arch = 5 * (1 - (tx / 19) * (tx / 19)), base = g + 8 + arch, tip = g - (h - 8) * 0.4, w = 3.2;
      // a fang: lit on its left, shaded on its right, a dark edge
      const y0 = dir * base, y1 = dir * tip;
      p.tri((tx - w - 0.8) * K, y0, (tx + w + 0.8) * K, y0, tx * K, y1 + dir * 1.2, white ? WHITE : Bn[0], a);
      p.tri((tx - w) * K, y0, (tx + w) * K, y0, tx * K, y1, white ? WHITE : Bn[2], a);
      p.tri((tx - w) * K, y0, (tx - 0.6) * K, y0, tx * K - 0.4, y1, white ? WHITE : Bn[3], a);
      p.tri((tx + 1.4) * K, y0, (tx + w) * K, y0, tx * K + 0.4, y1 - dir * 1.5, white ? WHITE : Bn[1], a);
    }
  }
  return {
    update(dt) {
      t += dt;
      if (!snapped && t >= SNAP) {
        snapped = true;
        lights.add(0, 0, 34, WHITE, 0.9, 0.12);
        lights.add(0, 0, 44, C[4], 0.6, 0.4);
        for (let i = 0; i < 22; i++) {
          const a = R.range(0, Math.PI * 2), sp = R.range(60, 210), side = Math.cos(a) > 0 ? 1 : -1;
          ps.spawn(P.SPARK, R.range(-14, 14), R.range(-2, 2), Math.abs(Math.cos(a)) * sp * side * 1.3, Math.sin(a) * sp * 0.55 - 20, R.range(0.15, 0.4));
        }
        for (let i = 0; i < 6; i++) ps.spawn(P.STAR, R.range(-18, 18), R.range(-6, 6), R.range(-20, 20), R.range(-20, 20), R.range(0.2, 0.45), R.pick([WHITE, C[6]]), R.range(1, 2));
      }
      ps.update(dt);
      lights.update(dt);
    },
    drawBack(p) {
      if (t >= END) return;
      const g = gap(t), a = alpha(t);
      // the dark of the maw between the jaws
      if (t < SNAP + 0.02 && g > 0)
        for (let y = Math.floor(-g - 8); y <= Math.ceil(g + 8); y++)
          for (let x = -18; x <= 18; x++) {
            const d = Math.hypot(x / 19, y / (g + 9));
            if (d < 1) p.blend(x * K, y, C[0], 0.42 * a * (1 - d * d * 0.6));
          }
    },
    draw(p) {
      if (t < END) {
        const g = gap(t), a = alpha(t), white = t >= SNAP && t < SNAP + 0.045;
        jaw(p, -1, g, a, white);
        jaw(p, 1, g, a, white);
        const e = t - SNAP;
        if (e >= 0 && e < 0.16) {
          // the bite line: a white slash across the shut teeth, cooling to red
          const k = e / 0.16, L = 24 * (1 - k * 0.3);
          p.line(-L * K, 0, L * K, 0, k < 0.4 ? WHITE : mix(C[6], C[4], k), 1 - k * 0.6);
          if (k < 0.5) p.line(-L * K * 0.7, 1, L * K * 0.7, 1, C[6], 0.9);
          sparkle(p, 0, 0, 10 * (1 - k), WHITE, C[5], 0.7);
          p.glowLine(-L * K, 0, L * K, 0, 7, C[4], 0.5 * (1 - k));
        }
      }
      ps.draw(p);
      lights.draw(p);
      void hex;
    },
  };
}
