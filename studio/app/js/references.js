// References: reels to learn from. Paste links (Claude fetches them) or upload a video, then trim the
// part you want and save it. A saved part can go on a script line or become a preset.
import { S, h, ICON, swap, all, get, create, patch, remove, confirmBox, toast, copyText, fmtTime, uploadFile, probeVideo, mediaUrl, safeUrl, reelIdFromUrl, sourceOfUrl, projectLines, ASPECTS } from './core.js';
import { createPlayer, rangeThumb, rangeBadge } from './player.js';

const FETCH_PHRASE = 'Fetch my references in the studio';

export function addLinks(text) {
  const urls = [...new Set((text.match(/https?:\/\/[^\s<>"']+/g) || []).map((u) => u.replace(/[),.;]+$/, '')))].filter((u) => safeUrl(u));
  const known = new Set(all('refs').map((r) => r.url));
  let added = 0, last = null;
  for (const url of urls) {
    if (known.has(url)) continue;
    const rid = reelIdFromUrl(url);
    last = create('refs', { url, title: `${sourceOfUrl(url)} ${rid || 'video'}`, source: sourceOfUrl(url), status: 'queued', note: '' });
    added++;
  }
  return { added, last, found: urls.length };
}

export function mountReferences(root, go) {
  let player = null, playerKey = null, editingClip = null, take = new Set(), draft = { name: '', note: '' };
  const resetDraft = () => { editingClip = null; take = new Set(); draft = { name: '', note: '' }; };

  const links = h('textarea', { id: 'ref-links', rows: 3, placeholder: 'Paste reel links, one per line' });
  const fileInput = h('input', { type: 'file', accept: 'video/*', id: 'ref-file', class: 'sr', multiple: true, onchange: () => { handleFiles([...fileInput.files]); fileInput.value = ''; } });
  const drop = h('div', { class: 'drop' }, h('span', { html: ICON.upload, style: { display: 'inline-grid', width: '18px' } }),
    h('span', { class: 'grow', text: 'Or drop a video file here (up to 32 MB)' }), h('label', { class: 'btn sm', for: 'ref-file', text: 'Choose a file' }), fileInput);
  drop.addEventListener('dragover', (e) => { e.preventDefault(); drop.classList.add('over'); });
  drop.addEventListener('dragleave', () => drop.classList.remove('over'));
  drop.addEventListener('drop', (e) => { e.preventDefault(); drop.classList.remove('over'); handleFiles([...e.dataTransfer.files].filter((f) => f.type.startsWith('video/'))); });
  const list = h('div', { class: 'ref-list' });
  const assignNote = h('div');
  const left = h('section', { class: 'pane', 'aria-label': 'Reference list' },
    h('div', { class: 'pane-title' }, h('h2', { text: 'References' })), assignNote,
    h('div', { class: 'col' }, links, h('div', { class: 'row' }, h('span', { class: 'muted grow', style: { fontSize: '12px' }, text: 'Claude downloads linked reels when you ask in the chat.' }),
      h('button', { class: 'btn primary', type: 'button', onclick: () => {
        const r = addLinks(links.value);
        if (!r.found) { toast('No link found. Paste a full https link.', 'bad'); return; }
        links.value = ''; if (r.last) S.ui.refId = r.last;
        toast(r.added ? `${r.added} link${r.added > 1 ? 's' : ''} added. Ask Claude to fetch them.` : 'Those links are already in the list.');
      } }, 'Add links'))),
    drop, h('div', { class: 'section-label', text: 'Your references' }), list);

  const head = h('div', { class: 'col' });
  const playerHost = h('div');
  const form = h('div', { class: 'col' });
  const clipsBox = h('div', { class: 'col' });
  const right = h('section', { class: 'pane', 'aria-label': 'Selected reference' }, head, playerHost, form, clipsBox);
  root.append(h('div', { class: 'split narrow-left' }, left, right));

  async function handleFiles(files) {
    for (const file of files) {
      try {
        toast(`Uploading ${file.name}`);
        const up = await uploadFile(file);
        const meta = await probeVideo(up.assetUrl);
        S.ui.refId = create('refs', { url: null, title: file.name.replace(/\.[^.]+$/, ''), source: 'Upload', status: 'ready', note: '', ...up, duration: meta.duration || null, width: meta.width || null, height: meta.height || null });
      } catch (e) { toast(e.message || 'That file could not be uploaded.', 'bad'); }
    }
  }

  const sel = () => get('refs', S.ui.refId);
  const refClips = (id) => all('clips').filter((c) => c.refId === id).sort((a, b) => a.in - b.in);

  function saveClip(nameEl, noteEl) {
    const ref = sel(); if (!ref || !player) return;
    const [a, b] = player.getRange();
    if (!(b > a)) { toast('Set a start and an end first.', 'bad'); return; }
    const data = { refId: ref.id, in: +a.toFixed(3), out: +b.toFixed(3), name: nameEl.value.trim() || `${ref.title} ${rangeBadge(a, b)}`, take: [...take], note: noteEl.value.trim() };
    let id = editingClip;
    if (id && get('clips', id)) patch('clips', id, data); else id = create('clips', data);
    resetDraft();
    const target = S.ui.assignTo;
    if (target && target.lineId && get('lines', target.lineId)) {
      const line = get('lines', target.lineId);
      patch('lines', line.id, { cues: [...(line.cues || []), { kind: 'clip', id, take: data.take, match: 'exact', note: '' }] });
      S.ui.assignTo = null; S.ui.lineId = line.id; toast('Saved and attached to the line.'); go('board'); return;
    }
    toast('Part saved.'); paintRight();
  }

  function clipToPreset(clip) {
    const ref = get('refs', clip.refId) || {};
    S.ui.presetId = create('presets', { name: clip.name || 'New preset', category: (clip.take && clip.take[0] === 'typography') ? 'typography' : 'motion-graphic', status: 'draft', summary: clip.note || '',
      project: '', ref: { clipId: clip.id, refId: clip.refId, url: ref.url || null, title: ref.title || '', in: clip.in, out: clip.out }, recipe: {}, lessons: [], code: {}, source: 'user' });
    S.ui.presetEdit = true; toast('Draft preset created. Fill in how it is made, or ask Claude to.'); go('presets');
  }

  // Saved parts of a reference whose video is not in the page: the times still say exactly which part is meant.
  function partsWithoutVideo(ref) {
    const clips = refClips(ref.id);
    if (!clips.length) return null;
    return h('div', { class: 'col' }, h('div', { class: 'section-label', text: `Saved parts (${clips.length})` }), clips.map((c) => h('div', { class: 'clip-row', style: { gridTemplateColumns: 'minmax(0, 1fr) auto' } },
      h('div', { style: { minWidth: '0' } }, h('div', { class: 'cue-title', text: c.name || 'Untitled part' }),
        h('div', { class: 'cue-sub tc', text: `${rangeBadge(c.in, c.out)}  (${(c.out - c.in).toFixed(2)} s)${c.take && c.take.length ? `  take ${c.take.join(', ')}` : ''}` }),
        c.note ? h('div', { class: 'cue-sub', text: c.note }) : null),
      h('div', { class: 'row' }, h('button', { class: 'btn sm', type: 'button', onclick: () => clipToPreset(c) }, 'Save as preset'),
        h('button', { class: 'icon-btn danger', type: 'button', 'aria-label': 'Delete part', title: 'Delete part', html: ICON.trash, onclick: async () => { if (await confirmBox('Delete this saved part?')) remove('clips', c.id); } })))));
  }

  function paintList() {
    const refs = all('refs').sort((a, b) => (b.createdAt || '').localeCompare(a.createdAt || ''));
    if (!S.ui.refId && refs.length) S.ui.refId = (refs.find((r) => r.status === 'ready') || refs[0]).id;
    const t = S.ui.assignTo && get('lines', S.ui.assignTo.lineId);
    swap(assignNote, t ? [h('div', { class: 'card', style: { padding: '10px 12px', display: 'flex', gap: '8px', alignItems: 'center' } },
      h('span', { class: 'grow', text: `The next part you save goes on line ${projectLines(t.projectId).findIndex((l) => l.id === t.id) + 1}.` }),
      h('button', { class: 'btn sm ghost', type: 'button', onclick: () => { S.ui.assignTo = null; paintList(); } }, 'Cancel'))] : []);
    swap(list, refs.length ? refs.map((r) => {
      const n = refClips(r.id).length;
      const pill = r.status === 'ready' ? h('span', { class: 'pill ok', text: 'Ready' }) : r.status === 'failed' ? h('span', { class: 'pill bad', text: 'Failed' }) : r.status === 'queued' ? h('span', { class: 'pill warn', text: 'Waiting' }) : h('span', { class: 'pill', text: 'Link only' });
      return h('button', { class: `ref-card ${r.id === S.ui.refId ? 'sel' : ''}`, type: 'button', 'aria-pressed': String(r.id === S.ui.refId), onclick: () => { if (S.ui.refId !== r.id) { S.ui.refId = r.id; resetDraft(); } paint(); } },
        rangeThumb({ url: r.status === 'ready' ? mediaUrl(r) : null, size: 'sm' }),
        h('div', { style: { minWidth: '0' } }, h('div', { class: 'ref-title', text: r.title || 'Untitled' }),
          h('div', { class: 'ref-url', text: r.url || 'Uploaded file' }),
          h('div', { class: 'muted', style: { fontSize: '12px' }, text: `${r.duration ? fmtTime(r.duration, 0) : ''}${r.duration ? ' · ' : ''}${n} saved part${n === 1 ? '' : 's'}` })),
        pill);
    }) : [h('div', { class: 'empty' }, h('h3', { text: 'No references yet' }), h('p', { text: 'Paste the links of reels you like, or upload a video. Each one gets a timeline you can trim.' }))]);
  }

  function paintRight() {
    const ref = sel();
    if (!ref) {
      if (player) { player.destroy(); player = null; playerKey = null; }
      swap(head, [h('div', { class: 'pane-title' }, h('h2', { text: 'Trim a reference' })), h('p', { class: 'muted', style: { maxWidth: '56ch' }, text: 'Choose a reference on the left. Drag the two handles on its timeline to mark the part you want, then save it. Saved parts can be attached to a script line or kept as a preset.' })]);
      swap(playerHost, []); swap(form, []); swap(clipsBox, []);
      return;
    }
    const titleField = h('input', { type: 'text', dataset: { k: `ref-title-${ref.id}` }, 'aria-label': 'Reference name', onchange: () => patch('refs', ref.id, { title: titleField.value.trim() || 'Untitled' }) });
    titleField.value = ref.title || '';
    const link = safeUrl(ref.url);
    swap(head, [h('div', { class: 'row' }, h('div', { class: 'grow' }, titleField),
      h('button', { class: 'icon-btn danger', type: 'button', 'aria-label': 'Delete reference', title: 'Delete reference', html: ICON.trash, onclick: async () => {
        const n = refClips(ref.id).length;
        if (!(await confirmBox(n ? `Delete this reference and its ${n} saved part${n > 1 ? 's' : ''}? Lines and presets that use them will lose their preview.` : 'Delete this reference?'))) return;
        refClips(ref.id).forEach((c) => remove('clips', c.id));
        if (ref.assetId && S.assets) { try { await S.assets.delete(ref.assetId); } catch (_) {} }
        remove('refs', ref.id); S.ui.refId = null;
      } })),
      link ? h('a', { href: link, target: '_blank', rel: 'noopener', class: 'ref-url', text: link }) : h('span', { class: 'muted', text: 'Uploaded file' })]);

    const url = ref.status === 'ready' ? mediaUrl(ref) : null;
    if (!url) {
      if (player) { player.destroy(); player = null; playerKey = null; }
      swap(playerHost, []); swap(clipsBox, []);
      swap(form, ref.status === 'failed'
        ? [h('div', { class: 'empty' }, h('h3', { text: 'This link could not be downloaded' }), h('p', { text: ref.error || 'The site refused the download. Download the video yourself and drop the file in the list instead.' }),
            h('button', { class: 'btn', type: 'button', onclick: () => patch('refs', ref.id, { status: 'queued', error: null }) }, 'Try again'))]
        : ref.status !== 'queued' ? [h('div', { class: 'empty' }, h('h3', { text: 'Kept as a link' }),
            h('p', { text: 'This reference is saved as a link with the parts listed below. To watch and trim it here, ask Claude to fetch it, or drop your own copy of the file in the list.' }),
            h('button', { class: 'btn', type: 'button', onclick: () => patch('refs', ref.id, { status: 'queued' }) }, 'Ask Claude to fetch it')),
            partsWithoutVideo(ref)]
        : [h('div', { class: 'empty' }, h('h3', { text: 'Waiting for Claude to fetch this reel' }),
            h('p', { text: 'This page cannot download from Instagram by itself. Say this in the chat and Claude downloads every waiting link, then the video appears here with its timeline.' }),
            h('div', { class: 'row' }, h('code', { class: 'say mono', style: { padding: '6px 10px', border: '1px solid var(--line)', borderRadius: '8px' }, text: FETCH_PHRASE }),
              h('button', { class: 'btn sm', type: 'button', onclick: () => copyText(FETCH_PHRASE) }, h('span', { html: ICON.copy, style: { display: 'inline-grid' } }), 'Copy')),
            h('p', { text: 'Already have the file? Drop it in the list on the left and trim it right away.' })), partsWithoutVideo(ref)]);
      return;
    }
    if (playerKey !== `${ref.id}|${url}`) {
      if (player) player.destroy();
      player = createPlayer({ src: url, range: true });
      playerKey = `${ref.id}|${url}`;
      swap(playerHost, [player.el]);
    }
    const editing = editingClip && get('clips', editingClip);
    const nameEl = h('input', { type: 'text', id: 'clip-name', dataset: { k: 'clip-name' }, placeholder: 'Name this part, for example: word slam behind the subject', oninput: () => { draft.name = nameEl.value; } });
    const noteEl = h('textarea', { id: 'clip-note', rows: 2, dataset: { k: 'clip-note' }, placeholder: 'What you like about it, or what to copy exactly', oninput: () => { draft.note = noteEl.value; } });
    nameEl.value = draft.name; noteEl.value = draft.note;
    const chips = h('div', { class: 'row wrap' }, h('span', { class: 'muted', style: { fontSize: '12px' }, text: 'What to take' }), ASPECTS.map(([k, label]) =>
      h('button', { class: `chip ${take.has(k) ? 'on' : ''}`, type: 'button', 'aria-pressed': String(take.has(k)), onclick: (e) => { if (take.has(k)) take.delete(k); else take.add(k); e.currentTarget.classList.toggle('on', take.has(k)); e.currentTarget.setAttribute('aria-pressed', String(take.has(k))); } }, label)));
    swap(form, [h('div', { class: 'section-label', text: editing ? 'Change this part' : 'Save the selected part' }),
      h('div', { class: 'field-row' }, h('label', { class: 'field' }, h('span', { text: 'Name' }), nameEl)), chips,
      h('label', { class: 'field' }, h('span', { text: 'Note' }), noteEl),
      h('div', { class: 'row' }, h('button', { class: 'btn mint', type: 'button', onclick: () => saveClip(nameEl, noteEl) }, h('span', { html: ICON.cut, style: { display: 'inline-grid' } }), editing ? 'Update part' : 'Save this part'),
        editing ? h('button', { class: 'btn ghost', type: 'button', onclick: () => { resetDraft(); paintRight(); } }, 'Cancel') : null)]);
    const clips = refClips(ref.id);
    swap(clipsBox, [h('div', { class: 'section-label', text: `Saved parts (${clips.length})` }),
      clips.length ? clips.map((c) => h('div', { class: 'clip-row' }, rangeThumb({ url, inPoint: c.in, outPoint: c.out, badge: rangeBadge(c.in, c.out) }),
        h('div', { style: { minWidth: '0' } }, h('div', { class: 'cue-title', text: c.name || 'Untitled part' }),
          h('div', { class: 'cue-sub', text: `${(c.out - c.in).toFixed(2)} s${c.take && c.take.length ? ` · take ${c.take.join(', ')}` : ''}` }),
          c.note ? h('div', { class: 'cue-sub', text: c.note }) : null),
        h('div', { class: 'row wrap', style: { justifyContent: 'flex-end' } },
          h('button', { class: 'btn sm', type: 'button', onclick: () => { editingClip = c.id; take = new Set(c.take || []); draft = { name: c.name || '', note: c.note || '' }; player.setRange(c.in, c.out); paintRight(); } }, 'Edit'),
          h('button', { class: 'btn sm', type: 'button', onclick: () => clipToPreset(c) }, 'Save as preset'),
          h('button', { class: 'icon-btn danger', type: 'button', 'aria-label': 'Delete part', title: 'Delete part', html: ICON.trash, onclick: async () => { if (await confirmBox('Delete this saved part?')) { if (editingClip === c.id) resetDraft(); remove('clips', c.id); } } }))))
        : h('p', { class: 'muted', text: 'Nothing saved from this reference yet.' })]);
  }

  function paint() { paintList(); paintRight(); }
  paint();
  return {
    update: (set) => { if (['refs', 'clips', 'lines', '*'].some((c) => set.has(c))) paint(); },
    unmount: () => { if (player) player.destroy(); },
  };
}
