/* Cut room: the library. References (reels and videos to trim), presets (finished moments and whole-video looks,
   each with its demo, how it was built and what to remember next time), and the standing rules. */
const cardAspect = (w, h) => (w && h ? String(Math.max(0.72, Math.min(1.9, w / h))) : "1.6");

function ReferencesView({ ui }) {
  useStore();
  const [link, setLink] = useState("");
  const [q, setQ] = useState("");
  const refs = col("refs")
    .slice()
    .sort((a, b) => (b.addedAt || 0) - (a.addedAt || 0));
  const links = refs.filter((r) => r.status !== "ready" && r.url);
  const match = (r) => !q || (refTitle(r) + " " + (r.url || "") + " " + (r.cuts || []).map((c) => c.name).join(" ")).toLowerCase().includes(q.toLowerCase());
  const found = parseLinks(link);
  const addLink = () => {
    if (!found.length) {
      toast("That doesn\u2019t look like a link. Paste the reel\u2019s full address, starting with https://", "bad");
      return;
    }
    const fresh = found.filter((l) => !byId("refs", l.id));
    // handed to Claude in this same click, so the videos are on their way while you carry on
    if (fresh.length) askFetch(fresh);
    setLink("");
    actions.addRefLinks(found).then((ids) => {
      if (ids.length === 1) ui.openRef(ids[0]);
      else toast(plural(ids.length, "reference") + " added. They play here once Claude has downloaded them.");
    });
  };
  const addFiles = async (files) => {
    for (const f of files) {
      toast("Uploading " + f.name + "\u2026");
      try {
        const v = await uploadVideo(f);
        const id = await api.create("refs", Object.assign({ title: f.name.replace(/\.[^.]+$/, ""), url: "", source: "upload", status: "ready", fps: 30, cuts: [], addedAt: now() }, v));
        ui.openRef(id);
      } catch (e) {
        toast(uploadMessage(e), "bad");
      }
    }
  };
  return html`<main className="wrap page">
    <div className="page-head">
      <div className="grow">
        <h1 className="page-title">References</h1>
        <p className="page-sub">Reels and videos you want an edit to look like. Paste their links, mark the part you mean, then put it on a line or a section of your edit, or save it as a preset.</p>
      </div>
      ${ui.project && html`<button className="btn" onClick=${() => ui.toTimeline("refs")} title=${"Open the timeline of " + (ui.project.name || "this edit") + " with every reference beside it"}><${Icon} name="film" />Place on the timeline</button>`}
    </div>
    <div className="addref">
      <textarea
        className="area"
        rows="1"
        placeholder="Paste one or more reel links: Instagram, YouTube or Drive"
        aria-label="Reference links"
        value=${link}
        onChange=${(e) => setLink(e.target.value)}
        onKeyDown=${(e) => {
          if (e.key === "Enter" && !e.shiftKey) {
            e.preventDefault();
            addLink();
          }
        }}
      ></textarea>
      <button className="btn primary" onClick=${addLink} disabled=${!link.trim()}>${found.length > 1 ? "Add " + found.length + " links" : "Add link"}</button>
      <${FileButton} className="btn" accept="video/mp4,video/webm" multiple onFiles=${addFiles} disabled=${!S.assets}><${Icon} name="upload" />Upload video<//>
    </div>
    ${links.length > 0 &&
    html`<div className="notice warn" style=${{ marginBottom: 22, maxWidth: 760 }}>
      <span className="grow">${plural(links.length, "reference is", "references are")} waiting for ${links.length === 1 ? "its" : "their"} video. Claude downloads ${links.length === 1 ? "it" : "them"} from the chat; then ${links.length === 1 ? "it plays" : "they play"} here with a timeline to trim.</span>
      <button className="btn small" onClick=${() => askFetch(links)}>
        <${Icon} name="send" size="14" />Ask Claude to download ${links.length === 1 ? "it" : "them"}
      </button>
    </div>`}
    ${refs.length > 6 && html`<div className="filters"><input className="input" placeholder="Search references and cuts" aria-label="Search references" value=${q} onChange=${(e) => setQ(e.target.value)} /></div>`}
    ${!ready("refs")
      ? html`<div className="skel"></div>`
      : refs.length === 0
        ? html`<div className="empty">
            <h3>No references yet</h3>
            <p>Paste the link of a reel you like, or upload a video. Then mark the seconds you mean, so the edit copies that part and nothing else.</p>
          </div>`
        : html`<div className="masonry">
            ${refs.filter(match).map(
              (r) =>
                html`<div className="card" key=${r.id}>
                  <${Clip}
                    poster=${r.poster}
                    video=${r.video}
                    aspect=${cardAspect(r.w, r.h)}
                    placeholder=${r.status === "ready" ? "" : refState(r)}
                    badge=${fmtDur(r.dur)}
                    onClick=${() => ui.openRef(r.id)}
                    label=${"Open " + refTitle(r)}
                  />
                  ${r.strip && html`<button className="ministrip" style=${{ backgroundImage: "url(" + blobUrl(r.strip) + ")" }} onClick=${() => ui.openRef(r.id)} aria-label=${"Trim " + refTitle(r)}></button>`}
                  <div>
                    <div className="name">${refTitle(r)}</div>
                    <div className="meta">${SOURCE_NAME[r.source] || "Reference"}${r.fps ? " \u00b7 " + r.fps + " fps" : ""}${(r.cuts || []).length ? " \u00b7 " + plural(r.cuts.length, "cut") : ""}</div>
                  </div>
                </div>`,
            )}
          </div>`}
  </main>`;
}

