/* Cut room: review. Play a cut, stop where something is off, and leave a note at that moment: typed or spoken,
   with a drawing on the frame, a pasted picture, or a reference or preset pinned to it. Claude answers under each
   note with the next version. Every version stays. */
const packStroke = (pts) => ({ p: pts.reduce((a, q) => a.concat([Math.round(q[0] * 1000) / 1000, Math.round(q[1] * 1000) / 1000]), []) });
function strokePoints(s) {
  const out = [];
  const p = (s && s.p) || [];
  for (let i = 0; i + 1 < p.length; i += 2) out.push((p[i] * 1000).toFixed(1) + "," + (p[i + 1] * 1000).toFixed(1));
  return out.join(" ");
}
/* The layer over the picture: shows strokes, and takes new ones while `active`. */
function DrawLayer({ strokes, onStroke, active }) {
  const el = useRef(null);
  const cur = useRef(null);
  const [live, setLive] = useState(null);
  const at = (e) => {
    const r = el.current.getBoundingClientRect();
    return [clamp((e.clientX - r.left) / Math.max(1, r.width), 0, 1), clamp((e.clientY - r.top) / Math.max(1, r.height), 0, 1)];
  };
  const down = (e) => {
    if (!active) return;
    e.preventDefault();
    try {
      el.current.setPointerCapture(e.pointerId);
    } catch (x) {}
    cur.current = [at(e)];
    setLive(packStroke(cur.current));
  };
  const move = (e) => {
    if (!cur.current) return;
    cur.current.push(at(e));
    setLive(packStroke(cur.current));
  };
  const up = () => {
    if (cur.current && cur.current.length > 1) onStroke(packStroke(cur.current));
    cur.current = null;
    setLive(null);
  };
  const all = (strokes || []).concat(live ? [live] : []);
  return html`<svg
    ref=${el}
    className=${cx("draw", active && "on")}
    viewBox="0 0 1000 1000"
    preserveAspectRatio="none"
    onPointerDown=${down}
    onPointerMove=${move}
    onPointerUp=${up}
    onPointerCancel=${up}
    aria-hidden="true"
  >
    ${all.map((s, i) => html`<polyline key=${i} points=${strokePoints(s)} fill="none" stroke="#f0c541" strokeWidth="4" strokeLinecap="round" strokeLinejoin="round" vectorEffect="non-scaling-stroke" />`)}
  </svg>`;
}
/* The paused frame with the drawing on it, as a JPEG, so the note carries what was pointed at. */
function frameWithDrawing(videoEl, strokes) {
  return new Promise((resolve) => {
    try {
      const w = videoEl.videoWidth || videoEl.width;
      const h = videoEl.videoHeight || videoEl.height;
      if (!w || !h) return resolve(null);
      const k = Math.min(1, 1280 / Math.max(w, h));
      const c = document.createElement("canvas");
      c.width = Math.round(w * k);
      c.height = Math.round(h * k);
      const g = c.getContext("2d");
      g.drawImage(videoEl, 0, 0, c.width, c.height);
      g.strokeStyle = "#f0c541";
      g.lineWidth = Math.max(3, c.width / 240);
      g.lineCap = "round";
      g.lineJoin = "round";
      strokes.forEach((s) => {
        g.beginPath();
        for (let i = 0; i + 1 < s.p.length; i += 2) {
          const x = s.p[i] * c.width;
          const y = s.p[i + 1] * c.height;
          if (i) g.lineTo(x, y);
          else g.moveTo(x, y);
        }
        g.stroke();
      });
      c.toBlob((b) => resolve(b), "image/jpeg", 0.86);
    } catch (e) {
      resolve(null);
    }
  });
}
/* One microphone, several places to speak into: only the one that switched it on gets the words. */
let micOwner = null;
function useDictation(onText) {
  useStore();
  const [state, setState] = useState("idle");
  const [partial, setPartial] = useState("");
  const cb = useRef(onText);
  cb.current = onText;
  const token = useRef({});
  const d = S.dict;
  useEffect(() => {
    if (!d) return;
    const mine = () => micOwner === token.current;
    const offs = [
      d.onState((e) => {
        if (!mine()) return setState("idle");
        setState(e.state);
        if (e.state === "idle") {
          setPartial("");
          if (e.reason === "not_granted") toast("Dictation is switched off for this board. Type it instead.", "bad");
        }
      }),
      d.onPartial((e) => mine() && setPartial(e.text || "")),
      d.onFinal((e) => {
        if (!mine()) return;
        setPartial("");
        if (e.text) cb.current(e.text);
      }),
    ];
    return () => offs.forEach((f) => f());
  }, [d]);
  const toggle = () => {
    if (!d) return;
    if (state === "idle") {
      micOwner = token.current;
      d.start().catch(() => {});
    } else d.stop().catch(() => {});
  };
  return { available: !!d, state, partial, toggle };
}

