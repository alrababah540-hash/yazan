// Design 4, "editorial", English. One 7560x1350 spread cut into seven slides.
// node build_editorial.js -> editorial_en/ (4:5)      node build_editorial.js square -> editorial_en_square/ (1:1)
const { chromium } = require('playwright');
const path = require('path');
const fs = require('fs');
const sq = process.argv[2] === 'square';
const S = 1080, W = S * 7, H = sq ? 1080 : 1350;
const v = (tall, square) => (sq ? square : tall);
// colour blocks: x from, x to, fill
const blocks = [[0, 2000, 'g'], [2000, 3345, '#EFE8DA'], [3345, 4385, 'g'], [4385, 5500, '#8A654A'], [5500, W, 'g']];
// frames: photo, source width, frame x, y, w, h, scale, source x, source y
const frames = sq ? [
  ['5467', 960, 470, 90, 792, 990, 1.1, 50, 230],
  ['5469', 960, 1310, 480, 918, 520, 1.08, 20, 395],
  ['5473', 720, 2600, 0, 880, 780, 1.36, 10, 599],
  ['5471', 960, 3640, 330, 800, 750, 1.1, 142, 222],
  ['5472', 720, 4560, 80, 1040, 560, 1.45, 2, 690],
  ['5470', 960, 5750, 0, 850, 680, 1.225, 264, 262],
] : [
  ['5467', 960, 470, 120, 792, 1230, 1.1, 50, 162],
  ['5469', 960, 1310, 610, 918, 620, 1.08, 20, 395],
  ['5473', 720, 2600, 0, 880, 990, 1.47, 8, 606],
  ['5471', 960, 3640, 400, 800, 950, 1.15, 142, 222],
  ['5472', 720, 4560, 110, 1040, 700, 1.45, 2, 640],
  ['5470', 960, 5750, 0, 850, 870, 1.225, 264, 236],
];
const photo = ([n, sw, x, y, w, h, k, sx, sy]) => `<div class="f" style="left:${x}px;top:${y}px;width:${w}px;height:${h}px;background:url(photos/${n}.jpg) ${-sx * k}px ${-sy * k}px/${sw * k}px ${1280 * k}px"></div>`;
const t = (x, y, w, h, c = '', st = '') => `<div class="t ${c}" style="left:${x}px;top:${y}px;width:${w}px;${st}">${h}</div>`;
const num = (x, y, size, v, c = '') => t(x, y, 900, v, 'n ' + c, `font-size:${size}px`);
const rows = [['1.3 million', 'sqm in the heart of Abu Dhabi'], ['6 km', 'of waterfront, with a marina'], ['120,000', 'sqm of offices'], ['40,000+', 'employees, as planned'], ['14,000+', 'homes']];
const html = `<!doctype html><html lang="en"><meta charset="utf-8"><style>
@font-face{font-family:DM;src:url(assets/dm-sans-latin.woff2);font-weight:100 1000}
*{box-sizing:border-box;margin:0}
body{width:${W}px;height:${H}px;position:relative;overflow:hidden;font-family:DM,sans-serif;color:#EFE8DA;background:#414E44}
.b,.f,.t{position:absolute}.b{top:0;height:${H}px}
.dark{color:#414E44}
h1{font-weight:400;font-size:${v(100, 94)}px;line-height:1.02;letter-spacing:-.045em}
.n{font-weight:300;line-height:.8;letter-spacing:-.06em;white-space:nowrap}
.u{font-size:${v(46, 41)}px;line-height:1.2;letter-spacing:-.015em}
.s{font-size:${v(36, 33)}px;line-height:1.35;color:#D2C2A7}
.r div{display:grid;grid-template-columns:300px 1fr;align-items:baseline;border-top:1.5px solid #838874;padding:${v('16px 0 20px', '10px 0 13px')}}
.r b{font-size:${v(64, 58)}px;font-weight:300;line-height:1.1;letter-spacing:-.035em}.r span{font-size:34px;line-height:1.4}
.ask{display:inline-block;background:#8A654A;font-size:42px;line-height:1.3;padding:${v('28px 38px 31px', '20px 34px 23px')};white-space:nowrap}
</style><body>
${blocks.map(([a, b, c]) => `<div class="b" style="left:${a}px;width:${b - a}px;background:${c === 'g' ? `url(assets/plaster-long.jpg) ${-a}px 0/${W}px ${H}px` : c}"></div>`).join('')}
${frames.map(photo).join('')}
${t(80, v(112, 82), 380, '<h1>A new<br>centre<br>for Abu<br>Dhabi</h1>')}
${t(82, v(560, 492), 340, 'AlMarkaz<br>by Modon in<br>five numbers', 's')}
<img src="assets/signature.svg" alt="yazan assets" style="position:absolute;width:${v(270, 236)}px;bottom:${v(88, 70)}px;left:80px">
${num(1310, v(130, 92), v(330, 270), '1.3')}${t(1320, v(440, 338), 660, 'million square metres<br>in the heart of Abu Dhabi', 'u')}
${num(2290, v(925, 722), v(440, 350), '6', 'dark')}${t(2610, v(1064, 850), 560, 'kilometres of waterfront<br>and a 70-berth marina', 'u dark')}
${num(3560, v(122, 78), v(200, 184), '120,000')}${t(3568, v(318, 244), 760, 'sqm of offices at L’IMAD Towers', 'u', 'font-size:42px')}
${num(4560, v(922, 704), v(200, 184), '40,000+')}${t(4568, v(1116, 882), 780, 'employees planned, and space<br>for more than 2,000 companies', 'u')}
${num(5750, v(962, 736), v(192, 178), '14,000+')}${t(5758, v(1148, 906), 700, 'homes, plus seven hotels<br>and resorts', 'u')}
${t(6680, v(104, 72), 780, '<h1 style="font-size:' + v(78, 68) + 'px">AlMarkaz in short</h1>')}
${t(6680, v(240, 172), 780, rows.map(r => `<div><b>${r[0]}</b><span>${r[1]}</span></div>`).join(''), 'r')}
${t(6680, v(872, 668), 780, '<span class="ask">Comment MARKAZ for the details</span>')}
${t(6680, v(1112, 850), 460, 'AlMarkaz ADGM by Modon.<br>Source: Abu Dhabi Media Office,<br>7 December 2026. Photos show<br>the project’s scale model.', '', 'font-size:' + v(27, 26) + 'px;line-height:' + v(1.5, 1.42))}
<img src="assets/signature.svg" alt="yazan assets" style="position:absolute;width:${v(270, 240)}px;bottom:${v(88, 76)}px;left:${v(7190, 7220)}px">
</body></html>`;
(async () => {
  const tmp = path.join(__dirname, '.editorial.html'), out = path.join(__dirname, 'editorial_en' + (sq ? '_square' : ''));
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