function RefDetail({ rid, pid, startRange, ui, onClose }) {
  useStore();
  const r = byId("refs", rid);
  const [range, setRange] = useState(startRange || null);
  const [name, setName] = useState("");
  const [note, setNote] = useState("");
  const papi = useRef(null);
  useEffect(() => {
    if (r && !startRange && !range && (r.cuts || []).length) setRange({ in: r.cuts[0].in, out: r.cuts[0].out });
  }, [rid]);
  if (!r) return html`<${Overlay} title="Reference" onClose=${onClose} narrow><p className="muted">This reference was removed.</p><//>`;
  const cuts = r.cuts || [];
  const saveCut = () => {
    if (!range) return;
    const c = { id: uid(), name: name.trim() || "Cut " + (cuts.length + 1), in: range.in, out: range.out, note: note.trim() };
    actions.patchRef(rid, { cuts: cuts.concat(c) });
    setName("");
    setNote("");
    toast("Cut saved.");
  };
  const asRef = (pinData) => Object.assign({ id: uid(), take: ["all"], match: "exact", note: "" }, pinData);
  const pinTo = (pinData, what) => ui.choose({ what, onChoose: (dest) => ui.pinTo(dest, asRef(pinData)) });
  // opened from the timeline with a line or a section picked: the part can go straight on it
  const marked = () => {
    const c = cutAt(r, range);
    return Object.assign({ kind: "ref", refId: rid, in: range.in, out: range.out, name: name.trim() || (c && c.name) || "" }, c && { cutId: c.id });
  };
  const attachFile = async (files) => {
    toast("Uploading " + files[0].name + "\u2026");
    try {
      const v = await uploadVideo(files[0]);
      await actions.patchRef(rid, Object.assign({ status: "ready" }, v));
    } catch (e) {
      toast(uploadMessage(e), "bad");
    }
  };
  const fpsOpts = [18, 24, 25, 30, 50, 60];
  const head = html`<${Field} className="bare" value=${r.title} placeholder=${refTitle(r)} ariaLabel="Name of this reference" onCommit=${(v) => actions.patchRef(rid, { title: v })} />`;
  return html`<${Overlay} title=${refTitle(r)} onClose=${onClose} head=${html`<div className="grow" style=${{ fontWeight: 600, fontSize: 15 }}>${head}</div>`}>
    <div className="split">
      <div>
        ${r.status === "ready" && r.video
          ? html`<${TrimPane} refDoc=${r} range=${range} setRange=${setRange} apiRef=${papi} noCuts />`
          : html`<div className="notice warn">
              <span className="grow">
                ${r.status === "failed"
                  ? "Claude couldn\u2019t download this video" + (r.error ? " (" + r.error + ")" : "") + ". Upload the file yourself and it will play here."
                  : r.status === "fetching"
                    ? "Claude is downloading this video. It will play here, with a timeline to trim, in a minute or two."
                    : "This reference has no video yet. Ask Claude to download it, or upload the file yourself."}
              </span>
              ${r.status !== "fetching" && html`<button className="btn small" onClick=${() => askFetch([{ id: rid, url: r.url }])}><${Icon} name="send" size="14" />Ask Claude to download it</button>`}
              <${FileButton} className="btn small" accept="video/mp4,video/webm" onFiles=${attachFile} disabled=${!S.assets}><${Icon} name="upload" size="14" />Upload the file<//>
            </div>`}
        ${r.analysis &&
        html`<div style=${{ marginTop: 20 }}>
          <div className="label" style=${{ marginBottom: 6 }}>Claude\u2019s breakdown of this reel</div>
          <div className="pre">${r.analysis}</div>
        </div>`}
      </div>
      <div>
        <div className="row wrapping" style=${{ marginBottom: 14 }}>
          <span className=${cx("pill", r.status === "ready" ? "ready" : "link")}>${r.status === "ready" ? "Ready to trim" : refState(r)}</span>
          ${httpsOnly(r.url) && html`<a className="btn small quiet" href=${r.url} target="_blank" rel="noopener">${SOURCE_NAME[r.source] || "Open"} <${Icon} name="ext" size="13" /></a>`}
          <label className="label" htmlFor="ref-fps">Frame rate</label>
          <select id="ref-fps" className="select" style=${{ height: 28 }} value=${String(r.fps || 30)} onChange=${(e) => actions.patchRef(rid, { fps: parseFloat(e.target.value) })}>
            ${(fpsOpts.includes(r.fps || 30) ? fpsOpts : fpsOpts.concat(r.fps)).map((f) => html`<option key=${f} value=${String(f)}>${f}</option>`)}
          </select>
        </div>
        ${r.status === "ready" &&
        html`<div className="slot" style=${{ marginBottom: 18 }}>
          <div>
            <h4>${range ? "Marked: " + fmtRange(range.in, range.out) : "Mark a part first"}</h4>
            <div className="hint">Press I and O on the video, or drag on the timeline.</div>
          </div>
          <input className="input" id="cut-name" placeholder="Name this part: \u201Cname lands behind him\u201D" aria-label="Name of the cut" value=${name} onChange=${(e) => setName(e.target.value)} />
          <input className="input" id="cut-note" placeholder="What you like here" aria-label="Note on the cut" value=${note} onChange=${(e) => setNote(e.target.value)} />
          <div className="row wrapping">
            ${ui.target &&
            html`<button
              className="btn primary small"
              disabled=${!range}
              onClick=${() => {
                ui.pinTo(ui.target, asRef(marked()));
                onClose();
              }}
            >
              <${Icon} name="pin" size="14" />Put on ${ui.target.label}
            </button>`}
            <button className=${cx("btn small", !ui.target && "primary")} disabled=${!range} onClick=${() => pinTo(marked(), fmtRange(range.in, range.out))}>${!ui.target && html`<${Icon} name="pin" size="14" />`}${ui.target ? "Pin somewhere else\u2026" : "Pin to a line\u2026"}</button>
            <button className="btn small" disabled=${!range} onClick=${() => ui.savePreset({ refId: rid, in: range.in, out: range.out, name: marked().name, note: note.trim() || (cutAt(r, range) || {}).note || "" })}><${Icon} name="book" size="14" />Save as a preset</button>
            <button className="btn small quiet" disabled=${!range} onClick=${saveCut}>Save as a cut</button>
          </div>
          <div className="hint">A preset is a style you can reuse on any line: \u201Cthis is how I want this part\u201D. A cut is just a named part of this reel.</div>
        </div>`}
        <div className="label">Saved cuts</div>
        ${cuts.length === 0 && html`<p className="muted" style=${{ marginTop: 6 }}>None yet. A saved cut is a named part of this reel you can pin again and again.</p>`}
        <div className="rowlist" style=${{ marginTop: 6, borderTop: cuts.length ? undefined : 0 }}>
          ${cuts.map(
            (c) =>
              html`<div className="rowitem cutrow" key=${c.id}>
                <button
                  className="show"
                  title="Mark this part on the video"
                  onClick=${() => {
                    setRange({ in: c.in, out: c.out });
                    papi.current && papi.current.seek(c.in);
                  }}
                >
                  <${PinThumb} pin=${{ kind: "ref", refId: rid, in: c.in, out: c.out }} />
                  <span>
                    <b>${c.name || "Cut"}</b>
                    <span className="mono muted">${fmtRange(c.in, c.out)} \u00b7 ${plural(Math.max(1, Math.round((c.out - c.in) * (r.fps || 30))), "frame")}</span>
                    ${c.note && html`<span className="muted">${c.note}</span>`}
                  </span>
                </button>
                <button className="btn small" onClick=${() => pinTo({ kind: "ref", refId: rid, cutId: c.id, in: c.in, out: c.out, name: c.name || "" }, c.name || fmtRange(c.in, c.out))}>Pin</button>
                <button className="btn small quiet" onClick=${() => ui.savePreset({ refId: rid, in: c.in, out: c.out, name: c.name || "", note: c.note || "" })}>Preset</button>
                <${ConfirmButton} label="" icon="trash" className="btn icon small quiet" confirmLabel="Delete?" ariaLabel="Delete this cut" onConfirm=${() => actions.patchRef(rid, { cuts: cuts.filter((x) => x.id !== c.id) })} />
              </div>`,
          )}
        </div>
        <div className="row wrapping" style=${{ marginTop: 20 }}>
          ${r.status === "ready" &&
          html`<button className="btn small" onClick=${() => sendToClaude({ action: "analyse_ref", ref: rid, label: "Break down \u201C" + refTitle(r) + "\u201D" }, 'watch the reference "' + refTitle(r) + '" (' + (r.url || "uploaded") + ", ref " + rid + ") frame by frame with the watch-video skill and write its breakdown on the board. Use the cut-room skill.")}><${Icon} name="send" size="14" />Ask Claude to break it down</button>`}
          <span className="sp"></span>
          <${ConfirmButton}
            label="Delete reference"
            confirmLabel="Click again: pins that use it lose their preview"
            onConfirm=${() => {
              actions.removeRef(rid);
              onClose();
            }}
          />
        </div>
      </div>
    </div>
  <//>`;
}

