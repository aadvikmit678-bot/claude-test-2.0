/* Cut room: pins. A pin attaches a trimmed reference or a saved preset to a script line, a look slot or a review note,
   and says what to take from it. */
function PinCard({ pin, onChange, onRemove, onOpen, onSave, onTrim, stack }) {
  useStore();
  const info = pinInfo(pin);
  const take = pin.take && pin.take.length ? pin.take : ["all"];
  const toggle = (k) => {
    let next;
    if (k === "all") next = ["all"];
    else {
      const cur = take.filter((x) => x !== "all");
      next = cur.includes(k) ? cur.filter((x) => x !== k) : cur.concat(k);
      if (!next.length) next = ["all"];
    }
    onChange(Object.assign({}, pin, { take: next }));
  };
  return html`<div className=${cx("pin", stack && "stack")}>
    <${Clip}
      poster=${info.poster}
      video=${info.video}
      range=${info.range}
      placeholder=${pin.kind === "preset" ? (info.missing ? "Missing" : "") : info.missing ? "Missing" : info.video ? "" : "Link only"}
      tag=${pin.kind === "preset" ? "Preset" : null}
      onClick=${onOpen}
      label=${"Open " + info.title}
    />
    <div style=${{ minWidth: 0 }}>
      <div className="title">
        <span className="grow">${info.title}</span>
        ${onRemove && html`<button className="btn icon small quiet" style=${{ margin: "-3px -4px 0 0" }} onClick=${onRemove} aria-label="Remove this pin"><${Icon} name="x" size="14" /></button>`}
      </div>
      <div className="sub">${info.sub}</div>
      ${onChange &&
      html`${pin.kind === "ref" &&
        html`<div className="seg" role="group" aria-label="How close to the reference">
          <button aria-pressed=${pin.match !== "feel"} title="Frame by frame, every value matched" onClick=${() => onChange(Object.assign({}, pin, { match: "exact" }))}>Exact</button>
          <button aria-pressed=${pin.match === "feel"} title="The vibe, with your direction on top" onClick=${() => onChange(Object.assign({}, pin, { match: "feel" }))}>Feel</button>
        </div>`}
        ${!stack &&
        html`<div className="takes" role="group" aria-label="What to take from it">
          ${TAKES.map(([k, name]) => html`<button key=${k} className="chip" aria-pressed=${take.includes(k)} onClick=${() => toggle(k)}>${name}</button>`)}
        </div>`}
        <${Field}
          className="bare muted"
          multiline
          value=${pin.note}
          placeholder="What to take, or what to change"
          ariaLabel="Note on this pin"
          onCommit=${(v) => onChange(Object.assign({}, pin, { note: v }))}
        />
        ${pin.kind === "ref" &&
        !info.missing &&
        (onTrim || onSave) &&
        html`<div className="row wrapping" style=${{ gap: 14 }}>
          ${onTrim && html`<button className="linkish" onClick=${onTrim}><${Icon} name="cut" size="13" />Change the part</button>`}
          ${onSave && html`<button className="linkish" onClick=${onSave}><${Icon} name="save" size="13" />Save as a preset</button>`}
        </div>`}`}
      ${!onChange && pin.note && html`<div className="muted" style=${{ fontSize: 13, marginTop: 4 }}>${pin.note}</div>`}
    </div>
  </div>`;
}
function MiniPin({ pin, onOpen, onRemove }) {
  const info = pinInfo(pin);
  return html`<span className="minipin">
    <${Clip} poster=${info.poster} video=${info.video} range=${info.range} placeholder="" onClick=${onOpen} label=${"Open " + info.title} />
    <span>${info.title}${pin.kind === "ref" && info.range ? " \u00b7 " + fmtRange(pin.in, pin.out) : ""}</span>
    ${onRemove && html`<button className="btn icon small quiet" style=${{ width: 20, height: 20 }} onClick=${onRemove} aria-label="Remove"><${Icon} name="x" size="12" /></button>`}
  </span>`;
}

