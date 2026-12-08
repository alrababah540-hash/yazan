// Navigation check of the studio viewer in headless Chromium (desktop + phone emulation). Works for any project.
//   node studio/tests/viewer_nav.cjs <viewer url> [screenshot dir]
// Prints one JSON line {ok, checks, failures, errors}; exit code 1 if any check fails or the page logs an error.
// Used by the E2E tests (served viewer and the static export/web bundle) and by hand after viewer changes.
const { chromium, devices } = require('playwright');
const [url, shots] = process.argv.slice(2);
const ARGS = ['--use-angle=swiftshader', '--enable-unsafe-swiftshader', '--ignore-gpu-blocklist'];
const checks = {}, failures = [], errors = [];
const check = (name, ok, info) => { checks[name] = { ok: !!ok, info }; if (!ok) failures.push(name); };
const dist = (a, b) => Math.hypot(a[0] - b[0], a[1] - b[1], a[2] - b[2]);
const shot = async (pg, n) => { if (shots) await pg.screenshot({ path: `${shots}/${n}.png` }); };

async function open(ctx, tag) {
  const pg = await ctx.newPage();
  pg.on('pageerror', (e) => errors.push(`${tag}: ${e}`));
  pg.on('console', (m) => { if (m.type() === 'error') errors.push(`${tag}: ${m.text()}`); });
  await pg.goto(url);
  await pg.waitForFunction(() => window.__studio && 'ready' in window.__studio, null, { timeout: 120000 });
  const ready = await pg.evaluate(() => window.__studio.ready);
  if (!ready) throw new Error(`${tag}: viewer not ready: ${await pg.evaluate(() => window.__studio.error)}`);
  await pg.waitForTimeout(600);
  return pg;
}

