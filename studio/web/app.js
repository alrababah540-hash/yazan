// Real Estate 3D Studio dashboard. Plain DOM (no framework); all user text is set with textContent.
const $ = (s, el = document) => el.querySelector(s);
const el = (tag, props = {}, ...kids) => {
  const e = Object.assign(document.createElement(tag), props);
  for (const k of kids) e.append(k);
  return e;
};
async function api(path, opts = {}) {
  const r = await fetch('/api' + path, { headers: { 'Content-Type': 'application/json' }, ...opts });
  const body = await r.json().catch(() => ({}));
  if (!r.ok) throw new Error(body.error || r.statusText);
  return body;
}
const fmtBytes = (n) => n > 1e9 ? (n / 1e9).toFixed(1) + ' GB' : n > 1e6 ? (n / 1e6).toFixed(1) + ' MB' : (n / 1e3).toFixed(0) + ' KB';

let META = null, current = null, poll = null;

function outputBoxes(container, selected, onChange) {
  container.querySelectorAll('label').forEach((l) => l.remove());
  for (const [k, desc] of Object.entries(META.output_types)) {
    const cb = el('input', { type: 'checkbox', value: k, checked: selected.includes(k) });
    if (onChange) cb.addEventListener('change', onChange);
    container.append(el('label', { title: desc }, cb, k));
  }
}
const checked = (container) => [...container.querySelectorAll('input:checked')].map((i) => i.value);

async function loadProjects() {
  const list = await api('/projects');
  const ul = $('#projects');
  ul.replaceChildren();
  $('#noprojects').hidden = list.length > 0;
  for (const p of list) {
    const b = el('button', {}, p.name, el('span', { className: 'm', textContent: [p.developer, p.city, p.status].filter(Boolean).join(' · ') }));
    if (current === p.slug) b.classList.add('on');
    b.addEventListener('click', () => { location.hash = p.slug; });
    ul.append(el('li', {}, b));
  }
}

async function showProject(slug) {
  current = slug;
  clearTimeout(poll);
  if (!slug) { $('#detail').hidden = true; $('#empty').hidden = false; return; }
  let p;
  try { p = await api('/projects/' + encodeURIComponent(slug)); } catch (e) { $('#detail').hidden = true; $('#empty').hidden = false; return; }
  $('#empty').hidden = true; $('#detail').hidden = false;
  document.querySelectorAll('#projects button').forEach((b) => b.classList.toggle('on', b.firstChild.textContent === p.name));
  $('#pname').textContent = p.name;
  $('#pmeta').textContent = [p.developer, [p.city, p.country].filter(Boolean).join(', '), p.project_type, p.model_scale && 'model ' + p.model_scale, 'slug ' + p.slug].filter(Boolean).join(' · ');
  $('#pstatus').textContent = p.status.replace(/_/g, ' ');
  outputBoxes($('#poutputs'), p.outputs, async () => {
    try { await api('/projects/' + slug, { method: 'PATCH', body: JSON.stringify({ outputs: checked($('#poutputs')) }) }); } catch (e) { alert(e.message); }
  });
  renderUploads(p);
  await renderCalibration(slug);
  renderStages(p.stages);
  await renderManifest(slug);
  await renderResults(p);
  schedulePoll(p.stages);
}

