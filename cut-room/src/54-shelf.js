/* Cut room: the shelf, the panel beside the timeline. Every preset, and one card for every reel. A reel opens in the panel to
   take a part of it; presets and parts are dragged onto a line of the script or a marked section, or put on the one that is
   picked. Above them, the card where that line or section is directed. */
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

/* The line or section you picked: its words, what is pinned to it, and what you want there. */
function DirectCard({ pid, path, doc, isSection, label, said, now, patch, setPins, setRange, onOpenPin, onTrim, onCaret, onMark, onPlay, onPrev, onNext, onClose, onDelete, onBuild }) {
  useStore();
  const box = useRef(null);
  const pins = doc.pins || [];
  const state = lineState(doc);
  const latest = () => colNow(path).find((x) => x.id === doc.id) || doc;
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
  return html`<section className="direct" ref=${box} data-drop=${(isSection ? "sec:" : "line:") + doc.id} aria-label=${"Direction for " + label} onDrop=${intake.onDrop} onDragOver=${intake.onDragOver} onPaste=${intake.onPaste}>
    <div className="row head">
      <span className="tcbtn as">${label}</span>
      <button className="linkish" onClick=${onPlay} title="Play this part"><${Icon} name="play" size="12" /><span className="mono">${fmtRange(doc.t0, doc.t1)}</span></button>
      <span className="sp"></span>
      ${state && html`<${StatusPick} state=${state} label=${label} onPick=${(k) => patch({ status: k })} />`}
      <button className="btn icon small quiet" onClick=${onPrev} disabled=${!onPrev} aria-label=${isSection ? "Previous section" : "Previous line"}><${Icon} name="back" size="14" /></button>
      <button className="btn icon small quiet fwd" onClick=${onNext} disabled=${!onNext} aria-label=${isSection ? "Next section" : "Next line"}><${Icon} name="back" size="14" /></button>
      <button className="btn icon small quiet" onClick=${onClose} aria-label="Close"><${Icon} name="x" size="14" /></button>
    </div>
    ${isSection
      ? said && html`<p className="words">${said}</p>`
      : html`<${ScriptLine} pid=${pid} line=${doc} where="card" className="words" now=${now} placeholder="The words of this line" hint="Click in the words to edit them or split the line." onCaret=${onCaret} onMark=${onMark} />`}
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
          onOpen=${() => onOpenPin(pin)}
          onTrim=${() => onTrim(pin)}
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
      <${FileButton} className="btn icon small" accept="image/*" multiple onFiles=${intake.take} disabled=${!S.assets} ariaLabel="Add a picture"><${Icon} name="image" size="14" /><//>
      <span className="sp"></span>
      <button className="btn icon small quiet" onClick=${onDelete} aria-label=${"Remove " + label} title=${isSection ? "Remove this section" : "Take this line out of the script"}><${Icon} name="trash" size="14" /></button>
    </div>
  </section>`;
}

function ShelfItem({ pin, title, sub, hint, media, tag, badge, placeholder, onDown, onAdd, addHint, onOpen }) {
  return html`<div className="shelf-item" title=${hint || ""} onPointerDown=${(e) => onDown(e, { pin, title })} onDragStart=${(e) => e.preventDefault()}>
    <${Clip} poster=${media.poster} video=${media.video} range=${media.range} tag=${tag} badge=${badge} placeholder=${placeholder || ""} onClick=${onOpen} label=${"Open " + title} />
    ${onAdd && html`<button className="add" onPointerDown=${(e) => e.stopPropagation()} onClick=${() => onAdd(pin, title)} title=${addHint} aria-label=${addHint + ": " + title}><${Icon} name="plus" size="14" /></button>`}
    <div className="nm">${title}</div>
    ${sub && html`<div className="meta">${sub}</div>`}
  </div>`;
}

/* One reel, open in the panel: play it, pull the yellow ends in to the part you want, then drag that part (or the picture) onto
   a line, or put it on the one that is picked. It stays open, so the next part can go on the next line. */