const catName = (p) => (p.kind === "look" ? "Whole-video look" : (CATEGORIES.find((c) => c[0] === p.category) || [0, "Moment"])[1]);
const PRESET_STATUS = [
  ["ready", "Ready: Claude may use it"],
  ["in-progress", "In progress: not used yet"],
  ["archived", "Archived: only when named"],
];

/* Save a marked part of a reference as a preset: "this is the style I want for this part". */
function SavePreset({ seed, ui, onClose }) {
  useStore();
  const r = byId("refs", seed.refId);
  const [title, setTitle] = useState(seed.name || "");
  const [what, setWhat] = useState(seed.note || "");
  const [kind, setKind] = useState("moment");
  const [cat, setCat] = useState("motion-graphic");
  const [match, setMatch] = useState(seed.match === "feel" ? "feel" : "exact");
  const [busy, setBusy] = useState(false);
  const has = isNum(seed.in) && isNum(seed.out);
  const onTarget = ui.target && kind !== "look"; // a line or section is picked on the timeline
  const make = (thenPin) => {
    const t = title.trim();
    if (!t || busy) return;
    setBusy(true);
    const ref = { reel: refTitle(r), url: (r && r.url) || "", refId: seed.refId, fps: (r && r.fps) || 30, what: what.trim() };
    if (has) {
      ref.in = seed.in;
      ref.out = seed.out;
    }
    actions
      .addPreset({
        title: t,
        kind,
        category: kind === "look" ? "look" : cat,
        what: what.trim(),
        match,
        built: false,
        refs: [ref],
        source: { edit: "", version: "", where: "Saved from " + refTitle(r) + (has ? ", " + fmtRange(seed.in, seed.out) : "") },
      })
      .then(
        (id) => {
          onClose();
          if (thenPin && onTarget) ui.pinTo(ui.target, { id: uid(), kind: "preset", presetId: id, take: ["all"], note: "" });
          else if (thenPin) ui.choose({ what: t, onChoose: (dest) => (dest.slot && kind === "look" ? ui.setLook(id) : ui.pinTo(dest, { id: uid(), kind: "preset", presetId: id, take: ["all"], note: "" })) });
          else toast("Preset saved. Pin it to any line from Presets.");
        },
        () => setBusy(false),
      );
  };
  return html`<${Overlay} title="Save as a preset" onClose=${onClose} narrow>
    <div className="savepre">
      <${Clip} poster=${r && r.poster} video=${r && r.video} range=${has ? { in: seed.in, out: seed.out } : null} aspect=${cardAspect(r && r.w, r && r.h)} placeholder=${refTitle(r)} />
      <div>
        <div className="label">${refTitle(r)}</div>
        <div className="mono muted" style=${{ fontSize: 12.5, marginTop: 2 }}>${has ? fmtRange(seed.in, seed.out) + " \u00b7 " + plural(Math.max(1, Math.round((seed.out - seed.in) * ((r && r.fps) || 30))), "frame") : "The whole video"}</div>
        <p className="muted" style=${{ fontSize: 13, marginTop: 8 }}>Hover the picture to play the part you marked.</p>
      </div>
    </div>
    <label className="label" htmlFor="sp-title">Name</label>
    <input id="sp-title" className="input" autoFocus placeholder="Name this style: \u201Cname lands behind him\u201D" value=${title} onChange=${(e) => setTitle(e.target.value)} onKeyDown=${(e) => e.key === "Enter" && make(false)} />
    <label className="label" htmlFor="sp-what" style=${{ marginTop: 14, display: "block" }}>What you want from it</label>
    <textarea id="sp-what" className="area" rows="3" placeholder="How the words come in, the flash, the border, the pace. Say what to copy and what to leave." value=${what} onChange=${(e) => setWhat(e.target.value)}></textarea>
    <div className="row wrapping" style=${{ marginTop: 14 }}>
      <div className="seg" role="group" aria-label="What the preset covers">
        <button aria-pressed=${kind === "moment"} onClick=${() => setKind("moment")}>One moment</button>
        <button aria-pressed=${kind === "look"} onClick=${() => setKind("look")}>The whole video\u2019s look</button>
      </div>
      ${kind === "moment" &&
      html`<select className="select" aria-label="Kind of moment" value=${cat} onChange=${(e) => setCat(e.target.value)}>
        ${CATEGORIES.map(([k, name]) => html`<option key=${k} value=${k}>${name}</option>`)}
      </select>`}
    </div>
    <div className="row wrapping" style=${{ marginTop: 12 }}>
      <div className="seg" role="group" aria-label="How close to the reference">
        <button aria-pressed=${match === "exact"} onClick=${() => setMatch("exact")}>Exact</button>
        <button aria-pressed=${match === "feel"} onClick=${() => setMatch("feel")}>Feel</button>
      </div>
      <span className="muted" style=${{ fontSize: 13 }}>${match === "exact" ? "Matched frame by frame, every value measured." : "The vibe of it, with your direction on top."}</span>
    </div>
    <div className="row wrapping" style=${{ marginTop: 20 }}>
      <button className="btn primary" disabled=${!title.trim() || busy} onClick=${() => make(true)}><${Icon} name="pin" />${onTarget ? "Save and put on " + ui.target.label : "Save and pin to a line\u2026"}</button>
      <button className="btn" disabled=${!title.trim() || busy} onClick=${() => make(false)}>Save only</button>
      <span className="sp"></span>
      <button className="btn quiet" onClick=${onClose}>Cancel</button>
    </div>
    <p className="faint" style=${{ fontSize: 12.5, marginTop: 12 }}>The first time Claude builds a line from it, the recipe, the numbers and a demo clip of your own edit are saved into the preset.</p>
  <//>`;
}