(async () => {
  const b = await chromium.launch({ args: ARGS });
  try {
    // ---------------- desktop
    const ctx = await b.newContext({ viewport: { width: 1440, height: 900 } });
    const v = await open(ctx, 'desktop');
    const S = (f, a) => v.evaluate(f, a);
    const ids = await S(() => __studio.buildings());
    check('buildings', ids.length > 0, ids.length);
    const id = ids[0];
    await S((i) => __studio.selectBuilding(i, true), id); await v.waitForTimeout(900);
    const info = await S(() => ({ sel: __studio.state().selected, text: document.getElementById('pane-info').innerText }));
    check('select_info', info.sel === id && info.text.includes(id) && /estimated|measured|confirmed|conceptual|placeholder/.test(info.text), info.text.slice(0, 80));
    await shot(v, 'desktop_select');
    await S(() => __studio.setView('fit')); await v.waitForTimeout(900);
    const lab = await v.$('.blabel');
    if (lab) { const t = (await lab.innerText()).trim(); await lab.click(); await v.waitForTimeout(300); check('label_click', !!(await S(() => __studio.state().selected)), t); }
    for (const d of ['masterplan', 'provenance', 'massing']) {
      await S((x) => __studio.setDisplay(x), d); await v.waitForTimeout(700);
      check('display_' + d, (await S(() => __studio.state().display)) === d);
      await shot(v, 'desktop_' + d);
    }
    for (const vw of ['top', 'persp_a', 'low_a']) { await S((x) => __studio.setView(x), vw); await v.waitForTimeout(900); }
    await shot(v, 'desktop_low');
    await S(() => __studio.setView('fit')); await v.waitForTimeout(900);
    const w = await S(() => __studio.walkTest(2, ['KeyW']));
    check('walk', w.moved > 0 && w.eye > 0, w);
    const p0 = (await S(() => __studio.state())).camera;
    await v.locator('#c').click({ position: { x: 720, y: 450 } });
    await v.keyboard.down('KeyD'); await v.waitForTimeout(700); await v.keyboard.up('KeyD');
    check('walk_keyboard', dist(p0, (await S(() => __studio.state())).camera) > 0);
    await S(() => __studio.setMode('fly'));
    const f0 = (await S(() => __studio.state())).camera;
    const f1 = (await S(() => __studio.fpStep(1, ['KeyW', 'KeyE']))).pos;
    check('fly', f1[1] > f0[1] && dist(f0, f1) > 0, { f0, f1 });
    await S(() => __studio.setMode('cine')); await v.waitForTimeout(800);
    check('tour', (await S(() => __studio.state().mode)) === 'cine');
    await S(() => __studio.setMode('orbit'));
    const cams = await S(() => __studio.cameras());
    if (cams) {
      await S(() => __studio.openCompare()); await v.waitForTimeout(1500);
      const c1 = await S(() => ({ on: __studio.state().comparing, f: __studio.state().frame, img: document.getElementById('footimg').naturalWidth }));
      check('compare_open', c1.on && c1.f && c1.img > 0, c1);
      await shot(v, 'desktop_compare');
      await v.check('#cmpSwipe'); await v.check('#cmpOutline'); await v.waitForTimeout(300);
      await v.keyboard.press('ArrowRight'); await v.waitForTimeout(800);
      const f2 = await S(() => __studio.state().frame);
      check('compare_next', cams < 2 || f2 !== c1.f, f2);
      await v.keyboard.press('Escape'); await v.waitForTimeout(300);
      check('compare_close', !(await S(() => __studio.state().comparing)));
    }
    // a draft from the editor (same message the editor posts): the building is rebuilt from the facts at once
    const dr = await S((i) => {
      const b = __studio.data().buildings.find((x) => x.id === i); if (!b) return null;
      const spec = JSON.parse(JSON.stringify(b.spec)); spec.masses[0].height.value *= 1.3;
      __studio.applyDraft(i, b.entry, spec); const st = __studio.state();
      return { live: st.live[i], drafts: st.drafts };
    }, id);
    check('draft_rebuild', dr && dr.live === 'draft' && dr.drafts.includes(id), dr);
    await ctx.close();

    // ---------------- phone
    const m = await b.newContext({ ...devices['iPhone 13'] });
    const p = await open(m, 'phone');
    await p.tap('#menuBtn'); await p.waitForTimeout(300);
    check('phone_drawer', await p.evaluate(() => document.body.classList.contains('tools-open')));
    await p.tap('[data-mode=walk]'); await p.waitForTimeout(400);
    const pw = await p.evaluate(() => ({ mode: __studio.state().mode, touch: !document.getElementById('touch').hidden, drawer: document.body.classList.contains('tools-open') }));
    check('phone_walk', pw.mode === 'walk' && pw.touch && !pw.drawer, pw);
    const jb = await p.locator('#joy').boundingBox(), j0 = (await p.evaluate(() => __studio.state())).camera;
    await p.evaluate(({ x, y }) => {
      const j = document.getElementById('joy'), ev = (t, yy) => j.dispatchEvent(new PointerEvent(t, { pointerId: 7, pointerType: 'touch', clientX: x, clientY: yy, bubbles: true }));
      ev('pointerdown', y); ev('pointermove', y - 60); window.__joyUp = () => ev('pointerup', y - 60);
    }, { x: jb.x + jb.width / 2, y: jb.y + jb.height / 2 });
    await p.waitForTimeout(1000); await shot(p, 'phone_walk');
    await p.evaluate(() => window.__joyUp());
    check('phone_joystick', dist(j0, (await p.evaluate(() => __studio.state())).camera) > 0);
    await p.evaluate(() => __studio.setMode('orbit')); await p.waitForTimeout(300);
    await p.locator('#blist li.b').first().tap(); await p.waitForTimeout(800);
    const ps = await p.evaluate(() => ({ sel: __studio.state().selected, open: !document.getElementById('side').classList.contains('collapsed') }));
    check('phone_select_sheet', ps.sel && ps.open, ps);
    await shot(p, 'phone_sheet');
    await m.close();
  } catch (e) {
    failures.push('exception'); errors.push(String(e && e.stack || e));
  } finally {
    await b.close();
  }
  const ok = !failures.length && !errors.length;
  console.log(JSON.stringify({ ok, checks, failures, errors }));
  process.exit(ok ? 0 : 1);
})();
