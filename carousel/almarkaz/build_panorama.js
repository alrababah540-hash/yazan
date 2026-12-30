// Design 3, "panorama", English. Run build_panorama.py first, then: node build_panorama.js -> panorama_en/
const { chromium } = require('playwright');
const path = require('path');
const fs = require('fs');
const sq = process.argv[2] === 'square';       // node build_panorama.js square -> panorama_en_square/
const S = 1080, W = S * 7, H = sq ? 1080 : 1350, m = 100;
const v = (tall, square) => (sq ? square : tall);
const slides = [
  ['1.3', 'million square metres<br>in the heart of Abu Dhabi'],
  ['6', 'kilometres of waterfront<br>and a 70-berth marina'],
  ['120,000', 'square metres of offices<br>at L’IMAD Towers'],
  ['40,000+', 'employees planned, and space<br>for more than 2,000 companies'],
  ['14,000+', 'homes, plus seven<br>hotels and resorts'],
];
const rows = [['1.3 million', 'sqm in the heart of Abu Dhabi'], ['6 km', 'of waterfront, with a marina'], ['120,000', 'sqm of offices'], ['40,000+', 'employees, as planned'], ['14,000+', 'homes']];
const box = (i, y, h, c = '') => `<div class="t ${c}" style="left:${S * i + m}px;top:${y}px;width:${S - 2 * m}px">${h}</div>`;
const html = `<!doctype html><html lang="en"><meta charset="utf-8"><style>
@font-face{font-family:DM;src:url(assets/dm-sans-latin.woff2);font-weight:100 1000}
*{box-sizing:border-box;margin:0}
body{width:${W}px;height:${H}px;position:relative;overflow:hidden;font-family:DM,sans-serif;color:#D2C2A7;background:#0D130F url(assets/panorama_bg${v('', '_square')}.jpg) 0 0/${W}px ${H}px}
.t{position:absolute}
.line{position:absolute;left:${m}px;top:${v(58, 44)}px;height:2px;width:${S * 6}px;background:#838874}
.stop{position:absolute;top:${v(47, 35)}px;width:64px;height:${v(24, 20)}px;background:#8A654A}
h1{font-weight:400;font-size:${v(122, 98)}px;line-height:1.02;letter-spacing:-.045em}
.n{display:block;font-weight:300;line-height:.8;letter-spacing:-.06em;margin-left:-8px;height:${v(190, 146)}px;display:flex;align-items:flex-end}
.u{font-size:${v(40, 34)}px;line-height:${v(1.25, 1.18)};font-weight:400}
.end{position:absolute;left:${S * 6 - 34}px;top:0;width:${S + 34}px;height:${H}px;background:url(assets/plaster-long.jpg) right 0/${W}px 1350px}
.w{color:#EFE8DA}
.r div{display:grid;grid-template-columns:320px 1fr;align-items:baseline;border-top:1.5px solid #838874;padding:${v('17px 0 21px', '10px 0 13px')}}
.r b{font-size:${v(68, 58)}px;font-weight:300;line-height:1.1;letter-spacing:-.035em}
.r span{font-size:35px;line-height:1.4}
.ask{display:inline-block;background:#8A654A;font-size:42px;line-height:1.3;padding:${v('28px 38px 31px', '20px 34px 23px')}}
</style><body>
<div class="line"></div><div class="end"></div>
${[0, 1, 2, 3, 4, 5].map(i => `<div class="stop" style="left:${S * i + m}px"></div>`).join('')}
${box(0, v(116, 82), '<h1>A new centre<br>for Abu Dhabi</h1>')}
<img src="assets/signature-beige.svg" alt="yazan assets" style="position:absolute;width:${v(190, 164)}px;top:${v(384, 96)}px;left:${v(790, 816)}px">
${slides.map((s, i) => box(i + 1, v(112, 78), `<b class="n" style="font-size:${s[0].length > 4 ? v(200, 168) : v(250, 168)}px">${s[0]}</b>`) + box(i + 1, v(328, 242), `<div class="u">${s[1]}</div>`)).join('')}
${box(6, v(100, 70), '<h1 style="font-size:' + v(84, 70) + 'px">AlMarkaz in short</h1>', 'w')}
${box(6, v(250, 172), rows.map(r => `<div><b>${r[0]}</b><span>${r[1]}</span></div>`).join(''), 'r w')}
${box(6, v(880, 668), '<span class="ask">Comment MARKAZ for the details</span>', 'w')}
<img src="assets/signature.svg" alt="yazan assets" style="position:absolute;width:${v(290, 246)}px;bottom:${v(100, 76)}px;left:${W - m - v(290, 246)}px">
<div class="t w" style="left:${S * 6 + m}px;bottom:${v(100, 76)}px;width:480px;font-size:${v(27, 26)}px;line-height:${v(1.5, 1.42)}">AlMarkaz ADGM by Modon.<br>Source: Abu Dhabi Media Office,<br>7 December 2026. Photos of the scale<br>model, blended into one view.</div>
</body></html>`;
(async () => {
  const tmp = path.join(__dirname, '.panorama.html'), out = path.join(__dirname, 'panorama_en' + v('', '_square'));
  fs.writeFileSync(tmp, html); fs.mkdirSync(out, { recursive: true });
  const b = await chromium.launch();
  const p = await b.newPage({ viewport: { width: W, height: H } });
  await p.goto('file://' + tmp);
  await p.evaluate(() => document.fonts.ready);
  for (let i = 0; i < 7; i++)
    await p.screenshot({ path: path.join(out, `0${i + 1}.jpg`), type: 'jpeg', quality: 95, clip: { x: S * i, y: 0, width: S, height: H } });
  await p.screenshot({ path: path.join(out, 'preview_all.jpg'), type: 'jpeg', quality: 88 });
  await b.close(); fs.unlinkSync(tmp);
})();
