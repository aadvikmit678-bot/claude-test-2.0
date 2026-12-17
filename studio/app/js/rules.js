// Rules: standing instructions Claude follows in every edit. A rule switched off is ignored.
import { h, ICON, swap, all, create, patch, patchSoon, remove, toast } from './core.js';

const SCOPES = [['all', 'Everything'], ['typography', 'Typography'], ['motion', 'Motion'], ['footage', 'Footage'], ['sound', 'Sound'], ['pacing', 'Pacing'], ['workflow', 'How we work']];
const scopeLabel = (s) => (SCOPES.find((x) => x[0] === s) || SCOPES[0])[1];

export function mountRules(root) {
  let filter = 'any';
  const text = h('input', { type: 'text', id: 'rule-new', placeholder: 'For example: captions never have commas or full stops', onkeydown: (e) => { if (e.key === 'Enter') add(); } });
  const scope = h('select', { id: 'rule-scope', 'aria-label': 'About', style: { width: 'auto' } }, SCOPES.map(([v, l]) => h('option', { value: v, text: l })));
  const filterSel = h('select', { id: 'rule-filter', 'aria-label': 'Show', style: { width: 'auto' }, onchange: () => { filter = filterSel.value; paint(); } },
    h('option', { value: 'any', text: 'All rules' }), SCOPES.slice(1).map(([v, l]) => h('option', { value: v, text: l })));
  const list = h('div', { class: 'col' });
  const count = h('span', { class: 'sub' });
  root.append(h('div', { class: 'pane', style: { height: '100%', maxWidth: '900px', margin: '0 auto', width: '100%' } },
    h('div', { class: 'pane-title' }, h('h2', { text: 'Rules' }), count, h('span', { class: 'grow' }), filterSel),
    h('p', { class: 'muted', style: { maxWidth: '65ch' }, text: 'Things you never want to say twice. Claude reads every rule that is switched on before it builds anything, and a rule you set wins over any reference.' }),
    h('div', { class: 'row' }, text, scope, h('button', { class: 'btn primary', type: 'button', onclick: add }, h('span', { html: ICON.plus, style: { display: 'inline-grid' } }), 'Add rule')),
    list));

  function add() {
    const v = text.value.trim();
    if (!v) { toast('Write the rule first.', 'bad'); text.focus(); return; }
    create('rules', { text: v, scope: scope.value, on: true, why: '', source: 'user' });
    text.value = ''; text.focus();
  }
  function paint() {
    const rules = all('rules').filter((r) => filter === 'any' || r.scope === filter)
      .sort((a, b) => Number(b.on !== false) - Number(a.on !== false) || (a.scope || '').localeCompare(b.scope || '') || (a.createdAt || '').localeCompare(b.createdAt || ''));
    const on = all('rules').filter((r) => r.on !== false).length;
    count.textContent = `${on} on, ${all('rules').length - on} off`;
    swap(list, rules.length ? rules.map((r) => {
      const field = h('textarea', { rows: 1, dataset: { k: `rule-${r.id}` }, 'aria-label': 'Rule', style: { minHeight: '34px', border: '0', padding: '0', background: 'none', fontSize: '14.5px' }, oninput: () => patchSoon('rules', r.id, { text: field.value }) });
      field.value = r.text || '';
      return h('div', { class: `rule-row ${r.on === false ? 'off' : ''}` },
        h('label', { class: 'switch', title: r.on === false ? 'Off' : 'On' }, h('input', { type: 'checkbox', checked: r.on !== false, 'aria-label': 'Rule is on', onchange: (e) => patch('rules', r.id, { on: e.target.checked }) }), h('span')),
        h('div', { class: 'col', style: { gap: '4px' } }, r.on === false ? h('div', { class: 'rule-text', text: r.text }) : field, r.why ? h('div', { class: 'rule-why', text: r.why }) : null),
        h('div', { class: 'row' }, h('span', { class: 'pill', text: scopeLabel(r.scope) }),
          h('button', { class: 'icon-btn danger', type: 'button', 'aria-label': 'Delete rule', title: 'Delete rule', html: ICON.trash, onclick: () => remove('rules', r.id) })));
    }) : [h('div', { class: 'empty' }, h('h3', { text: 'No rules yet' }), h('p', { text: 'Add the notes you keep repeating. For example: no vignettes, words land on the spoken word, no sound effects unless asked.' }))]);
  }
  paint();
  return { update: (set) => { if (set.has('rules') || set.has('*')) paint(); } };
}
