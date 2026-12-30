// Marsa View location film: stills / segments. node render/render_location.js --stills 3.5,9 --dir out [--scale .5]
const { chromium } = require('playwright'); const path = require('path'), fs = require('fs'), serve = require('./serve');
const A = Object.fromEntries(process.argv.slice(2).reduce((a, v, i, r) => (v.startsWith('--') ? a.concat([[v.slice(2), r[i + 1]]]) : a), []));
(async () => {
  const srv = await serve(0), t0 = Date.now(), b = await chromium.launch({ args: ['--use-angle=swiftshader', '--enable-unsafe-swiftshader', '--ignore-gpu-blocklist'] });
  const p = await b.newPage({ viewport: { width: 1080, height: 1920 } }); p.on('console', (m) => ['error', 'warning'].includes(m.type()) && console.log('[page]', m.text().slice(0, 900))); p.on('pageerror', (e) => console.log('[pageerror]', e.message));
  await p.goto(`http://127.0.0.1:${srv.address().port}/scene/${A.scene || "location"}/index.html?scale=${A.scale || 1}`); await p.waitForFunction(() => window.__ready, null, { timeout: 90000 }); console.log('ready', ((Date.now() - t0) / 1000).toFixed(1), JSON.stringify(await p.evaluate(() => window.__counts)));
  fs.mkdirSync(A.dir, { recursive: true });
  for (const s of A.stills.split(',')) { const q = Date.now(); await p.evaluate((t) => window.renderAt(t), +s); const f = path.join(A.dir, `f_${(+s).toFixed(2).padStart(5, '0')}.jpg`); await p.screenshot({ path: f, type: 'jpeg', quality: 93 }); console.log(f, ((Date.now() - q) / 1000).toFixed(1) + 's'); }
  await b.close(); srv.close();
})().catch((e) => { console.error(e); process.exit(1); });
