// Presets: finished looks you can reuse. Each keeps the reference it came from, how it is made,
// and what was learned getting it right.
import { S, h, ICON, swap, all, get, create, patch, remove, modal, confirmBox, toast, copyText, fmtTime, parseTime, uploadFile, mediaUrl, safeUrl, catLabel, CATEGORIES, RECIPE_KEYS, projectLines } from './core.js';
import { presetMedia, presetThumb, statusPill, pickLook } from './looks.js';

export function mountPresets(root, go) {
  let q = '', cat = 'all', show = 'active', editing = null; // editing: a draft object while the form is open

  const search = h('input', { type: 'search', id: 'preset-search', placeholder: 'Search presets', 'aria-label': 'Search presets', oninput: () => { q = search.value.toLowerCase(); paintGrid(); } });
  const catSel = h('select', { id: 'preset-cat', 'aria-label': 'Kind', style: { width: 'auto' }, onchange: () => { cat = catSel.value; paintGrid(); } },
    h('option', { value: 'all', text: 'Every kind' }), CATEGORIES.map(([v, l]) => h('option', { value: v, text: l })));
  const showSeg = h('div', { class: 'seg', role: 'group', 'aria-label': 'Which presets to show' }, [['active', 'In use'], ['draft', 'Drafts'], ['archived', 'Archived']].map(([v, l]) =>
    h('button', { type: 'button', 'aria-pressed': String(v === show), onclick: (e) => { show = v; for (const b of showSeg.children) b.setAttribute('aria-pressed', String(b === e.currentTarget)); paintGrid(); } }, l)));
  const grid = h('div', { class: 'preset-grid' });
  const count = h('span', { class: 'sub' });
  const left = h('section', { class: 'pane', 'aria-label': 'Preset library' },
    h('div', { class: 'pane-title' }, h('h2', { text: 'Presets' }), count, h('span', { class: 'grow' }),
      h('button', { class: 'btn primary', type: 'button', onclick: () => { S.ui.presetId = create('presets', { name: 'New preset', category: 'typography', status: 'draft', summary: '', project: '', ref: {}, recipe: {}, lessons: [], code: {}, source: 'user' }); startEdit(); paint(); } }, h('span', { html: ICON.plus, style: { display: 'inline-grid' } }), 'New preset')),
    h('div', { class: 'toolbar' }, search, catSel, showSeg), grid);
  const detail = h('section', { class: 'pane detail', 'aria-label': 'Selected preset' });
  root.append(h('div', { class: 'split wide-left' }, left, detail));

  const sel = () => get('presets', S.ui.presetId);
  function startEdit() {
    const p = sel(); if (!p) return;
    editing = { id: p.id, name: p.name || '', category: p.category || 'typography', status: p.status || 'draft', summary: p.summary || '', project: p.project || '',
      refUrl: (p.ref && p.ref.url) || '', refTitle: (p.ref && p.ref.title) || '', refIn: p.ref && p.ref.in != null ? fmtTime(p.ref.in, 2) : '', refOut: p.ref && p.ref.out != null ? fmtTime(p.ref.out, 2) : '',
      recipe: { ...(p.recipe || {}) }, lessons: (p.lessons || []).join('\n'), branch: (p.code && p.code.branch) || '', files: ((p.code && p.code.files) || []).join('\n'), snippet: (p.code && p.code.snippet) || '',
      demoId: p.demoId || null, demoUrl: p.demoUrl || null, doc: p.doc || '' };
  }

  function paintGrid() {
    const every = all('presets');
    const items = every.filter((p) => (show === 'active' ? p.status === 'final' : show === 'draft' ? (p.status || 'draft') === 'draft' : p.status === 'archived'))
      .filter((p) => cat === 'all' || p.category === cat)
      .filter((p) => !q || `${p.name} ${p.summary || ''} ${p.project || ''} ${catLabel(p.category)}`.toLowerCase().includes(q))
      .sort((a, b) => (a.project || '').localeCompare(b.project || '') || (a.name || '').localeCompare(b.name || ''));
    count.textContent = `${every.filter((p) => p.status === 'final').length} in use, ${every.filter((p) => (p.status || 'draft') === 'draft').length} drafts`;
    swap(grid, items.length ? items.map((p) => h('button', { class: `preset-card ${p.id === S.ui.presetId ? 'sel' : ''} ${p.status === 'archived' ? 'archived' : ''}`, type: 'button', 'aria-pressed': String(p.id === S.ui.presetId),
      onclick: () => { if (editing && editing.id !== p.id) editing = null; S.ui.presetId = p.id; paint(); } },
      presetThumb(p, ''), h('div', { class: 'body' },
        h('div', { class: 'row' }, h('span', { class: 'pill', text: catLabel(p.category) }), h('span', { class: 'grow' }), statusPill(p.status)),
        h('div', { class: 'name', text: p.name || 'Untitled' }),
        p.summary ? h('div', { class: 'summary', text: p.summary }) : null,
        p.project ? h('div', { class: 'muted', style: { fontSize: '11.5px' }, text: `From ${p.project}` }) : null)))
      : [h('div', { class: 'empty', style: { gridColumn: '1 / -1' } }, h('h3', { text: every.length ? 'Nothing here' : 'No presets yet' }),
        h('p', { text: show === 'draft' ? 'Drafts are presets that are not finished. Claude never uses a draft unless you name it.' : show === 'archived' ? 'Archived presets stay here, out of the way.' : 'A preset is a look that is finished and approved. Save one from a reference part, or tell Claude: save this as a preset.' }))]);
  }

  function field(label, el) { return h('label', { class: 'field' }, h('span', { text: label }), el); }
  function input(key, placeholder, mono) { const el = h('input', { type: 'text', class: mono ? 'mono' : '', id: `pe-${key}`, placeholder: placeholder || '', oninput: () => { editing[key] = el.value; } }); el.value = editing[key] || ''; return el; }
  function area(key, rows, placeholder, mono) { const el = h('textarea', { rows, class: mono ? 'mono' : '', id: `pe-${key}`, placeholder: placeholder || '', oninput: () => { editing[key] = el.value; } }); el.value = editing[key] || ''; return el; }

  function paintEditor() {
    const p = sel();
    const catEl = h('select', { id: 'pe-category', onchange: () => { editing.category = catEl.value; } }, CATEGORIES.map(([v, l]) => h('option', { value: v, text: l, selected: v === editing.category })));
    const statEl = h('select', { id: 'pe-status', onchange: () => { editing.status = statEl.value; } }, [['draft', 'Draft (not used unless named)'], ['final', 'Final (ready to use)'], ['archived', 'Archived']].map(([v, l]) => h('option', { value: v, text: l, selected: v === editing.status })));
    const demoInfo = h('span', { class: 'muted', style: { fontSize: '12px' }, text: editing.demoId || editing.demoUrl ? 'A demo clip is attached.' : (p.ref && p.ref.clipId) ? 'Showing the part of the reference it came from.' : 'No demo clip yet.' });
    const demoFile = h('input', { type: 'file', accept: 'video/*', class: 'sr', id: 'pe-demo', onchange: async () => {
      const f = demoFile.files[0]; if (!f) return;
      try { toast('Uploading demo'); const up = await uploadFile(f); editing.demoId = up.assetId; editing.demoUrl = up.assetUrl; demoInfo.textContent = 'A demo clip is attached. Save to keep it.'; } catch (e) { toast(e.message, 'bad'); }
    } });
    const recipeFields = RECIPE_KEYS.map(([k, label]) => { const el = h('textarea', { rows: 2, id: `pe-recipe-${k}`, placeholder: `${label}: the exact values`, oninput: () => { editing.recipe[k] = el.value; } }); el.value = editing.recipe[k] || ''; return field(label, el); });
    swap(detail, [
      h('div', { class: 'row' }, h('div', { class: 'pane-title grow' }, h('h2', { text: 'Edit preset' })),
        h('button', { class: 'btn ghost', type: 'button', onclick: () => { editing = null; paintDetail(); } }, 'Cancel'),
        h('button', { class: 'btn primary', type: 'button', onclick: save }, 'Save')),
      field('Name', input('name', 'For example: Giant word behind the subject')),
      h('div', { class: 'field-row' }, field('Kind', catEl), field('Status', statEl), field('Made for (video)', input('project', 'Palmer Luckey'))),
      field('What the viewer sees', area('summary', 2, 'One or two sentences')),
      h('div', { class: 'section-label', text: 'Where it came from' }),
      h('div', { class: 'field-row' }, field('Reference link', input('refUrl', 'https://www.instagram.com/reel/...')), field('Reference name', input('refTitle', 'Whose reel, which video'))),
      h('div', { class: 'field-row' }, field('From', input('refIn', '0:10.0', true)), field('To', input('refOut', '0:15.0', true)),
        h('div', { class: 'field' }, h('span', { text: 'Demo clip' }), h('div', { class: 'row' }, h('label', { class: 'btn sm', for: 'pe-demo', text: 'Upload a demo' }), demoFile, demoInfo))),
      h('div', { class: 'section-label', text: 'How it is made' }),
      recipeFields,
      field('Lessons, one per line (what went wrong before, and the fix)', area('lessons', 4, 'Words must cut in on one frame. Fades were rejected in v5.')),
      h('div', { class: 'section-label', text: 'Where the code lives' }),
      h('div', { class: 'field-row' }, field('Branch', input('branch', 'claude/...', true)), field('Files, one per line', area('files', 2, 'folder/compositions/s1.html', true))),
      field('Key code', area('snippet', 8, 'The smallest piece of code that makes the effect', true)),
      field('Full write-up (optional)', area('doc', 8, 'Frame by frame notes, the inputs a new edit swaps, anything else worth keeping')),
    ]);
  }
  function save() {
    if (!editing) return;
    if (!editing.name.trim()) { toast('Give the preset a name.', 'bad'); return; }
    const old = get('presets', editing.id) || {};
    const recipe = {}; for (const [k] of RECIPE_KEYS) if ((editing.recipe[k] || '').trim()) recipe[k] = editing.recipe[k].trim();
    const ref = { ...(old.ref || {}), url: safeUrl(editing.refUrl) || null, title: editing.refTitle.trim(), in: parseTime(editing.refIn), out: parseTime(editing.refOut) };
    patch('presets', editing.id, { name: editing.name.trim(), category: editing.category, status: editing.status, summary: editing.summary.trim(), project: editing.project.trim(), ref, recipe,
      lessons: editing.lessons.split('\n').map((x) => x.trim()).filter(Boolean),
      code: { branch: editing.branch.trim(), files: editing.files.split('\n').map((x) => x.trim()).filter(Boolean), snippet: editing.snippet },
      demoId: editing.demoId || null, demoUrl: editing.demoUrl || null, doc: editing.doc || '' });
    editing = null; toast('Preset saved.'); paint();
  }

  function useOnLine(p) {
    const pid = S.ui.projectId; const lines = pid ? projectLines(pid) : [];
    if (!lines.length) { toast('Open a video with a script first, then attach the preset to a line.', 'bad'); return; }
    const pick = h('select', { id: 'use-line' }, lines.map((l, i) => h('option', { value: l.id, text: `${String(i + 1).padStart(2, '0')}  ${(l.text || '').slice(0, 70)}` })));
    modal({ title: `Use "${p.name}" on a line`, body: [h('label', { class: 'field' }, h('span', { text: 'Line' }), pick)],
      actions: [{ label: 'Cancel', kind: 'ghost' }, { label: 'Attach', kind: 'primary', run: () => { const l = get('lines', pick.value); if (l) { patch('lines', l.id, { cues: [...(l.cues || []), { kind: 'preset', id: p.id, take: [], match: 'exact', note: '' }] }); S.ui.lineId = l.id; go('board'); } } }] });
  }

  function paintDetail() {
    const p = sel();
    if (editing && p && editing.id === p.id) { paintEditor(); return; }
    editing = null;
    if (!p) { swap(detail, [h('div', { class: 'pane-title' }, h('h2', { text: 'Pick a preset' })), h('p', { class: 'muted', style: { maxWidth: '56ch' }, text: 'A preset keeps one finished look: the reference it came from, the exact values that make it, and what was learned getting it right. Claude reads all of it when you put the preset on a line.' })]); return; }
    const m = presetMedia(p);
    const frag = m.url ? `${m.url}#t=${(m.in || 0).toFixed(2)}${m.out != null ? `,${m.out.toFixed(2)}` : ''}` : null;
    const vid = frag ? h('video', { src: frag, controls: true, playsinline: true, preload: 'metadata', style: { width: '100%', maxHeight: '44vh', background: 'var(--video-bg)', borderRadius: '10px' } }) : null;
    if (vid) { if (m.poster) vid.poster = m.poster; vid.addEventListener('pause', () => { if (m.out != null && vid.currentTime >= m.out - 0.05) vid.currentTime = m.in || 0; }); if (m.out == null) vid.loop = true; }
    const ref = p.ref || {}; const link = safeUrl(ref.url);
    const say = `Use the preset "${p.name}" on line __`;
    const recipe = RECIPE_KEYS.filter(([k]) => p.recipe && p.recipe[k]);
    swap(detail, [
      h('div', { class: 'row' }, h('span', { class: 'pill', text: catLabel(p.category) }), statusPill(p.status), p.project ? h('span', { class: 'muted', text: `From ${p.project}` }) : null, h('span', { class: 'grow' }),
        h('button', { class: 'btn sm', type: 'button', onclick: () => { startEdit(); paintDetail(); } }, h('span', { html: ICON.edit, style: { display: 'inline-grid' } }), 'Edit'),
        h('button', { class: 'icon-btn danger', type: 'button', 'aria-label': 'Delete preset', title: 'Delete preset', html: ICON.trash, onclick: async () => { if (await confirmBox(`Delete the preset "${p.name}"? Lines that use it will lose it.`)) { remove('presets', p.id); S.ui.presetId = null; } } })),
      h('h3', { text: p.name || 'Untitled' }),
      vid || h('div', { class: 'thumb', style: { width: '100%' } }, h('div', { class: 'none', text: 'No demo clip yet. Upload one in Edit, or ask Claude to cut one from the finished video.' })),
      p.summary ? h('p', { text: p.summary }) : null,
      h('div', { class: 'row wrap' },
        h('button', { class: 'btn mint', type: 'button', onclick: () => useOnLine(p) }, 'Use on a line'),
        h('button', { class: 'btn', type: 'button', onclick: () => { const { id: _i, createdAt: _c, updatedAt: _u, ...rest } = p; S.ui.presetId = create('presets', { ...rest, name: `${p.name} copy`, status: 'draft', source: 'user' }); toast('Copied as a draft.'); } }, 'Duplicate'),
        p.status === 'archived' ? h('button', { class: 'btn', type: 'button', onclick: () => patch('presets', p.id, { status: 'final' }) }, 'Bring back')
          : h('button', { class: 'btn', type: 'button', onclick: () => patch('presets', p.id, { status: 'archived' }) }, 'Archive'),
        p.status === 'draft' ? h('button', { class: 'btn', type: 'button', onclick: () => patch('presets', p.id, { status: 'final' }) }, 'Mark as final') : null),
      h('div', { class: 'section-label', text: 'Say this in the chat' }),
      h('div', { class: 'row' }, h('div', { class: 'say grow', text: say }), h('button', { class: 'btn sm', type: 'button', onclick: () => copyText(say) }, h('span', { html: ICON.copy, style: { display: 'inline-grid' } }), 'Copy')),
      (link || ref.title || ref.in != null) ? [h('div', { class: 'section-label', text: 'Reference' }),
        h('div', {}, ref.title ? h('span', { text: `${ref.title}  ` }) : null, ref.in != null ? h('span', { class: 'tc', text: `${fmtTime(ref.in, 2)} to ${ref.out != null ? fmtTime(ref.out, 2) : 'end'}  ` }) : null,
          link ? h('a', { href: link, target: '_blank', rel: 'noopener', text: link }) : null)] : null,
      recipe.length ? [h('div', { class: 'section-label', text: 'How it is made' }), h('dl', { class: 'recipe' }, recipe.map(([k, label]) => [h('dt', { text: label }), h('dd', { text: p.recipe[k] })]))] : null,
      (p.lessons && p.lessons.length) ? [h('div', { class: 'section-label', text: 'Lessons' }), h('ul', { class: 'lessons' }, p.lessons.map((l) => h('li', { text: l })))] : null,
      (p.code && (p.code.snippet || (p.code.files && p.code.files.length))) ? [h('div', { class: 'section-label', text: 'Code' }),
        p.code.branch ? h('div', { class: 'mono muted', text: `branch ${p.code.branch}` }) : null,
        (p.code.files || []).map((f) => h('div', { class: 'mono', text: f })),
        p.code.snippet ? h('pre', { class: 'code', text: p.code.snippet }) : null] : null,
      mediaUrl(p, 'sheet') ? [h('div', { class: 'section-label', text: 'Reference above, ours below' }), h('a', { href: mediaUrl(p, 'sheet'), target: '_blank', rel: 'noopener' }, h('img', { src: mediaUrl(p, 'sheet'), alt: 'Frames of the reference above frames of our version', loading: 'lazy', style: { width: '100%', borderRadius: '8px', border: '1px solid var(--line)', display: 'block' } }))] : null,
      p.doc ? [h('div', { class: 'section-label', text: 'Full write-up' }), h('pre', { class: 'code', style: { whiteSpace: 'pre-wrap', maxHeight: '420px', fontFamily: 'var(--font-ui)', fontSize: '13px' }, text: p.doc })] : null,
      (!recipe.length && !(p.lessons && p.lessons.length) && !p.doc) ? h('div', { class: 'empty' }, h('h3', { text: 'The recipe is empty' }), h('p', { text: 'Ask Claude in the chat to fill it in from the reference and from the edit where you approved this look. Or press Edit and write it yourself.' })) : null,
    ]);
  }

  function paint() {
    if (S.ui.presetEdit && sel()) { S.ui.presetEdit = false; startEdit(); const st = sel().status || 'draft'; show = st === 'final' ? 'active' : st; for (const b of showSeg.children) b.setAttribute('aria-pressed', String(b.textContent === (show === 'active' ? 'In use' : show === 'draft' ? 'Drafts' : 'Archived'))); }
    paintGrid(); paintDetail();
  }
  paint();
  return { update: (set) => { if (['presets', 'refs', 'clips', '*'].some((c) => set.has(c))) { paintGrid(); if (!editing) paintDetail(); } } };
}
