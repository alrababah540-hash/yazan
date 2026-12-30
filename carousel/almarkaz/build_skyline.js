// Design 2, "skyline": one 7560x1350 canvas cut into seven slides.
// node build_skyline.js en -> skyline_en/      node build_skyline.js ar -> skyline_ar/
const { chromium } = require('playwright');
const path = require('path');
const fs = require('fs');
const lang = process.argv[2] === 'ar' ? 'ar' : 'en', rtl = lang === 'ar';
const T = require('./copy_skyline.json')[lang];
const S = 1080, W = S * 7, H = 1350;
// photo, clip from x, clip to x, top edge, image x, image width, source row (of 1280) shown at the top edge
const P = [
  ['5467', 0, 1178, 540, 0, 1254, 343],
  ['5469', 1178, 2206, 650, 1178, 1130, 402],
  ['5473', 2206, 3400, 610, 2202, 1200, 640],
  ['5471', 3400, 4350, 650, 3168, 1200, 256],
  ['5472', 4350, 5470, 610, 4346, 1190, 40],
  ['5470', 5470, 6560, 650, 5466, 1100, 288],
];
const img = ([n, x0, x1, top, ix, iw, row], i) => {
  const sw = n === '5472' || n === '5473' ? 720 : 960, k = iw / sw;
  return `<clipPath id="p${i}"><rect x="${x0}" y="${top}" width="${x1 - x0}" height="${H - top}"/></clipPath>
  <image clip-path="url(#p${i})" href="photos/${n}.jpg" x="${ix}" y="${top - row * k}" width="${iw}" height="${1280 * k}"/>`;
};
// stepped twin towers, one pair per seam, taller each time
const tops = [410, 330, 250, 170, 90];
const tower = (seam, top, dir) => {
  const h = 700 - top, st = [[50, 0], [72, .22], [94, .46], [116, top > 400 ? .92 : .74]];
  let d = `M${seam + dir * 7} 720V${top}`;
  st.forEach(([w, f], i) => { d += `${i ? `V${top + h * f}` : ''}H${seam + dir * w}`; });
  return d + 'V720Z';
};
const towers = tops.map((t, i) => tower(S * (i + 1), t, -1) + tower(S * (i + 1), t + 26, 1)).join('');
// the last tower grows into the whole closing slide
const wall = `M${W} 0H6466V250H6440V520H6414V800H6388V${H}H${W}Z`;

const svg = `<svg width="${W}" height="${H}" style="position:absolute;left:0;top:0">
<defs><pattern id="tx" width="${W}" height="${H}" patternUnits="userSpaceOnUse"><image href="assets/plaster-long.jpg" width="${W}" height="${H}"/></pattern>
<pattern id="fin" width="11" height="40" patternUnits="userSpaceOnUse"><rect width="1.6" height="40" fill="#838874"/></pattern></defs>
<rect width="${W}" height="${H}" fill="#EFE8DA"/>
<path d="${towers}" fill="#414E44"/><path d="${towers}" fill="url(#fin)" opacity=".55"/>
${P.map(img).join('')}
<path d="${wall}" fill="url(#tx)"/></svg>`;

const m = 140;
const box = (i, y, h, c = '') => `<div class="t ${c}" style="left:${S * i + m}px;width:${S - 2 * m}px;top:${y}px">${h}</div>`;
const num = s => `<b class="n" dir="ltr" style="font-size:${s.n.length > 4 ? 206 : 290}px">${s.n}</b>`;
const html = `<!doctype html><html lang="${lang}" dir="${rtl ? 'rtl' : 'ltr'}"><meta charset="utf-8"><style>
@font-face{font-family:DM;src:url(assets/dm-sans-latin.woff2);font-weight:100 1000}
@font-face{font-family:Alex;src:url(assets/alexandria-arabic.woff2);font-weight:100 900}
*{box-sizing:border-box;margin:0}
body{width:${W}px;height:${H}px;position:relative;overflow:hidden;font-family:DM,Alex,sans-serif;color:#414E44;background:#EFE8DA}
.t{position:absolute}
h1{font-weight:400;font-size:${rtl ? 110 : 120}px;line-height:${rtl ? 1.22 : 1.02};letter-spacing:${rtl ? 0 : '-.04em'}}
.top{height:262px;display:flex;align-items:flex-end}
.n{font-weight:300;line-height:.8;letter-spacing:-.06em;display:block;margin-${rtl ? 'right' : 'left'}:-10px}
.tag{display:inline-block;background:#8A654A;color:#EFE8DA;font-size:${rtl ? 42 : 44}px;line-height:1.3;padding:${rtl ? '10px 26px 17px' : '13px 26px 16px'};white-space:nowrap}
p{font-size:34px;line-height:${rtl ? 1.55 : 1.36};font-weight:400;margin-top:${rtl ? 16 : 22}px;text-wrap:pretty}
.w{color:#EFE8DA}
.r div{display:grid;grid-template-columns:${rtl ? 200 : 300}px 1fr;align-items:baseline;border-top:1.5px solid #838874;padding:16px 0 20px}
.r b{font-size:66px;font-weight:300;line-height:1.1;letter-spacing:-.035em}
.r span{font-size:34px;line-height:1.4}
</style><body>${svg}
${box(0, rtl ? 48 : 96, `<h1>${T.cover.h}</h1>`)}${box(0, rtl ? 408 : 392, `<span class="tag" style="font-size:38px">${T.cover.tag}</span>`)}
${T.slides.map((s, i) => box(i + 1, 70, `<div class="top">${num(s)}</div>`) + box(i + 1, 376, `<span class="tag">${s.h}</span><p>${s.p}</p>`)).join('')}
${box(6, 96, `<h1 style="font-size:78px">${T.recap.h}</h1>`, 'w')}
${box(6, 244, T.recap.rows.map(r => `<div><b>${r[0]}</b><span>${r[1]}</span></div>`).join(''), 'r w')}
${box(6, 866, `<span class="tag" style="font-size:42px;padding:${rtl ? '22px 38px 30px' : '28px 38px 31px'}">${T.recap.ask}</span>`)}
<img src="assets/signature.svg" alt="yazan assets" style="position:absolute;width:260px;bottom:104px;left:${S * 6 + (rtl ? m : S - m - 260)}px">
<div class="t w" style="left:${S * 6 + (rtl ? 460 : m)}px;width:480px;bottom:104px"><p style="font-size:27px;margin:0">${T.recap.source}</p></div>
</body></html>`;

(async () => {
  const tmp = path.join(__dirname, `.skyline_${lang}.html`), out = path.join(__dirname, `skyline_${lang}`);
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
