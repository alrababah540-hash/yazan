// Usage: node render.js --stills 0.6,3,5.5 --out dir     |  node render.js --from 0 --to 1050 --out frames
const { chromium } = require('playwright');
const path = require('path'), fs = require('fs');
const arg = (k, d) => { const i = process.argv.indexOf('--' + k); return i > 0 ? process.argv[i + 1] : d; };
(async () => {
  const out = path.resolve(arg('out', path.join(__dirname, '../build/frames')));
  fs.mkdirSync(out, { recursive: true });
  const browser = await chromium.launch({ args: ['--allow-file-access-from-files', '--disable-web-security'] });
  const page = await browser.newPage({ viewport: { width: 1080, height: 1920 }, deviceScaleFactor: 1 });
  page.on('console', m => { if (m.type() === 'error') console.error('PAGE', m.text()); });
  page.on('pageerror', e => console.error('PAGEERR', e.message));
  await page.goto('file://' + path.join(__dirname, 'comp.html'));
  await page.waitForFunction(() => window.READY === true);
  const shot = async (t, f, name) => {
    await page.evaluate(([t, f]) => window.renderAt(t, f), [t, f]);
    await page.screenshot({ path: path.join(out, name), type: 'jpeg', quality: 94 });
  };
  const stills = arg('stills');
  if (stills) {
    for (const s of stills.split(',')) await shot(+s, Math.round(+s * 30), `t${(+s).toFixed(2)}.jpg`);
  } else {
    const a = +arg('from', 0), b = +arg('to', 1050);
    for (let f = a; f < b; f++) {
      const name = `${String(f).padStart(5, '0')}.jpg`;
      if (fs.existsSync(path.join(out, name))) continue;
      await shot(f / 30, f, name);
      if (f % 60 === 0) console.log('frame', f);
    }
  }
  await browser.close();
})();