async function renderCalibration(slug) {
  const c = await api(`/projects/${encodeURIComponent(slug)}/calibration`);
  const u = $('#units');
  u.textContent = c.describe;
  u.className = 'badge ' + (c.units === 'model_units' && c.calibration.status !== 'calibrated' ? 'warn' : 'ok');
  $('#calcard').hidden = c.units !== 'model_units';
  $('#editlink').href = `/web/editor.html?project=${encodeURIComponent(slug)}`;
  const f = $('#calform');
  if (c.calibration.status === 'calibrated') {
    f.model_scale.value = c.calibration.model_scale || '';
    f.physical_length_cm.value = c.calibration.reference?.physical_length_cm ?? '';
    f.reference.value = c.calibration.reference?.kind || 'table_long_side';
    f.source_note.value = c.calibration.reference?.source_note || '';
  }
  f.model_units_length.disabled = f.reference.value !== 'custom';
}
$('#calform').reference.addEventListener('change', (e) => { $('#calform').model_units_length.disabled = e.target.value !== 'custom'; });
$('#calform').addEventListener('submit', async (e) => {
  e.preventDefault();
  const f = e.target, body = { model_scale: f.model_scale.value, physical_length_cm: parseFloat(f.physical_length_cm.value),
    reference: f.reference.value, source_note: f.source_note.value };
  if (body.reference === 'custom') body.model_units_length = parseFloat(f.model_units_length.value);
  try {
    const r = await api(`/projects/${current}/calibration`, { method: 'POST', body: JSON.stringify(body) });
    $('#calmsg').textContent = `${r.describe}. Re-run build to rebuild in metres.`;
    await renderCalibration(current);
  } catch (err) { $('#calmsg').textContent = err.message; }
});
$('#calclear').addEventListener('click', async () => {
  try { await api(`/projects/${current}/calibration`, { method: 'POST', body: JSON.stringify({ clear: true }) }); await renderCalibration(current); $('#calmsg').textContent = 'Calibration cleared.'; }
  catch (err) { $('#calmsg').textContent = err.message; }
});

function renderUploads(p) {
  const box = $('#uploads');
  box.replaceChildren();
  for (const [cat, desc] of Object.entries(META.source_categories)) {
    const input = el('input', { type: 'file', multiple: true, 'aria-label': 'Upload to ' + cat });
    const log = el('div', { className: 'log' });
    input.addEventListener('change', () => upload(p.slug, cat, [...input.files], log).then(() => { input.value = ''; }));
    box.append(el('div', { className: 'up' }, el('span', { className: 'count', textContent: String(p.sources?.[cat] ?? 0) }),
      el('b', { textContent: cat.replace('_', ' ') }), el('span', { className: 'muted', textContent: desc }), input, log));
  }
}

function putFile(slug, cat, file, name, onprog) {
  return new Promise((resolve, reject) => {
    const x = new XMLHttpRequest();
    x.open('PUT', `/api/projects/${encodeURIComponent(slug)}/sources/${cat}/${encodeURIComponent(name)}`);
    x.upload.onprogress = (e) => e.lengthComputable && onprog(e.loaded / e.total);
    x.onload = () => { let b = {}; try { b = JSON.parse(x.responseText); } catch { /* */ } (x.status < 300 ? resolve : reject)(b.error ? new Error(b.error) : b.reason ? new Error(b.reason) : b); };
    x.onerror = () => reject(new Error('network error'));
    x.send(file);
  });
}
async function upload(slug, cat, files, log) {
  for (const f of files) {
    const name = f.name.replace(/[^A-Za-z0-9 ._()-]/g, '_').replace(/^\.+/, '');
    const line = el('div', { textContent: `${name}: 0%` });
    log.append(line);
    try {
      const r = await putFile(slug, cat, f, name, (q) => { line.textContent = `${name}: ${Math.round(q * 100)}%`; });
      line.textContent = r.status === 'duplicate' ? `${name}: already stored as ${r.existing}` : `${name}: stored (${fmtBytes(r.bytes)})`;
    } catch (e) { line.textContent = `${name}: ${e.message}`; line.className = 'err'; }
  }
  await showProject(slug);
  await loadProjects();
}

async function renderManifest(slug) {
  const m = await api(`/projects/${encodeURIComponent(slug)}/sources`);
  $('#nsources').textContent = m.files.length;
  const tb = $('#manifest tbody');
  tb.replaceChildren(...m.files.map((f) => el('tr', {}, el('td', { textContent: f.path }), el('td', { textContent: f.kind }),
    el('td', { textContent: fmtBytes(f.bytes) }), el('td', { textContent: f.ingested.slice(0, 16).replace('T', ' ') }))));
}

