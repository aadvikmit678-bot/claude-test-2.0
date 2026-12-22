/* Cut room: the shelf. Every preset and reference in a panel beside the timeline, to drag onto a line of the script or a
   marked section (or to add with + to the one that is selected), and the card where that line or section is directed. */
const asPin = (x) => Object.assign({ id: uid(), take: ["all"], note: "" }, x.kind === "ref" ? { match: "exact" } : null, x);
const takeNames = (pin) => {
  const t = (pin.take || []).filter((x) => x !== "all");
  return t.length ? t.map((k) => (TAKES.find((x) => x[0] === k) || [k, k])[1]).join(", ") : "Everything";
};
/* A pin as a picture small enough for the timeline: the preset's poster, or the reel's strip at the moment pinned. */
function PinThumb({ pin }) {
  useStore();
  const i = pinInfo(pin);
  const r = pin.kind === "ref" ? byId("refs", pin.refId) : null;
  let style;
  if (r && r.strip && r.dur && isNum(pin.in) && isNum(pin.out)) {
    const k = clamp(Math.floor(((pin.in + (pin.out - pin.in) * 0.34) / r.dur) * 16), 0, 15);
    style = { backgroundImage: "url(" + blobUrl(r.strip) + ")", backgroundSize: "1600% 100%", backgroundPosition: (k / 15) * 100 + "% 0" };
  } else if (i.poster) style = { backgroundImage: "url(" + blobUrl(i.poster) + ")" };
  return html`<i className="pth" style=${style} title=${i.title}></i>`;
}

/* One pin in the direction card: a row that opens to say how close to stay and what to take. */
function PinRow({ pin, fresh, onChange, onRemove, onOpen, onTrim }) {
  const [open, setOpen] = useState(false);
  const info = pinInfo(pin);
  const part = pin.kind === "ref" && pin.name; // a marked part goes by its own name, with the reel it is from under it
  const take = pin.take && pin.take.length ? pin.take : ["all"];
  const toggle = (k) => {
    let next = k === "all" ? ["all"] : take.filter((x) => x !== "all");
    if (k !== "all") next = next.includes(k) ? next.filter((x) => x !== k) : next.concat(k);
    onChange(Object.assign({}, pin, { take: next.length ? next : ["all"] }));
  };
  return html`<div className=${cx("pinrow", fresh && "fresh")}>
    <${Clip} poster=${info.poster} video=${info.video} range=${info.range} placeholder=${info.missing ? "Missing" : info.video ? "" : "Link only"} onClick=${onOpen} label=${"Open " + info.title} />
    <div style=${{ minWidth: 0 }}>
      <div className="title">
        <span className="grow" title=${info.title}>${part || info.title}</span>
        <button className="btn icon small quiet" onClick=${onRemove} aria-label=${"Take " + info.title + " off"}><${Icon} name="x" size="13" /></button>
      </div>
      ${part && html`<div className="from">${refTitle(byId("refs", pin.refId))}</div>`}
      <div className=${cx("sub", !info.range && "words")}>${info.sub}</div>
      <button className="linkish" aria-expanded=${open} onClick=${() => setOpen(!open)}>
        ${pin.kind === "ref" ? (pin.match === "feel" ? "Feel" : "Exact") + " \u00b7 " : ""}${takeNames(pin)}<${Icon} name=${open ? "up" : "down"} size="12" />
      </button>
    </div>
    ${open &&
    html`<div className="more">
      ${pin.kind === "ref" &&
      html`<div className="row wrapping">
        <div className="seg" style=${{ marginTop: 0 }} role="group" aria-label="How close to the reference">
          <button aria-pressed=${pin.match !== "feel"} title="Frame by frame, every value matched" onClick=${() => onChange(Object.assign({}, pin, { match: "exact" }))}>Exact</button>
          <button aria-pressed=${pin.match === "feel"} title="The vibe, with your direction on top" onClick=${() => onChange(Object.assign({}, pin, { match: "feel" }))}>Feel</button>
        </div>
        ${!info.missing && html`<button className="btn small" onClick=${onTrim}><${Icon} name="cut" size="13" />Change the part</button>`}
      </div>`}
      <div className="takes" role="group" aria-label="What to take from it">
        ${TAKES.map(([k, name]) => html`<button key=${k} className="chip" aria-pressed=${take.includes(k)} onClick=${() => toggle(k)}>${name}</button>`)}
      </div>
    </div>`}
    <${Field} className="bare muted pnote" multiline value=${pin.note} placeholder="What to take, or what to change" ariaLabel=${"Note on " + info.title} onCommit=${(v) => onChange(Object.assign({}, pin, { note: v }))} />
  </div>`;
}