function PresetsView({ ui }) {
  useStore();
  const [f, setF] = useState("all");
  const [q, setQ] = useState("");
  const [showArchived, setShowArchived] = useState(false);
  const all = col("presets");
  const list = all.filter((p) => p.status !== "in-progress" && p.status !== "archived");
  const waiting = all.filter((p) => p.status === "in-progress");
  const archived = all.filter((p) => p.status === "archived");
  const cats = CATEGORIES.filter(([k]) => list.some((p) => p.kind !== "look" && p.category === k));
  const looks = list.filter((p) => p.kind === "look").length;
  const match = (p) =>
    (f === "all" || (f === "look" ? p.kind === "look" : p.kind !== "look" && p.category === f)) &&
    (!q || (presetTitle(p) + " " + p.id + " " + (p.what || "") + " " + presetFrom(p)).toLowerCase().includes(q.toLowerCase()));
  const shown = list.filter(match).sort((a, b) => (a.kind === "look" ? 0 : 1) - (b.kind === "look" ? 0 : 1) || (b.addedAt || 0) - (a.addedAt || 0));
  const fresh = () => actions.addPreset({ title: "New preset", built: false }).then((id) => ui.openPreset(id, true));
  return html`<main className="wrap page">
    <div className="page-head">
      <div className="grow">
        <h1 className="page-title">Presets</h1>
        <p className="page-sub">Finished moments and whole-video looks from your edits. Each keeps its demo, the reel it came from, how it was built, and the notes that shaped it, so the next edit starts from what the last one learned.</p>
      </div>
      ${ui.project && html`<button className="btn" onClick=${() => ui.toTimeline("presets")} title=${"Open the timeline of " + (ui.project.name || "this edit") + " with every preset beside it"}><${Icon} name="film" />Place on the timeline</button>`}
      <button className="btn" onClick=${fresh}><${Icon} name="plus" />New preset</button>
    </div>
    <div className="filters" role="group" aria-label="Filter presets">
      <button className="chip" aria-pressed=${f === "all"} onClick=${() => setF("all")}>All <span className="mono">${list.length}</span></button>
      ${looks > 0 && html`<button className="chip" aria-pressed=${f === "look"} onClick=${() => setF("look")}>Looks <span className="mono">${looks}</span></button>`}
      ${cats.map(([k, name]) => html`<button key=${k} className="chip" aria-pressed=${f === k} onClick=${() => setF(k)}>${name}</button>`)}
      <span className="sp"></span>
      <input className="input" placeholder="Search presets" aria-label="Search presets" value=${q} onChange=${(e) => setQ(e.target.value)} />
    </div>
    ${!ready("presets")
      ? html`<div className="skel"></div>`
      : all.length === 0
        ? html`<div className="empty">
            <h3>No presets yet</h3>
            <p>Mark a part of a reference and choose \u201CSave as a preset\u201D, or ask Claude to save a finished line of an edit. Each one is a style you can pin to any line.</p>
          </div>`
        : html`${shown.length === 0 && html`<p className="muted">Nothing matches.</p>`}
            <div className="masonry">
              ${shown.map((p) => {
                const m = presetMedia(p);
                return html`<button className="card" key=${p.id} onClick=${() => ui.openPreset(p.id)}>
                  <${Clip} poster=${m.poster} video=${m.video} range=${m.range} aspect=${cardAspect(m.w, m.h)} placeholder=${presetTitle(p)} tag=${p.kind === "look" ? "Look" : null} badge=${p.built === false ? "Not built yet" : null} />
                  <div>
                    <div className="name serif">${presetTitle(p)}</div>
                    <div className="meta">${catName(p)}${presetFrom(p) ? " \u00b7 " + presetFrom(p) : ""}</div>
                    <div className="sum">${p.what}</div>
                  </div>
                </button>`;
              })}
            </div>
            ${waiting.length > 0 &&
            html`<section className="section">
              <div className="section-head">
                <h2 className="section-title">Still in your edits</h2>
                <span className="muted">Moments Claude found in the finished edits and has not written up yet. Claude never uses these until they are saved.</span>
              </div>
              <div className="rowlist">
                ${waiting.map(
                  (p) =>
                    html`<div className="rowitem" key=${p.id}>
                      <div className="grow">
                        <button className="linkish strong" onClick=${() => ui.openPreset(p.id)}>${presetTitle(p)}</button>
                        <div className="muted" style=${{ fontSize: 13 }}>${p.what}</div>
                        <div className="faint" style=${{ fontSize: 12.5 }}>${(p.source && p.source.edit) || ""}${p.source && p.source.where ? " \u00b7 " + p.source.where : ""}</div>
                      </div>
                      <button className="btn small" onClick=${() => sendToClaude({ action: "save_preset", preset: p.id, label: "Write up the preset " + presetTitle(p) }, 'write up the preset "' + presetTitle(p) + '" (' + p.id + ") from " + ((p.source && p.source.edit) || "the edit") + " and save it to the board. Use the cut-room skill.")}><${Icon} name="send" size="14" />Ask Claude to save it</button>
                      <${ConfirmButton} label="" icon="trash" className="btn icon small quiet" confirmLabel="Delete?" ariaLabel=${"Delete " + presetTitle(p)} onConfirm=${() => actions.removePreset(p.id)} />
                    </div>`,
                )}
              </div>
            </section>`}
            ${archived.length > 0 &&
            html`<section className="section">
              <button className="linkish" aria-expanded=${showArchived} onClick=${() => setShowArchived(!showArchived)}>${plural(archived.length, "archived preset")}: used only when you ask for one by name. ${showArchived ? "Hide" : "Show"}</button>
              ${showArchived &&
              html`<div className="rowlist" style=${{ marginTop: 10 }}>
                ${archived.map(
                  (p) =>
                    html`<div className="rowitem" key=${p.id}>
                      <div className="grow">
                        <button className="linkish strong" onClick=${() => ui.openPreset(p.id)}>${presetTitle(p)}</button>
                        <div className="muted" style=${{ fontSize: 13 }}>${p.what}</div>
                      </div>
                      <button className="btn small" onClick=${() => actions.patchPreset(p.id, { status: "ready" })}>Restore</button>
                      <${ConfirmButton} label="" icon="trash" className="btn icon small quiet" confirmLabel="Delete?" ariaLabel=${"Delete " + presetTitle(p)} onConfirm=${() => actions.removePreset(p.id)} />
                    </div>`,
                )}
              </div>`}
            </section>`}`}
  </main>`;
}