function renderStages(stages) {
  const tb = $('#stages tbody');
  tb.replaceChildren();
  for (const s of stages) {
    const state = s.available || ['done', 'running', 'failed'].includes(s.state) ? s.state : 'unavailable';
    const run = el('button', { textContent: s.state === 'done' ? 'Re-run' : 'Run', disabled: !s.available || s.state === 'running' });
    run.addEventListener('click', async () => {
      run.disabled = true;
      try { await api(`/projects/${current}/run/${s.stage}`, { method: 'POST' }); } catch (e) { alert(e.message); }
      setTimeout(() => showProject(current), 400);
    });
    const msg = !s.available && s.state !== 'running' ? s.reason : s.message;
    tb.append(el('tr', {},
      el('td', {}, el('b', { textContent: s.stage }), el('div', { className: 'msg', textContent: s.title })),
      el('td', {}, el('span', { className: 'state ' + state, textContent: state }), el('div', { className: 'msg', textContent: msg || '' })),
      el('td', {}, el('div', { className: 'bar' }, el('i', { style: `width:${Math.round((s.progress || 0) * 100)}%` }))),
      el('td', {}, run)));
  }
}

function schedulePoll(stages) {
  if (stages.some((s) => s.state === 'running')) poll = setTimeout(() => showProject(current), 2000);
}

async function renderResults(p) {
  const r = p.results || {};
  const v = (k) => r[k] && `${r[k].url}?v=${r[k].mtime}`;
  const links = $('#links');
  links.replaceChildren();
  const add = (text, href) => links.append(el('a', { textContent: text, href, target: '_blank', rel: 'noopener' }));
  if (r.glb) {
    add('Open 3D viewer', `/viewer/?project=${p.slug}`);
    add('First-person walk', `/viewer/?project=${p.slug}&mode=walk`);
    add('Provenance view', `/viewer/?project=${p.slug}&shade=provenance`);
    add('Download GLB', v('glb'));
  }
  if (r.validation) add('GLB validation', v('validation'));
  if (r.gallery) add('Reference gallery', v('gallery'));
  if (r.buildings_report) add('Buildings report', v('buildings_report'));
  if (r.provenance_report) add('Provenance report', v('provenance_report'));
  if (!links.children.length) links.append(el('span', { className: 'muted', textContent: 'No results yet: add sources and site data, then run the pipeline.' }));
  $('#fig-preview').hidden = !r.preview; if (r.preview) $('#img-preview').src = v('preview');
  $('#fig-prov').hidden = !r.preview_provenance; if (r.preview_provenance) $('#img-prov').src = v('preview_provenance');
  $('#fig-video').hidden = !r.flythrough;
  if (r.flythrough && !$('#vid').src.endsWith(v('flythrough'))) $('#vid').src = v('flythrough');
}

$('#runall').addEventListener('click', async () => {
  try { await api(`/projects/${current}/run/all`, { method: 'POST' }); } catch (e) { alert(e.message); }
  setTimeout(() => showProject(current), 400);
});

$('#newform').addEventListener('submit', async (e) => {
  e.preventDefault();
  const f = new FormData(e.target);
  const body = Object.fromEntries([...f.entries()].filter(([k]) => k !== 'out'));
  body.outputs = checked($('#newoutputs'));
  $('#newerr').hidden = true;
  try {
    const p = await api('/projects', { method: 'POST', body: JSON.stringify(body) });
    e.target.reset();
    outputBoxes($('#newoutputs'), ['interactive']);
    await loadProjects();
    location.hash = p.slug;
  } catch (err) { $('#newerr').textContent = err.message; $('#newerr').hidden = false; }
});

addEventListener('hashchange', () => showProject(decodeURIComponent(location.hash.slice(1))));

(async () => {
  META = await api('/meta');
  outputBoxes($('#newoutputs'), ['interactive']);
  await loadProjects();
  showProject(decodeURIComponent(location.hash.slice(1)));
})();