/* The reference beside our result, each looping its own part, started together. */
function Compare({ pin, cut, line, label, onClose }) {
  useStore();
  const r = pin && byId("refs", pin.refId);
  const a = useRef(null);
  const b = useRef(null);
  const both = () => {
    [a, b].forEach((x) => {
      if (x.current) {
        x.current.pause();
      }
    });
    if (a.current && pin && isNum(pin.in)) a.current.seek(pin.in);
    if (b.current) b.current.seek(line.t0);
    setTimeout(() => {
      a.current && a.current.play();
      b.current && b.current.play();
    }, 120);
  };
  return html`<${Overlay} title=${"Compare " + label} onClose=${onClose}>
    <div className="row" style=${{ marginBottom: 14 }}>
      <button className="btn primary" onClick=${both}><${Icon} name="play" />Play both from the start</button>
      <span className="muted">Each side loops its own part. Step a frame on either with the arrow keys.</span>
    </div>
    <div className="duo">
      <div>
        <h4 className="label">Reference${r ? " \u00b7 " + refTitle(r) : ""}</h4>
        ${r && r.video
          ? html`<${Player} video=${r.video} poster=${r.poster} fps=${r.fps || 30} dur=${r.dur} w=${r.w} h=${r.h} range=${isNum(pin.in) ? { in: pin.in, out: pin.out } : null} apiRef=${a} maxVh=${0.5} />`
          : html`<div className="notice">${r ? "This reference is a link only, so there is nothing to play yet." : "This line has no reference pinned."}</div>`}
      </div>
      <div>
        <h4 className="label">Ours \u00b7 ${cut.label}</h4>
        <${Player} video=${cut.video} poster=${cut.poster} fps=${cut.fps || 30} dur=${cut.dur} w=${cut.w} h=${cut.h} range=${{ in: line.t0, out: line.t1 }} apiRef=${b} maxVh=${0.5} />
      </div>
    </div>
  <//>`;
}

function NoteItem({ pid, note, active, onSeek, ui }) {
  const done = note.status === "done";
  const who = note.by && S.profiles && S.profiles[note.by];
  return html`<div className=${cx("note", active && "active")}>
    <button className="tcbtn" onClick=${() => onSeek(note)} aria-label=${"Go to " + fmtT(note.t)}>${fmtT(note.t)}${isNum(note.t1) && note.t1 > note.t ? "\u2013" + fmtT(note.t1) : ""}</button>
    <div className="body">
      <div className="txt">${note.text || html`<span className="faint">Drawing only</span>`}</div>
      ${(note.pins || []).length > 0 &&
      html`<div className="row wrapping" style=${{ marginTop: 8 }}>${note.pins.map((p) => html`<${MiniPin} key=${p.id} pin=${p} onOpen=${() => ui.openPin(p)} />`)}</div>`}
      <${Images} ids=${note.images} />
      ${note.reply && html`<div className="reply"><span className="label" style=${{ display: "block", marginBottom: 2 }}>Claude</span>${note.reply}</div>`}
      <div className="foot">
        <span className=${cx("pill", done ? "done" : "changes")}>${done ? "Done" : "Open"}</span>
        ${who && html`<span>${who.name || "Someone"}</span>`}
        <span className="sp"></span>
        <button className="btn small quiet" onClick=${() => actions.patchNote(pid, note.id, { status: done ? "open" : "done" })}>${done ? "Reopen" : "Mark done"}</button>
        <${ConfirmButton} label="Delete" confirmLabel="Click again to delete" ariaLabel="Delete this note" onConfirm=${() => actions.removeNote(pid, note.id)} />
      </div>
    </div>
  </div>`;
}