/* Edit a preset in place. Every field saves as you leave it. */
function PresetEdit({ p, ui, onDone, onDeleted }) {
  const save = (data) => actions.patchPreset(p.id, data);
  const toLines = (v) =>
    String(v || "")
      .split("\n")
      .map((x) => x.trim())
      .filter(Boolean);
  const toPairs = (v, a, b) =>
    toLines(v).map((x) => {
      const i = x.indexOf("|");
      return i < 0 ? { [a]: "", [b]: x } : { [a]: x.slice(0, i).trim(), [b]: x.slice(i + 1).trim() };
    });
  const fromPairs = (list, a, b) => (list || []).map((x) => (x[a] ? x[a] + " | " : "") + (x[b] || "")).join("\n");
  const nextList = Array.isArray(p.next) ? p.next : p.next ? [p.next] : [];
  const lessons = p.lessons || [];
  const refs = p.refs || [];
  const m = presetMedia(p);
  const setLesson = (i, k, v) => save({ lessons: lessons.map((l, j) => (j === i ? Object.assign({}, l, { [k]: v }) : l)) });
  const newDemo = async (files) => {
    toast("Uploading " + files[0].name + "\u2026");
    try {
      const v = await uploadVideo(files[0]);
      await save({ preview: v.video, poster: v.poster || "", w: v.w, h: v.h });
      toast("Demo clip saved.");
    } catch (e) {
      toast(uploadMessage(e), "bad");
    }
  };
  return html`<div className="pedit">
    <${Field} className="bare page-title" value=${p.title} placeholder="Name this preset" ariaLabel="Preset name" onCommit=${(v) => save({ title: v.trim() })} />
    <label className="label">What it is, in a sentence or two</label>
    <${Field} multiline minRows=${2} value=${p.what} placeholder="What happens on screen" ariaLabel="What the preset is" onCommit=${(v) => save({ what: v.trim() })} />
    <div className="row wrapping" style=${{ marginTop: 16 }}>
      <div className="seg" role="group" aria-label="What the preset covers">
        <button aria-pressed=${p.kind !== "look"} onClick=${() => save({ kind: "moment", category: p.category === "look" || !p.category ? "motion-graphic" : p.category })}>One moment</button>
        <button aria-pressed=${p.kind === "look"} onClick=${() => save({ kind: "look", category: "look" })}>The whole video\u2019s look</button>
      </div>
      ${p.kind !== "look" &&
      html`<select className="select" aria-label="Kind of moment" value=${p.category || "motion-graphic"} onChange=${(e) => save({ category: e.target.value })}>
        ${CATEGORIES.map(([k, name]) => html`<option key=${k} value=${k}>${name}</option>`)}
      </select>`}
      <select className="select" aria-label="Status" value=${p.status || "ready"} onChange=${(e) => save({ status: e.target.value })}>
        ${PRESET_STATUS.map(([k, name]) => html`<option key=${k} value=${k}>${name}</option>`)}
      </select>
    </div>
    <label className="label">The phrase to say to Claude</label>
    <${Field} className="input mono" value=${p.say} placeholder=${"apply preset " + p.id} ariaLabel="Phrase to say" onCommit=${(v) => save({ say: v.trim() })} />

    <label className="label">How it is built</label>
    <${Field} multiline minRows=${3} value=${p.how} placeholder="The layers, the tools, the order. Claude fills this in when it builds the preset; add anything it should know." ariaLabel="How it is built" onCommit=${(v) => save({ how: v.trim() })} />
    <label className="label">For next time <span className="lc">one rule on each line</span></label>
    <${Field} multiline minRows=${3} value=${nextList.join("\n")} placeholder=${"Keep the glitch squares light\nNo vignette on the room"} ariaLabel="Rules for next time" onCommit=${(v) => save({ next: toLines(v) })} />

    <label className="label">Your notes that shaped it</label>
    ${lessons.map(
      (l, i) =>
        html`<div className="pairrow" key=${i}>
          <${Field} multiline value=${l.said} placeholder="What you said" ariaLabel=${"Note " + (i + 1)} onCommit=${(v) => setLesson(i, "said", v.trim())} />
          <${Field} multiline value=${l.did} placeholder="What was done about it" ariaLabel=${"What was done for note " + (i + 1)} onCommit=${(v) => setLesson(i, "did", v.trim())} />
          <button className="btn icon small quiet" onClick=${() => save({ lessons: lessons.filter((_, j) => j !== i) })} aria-label=${"Remove note " + (i + 1)}><${Icon} name="x" size="14" /></button>
        </div>`,
    )}
    <div><button className="btn small" onClick=${() => save({ lessons: lessons.concat({ said: "", did: "" }) })}><${Icon} name="plus" size="14" />Add a note</button></div>

    <label className="label">What a new edit swaps in <span className="lc">one on each line</span></label>
    <${Field} multiline minRows=${2} value=${(p.inputs || []).join("\n")} placeholder=${"The person\u2019s photo, cut out\nThe three words and their frames"} ariaLabel="Inputs a new edit swaps" onCommit=${(v) => save({ inputs: toLines(v) })} />
    <label className="label">Frame by frame <span className="lc">when | what happens</span></label>
    <${Field} className="area mono" multiline minRows=${2} value=${fromPairs(p.beats, "at", "what")} placeholder=${"0\u20133 f | The first shot comes up out of white"} ariaLabel="Frame by frame" onCommit=${(v) => save({ beats: toPairs(v, "at", "what") })} />
    <label className="label">The numbers <span className="lc">name | value</span></label>
    <${Field} className="area mono" multiline minRows=${2} value=${fromPairs(p.numbers, "k", "v")} placeholder=${"Font | Inter Regular 118 px"} ariaLabel="The numbers" onCommit=${(v) => save({ numbers: toPairs(v, "k", "v") })} />

    <label className="label">Demo clip</label>
    <div className="row wrapping">
      ${(m.video || m.poster) && html`<span style=${{ width: 150 }}><${Clip} poster=${m.poster} video=${m.video} range=${m.range} aspect=${cardAspect(m.w, m.h)} placeholder="" /></span>`}
      <${FileButton} className="btn small" accept="video/mp4,video/webm" onFiles=${newDemo} disabled=${!S.assets}><${Icon} name="upload" size="14" />${p.preview ? "Replace the demo clip" : "Add a demo clip"}<//>
      ${p.preview && html`<${ConfirmButton} label="Remove the clip" confirmLabel="Click again to remove" onConfirm=${() => save({ preview: "", poster: "" })} />`}
      ${m.fromRef && html`<span className="muted" style=${{ fontSize: 13 }}>Showing the reference part until the preset has a clip of its own.</span>`}
    </div>

    <label className="label">Inspiration</label>
    ${refs.length === 0 && html`<p className="muted" style=${{ fontSize: 13 }}>No reference recorded.</p>`}
    <div className="rowlist" style=${{ borderTop: refs.length ? undefined : 0 }}>
      ${refs.map((x, i) => {
        const r = x.refId && byId("refs", x.refId);
        return html`<div className="rowitem" key=${i}>
          <div className="grow">
            <div style=${{ fontWeight: 500 }}>${x.reel || (r && refTitle(r)) || "Reference"}</div>
            <div className="mono muted" style=${{ fontSize: 12 }}>${isNum(x.in) && isNum(x.out) ? fmtRange(x.in, x.out) : "Whole video"}</div>
          </div>
          <button className="btn icon small quiet" onClick=${() => save({ refs: refs.filter((_, j) => j !== i) })} aria-label="Remove this reference"><${Icon} name="x" size="14" /></button>
        </div>`;
      })}
    </div>
    <div style=${{ marginTop: 8 }}>
      <button
        className="btn small"
        onClick=${() =>
          ui.pick({
            target: "this preset",
            tab: "refs",
            refsOnly: true,
            onPick: (np) => {
              if (np.kind !== "ref") return;
              const r = byId("refs", np.refId);
              const x = { reel: refTitle(r), url: (r && r.url) || "", refId: np.refId, fps: (r && r.fps) || 30, what: "" };
              if (isNum(np.in) && isNum(np.out)) {
                x.in = np.in;
                x.out = np.out;
              }
              save({ refs: refs.concat(x) });
            },
          })}
      >
        <${Icon} name="cut" size="14" />Add a reference part
      </button>
    </div>

    <div className="row wrapping pedit-foot">
      <button className="btn primary" onClick=${onDone}><${Icon} name="check" />Done</button>
      <span className="muted" style=${{ fontSize: 13 }}>Changes save as you go.</span>
      <span className="sp"></span>
      ${p.status === "archived"
        ? html`<button className="btn small" onClick=${() => save({ status: "ready" })}>Restore</button>`
        : html`<button className="btn small" onClick=${() => save({ status: "archived" })} title="Kept, but Claude only uses it when you name it">Archive</button>`}
      <${ConfirmButton}
        label="Delete preset"
        icon="trash"
        className="btn small"
        confirmLabel="Click again to delete it for good"
        onConfirm=${() => {
          actions.removePreset(p.id);
          toast("Preset deleted.");
          onDeleted();
        }}
      />
    </div>
  </div>`;
}