function ReelCutter({ r, range, setRange, target, changing, onDown, onAdd, onBack, onSave, onLarge, api, onPlaying }) {
  const box = useRef(null);
  const whole = isWhole(r, range);
  const pin = partPin(r, range);
  const title = refTitle(r);
  const ok = r.status === "ready" && !!r.video;
  // the keys work on the reel as soon as it opens
  useEffect(() => {
    const p = box.current && box.current.querySelector(".player");
    if (p && window.innerWidth >= 1080) p.focus({ preventScroll: true });
    if (box.current && window.innerWidth < 1080) box.current.scrollIntoView({ block: "nearest", behavior: "smooth" });
  }, [r.id]);
  const grab = (e) => onDown(e, { pin, title });
  return html`<div
    className="cutter own-keys"
    ref=${box}
    onKeyDown=${(e) => {
      if (e.key !== "Escape") return;
      e.stopPropagation();
      onBack();
    }}
  >
    <div className="row cut-head">
      <button className="btn small quiet" onClick=${onBack}><${Icon} name="back" size="14" />${changing ? "Back to " + target : "All reels"}</button>
      <span className="nm grow" title=${title}>${title}</span>
      ${ok && !changing && html`<button className="btn icon small quiet" onClick=${() => onSave(whole ? {} : { in: range.in, out: range.out })} aria-label="Save this part as a preset" title="Save this part as a preset"><${Icon} name="book" size="14" /></button>`}
      <button className="btn icon small quiet" onClick=${onLarge} aria-label="Open this reel large" title="Open it large, with Claude\u2019s breakdown"><${Icon} name="ext" size="14" /></button>
    </div>
    ${ok
      ? html`<${Player} compact video=${r.video} poster=${r.poster} strip=${r.strip} fps=${r.fps || 30} dur=${r.dur} w=${r.w} h=${r.h} range=${range} onRange=${(x) => setRange(x || wholeOf(r))} apiRef=${api} maxVh=${0.26} onGrab=${grab} onPlaying=${onPlaying} />`
      : html`<div className="notice warn">
          <span className="grow">${r.status === "failed" ? "Claude couldn\u2019t download this video. Open it large to upload the file yourself." : refState(r) + ". It plays here once Claude has it."}</span>
          ${r.status === "link" && html`<button className="btn small" onClick=${() => askFetch([{ id: r.id, url: r.url }])}><${Icon} name="send" size="14" />Ask Claude to download it</button>`}
        </div>`}
    <div className="cut-part" onPointerDown=${grab} onDragStart=${(e) => e.preventDefault()} title="Drag it onto a line of the script, or onto an empty spot of Sections">
      <${PinThumb} pin=${pin} />
      <span><b>${whole ? "The whole reel" : fmtRange(range.in, range.out)}</b><small>${whole ? "Pull the yellow ends in" : "Drag it onto a line"}</small></span>
      <button className="btn small primary" onPointerDown=${(e) => e.stopPropagation()} onClick=${() => onAdd(pin, title)}>${changing ? "Use on " + target : target ? "Put on " + target : "Put at the playhead"}</button>
    </div>
  </div>`;
}

const Shelf = React.memo(function Shelf({ ui, tab, setTab, target, reel, setReel, onDown, onAdd, notes, openNotes, cutApi, onPlaying }) {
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
  const tabs = html`<div className="tabs" role="tablist">
    <button role="tab" aria-selected=${tab === "presets"} onClick=${() => setTab("presets")}>Presets</button>
    <button role="tab" aria-selected=${tab === "refs"} onClick=${() => (tab === "refs" && reel ? setReel(null) : setTab("refs"))}>References</button>
    <button role="tab" aria-selected=${tab === "notes"} onClick=${() => setTab("notes")}>Notes${openNotes ? html` <span className="count">${openNotes}</span>` : null}</button>
  </div>`;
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
      ${!list.length && html`<p className="muted">${presets.length ? "Nothing matches that." : "No presets yet. Take a part of a reference and save it as one."}</p>`}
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
    const open = reel && byId("refs", reel.rid);
    if (open)
      return html`<section className="shelf cutting" aria-label="Presets, references and notes">
        ${tabs}
        <${ReelCutter}
          key=${open.id + (reel.key || "")}
          r=${open}
          range=${reel.range || wholeOf(open)}
          setRange=${(range) => setReel(Object.assign({}, reel, { range }))}
          target=${target}
          changing=${!!reel.change}
          onDown=${onDown}
          onAdd=${onAdd}
          onBack=${() => setReel(null)}
          onSave=${(x) => ui.savePreset(Object.assign({ refId: open.id, name: "", note: "" }, x))}
          onLarge=${() => ui.openRef(open.id, reel.range)}
          api=${cutApi}
          onPlaying=${onPlaying}
        />
      </section>`;
    const list = refs.filter((r) => has(refTitle(r)) || has(r.url));
    body = html`<div className="shelf-find">
        <input className="input" placeholder="Search references" aria-label="Search references" value=${q} onChange=${(e) => setQ(e.target.value)} />
      </div>
      <div className="shelf-find">
        <input className="input" placeholder="Paste reel links to add them" aria-label="Reel links" value=${link} onChange=${(e) => setLink(e.target.value)} onKeyDown=${(e) => e.key === "Enter" && addLinks()} />
        <button className="btn" disabled=${!link.trim()} onClick=${addLinks}>Add</button>
      </div>
      ${!list.length && html`<p className="muted">${refs.length ? "Nothing matches that." : "No references yet. Paste a reel link above."}</p>`}
      <div className="shelf-grid">
        ${list.map(
          (r) =>
            html`<${ShelfItem}
              key=${r.id}
              pin=${{ kind: "ref", refId: r.id }}
              title=${refTitle(r)}
              sub=${fmtDur(r.dur)}
              hint=${"Click to take a part of it"}
              media=${{ poster: r.poster, video: r.video }}
              placeholder=${r.status !== "ready" || !r.video ? refState(r) : ""}
              onDown=${onDown}
              onOpen=${() => setReel({ rid: r.id, range: wholeOf(r) })}
            />`,
        )}
      </div>`;
  } else body = notes;
  return html`<section className="shelf" aria-label="Presets, references and notes">
    ${tabs}
    ${tab === "presets" && html`<p className="hint">${target ? "Press + to put one on " + target + ", or drag it onto any other line or section." : "Drag one onto a line, or onto an empty spot of Sections. + puts it where the playhead is."}</p>`}
    ${tab === "refs" && html`<p className="hint">Pick a reel, take the part you want, then ${window.innerWidth < 1080 ? "put" : "drag"} that part ${window.innerWidth < 1080 ? "on" : "onto"} a line.</p>`}
    <div className="shelf-body" role="tabpanel">${body}</div>
  </section>`;
});
