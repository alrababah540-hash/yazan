// Renders index.html frame by frame (render(t) is a pure function of time) and pipes JPEG frames into ffmpeg.
// usage: node render.js                 -> out/frames.mp4 (video only)
//        node render.js --stills 2,6,9  -> out/still_<t>.jpg
const { chromium } = require('playwright');
const { spawn } = require('child_process');
const path = require('path');
const fs = require('fs');

const FPS = 30;
const args = process.argv.slice(2);
const stillsArg = args.includes('--stills') ? args[args.indexOf('--stills') + 1] : null;
const out = path.join(__dirname, 'out');
fs.mkdirSync(out, { recursive: true });

(async () => {
  const browser = await chromium.launch();
  const page = await browser.newPage({ viewport: { width: 1080, height: 1920 }, deviceScaleFactor: 1 });
  await page.goto('file://' + path.join(__dirname, 'index.html') + '?render=1');
  await page.evaluate(async () => {
    await document.fonts.ready;
    await Promise.all([...document.images].map(i => i.decode().catch(() => {})));
  });
  const shot = async t => {
    await page.evaluate(t => window.render(t), t);
    return page.screenshot({ type: 'jpeg', quality: 95 });
  };

  if (stillsArg) {
    for (const s of stillsArg.split(',').map(Number)) fs.writeFileSync(path.join(out, `still_${s}.jpg`), await shot(s));
    await browser.close();
    return;
  }

  const duration = await page.evaluate(() => window.DURATION);
  const n = Math.round(duration * FPS);
  const ff = spawn('ffmpeg', ['-y', '-v', 'error', '-f', 'image2pipe', '-framerate', String(FPS), '-c:v', 'mjpeg', '-i', '-',
    '-c:v', 'libx264', '-preset', 'slow', '-crf', '16', '-pix_fmt', 'yuv420p', path.join(out, 'frames.mp4')], { stdio: ['pipe', 'inherit', 'inherit'] });
  for (let f = 0; f < n; f++) {
    const buf = await shot(f / FPS);
    if (!ff.stdin.write(buf)) await new Promise(r => ff.stdin.once('drain', r));
    if (f % 60 === 0) console.log(`frame ${f}/${n}`);
  }
  ff.stdin.end();
  await new Promise(r => ff.on('close', r));
  await browser.close();
  console.log('done', n, 'frames');
})();