function PresetDetail({ id, ui, startEdit, onClose }) {
  useStore();
  const p = byId("presets", id);
  const [tab, setTab] = useState("preview");
  const [ver, setVer] = useState(null);
  const [editing, setEditing] = useState(!!startEdit);
  if (!p) return html`<${Overlay} title="Preset" onClose=${onClose} narrow><p className="muted">This preset is no longer on the board.</p><//>`;
  const insp = p.refs || [];
  const versions = p.versions || [];
  const cur = versions.find((v) => v.label === ver) || null;
  const m = presetMedia(p);
  const preview = cur ? cur.preview : p.preview;
  const poster = cur ? cur.poster : p.poster;
  const say = p.say || "apply preset " + p.id;
  const nextList = Array.isArray(p.next) ? p.next : p.next ? [p.next] : [];
  const mref = m.fromRef ? byId("refs", (insp.find((x) => x.refId && (byId("refs", x.refId) || {}).video) || {}).refId) : null;
  const head = editing
    ? html`<span className="label">Editing</span><h2 style=${{ marginLeft: 10 }}>${presetTitle(p)}</h2>`
    : html`<span className="label">${catName(p)}</span>
        <div className="tabs" role="tablist" style=${{ marginLeft: 12 }}>
          <button role="tab" aria-selected=${tab === "preview"} onClick=${() => setTab("preview")}>Preview</button>
          <button role="tab" aria-selected=${tab === "notes"} onClick=${() => setTab("notes")}>Notes</button>
          <button role="tab" aria-selected=${tab === "insp"} onClick=${() => setTab("insp")}>Inspiration${insp.length ? " " + insp.length : ""}</button>
        </div>`;
  if (editing) return html`<${Overlay} title=${"Edit " + presetTitle(p)} onClose=${onClose} head=${head}><${PresetEdit} p=${p} ui=${ui} onDone=${() => setEditing(false)} onDeleted=${onClose} /><//>`;
  return html`<${Overlay} title=${presetTitle(p)} onClose=${onClose} head=${head}>
    <div style=${{ marginBottom: 20 }}>
      <h1 className="page-title">${presetTitle(p)}</h1>
      <p className="page-sub" style=${{ maxWidth: "70ch" }}>${p.what}</p>
      <div className="row wrapping" style=${{ marginTop: 12 }}>
        ${p.status === "in-progress" && html`<span className="pill link">In progress</span>`}
        ${p.status === "archived" && html`<span className="pill">Archived</span>`}
        ${p.built === false && html`<span className="pill link">Not built yet</span>`}
        <span className="muted">${[p.kind === "look" ? "Whole-video look" : "Moment", p.source && p.source.edit ? p.source.edit + (p.source.version ? " " + p.source.version : "") : "", p.format, p.fps ? p.fps + " fps" : ""].filter(Boolean).join(" \u00b7 ")}</span>
      </div>
      <div className="row wrapping" style=${{ marginTop: 14 }}>
        <div className="say">
          <span className="label">Say</span>
          <code>${say}</code>
          <button className="btn small quiet" onClick=${() => copyText(say, "Copied. Say it to Claude, with the line it is for.")} aria-label="Copy the phrase"><${Icon} name="copy" size="14" /></button>
        </div>
        ${ui.target &&
        p.kind !== "look" &&
        html`<button
          className="btn primary"
          onClick=${() => {
            ui.pinTo(ui.target, { id: uid(), kind: "preset", presetId: p.id, take: ["all"], note: "" });
            onClose();
          }}
        >
          <${Icon} name="pin" />Put on ${ui.target.label}
        </button>`}
        <button className=${cx("btn", !(ui.target && p.kind !== "look") && "primary")} onClick=${() => ui.choose({ what: presetTitle(p), onChoose: (dest) => (dest.slot && p.kind === "look" ? ui.setLook(p.id) : ui.pinTo(dest, { id: uid(), kind: "preset", presetId: p.id, take: ["all"], note: "" })) })}><${Icon} name="pin" />Pin to a line\u2026</button>
        <button className="btn" onClick=${() => setEditing(true)}><${Icon} name="note" />Edit</button>
        ${httpsOnly(p.chat) && html`<a className="btn quiet" href=${p.chat} target="_blank" rel="noopener">The chat that made it <${Icon} name="ext" size="14" /></a>`}
      </div>
    </div>
    ${tab === "preview" &&
    html`<div>
      ${versions.length > 0 &&
      html`<div className="row wrapping" style=${{ marginBottom: 10 }} role="group" aria-label="Versions">
        <button className="chip" aria-pressed=${!cur} onClick=${() => setVer(null)}>Latest</button>
        ${versions.map((v) => html`<button key=${v.label} className="chip" aria-pressed=${ver === v.label} title=${v.note || ""} onClick=${() => setVer(v.label)}>${v.label}</button>`)}
      </div>`}
      ${preview
        ? html`<div style=${{ maxWidth: 860 }}><${Player} key=${preview} video=${preview} poster=${poster} fps=${p.fps || 30} w=${cur ? cur.w || p.w : p.w} h=${cur ? cur.h || p.h : p.h} maxVh=${0.56} /></div>`
        : mref
          ? html`<div style=${{ maxWidth: 860 }}>
              <div className="notice" style=${{ marginBottom: 12 }}>This is the reference part the preset was saved from. Pin the preset to a line and Claude builds it; once you approve the result, the recipe and a clip of your own edit are saved here.</div>
              <${Player} key=${mref.id} video=${mref.video} poster=${mref.poster} strip=${mref.strip} fps=${mref.fps || 30} dur=${mref.dur} w=${mref.w} h=${mref.h} range=${m.range} maxVh=${0.56} />
            </div>`
          : !p.sheet && html`<div className="notice">No demo clip yet. When Claude next renders this moment it adds one here, or add your own with Edit.</div>`}
      ${p.sheet &&
      html`<div style=${{ marginTop: 20 }}>
        <div className="label" style=${{ marginBottom: 8 }}>The reference above, ours below, frame by frame</div>
        <a href=${blobUrl(p.sheet)} target="_blank" rel="noopener"><img className="sheetimg" src=${blobUrl(p.sheet)} alt="Comparison sheet: reference frames above ours" loading="lazy" /></a>
      </div>`}
    </div>`}
    ${tab === "notes" &&
    html`<div className="notes">
      <div className="kv3">
        <div><div className="label">What</div><p>${p.what || "Not written yet."}</p></div>
        ${p.how && html`<div><div className="label">How it is built</div><p style=${{ whiteSpace: "pre-wrap" }}>${p.how}</p></div>`}
        ${nextList.length > 0 && html`<div><div className="label">For next time</div><ul>${nextList.map((x, i) => html`<li key=${i}>${x}</li>`)}</ul></div>`}
      </div>
      ${(p.beats || []).length > 0 &&
      html`<section className="section">
        <h2 className="section-title" style=${{ marginBottom: 8 }}>Frame by frame</h2>
        <div className="tblwrap"><table className="tbl">
          <thead><tr><th scope="col">When</th><th scope="col">What happens</th></tr></thead>
          <tbody>${p.beats.map((b, i) => html`<tr key=${i}><td>${b.at}</td><td>${b.what}</td></tr>`)}</tbody>
        </table></div>
      </section>`}
      ${(p.numbers || []).length > 0 &&
      html`<section className="section">
        <h2 className="section-title" style=${{ marginBottom: 8 }}>The numbers</h2>
        <div className="tblwrap"><table className="tbl">
          <tbody>${p.numbers.map((b, i) => html`<tr key=${i}><td style=${{ fontFamily: "inherit" }}>${b.k}</td><td className="mono">${b.v}</td></tr>`)}</tbody>
        </table></div>
      </section>`}
      ${(p.lessons || []).filter((l) => l.said || l.did).length > 0 &&
      html`<section className="section">
        <h2 className="section-title">Your notes that shaped it</h2>
        ${p.lessons.filter((l) => l.said || l.did).map((l, i) => html`<div className="lesson" key=${i}>${l.said && html`<q>${l.said}</q>`}<div className="did">${l.did}</div></div>`)}
      </section>`}
      ${(p.inputs || []).length > 0 &&
      html`<section className="section">
        <h2 className="section-title" style=${{ marginBottom: 6 }}>What a new edit swaps in</h2>
        <ul>${p.inputs.map((x, i) => html`<li key=${i}>${x}</li>`)}</ul>
      </section>`}
      ${(p.files || []).length > 0 &&
      html`<section className="section">
        <h2 className="section-title" style=${{ marginBottom: 6 }}>Where it lives in the repo</h2>
        <ul className="mono" style=${{ fontSize: 12.5 }}>${p.files.map((x, i) => html`<li key=${i}>${x}</li>`)}</ul>
      </section>`}
      ${p.doc && html`<details className="section"><summary>The full write-up Claude reads</summary><div className="pre">${p.doc}</div></details>`}
      <div className="row" style=${{ marginTop: 24 }}><button className="btn small" onClick=${() => setEditing(true)}><${Icon} name="note" size="14" />Edit these notes</button></div>
    </div>`}
    ${tab === "insp" &&
    html`<div>
      ${insp.length === 0 && html`<p className="muted">No reference is recorded for this preset.</p>`}
      <div className="duo">
        ${insp.map((x, i) => {
          const r = x.refId && byId("refs", x.refId);
          const has = isNum(x.in) && isNum(x.out);
          return html`<div key=${i}>
            <h4 className="label">${x.reel || (r && refTitle(r)) || "Reference"}${has ? " \u00b7 " + fmtRange(x.in, x.out) : ""}</h4>
            ${r && r.video
              ? html`<${Player} video=${r.video} poster=${r.poster} strip=${r.strip} fps=${r.fps || x.fps || 30} dur=${r.dur} w=${r.w} h=${r.h} range=${has ? { in: x.in, out: x.out } : null} maxVh=${0.5} />`
              : html`<div className="notice">The reel isn\u2019t on the board yet.</div>`}
            ${x.what && html`<p className="muted" style=${{ marginTop: 8 }}>${x.what}</p>`}
            <div className="row wrapping" style=${{ marginTop: 8 }}>
              ${httpsOnly(x.url) && html`<a className="btn small quiet" href=${x.url} target="_blank" rel="noopener">Open the original <${Icon} name="ext" size="13" /></a>`}
              ${r && html`<button className="btn small quiet" onClick=${() => ui.openRef(r.id, has ? { in: x.in, out: x.out } : null)}>Open in References</button>`}
            </div>
          </div>`;
        })}
      </div>
    </div>`}
  <//>`;
}

