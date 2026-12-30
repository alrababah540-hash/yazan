import { ramp } from './common.js';
export const KEYS = [
  { t: 0, p: [760, 900, 120], g: [-90, 80, 60], f: [40] },
  { t: 3.5, p: [452, 566, 30], g: [-84, 84, 47], f: [42] },
  { t: 6, p: [150, 900, 900], g: [-420, 60, 0], f: [44] },
  { t: 9, p: [-1500, 620, 1950], g: [-2860, -860, 0], f: [44] },
  { t: 12, p: [-420, 1450, 1450], g: [-1690, 3230, 0], f: [46] },
  { t: 15, p: [-4300, -100, 1900], g: [-5760, -1960, 0], f: [44] },
  { t: 18, p: [20500, -3900, 2100], g: [22650, -5800, 0], f: [46] },
  { t: 20.2, p: [-1100, 4700, 420], g: [-1690, 3000, 20], f: [50] },
  { t: 21.5, p: [-2140, 3275, 62], g: [-1560, 2975, 22], f: [50] },
  { t: 22.8, p: [-1050, 2150, 130], g: [-160, 200, 50], f: [50] },
  { t: 24, p: [330, 690, 46], g: [-110, 100, 56], f: [46] },
  { t: 26.8, p: [300, 215, 12], g: [-86, 92, 30], f: [47], s: [.06, .30] },
  { t: 28.4, p: [140.4, 12.8, 3.93], g: [-45, 87.8, 3.93], f: [47.27], s: [.27, .6805] },
  { t: 37, p: [140.4, 12.8, 3.93], g: [-45, 87.8, 3.93], f: [47.27], s: [.27, .6805] },
].map((k) => ({ s: [0, 0], ...k }));
export const DEST = [['adgm_galleria', 6.2, 8.7, 10, 'Al Maryah Island', [-2640, -540, 330]], ['louvre', 9.4, 11.7, 20, 'Louvre Abu Dhabi', [-1732, 3036, 250]], ['wtc_downtown', 12.4, 14.7, 20, 'Downtown Abu Dhabi', [-5870, -2030, 330]], ['airport_terminal_a', 15.2, 17.7, 30, 'Zayed International Airport', [22750, -5900, 560]]];
const mix = (a, b, k) => a.map((v, i) => v + (b[i] - v) * k);
export function CUES(t, routes) {
  const gold = .55 * ramp(t, 9, 19) + .45 * ramp(t, 19, 23), io = (a, b, c = .5) => ramp(t, a, a + c) * (1 - ramp(t, b - c, b));
  let sun = mix([.62, .62, -.55], [-.05, .78, -.72], ramp(t, 5, 12)); sun = mix(sun, [-.62, .24, -.70], ramp(t, 13, 21));
  const S = { gold, sun, route: {}, spots: [], disc: [], num: '', sub: '', ring: 0, aNum: 0, aSub: 0, q: '', aQ: 0, pearl: null, louvre: 0, dark: 1 };
  DEST.forEach(([k, a, b, m, name, d], i) => {
    const e = ramp(t, a, b); S.route[k] = [e, 1 - ramp(t, 18.6, 19.8)]; const on = ramp(t, b - .15, b + .3); S.spots.push([...d, on * (1 - .9 * ramp(t, b + 1.2, b + 2.6))]); S.disc.push(on * (1 - ramp(t, 18.6, 19.5)));
    const end = i < 3 ? DEST[i + 1][1] : 18.6;
    if (t >= a && t < end) { const m0 = i ? DEST[i - 1][3] : 0, v = m0 + (m - m0) * ramp(t, a, b - .1); S.num = String(Math.round(v)); S.ring = v / 30; S.aNum = i ? (i < 3 ? 1 : 1 - ramp(t, 18.1, 18.6)) : ramp(t, a, a + .3); S.sub = name; S.aSub = ramp(t, b - .1, b + .35) * (1 - ramp(t, end - .35, end)); const r = routes[k]; S.pearl = [...r.at(e * r.len), null]; }
  });
  S.spots.push([0, 0, 200, 0]); S.louvre = Math.max(S.spots[1][3], 0);
  const sea = [372, 497];
  if (t < 6.2) { S.num = '10'; S.ring = 1 / 3; S.sub = 'How far does that take you?'; S.aNum = io(1, 5.9); S.aSub = io(1.8, 5.9); S.pearl = [...sea, 7]; }
  if (t >= 18.6) { const k = ramp(t, 21.8, 26); S.pearl = [-1960 + (98 + 1960) * k, 3165 + (150 - 3165) * k, 5.5]; }
  if (t > 24.9 && t < 26.2) { S.q = 'The sea?'; S.aQ = io(24.9, 26.2, .4); }
  if (t >= 26 && t < 28.6) { S.num = '0'; S.ring = 0; S.aNum = io(26.2, 28.4, .4); }
  return { ...S, close: 'The sea is where you live.', aClose: io(30.9, 33.2, .6), hero: ramp(t, 28.5, 29.9), logo: io(29.9, 33.2, .6), sunDisc: ramp(t, 29, 30.6) };
}
