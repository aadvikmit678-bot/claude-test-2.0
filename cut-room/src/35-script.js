/* Cut room: the script as text. A line is edited where it is read, and the lines behave like the lines of a page: Enter puts
   what follows the cursor on a line of its own, Shift + Enter moves it into the line below, Backspace at the start joins a line
   to the one above. The words of a timed script keep the moment each is spoken, so a line cut in two is two blocks on the
   timeline, each where it is said. Every change is a step { fwd, back } of runOps changes, so it can be undone. */

// ---------------------------------------------------------------- words and when they are said
const wordsIn = (s) => String(s || "").trim().split(/\s+/).filter(Boolean);
const bareWord = (w) => w.toLowerCase().replace(/[^\p{L}\p{N}]+/gu, "") || w;
const r3 = (x) => Math.round(x * 1000) / 1000;
/* From a to b, shared out over some words by their length: [[start, end], ...]. */
function spread(a, b, ws) {
  const sum = ws.reduce((m, w) => m + w.length + 1, 0) || 1;
  let at = a;
  return ws.map((w, i) => {
    const from = at;
    at = i === ws.length - 1 ? b : at + ((b - a) * (w.length + 1)) / sum;
    return [r3(from), r3(at)];
  });
}
/* The times of a line's words once its text has changed. A word that stays keeps its moment; new words share the time of the
   ones they replaced, or of the word they were put beside. */
function retimed(line, text) {
  const was = wordsOf(line);
  const ws = wordsIn(text);
  if (!was.length || !ws.length) return [];
  const A = was.map((x) => bareWord(x.w));
  const B = ws.map(bareWord);
  const n = A.length;
  const m = B.length;
  // the longest run of words the two texts share, in order
  const best = Array.from({ length: n + 1 }, () => new Array(m + 1).fill(0));
  for (let i = n - 1; i >= 0; i--) for (let j = m - 1; j >= 0; j--) best[i][j] = A[i] === B[j] ? best[i + 1][j + 1] + 1 : Math.max(best[i + 1][j], best[i][j + 1]);
  const groups = []; // { a, b, js }: words that share a stretch of time
  let loose = []; // new words at the very start, waiting for the first word that stays
  let i = 0;
  let j = 0;
  let i0 = 0;
  let j0 = 0;
  const add = (a, b, js) => {
    groups.push({ a, b, js: loose.concat(js) });
    loose = [];
  };
  const gap = () => {
    const js = [];
    for (let k = j0; k < j; k++) js.push(k);
    if (!js.length) return;
    if (i > i0) add(was[i0].a, was[i - 1].b, js);
    else if (groups.length) groups[groups.length - 1].js.push(...js);
    else loose = js;
  };
  while (i < n && j < m) {
    if (A[i] === B[j]) {
      gap();
      add(was[i].a, was[i].b, [j]);
      i0 = ++i;
      j0 = ++j;
    } else if (best[i + 1][j] >= best[i][j + 1]) i++;
    else j++;
  }
  i = n;
  j = m;
  gap();
  return groups.reduce((out, g) => out.concat(spread(g.a, g.b, g.js.map((k) => ws[k]))), []);
}
/* A line as words with their moments. `exact` is false where the moments are only worked out from the line's length. */
function tokens(line, text) {
  const str = text == null ? line.text : text;
  const ws = wordsIn(str);
  const at = str === line.text ? wordsOf(line).map((x) => [x.a, x.b]) : retimed(line, str);
  if (ws.length && at.length === ws.length) return { ws, at, exact: true };
  if (isNum(line.t0) && isNum(line.t1) && line.t1 > line.t0) return { ws, at: spread(line.t0, line.t1, ws), exact: false };
  return { ws, at: null, exact: false };
}
const together = (a, b) => ({ ws: a.ws.concat(b.ws), at: a.at && b.at ? a.at.concat(b.at) : null, exact: a.exact && b.exact });
/* What is saved on a line that holds the words i to j of these. */
function holding(tk, i, j) {
  const d = { text: tk.ws.slice(i, j).join(" ") };
  if (tk.at && j > i) {
    d.t0 = tk.at[i][0];
    d.t1 = tk.at[j - 1][1];
    d.wt = tk.exact ? tk.at.slice(i, j).reduce((out, x) => out.concat(x), []) : [];
  }
  return d;
}
/* How many words stand before the cursor. Inside a word, the nearer side of it counts: a spoken word is never cut in two. */
function wordCut(text, at) {
  const re = /\S+/g;
  let n = 0;
  let m;
  while ((m = re.exec(text))) {
    if (at <= m.index) return n;
    if (at < m.index + m[0].length) return at - m.index < m[0].length / 2 ? n : n + 1;
    n++;
  }
  return n;
}
/* The words a selection touches: from the first to just past the last. */
function wordRange(text, a, b) {
  const re = /\S+/g;
  let i = 0;
  let j = 0;
  let m;
  while ((m = re.exec(text))) {
    if (m.index + m[0].length <= a) i++;
    if (m.index < b) j++;
  }
  return [i, Math.max(i, j)];
}
/* Where a word sits in the text: [from, to]. */
function wordSpan(text, k) {
  const re = /\S+/g;
  let n = 0;
  let m;
  while ((m = re.exec(text))) if (n++ === k) return [m.index, m.index + m[0].length];
  return null;
}

