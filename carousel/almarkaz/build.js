// node build.js  ->  slides/01.jpg ... 07.jpg (1080x1350)
const { chromium } = require('playwright');
const path = require('path');
(async () => {
  const b = await chromium.launch();
  const p = await b.newPage({ viewport: { width: 1080, height: 1350 } });
  await p.goto('file://' + path.join(__dirname, 'carousel.html'));
  await p.evaluate(() => document.fonts.ready);
  let i = 0;
  for (const s of await p.$$('section.s'))
    await s.screenshot({ path: path.join(__dirname, 'slides', `0${++i}.jpg`), type: 'jpeg', quality: 95 });
  await b.close();
})();
