// Slot Battler custom effect (authored with pixelfx): a red danger telegraph ring on the floor, looping.
import { fit, band, TAU, hex, WHITE } from "../../../../Tools/pixelfx/src/core/index.js";

const D = 1.0;
export const meta = {
  name: "Warning circle",
  desc: "A red telegraph on the floor: a solid outer ring with turning ticks, a translucent fill that breathes, and a ring that swells from the middle out to the rim once a loop.",
  tags: ["ui", "telegraph", "warning", "ground", "loop"],
  size: [80, 40],
  origin: [40, 20],
  duration: D,
  loop: true,
  fps: 30,
  bg: "ground",
  options: {
    palette: ["#2a0508", "#5a0a10", "#8e1218", "#c41e24", "#f03a34", "#ff7a5a", "#ffc0a0", "#ffffff"],
    radius: 32,
    squash: 0.42,
    seed: 1,
  },
};

export function draw(p, t, o) {
  const C = fit(o.palette, 8), R = o.radius, SY = o.squash, ph = t / D, pulse = 0.5 + 0.5 * Math.sin(ph * TAU);
  // translucent fill, a little stronger toward the rim, breathing
  for (let y = Math.floor(-R * SY); y <= Math.ceil(R * SY); y++)
    for (let x = -R; x <= R; x++) {
      const d = Math.hypot((x + 0.5) / R, (y + 0.5) / (R * SY));
      if (d < 0.97) p.blend(x, y, C[3], (0.16 + 0.12 * d * d) * (0.75 + 0.25 * pulse));
    }
  // the swelling ring: fills the zone from the middle out
  const grow = ph, rr = R * (0.12 + 0.86 * grow);
  band(p, 0, 0, rr, SY, 1.5, 0.95 * (1 - grow * grow * 0.7), [C[2], C[3], C[4], C[5]]);
  // the rim: solid, with a hot edge that flashes at the top of the pulse
  band(p, 0, 0, R, SY, 2.2, 1, [C[2], C[3], C[4], pulse > 0.8 ? C[6] : C[5]]);
  // ticks turning round the rim
  for (let i = 0; i < 8; i++) {
    const a = (i / 8) * TAU + ph * (TAU / 8), ca = Math.cos(a), sa = Math.sin(a);
    for (let k = 0; k < 4; k++) p.px(ca * (R - 3 - k), sa * (R - 3 - k) * SY, k === 0 ? C[6] : C[5]);
  }
  // a small hot mark at the middle
  p.px(0, 0, C[6]);
  p.px(-1, 0, C[4]); p.px(1, 0, C[4]); p.px(0, -1, C[4]); p.px(0, 1, C[4]);
  for (let i = 0; i < 24; i++) {
    const a = (i / 24) * TAU;
    p.glow(Math.cos(a) * R, Math.sin(a) * R * SY, 5, C[4], 0.05 + 0.05 * pulse);
  }
  void WHITE; void hex;
}
