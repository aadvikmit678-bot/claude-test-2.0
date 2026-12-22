/* Cut room: the board. One project: the whole-video look, then the script line by line, each line with what it
   should look like (a trimmed reference, a preset, words, pictures). */
function splitScript(txt) {
  const t = String(txt || "")
    .replace(/\r/g, "")
    .trim();
  if (!t) return [];
  const byNl = t
    .split(/\n+/)
    .map((s) => s.trim())
    .filter(Boolean);
  if (byNl.length >= 3) return byNl;
  const parts = t.replace(/\s+/g, " ").match(/[^.!?\u2026]+(?:[.!?\u2026]+["\u201D\u2019)]*|$)/g) || [t];
  return parts.map((s) => s.trim()).filter(Boolean);
}
const lineLabel = (i) => "L" + String(i + 1).padStart(2, "0");
const lineState = (l) => l.status || ((l.pins || []).length || (l.note || "").trim() || (l.images || []).length ? "planned" : "");

/* Ask Claude for one line or one marked section. */
function askBuild(p, kind, d, label) {
  const changes = d.status === "changes";
  const what = kind === "line" ? "line " + label + ' ("' + (d.text || "").slice(0, 80) + '")' : "section " + label + " (" + fmtRange(d.t0, d.t1) + ")";
  sendToClaude(
    { action: kind === "line" ? "build_line" : "build_section", project: p.id, [kind]: d.id, label: (changes ? "Change " : "Build ") + label + " of " + (p.name || "the edit") },
    (changes ? "change " : "build ") + what + ' of the project "' + p.name + '" (project ' + p.id + ", " + kind + " " + d.id + "). Read its pins and direction from the board with the cut-room skill" + (isNum(d.t0) ? ", and put the finished part on the timeline." : "."),
  );
}

function planText(p, lines, secs) {
  const out = [];
  out.push("EDIT PLAN: " + p.name + " (" + p.format + ", " + p.fps + " fps)");
  if (p.drive) out.push("Footage: " + p.drive);
  if (p.repo) out.push("Project folder: " + p.repo);
  const look = p.look || {};
  const lp = look.preset && byId("presets", look.preset);
  out.push("", "WHOLE VIDEO");
  if (lp) out.push("- Look preset: " + presetTitle(lp) + " (" + lp.id + ")");
  LOOK_SLOTS.forEach(([k, name]) => {
    const list = (look.slots && Array.isArray(look.slots[k]) && look.slots[k]) || [];
    list.forEach((pin) => out.push("- " + name + ": " + describePin(pin)));
  });
  if (look.note) out.push("- Notes: " + look.note);
  out.push("", "LINE BY LINE");
  lines.forEach((l, i) => {
    out.push(lineLabel(i) + (isNum(l.t0) ? " [" + fmtRange(l.t0, l.t1) + "]" : "") + "  " + (l.text || ""));
    (l.pins || []).forEach((pin) => out.push("    " + (pin.kind === "preset" ? "preset: " : "reference: ") + describePin(pin)));
    if (l.note) out.push("    direction: " + l.note);
    if ((l.images || []).length) out.push("    pictures: " + l.images.length + " on the board");
    if (!lineState(l)) out.push("    (nothing set: Claude decides, in the whole-video look)");
  });
  if (secs && secs.length) out.push("", "SECTIONS MARKED ON THE TIMELINE (they win over the lines they cross)");
  (secs || []).forEach((s, i) => {
    out.push(secLabel(i) + " [" + fmtRange(s.t0, s.t1) + "]  " + saidIn(lines, s.t0, s.t1));
    (s.pins || []).forEach((pin) => out.push("    " + (pin.kind === "preset" ? "preset: " : "reference: ") + describePin(pin)));
    if (s.note) out.push("    direction: " + s.note);
    if ((s.images || []).length) out.push("    pictures: " + s.images.length + " on the board");
  });
  return out.join("\n");
}

function PasteScript({ pid, lines, onClose }) {
  const [txt, setTxt] = useState("");
  const parts = useMemo(() => splitScript(txt), [txt]);
  const add = async () => {
    let n = lines.length ? Math.max.apply(null, lines.map((l) => l.n || 0)) : 0;
    onClose();
    for (const s of parts) {
      n += 1;
      await actions.addLine(pid, s, n);
    }
    touchProject(pid);
    toast(plural(parts.length, "line") + " added.");
  };
  return html`<${Overlay} title="Paste the script" onClose=${onClose} narrow>
    <p className="muted" style=${{ marginBottom: 10 }}>Each sentence becomes a line. If you paste it with line breaks, each break becomes a line instead.</p>
    <textarea id="script-paste" className="area" style=${{ minHeight: 220, overflow: "auto" }} autoFocus placeholder="This is the most dangerous man in Silicon Valley, and he walks into the Pentagon dressed like he\u2019s headed to the beach. Flip-flops, shorts, Hawaiian shirt." value=${txt} onChange=${(e) => setTxt(e.target.value)}></textarea>
    <div className="row" style=${{ marginTop: 12 }}>
      <span className="muted">${parts.length ? plural(parts.length, "line") : "Nothing to add yet"}</span>
      <span className="sp"></span>
      <button className="btn" onClick=${onClose}>Cancel</button>
      <button className="btn primary" disabled=${!parts.length} onClick=${add}>Add ${parts.length ? plural(parts.length, "line") : "lines"}</button>
    </div>
  <//>`;
}

function LookSection({ p, ui }) {
  const look = p.look || {};
  const slots = look.slots || {};
  const lp = look.preset && byId("presets", look.preset);
  const pinsOf = (k) => (Array.isArray(slots[k]) ? slots[k] : []);
  // each slot is a list (a list is replaced whole on save, so a removed pin leaves nothing behind)
  const save = (data) => actions.patchProject(p.id, { look: Object.assign({}, data) });
  const setSlot = (k, list) => save({ slots: { [k]: list } });
  const addTo = (k, tab, take) =>
    ui.pick({
      target: LOOK_SLOTS.find((x) => x[0] === k)[1].toLowerCase(),
      tab,
      looksFirst: true,
      onPick: (np) => setSlot(k, pinsOf(k).concat(Object.assign({ id: uid(), take: [take], note: "" }, np))),
    });
  return html`<section className="section" aria-labelledby="look-h">
    <div className="section-head">
      <h2 className="section-title" id="look-h">The whole video</h2>
      <span className="muted">What every line inherits unless the line says otherwise.</span>
      <span className="sp"></span>
      ${lp
        ? html`<span className="row"><span className="label">Look</span><${MiniPin} pin=${{ kind: "preset", presetId: lp.id }} onOpen=${() => ui.openPreset(lp.id)} onRemove=${() => save({ preset: null })} /></span>`
        : html`<button className="btn small" onClick=${() => ui.pick({ target: "the whole video", tab: "presets", looksFirst: true, onPick: (pin) => (pin.kind === "preset" ? save({ preset: pin.presetId }) : setSlot("type", pinsOf("type").concat(Object.assign({ id: uid(), take: ["all"], note: "" }, pin)))) })}>
            <${Icon} name="plus" size="14" />Start from a look preset
          </button>`}
    </div>
    <div className="look">
      ${LOOK_SLOTS.map(([k, name, hint]) => {
        const list = pinsOf(k);
        return html`<div className="slot" key=${k}>
          <div>
            <h4>${name}</h4>
            <div className="hint">${hint}</div>
          </div>
          ${list.map(
            (pin) =>
              html`<${PinCard}
                key=${pin.id}
                stack
                pin=${pin}
                onChange=${(np) => setSlot(k, list.map((x) => (x.id === pin.id ? np : x)))}
                onRemove=${() => setSlot(k, list.filter((x) => x.id !== pin.id))}
                onOpen=${() => ui.openPin(pin)}
                onSave=${() => ui.savePreset({ refId: pin.refId, in: pin.in, out: pin.out, name: pin.name || "", note: pin.note || "", match: pin.match })}
              />`,
          )}
          <div className="pin-add">
            <button className="btn small" onClick=${() => addTo(k, "refs", k)}><${Icon} name="cut" size="14" />Reference</button>
            <button className="btn small" onClick=${() => addTo(k, "presets", "all")}><${Icon} name="plus" size="14" />Preset</button>
          </div>
        </div>`;
      })}
    </div>
    <div style=${{ marginTop: 12, maxWidth: 820 }}>
      <${Field} multiline minRows="2" value=${look.note} placeholder="Anything else about the whole video: slow and subtle, no zoom pushes, white glow only, cut on the word\u2026" ariaLabel="Notes on the whole video" onCommit=${(v) => save({ note: v })} />
    </div>
  </section>`;
}

/* The pins of a line or a section, with the buttons that add one. */
function PinList({ pins, setPins, label, line, direction, ui, children }) {
  const add = (tab) =>
    ui.pick({
      target: label,
      line,
      tab,
      onPick: (np) => {
        setPins(pins.concat(asPin(np)));
        toast("Pinned to " + label + ".");
      },
    });
  return html`<div className="pins">
    ${pins.map(
      (pin) =>
        html`<${PinCard}
          key=${pin.id}
          pin=${pin}
          onChange=${(np) => setPins(pins.map((x) => (x.id === pin.id ? np : x)))}
          onRemove=${() => setPins(pins.filter((x) => x.id !== pin.id))}
          onOpen=${() => ui.openPin(pin)}
          onTrim=${() => ui.trimPin(pin, label, (np) => setPins(pins.map((x) => (x.id === pin.id ? retrim(pin, np) : x))))}
          onSave=${() => ui.savePreset({ refId: pin.refId, in: pin.in, out: pin.out, name: pin.name || "", note: pin.note || direction || "", match: pin.match })}
        />`,
    )}
    ${children}
    <div className="pin-add">
      <button className="btn small" onClick=${() => add("refs")}><${Icon} name="cut" size="14" />Reference</button>
      <button className="btn small" onClick=${() => add("presets")}><${Icon} name="plus" size="14" />Preset</button>
    </div>
  </div>`;
}
const StatusPick = ({ state, label, onPick }) =>
  html`<${Menu}
    className=${cx("pill", "pick", state)}
    label=${LINE_STATUS[state]}
    ariaLabel=${"Status of " + label + ": " + LINE_STATUS[state]}
    align="left"
    items=${Object.keys(LINE_STATUS).map((k) => ({ label: LINE_STATUS[k], onClick: () => onPick(k === "planned" ? "" : k) }))}
  />`;
const WasBuilt = ({ d, state }) =>
  d.built && (d.built.note || d.built.version)
    ? html`<div className=${cx("wasbuilt", state === "approved" && "approved", state === "changes" && "changes")}><span className="mono">${d.built.version ? d.built.version + " \u00b7 " : ""}</span>${d.built.note || "Built."}</div>`
    : null;

function LineCard({ pid, line, i, lines, ui, cut }) {
  const state = lineState(line);
  const patch = (data) => {
    actions.patchLine(pid, line.id, data);
    touchProject(pid);
  };
  const pins = line.pins || [];
  const setPins = (next) => patch({ pins: next });
  const intake = useImageIntake((id) => actions.patchLine(pid, line.id, { images: ((byId("projects/" + pid + "/lines", line.id) || line).images || []).concat(id) }));
  const swap = (j) => {
    const other = lines[j];
    if (!other) return;
    actions.patchLine(pid, line.id, { n: other.n });
    actions.patchLine(pid, other.id, { n: line.n });
  };
  const addBelow = () => {
    const next = lines[i + 1];
    actions.addLine(pid, "", next ? ((line.n || 0) + (next.n || 0)) / 2 : (line.n || 0) + 1);
  };
  const label = lineLabel(i);
  const menu = [
    { icon: "send", label: line.status === "changes" ? "Send this line to Claude" : "Build this line with Claude", hint: "Claude reads its pins and direction from the board", onClick: () => askBuild(ui.project, "line", line, label) },
    { icon: "save", label: "Save what was built as a preset", hint: "Claude writes up how this line was made, with its reference and your notes", onClick: () => sendToClaude({ action: "save_preset", project: pid, line: line.id, label: "Save " + label + " as a preset" }, 'save line ' + label + ' ("' + (line.text || "").slice(0, 80) + '") of the project "' + ui.project.name + '" as a preset (project ' + pid + ", line " + line.id + "). Use the cut-room skill.") },
    "-",
    { icon: "up", label: "Move up", disabled: i === 0, onClick: () => swap(i - 1) },
    { icon: "down", label: "Move down", disabled: i === lines.length - 1, onClick: () => swap(i + 1) },
    { icon: "plus", label: "Add a line below", onClick: addBelow },
  ];
  return html`<article className="line" data-row=${line.id} onDrop=${intake.onDrop} onDragOver=${intake.onDragOver} aria-label=${"Line " + label}>
    <div className="num">
      <span>${label}</span>
      ${isNum(line.t0) && html`<span className="vo">${fmtRange(line.t0, line.t1)}</span>`}
    </div>
    <div style=${{ minWidth: 0 }}>
      <${ScriptLine} pid=${pid} line=${line} where="board" className="text" placeholder="The words of this line" />
      <div className="dir" onPaste=${intake.onPaste}>
        <${Field} multiline value=${line.note} placeholder="What should happen on this line? Paste a screenshot here too." ariaLabel=${"Direction for " + label} onCommit=${(v) => patch({ note: v })} />
      </div>
      <${Images} ids=${line.images} onRemove=${(id) => patch({ images: (line.images || []).filter((x) => x !== id) })} />
      <${WasBuilt} d=${line} state=${state} />
      <div className="tools">
        ${state && html`<${StatusPick} state=${state} label=${label} onPick=${(k) => patch({ status: k })} />`}
        <${Menu} className="btn small quiet" icon="dots" ariaLabel=${"More for " + label} align="left" items=${menu} />
        <${FileButton} className="btn small quiet" accept="image/*" multiple onFiles=${intake.take} ariaLabel="Add a picture"><${Icon} name="image" />Picture<//>
        <${ConfirmButton} label="Delete" icon="trash" confirmLabel="Click again to delete the line" ariaLabel=${"Delete " + label} onConfirm=${() => actions.removeLine(pid, line.id)} />
      </div>
    </div>
    <${PinList} pins=${pins} setPins=${setPins} label=${label} line=${line.id} direction=${line.note} ui=${ui}>
      ${cut &&
      isNum(line.t0) &&
      isNum(line.t1) &&
      line.t1 > line.t0 &&
      html`<div className="pin ours">
        <${Clip}
          poster=${(line.built && line.built.poster) || cut.poster}
          video=${cut.video}
          range=${{ in: line.t0, out: line.t1 }}
          tag="Ours"
          onClick=${() => ui.compare({ pin: pins.find((x) => x.kind === "ref") || null, cut, line, label })}
          label=${"Compare " + label + " with its reference"}
        />
        <div style=${{ minWidth: 0 }}>
          <div className="title"><span className="grow">Ours \u00b7 ${cut.label}</span></div>
          <div className="sub">${fmtRange(line.t0, line.t1)}</div>
          <button className="btn small" style=${{ marginTop: 6 }} onClick=${() => ui.compare({ pin: pins.find((x) => x.kind === "ref") || null, cut, line, label })}>Compare with the reference</button>
        </div>
      </div>`}
    <//>
  </article>`;
}

/* A section marked on the timeline: any moment to any other, with the same pins and direction as a line. */
function SectionCard({ pid, s, label, said, ui }) {
  const state = lineState(s);
  const patch = (data) => {
    actions.patchSection(pid, s.id, data);
    touchProject(pid);
  };
  const intake = useImageIntake((id) => patch({ images: ((byId("projects/" + pid + "/sections", s.id) || s).images || []).concat(id) }));
  return html`<article className="line" onDrop=${intake.onDrop} onDragOver=${intake.onDragOver} aria-label=${"Section " + label}>
    <div className="num"><span>${label}</span><span className="vo">${fmtRange(s.t0, s.t1)}</span></div>
    <div style=${{ minWidth: 0 }}>
      ${said && html`<p className="text">${said}</p>`}
      <div className="dir" onPaste=${intake.onPaste} style=${said ? undefined : { marginTop: 0 }}>
        <${Field} multiline value=${s.note} placeholder="What should happen in this section?" ariaLabel=${"Direction for " + label} onCommit=${(v) => patch({ note: v })} />
      </div>
      <${Images} ids=${s.images} onRemove=${(id) => patch({ images: (s.images || []).filter((x) => x !== id) })} />
      <${WasBuilt} d=${s} state=${state} />
      <div className="tools">
        ${state && html`<${StatusPick} state=${state} label=${label} onPick=${(k) => patch({ status: k })} />`}
        <button className="btn small quiet" disabled=${!state} onClick=${() => askBuild(ui.project, "section", s, label)}><${Icon} name="send" />Send to Claude</button>
        <${FileButton} className="btn small quiet" accept="image/*" multiple onFiles=${intake.take} ariaLabel="Add a picture"><${Icon} name="image" />Picture<//>
        <${ConfirmButton} label="Delete" icon="trash" confirmLabel="Click again to delete the section" ariaLabel=${"Delete " + label} onConfirm=${() => actions.removeSection(pid, s.id)} />
      </div>
    </div>
    <${PinList} pins=${s.pins || []} setPins=${(next) => patch({ pins: next })} label=${label} direction=${s.note} ui=${ui} />
  </article>`;
}

function BoardView({ pid, ui }) {
  useStore();
  const p = byId("projects", pid);
  const path = linesAt(pid);
  const lines = linesOf(pid);
  const [paste, setPaste] = useState(false);
  if (!p) return null;
  const cuts = col("projects/" + pid + "/cuts")
    .slice()
    .sort((a, b) => (a.addedAt || 0) - (b.addedAt || 0));
  const cut = cuts[cuts.length - 1] || null;
  const planned = lines.filter((l) => lineState(l)).length;
  const built = lines.filter((l) => ["built", "approved"].includes(lineState(l))).length;
  const secs = sectionsOf(col("projects/" + pid + "/sections"));
  const links = col("refs").filter((r) => r.status === "link");
  const sendItems = [
    { icon: "send", label: "Build the whole edit", hint: "Claude reads the look, every line and its pins from the board", onClick: () => sendToClaude({ action: "build", project: pid, label: "Build \u201C" + p.name + "\u201D from the board" }, 'build the project "' + p.name + '" (project ' + pid + "). Read its look, lines and pins from the board with the cut-room skill, then build it.") },
    { icon: "check", label: "Build only the lines not built yet", hint: plural(lines.length - built, "line") + " to go", disabled: lines.length - built === 0, onClick: () => sendToClaude({ action: "build_open", project: pid, label: "Build the open lines of \u201C" + p.name + "\u201D" }, 'build the lines not built yet in the project "' + p.name + '" (project ' + pid + "). Use the cut-room skill.") },
    { icon: "link", label: "Fetch the link-only references", hint: links.length ? plural(links.length, "reel") + " waiting for a preview" : "Every reference has its video", disabled: !links.length, onClick: () => sendToClaude({ action: "fetch_refs", refs: links.map((r) => r.id), label: "Fetch " + plural(links.length, "reference") }, "fetch the link-only references (" + links.map((r) => r.url).join(", ") + ") and put their videos on the board. Use the cut-room skill.") },
    "-",
    { icon: "copy", label: "Copy the plan as text", hint: "Every line with its references, presets and directions", onClick: () => copyText(planText(p, lines, secs), "Plan copied.") },
  ];
  const delProject = async () => {
    for (const sub of ["lines", "sections", "clips", "cuts", "notes"]) for (const d of col("projects/" + pid + "/" + sub)) await api.remove("projects/" + pid + "/" + sub + "/" + d.id);
    await api.remove("projects/" + pid);
    ui.setProject(null);
    toast("Project deleted.");
  };
  return html`<main className="wrap page">
    <div className="page-head">
      <div className="grow">
        <${Field} className="bare page-title" value=${p.name} ariaLabel="Project name" placeholder="Name this edit" onCommit=${(v) => actions.patchProject(pid, { name: v || "Untitled edit" })} />
        <div className="proj-meta">
          <select className="select" aria-label="Frame shape" value=${p.format || "16:9"} onChange=${(e) => actions.patchProject(pid, { format: e.target.value })}>
            ${["16:9", "9:16", "1:1", "4:5", "4:3"].map((f) => html`<option key=${f}>${f}</option>`)}
          </select>
          <select className="select" aria-label="Frame rate" value=${String(p.fps || 30)} onChange=${(e) => actions.patchProject(pid, { fps: parseInt(e.target.value, 10) })}>
            ${[24, 25, 30, 60].map((f) => html`<option key=${f} value=${String(f)}>${f} fps</option>`)}
          </select>
          <span className="muted">${lines.length ? planned + " of " + plural(lines.length, "line") + " directed" + (built ? " \u00b7 " + built + " built" : "") : "No lines yet"}</span>
          ${lines.length > 0 && html`<span className="progress" aria-hidden="true"><i style=${{ width: Math.round((planned / lines.length) * 100) + "%" }}></i></span>`}
        </div>
      </div>
      <${Menu} label="Send to Claude" primary items=${sendItems} />
    </div>
    <div className="proj-fields">
      <div className="fieldset">
        <label className="label" htmlFor="p-drive">Footage (Drive folder or links)</label>
        <${Field} id="p-drive" value=${p.drive} placeholder="https://drive.google.com/drive/folders/\u2026" onCommit=${(v) => actions.patchProject(pid, { drive: v })} />
      </div>
      <div className="fieldset">
        <label className="label" htmlFor="p-repo">Project folder in the repo (Claude fills this in)</label>
        <${Field} id="p-repo" className="input mono" value=${p.repo} placeholder="max-verstappen/edit" onCommit=${(v) => actions.patchProject(pid, { repo: v })} />
      </div>
    </div>

    <${LookSection} p=${p} ui=${ui} />

    <section className="section" aria-labelledby="lines-h">
      <div className="section-head">
        <h2 className="section-title" id="lines-h">Line by line</h2>
        <span className="muted">Pin a part of a reel or a preset to a line, and say what to take from it. Enter in the words starts a new line there.</span>
        <span className="sp"></span>
        <button className="btn small" onClick=${() => setPaste(true)}><${Icon} name="note" size="14" />Paste script</button>
      </div>
      ${!ready(path)
        ? html`<div className="skel"></div>
            <div className="skel" style=${{ maxWidth: 300 }}></div>`
        : lines.length === 0
          ? html`<div className="empty">
              <h3>Start with the script</h3>
              <p>Paste it and each sentence becomes a line. Then give a line a reference: paste a reel, take the part you mean, and say what to copy from it.</p>
              <div className="row">
                <button className="btn primary" onClick=${() => setPaste(true)}>Paste script</button>
                <button className="btn" onClick=${() => actions.addLine(pid, "", 1)}>Add one line</button>
              </div>
            </div>`
          : html`<div className="lines">${lines.map((l, i) => html`<${LineCard} key=${l.id} pid=${pid} line=${l} i=${i} lines=${lines} ui=${ui} cut=${cut} />`)}</div>
              <div className="row" style=${{ marginTop: 14 }}>
                <button className="btn small" onClick=${() => actions.addLine(pid, "", (lines[lines.length - 1].n || 0) + 1)}><${Icon} name="plus" size="14" />Add line</button>
                <span className="sp"></span>
                <${ConfirmButton} label="Delete this project" confirmLabel="Click again: the project and its notes go for good" onConfirm=${delProject} />
              </div>`}
    </section>
    ${secs.length > 0 &&
    html`<section className="section" aria-labelledby="secs-h">
      <div className="section-head">
        <h2 className="section-title" id="secs-h">Sections marked on the timeline</h2>
        <span className="muted">From one moment to another, across or inside the lines.</span>
        <span className="sp"></span>
        <button className="btn small" onClick=${() => ui.go("timeline")}><${Icon} name="film" size="14" />Open the timeline</button>
      </div>
      <div className="lines">${secs.map((s, i) => html`<${SectionCard} key=${s.id} pid=${pid} s=${s} label=${secLabel(i)} said=${saidIn(lines, s.t0, s.t1)} ui=${ui} />`)}</div>
    </section>`}
    ${paste && html`<${PasteScript} pid=${pid} lines=${lines} onClose=${() => setPaste(false)} />`}
  </main>`;
}
