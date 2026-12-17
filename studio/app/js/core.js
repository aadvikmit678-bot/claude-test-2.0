// Shared helpers, the data store, and small UI pieces (toasts, dialogs, icons).

/* ---------- DOM ---------- */
export function h(tag, attrs, ...kids) {
  const el = document.createElement(tag);
  if (attrs) {
    for (const [k, v] of Object.entries(attrs)) {
      if (v == null || v === false) continue;
      if (k === 'class') el.className = v;
      else if (k === 'text') el.textContent = v;
      else if (k === 'html') el.innerHTML = v; // only ever used with the fixed icon strings below
      else if (k === 'style' && typeof v === 'object') Object.assign(el.style, v);
      else if (k === 'dataset') Object.assign(el.dataset, v);
      else if (k.startsWith('on') && typeof v === 'function') el.addEventListener(k.slice(2).toLowerCase(), v);
      else if (k in el && k !== 'list' && typeof v !== 'string') el[k] = v;
      else el.setAttribute(k, v === true ? '' : String(v));
    }
  }
  add(el, kids);
  return el;
}
function add(el, kids) {
  for (const k of kids) {
    if (k == null || k === false) continue;
    if (Array.isArray(k)) add(el, k);
    else el.append(k instanceof Node ? k : document.createTextNode(String(k)));
  }
}
export const $ = (sel, root = document) => root.querySelector(sel);

// Replace a region's children while keeping the caret in a field the person is typing in.
export function swap(container, nodes) {
  const ae = document.activeElement;
  let keep = null;
  if (ae && container.contains(ae) && ae.dataset && ae.dataset.k) {
    keep = { k: ae.dataset.k, v: ae.value, s: ae.selectionStart, e: ae.selectionEnd };
  }
  const top = container.scrollTop;
  container.replaceChildren(...[].concat(nodes).flat().filter((n) => n != null && n !== false));
  container.scrollTop = top;
  if (keep) {
    const el = [...container.querySelectorAll('[data-k]')].find((x) => x.dataset.k === keep.k);
    if (el) {
      if (typeof keep.v === 'string' && el.value !== keep.v) el.value = keep.v;
      el.focus();
      try { if (keep.s != null) el.setSelectionRange(keep.s, keep.e); } catch (_) {}
    }
  }
}


const svg = (d, extra = '') =>
  `<svg viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="1.9" stroke-linecap="round" stroke-linejoin="round" aria-hidden="true">${d}${extra}</svg>`;
export const ICON = {
  play: svg('<path d="M7 5l12 7-12 7z" fill="currentColor"/>'),
  pause: svg('<path d="M8 5v14M16 5v14"/>'),
  plus: svg('<path d="M12 5v14M5 12h14"/>'),
  trash: svg('<path d="M4 7h16M9 7V4h6v3M6 7l1 13h10l1-13"/>'),
  copy: svg('<rect x="8" y="8" width="12" height="12" rx="2"/><path d="M16 8V5a1 1 0 0 0-1-1H5a1 1 0 0 0-1 1v10a1 1 0 0 0 1 1h3"/>'),
  check: svg('<path d="M5 12.5l4.5 4.5L19 7.5"/>'),
  x: svg('<path d="M6 6l12 12M18 6L6 18"/>'),
  link: svg('<path d="M10 14a4 4 0 0 0 5.7 0l3-3a4 4 0 0 0-5.7-5.7l-1 1M14 10a4 4 0 0 0-5.7 0l-3 3a4 4 0 0 0 5.7 5.7l1-1"/>'),
  upload: svg('<path d="M12 16V4M7 9l5-5 5 5M5 20h14"/>'),
  cut: svg('<circle cx="6" cy="7" r="2.5"/><circle cx="6" cy="17" r="2.5"/><path d="M8 8.5L20 18M8 15.5L20 6"/>'),
  edit: svg('<path d="M4 20h4L19 9l-4-4L4 16zM13.5 6.5l4 4"/>'),
  up: svg('<path d="M6 14l6-6 6 6"/>'),
  down: svg('<path d="M6 10l6 6 6-6"/>'),
  star: svg('<path d="M12 4l2.4 5 5.6.8-4 3.9.9 5.5-4.9-2.6-4.9 2.6.9-5.5-4-3.9 5.6-.8z"/>'),
  back: svg('<path d="M11 6l-6 6 6 6M5 12h14"/>'),
  loop: svg('<path d="M17 3l3 3-3 3M4 11V9a3 3 0 0 1 3-3h13M7 21l-3-3 3-3M20 13v2a3 3 0 0 1-3 3H4"/>'),
  stepb: svg('<path d="M15 6l-6 6 6 6"/>'),
  stepf: svg('<path d="M9 6l6 6-6 6"/>'),
  send: svg('<path d="M4 12l16-7-6 16-3-6z"/>'),
};
export const icon = (name) => h('span', { class: 'ico', style: { display: 'inline-grid' }, html: ICON[name] || '' });

