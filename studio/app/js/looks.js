// Things shared by the sections: thumbnails for reference parts and presets, the picker dialog,
// and the brief that is handed to Claude.
import { S, h, ICON, all, get, modal, fmtTime, mediaUrl, catLabel, clipLabel, cueTarget, projectLines, ASPECTS, STYLE_SLOTS, safeUrl } from './core.js';
import { rangeThumb, rangeBadge } from './player.js';

export function clipThumb(clip, size = 'md') {
  const ref = clip && get('refs', clip.refId);
  return rangeThumb({ url: mediaUrl(ref), inPoint: clip ? clip.in : 0, outPoint: clip ? clip.out : null, size, badge: clip ? rangeBadge(clip.in, clip.out) : null });
}
// A preset shows its own demo clip if it has one, otherwise the part of the reference it came from.
export function presetMedia(p) {
  if (!p) return {};
  const own = mediaUrl(p, 'demo');
  if (own) return { url: own, in: 0, out: null, poster: mediaUrl(p, 'poster') };
  const r = p.ref || {};
  const clip = r.clipId && get('clips', r.clipId);
  const ref = get('refs', (clip && clip.refId) || r.refId);
  const url = mediaUrl(ref);
  if (url) return { url, in: clip ? clip.in : (r.in || 0), out: clip ? clip.out : (r.out ?? null), poster: mediaUrl(p, 'poster') };
  return { url: null, poster: mediaUrl(p, 'poster') || mediaUrl(p, 'sheet') };
}
export function presetThumb(p, size = 'md') {
  const m = presetMedia(p);
  return rangeThumb({ url: m.url, inPoint: m.in, outPoint: m.out, poster: m.poster, size });
}
export const statusPill = (status) => {
  const map = { final: ['ok', 'Final'], draft: ['warn', 'Draft'], archived: ['', 'Archived'] };
  const [cls, label] = map[status] || map.draft;
  return h('span', { class: `pill ${cls}`, text: label });
};

// Pick a reference part or a preset. onPick({kind:'clip'|'preset', id}).
export function pickLook({ title = 'Choose a look', kinds = ['clip', 'preset'], onPick, onTrimNew }) {
  let tab = kinds[0], q = '';
  const grid = h('div', { class: 'pick-grid' });
  const search = h('input', { type: 'search', placeholder: 'Search by name', id: 'pick-search', 'aria-label': 'Search', oninput: () => { q = search.value.toLowerCase(); paint(); } });
  const seg = kinds.length > 1 ? h('div', { class: 'seg', role: 'group', 'aria-label': 'What to choose from' }, kinds.map((k) =>
    h('button', { type: 'button', 'aria-pressed': String(k === tab), onclick: (e) => { tab = k; for (const b of seg.children) b.setAttribute('aria-pressed', String(b === e.currentTarget)); paint(); } },
      k === 'clip' ? 'Reference parts' : 'Presets'))) : null;
  const m = modal({
    title, wide: true,
    body: [h('div', { class: 'toolbar' }, seg, search, h('span', { class: 'grow' }),
      onTrimNew ? h('button', { class: 'btn', type: 'button', onclick: () => { m.close(); onTrimNew(); } }, h('span', { html: ICON.cut, style: { display: 'inline-grid' } }), 'Trim a new part from a reel') : null), grid],
  });
  function paint() {
    const items = tab === 'clip'
      ? all('clips').filter((c) => get('refs', c.refId)).sort((a, b) => (b.createdAt || '').localeCompare(a.createdAt || ''))
          .filter((c) => !q || clipLabel(c).toLowerCase().includes(q))
          .map((c) => h('button', { class: 'pick', type: 'button', onclick: () => { m.close(); onPick({ kind: 'clip', id: c.id }); } },
            clipThumb(c, ''), h('div', { class: 'body' }, h('div', { class: 'name', text: c.name || 'Untitled part' }),
              h('div', { class: 'muted', style: { fontSize: '12px' }, text: (get('refs', c.refId) || {}).title || 'Reference' }))))
      : all('presets').filter((p) => p.status !== 'archived').sort((a, b) => (a.status === 'final' ? 0 : 1) - (b.status === 'final' ? 0 : 1) || (a.name || '').localeCompare(b.name || ''))
          .filter((p) => !q || `${p.name} ${p.summary || ''} ${p.project || ''}`.toLowerCase().includes(q))
          .map((p) => h('button', { class: 'pick', type: 'button', onclick: () => { m.close(); onPick({ kind: 'preset', id: p.id }); } },
            presetThumb(p, ''), h('div', { class: 'body' }, h('div', { class: 'row' }, h('span', { class: 'name grow', text: p.name }), statusPill(p.status)),
              h('div', { class: 'muted', style: { fontSize: '12px' }, text: catLabel(p.category) }))));
    grid.replaceChildren(...(items.length ? items : [h('div', { class: 'empty', style: { gridColumn: '1 / -1' } },
      h('h3', { text: tab === 'clip' ? 'No reference parts yet' : 'No presets yet' }),
      h('p', { text: tab === 'clip' ? 'Open References, add a reel, and save the part you like. It will show up here.' : 'Presets are saved from finished work. Save a reference part as a preset, or ask Claude to save one after an edit is approved.' }))]));
  }
  paint();
  return m;
}