function RulesView() {
  useStore();
  const [txt, setTxt] = useState({ always: "", never: "" });
  const rules = col("rules")
    .slice()
    .sort((a, b) => (a.order || 0) - (b.order || 0));
  const add = (kind) => {
    const t = txt[kind].trim();
    if (!t) return;
    actions.addRule(kind, t);
    setTxt(Object.assign({}, txt, { [kind]: "" }));
  };
  const colm = (kind, title, hint) => {
    const list = rules.filter((r) => r.kind === kind);
    return html`<section aria-labelledby=${"rules-" + kind}>
      <div className="section-head"><h2 className="section-title" id=${"rules-" + kind}>${title}</h2><span className="muted">${list.filter((r) => !r.off).length} in force</span></div>
      <div style=${{ borderTop: "1px solid var(--line)" }}>
        ${list.map(
          (r) =>
            html`<div className=${cx("rule", r.off && "off")} key=${r.id}>
              <div className="grow">
                <${Field} className="bare" multiline value=${r.text} ariaLabel="Rule" onCommit=${(v) => (v.trim() ? actions.patchRule(r.id, { text: v }) : actions.removeRule(r.id))} />
                ${r.why && html`<div className="why">${r.why}</div>`}
              </div>
              <button className="btn small quiet" aria-pressed=${!r.off} onClick=${() => actions.patchRule(r.id, { off: !r.off })} title=${r.off ? "Put this rule back in force" : "Strike this rule out: Claude stops applying it"}>${r.off ? "Off" : "On"}</button>
              <${ConfirmButton} label="" icon="trash" className="btn icon small quiet" confirmLabel="Delete?" ariaLabel="Delete this rule" onConfirm=${() => actions.removeRule(r.id)} />
            </div>`,
        )}
      </div>
      <div className="row" style=${{ marginTop: 12 }}>
        <input className="input" placeholder=${hint} aria-label=${"New rule: " + title} value=${txt[kind]} onChange=${(e) => setTxt(Object.assign({}, txt, { [kind]: e.target.value }))} onKeyDown=${(e) => e.key === "Enter" && add(kind)} />
        <button className="btn" disabled=${!txt[kind].trim()} onClick=${() => add(kind)}>Add</button>
      </div>
    </section>`;
  };
  return html`<main className="wrap page">
    <div className="page-head">
      <div className="grow">
        <h1 className="page-title">House rules</h1>
        <p className="page-sub">Your taste, in your words. Claude reads these before every build and they win over anything a reference does. A rule is written here only when you say it is one: start a message with \u201Crule:\u201D, or add it below. Switch one off and it stops applying.</p>
      </div>
    </div>
    ${!ready("rules") ? html`<div className="skel"></div>` : html`<div className="rules">${colm("always", "Always", "Captions have no commas or full stops")} ${colm("never", "Never", "No dark vignette on any shot")}</div>`}
  </main>`;
}