// ---------------------------------------------------------------- changes to the script, as steps
const linesAt = (pid) => "projects/" + pid + "/lines";
const orderedLines = new Map();
/* The lines of a project in order, with changes on their way already in them. */
function linesOf(pid) {
  const docs = colNow(linesAt(pid));
  const was = orderedLines.get(pid);
  if (was && was.docs === docs) return was.out;
  const out = docs.slice().sort(byN);
  orderedLines.set(pid, { docs, out });
  return out;
}
const without = (d, ks) => {
  const o = Object.assign({}, d);
  ks.forEach((k) => delete o[k]);
  return o;
};
const setOn = (base, l, data) => {
  const was = {};
  Object.keys(data).forEach((k) => (was[k] = l[k] === undefined ? null : l[k]));
  return { fwd: { k: "set", base, id: l.id, data }, back: { k: "set", base, id: l.id, data: was } };
};
const scripts = {
  /* New words typed on a line. `from` is the line as it was when the typing began, so words taken out and put back keep their times. */
  text(pid, l, from, text) {
    const tk = tokens(from, text);
    const data = tk.exact ? Object.assign(holding(tk, 0, tk.ws.length), { text }) : { text };
    const s = setOn(linesAt(pid), l, data);
    return { fwd: [s.fwd], back: [s.back], key: "text:" + l.id, from: { id: l.id } };
  },
  /* Cut a line before each of these words: the first piece stays on it, the others are new lines under it. */
  split(pid, id, text, cuts) {
    const lines = linesOf(pid);
    const i = lines.findIndex((l) => l.id === id);
    const l = lines[i];
    if (!l) return null;
    const tk = tokens(l, text);
    const n = tk.ws.length;
    const at = [0].concat(Array.from(new Set(cuts)).filter((c) => c > 0 && c < n).sort((a, b) => a - b), [n]);
    if (at.length < 3) return null;
    const base = linesAt(pid);
    const next = lines[i + 1];
    const from = l.n || 0;
    const gap = next && next.n > from ? (next.n - from) / (at.length - 1) : 1;
    // what was built stays built on both sides of the cut; pins and directions stay with the first piece
    const kept = ["built", "changes", "approved"].includes(l.status) ? Object.assign({ status: l.status === "approved" ? "approved" : "built" }, l.built && { built: l.built }) : { status: "" };
    const fresh = at.slice(1, -1).map((a, k) => ({ id: uid(), doc: Object.assign({ n: from + gap * (k + 1), pins: [], note: "", images: [] }, kept, holding(tk, a, at[k + 2])) }));
    const s = setOn(base, l, holding(tk, 0, at[1]));
    return {
      fwd: fresh.map((x) => ({ k: "add", base, id: x.id, doc: x.doc })).concat(s.fwd),
      back: fresh.map((x) => ({ k: "del", base, id: x.id })).concat(s.back),
      from: { id, at: holding(tk, 0, at[1]).text.length },
      to: { id: fresh[0].id, at: 0 },
      made: fresh.map((x) => x.id),
    };
  },
  /* A line joined to the one above it, with everything that was put on it. */
  join(pid, id, text, upText) {
    const lines = linesOf(pid);
    const i = lines.findIndex((l) => l.id === id);
    const l = lines[i];
    const up = lines[i - 1];
    if (!l || !up) return null;
    const a = tokens(up, upText);
    const b = tokens(l, text);
    const data = {};
    if (b.ws.length) {
      const all = a.ws.length ? together(a, b) : b;
      Object.assign(data, holding(all, 0, all.ws.length));
    } else if (upText != null) data.text = upText;
    if ((l.pins || []).length) data.pins = (up.pins || []).concat(l.pins);
    if ((l.images || []).length) data.images = (up.images || []).concat(l.images);
    if ((l.note || "").trim()) data.note = [up.note, l.note].filter((x) => (x || "").trim()).join("\n");
    if (b.ws.length && a.ws.length && (up.status || "") !== (l.status || "")) data.status = "";
    if (!up.built && l.built) data.built = l.built;
    const base = linesAt(pid);
    const s = setOn(base, up, data);
    const seam = a.ws.join(" ").length + (a.ws.length && b.ws.length ? 1 : 0);
    return {
      fwd: [s.fwd, { k: "del", base, id: l.id }],
      back: [{ k: "add", base, id: l.id, doc: without(l, ["id"]) }, s.back],
      from: { id: l.id, at: 0 },
      to: { id: up.id, at: b.ws.length ? seam : (upText == null ? up.text || "" : upText).length },
    };
  },
  /* Two lines, one under the other, sharing their words anew: the upper one gets the first k. */
  share(pid, up, low, a, b, k) {
    const all = together(a, b);
    const n = all.ws.length;
    if (k < 1 || k > n - 1) return null;
    const base = linesAt(pid);
    const x = setOn(base, up, holding(all, 0, k));
    const y = setOn(base, low, holding(all, k, n));
    return { fwd: [x.fwd, y.fwd], back: [x.back, y.back] };
  },
  /* Part of a line moved into the one below (dir 1: from word k on) or above (dir -1: the words before k). */
  push(pid, id, text, k, dir) {
    const lines = linesOf(pid);
    const i = lines.findIndex((l) => l.id === id);
    const l = lines[i];
    const other = lines[i + dir];
    if (!l || !other) return null;
    const mine = tokens(l, text);
    const n = mine.ws.length;
    if (dir > 0 && k <= 0) return scripts.join(pid, other.id, null, text); // all of it: the two become one
    if (dir < 0 && k >= n) return scripts.join(pid, id, text);
    if (dir > 0 ? k >= n : k <= 0) return null;
    const theirs = tokens(other);
    const s = dir > 0 ? scripts.share(pid, l, other, mine, theirs, k) : scripts.share(pid, other, l, theirs, mine, theirs.ws.length + k);
    if (!s) return null;
    const cut = mine.ws.slice(0, k).join(" ").length;
    return Object.assign(s, { from: { id, at: cut }, to: dir > 0 ? { id: other.id, at: 0 } : { id: other.id, at: (theirs.ws.join(" ") + " " + mine.ws.slice(0, k).join(" ")).trim().length } });
  },
  /* An empty line to type on, under this one. */
  add(pid, id) {
    const lines = linesOf(pid);
    const i = lines.findIndex((l) => l.id === id);
    const l = lines[i];
    if (!l) return null;
    const next = lines[i + 1];
    const base = linesAt(pid);
    const nid = uid();
    return {
      fwd: [{ k: "add", base, id: nid, doc: { n: next && next.n > l.n ? (l.n + next.n) / 2 : (l.n || 0) + 1, text: "", pins: [], note: "", images: [], status: "" } }],
      back: [{ k: "del", base, id: nid }],
      from: { id, at: (l.text || "").length },
      to: { id: nid, at: 0 },
    };
  },
  remove(pid, l) {
    const base = linesAt(pid);
    return { fwd: [{ k: "del", base, id: l.id }], back: [{ k: "add", base, id: l.id, doc: without(l, ["id"]) }], from: { id: l.id } };
  },
};