/* Notes at a moment, for a cut in Review and for the timeline. `cutId` is what the notes belong to; `place` moves a
   saved note to where it sits now (a timeline note follows its clip); `stamp` adds what `place` will need. */
function useNotes({ pid, cutId, papi, ui, place, stamp, empty }) {
  const allNotes = col("projects/" + pid + "/notes");
  const [now, setNow] = useState(0);
  const [draft, setDraft] = useState({ text: "", t: null, t1: null, pins: [], images: [], strokes: [] });
  const [drawing, setDrawing] = useState(false);
  const [active, setActive] = useState(null);
  const [showAll, setShowAll] = useState(true);
  const [busy, setBusy] = useState(false);
  const dirty = !!(draft.text.trim() || draft.pins.length || draft.images.length || draft.strokes.length);
  const noteT = isNum(draft.t) ? draft.t : now;
  const hold = (extra) => setDraft((d) => Object.assign({}, d, { t: isNum(d.t) ? d.t : papi.current ? papi.current.time() : now }, extra));
  const intake = useImageIntake((id) => setDraft((d) => Object.assign({}, d, { t: isNum(d.t) ? d.t : now, images: d.images.concat(id) })));
  const dict = useDictation((text) =>
    setDraft((d) => Object.assign({}, d, { t: isNum(d.t) ? d.t : papi.current ? papi.current.time() : 0, text: (d.text ? d.text.replace(/\s+$/, "") + " " : "") + text })),
  );
  const nowRef = useRef(0);
  const onTime = useCallback((x) => {
    const r = Math.round(x * 12);
    if (r !== nowRef.current) {
      nowRef.current = r;
      setNow(x);
    }
  }, []);
  const authorIds = allNotes.map((n) => n.by).filter(Boolean).join(",");
  useEffect(() => {
    needProfiles(authorIds ? authorIds.split(",") : []);
  }, [authorIds]);
  const notes = allNotes
    .filter((n) => cutId && n.cut === cutId)
    .map((n) => (place ? Object.assign({}, n, place(n)) : n))
    .sort((a, b) => (a.t || 0) - (b.t || 0));
  const open = notes.filter((n) => n.status !== "done");
  const shown = showAll ? notes : open;
  const activeNote = notes.find((n) => n.id === active) || null;
  const startDraw = () => {
    papi.current && papi.current.pause();
    hold({});
    setActive(null);
    setDrawing(true);
  };
  const add = async () => {
    if (!cutId || !dirty || busy) return;
    setBusy(true);
    const images = draft.images.slice();
    if (draft.strokes.length && papi.current) {
      // the drawing belongs to the frame it was made on, so the picture is taken there
      if (Math.abs(papi.current.time() - noteT) > 0.02 && papi.current.settle) await papi.current.settle(noteT);
      const src = papi.current.video();
      const blob = src && (await frameWithDrawing(src, draft.strokes));
      if (blob) {
        try {
          images.unshift(await upload(blob, "image/jpeg"));
        } catch (e) {
          toast("The note was saved without its picture: " + uploadMessage(e), "bad");
        }
      }
    }
    const data = Object.assign({ cut: cutId, t: Math.round(noteT * 1000) / 1000, text: draft.text.trim(), pins: draft.pins, images, draw: draft.strokes }, stamp ? stamp(noteT) : null);
    if (isNum(draft.t1) && draft.t1 > noteT) data.t1 = Math.round(draft.t1 * 1000) / 1000;
    await actions.addNote(pid, data);
    setDraft({ text: "", t: null, t1: null, pins: [], images: [], strokes: [] });
    setDrawing(false);
    setBusy(false);
  };
  const overlay =
    drawing || draft.strokes.length
      ? html`<${DrawLayer} strokes=${draft.strokes} active=${drawing} onStroke=${(s) => setDraft((d) => Object.assign({}, d, { strokes: d.strokes.concat(s) }))} />`
      : activeNote && (activeNote.draw || []).length && Math.abs(now - activeNote.t) < 0.6
        ? html`<${DrawLayer} strokes=${activeNote.draw} active=${false} onStroke=${() => {}} />`
        : null;
  const markers = notes.map((n) => ({ id: n.id, t: n.t, t1: n.t1, done: n.status === "done" }));
  const panel = html`
  <div onDrop=${intake.onDrop} onDragOver=${intake.onDragOver}>
    <div className="composer" onPaste=${intake.onPaste}>
      <div className="row">
        <span className="tcbtn" style=${{ display: "inline-flex", alignItems: "center" }}>${fmtT(noteT)}${isNum(draft.t1) && draft.t1 > noteT ? "\u2013" + fmtT(draft.t1) : ""}</span>
        <span className="faint" style=${{ fontSize: 12.5 }}>${dirty ? "Note held at this moment" : "The note lands where the video is paused"}</span>
        <span className="sp"></span>
        ${dirty && html`<button className="btn small quiet" onClick=${() => setDraft((d) => Object.assign({}, d, { t1: papi.current ? papi.current.time() : now }))} title="Make the note cover from its start to where the video is now">To here</button>`}
      </div>
      <textarea
        id="note-text"
        className="area"
        rows="3"
        style=${{ overflow: "auto", minHeight: 66 }}
        placeholder="What should change here? Paste a screenshot, draw on the frame, or pin a reference."
        aria-label="New note"
        value=${draft.text + (dict.partial ? (draft.text ? " " : "") + dict.partial : "")}
        onChange=${(e) => hold({ text: e.target.value })}
        onKeyDown=${(e) => (e.metaKey || e.ctrlKey) && e.key === "Enter" && add()}
      ></textarea>
      ${draft.pins.length > 0 &&
      html`<div className="row wrapping">
        ${draft.pins.map((pin) => html`<${MiniPin} key=${pin.id} pin=${pin} onOpen=${() => ui.openPin(pin)} onRemove=${() => setDraft((d) => Object.assign({}, d, { pins: d.pins.filter((x) => x.id !== pin.id) }))} />`)}
      </div>`}
      <${Images} ids=${draft.images} onRemove=${(id) => setDraft((d) => Object.assign({}, d, { images: d.images.filter((x) => x !== id) }))} />
      <div className="row wrapping">
        <button className=${cx("btn small", drawing && "primary")} aria-pressed=${drawing} onClick=${() => (drawing ? setDrawing(false) : startDraw())}><${Icon} name="cut" size="14" />${drawing ? "Drawing: click when done" : "Draw on the frame"}</button>
        ${draft.strokes.length > 0 && html`<button className="btn small quiet" onClick=${() => setDraft((d) => Object.assign({}, d, { strokes: [] }))}>Clear drawing</button>`}
        ${dict.available &&
        html`<button className=${cx("btn small", dict.state !== "idle" && "primary")} aria-pressed=${dict.state !== "idle"} onClick=${dict.toggle}><${Icon} name="vol" size="14" />${dict.state === "idle" ? "Speak" : dict.state === "listening" ? "Listening: click to stop" : "Starting\u2026"}</button>`}
        <button
          className="btn small"
          onClick=${() => {
            hold({});
            ui.pick({ target: "this note", tab: "presets", onPick: (np) => setDraft((d) => Object.assign({}, d, { pins: d.pins.concat(Object.assign({ id: uid(), take: ["all"], note: "", match: "exact" }, np)) })) });
          }}
        >
          <${Icon} name="pin" size="14" />Reference or preset
        </button>
        <${FileButton} className="btn small" accept="image/*" multiple onFiles=${intake.take} disabled=${!S.assets} ariaLabel="Add a picture"><${Icon} name="image" size="14" />Picture<//>
        <button className="btn small primary" style=${{ marginLeft: "auto" }} disabled=${!dirty || busy} onClick=${add}>Add note</button>
      </div>
    </div>
    <div className="row" style=${{ margin: "18px 0 2px" }}>
      <span className="section-title">${plural(notes.length, "note")}</span>
      <span className="muted">${open.length} open</span>
      <span className="sp"></span>
      ${notes.length > 0 && html`<button className="btn small quiet" onClick=${() => setShowAll(!showAll)}>${showAll ? "Show open only" : "Show all"}</button>`}
    </div>
    ${shown.length === 0
      ? html`<p className="muted" style=${{ paddingTop: 8 }}>${notes.length ? "Every note here is done." : empty}</p>`
      : html`<div style=${{ borderTop: "1px solid var(--line)" }}>
          ${shown.map(
            (n) =>
              html`<${NoteItem}
                key=${n.id}
                pid=${pid}
                note=${n}
                active=${active === n.id}
                ui=${ui}
                onSeek=${(x) => {
                  setActive(x.id);
                  papi.current && papi.current.seek(x.t);
                }}
              />`,
          )}
        </div>`}
  </div>`;
  return { now, onTime, notes, open, active, setActive, overlay, markers, panel };
}

