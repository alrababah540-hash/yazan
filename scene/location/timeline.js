import { ramp, ease } from './common.js';
// Local metres (x east, y north, z up). p = camera, g = aim, f = vertical fov.
export const KEYS = [
  { t: 0, p: [1250, 1150, 330], g: [-150, 40, 90], f: [40] },
  { t: 3.5, p: [640, 720, 130], g: [-90, 70, 92], f: [40] },
  { t: 6, p: [420, 640, 260], g: [-420, -40, 40], f: [44] },
  { t: 9, p: [-560, 620, 760], g: [-2380, -480, 0], f: [48] },
  { t: 12, p: [-250, 1300, 620], g: [-1560, 3000, 0], f: [48] },
  { t: 15, p: [-3300, 200, 900], g: [-5900, -2050, 0], f: [48] },
  { t: 18, p: [18900, -3500, 1250], g: [22700, -5750, 0], f: [48] },
  { t: 20.2, p: [-1100, 4700, 420], g: [-1690, 3000, 20], f: [50] },
  { t: 21.5, p: [-2160, 3300, 50], g: [-1580, 2985, 26], f: [50] },
  { t: 22.8, p: [-1050, 2150, 130], g: [-160, 200, 50], f: [50] },
  { t: 24, p: [330, 690, 46], g: [-110, 100, 56], f: [46] },
  { t: 26.6, p: [335, 235, 13], g: [-86, 92, 30], f: [47], s: [.06, .26] },
  // solved from the hero render (data/location/hero_camera.json): level lens, 3.9 m above the quay datum
  { t: 28.4, p: [140.4, 12.8, 3.93], g: [-45, 87.8, 3.93], f: [47.27], s: [.27, .6805] },
  { t: 37, p: [140.4, 12.8, 3.93], g: [-45, 87.8, 3.93], f: [47.27], s: [.27, .6805] },
].map((k) => ({ s: [0, 0], ...k }));
const D = { adgm_galleria: [-2640, -540, 330], louvre: [-1720, 3030, 330], wtc_downtown: [-5870, -2030, 420], airport_terminal_a: [22750, -5900, 520] };
// name, travel window, minutes shown (docs/location_film/drive_times.md)
export const DEST = [['adgm_galleria', 6.2, 8.7, 10, 'Al Maryah Island'], ['louvre', 9.4, 11.7, 20, 'Louvre Abu Dhabi'], ['wtc_downtown', 12.4, 14.7, 20, 'Downtown Abu Dhabi'], ['airport_terminal_a', 15.2, 17.7, 30, 'Zayed International Airport']];
export function CUES(t) {
  const night = (.06 + .30 * ramp(t, 2, 6.5) + .36 * ramp(t, 5, 10) + .28 * ramp(t, 10, 16)) * (1 - .8 * ramp(t, 28, 29.6)), gh = ramp(t, 27.8, 29), io = (a, b, c = .5) => ramp(t, a, a + c) * (1 - ramp(t, b - c, b)), route = {}, spots = [];
  const text = { num: '', sub: '', q: '', close: '', aNum: 0, aSub: 0, aQ: 0, aClose: 0 };
  DEST.forEach(([k, a, b, m, name], i) => {
    route[k] = [Math.pow(ramp(t, a, b), .9), 1 - ramp(t, 18.6, 19.8)]; spots.push([...D[k], ramp(t, b - .1, b + .5) * (1 - .6 * ramp(t, b + 1, b + 2.5))]);
    const end = i < 3 ? DEST[i + 1][1] : 18.6; if (t >= a && t < end) { const m0 = i ? DEST[i - 1][3] : 0; text.num = `${Math.round(m0 + (m - m0) * ramp(t, a, b - .1))}<small>min</small>`; text.aNum = i ? (i < 3 ? 1 : 1 - ramp(t, 18.1, 18.6)) : ramp(t, a, a + .3); text.sub = name; text.aSub = ramp(t, b - .1, b + .35) * (1 - ramp(t, end - .35, end)); }
  });
  spots.push([0, 0, 200, 0]);
  if (t < 6.2) { text.num = '10<small>min</small>'; text.sub = 'How far does that take you?'; text.aNum = io(1, 5.9); text.aSub = io(1.8, 5.9); }
  if (t > 25 && t < 26.4) { text.q = 'The sea?'; text.aQ = io(25, 26.4, .4); }
  if (t >= 26.2 && t < 28.6) { text.num = '0<small>min</small>'; text.aNum = io(26.4, 28.4, .4); }
  text.close = 'The sea is where you live.'; text.aClose = io(30.9, 33.2, .6);
  return { night, sun: [-.86 + .24 * gh, .03, .42 - 1.2 * gh], gold: 1.15, louvre: Math.max(spots[1][3], ramp(t, 19, 20.5) * (1 - ramp(t, 23, 24)) * .8), spots, route, text, hero: ramp(t, 28.5, 29.9), logo: io(29.9, 33.2, .6), shade: Math.max(text.aNum, text.aQ) * .9, fade: 1, expo: 1.25 + .35 * night };
}