/* ---------- small utilities ---------- */
export const uid = (p) => `${p}_${Date.now().toString(36)}${Math.random().toString(36).slice(2, 7)}`;
export const clamp = (v, a, b) => Math.min(b, Math.max(a, v));
export const debounce = (fn, ms) => { let t; return (...a) => { clearTimeout(t); t = setTimeout(() => fn(...a), ms); }; };
export const nowIso = () => new Date().toISOString();

export function fmtTime(s, places = 1) {
  if (s == null || Number.isNaN(+s)) return '–:––';
  s = Math.max(0, +s);
  const m = Math.floor(s / 60);
  const rest = s - m * 60;
  const sec = places ? rest.toFixed(places) : String(Math.floor(rest));
  return `${m}:${rest < 10 ? '0' : ''}${sec}`;
}
// Accepts "12.5", "0:12.5", "1:02", "1:02.25". Returns seconds or null.
export function parseTime(str) {
  if (str == null) return null;
  const t = String(str).trim();
  if (!t) return null;
  const parts = t.split(':').map((p) => p.trim());
  if (parts.some((p) => p === '' || Number.isNaN(Number(p)))) return null;
  let s = 0;
  for (const p of parts) s = s * 60 + Number(p);
  return s >= 0 ? s : null;
}
export const safeUrl = (u) => (typeof u === 'string' && /^https:\/\//i.test(u.trim()) ? u.trim() : null);
export function reelIdFromUrl(u) {
  const m = /instagram\.com\/(?:reels?|p|tv)\/([A-Za-z0-9_-]+)/i.exec(u || '');
  if (m) return m[1];
  const y = /(?:youtu\.be\/|[?&]v=|shorts\/)([A-Za-z0-9_-]{6,})/i.exec(u || '');
  return y ? y[1] : null;
}
export function sourceOfUrl(u) {
  if (/instagram\.com/i.test(u)) return 'Instagram';
  if (/youtu\.?be/i.test(u)) return 'YouTube';
  if (/tiktok\.com/i.test(u)) return 'TikTok';
  if (/drive\.google\.com/i.test(u)) return 'Drive';
  if (/(^|\.)x\.com|twitter\.com/i.test(u)) return 'X';
  return 'Link';
}

/* ---------- vocabulary ---------- */
export const ASPECTS = [
  ['typography', 'Typography'], ['motion', 'Motion'], ['transition', 'Transition'], ['layout', 'Layout'],
  ['texture', 'Texture'], ['color', 'Colour'], ['pacing', 'Pacing'], ['sound', 'Sound'],
];
export const CATEGORIES = [
  ['typography', 'Typography'], ['transition', 'Transition'], ['motion-graphic', 'Motion graphic'], ['layout', 'Layout'],
  ['texture', 'Texture'], ['color-grade', 'Colour grade'], ['pacing', 'Pacing'], ['sound', 'Sound'], ['full-style', 'Whole-video style'],
];
export const catLabel = (c) => (CATEGORIES.find((x) => x[0] === c) || [c, c || 'Other'])[1];
export const STYLE_SLOTS = [
  ['typography', 'Typography'], ['motion', 'Motion and transitions'], ['texture', 'Texture and overlays'],
  ['color', 'Colour'], ['sound', 'Sound'], ['pacing', 'Pacing'],
];
export const RECIPE_KEYS = [
  ['typography', 'Typography'], ['motion', 'Motion'], ['layout', 'Layout'], ['texture', 'Texture'],
  ['color', 'Colour'], ['sound', 'Sound'], ['pacing', 'Pacing'],
];

/* ---------- store ---------- */
export const COLS = ['projects', 'lines', 'refs', 'clips', 'presets', 'rules', 'cuts', 'notes', 'meta'];
export const S = {
  db: null, assets: null, mode: 'loading', // loading | live | local
  loaded: new Set(), listeners: new Set(),
  ui: { view: 'board', projectId: null, lineId: null, refId: null, presetId: null, cutId: null },
};
for (const c of COLS) S[c] = new Map();

export const on = (fn) => { S.listeners.add(fn); return () => S.listeners.delete(fn); };
let raf = 0;
const changed = new Set();
export function emit(col) {
  changed.add(col || '*');
  if (raf) return;
  raf = requestAnimationFrame(() => {
    raf = 0;
    const set = new Set(changed); changed.clear();
    for (const fn of [...S.listeners]) { try { fn(set); } catch (e) { console.error(e); } }
  });
}

const queues = new Map();
function enqueue(path, job) {
  const next = (queues.get(path) || Promise.resolve()).then(job, job);
  queues.set(path, next.catch(() => {}));
  return next;
}
function writeFailed(e) {
  console.error(e);
  const code = e && e.code;
  toast(code === 'quota_exceeded' ? 'Storage is full. Delete something you no longer need, then try again.'
    : code === 'invalid_argument' ? 'That change could not be saved. You may only have view access to this page.'
    : 'Could not save that change. Check your connection and try again.', 'bad');
}

export async function initStore() {
  let db = null, assets = null;
  try { if (window.claude && window.claude.use) [db, assets] = await Promise.all([window.claude.use('db'), window.claude.use('assets')]); }
  catch (e) { console.error(e); }
  S.db = db; S.assets = assets;
  if (!db) { S.mode = 'local'; for (const c of COLS) S.loaded.add(c); emit(); return; }
  S.mode = 'live';
  const timer = setTimeout(() => { if (S.loaded.size < COLS.length) { S.slow = true; emit(); } }, 10000);
  for (const col of COLS) {
    db.collection(col).onSnapshot((snap) => {
      const m = new Map();
      for (const d of snap.docs) { const data = d.data(); if (data) m.set(d.id, { ...data, id: d.id }); }
      S[col] = m;
      if (!snap.metadata || !snap.metadata.fromCache) S.loaded.add(col);
      if (S.loaded.size === COLS.length) { clearTimeout(timer); S.slow = false; }
      emit(col);
    }, (err) => { console.error(col, err); S.loaded.add(col); S.failed = true; emit(col); });
  }
}

const PREFIX = { projects: 'proj', lines: 'line', refs: 'ref', clips: 'clip', presets: 'preset', rules: 'rule', cuts: 'cut', notes: 'note' };
export const all = (col) => [...S[col].values()];
export const get = (col, id) => (id ? S[col].get(id) : undefined);

export function create(col, data, id) {
  id = id || uid(PREFIX[col] || 'doc');
  const doc = { ...data, createdAt: data.createdAt || nowIso(), updatedAt: nowIso() };
  S[col] = new Map(S[col]).set(id, { ...doc, id });
  emit(col);
  if (S.db) enqueue(`${col}/${id}`, () => S.db.doc(`${col}/${id}`).set(doc)).catch(writeFailed);
  return id;
}
export function patch(col, id, fields) {
  const old = S[col].get(id);
  if (!old) return;
  const merged = { ...old, ...fields, updatedAt: nowIso() };
  S[col] = new Map(S[col]).set(id, merged);
  emit(col);
  if (S.db) {
    const { id: _omit, ...body } = merged;
    enqueue(`${col}/${id}`, () => S.db.doc(`${col}/${id}`).set(body)).catch(writeFailed);
  }
}
// Text fields: update memory at once, write after a pause.
const pending = new Map();
export function patchSoon(col, id, fields, ms = 700) {
  const key = `${col}/${id}`;
  const p = pending.get(key) || { fields: {}, t: 0 };
  Object.assign(p.fields, fields);
  clearTimeout(p.t);
  p.t = setTimeout(() => { pending.delete(key); patch(col, id, p.fields); }, ms);
  pending.set(key, p);
  const old = S[col].get(id);
  if (old) S[col].set(id, { ...old, ...fields }); // no emit: the field being typed in must not be rebuilt
}
export function flushPending() {
  for (const [key, p] of [...pending]) { clearTimeout(p.t); pending.delete(key); const [col, id] = key.split('/'); patch(col, id, p.fields); }
}
export function remove(col, id) {
  if (!S[col].has(id)) return;
  const m = new Map(S[col]); m.delete(id); S[col] = m;
  emit(col);
  if (S.db) enqueue(`${col}/${id}`, () => S.db.doc(`${col}/${id}`).delete()).catch(writeFailed);
}

/* ---------- assets ---------- */
export const MAX_UPLOAD = 32 * 1024 * 1024;
export function mediaUrl(doc, prefix = 'asset') {
  if (!doc) return null;
  const url = doc[`${prefix}Url`];
  if (typeof url === 'string' && (url.startsWith('/_blob/') || url.startsWith('blob:'))) return url;
  const id = doc[`${prefix}Id`];
  return id ? `/_blob/${id}` : null;
}
export async function uploadFile(file) {
  if (file.size > MAX_UPLOAD) {
    throw new Error(`This file is ${(file.size / 1048576).toFixed(0)} MB. Uploads here stop at 32 MB. Ask Claude in the chat to add it instead, and it will make a smaller copy.`);
  }
  if (S.assets) {
    const r = await S.assets.upload(file);
    return { assetId: r.id, assetUrl: r.url };
  }
  if (S.mode === 'local') return { assetId: null, assetUrl: URL.createObjectURL(file) };
  throw new Error('Uploading is only available to the owner and editors of this page.');
}
export function probeVideo(url) {
  return new Promise((resolve) => {
    const v = document.createElement('video');
    v.preload = 'metadata'; v.muted = true;
    const done = (ok) => resolve(ok ? { duration: v.duration, width: v.videoWidth, height: v.videoHeight } : {});
    v.onloadedmetadata = () => done(true);
    v.onerror = () => done(false);
    setTimeout(() => done(false), 15000);
    v.src = url;
  });
}

/* ---------- toasts and dialogs ---------- */
export function toast(msg, kind) {
  const el = h('div', { class: `toast ${kind || ''}`, role: kind === 'bad' ? 'alert' : 'status', text: msg });
  $('#toasts').append(el);
  setTimeout(() => el.remove(), kind === 'bad' ? 7000 : 3200);
}
export function modal({ title, body, actions = [], wide = false, onClose }) {
  const root = $('#modal-root');
  const prev = document.activeElement;
  const close = () => { back.remove(); document.removeEventListener('keydown', onKey, true); if (onClose) onClose(); if (prev && prev.focus) try { prev.focus(); } catch (_) {} };
  const onKey = (e) => { if (e.key === 'Escape') { e.stopPropagation(); close(); } };
  const foot = actions.length ? h('div', { class: 'modal-foot' }, actions.map((a) =>
    h('button', { class: `btn ${a.kind || ''}`, type: 'button', onclick: () => { if (!a.run || a.run() !== false) close(); } }, a.label))) : null;
  const box = h('div', { class: `modal ${wide ? 'wide' : ''}`, role: 'dialog', 'aria-modal': 'true', 'aria-label': title },
    h('div', { class: 'modal-head' }, h('h2', { text: title }),
      h('button', { class: 'icon-btn', type: 'button', 'aria-label': 'Close', onclick: close, html: ICON.x })),
    h('div', { class: 'modal-body' }, body), foot);
  const back = h('div', { class: 'modal-back', onmousedown: (e) => { if (e.target === back) close(); } }, box);
  root.append(back);
  document.addEventListener('keydown', onKey, true);
  const first = box.querySelector('input, textarea, select, button.btn');
  if (first) setTimeout(() => first.focus(), 0);
  return { close, el: box };
}
export function confirmBox(message, okLabel = 'Delete') {
  return new Promise((resolve) => {
    let answered = false;
    modal({
      title: 'Are you sure?',
      body: h('p', { text: message }),
      actions: [
        { label: 'Cancel', kind: 'ghost' },
        { label: okLabel, kind: 'danger', run: () => { answered = true; resolve(true); } },
      ],
      onClose: () => { if (!answered) resolve(false); },
    });
  });
}
export async function copyText(text) {
  try { await navigator.clipboard.writeText(text); toast('Copied'); return true; }
  catch (_) { toast('Copy did not work here. Select the text and copy it by hand.', 'bad'); return false; }
}

/* ---------- lookups used by several views ---------- */
export function clipLabel(clip) {
  if (!clip) return 'Missing clip';
  const ref = get('refs', clip.refId);
  const range = `${fmtTime(clip.in)}–${fmtTime(clip.out)}`;
  return clip.name ? `${clip.name} (${range})` : `${(ref && ref.title) || 'Reference'} ${range}`;
}
export function cueTarget(cue) {
  if (!cue) return null;
  if (cue.kind === 'preset') { const p = get('presets', cue.id); return p ? { kind: 'preset', doc: p, name: p.name } : null; }
  const c = get('clips', cue.id);
  return c ? { kind: 'clip', doc: c, name: clipLabel(c), ref: get('refs', c.refId) } : null;
}
export function projectLines(projectId) {
  return all('lines').filter((l) => l.projectId === projectId).sort((a, b) => (a.idx || 0) - (b.idx || 0));
}