/* A reference pin keeps its settings when the part it points at is trimmed again. */
const retrim = (pin, np) => Object.assign({}, np, { id: pin.id, take: pin.take || ["all"], match: pin.match || "exact", note: pin.note || "" });

/* The words of a line, each at its own moment: click one to go there, drag across several to mark them as a section. */
function SaidWords({ line, now, onSeek, onMark }) {
  const ws = wordsOf(line);
  const [run, setRun] = useState(null); // [first, last] word while dragging
  const from = useRef(null);
  const at = (e) => {
    const el = document.elementFromPoint(e.clientX, e.clientY);
    const x = el && el.closest && el.closest("[data-w]");
    return x ? +x.getAttribute("data-w") : null;
  };
  if (!ws.length) return html`<p className="words">${line.text}</p>`;
  const lo = run ? Math.min(run[0], run[1]) : -1;
  const hi = run ? Math.max(run[0], run[1]) : -1;
  const drop = () => {
    from.current = null;
    setRun(null);
  };
  return html`<p
    className="words timed"
    onPointerDown=${(e) => {
      const i = at(e);
      if (i === null || e.button) return;
      from.current = i;
      try {
        e.currentTarget.setPointerCapture(e.pointerId);
      } catch (x) {}
    }}
    onPointerMove=${(e) => {
      if (from.current === null) return;
      const i = at(e);
      if (i !== null && (run ? i !== run[1] : i !== from.current)) setRun([from.current, i]);
    }}
    onPointerUp=${() => {
      if (from.current === null) return;
      if (run && run[0] !== run[1]) onMark(ws[lo].a, ws[hi].b);
      else onSeek(ws[from.current].a);
      drop();
    }}
    onPointerCancel=${drop}
  >
    ${ws.map((x, i) => html`<span key=${i} data-w=${i} className=${cx(i >= lo && i <= hi && "run", now >= x.a - 0.02 && now < (ws[i + 1] ? ws[i + 1].a : x.b) - 0.02 && "now")}>${x.w}${" "}</span>`)}
  </p>`;
}

