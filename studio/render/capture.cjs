// Headless capture of the studio viewer (Playwright + SwiftShader, no GPU needed).
//   node capture.cjs still <viewer-url> <out.png> [shade=material|provenance]
//   node capture.cjs views <viewer-url> <out.png> top,persp_a,...[,label:top][,prov:persp_a][,sel:<building>]
//        page screenshots (canvas + HTML labels) -> out_<view>.png
//   node capture.cjs shots <viewer-url> <outdir> <shots.json>   [{name, ids|box, top|az/el, display, labels, select, detail}] -> outdir/<name>.png
//   node capture.cjs detailglb <viewer-url> <out.glb>             architecture layer (reference detail) as its own GLB
//   node capture.cjs video <viewer-url> <out.mp4>          (frames from window.__studio.renderAt(t) piped into ffmpeg)
// Prints one JSON line with stats. The viewer must be served over http (studio/server.py).
const { chromium } = require('playwright');
const { spawn } = require('child_process');

const [, , kind, url, out, shade] = process.argv;
if (!kind || !url || !out) { console.error('usage: capture.cjs still|video <url> <out> [shade]'); process.exit(2); }

(async () => {
  const browser = await chromium.launch({ args: ['--use-angle=swiftshader', '--enable-unsafe-swiftshader', '--ignore-gpu-blocklist', '--disable-gpu-vsync'] });
  const page = await browser.newPage();
  const logs = [];
  page.on('console', (m) => { if (m.type() === 'error') logs.push(m.text()); });
  page.on('pageerror', (e) => logs.push(String(e)));
  await page.goto(url);
  await page.waitForFunction(() => window.__studio && ('ready' in window.__studio), null, { timeout: 180000 });
  const ok = await page.evaluate(() => window.__studio.ready);
  if (!ok) throw new Error('viewer could not load the model: ' + (await page.evaluate(() => window.__studio.error)) + ' ' + logs.join(' | '));
  const grab = async () => Buffer.from((await page.evaluate(() => document.getElementById('c').toDataURL('image/png'))).split(',')[1], 'base64');

  if (kind === 'still') {
    const shots = {};
    for (const s of (shade || 'material').split(',')) {
      await page.evaluate((s) => { window.__studio.setShade(s); window.__studio.renderStill(); }, s);
      const file = s === 'material' ? out : out.replace(/\.png$/, `_${s}.png`);
      require('fs').writeFileSync(file, await grab());
      shots[s] = file;
    }
    const stats = await page.evaluate(() => window.__studio.stats());
    const walk = await page.evaluate(() => window.__studio.walkTest(3));
    console.log(JSON.stringify({ shots, stats, walk_test: walk, console_errors: logs }));
  } else if (kind === 'views') {
    const { w, h } = await page.evaluate(() => ({ w: document.getElementById('c').width, h: document.getElementById('c').height }));
    await page.setViewportSize({ width: w, height: h });
    const shots = {};
    for (const spec of (shade || 'top').split(',')) {
      const [kind2, arg] = spec.includes(':') ? spec.split(':') : ['plain', spec];
      const opts = { labels: kind2 === 'label', select: null };
      let view = arg;
      if (kind2 === 'sel') { opts.select = arg; opts.frame = true; view = 'persp_a'; }
      await page.evaluate(([v, o, prov]) => {
        window.__studio.setShade(prov ? 'provenance' : 'material');
        if (o.frame) { window.__studio.renderView(v, { labels: false, select: null }); window.__studio.selectBuilding(o.select, true); window.__studio.renderView('__keep', {}); }
        else window.__studio.renderView(v, o);
      }, [view, opts, kind2 === 'prov']);
      const file = out.replace(/\.png$/, `_${kind2 === 'plain' ? '' : kind2 + '_'}${arg}.png`);
      await page.screenshot({ path: file });
      shots[spec] = file;
    }
    console.log(JSON.stringify({ shots, stats: await page.evaluate(() => window.__studio.stats()), console_errors: logs }));
  } else if (kind === 'shots') {
    const { w, h } = await page.evaluate(() => ({ w: document.getElementById('c').width, h: document.getElementById('c').height }));
    await page.setViewportSize({ width: w, height: h });
    const list = JSON.parse(require('fs').readFileSync(shade, 'utf8')), shots = {};
    require('fs').mkdirSync(out, { recursive: true });
    for (const [i, s] of list.entries()) {
      const pose = await page.evaluate((o) => window.__studio.renderShot(o), s);
      await page.waitForTimeout(80);
      await page.evaluate(() => window.__studio.render());
      const file = `${out}/${s.name}.png`;
      await page.screenshot({ path: file });
      shots[s.name] = { file, pose };
      process.stderr.write(`PROGRESS ${((i + 1) / list.length).toFixed(3)}\n`);
    }
    console.log(JSON.stringify({ shots, console_errors: logs }));
  } else if (kind === 'detailglb') {
    const r = await page.evaluate(() => window.__studio.exportDetail());
    require('fs').writeFileSync(out, Buffer.from(r.base64, 'base64'));
    console.log(JSON.stringify({ file: out, bytes: r.bytes, buildings: r.buildings, console_errors: logs }));
  } else if (kind === 'video') {
    const { duration, fps } = await page.evaluate(() => ({ duration: window.__studio.duration, fps: window.__studio.fps }));
    const n = Math.round(duration * fps);
    const ff = spawn('ffmpeg', ['-y', '-loglevel', 'error', '-f', 'image2pipe', '-framerate', String(fps), '-c:v', 'png', '-i', '-',
      '-c:v', 'libx264', '-pix_fmt', 'yuv420p', '-crf', '20', '-preset', 'medium', '-movflags', '+faststart', out], { stdio: ['pipe', 'inherit', 'inherit'] });
    const done = new Promise((res, rej) => ff.on('close', (c) => (c ? rej(new Error('ffmpeg exit ' + c)) : res())));
    const t0 = Date.now();
    for (let i = 0; i < n; i++) {
      await page.evaluate((t) => window.__studio.renderAt(t), i / fps);
      const buf = await grab();
      if (!ff.stdin.write(buf)) await new Promise((r) => ff.stdin.once('drain', r));
      if (i % 10 === 0) process.stderr.write(`PROGRESS ${(i / n).toFixed(3)}\n`);
    }
    ff.stdin.end();
    await done;
    console.log(JSON.stringify({ video: out, frames: n, fps, seconds: duration, render_s: (Date.now() - t0) / 1000, console_errors: logs }));
  }
  await browser.close();
})().catch((e) => { console.error(String(e && e.stack || e)); process.exit(1); });
