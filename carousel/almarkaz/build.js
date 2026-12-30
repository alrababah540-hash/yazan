// One 7560x1350 canvas cut into seven 1080x1350 slides, so shapes and photos run across every swipe.
// node build.js ar   -> slides_ar/01.jpg ... 07.jpg      node build.js en   -> slides_en/
const { chromium } = require('playwright');
const path = require('path');
const fs = require('fs');
const lang = process.argv[2] === 'en' ? 'en' : 'ar';
const T = require('./copy.json')[lang];
const S = 1080, W = S * 7, H = 1350, rtl = lang === 'ar';

// ---- the ribbon: U = its upper edge, L = its lower edge. Text sits inside it. ----
const ease = t => t * t * t * (t * (6 * t - 15) + 10);
const curve = keys => x => {
  let y = keys[0][1];
  for (let i = 1; i < keys.length; i++) {
    const [x0, y0] = keys[i - 1], [x1, y1] = keys[i];
    if (x >= x1) { y = y1; continue; }
    if (x > x0) y = y0 + (y1 - y0) * ease((x - x0) / (x1 - x0));
    break;
  }
  return y + 16 * Math.sin(x / 260);
};
const U = curve([[0, -90], [1100, -90], [1440, 850], [1860, 850], [2290, -90], [3210, -90], [3600, 850], [4020, 850], [4450, -90], [5370, -90], [5760, 850], [6180, 850], [6640, -90], [W, -90]]);
const L = curve([[0, 470], [1000, 470], [1270, 1440], [2020, 1440], [2420, 500], [3060, 500], [3430, 1440], [4180, 1440], [4580, 500], [5220, 500], [5590, 1440], [W, 1440]]);
const pts = f => { const a = []; for (let x = 0; x <= W; x += 6) a.push([x, f(x)]); return a; };
const d = a => a.map(p => p.map(v => v.toFixed(1)).join(' ')).join('L');
const u = pts(U), l = pts(L);
// ivory edge: a pen stroke that swells and thins, like the signature
const pen = (a, side, ph) => {
  const o = a.map((p, i) => {
    const q = a[Math.min(i + 1, a.length - 1)], r = a[Math.max(i - 1, 0)];
    const tx = q[0] - r[0], ty = q[1] - r[1], n = Math.hypot(tx, ty) || 1;
    const w = 13 + 9 * Math.sin(p[0] / 330 + ph);
    return [p[0] - ty / n * w * side, p[1] + tx / n * w * side];
  });
  return `M${d(a)}L${d(o.reverse())}Z`;
};
// photo, x, width, y: placed on the long canvas
const photo = ([n, x, w, y]) => `<image href="photos/${n}.jpg" x="${x}" y="${y}" width="${w}" height="${w * (n === '5473' || n === '5472' ? 1280 / 720 : 1280 / 960)}"/>`;
const below = [['5467', -10, 1310, 10], ['5473', rtl ? 2062 : 2030, 1410, -640], ['5472', 4190, 1410, 400]];
const above = [['5469', 1165, 1270, -500], ['5471', 3152, 1270, -300], ['5470', 5365, 1290, -372]];

const svg = `<svg width="${W}" height="${H}" viewBox="0 0 ${W} ${H}" style="position:absolute;left:0;top:0">
<clipPath id="a"><path d="M0 -200L${d(u)}L${W} -200Z"/></clipPath>
<clipPath id="b"><path d="M0 1600L${d(l)}L${W} 1600Z"/></clipPath>
<clipPath id="r"><path d="M${d(u)}L${d(l.slice().reverse())}Z"/></clipPath>
<rect width="${W}" height="${H}" fill="#414E44"/>
<g clip-path="url(#a)">${above.map(photo).join('')}</g>
<g clip-path="url(#b)">${below.map(photo).join('')}</g>
<image href="assets/plaster-long.jpg" width="${W}" height="${H}" clip-path="url(#r)"/>
<path d="${pen(u, 1, 0)}" fill="#EFE8DA"/><path d="${pen(l, -1, 2)}" fill="#EFE8DA"/>
</svg>`;