/* The saved cut of a reference that a marked range is, if it is one: its name then goes with the pin. */
const cutAt = (r, range) => (range && r && (r.cuts || []).find((c) => Math.abs(range.in - c.in) < 0.005 && Math.abs(range.out - c.out) < 0.005)) || null;
/* The player for one reference, with its saved cuts in a row above it (unless the page around it lists them already). */
function TrimPane({ refDoc, range, setRange, apiRef, noCuts }) {
  const cuts = noCuts ? [] : refDoc.cuts || [];
  const tall = refDoc.w && refDoc.h && refDoc.h > refDoc.w;
  return html`<div>
    ${cuts.length > 0 &&
    html`<div className="cutstrip" role="group" aria-label="Saved cuts">
      ${cuts.map(
        (c) =>
          html`<button
            key=${c.id}
            aria-pressed=${cutAt({ cuts: [c] }, range) === c}
            onClick=${() => {
              setRange({ in: c.in, out: c.out });
              apiRef && apiRef.current && apiRef.current.seek(c.in);
            }}
          >
            <${PinThumb} pin=${{ kind: "ref", refId: refDoc.id, in: c.in, out: c.out }} />
            <span className="nm">${c.name || "Cut"}</span>
            <span className="mono">${fmtRange(c.in, c.out)}</span>
          </button>`,
      )}
    </div>`}
    <${Player} video=${refDoc.video} poster=${refDoc.poster} strip=${refDoc.strip} fps=${refDoc.fps || 30} dur=${refDoc.dur} w=${refDoc.w} h=${refDoc.h} range=${range} onRange=${setRange} apiRef=${apiRef} maxVh=${tall ? 0.56 : 0.6} />
    <p className="faint" style=${{ fontSize: 12.5, marginTop: 8 }}>
      Space plays. Arrow keys step one frame, with Shift ten. I and O mark the range. Drag the yellow handles to adjust it.
    </p>
  </div>`;
}

