// Board: the script, line by line, with the look chosen for each line and for the whole video.
import { S, h, ICON, swap, all, get, create, patch, patchSoon, remove, modal, confirmBox, toast, fmtTime, parseTime, catLabel, cueTarget, projectLines, ASPECTS, STYLE_SLOTS } from './core.js';
import { clipThumb, presetThumb, pickLook, statusPill } from './looks.js';

const STATUS = [['todo', 'To build'], ['built', 'Built'], ['approved', 'Approved']];

export function splitScript(text, mode) {
  const clean = text.replace(/\r/g, '').trim();
  if (!clean) return [];
  if (mode === 'lines') return clean.split(/\n+/).map((s) => s.trim()).filter(Boolean);
  return clean.replace(/\n+/g, ' ').split(/(?<=[.!?…]["'”’)]*)\s+(?=[A-Z0-9"'“‘(])/).map((s) => s.trim()).filter(Boolean);
}

export function newProjectDialog(go) {
  const name = h('input', { type: 'text', id: 'np-name', placeholder: 'For example: Palmer Luckey' });
  const aspect = h('select', { id: 'np-aspect' }, ['16:9', '9:16', '1:1', '4:5'].map((a) => h('option', { value: a, text: a })));
  const fps = h('select', { id: 'np-fps' }, [24, 25, 30, 60].map((f) => h('option', { value: f, text: `${f} fps`, selected: f === 24 })));
  const script = h('textarea', { id: 'np-script', rows: 7, placeholder: 'Paste the script here (optional). It is split into lines you can attach looks to.' });
  modal({
    title: 'New video',
    body: [h('label', { class: 'field' }, h('span', { text: 'Name' }), name),
      h('div', { class: 'field-row' }, h('label', { class: 'field' }, h('span', { text: 'Shape' }), aspect), h('label', { class: 'field' }, h('span', { text: 'Frame rate' }), fps)),
      h('label', { class: 'field' }, h('span', { text: 'Script' }), script)],
    actions: [{ label: 'Cancel', kind: 'ghost' }, { label: 'Create', kind: 'primary', run: () => {
      const n = name.value.trim();
      if (!n) { toast('Give the video a name first.', 'bad'); name.focus(); return false; }
      const id = create('projects', { name: n, aspect: aspect.value, fps: Number(fps.value), notes: '', style: {} });
      splitScript(script.value, 'sentences').forEach((text, i) => create('lines', { projectId: id, idx: (i + 1) * 10, text, cues: [], note: '', status: 'todo' }));
      S.ui.projectId = id; S.ui.lineId = null;
      if (go) go('board');
    } }],
  });
}

export function mountBoard(root, go) {
  const title = h('div', { class: 'pane-title' });
  const slots = h('div', { class: 'slots' });
  const scriptBar = h('div', { class: 'row' });
  const lines = h('div', { class: 'lines' });
  const left = h('section', { class: 'pane', 'aria-label': 'Script' }, title,
    h('div', { class: 'section-label', text: 'Look for the whole video' }), slots, scriptBar, lines);
  const inspector = h('section', { class: 'pane', 'aria-label': 'Selected line' });
  root.append(h('div', { class: 'split wide-left' }, left, inspector));

  const proj = () => get('projects', S.ui.projectId);

  function addCue(lineId, pick) {
    const line = get('lines', lineId);
    if (!line) return;
    const clip = pick.kind === 'clip' ? get('clips', pick.id) : null;
    const cues = [...(line.cues || []), { kind: pick.kind, id: pick.id, take: clip && clip.take ? [...clip.take] : [], match: 'exact', note: '' }];
    patch('lines', lineId, { cues });
  }
  const setCue = (line, i, fields, soon) => {
    const cues = (line.cues || []).map((c, j) => (j === i ? { ...c, ...fields } : c));
    (soon ? patchSoon : patch)('lines', line.id, { cues });
  };

  function pasteDialog() {
    const p = proj(); if (!p) return;
    const existing = projectLines(p.id);
    const ta = h('textarea', { id: 'paste-script', rows: 10, placeholder: 'Paste the script' });
    let mode = 'sentences', where = existing.length ? 'append' : 'replace';
    const seg = (opts, get_, set_) => { const el = h('div', { class: 'seg' }, opts.map(([v, l]) => h('button', { type: 'button', 'aria-pressed': String(get_() === v), onclick: (e) => { set_(v); for (const b of el.children) b.setAttribute('aria-pressed', String(b === e.currentTarget)); } }, l))); return el; };
    modal({
      title: 'Paste script',
      body: [ta, h('div', { class: 'row wrap' }, h('span', { class: 'muted', text: 'Split at' }), seg([['sentences', 'Sentences'], ['lines', 'Line breaks']], () => mode, (v) => { mode = v; }),
        existing.length ? [h('span', { class: 'muted', text: 'and' }), seg([['append', 'Add after the current lines'], ['replace', 'Replace the current lines']], () => where, (v) => { where = v; })] : null)],
      actions: [{ label: 'Cancel', kind: 'ghost' }, { label: 'Add lines', kind: 'primary', run: () => {
        const parts = splitScript(ta.value, mode);
        if (!parts.length) { toast('Nothing to add yet.', 'bad'); return false; }
        let base = 0;
        if (where === 'replace') existing.forEach((l) => remove('lines', l.id)); else base = existing.reduce((m, l) => Math.max(m, l.idx || 0), 0);
        parts.forEach((text, i) => create('lines', { projectId: p.id, idx: base + (i + 1) * 10, text, cues: [], note: '', status: 'todo' }));
      } }],
    });
  }

  function projectDialog() {
    const p = proj(); if (!p) return;
    const name = h('input', { type: 'text', id: 'ep-name', value: p.name || '' });
    const aspect = h('select', { id: 'ep-aspect' }, ['16:9', '9:16', '1:1', '4:5'].map((a) => h('option', { value: a, text: a, selected: a === (p.aspect || '16:9') })));
    const fps = h('select', { id: 'ep-fps' }, [24, 25, 30, 60].map((f) => h('option', { value: f, text: `${f} fps`, selected: f === (p.fps || 24) })));
    const notes = h('textarea', { id: 'ep-notes', rows: 5, placeholder: 'What should this video feel like? Anything Claude should know before it starts.' }); notes.value = p.notes || '';
    const m = modal({
      title: 'Video settings',
      body: [h('label', { class: 'field' }, h('span', { text: 'Name' }), name),
        h('div', { class: 'field-row' }, h('label', { class: 'field' }, h('span', { text: 'Shape' }), aspect), h('label', { class: 'field' }, h('span', { text: 'Frame rate' }), fps)),
        h('label', { class: 'field' }, h('span', { text: 'Overall direction' }), notes),
        h('div', {}, h('button', { class: 'btn danger', type: 'button', onclick: async () => {
          if (!(await confirmBox(`Delete "${p.name}" with its script lines, cuts and review notes? Saved references and presets stay.`))) return;
          projectLines(p.id).forEach((l) => remove('lines', l.id));
          all('cuts').filter((c) => c.projectId === p.id).forEach((c) => remove('cuts', c.id));
          all('notes').filter((n) => n.projectId === p.id).forEach((n) => remove('notes', n.id));
          remove('projects', p.id); S.ui.projectId = null; S.ui.lineId = null; m.close();
        } }, 'Delete this video'))],
      actions: [{ label: 'Cancel', kind: 'ghost' }, { label: 'Save', kind: 'primary', run: () => {
        if (!name.value.trim()) { toast('The name cannot be empty.', 'bad'); return false; }
        patch('projects', p.id, { name: name.value.trim(), aspect: aspect.value, fps: Number(fps.value), notes: notes.value });
      } }],
    });
  }

  function slotDialog(key, label) {
    const p = proj(); if (!p) return;
    const cur = (p.style || {})[key] || {};
    let chosen = cur.id ? { kind: cur.kind, id: cur.id } : null;
    let match = cur.match || 'exact';
    const note = h('textarea', { id: 'slot-note', rows: 4, placeholder: `Anything to add about ${label.toLowerCase()} for the whole video` }); note.value = cur.note || '';
    const chosenBox = h('div');
    const paintChosen = () => {
      const t = chosen && cueTarget(chosen);
      chosenBox.replaceChildren(t ? h('div', { class: 'cue' }, t.kind === 'clip' ? clipThumb(t.doc) : presetThumb(t.doc),
        h('div', { class: 'cue-body' }, h('div', { class: 'cue-title', text: t.name }), h('div', { class: 'cue-sub', text: t.kind === 'clip' ? 'Reference part' : `Preset, ${catLabel(t.doc.category)}` }),
          h('div', { class: 'row' }, h('button', { class: 'btn sm', type: 'button', onclick: () => { chosen = null; paintChosen(); } }, 'Remove'))))
        : h('div', { class: 'muted', text: 'Nothing chosen yet.' }));
    };
    paintChosen();
    const matchSeg = h('div', { class: 'seg' }, [['exact', 'Exact'], ['feel', 'Feel']].map(([v, l]) => h('button', { type: 'button', 'aria-pressed': String(match === v), onclick: (e) => { match = v; for (const b of matchSeg.children) b.setAttribute('aria-pressed', String(b === e.currentTarget)); } }, l)));
    const m = modal({
      title: `${label} for the whole video`,
      body: [chosenBox, h('div', { class: 'row wrap' },
        h('button', { class: 'btn', type: 'button', onclick: () => pickLook({ title: `Choose ${label.toLowerCase()}`, onPick: (pk) => { chosen = pk; paintChosen(); } }) }, 'Choose a reference part or preset'),
        h('span', { class: 'muted', text: 'Match' }), matchSeg),
        h('label', { class: 'field' }, h('span', { text: 'Note' }), note)],
      actions: [{ label: 'Clear', kind: 'ghost', run: () => { const style = { ...(p.style || {}) }; delete style[key]; patch('projects', p.id, { style }); } },
        { label: 'Save', kind: 'primary', run: () => {
          const style = { ...(p.style || {}) };
          if (chosen || note.value.trim()) style[key] = { ...(chosen || {}), match, note: note.value.trim() }; else delete style[key];
          patch('projects', p.id, { style });
        } }],
    });
    return m;
  }

  function moveLine(line, dir) {
    const list = projectLines(line.projectId);
    const i = list.findIndex((l) => l.id === line.id), j = i + dir;
    if (j < 0 || j >= list.length) return;
    const a = list[i], b = list[j];
    patch('lines', a.id, { idx: b.idx }); patch('lines', b.id, { idx: a.idx });
  }
  function addLine(after) {
    const p = proj(); if (!p) return;
    const list = projectLines(p.id);
    let idx;
    if (after) { const i = list.findIndex((l) => l.id === after.id); const next = list[i + 1]; idx = next ? ((after.idx || 0) + (next.idx || 0)) / 2 : (after.idx || 0) + 10; }
    else idx = list.reduce((m, l) => Math.max(m, l.idx || 0), 0) + 10;
    S.ui.lineId = create('lines', { projectId: p.id, idx, text: '', cues: [], note: '', status: 'todo' });
  }

  function cueCard(line, cue, i) {
    const t = cueTarget(cue);
    if (!t) return h('div', { class: 'cue' }, h('div', { class: 'thumb md' }, h('div', { class: 'none', text: 'Deleted' })),
      h('div', { class: 'cue-body' }, h('div', { class: 'cue-title', text: 'This look was deleted' }),
        h('div', {}, h('button', { class: 'btn sm', type: 'button', onclick: () => patch('lines', line.id, { cues: line.cues.filter((_, j) => j !== i) }) }, 'Remove from line'))));
    const take = new Set(cue.take || []);
    const note = h('textarea', { rows: 2, placeholder: 'What exactly to take from it, or what to change', dataset: { k: `cue-note-${line.id}-${i}` }, 'aria-label': 'Note for this look', oninput: () => setCue(line, i, { note: note.value }, true) });
    note.value = cue.note || '';
    return h('div', { class: 'cue' }, t.kind === 'clip' ? clipThumb(t.doc) : presetThumb(t.doc),
      h('div', { class: 'cue-body' },
        h('div', { class: 'cue-head' }, h('div', { class: 'grow' },
          h('div', { class: 'cue-title', text: t.name }),
          h('div', { class: 'cue-sub', text: t.kind === 'clip' ? `Reference part from ${(t.ref && t.ref.title) || 'a reel'}` : `Preset, ${catLabel(t.doc.category)}` })),
          t.kind === 'preset' ? statusPill(t.doc.status) : null,
          h('button', { class: 'icon-btn danger', type: 'button', 'aria-label': 'Remove this look from the line', title: 'Remove from line', html: ICON.x, onclick: () => patch('lines', line.id, { cues: line.cues.filter((_, j) => j !== i) }) })),
        h('div', { class: 'row wrap' }, h('span', { class: 'muted', style: { fontSize: '12px' }, text: 'Take' }), ASPECTS.map(([k, label]) =>
          h('button', { class: `chip ${take.has(k) ? 'on' : ''}`, type: 'button', 'aria-pressed': String(take.has(k)), onclick: () => { const s = new Set(take); if (s.has(k)) s.delete(k); else s.add(k); setCue(line, i, { take: [...s] }); } }, label))),
        h('div', { class: 'row wrap' }, h('span', { class: 'muted', style: { fontSize: '12px' }, text: 'Match' }),
          h('div', { class: 'seg', role: 'group', 'aria-label': 'How closely to match' }, [['exact', 'Exact'], ['feel', 'Feel']].map(([v, l]) =>
            h('button', { type: 'button', 'aria-pressed': String((cue.match || 'exact') === v), title: v === 'exact' ? 'Rebuild it frame by frame' : 'Same idea, adapted to this line', onclick: () => setCue(line, i, { match: v }) }, l))),
          h('span', { class: 'muted', style: { fontSize: '12px' }, text: take.size ? '' : 'Nothing ticked means take everything.' })),
        note));
  }

  function paintInspector() {
    const p = proj();
    const line = get('lines', S.ui.lineId);
    if (!p) { swap(inspector, [h('div', { class: 'empty' }, h('h3', { text: 'No video yet' }), h('p', { text: 'Create a video to start a board. Paste the script, then attach a reference part or a preset to each line.' }))]); return; }
    if (!line || line.projectId !== p.id) {
      swap(inspector, [h('div', { class: 'pane-title' }, h('h2', { text: 'Pick a line' })),
        h('p', { class: 'muted', style: { maxWidth: '56ch' }, text: 'Select a line of the script to choose its look. Attach a trimmed part of a reference reel, a saved preset, or both, and say how closely Claude should match it.' }),
        h('div', { class: 'card', style: { padding: '14px' } }, h('div', { class: 'section-label', text: 'How a board becomes an edit' }),
          h('ol', { style: { margin: '8px 0 0', paddingLeft: '18px', display: 'flex', flexDirection: 'column', gap: '6px' } },
            h('li', { text: 'Add reels in References and trim the parts you like.' }),
            h('li', { text: 'Attach a part or a preset to each line, and set the look for the whole video.' }),
            h('li', { text: 'Press Copy brief for Claude and paste it in the chat, or just say: build from the studio board.' }),
            h('li', { text: 'Leave notes on the cut in Review. When a part is right, ask Claude to save it as a preset.' })))]);
      return;
    }
    const list = projectLines(p.id);
    const n = list.findIndex((l) => l.id === line.id) + 1;
    const text = h('textarea', { rows: 3, dataset: { k: `line-text-${line.id}` }, 'aria-label': 'Line text', placeholder: 'What is said in this line', oninput: () => { patchSoon('lines', line.id, { text: text.value }); const row = lines.querySelector(`[data-line="${line.id}"] .line-text`); if (row) row.textContent = text.value || 'Empty line'; } });
    text.value = line.text || '';
    const note = h('textarea', { rows: 3, dataset: { k: `line-note-${line.id}` }, 'aria-label': 'Direction for Claude', placeholder: 'Anything else about this line: which footage, what must be on screen, what to avoid', oninput: () => patchSoon('lines', line.id, { note: note.value }) });
    note.value = line.note || '';
    const timeField = (key, label) => { const f = h('input', { type: 'text', class: 'mono', dataset: { k: `line-${key}-${line.id}` }, placeholder: '0:00.0', onchange: () => { const v = parseTime(f.value); patch('lines', line.id, { [key]: v }); } }); f.value = line[key] != null ? fmtTime(line[key], 2) : ''; return h('label', { class: 'field' }, h('span', { text: label }), f); };
    swap(inspector, [
      h('div', { class: 'row' }, h('div', { class: 'pane-title grow' }, h('h2', { text: `Line ${String(n).padStart(2, '0')}` })),
        h('div', { class: 'seg', role: 'group', 'aria-label': 'Status' }, STATUS.map(([v, l]) => h('button', { type: 'button', 'aria-pressed': String((line.status || 'todo') === v), onclick: () => patch('lines', line.id, { status: v }) }, l))),
        h('button', { class: 'icon-btn', type: 'button', 'aria-label': 'Move line up', title: 'Move up', html: ICON.up, onclick: () => moveLine(line, -1) }),
        h('button', { class: 'icon-btn', type: 'button', 'aria-label': 'Move line down', title: 'Move down', html: ICON.down, onclick: () => moveLine(line, 1) }),
        h('button', { class: 'icon-btn danger', type: 'button', 'aria-label': 'Delete line', title: 'Delete line', html: ICON.trash, onclick: async () => { if (await confirmBox('Delete this line and the looks attached to it?')) { remove('lines', line.id); S.ui.lineId = null; } } })),
      text,
      h('div', { class: 'field-row' }, timeField('start', 'Voiceover starts at'), timeField('end', 'Ends at')),
      h('div', { class: 'section-label', text: 'Look for this line' }),
      (line.cues || []).map((c, i) => cueCard(line, c, i)),
      !(line.cues || []).length ? h('p', { class: 'muted', text: 'No look chosen. Claude will follow the look for the whole video.' }) : null,
      h('div', { class: 'row wrap' },
        h('button', { class: 'btn', type: 'button', onclick: () => pickLook({ title: 'Reference part for this line', kinds: ['clip'], onPick: (pk) => addCue(line.id, pk), onTrimNew: () => { S.ui.assignTo = { lineId: line.id }; go('references'); } }) }, h('span', { html: ICON.cut, style: { display: 'inline-grid' } }), 'Add a reference part'),
        h('button', { class: 'btn', type: 'button', onclick: () => pickLook({ title: 'Preset for this line', kinds: ['preset'], onPick: (pk) => addCue(line.id, pk) }) }, h('span', { html: ICON.star, style: { display: 'inline-grid' } }), 'Add a preset')),
      h('label', { class: 'field' }, h('span', { text: 'Direction for Claude' }), note),
      h('div', {}, h('button', { class: 'btn ghost sm', type: 'button', onclick: () => addLine(line) }, h('span', { html: ICON.plus, style: { display: 'inline-grid' } }), 'Add a line after this one')),
    ]);
  }

  function paintLeft() {
    const p = proj();
    if (!p) {
      swap(title, [h('h2', { text: 'Board' })]);
      swap(slots, []); swap(scriptBar, []);
      swap(lines, [h('div', { class: 'empty' }, h('h3', { text: 'Start a video' }),
        h('p', { text: 'A board holds one video: its script, the look for each line and the look for the whole thing. Claude reads it and builds the edit in the chat.' }),
        h('button', { class: 'btn primary', type: 'button', onclick: () => newProjectDialog(go) }, 'New video'))]);
      return;
    }
    const list = projectLines(p.id);
    const done = list.filter((l) => l.status === 'approved').length;
    swap(title, [h('h2', { text: p.name }), h('span', { class: 'sub', text: `${p.aspect || '16:9'} · ${p.fps || 24} fps · ${list.length} lines${list.length ? `, ${done} approved` : ''}` }), h('span', { class: 'grow' }),
      h('button', { class: 'btn sm ghost', type: 'button', onclick: projectDialog }, h('span', { html: ICON.edit, style: { display: 'inline-grid' } }), 'Settings')]);
    const style = p.style || {};
    swap(slots, STYLE_SLOTS.map(([k, label]) => {
      const v = style[k]; const t = v && v.id ? cueTarget(v) : null;
      return h('button', { class: `slot ${v ? 'filled' : ''}`, type: 'button', onclick: () => slotDialog(k, label) },
        h('span', { class: 'slot-name', text: label }),
        h('span', { class: 'slot-value', text: t ? t.name : v && v.note ? 'Note only' : 'Not set' }),
        v && v.note ? h('span', { class: 'slot-note', text: v.note }) : null);
    }));
    swap(scriptBar, [h('div', { class: 'section-label grow', text: 'Script' }),
      h('button', { class: 'btn sm', type: 'button', onclick: pasteDialog }, 'Paste script'),
      h('button', { class: 'btn sm', type: 'button', onclick: () => addLine(null) }, h('span', { html: ICON.plus, style: { display: 'inline-grid' } }), 'Add line')]);
    swap(lines, list.length ? list.map((l, i) => {
      const cues = (l.cues || []).map((c) => { const t = cueTarget(c); return h('span', { class: 'cue-chip' }, h('span', { class: `k ${c.kind === 'clip' ? 'ref' : ''}`, text: c.kind === 'clip' ? 'Ref' : 'Preset' }), h('span', { class: 't', text: t ? t.name : 'deleted' })); });
      return h('div', { class: `line-row ${l.id === S.ui.lineId ? 'sel' : ''}`, role: 'button', tabindex: '0', dataset: { line: l.id }, 'aria-pressed': String(l.id === S.ui.lineId),
        onclick: () => { S.ui.lineId = l.id; paint(); }, onkeydown: (e) => { if (e.key === 'Enter' || e.key === ' ') { e.preventDefault(); S.ui.lineId = l.id; paint(); } } },
        h('div', { class: 'line-num' }, String(i + 1).padStart(2, '0'), h('span', { class: `dot ${l.status || ''}`, title: (STATUS.find((s) => s[0] === (l.status || 'todo')) || [])[1] })),
        h('div', { class: 'line-text', text: l.text || 'Empty line' }),
        h('div', { class: 'line-meta' }, l.start != null ? h('span', { class: 'tc muted', text: `${fmtTime(l.start)}${l.end != null ? `–${fmtTime(l.end)}` : ''}` }) : null,
          cues.length ? cues : h('span', { class: 'no-cue', text: 'No look yet' }), l.note ? h('span', { class: 'no-cue', text: '· has direction' }) : null));
    }) : [h('div', { class: 'empty' }, h('h3', { text: 'No script yet' }), h('p', { text: 'Paste the script and it becomes a list of lines. Each line can carry its own reference part or preset.' }),
      h('button', { class: 'btn primary', type: 'button', onclick: pasteDialog }, 'Paste script'))]);
  }

  function paint() { paintLeft(); paintInspector(); }
  paint();
  return { update: (set) => { if (['projects', 'lines', 'clips', 'presets', 'refs', '*'].some((c) => set.has(c))) paint(); } };
}