// ---- type. Each box: slide, left inset, right inset, top ----
const box = (i, a, b, y, html, extra = '') => `<div class="t" style="left:${S * i + a}px;width:${S - a - b}px;top:${y}px;${extra}">${html}</div>`;
const fig = (i, y, f, side) => `<div class="fig" style="top:${y}px;${side === 'r' ? `right:${W - S * (i + 1) + 100}px` : `left:${S * i + 130}px`}"><b dir="ltr">${f[0]}</b><span>${f[1]}</span></div>`;
const copy = s => `<h2>${s.h}</h2><p>${s.p}</p>`;
const st = T.slides, side = rtl ? 'r' : 'l';
const html = `<!doctype html><html lang="${lang}" dir="${rtl ? 'rtl' : 'ltr'}"><meta charset="utf-8"><style>
@font-face{font-family:DM;src:url(assets/dm-sans-latin.woff2);font-weight:100 1000}
@font-face{font-family:Alex;src:url(assets/alexandria-arabic.woff2);font-weight:100 900}
*{box-sizing:border-box;margin:0}
body{width:${W}px;height:${H}px;position:relative;overflow:hidden;font-family:DM,Alex,sans-serif;color:#EFE8DA;background:#414E44}
.t{position:absolute}
h1,h2{font-weight:400;letter-spacing:${rtl ? 0 : '-.03em'}}
h1{font-size:${rtl ? 106 : 116}px;line-height:${rtl ? 1.2 : 1.04}}
h2{font-size:${rtl ? 60 : 64}px;line-height:${rtl ? 1.35 : 1.15}}
p{font-size:35px;line-height:${rtl ? 1.6 : 1.42};font-weight:${rtl ? 300 : 400};margin-top:${rtl ? 10 : 16}px;text-wrap:pretty}
.fig{position:absolute;height:184px;padding:0 40px;background:#8A654A;display:flex;align-items:center;gap:22px}
.fig b{font-size:128px;font-weight:300;line-height:1;letter-spacing:-.045em}
.fig span{font-size:42px;line-height:${rtl ? 1.3 : 1.18};white-space:nowrap}
.tag{display:inline-block;background:#8A654A;padding:${rtl ? '14px 32px 18px' : '18px 32px 20px'};font-size:38px;line-height:1.35;white-space:nowrap}
.r div{display:grid;grid-template-columns:${rtl ? 220 : 300}px 1fr;align-items:baseline;border-top:1.5px solid #838874;padding:15px 0 19px}
.r b{font-size:66px;font-weight:300;line-height:1.1;letter-spacing:-.035em}
.r span{font-size:35px;font-weight:${rtl ? 300 : 400};line-height:1.4}
</style><body>${svg}
${box(0, 110, 110, rtl ? 26 : 72, `<h1>${T.cover.h}</h1>`)}
${box(0, 110, 110, rtl ? 350 : 336, `<span class="tag">${T.cover.tag}</span>`)}
${fig(1, 762, st[0].fig, 'r')}${box(1, rtl ? 130 : 156, 100, 1000, copy(st[0]))}
${box(2, 130, 100, 88, copy(st[1]))}${fig(2, 402, st[1].fig, side)}
${fig(3, 762, st[2].fig, side)}${box(3, 130, 100, 1000, copy(st[2]))}
${box(4, 130, 100, 88, copy(st[3]))}${fig(4, 402, st[3].fig, side)}
${fig(5, 762, st[4].fig, side)}${box(5, 130, 100, 1000, copy(st[4]))}
${box(6, 100, 100, 92, `<h2 style="font-size:72px">${T.recap.h}</h2>`)}
${box(6, 100, 100, 236, T.recap.rows.map(r => `<div><b>${r[0]}</b><span>${r[1]}</span></div>`).join('')).replace('class="t"', 'class="t r"')}
${box(6, 100, 100, 852, `<span class="tag" style="font-size:42px;padding:${rtl ? '24px 40px 30px' : '30px 40px 32px'}">${T.recap.ask}</span>`)}
<img src="assets/signature.svg" alt="yazan assets" style="position:absolute;width:300px;bottom:100px;left:${S * 6 + (rtl ? 100 : 680)}px">
${box(6, rtl ? 440 : 100, rtl ? 100 : 440, 1160, `<p style="font-size:27px;margin:0">${T.recap.source}</p>`)}
</body></html>`;

(async () => {
  const tmp = path.join(__dirname, `.canvas_${lang}.html`), out = path.join(__dirname, `slides_${lang}`);
  fs.writeFileSync(tmp, html); fs.mkdirSync(out, { recursive: true });
  const b = await chromium.launch();
  const p = await b.newPage({ viewport: { width: W, height: H } });
  await p.goto('file://' + tmp);
  await p.evaluate(() => document.fonts.ready);
  for (let i = 0; i < 7; i++)
    await p.screenshot({ path: path.join(out, `0${i + 1}.jpg`), type: 'jpeg', quality: 95, clip: { x: S * i, y: 0, width: S, height: H } });
  await p.screenshot({ path: path.join(out, 'panorama.jpg'), type: 'jpeg', quality: 88 });
  await b.close(); fs.unlinkSync(tmp);
})();