/* The line or section you picked: its words, what is pinned to it, and what you want there. */
function DirectCard({ path, doc, isSection, label, said, now, ui, patch, setPins, setRange, onSeek, onMark, onPlay, onPrev, onNext, onClose, onDelete, onBuild, onBoard }) {
  useStore();
  const box = useRef(null);
  const pins = doc.pins || [];
  const state = lineState(doc);
  const latest = () => byId(path, doc.id) || doc;
  const intake = useImageIntake((id) => patch({ images: (latest().images || []).concat(id) }));
  const dict = useDictation((text) => {
    const cur = (latest().note || "").replace(/\s+$/, "");
    patch({ note: (cur ? cur + " " : "") + text });
  });
  // a pin that was just added is brought into view and lit for a moment
  const known = useRef(null);
  const had = known.current;
  const added = had && had.id === doc.id ? pins.filter((x) => !had.pins.includes(x.id)).map((x) => x.id) : [];
  const lit = useRef([]);
  if (added.length) lit.current = added;
  known.current = { id: doc.id, pins: pins.map((x) => x.id) };
  useEffect(() => {
    if (!added.length || !box.current) return;
    const rows = box.current.querySelectorAll(".pinrow");
    if (rows.length) rows[rows.length - 1].scrollIntoView({ block: "nearest", behavior: "smooth" });
  }, [pins.length]);
  // on a small screen the card sits under the timeline: bring it into view when something is picked
  useEffect(() => {
    if (window.innerWidth < 1080 && box.current) box.current.scrollIntoView({ block: "nearest", behavior: "smooth" });
  }, [doc.id]);
  return html`<section className="direct" ref=${box} aria-label=${"Direction for " + label} onDrop=${intake.onDrop} onDragOver=${intake.onDragOver} onPaste=${intake.onPaste}>
    <div className="row head">
      <span className="tcbtn as">${label}</span>
      <button className="linkish" onClick=${onPlay} title="Play this part"><${Icon} name="play" size="12" /><span className="mono">${fmtRange(doc.t0, doc.t1)}</span></button>
      <span className="sp"></span>
      ${state && html`<${StatusPick} state=${state} label=${label} onPick=${(k) => patch({ status: k })} />`}
      <button className="btn icon small quiet" onClick=${onPrev} disabled=${!onPrev} aria-label=${isSection ? "Previous section" : "Previous line"}><${Icon} name="back" size="14" /></button>
      <button className="btn icon small quiet fwd" onClick=${onNext} disabled=${!onNext} aria-label=${isSection ? "Next section" : "Next line"}><${Icon} name="back" size="14" /></button>
      <button className="btn icon small quiet" onClick=${onClose} aria-label="Close"><${Icon} name="x" size="14" /></button>
    </div>
    ${isSection ? said && html`<p className="words">${said}</p>` : html`<${SaidWords} line=${doc} now=${now} onSeek=${onSeek} onMark=${onMark} />`}
    ${isSection &&
    html`<div className="row wrapping secs">
      <label className="label" htmlFor="sec-a">From</label>
      <${Field} id="sec-a" className="input mono" inputMode="decimal" value=${doc.t0.toFixed(2)} onCommit=${(v) => isFinite(parseFloat(v)) && setRange(parseFloat(v), doc.t1)} />
      <label className="label" htmlFor="sec-b">To</label>
      <${Field} id="sec-b" className="input mono" inputMode="decimal" value=${doc.t1.toFixed(2)} onCommit=${(v) => isFinite(parseFloat(v)) && setRange(doc.t0, parseFloat(v))} />
      <span className="mono muted" style=${{ fontSize: 12 }}>${(doc.t1 - doc.t0).toFixed(2)} s</span>
    </div>`}
    ${pins.map(
      (pin) =>
        html`<${PinRow}
          key=${pin.id}
          pin=${pin}
          fresh=${lit.current.includes(pin.id)}
          onChange=${(np) => setPins(pins.map((x) => (x.id === pin.id ? np : x)))}
          onRemove=${() => setPins(pins.filter((x) => x.id !== pin.id))}
          onOpen=${() => ui.openPin(pin)}
          onTrim=${() => ui.trimPin(pin, label, (np) => setPins((latest().pins || []).map((x) => (x.id === pin.id ? retrim(pin, np) : x))))}
        />`,
    )}
    <${Field}
      multiline
      minRows="2"
      value=${doc.note}
      placeholder=${isSection ? "What should happen from here to here?" : "What should happen on this line?"}
      ariaLabel=${"Direction for " + label}
      onCommit=${(v) => patch({ note: v })}
    />
    ${dict.partial && html`<p className="hint">${dict.partial}</p>`}
    <${Images} ids=${doc.images} onRemove=${(id) => patch({ images: (doc.images || []).filter((x) => x !== id) })} />
    <${WasBuilt} d=${doc} state=${state} />
    <div className="row wrapping foot">
      <button className="btn small primary" disabled=${!state} onClick=${onBuild}><${Icon} name="send" size="13" />Send to Claude</button>
      ${dict.available &&
      html`<button className=${cx("btn small", dict.state !== "idle" && "primary")} aria-pressed=${dict.state !== "idle"} onClick=${dict.toggle}><${Icon} name="vol" size="13" />${dict.state === "idle" ? "Speak" : dict.state === "listening" ? "Stop" : "Starting\u2026"}</button>`}
      <${FileButton} className="btn small" accept="image/*" multiple onFiles=${intake.take} disabled=${!S.assets} ariaLabel="Add a picture"><${Icon} name="image" size="13" />Picture<//>
      <span className="sp"></span>
      ${isSection ? html`<button className="btn small quiet" onClick=${onDelete}>Delete</button>` : html`<button className="btn small quiet" onClick=${onBoard}>On the Board</button>`}
    </div>
  </section>`;
}