/* Choose what to pin: a range of a reference, a whole reference, or a preset. */
function Picker({ target, tab: tab0, onPick, onClose, looksFirst, refsOnly, changing, startRef, startRange }) {
  useStore();
  const [tab, setTab] = useState(tab0 || "refs");
  const [q, setQ] = useState("");
  const [rid, setRid] = useState(startRef || null);
  const [range, setRange] = useState(startRange || null);
  const [link, setLink] = useState("");
  const [manual, setManual] = useState({ in: "", out: "" });
  const papi = useRef(null);
  const refs = col("refs")
    .slice()
    .sort((a, b) => (a.status === "ready" ? 0 : 1) - (b.status === "ready" ? 0 : 1) || (b.addedAt || 0) - (a.addedAt || 0));
  const presets = col("presets")
    .filter((p) => p.status !== "in-progress" && p.status !== "archived")
    .slice()
    .sort((a, b) => (looksFirst ? (a.kind === "look" ? 0 : 1) - (b.kind === "look" ? 0 : 1) : 0) || presetTitle(a).localeCompare(presetTitle(b)));
  const match = (s) => !q || String(s || "").toLowerCase().includes(q.toLowerCase());
  const cur = rid && byId("refs", rid);
  const openRef = (r) => {
    setRid(r.id);
    const c = (r.cuts || [])[0];
    setRange(c ? { in: c.in, out: c.out } : null);
    setManual({ in: "", out: "" });
  };
  const addLink = () => {
    const ls = parseLinks(link);
    if (!ls.length) {
      toast("That doesn\u2019t look like a link. Paste the reel\u2019s full address, starting with https://", "bad");
      return;
    }
    const fresh = ls.filter((l) => !byId("refs", l.id));
    // handed to Claude in this same click, so the videos are on their way while you carry on
    if (fresh.length) askFetch(fresh);
    setLink("");
    actions.addRefLinks(ls).then((ids) => {
      if (ids.length === 1) {
        setRid(ids[0]);
        setRange(null);
      }
    });
  };
  const head = html`${cur && html`<button className="btn icon quiet" onClick=${() => setRid(null)} aria-label="Back to all references"><${Icon} name="back" /></button>`}
    <h2>${cur ? refTitle(cur) : "Pin to " + target}</h2>
    ${!cur &&
    !refsOnly &&
    html`<div className="tabs" role="tablist" style=${{ marginLeft: 10 }}>
      <button role="tab" aria-selected=${tab === "refs"} onClick=${() => setTab("refs")}>References</button>
      <button role="tab" aria-selected=${tab === "presets"} onClick=${() => setTab("presets")}>Presets</button>
    </div>`}`;

  let body;
  if (cur) {
    const cut = cutAt(cur, range);
    const named = cut ? { cutId: cut.id, name: cut.name || "" } : null;
    const mIn = parseFloat(manual.in);
    const mOut = parseFloat(manual.out);
    const manualOk = isFinite(mIn) && isFinite(mOut) && mOut > mIn;
    body =
      cur.status === "ready" && cur.video
        ? html`<${TrimPane} refDoc=${cur} range=${range} setRange=${setRange} apiRef=${papi} />
            <div className="row wrapping" style=${{ marginTop: 14 }}>
              <button className="btn primary" disabled=${!range} onClick=${() => onPick(Object.assign({ kind: "ref", refId: cur.id, in: range.in, out: range.out }, named))}>
                <${Icon} name="pin" />${!range ? "Mark a range to pin it" : changing ? "Use " + fmtRange(range.in, range.out) + " on " + target : "Pin " + fmtRange(range.in, range.out) + " to " + target}
              </button>
              <button className="btn" onClick=${() => onPick({ kind: "ref", refId: cur.id })}>${changing ? "Use the whole video" : "Pin the whole video"}</button>
            </div>`
        : html`<div className="notice warn" style=${{ marginBottom: 14 }}>
              <span className="grow">This reference is a link only, so there is no preview to trim yet. Type the part you mean, or pin the whole reel. Claude fetches the video when it builds.</span>
              ${httpsOnly(cur.url) && html`<a className="btn small" href=${cur.url} target="_blank" rel="noopener">Open the reel <${Icon} name="ext" size="14" /></a>`}
            </div>
            <div className="row wrapping">
              <label className="label" htmlFor="m-in">From (s)</label>
              <input id="m-in" className="input mono" style=${{ width: 90 }} inputMode="decimal" value=${manual.in} onChange=${(e) => setManual({ in: e.target.value, out: manual.out })} placeholder="10" />
              <label className="label" htmlFor="m-out">To (s)</label>
              <input id="m-out" className="input mono" style=${{ width: 90 }} inputMode="decimal" value=${manual.out} onChange=${(e) => setManual({ in: manual.in, out: e.target.value })} placeholder="15" />
              <button className="btn primary" disabled=${!manualOk} onClick=${() => onPick({ kind: "ref", refId: cur.id, in: mIn, out: mOut })}><${Icon} name="pin" />Pin that part</button>
              <button className="btn" onClick=${() => onPick({ kind: "ref", refId: cur.id })}>Pin the whole reel</button>
            </div>`;
  } else if (tab === "refs") {
    const list = refs.filter((r) => match(refTitle(r)) || match(r.url) || (r.cuts || []).some((c) => match(c.name)));
    body = html`<div className="addref" style=${{ marginBottom: 18 }}>
        <input className="input" placeholder="Paste one or more reel links" aria-label="New reference links" value=${link} onChange=${(e) => setLink(e.target.value)} onKeyDown=${(e) => e.key === "Enter" && addLink()} />
        <button className="btn" onClick=${addLink} disabled=${!link.trim()}>${parseLinks(link).length > 1 ? "Add " + parseLinks(link).length + " links" : "Add link"}</button>
        <input className="input" style=${{ width: 180 }} placeholder="Search" aria-label="Search references" value=${q} onChange=${(e) => setQ(e.target.value)} />
      </div>
      ${list.length === 0
        ? html`<p className="muted">${refs.length ? "Nothing matches that search." : "No references yet. Paste a reel link above, or add videos in References."}</p>`
        : html`<div className="grid">
            ${list.map(
              (r) =>
                html`<div className="card" key=${r.id}>
                  <${Clip}
                    poster=${r.poster}
                    video=${r.video}
                    placeholder=${r.status === "ready" ? "" : refState(r)}
                    badge=${fmtDur(r.dur)}
                    onClick=${() => openRef(r)}
                    label=${"Trim " + refTitle(r)}
                  />
                  <div>
                    <div className="name">${refTitle(r)}</div>
                    <div className="meta">${SOURCE_NAME[r.source] || "Reference"}${r.fps ? " \u00b7 " + r.fps + " fps" : ""}</div>
                  </div>
                  ${(r.cuts || []).length > 0 &&
                  html`<div className="row wrapping" style=${{ gap: 4 }}>
                    ${r.cuts.map(
                      (c) =>
                        html`<button key=${c.id} className="chip" title=${c.note || ""} onClick=${() => onPick({ kind: "ref", refId: r.id, cutId: c.id, in: c.in, out: c.out, name: c.name || "" })}>
                          <${Icon} name="pin" size="12" />${c.name || fmtRange(c.in, c.out)}
                        </button>`,
                    )}
                  </div>`}
                </div>`,
            )}
          </div>`}`;
  } else {
    const list = presets.filter((p) => match(presetTitle(p)) || match(p.what) || match(p.id) || match(p.category) || match(p.source && p.source.edit));
    body = html`<div className="filters">
        <input className="input" placeholder="Search presets" aria-label="Search presets" value=${q} onChange=${(e) => setQ(e.target.value)} />
      </div>
      ${list.length === 0
        ? html`<p className="muted">${presets.length ? "Nothing matches that search." : "No presets saved yet. Ask Claude to save a finished moment as a preset."}</p>`
        : html`<div className="grid">
            ${list.map(
              (p) =>
                html`<button className="card" key=${p.id} onClick=${() => onPick({ kind: "preset", presetId: p.id })}>
                  <${Clip} ...${presetClip(p)} placeholder=${presetTitle(p)} tag=${p.kind === "look" ? "Look" : null} />
                  <div>
                    <div className="name serif">${presetTitle(p)}</div>
                    <div className="meta">${presetFrom(p)}</div>
                    <div className="sum">${p.what}</div>
                  </div>
                </button>`,
            )}
          </div>`}`;
  }
  return html`<${Overlay} title=${"Pin to " + target} onClose=${onClose} head=${head}>${body}<//>`;
}

