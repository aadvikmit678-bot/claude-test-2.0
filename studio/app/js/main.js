// Boot, the top bar, and moving between sections.
import { S, h, $, ICON, on, initStore, all, get, modal, copyText, flushPending, swap } from './core.js';
import { mountBoard, newProjectDialog } from './board.js';
import { mountReferences } from './references.js';
import { mountPresets } from './presets.js';
import { mountReview } from './review.js';
import { mountRules } from './rules.js';
import { buildBrief } from './looks.js';

const TABS = [['board', 'Board'], ['references', 'References'], ['presets', 'Presets'], ['review', 'Review'], ['rules', 'Rules']];
const MOUNT = { board: mountBoard, references: mountReferences, presets: mountPresets, review: mountReview, rules: mountRules };
let current = null;

const remember = (k, v) => { try { localStorage.setItem(`rcs.${k}`, v || ''); } catch (_) {} };
const recall = (k) => { try { return localStorage.getItem(`rcs.${k}`) || null; } catch (_) { return null; } };

function go(name) {
  if (!MOUNT[name]) name = 'board';
  flushPending();
  if (current && current.api.unmount) current.api.unmount();
  S.ui.view = name;
  const root = $('#view');
  root.replaceChildren();
  current = { name, api: MOUNT[name](root, go) || {} };
  if (location.hash.slice(1) !== name) { try { history.replaceState(null, '', `#${name}`); } catch (_) { location.hash = name; } }
  paintTop();
}

function ensureProject() {
  const list = all('projects');
  if (S.ui.projectId && get('projects', S.ui.projectId)) return;
  const saved = recall('project');
  const pick = (saved && get('projects', saved)) || list.sort((a, b) => (b.updatedAt || '').localeCompare(a.updatedAt || ''))[0];
  S.ui.projectId = pick ? pick.id : null;
}

function briefDialog() {
  if (!S.ui.projectId) { newProjectDialog(go); return; }
  flushPending();
  const text = buildBrief(S.ui.projectId);
  const ta = h('textarea', { class: 'brief', id: 'brief-text', readonly: true, 'aria-label': 'Brief for Claude' });
  ta.value = text;
  modal({
    title: 'Brief for Claude', wide: true,
    body: [h('p', { class: 'muted', text: 'Paste this in the chat. It lists every line with the look you chose, the rules that are on, and any open review notes. Claude also reads the live board, so you can simply say: build from the studio board.' }), ta],
    actions: [{ label: 'Close', kind: 'ghost' }, { label: 'Copy brief', kind: 'mint', run: () => { copyText(text); return false; } }],
  });
}

function paintTop() {
  const projects = all('projects').sort((a, b) => (a.name || '').localeCompare(b.name || ''));
  const sel = h('select', { id: 'project-select', 'aria-label': 'Video', onchange: () => {
    if (sel.value === '__new') { sel.value = S.ui.projectId || ''; newProjectDialog(go); return; }
    S.ui.projectId = sel.value; S.ui.lineId = null; S.ui.cutId = null; remember('project', sel.value); go(S.ui.view);
  } }, projects.map((p) => h('option', { value: p.id, text: p.name, selected: p.id === S.ui.projectId })), h('option', { value: '__new', text: '+ New video' }));
  swap($('#project-switch'), projects.length ? [sel] : [h('button', { class: 'btn sm', type: 'button', onclick: () => newProjectDialog(go) }, h('span', { html: ICON.plus, style: { display: 'inline-grid' } }), 'New video')]);
  const counts = { references: all('refs').length, presets: all('presets').filter((p) => p.status !== 'archived').length,
    review: all('notes').filter((n) => n.projectId === S.ui.projectId && n.status !== 'done').length, rules: all('rules').filter((r) => r.on !== false).length };
  swap($('#tabs'), TABS.map(([id, label]) => h('button', { class: 'tab', type: 'button', role: 'tab', 'aria-selected': String(S.ui.view === id), onclick: () => go(id) },
    label, counts[id] ? h('span', { class: 'count', text: String(counts[id]) }) : null)));
  const waiting = all('refs').filter((r) => r.status === 'queued').length;
  swap($('#top-actions'), [
    waiting ? h('span', { class: 'pill warn', title: 'Say "Fetch my references in the studio" in the chat', text: `${waiting} reel${waiting > 1 ? 's' : ''} waiting for Claude` }) : null,
    h('button', { class: 'btn mint', type: 'button', onclick: briefDialog }, h('span', { html: ICON.send, style: { display: 'inline-grid' } }), 'Copy brief for Claude')]);
  const banner = $('#banner');
  const msg = S.mode === 'local' ? 'This view is not connected to saved data, so changes here will not be kept. Open the page in Claude while signed in.'
    : S.failed ? 'Some data could not be loaded. What you see may be incomplete.'
    : S.slow ? 'Still loading your data. What you see may be out of date.' : '';
  banner.hidden = !msg; banner.textContent = msg;
}

function start() {
  $('#view').append(h('div', { class: 'pane' }, h('p', { class: 'muted', text: 'Loading your studio…' })));
  let booted = false;
  on((set) => {
    const ready = S.loaded.size >= 9 || S.mode === 'local' || S.slow;
    if (!ready) return;
    ensureProject();
    if (!booted) { booted = true; go(location.hash.slice(1) || recall('view') || 'board'); return; }
    paintTop();
    if (current && current.api.update) current.api.update(set);
  });
  addEventListener('hashchange', () => { const name = location.hash.slice(1); if (name && name !== S.ui.view && MOUNT[name]) go(name); });
  addEventListener('beforeunload', flushPending);
  addEventListener('visibilitychange', () => { if (document.hidden) flushPending(); });
  paintTop();
  initStore();
}
start();