function ReviewView({ pid, ui }) {
  useStore();
  const p = byId("projects", pid);
  const cuts = col("projects/" + pid + "/cuts")
    .slice()
    .sort((a, b) => (a.addedAt || 0) - (b.addedAt || 0));
  const [cid, setCid] = useState(null);
  const cut = cuts.find((c) => c.id === cid) || cuts[cuts.length - 1] || null;
  const papi = useRef(null);
  const nt = useNotes({ pid, cutId: cut && cut.id, papi, ui, empty: "No notes on this version yet. Play it, pause where something is off, and write what should change." });
  const { open, active, setActive } = nt;
  if (!p) return null;
  const addCut = async (files) => {
    const f = files[0];
    if (!f) return;
    toast("Uploading the cut\u2026");
    try {
      const v = await uploadVideo(f);
      const id = await actions.addCut(pid, Object.assign({ label: "v" + (cuts.length + 1), fps: p.fps || 30, note: "" }, v));
      setCid(id);
      toast("Cut added.");
    } catch (e) {
      toast(uploadMessage(e), "bad");
    }
  };
  const send = () =>
    sendToClaude(
      { action: "fix_notes", project: pid, cut: cut.id, label: "Fix " + plural(open.length, "note") + " on " + cut.label + " of \u201C" + p.name + "\u201D" },
      "fix the " + plural(open.length, "open note") + " on " + cut.label + ' of the project "' + p.name + '" (project ' + pid + ", cut " + cut.id + "). Read the notes, their drawings and pins from the board with the cut-room skill, build the next version, put it in Review and reply under each note.",
    );
  return html`<main className="wrap page">
    <div className="page-head">
      <div className="grow">
        <h1 className="page-title">Review</h1>
        <p className="page-sub">${p.name}. Stop where something is off and leave the note there. Claude answers under each one with the next version.</p>
      </div>
      <${FileButton} className="btn" accept="video/mp4,video/webm" onFiles=${addCut} disabled=${!S.assets}><${Icon} name="upload" />Add a cut<//>
      ${cut && html`<button className="btn primary" disabled=${!open.length} onClick=${send}><${Icon} name="send" />${open.length ? "Send " + plural(open.length, "note") + " to Claude" : "No open notes"}</button>`}
    </div>
    ${!ready("projects/" + pid + "/cuts")
      ? html`<div className="skel"></div>`
      : !cut
        ? html`<div className="empty">
            <h3>No finished cut to review yet</h3>
            <p>${col("projects/" + pid + "/clips").length ? "The parts built so far are on the Timeline, and you can leave notes there. " : ""}When Claude renders a whole cut it puts it here and tells you. You can also add your own export with \u201CAdd a cut\u201D.</p>
          </div>`
        : html`<div className="row wrapping" style=${{ marginBottom: 14 }} role="group" aria-label="Versions">
              ${cuts.map((c) => html`<button key=${c.id} className="chip" aria-pressed=${c.id === cut.id} onClick=${() => { setCid(c.id); setActive(null); }}>${c.label || "Cut"}</button>`)}
              ${cut.note && html`<span className="muted" style=${{ minWidth: 0 }}>${cut.note}</span>`}
              ${httpsOnly(cut.chat) && html`<a className="btn small quiet" href=${cut.chat} target="_blank" rel="noopener">The chat that made it <${Icon} name="ext" size="13" /></a>`}
            </div>
            <div className="review">
              <div>
                <${Player}
                  key=${cut.id}
                  video=${cut.video}
                  poster=${cut.poster}
                  strip=${cut.strip}
                  fps=${cut.fps || p.fps || 30}
                  dur=${cut.dur}
                  w=${cut.w}
                  h=${cut.h}
                  apiRef=${papi}
                  onTime=${nt.onTime}
                  markers=${nt.markers}
                  activeMarker=${active}
                  onMarker=${setActive}
                  overlay=${nt.overlay}
                />
              </div>
              ${nt.panel}
            </div>`}
  </main>`;
}