/* Choose where a preset or a marked range goes: a line of the open project, or one of its look slots. */
function LineChooser({ pid, what, onChoose, onClose }) {
  useStore();
  const p = byId("projects", pid);
  const lines = col("projects/" + pid + "/lines")
    .slice()
    .sort(byN);
  const secs = sectionsOf(col("projects/" + pid + "/sections"));
  return html`<${Overlay} title=${"Pin " + what + " to\u2026"} onClose=${onClose} narrow>
    ${!p
      ? html`<p className="muted">Open or create a project on the Board first.</p>`
      : html`<div className="label" style=${{ marginBottom: 6 }}>${p.name} \u00b7 whole video</div>
          <div className="row wrapping" style=${{ marginBottom: 18 }}>
            ${LOOK_SLOTS.map(([k, name]) => html`<button key=${k} className="chip" onClick=${() => onChoose({ slot: k, label: name })}>${name}</button>`)}
          </div>
          <div className="label" style=${{ marginBottom: 2 }}>A line</div>
          ${lines.length === 0 && html`<p className="muted">This project has no lines yet.</p>`}
          <div className="rowlist">
            ${lines.map(
              (l, i) =>
                html`<button key=${l.id} className="rowitem" style=${{ width: "100%", background: "transparent", border: 0, borderBottom: "1px solid var(--line)", textAlign: "left", color: "inherit" }} onClick=${() => onChoose({ line: l.id, label: "L" + String(i + 1).padStart(2, "0") })}>
                  <span className="mono muted">L${String(i + 1).padStart(2, "0")}</span>
                  <span className="grow">${l.text || html`<span className="faint">Empty line</span>`}</span>
                  ${(l.pins || []).length > 0 && html`<span className="faint mono">${plural(l.pins.length, "pin")}</span>`}
                </button>`,
            )}
          </div>
          ${secs.length > 0 &&
          html`<div className="label" style=${{ margin: "18px 0 2px" }}>A section marked on the timeline</div>
            <div className="rowlist">
              ${secs.map(
                (s, i) =>
                  html`<button key=${s.id} className="rowitem" style=${{ width: "100%", background: "transparent", border: 0, borderBottom: "1px solid var(--line)", textAlign: "left", color: "inherit" }} onClick=${() => onChoose({ section: s.id, label: secLabel(i) })}>
                    <span className="mono muted">${secLabel(i)}</span>
                    <span className="grow">${saidIn(lines, s.t0, s.t1) || s.note || html`<span className="faint">No words here</span>`}</span>
                    <span className="faint mono">${fmtRange(s.t0, s.t1)}</span>
                  </button>`,
              )}
            </div>`}`}
  <//>`;
}