/* Who carries a step out. The timeline takes over while it is open, so its Undo covers the script too; anywhere else the page
   keeps its own list. `where` names the field that asked, and the cursor goes to the same kind of field on the line it leads to. */
let scriptHost = null; // { pid, act(step, where), undo(where) }
const scriptPast = [];
const putCaret = (id, at, where) => {
  S.caret = { id, at: at || 0, where, asked: performance.now() };
};
function doStep(pid, step, where) {
  if (!step) return false;
  if (scriptHost && scriptHost.pid === pid) scriptHost.act(step, where);
  else {
    const last = scriptPast[scriptPast.length - 1];
    if (step.key && last && last.pid === pid && last.step.key === step.key) last.step.fwd = step.fwd;
    else scriptPast.push({ pid, step });
    if (scriptPast.length > 100) scriptPast.shift();
    if (step.to && where) putCaret(step.to.id, step.to.at, where);
    runOps(step.fwd);
    touchProject(pid);
  }
  return true;
}
function undoStep(pid, where) {
  if (scriptHost && scriptHost.pid === pid) return scriptHost.undo(where);
  const last = scriptPast[scriptPast.length - 1];
  if (!last || last.pid !== pid) return;
  scriptPast.pop();
  if (last.step.from && where) putCaret(last.step.from.id, last.step.from.at, where);
  runOps(last.step.back);
}

