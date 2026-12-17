// Review: watch a cut, leave notes at exact moments, attach the look you want instead.
// Claude reads the open notes, builds the next version and answers under each note.
import { S, h, ICON, swap, all, get, create, patch, remove, confirmBox, toast, copyText, fmtTime, uploadFile, probeVideo, mediaUrl, cueTarget } from './core.js';
import { createPlayer } from './player.js';
import { pickLook } from './looks.js';
import { buildBrief } from './looks.js';

export function mountReview(root) {
  let player = null, playerKey = null, onlyOpen = false, attach = null, tEnd = null, draftText = '';

  const cutSel = h('select', { id: 'cut-select', 'aria-label': 'Version', style: { width: 'auto', minWidth: '150px' }, onchange: () => { S.ui.cutId = cutSel.value; attach = null; tEnd = null; paint(); } });
  const fileInput = h('input', { type: 'file', accept: 'video/*', id: 'cut-file', class: 'sr', onchange: () => { if (fileInput.files[0]) uploadCut(fileInput.files[0]); fileInput.value = ''; } });
  const bar = h('div', { class: 'row wrap' });
  const playerHost = h('div');
  const composer = h('div', { class: 'col' });
  const left = h('section', { class: 'pane', 'aria-label': 'Cut' }, h('div', { class: 'pane-title' }, h('h2', { text: 'Review' })), bar, playerHost, composer);
  const notesHead = h('div', { class: 'row' });
  const notesList = h('div', { class: 'col' });
  const right = h('section', { class: 'pane', 'aria-label': 'Notes' }, notesHead, notesList);
  root.append(h('div', { class: 'split wide-left' }, left, right));

  const cuts = () => all('cuts').filter((c) => c.projectId === S.ui.projectId).sort((a, b) => (b.createdAt || '').localeCompare(a.createdAt || ''));
  const cutNotes = (id) => all('notes').filter((n) => n.cutId === id).sort((a, b) => (a.t || 0) - (b.t || 0));

  async function uploadCut(file) {
    if (!S.ui.projectId) { toast('Create a video on the Board first.', 'bad'); return; }
    try {
      toast(`Uploading ${file.name}`);
      const up = await uploadFile(file);
      const meta = await probeVideo(up.assetUrl);
      S.ui.cutId = create('cuts', { projectId: S.ui.projectId, label: `v${cuts().length + 1}`, ...up, duration: meta.duration || null, note: file.name });
    } catch (e) { toast(e.message || 'That file could not be uploaded.', 'bad'); }
  }

  function addNote(textEl) {
    const cut = get('cuts', S.ui.cutId); if (!cut || !player) return;
    const text = textEl.value.trim();
    if (!text && !attach) { toast('Write the note, or attach the look you want.', 'bad'); textEl.focus(); return; }
    const t = +player.time().toFixed(2);
    create('notes', { cutId: cut.id, projectId: cut.projectId, t: tEnd != null ? Math.min(t, tEnd.start) : t, tEnd: tEnd != null ? Math.max(t, tEnd.start) : null, text, cue: attach, status: 'open', reply: '' });
    attach = null; tEnd = null; draftText = ''; textEl.value = ''; paintComposer(); toast('Note added.');
  }

  function paintBar() {
    const list = cuts();
    if (!list.find((c) => c.id === S.ui.cutId)) S.ui.cutId = list.length ? list[0].id : null;
    cutSel.replaceChildren(...list.map((c) => h('option', { value: c.id, text: `${c.label || 'Cut'}${c.duration ? `  (${fmtTime(c.duration, 0)})` : ''}`, selected: c.id === S.ui.cutId })));
    const cut = get('cuts', S.ui.cutId);
    swap(bar, [list.length ? cutSel : null, h('label', { class: 'btn', for: 'cut-file' }, h('span', { html: ICON.upload, style: { display: 'inline-grid' } }), 'Upload a cut'), fileInput,
      cut ? h('button', { class: 'icon-btn danger', type: 'button', 'aria-label': 'Delete this cut', title: 'Delete this cut', html: ICON.trash, onclick: async () => {
        if (!(await confirmBox(`Delete ${cut.label} and its notes?`))) return;
        cutNotes(cut.id).forEach((n) => remove('notes', n.id));
        if (cut.assetId && S.assets) { try { await S.assets.delete(cut.assetId); } catch (_) {} }
        remove('cuts', cut.id); S.ui.cutId = null;
      } }) : null,
      h('span', { class: 'grow' }), h('span', { class: 'muted', style: { fontSize: '12px' }, text: 'Claude adds each render here when you ask it to.' })]);
  }

  let timeBtn = null;
  function paintComposer() {
    const cut = get('cuts', S.ui.cutId);
    if (!cut) { swap(composer, []); return; }
    const text = h('textarea', { id: 'note-text', rows: 3, dataset: { k: 'note-text' }, placeholder: 'What is wrong here, and what you want instead', oninput: () => { draftText = text.value; },
      onkeydown: (e) => { if ((e.metaKey || e.ctrlKey) && e.key === 'Enter') { e.preventDefault(); addNote(text); } } });
    text.value = draftText;
    timeBtn = h('span', { class: 'tc', text: player ? fmtTime(player.time(), 2) : '0:00.00' });
    const t = attach && cueTarget(attach);
    swap(composer, [h('div', { class: 'section-label', text: 'Add a note at this moment' }), text,
      h('div', { class: 'row wrap' }, h('span', { class: 'muted', text: 'At' }), timeBtn,
        tEnd != null ? [h('span', { class: 'muted', text: `from ${fmtTime(tEnd.start, 2)}` }), h('button', { class: 'btn sm ghost', type: 'button', onclick: () => { tEnd = null; paintComposer(); } }, 'Single moment')]
          : h('button', { class: 'btn sm', type: 'button', title: 'Mark where the problem starts, then move to where it ends', onclick: () => { tEnd = { start: +player.time().toFixed(2) }; paintComposer(); } }, 'Mark a range from here'),
        h('span', { class: 'grow' }),
        t ? h('span', { class: 'cue-chip' }, h('span', { class: `k ${attach.kind === 'clip' ? 'ref' : ''}`, text: attach.kind === 'clip' ? 'Ref' : 'Preset' }), h('span', { class: 't', text: t.name }),
          h('button', { class: 'icon-btn', type: 'button', style: { width: '18px', height: '18px' }, 'aria-label': 'Remove attached look', html: ICON.x, onclick: () => { attach = null; paintComposer(); } })) : null,
        h('button', { class: 'btn', type: 'button', onclick: () => pickLook({ title: 'Use this look here instead', onPick: (pk) => { attach = { ...pk, take: [], match: 'exact', note: '' }; paintComposer(); } }) }, 'Attach a look'),
        h('button', { class: 'btn mint', type: 'button', onclick: () => addNote(text) }, 'Add note'))]);
  }

  function paintNotes() {
    const cut = get('cuts', S.ui.cutId);
    if (!cut) {
      swap(notesHead, [h('div', { class: 'pane-title' }, h('h2', { text: 'Notes' }))]);
      swap(notesList, [h('p', { class: 'muted', text: 'Notes appear here once there is a cut to watch.' })]);
      return;
    }
    const notes = cutNotes(cut.id);
    const open = notes.filter((n) => n.status !== 'done');
    swap(notesHead, [h('div', { class: 'pane-title grow' }, h('h2', { text: 'Notes' }), h('span', { class: 'sub', text: `${open.length} open of ${notes.length}` })),
      h('button', { class: `chip ${onlyOpen ? 'on' : ''}`, type: 'button', 'aria-pressed': String(onlyOpen), onclick: () => { onlyOpen = !onlyOpen; paintNotes(); } }, 'Open only'),
      h('button', { class: 'btn sm', type: 'button', onclick: () => copyText(buildBrief(S.ui.projectId)) }, h('span', { html: ICON.copy, style: { display: 'inline-grid' } }), 'Copy for Claude')]);
    const shown = onlyOpen ? open : notes;
    swap(notesList, shown.length ? shown.map((n) => {
      const t = n.cue && cueTarget(n.cue);
      return h('div', { class: `note ${n.status === 'done' ? 'done' : ''}` },
        h('div', { class: 'note-head' }, h('button', { class: 'tc-btn', type: 'button', title: 'Jump to this moment', onclick: () => player && player.seek(n.t || 0) }, `${fmtTime(n.t, 2)}${n.tEnd != null ? ` – ${fmtTime(n.tEnd, 2)}` : ''}`),
          t ? h('span', { class: 'cue-chip' }, h('span', { class: `k ${n.cue.kind === 'clip' ? 'ref' : ''}`, text: n.cue.kind === 'clip' ? 'Ref' : 'Preset' }), h('span', { class: 't', text: t.name })) : null,
          h('span', { class: 'grow' }),
          h('button', { class: `chip ${n.status === 'done' ? 'on' : ''}`, type: 'button', 'aria-pressed': String(n.status === 'done'), onclick: () => patch('notes', n.id, { status: n.status === 'done' ? 'open' : 'done' }) }, n.status === 'done' ? 'Done' : 'Mark done'),
          h('button', { class: 'icon-btn danger', type: 'button', 'aria-label': 'Delete note', title: 'Delete note', html: ICON.trash, onclick: () => remove('notes', n.id) })),
        n.text ? h('div', { class: 'note-text', text: n.text }) : null,
        n.reply ? h('div', { class: 'reply', text: n.reply }) : null);
    }) : [h('div', { class: 'empty' }, h('h3', { text: notes.length ? 'No open notes' : 'No notes yet' }), h('p', { text: 'Stop the video where something is off and write what you want. Attach a preset or a reference part to say exactly which look to use there.' }))]);
    if (player) player.setMarkers(notes.map((n) => ({ t: n.t || 0, tEnd: n.tEnd, done: n.status === 'done', label: n.text })));
  }

  function paintPlayer() {
    const cut = get('cuts', S.ui.cutId);
    const url = cut ? mediaUrl(cut) : null;
    const key = cut ? `${cut.id}|${url}` : null;
    if (key === playerKey) return;
    if (player) { player.destroy(); player = null; }
    playerKey = key;
    if (!cut) {
      swap(playerHost, [h('div', { class: 'empty' }, h('h3', { text: S.ui.projectId ? 'No cut to review yet' : 'No video yet' }),
        h('p', { text: 'Upload a render, or ask Claude to add the latest one. Then leave notes on the exact moments, the way you would in Frame.io, with the look you want attached.' }))]);
      return;
    }
    if (!url) { swap(playerHost, [h('div', { class: 'empty' }, h('p', { text: 'This cut has no video attached.' }))]); return; }
    player = createPlayer({ src: url, range: false, onTime: (t) => { if (timeBtn) timeBtn.textContent = fmtTime(t, 2); } });
    swap(playerHost, [player.el]);
  }

  function paint() { paintBar(); paintPlayer(); paintComposer(); paintNotes(); }
  paint();
  return {
    update: (set) => { if (['cuts', 'notes', 'presets', 'clips', 'projects', '*'].some((c) => set.has(c))) { paintBar(); paintPlayer(); if (set.has('cuts') || set.has('*')) paintComposer(); paintNotes(); } },
    unmount: () => { if (player) player.destroy(); },
  };
}