/* ---------- the brief ---------- */
const tc = (s) => fmtTime(s, 2);
function describeCue(cue) {
  const t = cueTarget(cue);
  if (!t) return '   -> (a look that has since been deleted)';
  const take = (cue.take && cue.take.length) ? cue.take.map((k) => (ASPECTS.find((a) => a[0] === k) || [k, k])[1].toLowerCase()).join(', ') : 'everything';
  const match = cue.match === 'feel' ? 'FEEL (same idea, adapted)' : 'EXACT (match it frame by frame)';
  const lines = [];
  if (t.kind === 'clip') {
    const ref = t.ref || {};
    lines.push(`   -> REFERENCE PART "${t.doc.name || 'untitled'}" [clip ${t.doc.id}]`);
    lines.push(`      reel: ${safeUrl(ref.url) || ref.title || 'uploaded video'}   from ${tc(t.doc.in)} to ${tc(t.doc.out)} (${(t.doc.out - t.doc.in).toFixed(2)} s)   [ref ${ref.id || t.doc.refId}]`);
    if (t.doc.note) lines.push(`      about this part: ${t.doc.note}`);
  } else {
    lines.push(`   -> PRESET "${t.doc.name}" [preset ${t.doc.id}] (${catLabel(t.doc.category)}, ${t.doc.status || 'draft'})`);
  }
  lines.push(`      take: ${take}   match: ${match}`);
  if (cue.note) lines.push(`      note: ${cue.note}`);
  return lines.join('\n');
}
export function buildBrief(projectId) {
  const p = get('projects', projectId);
  if (!p) return 'No project is selected.';
  const meta = get('meta', 'app') || {};
  const out = [];
  out.push(`STUDIO BRIEF: ${p.name}`);
  out.push(`Board: Raw Canvas Studio${meta.slug ? ` (artifact ${meta.slug})` : ''}   project ${p.id}`);
  out.push(`Format: ${p.aspect || '16:9'}, ${p.fps || 24} fps   Snapshot taken ${new Date().toISOString().slice(0, 16).replace('T', ' ')} UTC`);
  out.push('Use the studio skill. Read the live board for anything not in this snapshot, and fetch any reference still marked as waiting.');
  if (p.notes) { out.push('', 'OVERALL DIRECTION', p.notes); }
  const style = p.style || {};
  const filled = STYLE_SLOTS.filter(([k]) => style[k] && (style[k].id || style[k].note));
  if (filled.length) {
    out.push('', 'LOOK FOR THE WHOLE VIDEO');
    for (const [k, label] of filled) {
      out.push(`${label}:`);
      if (style[k].id) out.push(describeCue({ ...style[k], take: [k === 'motion' ? 'motion' : k] }));
      else out.push(`   note: ${style[k].note}`);
    }
  }
  const rules = all('rules').filter((r) => r.on !== false).sort((a, b) => (a.createdAt || '').localeCompare(b.createdAt || ''));
  if (rules.length) { out.push('', 'STANDING RULES (always follow)'); rules.forEach((r, i) => out.push(`${i + 1}. ${r.text}`)); }
  const lines = projectLines(projectId);
  out.push('', `SCRIPT (${lines.length} lines)`);
  lines.forEach((l, i) => {
    const time = l.start != null || l.end != null ? ` [${l.start != null ? tc(l.start) : '?'}-${l.end != null ? tc(l.end) : '?'}]` : '';
    out.push(`L${String(i + 1).padStart(2, '0')}${time} (${l.status || 'todo'}) "${l.text || ''}"   [line ${l.id}]`);
    for (const cue of l.cues || []) out.push(describeCue(cue));
    if (l.note) out.push(`   direction: ${l.note}`);
    if (!(l.cues || []).length && !l.note) out.push('   (no look chosen: follow the whole-video look)');
  });
  const cuts = all('cuts').filter((c) => c.projectId === projectId);
  const open = all('notes').filter((n) => n.projectId === projectId && n.status !== 'done').sort((a, b) => (a.t || 0) - (b.t || 0));
  if (open.length) {
    out.push('', `OPEN REVIEW NOTES (${open.length})`);
    for (const n of open) {
      const cut = cuts.find((c) => c.id === n.cutId);
      out.push(`- ${tc(n.t)}${n.tEnd != null ? `-${tc(n.tEnd)}` : ''} on ${cut ? cut.label : 'a cut'}: ${n.text || ''}   [note ${n.id}]`);
      if (n.cue) out.push(describeCue(n.cue));
    }
  }
  const waiting = all('refs').filter((r) => r.status === 'queued');
  if (waiting.length) { out.push('', 'REFERENCES WAITING TO BE FETCHED'); for (const r of waiting) out.push(`- ${r.url}   [ref ${r.id}]`); }
  return out.join('\n');
}