// ---------------------------------------------------------------- one line, as a field
/* The words of one line. What you type is saved as you pause. `now` lights the word being said; `onCaret` hears which moment
   the cursor is at; `onMark` takes a selected stretch of time; `hint` stands where the buttons come when the cursor is in. */
function ScriptLine({ pid, line, where, now, className, placeholder, hint, onCaret, onMark, onLeave }) {
  const [draft, setDraft] = useState(null); // what is typed and not saved yet
  const [spot, setSpot] = useState(null); // [from, to] of the cursor while it is in the words
  const el = useRef(null);
  const st = useRef({ timer: 0, draft: null, base: null, line, said: -1 });
  st.current.line = line;
  const lines = linesOf(pid);
  const i = lines.findIndex((l) => l.id === line.id);
  const up = lines[i - 1];
  const low = lines[i + 1];
  const text = draft === null ? line.text || "" : draft;

  const forget = () => {
    clearTimeout(st.current.timer);
    st.current.draft = null;
    setDraft(null);
  };
  const save = () => {
    const s = st.current;
    const v = s.draft;
    if (v === null) return;
    forget();
    if (v !== s.line.text) doStep(pid, scripts.text(pid, s.line, s.base || s.line, v), null);
  };
  useEffect(() => () => save(), []);
  // the cursor lands here after a step on another line
  useLayoutEffect(() => {
    const c = S.caret;
    if (!c || c.id !== line.id || c.where !== where || !el.current) return;
    S.caret = null;
    if (performance.now() - c.asked > 2000) return; // asked for long ago, by something that is gone
    el.current.focus({ preventScroll: true });
    el.current.setSelectionRange(c.at, c.at);
    setSpot([c.at, c.at]);
    const box = el.current.closest("[data-row]") || el.current;
    if (box.scrollIntoView) box.scrollIntoView({ block: "nearest" });
  });

  /* A step takes the words as they read now, saved or not. */
  const step = (make) => {
    const v = el.current ? el.current.value : text;
    const s = make(v);
    if (!s) return false;
    forget();
    st.current.base = null;
    return doStep(pid, s, where);
  };
  const sel = () => {
    const t = el.current;
    return t ? [t.selectionStart, t.selectionEnd] : [0, 0];
  };
  const goTo = (l, at) => {
    save();
    putCaret(l.id, at, where);
    if (scriptHost && scriptHost.pid === pid && scriptHost.goTo) scriptHost.goTo(l.id, where);
    bump();
  };
  const cut = () => {
    const [a, b] = sel();
    const done = step((v) => {
      if (a === b) return scripts.split(pid, line.id, v, [wordCut(v, a)]);
      const r = wordRange(v, a, b);
      const s = scripts.split(pid, line.id, v, r);
      return s && r[0] === 0 ? Object.assign(s, { to: { id: line.id, at: 0 } }) : s;
    });
    if (done || a !== b) return;
    // nothing to cut off: at the end of a line, Enter goes on to the next one, or starts one where the script is being written
    const v = el.current.value;
    if (wordCut(v, a) < wordsIn(v).length) return;
    if (where !== "board" && low) goTo(low, 0);
    else if (where === "board") step(() => scripts.add(pid, line.id));
  };
  const push = (dir) => {
    const [a, b] = sel();
    step((v) => scripts.push(pid, line.id, v, a === b ? wordCut(v, a) : wordRange(v, a, b)[dir > 0 ? 0 : 1], dir));
  };
  const onKeyDown = (e) => {
    if (e.nativeEvent.isComposing) return;
    const [a, b] = sel();
    const end = e.target.value.length;
    const cmd = e.metaKey || e.ctrlKey;
    const take = (f) => {
      e.preventDefault();
      f();
    };
    if (e.key === "Enter") return take(() => (e.shiftKey ? push(1) : cut()));
    if (e.key === "Backspace" && a === 0 && b === 0 && up) return take(() => step((v) => scripts.join(pid, line.id, v)));
    if (e.key === "Delete" && a === end && b === end && low) return take(() => step((v) => scripts.join(pid, low.id, null, v)));
    if (e.key === "ArrowUp" && a === 0 && b === 0 && up) return take(() => goTo(up, (up.text || "").length));
    if (e.key === "ArrowDown" && a === end && b === end && low) return take(() => goTo(low, 0));
    if (cmd && !e.shiftKey && e.key.toLowerCase() === "z" && st.current.draft === null) return take(() => undoStep(pid, where));
    if (e.key === "Escape") {
      e.stopPropagation();
      take(() => (onLeave ? onLeave() : e.target.blur()));
    }
  };
  const onSelect = (e) => {
    const [a, b] = [e.target.selectionStart, e.target.selectionEnd];
    setSpot((s) => (s && s[0] === a && s[1] === b ? s : [a, b]));
    if (!onCaret) return;
    const ws = wordsOf(st.current.line);
    if (!ws.length || st.current.draft !== null) return;
    const k = Math.min(ws.length - 1, wordRange(e.target.value, a, a + 1)[0]);
    if (k !== st.current.said) onCaret(line, ws[k].a);
    st.current.said = k;
  };

  const ws = isNum(now) && draft === null ? wordsOf(line) : [];
  const lit = ws.length && now >= ws[0].a - 0.02 && now < line.t1 ? wordSpan(text, Math.max(0, ws.filter((x) => now >= x.a - 0.02).length - 1)) : null;
  const n = wordsIn(text).length;
  const picked = spot && spot[0] !== spot[1] ? wordRange(text, spot[0], spot[1]) : null;
  const k = spot && !picked ? wordCut(text, spot[0]) : 0;
  const timed = picked && picked[1] > picked[0] && draft === null && wordsOf(line).length ? wordsOf(line).slice(picked[0], picked[1]) : null;
  const keep = (e) => e.preventDefault(); // the buttons act on the cursor, so they must not take it
  return html`<div className=${cx("sline", className)}>
    <div className="stext">
      <div className="mirror" aria-hidden="true">${lit ? html`${text.slice(0, lit[0])}<mark>${text.slice(lit[0], lit[1])}</mark>${text.slice(lit[1])}` : text || placeholder || ""}${"\u200b"}</div>
      <textarea
        ref=${el}
        rows="1"
        spellCheck="false"
        value=${text}
        placeholder=${placeholder}
        aria-label=${"Words of " + lineLabel(i)}
        onFocus=${() => {
          st.current.base = null;
          st.current.said = -1;
        }}
        onBlur=${() => {
          setSpot(null);
          save();
        }}
        onSelect=${onSelect}
        onKeyDown=${onKeyDown}
        onChange=${(e) => {
          const s = st.current;
          if (!s.base) s.base = s.line;
          s.draft = e.target.value.replace(/\s*\n\s*/g, " ");
          setDraft(s.draft);
          clearTimeout(s.timer);
          s.timer = setTimeout(save, 900);
        }}
      ></textarea>
    </div>
    ${!spot && hint && html`<p className="shint">${hint}</p>`}
    ${spot &&
    html`<div className="stools" onPointerDown=${keep} onMouseDown=${keep}>
      ${picked
        ? html`<button type="button" disabled=${picked[1] <= picked[0] || picked[1] - picked[0] >= n} onClick=${cut} title="Put the selected words on a line of their own (Enter)"><${Icon} name="cut" size="13" />Own line</button>
            ${onMark && timed && html`<button type="button" onClick=${() => onMark(timed[0].a, timed[timed.length - 1].b)} title="Mark the selected words as a section, to put a preset, a reference or a direction on them"><${Icon} name="flag" size="13" />Section</button>`}`
        : html`<button type="button" disabled=${k < 1 || k >= n} onClick=${cut} title="Put what follows the cursor on a line of its own (Enter)"><${Icon} name="cut" size="13" />Split here</button>`}
      ${low && html`<button type="button" disabled=${picked ? picked[0] >= n : k >= n} onClick=${() => push(1)} title=${"Move the words from the cursor on into " + lineLabel(i + 1) + " (Shift + Enter)"}><${Icon} name="godown" size="13" />Into ${lineLabel(i + 1)}</button>`}
      ${up && html`<button type="button" disabled=${picked ? picked[1] < 1 : k < 1} onClick=${() => push(-1)} title=${"Move the words before the cursor into " + lineLabel(i - 1)}><${Icon} name="goup" size="13" />Into ${lineLabel(i - 1)}</button>`}
    </div>`}
  </div>`;
}

