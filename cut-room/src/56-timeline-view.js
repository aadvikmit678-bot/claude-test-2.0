/* Cut room: the timeline view. The current edit plays at the top. Under it the script runs line by line, then the marked
   sections, the clips and the voiceover, all to one scale. Beside it sit the presets, the reels and the notes: put one on a
   line, or mark from any moment to any other and put it there, and say what you want. A line of the script can be cut at the
   playhead, edited in place, or made longer or shorter by its edges. The lines and sections are the ones the Board shows.
   Every change is saved as it is made, shown at once, and can be undone. */

function TimelineView({ pid, ui }) {
  useStore();
  const p = byId("projects", pid);
  const clipPath = "projects/" + pid + "/clips";
  const linePath = "projects/" + pid + "/lines";
  const secPath = "projects/" + pid + "/sections";
  const fps = (p && p.fps) || 30;
  const vo = (p && p.vo && p.vo.video && p.vo) || null;
  const savedClips = colNow(clipPath);
  const savedSecs = colNow(secPath);
  const [pend, setPend] = useState([]); // clips still uploading
  const [sel, setSel] = useState(null); // { k: "clip" | "line" | "sec", id }
  const [zoom, setZoom] = useState(null); // pixels a second; null fits the whole film
  const [snapOn, setSnapOn] = useState(true);
  const [snapX, setSnapX] = useState(null);
  const [drag, setDrag] = useState(null); // the clip or section being dragged
  const [draw, setDraw] = useState(null); // a section being marked: { t0, t1 }
  const [markIn, setMarkIn] = useState(null); // I was pressed, O not yet
  const [held, setHeld] = useState(null); // a card from the shelf in the hand: { title, pin, x, y, to }
  const [reel, setReel] = useState(null); // the reel open in the panel: { rid, range, change (the pin whose part it is) }
  const [writing, setWriting] = useState(null); // the line being edited in the script row
  const [dropping, setDropping] = useState(false);
  const [playing, setPlaying] = useState(false);
  const [speed, setSpeed] = useState(1);
  const [w, setW] = useState(900);
  const [tab, setTab0] = useState(() => ["presets", "refs", "notes"].find((x) => x === (S.shelf || recall("cutroom.shelf"))) || "presets");
  const papi = useRef(null);
  const cutApi = useRef(null); // the reel playing in the panel
  const scroller = useRef(null);
  const lanes = useRef(null);
  const headEl = useRef(null);
  const tcEl = useRef(null);
  const ghost = useRef(null);
  const g = useRef(null); // the gesture in progress
  const hist = useRef({ undo: [], redo: [] });
  const [, redraw] = useState(0);
  const setTab = useCallback((x) => {
    setTab0(x);
    S.shelf = x;
    remember("cutroom.shelf", x);
  }, []);

  // ---- what is on the timeline
  const baseClips = useMemo(() => savedClips.filter((c) => isNum(c.at) && isNum(c.in) && isNum(c.out)).map((c) => Object.assign({ track: 0, dur: c.out }, c)), [savedClips]);
  const layers = (p && p.layers) || null;
  const clips = useMemo(() => withHid(baseClips.filter((c) => !pend.some((x) => x.id === c.id)).concat(pend), layers), [baseClips, pend, layers]);
  const allLines = linesOf(pid);
  const lines = useMemo(() => allLines.filter((l) => isNum(l.t0) && isNum(l.t1) && l.t1 > l.t0), [allLines]);
  const secs = useMemo(() => sectionsOf(savedSecs), [savedSecs]);
  const names = useMemo(() => {
    const m = {};
    allLines.forEach((l, i) => (m[l.id] = { label: lineLabel(i) }));
    const ends = []; // sections that overlap sit under one another
    secs.forEach((s, i) => {
      let k = ends.findIndex((e) => e <= s.t0 + 1e-3);
      if (k < 0) k = ends.push(0) - 1;
      ends[k] = s.t1;
      m[s.id] = { label: secLabel(i), row: k };
    });
    m.rows = Math.max(1, ends.length);
    return m;
  }, [allLines, secs]);
  const dur = Math.max(vo ? voAt(vo) + vo.dur : 0, clips.reduce((m, c) => Math.max(m, endOf(c)), 0), lines.reduce((m, l) => Math.max(m, l.t1), 0), 5);
  const cur = (sel && sel.k === "clip" && clips.find((c) => c.id === sel.id)) || null;
  const dir = (sel && sel.k !== "clip" && (sel.k === "line" ? lines : secs).find((d) => d.id === sel.id)) || null;
  const dirLabel = dir ? names[dir.id].label : "";
  const live = useRef({});
  const head = () => (papi.current ? papi.current.time() : 0);
  const snapF = (x) => r4(Math.round(x * fps) / fps);
  const firstFrame = (x) => Math.ceil(x * fps - 0.01) / fps + 1e-3; // the first frame that is wholly past a moment

  // pages opened from here (a reference being trimmed, a preset) can put their part straight on what is picked
  useEffect(() => {
    ui.setTarget(dir ? { [sel.k === "line" ? "line" : "section"]: dir.id, label: dirLabel } : null);
  }, [dir && dir.id, dirLabel]);
  useEffect(() => () => ui.setTarget(null), []);

  // ---- notes: each remembers the clip under it, so it moves when the clip does
  const place = (n) => {
    const c = n.clip && clips.find((x) => x.id === n.clip);
    if (!c || !isNum(n.clipT)) return null;
    const t = Math.max(0, c.at + n.clipT - c.in);
    return isNum(n.t1) ? { t, t1: t + (n.t1 - n.t) } : { t };
  };
  const stamp = (t) => {
    const c = topAt(clips, t);
    return c ? { clip: c.id, clipT: r4(c.in + t - c.at), ver: c.ver || "" } : null;
  };
  const nt = useNotes({ pid, cutId: "timeline", papi, ui, place, stamp, empty: "No notes yet. Play it, pause where something is off, and write what should change. A note stays with its clip when you move it." });
  const noteHere = () => {
    papi.current.pause();
    setTab("notes");
    setTimeout(() => {
      const el = document.getElementById("note-text");
      if (el) {
        el.focus({ preventScroll: window.innerWidth >= 1080 });
        if (window.innerWidth < 1080) el.scrollIntoView({ block: "center", behavior: "smooth" });
      }
    }, 40);
  };

  // ---- size and zoom
  useLayoutEffect(() => {
    const el = scroller.current;
    if (!el) return;
    const fit = () => setW(el.clientWidth);
    fit();
    const ro = typeof ResizeObserver !== "undefined" ? new ResizeObserver(fit) : null;
    if (ro) ro.observe(el);
    return () => ro && ro.disconnect();
  }, [!!p]);
  const label = w < 560 ? 34 : 82;
  const fitPps = Math.max(1, (w - label - 14) / dur);
  const pps = clamp(zoom || (w < 560 ? Math.max(14, fitPps) : fitPps), fitPps, 260);
  const span = Math.max(dur * pps + 14, w - label);
  live.current = Object.assign(live.current, { clips, lines, secs, dur, pps, label, snapOn, fps, w });
  const keepX = useRef(null); // after a zoom, the moment that stays where it was on screen
  const zoomTo = (next, keepT) => {
    const el = scroller.current;
    const t = isNum(keepT) ? keepT : head();
    const x = label + t * pps - el.scrollLeft;
    const to = clamp(next, fitPps, 260);
    keepX.current = { t, x: isNum(keepT) ? x : clamp(x, label + 40, w - 60) };
    setZoom(to <= fitPps * 1.01 && w >= 560 ? null : to);
  };
  useLayoutEffect(() => {
    const k = keepX.current;
    keepX.current = null;
    if (k && scroller.current) scroller.current.scrollLeft = label + k.t * pps - k.x;
  }, [pps]);
  const zoomRef = useRef(zoomTo);
  zoomRef.current = zoomTo;
  const tOf = (clientX) => {
    const r = scroller.current.getBoundingClientRect();
    return (clientX - r.left + scroller.current.scrollLeft - live.current.label) / live.current.pps;
  };
  useEffect(() => {
    const el = scroller.current;
    if (!el) return;
    const wheel = (e) => {
      if (!(e.ctrlKey || e.metaKey)) return;
      e.preventDefault();
      zoomRef.current(live.current.pps * Math.exp(-e.deltaY * 0.0022), Math.max(0, tOf(e.clientX)));
    };
    el.addEventListener("wheel", wheel, { passive: false });
    return () => el.removeEventListener("wheel", wheel);
  }, [!!p]);

  // ---- the playhead moves every frame without redrawing the page
  const paintHead = (t) => {
    const L = live.current;
    if (headEl.current) headEl.current.style.transform = "translateX(" + (t * L.pps).toFixed(2) + "px)";
    if (tcEl.current) tcEl.current.textContent = fmtT(t) + "  f" + frameOf(t, L.fps);
  };
  const onTime = useCallback((t) => {
    paintHead(t);
    nt.onTime(t);
    const el = scroller.current;
    const L = live.current;
    if (el && papi.current && papi.current.playing && papi.current.playing()) {
      const x = L.label + t * L.pps - el.scrollLeft;
      if (x > L.w - 40 || x < L.label) el.scrollLeft = t * L.pps - (L.w - L.label) * 0.12;
    }
  }, []);
  useLayoutEffect(() => paintHead(head()), [pps, label, clips.length]);

  // ---- saving, with undo. A step is { fwd, back }, two lists of runOps changes; a script step also says where the cursor goes
  const run = (ops) => {
    const gone = ops.filter((o) => o.k === "del").map((o) => o.id);
    if (gone.length) setSel((x) => (x && gone.includes(x.id) ? null : x));
    runOps(ops);
  };
  const act = (fwd, back, step) => {
    const past = hist.current.undo;
    const last = past[past.length - 1];
    if (step && step.key && last && last.key === step.key) last.fwd = fwd; // one stretch of typing is one step
    else past.push(Object.assign({ fwd, back }, step && { key: step.key, from: step.from, to: step.to }));
    if (past.length > 200) past.shift();
    hist.current.redo = [];
    run(fwd);
    touchProject(pid);
    redraw((n) => n + 1);
  };
  const shift = (from, to, side, where) => {
    const x = hist.current[from].pop();
    if (!x) return;
    const at = side === "back" ? x.from : x.to || x.from;
    if (at) {
      if (where) putCaret(at.id, at.at, where);
      if (where === "row") setWriting(at.id);
    }
    run(x[side]);
    if (at) setSel({ k: "line", id: at.id });
    hist.current[to].push(x);
    redraw((n) => n + 1);
  };
  const undo = (where) => shift("undo", "redo", "back", where);
  const redo = () => shift("redo", "undo", "fwd");
  const plain = (c) => {
    const d = Object.assign({}, c);
    ["id", "local", "localStrip", "pending", "hid"].forEach((k) => delete d[k]);
    return d;
  };
  const change = (c, data) => {
    if (c.pending) {
      setPend((xs) => xs.map((x) => (x.id === c.id ? Object.assign({}, x, data) : x)));
      return;
    }
    const src = col(clipPath).find((x) => x.id === c.id) || c;
    const back = {};
    Object.keys(data).forEach((k) => (back[k] = src[k] === undefined ? null : src[k]));
    act([{ k: "set", base: clipPath, id: c.id, data }], [{ k: "set", base: clipPath, id: c.id, data: back }]);
  };
  const baseOf = (k) => (k === "line" ? linePath : secPath);
  const setPins = (k, d, pins) => act([{ k: "set", base: baseOf(k), id: d.id, data: { pins } }], [{ k: "set", base: baseOf(k), id: d.id, data: { pins: d.pins || [] } }]);

  // ---- where a clip may go: never on top of another on its own track; it moves up a track instead
  const hits = (list, id, track, a, b) => list.some((c) => c.id !== id && c.track === track && c.at < b - 1e-3 && endOf(c) > a + 1e-3);
  const freeTrack = (list, id, from, a, b) => {
    for (let k = from; k < TRACK_MAX; k++) if (!hits(list, id, k, a, b)) return k;
    for (let k = from - 1; k >= 0; k--) if (!hits(list, id, k, a, b)) return k;
    return -1;
  };
  /* What a dragged edge catches on. A section also catches on single words once they are far enough apart to aim at. */
  const edges = (id, words) => {
    const L = live.current;
    const xs = [0, L.dur, head()];
    L.clips.forEach((c) => c.id !== id && xs.push(c.at, endOf(c)));
    L.lines.forEach((l) => xs.push(l.t0, l.t1));
    if (words) {
      L.secs.forEach((s) => s.id !== id && xs.push(s.t0, s.t1));
      if (L.pps > 34) L.lines.forEach((l) => wordsOf(l).forEach((x) => xs.push(x.a, x.b)));
    }
    return xs;
  };
  const nearest = (x, xs) => {
    const L = live.current;
    let best = null;
    xs.forEach((e) => {
      const d = Math.abs(e - x);
      if (d * L.pps < 8 && (best === null || d < Math.abs(best - x))) best = e;
    });
    return best;
  };
  // one empty track above the highest clip; while a clip is being dragged the count stays, or the lanes would run from the pointer
  const laneCount = useRef(2);
  if (!(g.current && g.current.kind === "move" && g.current.moved)) laneCount.current = clamp(clips.reduce((m, c) => Math.max(m, c.track), 0) + 2, 2, TRACK_MAX);
  const nLanes = laneCount.current;
  const trackOf = (clientY) => {
    const r = lanes.current.getBoundingClientRect();
    return clamp(nLanes - 1 - Math.floor((clientY - r.top) / LANE_H), 0, nLanes - 1);
  };

  // ---- picking a line or a section
  const pickRef = useRef(null);
  pickRef.current = (k, id, t) => {
    const was = sel && sel.k === k && sel.id === id;
    if (!was) setSel({ k, id });
    const d = (k === "line" ? lines : secs).find((x) => x.id === id);
    if (!d || !papi.current) return;
    if (isNum(t)) {
      const w = wordsOf(d).filter((x) => x.a <= t + 1e-3).pop();
      papi.current.seek(firstFrame(w ? w.a : d.t0));
    } else if (!was && (head() < d.t0 - 1e-3 || head() >= d.t1)) papi.current.seek(firstFrame(d.t0));
  };
  const pick = useCallback((k, id, t) => pickRef.current(k, id, t), []);

  // ---- the script: its steps go through this timeline's undo
  const doScript = (step, where) => {
    if (step.to && where) putCaret(step.to.id, step.to.at, where);
    act(step.fwd, step.back, step);
    if (!step.to) return;
    setSel({ k: "line", id: step.to.id });
    if (where === "row") setWriting(step.to.id);
  };
  live.current.doScript = doScript;
  live.current.undo = undo;
  useEffect(() => {
    scriptHost = {
      pid,
      act: (step, where) => live.current.doScript(step, where),
      undo: (where) => live.current.undo(where),
      goTo: (id, where) => {
        setSel({ k: "line", id });
        if (where === "row") setWriting(id);
      },
    };
    return () => (scriptHost = null);
  }, [pid]);
  /* Cut a line of the script at a moment: the word being said there starts the new line. */
  const cutLineAt = (l, t) => {
    const at = tokens(l).at || [];
    const k = at.filter((x) => (x[0] + x[1]) / 2 < t).length;
    const step = scripts.split(pid, l.id, null, [k]);
    if (!step) return toast("Click the word where the new line should start, then split.");
    doScript(step, null);
  };
  const dropLine = (l) => {
    const step = scripts.remove(pid, l);
    act(step.fwd, step.back, step);
    toast(names[l.id].label + " is out of the script. Undo brings it back.");
  };
  /* The cursor in the words moves the playhead with it, so what you read is what you see and hear next. */
  const onCaret = (l, t) => {
    if (!sel || sel.id !== l.id) setSel({ k: "line", id: l.id });
    if (!playing) papi.current.seek(firstFrame(t));
  };
  // the edge of a line: words go to it from its neighbour, or the other way
  const lineEdge = useRef(null);
  lineEdge.current = (e, l, side) => {
    if (e.button) return;
    e.stopPropagation();
    const i = allLines.findIndex((x) => x.id === l.id) + (side === "l" ? -1 : 0);
    const up = allLines[i];
    const low = allLines[i + 1];
    if (!up || !low) return;
    const a = tokens(up);
    const b = tokens(low);
    if (!a.at || !b.at) return;
    setSel({ k: "line", id: l.id });
    g.current = { kind: "words", id: l.id, x: e.clientX, y: e.clientY, up, low, a, b, all: together(a, b), k: a.ws.length, moved: false, c: {} };
    capture(e.currentTarget.closest("[data-line]"), e);
  };
  const closeEditor = useCallback(() => setWriting(null), []);
  const onLineEdge = useCallback((e, l, side) => lineEdge.current(e, l, side), []);
  const dragged = useRef(0); // when a line's edge was last let go: the click that follows is not a pick
  const onLine = useCallback((l, e) => {
    if (performance.now() - dragged.current < 90) return;
    pickRef.current("line", l.id, e && e.clientX && e.detail !== 0 ? tOf(e.clientX) : null);
  }, []);
  const onWrite = useCallback((l, e) => {
    const ws = wordsOf(l);
    const t = e && e.clientX ? tOf(e.clientX) : head();
    const k = ws.filter((x) => x.a <= t + 1e-3).length - 1;
    const at = wordSpan(l.text || "", Math.max(0, k));
    putCaret(l.id, at ? at[0] : 0, "row");
    setSel({ k: "line", id: l.id });
    setWriting(l.id);
  }, []);

  // ---- scrubbing; dragging a clip or a section, or one of its edges; marking a new section
  const capture = (el, e) => {
    try {
      el.setPointerCapture(e.pointerId);
    } catch (x) {}
  };
  const laneDown = (e) => {
    if (e.button || !(e.target.closest && !e.target.closest("[data-clip],[data-sec],[data-line],button,a,input"))) return;
    setSel((x) => (x && x.k === "clip" ? null : x));
    const t = clamp(tOf(e.clientX), 0, dur);
    if (e.target.closest("[data-secs]") && e.pointerType !== "touch") {
      const m = snapOn && !e.altKey ? nearest(t, edges("", true)) : null;
      g.current = { kind: "sec-new", t: m === null ? snapF(t) : m, x: e.clientX, tap: t, moved: false };
    } else {
      g.current = { kind: "scrub" };
      papi.current.seek(t);
    }
    capture(e.currentTarget, e);
  };
  const itemDown = useRef(null);
  itemDown.current = (e, d, kind) => {
    if (e.button) return;
    e.stopPropagation();
    const isSec = kind.slice(0, 4) === "sec-";
    const was = sel && sel.id === d.id;
    if (isSec) pick("sec", d.id);
    else setSel({ k: "clip", id: d.id });
    // on a touch screen the first tap picks it; a drag then moves it, so the timeline can still be swiped
    if (e.pointerType === "touch" && !was) return;
    g.current = { kind, id: d.id, x: e.clientX, y: e.clientY, o: isSec ? { t0: d.t0, t1: d.t1 } : { at: d.at, in: d.in, out: d.out, track: d.track }, c: d, moved: false };
    capture(e.currentTarget.closest("[data-clip],[data-sec]"), e);
  };
  const onItemDown = useCallback((e, d, kind) => itemDown.current(e, d, kind), []);
  const onClipFocus = useCallback((id) => !g.current && setSel({ k: "clip", id }), []);
  const showDrag = (d, next) => {
    if (d.c.pending) setPend((xs) => xs.map((x) => (x.id === d.id ? Object.assign({}, x, next) : x)));
    else preview(d.kind.slice(0, 4) === "sec-" ? secPath : clipPath, d.id, next);
  };
  const gMove = (e) => {
    const d = g.current;
    if (!d) return;
    if (d.kind === "scrub") {
      papi.current.seek(tOf(e.clientX));
      return;
    }
    if (!d.moved && Math.abs(e.clientX - d.x) < 4 && (d.kind === "sec-new" || Math.abs(e.clientY - d.y) < 6)) return;
    if (!d.moved) {
      d.moved = true;
      papi.current.pause();
      setDrag(d.id || null);
    }
    const L = live.current;
    const magnet = L.snapOn && !e.altKey;
    const f = 1 / L.fps;
    let next;
    let mark = null;
    const el = scroller.current;
    const r = el.getBoundingClientRect();
    if (e.clientX > r.right - 30) el.scrollLeft += 14;
    else if (e.clientX < r.left + L.label + 20) el.scrollLeft -= 14;
    if (d.kind === "words") {
      const t = tOf(e.clientX);
      const k = clamp(d.all.at.filter((x) => (x[0] + x[1]) / 2 < t).length, 1, d.all.ws.length - 1);
      if (k === d.k) return;
      d.k = k;
      preview(linePath, d.up.id, holding(d.all, 0, k));
      preview(linePath, d.low.id, holding(d.all, k, d.all.ws.length));
      papi.current.seek(firstFrame(d.all.at[k][0]));
      return;
    }
    if (d.kind === "sec-new") {
      const t = clamp(tOf(e.clientX), 0, L.dur);
      mark = magnet ? nearest(t, edges("", true)) : null;
      const x = mark === null ? snapF(t) : mark;
      d.next = { t0: r4(Math.min(d.t, x)), t1: r4(Math.max(d.t, x)) };
      setDraw(d.next);
      setSnapX(mark);
      papi.current.seek(x);
      return;
    }
    const dt = (e.clientX - d.x) / L.pps;
    const o = d.o;
    const isSec = d.kind.slice(0, 4) === "sec-";
    const a0 = isSec ? o.t0 : o.at;
    const len = isSec ? o.t1 - o.t0 : o.out - o.in;
    const xs = magnet ? edges(d.id, isSec) : [];
    if (d.kind === "move" || d.kind === "sec-move") {
      let at = snapF(Math.max(0, a0 + dt));
      const a = nearest(a0 + dt, xs);
      const b = nearest(a0 + dt + len, xs);
      if (a !== null && (b === null || Math.abs(a - a0 - dt) <= Math.abs(b - a0 - dt - len))) at = mark = a;
      else if (b !== null && b - len >= 0) {
        at = b - len;
        mark = b;
      }
      if (isSec) {
        at = clamp(at, 0, Math.max(0, L.dur - len));
        next = { t0: r4(at), t1: r4(at + len) };
      } else next = { at: r4(at), track: trackOf(e.clientY) };
    } else if (d.kind === "in" || d.kind === "sec-in") {
      mark = nearest(a0 + dt, xs);
      let at = mark === null ? snapF(a0 + dt) : mark;
      if (isSec) next = { t0: r4(clamp(at, 0, o.t1 - f)) };
      else {
        const others = L.clips.filter((c) => c.id !== d.id && c.track === o.track);
        const lo = Math.max(0, o.at - o.in, others.reduce((m, c) => (endOf(c) <= o.at + 1e-3 ? Math.max(m, endOf(c)) : m), 0));
        at = clamp(at, lo, o.at + len - f);
        next = { at: r4(at), in: r4(Math.max(0, o.in + at - o.at)), track: o.track };
      }
      papi.current.seek((isSec ? next.t0 : next.at) + 0.001); // the picture shows the frame you are cutting on
    } else {
      mark = nearest(a0 + len + dt, xs);
      let end = mark === null ? snapF(a0 + len + dt) : mark;
      if (isSec) next = { t1: r4(clamp(end, o.t0 + f, L.dur)) };
      else {
        const others = L.clips.filter((c) => c.id !== d.id && c.track === o.track);
        const hi = Math.min(o.at + (d.c.dur || o.out) - o.in, others.reduce((m, c) => (c.at >= o.at + len - 1e-3 ? Math.min(m, c.at) : m), Infinity));
        end = clamp(end, o.at + f, hi);
        next = { out: r4(o.in + end - o.at), track: o.track };
      }
      papi.current.seek((isSec ? next.t1 : o.at + next.out - o.in) - f + 0.001);
    }
    d.next = next;
    setSnapX(mark);
    showDrag(d, next);
  };
  const gEnd = (e) => {
    const d = g.current;
    g.current = null;
    setSnapX(null);
    setDrag(null);
    setDraw(null);
    if (!d || d.kind === "scrub") return;
    const cancel = e.type === "pointercancel";
    if (d.kind === "words") {
      if (!d.moved) return;
      dragged.current = performance.now();
      setFly(linePath, d.up.id, null);
      setFly(linePath, d.low.id, null);
      const step = !cancel && d.k !== d.a.ws.length && scripts.share(pid, d.up, d.low, d.a, d.b, d.k);
      if (step) act(step.fwd, step.back, { from: { id: d.id } });
      else bump();
      return;
    }
    if (d.kind === "sec-new") {
      if (cancel) return;
      if (d.next && d.next.t1 - d.next.t0 > 1.5 / fps) addSection(d.next.t0, d.next.t1);
      else papi.current.seek(d.tap);
      return;
    }
    if (!d.moved || !d.next) return;
    if (cancel) return showDrag(d, d.o);
    const back = Object.assign({}, d.o);
    const next = Object.assign({}, d.o, d.next);
    if (d.kind === "move") {
      const len = next.out - next.in;
      const k = freeTrack(live.current.clips, d.id, next.track, next.at, next.at + len);
      if (k < 0) {
        toast("There\u2019s no free track there. Trim or move a clip first.", "bad");
        return showDrag(d, back);
      }
      next.track = k;
    }
    if (d.c.pending) return showDrag(d, next);
    if (Object.keys(back).every((k) => same(next[k], back[k]))) return;
    const base = d.kind.slice(0, 4) === "sec-" ? secPath : clipPath;
    act([{ k: "set", base, id: d.id, data: next }], [{ k: "set", base, id: d.id, data: back }]);
  };

  // ---- sections
  const addSection = (a, b, pins) => {
    const id = uid();
    act([{ k: "add", base: secPath, id, doc: newSection(r4(a), r4(b), pins) }], [{ k: "del", base: secPath, id }]);
    setSel({ k: "sec", id });
    setMarkIn(null);
    untoast("mark");
    return id;
  };
  const moveSection = (s, a, b) => {
    const t0 = r4(clamp(Math.min(a, b), 0, dur - 1 / fps));
    const t1 = r4(clamp(Math.max(a, b), t0 + 1 / fps, dur));
    if (same(t0, s.t0) && same(t1, s.t1)) return;
    act([{ k: "set", base: secPath, id: s.id, data: { t0, t1 } }], [{ k: "set", base: secPath, id: s.id, data: { t0: s.t0, t1: s.t1 } }]);
  };
  const dropSection = (s) => {
    act([{ k: "del", base: secPath, id: s.id }], [{ k: "add", base: secPath, id: s.id, doc: plain(s) }]);
    toast("Section removed. Undo brings it back.");
  };
  const setIn = () => {
    const t = snapF(head());
    if (sel && sel.k === "sec" && dir) return t < dir.t1 && moveSection(dir, t, dir.t1);
    setMarkIn(t);
    toast("Start marked at " + fmtT(t) + ". Go to where it ends and press O.", "", "mark");
  };
  const setOut = () => {
    const t = snapF(head());
    if (sel && sel.k === "sec" && dir && markIn === null) return t > dir.t0 && moveSection(dir, dir.t0, t);
    if (markIn === null || Math.abs(t - markIn) < 1.5 / fps) return toast(markIn === null ? "Press I where the section starts, then O where it ends." : "Move the playhead to where the section ends, then press O.");
    addSection(Math.min(markIn, t), Math.max(markIn, t));
  };
  const markHere = () => {
    const t = snapF(head());
    if (markIn !== null && Math.abs(t - markIn) > 1.5 / fps) return setOut();
    const a = Math.min(t, Math.max(0, dur - 0.5));
    addSection(a, Math.min(dur, a + 2));
  };

  /* On a wide screen the card beside the timeline opens on what was just put there; on a phone it is further down, so say it. */
  const said = (where) => where && window.innerWidth < 1080 && toast("Put on " + where + ".", "", "put");

  // ---- the shelf: dragging a card onto the timeline, or adding it with +
  const putOn = useRef(null);
  putOn.current = (to, pin) => {
    const np = asPin(pin);
    if (to.k === "new") {
      addSection(to.t0, to.t1, [np]);
      return "a new section";
    }
    const d = (to.k === "line" ? allLines : secs).find((x) => x.id === to.id);
    if (!d) return "";
    setPins(to.k, d, (d.pins || []).concat(np));
    setSel({ k: to.k, id: d.id });
    return names[d.id].label;
  };
  /* A new section for a dropped card: as long as the part of the reel it holds, or two seconds. */
  const newAt = (t, pin, magnet) => {
    const m = magnet ? nearest(t, edges("", true)) : null;
    const len = isNum(pin.in) && isNum(pin.out) ? clamp(pin.out - pin.in, 0.4, 8) : 2;
    const t0 = m === null ? snapF(t) : r4(m);
    const a = clamp(t0, 0, Math.max(0, live.current.dur - 0.4));
    return { k: "new", t0: a, t1: r4(Math.min(live.current.dur, a + len)) };
  };
  const targetAt = (x, y, pin) => {
    const el = document.elementFromPoint(x, y);
    const hit = el && el.closest && el.closest("[data-drop]");
    if (hit) {
      const [k, id] = hit.getAttribute("data-drop").split(":");
      return { k, id };
    }
    const r = scroller.current && scroller.current.getBoundingClientRect();
    if (!r || x < r.left || x > r.right || y < r.top || y > r.bottom) return null;
    const L = live.current;
    const t = clamp(tOf(x), 0, L.dur);
    const l = !(el && el.closest && el.closest("[data-secs]")) && L.lines.find((q) => t >= q.t0 && t < q.t1);
    return l ? { k: "line", id: l.id } : newAt(t, pin, L.snapOn);
  };
  const shelfDown = useCallback((e, item) => {
    if (e.button || e.pointerType === "touch") return; // on a touch screen the shelf scrolls, and + adds
    const from = { x: e.clientX, y: e.clientY };
    let on = false;
    let to = null;
    const end = () => {
      window.removeEventListener("pointermove", move);
      window.removeEventListener("pointerup", up);
      window.removeEventListener("pointercancel", end);
      window.removeEventListener("keydown", esc, true);
      document.body.classList.remove("carrying");
      setHeld(null);
      if (!on) return;
      // the click that ends a drag must not open the card
      const stop = (ev) => {
        ev.stopPropagation();
        ev.preventDefault();
      };
      window.addEventListener("click", stop, { capture: true, once: true });
      setTimeout(() => window.removeEventListener("click", stop, { capture: true }), 60);
    };
    const move = (ev) => {
      if (!on) {
        if (Math.hypot(ev.clientX - from.x, ev.clientY - from.y) < 6) return;
        on = true;
        document.body.classList.add("carrying");
        setHeld({ title: item.title, pin: item.pin, x: ev.clientX, y: ev.clientY, to: null });
      }
      if (ghost.current) ghost.current.style.transform = "translate(" + ev.clientX + "px," + ev.clientY + "px)";
      const next = targetAt(ev.clientX, ev.clientY, item.pin);
      if (JSON.stringify(next) !== JSON.stringify(to)) {
        to = next;
        setHeld((h) => h && Object.assign({}, h, { to: next }));
      }
      const el = scroller.current;
      const r = el && el.getBoundingClientRect();
      if (r && ev.clientY > r.top && ev.clientY < r.bottom) {
        if (ev.clientX > r.right - 30 && ev.clientX < r.right) el.scrollLeft += 10;
        else if (ev.clientX > r.left && ev.clientX < r.left + live.current.label + 16) el.scrollLeft -= 10;
      }
    };
    const up = () => {
      end();
      if (!on || !to) return;
      said(putOn.current(to, item.pin));
    };
    const esc = (ev) => {
      if (ev.key !== "Escape") return;
      ev.stopPropagation();
      end();
    };
    window.addEventListener("pointermove", move);
    window.addEventListener("pointerup", up);
    window.addEventListener("pointercancel", end);
    window.addEventListener("keydown", esc, true);
  }, []);
  const addRef = useRef(null);
  addRef.current = (pin) => {
    if (reel && reel.change) return swapPart(pin);
    const t = head();
    const l = lines.find((x) => t >= x.t0 && t < x.t1);
    said(putOn.current(dir ? { k: sel.k, id: dir.id } : l ? { k: "line", id: l.id } : newAt(t, pin, false), pin));
  };
  const shelfAdd = useCallback((pin) => addRef.current(pin), []);

  // ---- the reel in the panel. A pin's own part can be opened there too, and swapped for another
  const openPin = (pin) => {
    if (pin.kind === "preset") return ui.openPin(pin);
    if (!byId("refs", pin.refId)) return;
    papi.current.pause();
    setTab("refs");
    setReel({ rid: pin.refId, range: isNum(pin.in) && isNum(pin.out) ? { in: pin.in, out: pin.out } : null, change: { k: sel.k, id: dir.id, pin: pin.id }, key: pin.id });
  };
  const swapPart = (np) => {
    const c = reel.change;
    const d = (c.k === "line" ? lines : secs).find((x) => x.id === c.id);
    setReel(null);
    if (!d) return;
    setPins(c.k, d, (d.pins || []).map((x) => (x.id === c.pin ? retrim(x, np) : x)));
    setSel({ k: c.k, id: d.id });
  };
  useEffect(() => ui.setReel(reel && tab === "refs" ? { rid: reel.rid, range: reel.range } : null), [reel, tab]);
  useEffect(() => () => ui.setReel(null), []);
  const reelPlays = useCallback(() => papi.current.pause(), []);
  useEffect(() => {
    if (playing && cutApi.current) cutApi.current.pause(); // one thing plays at a time
  }, [playing]);

  // ---- layers: a whole track, or one clip, switched off is still there but neither seen nor heard, so what lies under it shows
  const flipLayer = (k) => {
    const off = !layerOff(layers, k);
    actions.patchProject(pid, { layers: Object.assign({}, layers, { [k]: { off } }) });
  };
  const flipClip = (c) => {
    if (!c || c.pending) return toast("Pick a clip first, then V switches it off or on.");
    change(c, { off: !c.off });
    if (c.off && layerOff(layers, c.track)) toast("The clip is on, but its layer is off. The eye beside Video " + (c.track + 1) + " switches the layer on.");
  };

  // ---- what plays before the voice (a cold open): when it gets shorter or longer, the whole film behind it can follow
  const restOf = (c) => {
    if (!c || c.pending || !vo) return null;
    const e = endOf(c);
    const v = voAt(vo);
    const half = 0.5 / fps;
    if (v > c.at + half && v < e - half) return { from: v, by: r4(e - v) };
    if (v < e + half || clips.some((x) => x.id !== c.id && activeAt(x, e + half))) return null;
    const next = Math.min.apply(null, clips.filter((x) => x.id !== c.id && x.at > e + half).map((x) => x.at).concat(v));
    return { from: next, by: r4(e - next) };
  };
  const moveRest = (c) => {
    const r = restOf(c);
    if (!r) return;
    const from = r.from - 1e-3;
    const by = (x) => r4(x + r.by);
    const fwd = [];
    const back = [];
    const set = (base, id, now2, was) => {
      fwd.push({ k: "set", base, id, data: now2 });
      back.push({ k: "set", base, id, data: was });
    };
    clips.filter((x) => x.id !== c.id && !x.pending && x.at >= from).forEach((x) => set(clipPath, x.id, { at: by(x.at) }, { at: x.at }));
    allLines.filter((l) => isNum(l.t0) && l.t0 >= from).forEach((l) => {
      const wt = Array.isArray(l.wt) && { wt: l.wt.map((x) => (isNum(x) ? by(x) : x)) };
      set(linePath, l.id, Object.assign({ t0: by(l.t0), t1: by(l.t1) }, wt), Object.assign({ t0: l.t0, t1: l.t1 }, wt && { wt: l.wt }));
    });
    secs.filter((s) => s.t0 >= from).forEach((s) => set(secPath, s.id, { t0: by(s.t0), t1: by(s.t1) }, { t0: s.t0, t1: s.t1 }));
    set("projects", pid, { vo: Object.assign({}, p.vo, { at: by(voAt(vo)) }) }, { vo: Object.assign({}, p.vo, { at: voAt(vo) }) });
    act(fwd, back);
    toast("The voice, the script and " + plural(fwd.filter((o) => o.base === clipPath).length, "clip") + " moved " + Math.abs(r.by).toFixed(2) + " s " + (r.by < 0 ? "earlier" : "later") + " together. Undo puts them back.");
  };
  const rest = restOf(cur);

  // ---- the edits to clips with a button or a key
  const splitAt = () => {
    const t = snapF(head());
    if (dir && sel.k === "line") return cutLineAt(dir, t);
    const c = cur && activeAt(cur, t) ? cur : topAt(clips, t);
    const l = !c && lines.find((x) => t > x.t0 && t < x.t1);
    if (l) return cutLineAt(l, t);
    if (!c || c.pending || t - c.at < 0.9 / fps || endOf(c) - t < 0.9 / fps) {
      toast("Put the playhead inside a clip or a line of the script to split it.");
      return;
    }
    const mid = r4(c.in + t - c.at);
    const id = uid();
    const doc = Object.assign(plain(c), { at: t, in: mid, addedAt: now() });
    act(
      [
        { k: "set", base: clipPath, id: c.id, data: { out: mid } },
        { k: "add", base: clipPath, id, doc },
      ],
      [
        { k: "del", base: clipPath, id },
        { k: "set", base: clipPath, id: c.id, data: { out: c.out } },
      ],
    );
    setSel({ k: "clip", id });
  };
  const remove = (c) => {
    if (!c || c.pending) return;
    act([{ k: "del", base: clipPath, id: c.id }], [{ k: "add", base: clipPath, id: c.id, doc: plain(c) }]);
    toast((c.name || "The clip") + " is off the timeline. Undo brings it back.");
  };
  const copyClip = (c) => {
    const at = endOf(c);
    const track = freeTrack(clips, "", c.track, at, at + lenOf(c));
    if (track < 0) return toast("There\u2019s no free track after it.", "bad");
    const id = uid();
    act([{ k: "add", base: clipPath, id, doc: Object.assign(plain(c), { at: r4(at), track, addedAt: now() }) }], [{ k: "del", base: clipPath, id }]);
    setSel({ k: "clip", id });
  };
  const moveTo = (c, at) => {
    const a = r4(Math.max(0, at));
    const track = freeTrack(clips, c.id, c.track, a, a + lenOf(c));
    if (track < 0) return toast("There\u2019s no free track there.", "bad");
    change(c, { at: a, track });
  };
  /* The black at a moment, or the next stretch of it. */
  const blackFrom = (t) => {
    let x = t;
    covered(clips).forEach((r) => {
      if (x >= r[0] - 1e-3 && x < r[1] - 1e-3) x = r[1];
    });
    return x;
  };

  // ---- adding clips
  const readFile = async (f) => {
    if (!/^video\//.test(f.type) && !/\.(mp4|m4v|mov|webm)$/i.test(f.name)) {
      toast(f.name + " isn\u2019t a video. Add MP4, MOV or WebM.", "bad");
      return null;
    }
    if (f.size > 32 * 1024 * 1024) {
      toast(f.name + " is " + Math.round(f.size / 1048576) + " MB and the board takes up to 32 MB. Export it smaller (1080p at about 10 Mbps), or give it to Claude in the chat.", "bad");
      return null;
    }
    const info = await probeClip(f);
    if (!info.w || !info.dur) {
      URL.revokeObjectURL(info.url);
      toast("This browser can\u2019t play " + f.name + ". Export it as H.264 MP4 and add it again.", "bad");
      return null;
    }
    return info;
  };
  const store = async (f, info) => {
    const video = await upload(f, /webm$/i.test(f.name) || f.type === "video/webm" ? "video/webm" : "video/mp4");
    S.urls[video] = info.url; // it is already here: no need to download it back
    const pic = async (b) => {
      if (!b) return null;
      try {
        return await upload(b, "image/jpeg");
      } catch (e) {
        return null;
      }
    };
    return { video, poster: await pic(info.posterBlob), strip: await pic(info.stripBlob), dur: info.dur, w: info.w, h: info.h, fps };
  };
  const addFiles = async (files, atX, trackX) => {
    let at = isNum(atX) ? snapF(Math.max(0, atX)) : snapF(blackFrom(head()));
    for (const f of files) {
      const info = await readFile(f);
      if (!info) continue;
      const id = uid();
      const len = info.dur;
      const track = Math.max(0, freeTrack(live.current.clips, id, isNum(trackX) ? trackX : 0, at, at + len));
      const doc = { name: f.name.replace(/\.[^.]+$/, "").slice(0, 80), at: r4(at), in: 0, out: len, dur: len, fps, w: info.w, h: info.h, track, sound: false, vol: 1, fit: "fit", ver: "v1", by: "user", addedAt: now() };
      const shown = Object.assign({ id, local: info.url, pending: true }, doc);
      live.current.clips = live.current.clips.concat(shown);
      setPend((xs) => xs.concat(shown));
      setSel({ k: "clip", id });
      at = r4(at + len);
      try {
        const media = await store(f, info);
        const moved = live.current.clips.find((x) => x.id === id); // it may have been moved or trimmed while it uploaded
        const full = Object.assign({}, moved ? plain(moved) : doc, media);
        act([{ k: "add", base: clipPath, id, doc: full }], [{ k: "del", base: clipPath, id }]);
        toast(doc.name + " is on the timeline. Its own sound is off, so the voiceover stays clear.");
      } catch (e) {
        toast(uploadMessage(e), "bad");
      }
      setPend((xs) => xs.filter((x) => x.id !== id));
    }
  };
  const replaceWith = async (was, f) => {
    const info = await readFile(f);
    if (!info) return;
    toast("Uploading the new version\u2026", "", "ver");
    try {
      const media = await store(f, info);
      const c = live.current.clips.find((x) => x.id === was.id);
      if (!c) return untoast("ver"); // taken off the timeline while it uploaded
      const old = (c.versions || []).length ? c.versions : [{ ver: c.ver || "v1", video: c.video, poster: c.poster || null, strip: c.strip || null, dur: c.dur, fps: c.fps || fps, w: c.w, h: c.h }];
      const nums = old.map((v) => parseInt(String(v.ver).replace(/\D/g, ""), 10) || 0);
      const ver = "v" + (Math.max.apply(null, nums) + 1);
      const versions = old.concat(Object.assign({ ver, note: "Your upload" }, media));
      const a = Math.min(c.in, Math.max(0, media.dur - 1 / fps));
      const whole = c.in < 0.02 && Math.abs(c.out - c.dur) < 0.05;
      change(c, Object.assign({ ver, versions, in: a, out: r4(whole ? media.dur : Math.min(media.dur, a + lenOf(c))) }, media));
      toast((c.name || "The clip") + " now shows " + ver + ". The version before it is kept.", "", "ver");
    } catch (e) {
      toast(uploadMessage(e), "bad");
    }
  };
  const showVersion = (c, ver) => {
    const v = (c.versions || []).find((x) => x.ver === ver);
    if (!v) return;
    const whole = c.in < 0.02 && Math.abs(c.out - c.dur) < 0.05;
    const a = Math.min(c.in, Math.max(0, v.dur - 1 / fps));
    change(c, { ver, video: v.video, poster: v.poster || null, strip: v.strip || null, dur: v.dur, fps: v.fps || fps, w: v.w, h: v.h, in: a, out: r4(whole ? v.dur : Math.min(v.dur, a + lenOf(c))) });
  };

  // ---- keys
  const keys = useRef(null);
  keys.current = (e) => {
    const el = e.target;
    const tag = el.tagName;
    if (tag === "INPUT" || tag === "SELECT" || tag === "TEXTAREA" || el.isContentEditable || overlayStack.length) return;
    if (el.closest && el.closest(".own-keys")) return; // the reel in the panel has the keys while it is in use
    const k = e.key.length === 1 ? e.key.toLowerCase() : e.key;
    const cmd = e.metaKey || e.ctrlKey;
    const go = (f) => {
      e.preventDefault();
      f();
    };
    if (cmd && k === "z") return go(e.shiftKey ? redo : undo);
    if (cmd && k === "y") return go(redo);
    if (cmd) return;
    if (k === " " && tag === "BUTTON") return;
    if (k === " " || k === "k") return go(() => papi.current.toggle());
    if (e.altKey && (k === "ArrowLeft" || k === "ArrowRight")) {
      const by = (k === "ArrowLeft" ? -1 : 1) / fps;
      if (cur) return go(() => moveTo(cur, snapF(cur.at) + by));
      if (dir && sel.k === "sec") return go(() => dir.t0 + by >= 0 && moveSection(dir, dir.t0 + by, dir.t1 + by));
      return;
    }
    if (k === "ArrowLeft") return go(() => papi.current.step(e.shiftKey ? -10 : -1));
    if (k === "ArrowRight") return go(() => papi.current.step(e.shiftKey ? 10 : 1));
    if (k === "Home") return go(() => papi.current.seek(0));
    if (k === "End") return go(() => papi.current.seek(dur));
    if (k === "s") return go(splitAt);
    if (k === "i") return go(setIn);
    if (k === "o") return go(setOut);
    if (k === "n") return go(noteHere);
    if (k === "v") return go(() => flipClip(cur));
    if (k === "Delete" || k === "Backspace") {
      if (cur) return go(() => remove(cur));
      if (dir) return go(() => (sel.k === "sec" ? dropSection(dir) : dropLine(dir)));
    }
    if (k === "Enter" && dir && sel.k === "line" && tag !== "BUTTON") return go(() => onWrite(dir));
    if (k === "+" || k === "=") return go(() => zoomTo(pps * 1.4));
    if (k === "-") return go(() => zoomTo(pps / 1.4));
    if (k === "Escape" && !held) return go(() => (setSel(null), setMarkIn(null), setWriting(null)));
  };
  useEffect(() => {
    const f = (e) => keys.current(e);
    document.addEventListener("keydown", f);
    return () => document.removeEventListener("keydown", f);
  }, []);

  // ---- the ruler
  const step = [0.1, 0.2, 0.5, 1, 2, 5, 10, 15, 30, 60].find((s) => s * pps >= 58) || 60;
  const ticks = useMemo(() => {
    const out = [];
    for (let i = 0; i * step <= dur + 0.001; i++) out.push(i * step);
    return out;
  }, [step, dur]);
  if (!p) return null;
  const tickName = (t) => {
    const s = t % 60;
    return Math.floor(t / 60) + ":" + (step < 1 ? (s < 10 ? "0" : "") + s.toFixed(1) : String(Math.round(s)).padStart(2, "0"));
  };
  const seen = covered(clips).reduce((m, r) => m + Math.min(dur, r[1]) - r[0], 0);
  const busy = !ready(clipPath);
  const files = (e) => Array.from((e.dataTransfer && e.dataTransfer.types) || []).includes("Files");
  const voSet = (data) => actions.patchProject(pid, { vo: data });
  const to = held && held.to;
  const cutting = tab === "refs" && reel && !!byId("refs", reel.rid);
  const overId = to && to.k !== "new" ? to.id : null;
  const waitingOn = allLines.concat(secs).filter((d) => ["planned", "changes"].includes(lineState(d)));
  const sendNotes = () =>
    sendToClaude(
      { action: "fix_notes", project: pid, cut: "timeline", label: "Fix " + plural(nt.open.length, "note") + " on the timeline of \u201C" + p.name + "\u201D" },
      "fix the " + plural(nt.open.length, "open note") + ' on the timeline of the project "' + p.name + '" (project ' + pid + "). Read the notes, their drawings and pins from the board with the cut-room skill, put each fixed part back on its clip as the next version and reply under each note.",
    );
  const sendDirected = () =>
    sendToClaude(
      { action: "build_open", project: pid, label: "Build " + plural(waitingOn.length, "directed part") + " of \u201C" + p.name + "\u201D" },
      "build what I directed in the project \"" + p.name + "\" (project " + pid + "): " + waitingOn.map((d) => names[d.id].label).join(", ") + ". Read the pins and directions of those lines and sections from the board with the cut-room skill, and put each finished part on the timeline.",
    );
  const sendItems = [
    { icon: "note", label: nt.open.length ? "Send " + plural(nt.open.length, "open note") : "No open notes", hint: "Claude changes those parts and replies under each note", disabled: !nt.open.length, onClick: sendNotes },
    { icon: "send", label: waitingOn.length ? "Build " + (waitingOn.length === 1 ? "the part" : "the " + waitingOn.length + " parts") + " you directed" : "Nothing directed yet", hint: waitingOn.length ? waitingOn.slice(0, 8).map((d) => names[d.id].label).join(", ") + (waitingOn.length > 8 ? " and more" : "") : "Put a preset, a reference or words on a line first", disabled: !waitingOn.length, onClick: sendDirected },
    "-",
    { icon: "copy", label: "Copy the plan as text", hint: "Every line and section with what is on it", onClick: () => copyText(planText(p, allLines, secs), "Plan copied.") },
  ];
  const edited = writing && lines.find((l) => l.id === writing);
  const list = sel && sel.k === "sec" ? secs : lines;
  const at = dir ? list.findIndex((d) => d.id === dir.id) : -1;
  const jump = (n) => (list[at + n] ? () => pick(sel.k, list[at + n].id) : null);
  const vidTypes = "video/mp4,video/quicktime,video/webm,.mp4,.mov,.m4v,.webm";
  return html`<main
    className="wrap page tl-page"
    onClickCapture=${(e) => {
      // after a mouse click the space bar should play, not press the same button again
      const b = e.detail > 0 && e.target.closest && e.target.closest("button");
      const own = b && b.closest(".own-keys .player");
      if (b && !b.getAttribute("aria-haspopup")) setTimeout(() => document.activeElement === b && (own ? own.focus({ preventScroll: true }) : b.blur()), 0);
    }}
    onDragOver=${(e) => {
      if (files(e)) e.preventDefault();
    }}
    onDrop=${(e) => {
      if (!files(e)) return;
      e.preventDefault();
      setDropping(false);
      const vids = Array.from(e.dataTransfer.files).filter((f) => /^video\//.test(f.type) || /\.(mp4|m4v|mov|webm)$/i.test(f.name));
      if (vids.length) addFiles(vids);
    }}
  >
    <div className="tl-main">
      <div className="page-head">
        <div className="grow">
          <h1 className="page-title">${p.name || "Timeline"}</h1>
          <p className="page-sub">
            ${clips.length
              ? dur - seen < 0.1
                ? plural(clips.length, "clip") + ", " + fmtDur(dur) + ". Every moment has a picture."
                : plural(clips.length, "clip") + " cover " + fmtDur(seen) + " of " + fmtDur(dur) + ". The rest is black" + (vo ? " under the voiceover." : ".")
              : vo
                ? "The voiceover plays over black until you or Claude add a part."
                : "Add clips and place them where they belong. Give Claude the voiceover in the chat and it goes under them."}
          </p>
        </div>
        <${FileButton} className="btn" accept=${vidTypes} multiple onFiles=${(fs) => addFiles(fs)} disabled=${!S.assets}><${Icon} name="upload" />Add clips<//>
        <${Menu} label="Send to Claude" primary items=${sendItems} />
      </div>

      <div className="player tl-player">
        <${Stage} clips=${clips} vo=${vo} dur=${dur} fps=${fps} format=${p.format} apiRef=${papi} onTime=${onTime} onState=${setPlaying} overlay=${nt.overlay} />
        <div className="transport">
          <button className="tbtn" onClick=${() => papi.current.toggle()} aria-label=${playing ? "Pause" : "Play"}><${Icon} name=${playing ? "pause" : "play"} /></button>
          <button className="tbtn" onClick=${() => papi.current.step(-1)} aria-label="Back one frame"><${Icon} name="prev" /></button>
          <button className="tbtn" onClick=${() => papi.current.step(1)} aria-label="Forward one frame"><${Icon} name="next" /></button>
          <span className="tc"><span ref=${tcEl}>0:00.00  f0</span> <small>/ ${fmtT(dur)}</small></span>
          <button className="tbtn mark" onClick=${noteHere} title="Leave a note at this moment (N)"><${Icon} name="note" size="14" />Note here</button>
          <span className="sp"></span>
          <select
            value=${String(speed)}
            onChange=${(e) => {
              const x = parseFloat(e.target.value);
              setSpeed(x);
              papi.current.speed(x);
            }}
            aria-label="Playback speed"
          >
            <option value="0.25">0.25\u00d7</option>
            <option value="0.5">0.5\u00d7</option>
            <option value="1">1\u00d7</option>
          </select>
          <select value=${p.format || "16:9"} onChange=${(e) => actions.patchProject(pid, { format: e.target.value })} aria-label="Frame shape">
            ${["16:9", "9:16", "1:1", "4:5", "4:3"].map((f) => html`<option key=${f} value=${f}>${f}</option>`)}
          </select>
        </div>
      </div>

      <section className="tl" aria-label="Timeline">
        <div className="tl-tools">
          <button className="tbtn" onClick=${() => undo()} disabled=${!hist.current.undo.length} title="Undo (Ctrl or Cmd + Z)">Undo</button>
          <button className="tbtn" onClick=${() => redo()} disabled=${!hist.current.redo.length} title="Redo (Shift + Ctrl or Cmd + Z)">Redo</button>
          <span className="div"></span>
          <button className="tbtn" onClick=${markHere} title="Mark a section at the playhead, to put a preset or a direction on it (I marks its start, O its end)"><${Icon} name="flag" size="14" />Section</button>
          <button className="tbtn" onClick=${splitAt} title="Split the clip, or the line of the script you picked, at the playhead (S)"><${Icon} name="cut" size="14" />Split</button>
          <button className="tbtn" onClick=${() => (cur ? remove(cur) : sel.k === "sec" ? dropSection(dir) : dropLine(dir))} disabled=${!(cur && !cur.pending) && !dir} title="Take what you picked off the timeline: a clip, a section or a line of the script (Delete)"><${Icon} name="trash" size="14" />Remove</button>
          <button className=${cx("tbtn", snapOn && "on")} aria-pressed=${snapOn} onClick=${() => setSnapOn(!snapOn)} title="Edges catch on clips, lines, words and the playhead. Hold Alt to switch it off for one drag.">Snap</button>
          <span className="sp"></span>
          <button className="tbtn" onClick=${() => zoomTo(pps / 1.5)} aria-label="Zoom out" title="Zoom out (-)"><${Icon} name="minus" size="14" /></button>
          <input
            type="range"
            min="0"
            max="100"
            value=${Math.round((Math.log(pps / fitPps) / Math.log(260 / fitPps)) * 100) || 0}
            onChange=${(e) => zoomTo(fitPps * Math.pow(260 / fitPps, e.target.value / 100))}
            aria-label="Zoom"
          />
          <button className="tbtn" onClick=${() => zoomTo(pps * 1.5)} aria-label="Zoom in" title="Zoom in (+)"><${Icon} name="plus" size="14" /></button>
          <button className="tbtn" onClick=${() => setZoom(null)} title="Show the whole film">Fit</button>
        </div>
        <div
          className=${cx("tl-scroll", dropping && "dropping")}
          ref=${scroller}
          onDragOver=${(e) => {
            if (!files(e)) return;
            e.preventDefault();
            e.dataTransfer.dropEffect = "copy";
            setDropping(true);
            setSnapX(snapF(Math.max(0, tOf(e.clientX))));
          }}
          onDragLeave=${(e) => {
            if (!e.currentTarget.contains(e.relatedTarget)) {
              setDropping(false);
              setSnapX(null);
            }
          }}
          onDrop=${(e) => {
            if (!files(e)) return;
            e.preventDefault();
            e.stopPropagation();
            setDropping(false);
            setSnapX(null);
            addFiles(Array.from(e.dataTransfer.files), tOf(e.clientX), trackOf(e.clientY));
          }}
        >
          <div className="tl-body" style=${{ width: label + span, "--lab": label + "px" }} onPointerDown=${laneDown} onPointerMove=${gMove} onPointerUp=${gEnd} onPointerCancel=${gEnd}>
            <div className="tl-row ruler">
              <span className="lab" style=${{ width: label }}></span>
              <div className="lane">
                ${ticks.map((t) => html`<span key=${t} className="tick" style=${{ left: t * pps }}>${tickName(t)}</span>`)}
                ${markIn !== null && html`<span className="tl-in" style=${{ left: markIn * pps }}></span>`}
                ${nt.markers.map(
                  (m) =>
                    html`<button
                      key=${m.id}
                      className=${cx("mk", m.done && "done", nt.active === m.id && "active")}
                      style=${{ left: m.t * pps }}
                      aria-label=${"Note at " + fmtT(m.t)}
                      onClick=${() => {
                        papi.current.seek(m.t);
                        nt.setActive(m.id);
                        setTab("notes");
                      }}
                    ></button>`,
                )}
              </div>
            </div>
            ${allLines.length > 0 &&
            html`<div className="tl-row script">
              <span className="lab" style=${{ width: label }}>${label > 60 ? "Script" : "L"}</span>
              <div className="lane">
                ${lines.map((l, i) => html`<${LineBlock} key=${l.id} l=${l} label=${names[l.id].label} pps=${pps} on=${nt.now >= l.t0 - 0.02 && nt.now < l.t1 - 0.02} sel=${!!sel && sel.id === l.id} over=${overId === l.id} first=${i === 0} last=${i === lines.length - 1} dragging=${drag === l.id} onPick=${onLine} onWrite=${onWrite} onEdge=${onLineEdge} />`)}
                ${edited &&
                html`<${LineEditor} pid=${pid} l=${edited} label=${names[edited.id].label} x=${clamp(edited.t0 * pps - 1, 0, Math.max(0, span - 330))} width=${clamp((edited.t1 - edited.t0) * pps + 2, 330, 560)} now=${nt.now} onCaret=${onCaret} onMark=${(a, b) => addSection(snapF(a), snapF(b))} onClose=${closeEditor} />`}
                ${!lines.length && html`<span className="empty-lane">The script has no times yet. Give Claude the voiceover and each line lands where it is spoken.</span>`}
              </div>
            </div>`}
            <div className="tl-row secs" style=${{ height: names.rows * SEC_H + 8 }}>
              <span className="lab" style=${{ width: label }}>${label > 60 ? "Sections" : "S"}</span>
              <div className="lane" data-secs="1">
                ${secs.map((s) => html`<${SecBar} key=${s.id} s=${s} label=${names[s.id].label} row=${names[s.id].row} pps=${pps} sel=${!!sel && sel.id === s.id} over=${overId === s.id} dragging=${drag === s.id} onDown=${onItemDown} onPick=${pick} />`)}
                ${(draw || (to && to.k === "new")) && html`<span className="sec ghost" style=${{ left: (draw || to).t0 * pps, width: Math.max(3, ((draw || to).t1 - (draw || to).t0) * pps), top: 4 }}></span>`}
                ${!secs.length && !draw && !to && html`<span className="empty-lane">${w < 560 ? "Section marks from here to there" : "Drag here to mark from one moment to another, then put a preset, a reference or a direction on it"}</span>`}
              </div>
            </div>
            <div className="tl-lanes" ref=${lanes}>
              ${Array.from({ length: nLanes }, (_, i) => nLanes - 1 - i).map(
                (k) =>
                  html`<div className="tl-row video" key=${k} style=${{ height: LANE_H }}>
                    <span className="lab" style=${{ width: label }}>
                      ${label > 60 ? "Video " + (k + 1) : clips.some((c) => c.track === k) ? "" : "V" + (k + 1)}
                      ${clips.some((c) => c.track === k) && html`<button className=${cx("tbtn", !layerOff(layers, k) && "on")} onClick=${() => flipLayer(k)} aria-pressed=${!layerOff(layers, k)} aria-label=${"Layer Video " + (k + 1)} title=${layerOff(layers, k) ? "Video " + (k + 1) + " is off. Click to show it again." : "Click to switch Video " + (k + 1) + " off and see what is under it"}><${Icon} name=${layerOff(layers, k) ? "eyeoff" : "eye"} size="15" /></button>`}
                    </span>
                    <div className=${cx("lane", layerOff(layers, k) && "dark")}>
                      ${clips.filter((c) => c.track === k).map((c) => html`<${ClipBar} key=${c.id} c=${c} pps=${pps} sel=${!!sel && sel.id === c.id} dragging=${drag === c.id} onDown=${onItemDown} onFocus=${onClipFocus} />`)}
                      ${k === 0 && !clips.length && !busy && html`<span className="empty-lane">Drop a video here, or use Add clips</span>`}
                    </div>
                  </div>`,
              )}
            </div>
            ${vo &&
            html`<div className="tl-row voice">
              <span className="lab" style=${{ width: label }}>
                ${label > 60 ? "Voice" : ""}
                <button className=${cx("tbtn", !vo.muted && "on")} onClick=${() => voSet({ muted: !vo.muted })} aria-pressed=${!vo.muted} aria-label=${vo.muted ? "Turn the voiceover on" : "Turn the voiceover off"}><${Icon} name=${vo.muted ? "mute" : "vol"} size="14" /></button>
              </span>
              <div className="lane"><div style=${{ marginLeft: voAt(vo) * pps, width: vo.dur * pps, height: "100%" }}><${Wave} vo=${vo} /></div></div>
            </div>`}
            <span className="tl-head" style=${{ left: label }}><span ref=${headEl}></span></span>
            ${snapX !== null && html`<span className="tl-snap" style=${{ left: label + snapX * pps }}></span>`}
          </div>
        </div>
        ${cur
          ? html`<div className="tl-clipbar" key=${cur.id}>
              <${Field} className="tcin name" value=${cur.name || ""} placeholder="Name this clip" ariaLabel="Clip name" onCommit=${(v) => change(cur, { name: v })} />
              <${Sec} id="c-at" label="Starts" value=${cur.at} onCommit=${(x) => moveTo(cur, x)} />
              <${Sec} id="c-in" label="From" value=${cur.in} onCommit=${(x) => change(cur, { in: r4(clamp(x, 0, cur.out - 1 / fps)) })} />
              <${Sec} id="c-out" label="To" value=${cur.out} onCommit=${(x) => change(cur, { out: r4(clamp(x, cur.in + 1 / fps, cur.dur || x)) })} />
              <span className="len">${lenOf(cur).toFixed(2)} s</span>
              ${!cur.pending && html`<button className=${cx("tbtn", !cur.off && "on")} aria-pressed=${!cur.off} onClick=${() => flipClip(cur)} title="Switch this clip off to see what is under it, and on again (V)"><${Icon} name=${cur.off ? "eyeoff" : "eye"} size="14" />${cur.off ? "Clip off" : "Clip on"}</button>`}
              <button className=${cx("tbtn", cur.sound && "on")} aria-pressed=${!!cur.sound} onClick=${() => change(cur, { sound: !cur.sound })}><${Icon} name=${cur.sound ? "vol" : "mute"} size="14" />${cur.sound ? "Clip sound on" : "Clip sound off"}</button>
              ${cur.sound && html`<input type="range" min="0" max="100" value=${Math.round((isNum(cur.vol) ? cur.vol : 1) * 100)} aria-label="Clip volume" onChange=${(e) => showDrag({ kind: "move", id: cur.id, c: cur }, { vol: e.target.value / 100 })} onPointerUp=${(e) => change(cur, { vol: e.target.value / 100 })} onKeyUp=${(e) => change(cur, { vol: e.target.value / 100 })} />`}
              <button className="tbtn" onClick=${() => change(cur, { fit: cur.fit === "fill" ? "fit" : "fill" })} title="Fit shows the whole clip. Fill crops it to the frame.">${cur.fit === "fill" ? "Filling the frame" : "Whole clip shown"}</button>
              ${(cur.versions || []).length > 1 && html`<select value=${cur.ver} aria-label="Version" onChange=${(e) => showVersion(cur, e.target.value)}>${cur.versions.map((v) => html`<option key=${v.ver} value=${v.ver}>${v.ver}</option>`)}</select>`}
              ${rest && html`<button className="tbtn on" onClick=${() => moveRest(cur)} title=${rest.by < 0 ? "Pull the voice, the script and every clip after it up to its end" : "Push the voice, the script and every clip after it to its end"}><${Icon} name=${rest.by < 0 ? "back" : "godown"} size="14" />${rest.by < 0 ? "Close the gap" : "Make room"} (${Math.abs(rest.by).toFixed(2)} s)</button>`}
              <span className="sp"></span>
              ${!cur.pending && html`<${FileButton} className="tbtn" accept=${vidTypes} onFiles=${(fs) => replaceWith(cur, fs[0])} disabled=${!S.assets}><${Icon} name="upload" size="14" />Replace<//>`}
              ${!cur.pending && html`<button className="tbtn" onClick=${() => copyClip(cur)} title="Duplicate" aria-label="Duplicate this clip"><${Icon} name="copy" size="14" /></button>`}
            </div>`
          : html`<div className="tl-clipbar hint">${dir && sel.k === "line" ? (w < 560 ? "Tap in the words below to edit this line. Enter there puts the rest on a line of its own." : "Double-click the block to edit its words. S splits it at the playhead, dragging its edge moves words to the line beside it, and Delete takes it out.") : w < 560 ? "Tap a clip to pick it, then drag it to move it, or its edges to trim it. Tap a line to direct it." : "Drag a clip to move it, or its edges to trim it. Space plays, the arrow keys step a frame, S splits, V switches a clip off or on, I and O mark a section, N leaves a note, and Ctrl or Cmd with the scroll wheel zooms. The eye beside a track switches the whole layer."}</div>`}
      </section>
    </div>

    <aside className="tl-side">
      ${dir &&
      !cutting &&
      html`<${DirectCard}
        key=${dir.id}
        pid=${pid}
        path=${baseOf(sel.k)}
        doc=${dir}
        isSection=${sel.k === "sec"}
        label=${dirLabel}
        said=${sel.k === "sec" ? saidIn(lines, dir.t0, dir.t1) : ""}
        now=${nt.now}
        patch=${(data) => {
          runOps([{ k: "set", base: baseOf(sel.k), id: dir.id, data }]);
          touchProject(pid);
        }}
        setPins=${(pins) => setPins(sel.k, dir, pins)}
        setRange=${(a, b) => moveSection(dir, a, b)}
        onOpenPin=${openPin}
        onTrim=${openPin}
        onCaret=${onCaret}
        onMark=${(a, b) => addSection(snapF(a), snapF(b))}
        onPlay=${() => papi.current.playPart(dir.t0, dir.t1)}
        onPrev=${jump(-1)}
        onNext=${jump(1)}
        onClose=${() => setSel(null)}
        onDelete=${() => (sel.k === "sec" ? dropSection(dir) : dropLine(dir))}
        onBuild=${() => askBuild(p, sel.k === "line" ? "line" : "section", dir, dirLabel)}
      />`}
      <${Shelf} ui=${ui} tab=${tab} setTab=${setTab} target=${cutting && reel.change ? (names[reel.change.id] || {}).label || "" : dirLabel} reel=${reel} setReel=${setReel} onDown=${shelfDown} onAdd=${shelfAdd} notes=${tab === "notes" ? nt.panel : null} openNotes=${nt.open.length} cutApi=${cutApi} onPlaying=${reelPlays} />
      ${cutting &&
      !reel.change &&
      allLines.length > 0 &&
      html`<section className="cut-script" aria-label="The script">
        <p className="hint">Press Enter in the words to split a line.</p>
        <${ScriptList}
          pid=${pid}
          where="list"
          picked=${dir && sel.k === "line" ? dir.id : ""}
          now=${nt.now}
          onPick=${(l) => pick("line", l.id)}
          onPut=${(l) => said(putOn.current({ k: "line", id: l.id }, partPin(byId("refs", reel.rid), reel.range)))}
          putLabel="Put this part on"
          onCaret=${onCaret}
          onMark=${(a, b) => addSection(snapF(a), snapF(b))}
        />
      </section>`}
    </aside>
    ${held &&
    html`<div className=${cx("tl-ghost", to && "on")} ref=${ghost} style=${{ transform: "translate(" + held.x + "px," + held.y + "px)" }} aria-hidden="true">
      <${PinThumb} pin=${held.pin} />
      <span><b>${held.title}</b><small>${!to ? "Drop it on the timeline" : to.k === "new" ? "New section, " + fmtRange(to.t0, to.t1) : "Put on " + names[to.id].label}</small></span>
    </div>`}
  </main>`;
}