function ShelfItem({ pin, title, sub, hint, media, tag, badge, placeholder, onDown, onAdd, addHint, onOpen }) {
  return html`<div className="shelf-item" title=${hint || ""} onPointerDown=${(e) => onDown(e, { pin, title })} onDragStart=${(e) => e.preventDefault()}>
    <${Clip} poster=${media.poster} video=${media.video} range=${media.range} tag=${tag} badge=${badge} placeholder=${placeholder || ""} onClick=${onOpen} label=${"Open " + title} />
    <button className="add" onPointerDown=${(e) => e.stopPropagation()} onClick=${() => onAdd(pin, title)} title=${addHint} aria-label=${addHint + ": " + title}><${Icon} name="plus" size="14" /></button>
    <div className="nm">${title}</div>
    ${sub && html`<div className="meta">${sub}</div>`}
  </div>`;
}

const Shelf = React.memo(function Shelf({ ui, tab, setTab, target, onDown, onAdd, notes, openNotes }) {
  useStore();
  const [q, setQ] = useState("");
  const [kind, setKind] = useState("all");
  const [link, setLink] = useState("");
  const has = (s) => !q || String(s || "").toLowerCase().includes(q.toLowerCase());
  const presets = col("presets").filter((p) => p.status !== "in-progress" && p.status !== "archived");
  const refs = col("refs")
    .slice()
    .sort((a, b) => (a.status === "ready" ? 0 : 1) - (b.status === "ready" ? 0 : 1) || (b.addedAt || 0) - (a.addedAt || 0));
  const addHint = target ? "Put on " + target : "Put at the playhead";
  const addLinks = () => {
    const ls = parseLinks(link);
    if (!ls.length) {
      toast("That doesn\u2019t look like a link. Paste the reel\u2019s full address, starting with https://", "bad");
      return;
    }
    const fresh = ls.filter((l) => !byId("refs", l.id));
    if (fresh.length) askFetch(fresh);
    setLink("");
    actions.addRefLinks(ls).then((ids) => toast(plural(ids.length, "reference") + " added. " + (fresh.length ? "They show here once Claude has downloaded them." : "Already on the board.")));
  };
  let body;
  if (tab === "presets") {
    const cats = CATEGORIES.filter(([k]) => presets.some((p) => p.kind !== "look" && p.category === k));
    const list = presets
      .filter((p) => (kind === "all" || (kind === "look" ? p.kind === "look" : p.kind !== "look" && p.category === kind)) && (has(presetTitle(p)) || has(p.what) || has(p.id) || has(presetFrom(p))))
      .sort((a, b) => (a.kind === "look" ? 1 : 0) - (b.kind === "look" ? 1 : 0) || (b.addedAt || 0) - (a.addedAt || 0));
    body = html`<div className="shelf-find">
        <input className="input" placeholder="Search presets" aria-label="Search presets" value=${q} onChange=${(e) => setQ(e.target.value)} />
        <select className="select" aria-label="Kind of preset" value=${kind} onChange=${(e) => setKind(e.target.value)}>
          <option value="all">All kinds</option>
          ${cats.map(([k, name]) => html`<option key=${k} value=${k}>${name}</option>`)}
          <option value="look">Whole-video looks</option>
        </select>
      </div>
      ${!list.length && html`<p className="muted">${presets.length ? "Nothing matches that." : "No presets yet. Mark a part of a reference and save it as one."}</p>`}
      <div className="shelf-grid">
        ${list.map(
          (p) =>
            html`<${ShelfItem}
              key=${p.id}
              pin=${{ kind: "preset", presetId: p.id }}
              title=${presetTitle(p)}
              sub=${presetFrom(p)}
              hint=${p.what || ""}
              media=${presetMedia(p)}
              tag=${p.kind === "look" ? "Look" : null}
              badge=${p.built === false ? "Not built yet" : null}
              placeholder=${presetTitle(p)}
              onDown=${onDown}
              onAdd=${onAdd}
              addHint=${addHint}
              onOpen=${() => ui.openPreset(p.id)}
            />`,
        )}
      </div>`;
  } else if (tab === "refs") {
    const list = refs.filter((r) => has(refTitle(r)) || has(r.url) || (r.cuts || []).some((c) => has(c.name)));
    body = html`<div className="shelf-find">
        <input className="input" placeholder="Search references" aria-label="Search references" value=${q} onChange=${(e) => setQ(e.target.value)} />
      </div>
      <div className="shelf-find">
        <input className="input" placeholder="Paste reel links to add them" aria-label="Reel links" value=${link} onChange=${(e) => setLink(e.target.value)} onKeyDown=${(e) => e.key === "Enter" && addLinks()} />
        <button className="btn" disabled=${!link.trim()} onClick=${addLinks}>Add</button>
      </div>
      ${!list.length && html`<p className="muted">${refs.length ? "Nothing matches that." : "No references yet. Paste a reel link above."}</p>`}
      ${list.map((r) => {
        const media = { poster: r.poster, video: r.video };
        const waiting = r.status !== "ready" || !r.video;
        return html`<div className="shelf-reel" key=${r.id}>
          <div className="row">
            <span className="nm grow">${refTitle(r)}</span>
            <button className="btn small quiet" onClick=${() => ui.openRef(r.id)}><${Icon} name="cut" size="13" />Trim a part</button>
          </div>
          <div className="shelf-grid">
            ${(r.cuts || []).map(
              (c) =>
                html`<${ShelfItem}
                  key=${c.id}
                  pin=${{ kind: "ref", refId: r.id, cutId: c.id, in: c.in, out: c.out, name: c.name || "" }}
                  title=${c.name || "Part"}
                  sub=${fmtRange(c.in, c.out)}
                  hint=${c.note || ""}
                  media=${Object.assign({ range: { in: c.in, out: c.out } }, media)}
                  placeholder=${waiting ? refState(r) : ""}
                  onDown=${onDown}
                  onAdd=${onAdd}
                  addHint=${addHint}
                  onOpen=${() => ui.openRef(r.id, { in: c.in, out: c.out })}
                />`,
            )}
            <${ShelfItem}
              pin=${{ kind: "ref", refId: r.id }}
              title="Whole reel"
              sub=${fmtDur(r.dur) + (r.fps ? " \u00b7 " + r.fps + " fps" : "")}
              media=${media}
              placeholder=${waiting ? refState(r) : ""}
              onDown=${onDown}
              onAdd=${onAdd}
              addHint=${addHint}
              onOpen=${() => ui.openRef(r.id)}
            />
          </div>
        </div>`;
      })}`;
  } else body = notes;
  return html`<section className="shelf" aria-label="Presets, references and notes">
    <div className="tabs" role="tablist">
      <button role="tab" aria-selected=${tab === "presets"} onClick=${() => setTab("presets")}>Presets</button>
      <button role="tab" aria-selected=${tab === "refs"} onClick=${() => setTab("refs")}>References</button>
      <button role="tab" aria-selected=${tab === "notes"} onClick=${() => setTab("notes")}>Notes${openNotes ? html` <span className="count">${openNotes}</span>` : null}</button>
    </div>
    ${tab !== "notes" && html`<p className="hint">${target ? "Press + to put one on " + target + ", or drag it onto any other line or section." : "Drag one onto a line, or onto an empty spot of Sections. + puts it where the playhead is."}</p>`}
    <div className="shelf-body" role="tabpanel">${body}</div>
  </section>`;
});