/* The whole script beside what is being pinned: read down it, change it, and put the part on the line it is for. */
function ScriptList({ pid, where, picked, now, onPick, onPut, putLabel, onCaret, onMark }) {
  useStore();
  const lines = linesOf(pid);
  const box = useRef(null);
  const had = useRef({}); // how many pins each line had, so only what was just put on lights up
  const fresh = (l, n) => {
    const h = had.current[l.id] || (had.current[l.id] = { n, lit: -1 });
    if (n > h.n) h.lit = n;
    h.n = n;
    return h.lit === n;
  };
  // the line picked elsewhere is brought into view, moving this list and nothing around it
  useEffect(() => {
    const el = box.current;
    const row = el && picked && el.querySelector('[data-row="' + picked + '"]');
    if (!row || row.contains(document.activeElement)) return;
    const a = row.getBoundingClientRect();
    const b = el.getBoundingClientRect();
    if (a.top < b.top) el.scrollTop += a.top - b.top - 8;
    else if (a.bottom > b.bottom) el.scrollTop += Math.min(a.top - b.top - 8, a.bottom - b.bottom + 8);
  }, [picked, lines.length]);
  if (!lines.length) return html`<p className="muted">This project has no script yet. Paste it on the Board.</p>`;
  return html`<div className="slist" ref=${box}>
    ${lines.map((l, i) => {
      const pins = l.pins || [];
      if (!pins.length) fresh(l, 0);
      return html`<div key=${l.id} data-row=${l.id} data-drop=${"line:" + l.id} className=${cx("srow", picked === l.id && "sel", lineState(l))}>
        <button type="button" className="n" onClick=${() => onPick && onPick(l)} disabled=${!onPick} title=${isNum(l.t0) ? fmtRange(l.t0, l.t1) : ""}>${lineLabel(i)}</button>
        <div className="m">
          <${ScriptLine} pid=${pid} line=${l} where=${where} now=${now} placeholder="Empty line" onCaret=${onCaret} onMark=${onMark} />
          ${pins.length > 0 && html`<div className=${cx("ps", fresh(l, pins.length) && "fresh")} key=${pins.length}>${pins.slice(0, 5).map((x) => html`<${PinThumb} key=${x.id} pin=${x} />`)}${pins.length > 5 && html`<em>+${pins.length - 5}</em>`}</div>`}
        </div>
        ${onPut && html`<button type="button" className="btn small put" onClick=${() => onPut(l, lineLabel(i))} aria-label=${putLabel + " " + lineLabel(i)} title=${putLabel + " " + lineLabel(i)}><${Icon} name="pin" size="13" />Put here</button>`}
      </div>`;
    })}
  </div>`;
}
