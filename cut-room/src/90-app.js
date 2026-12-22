/* Cut room: the shell. The bar, the six views, and the overlays they share. */
const VIEWS = ["board", "timeline", "review", "references", "presets", "rules"];
const OF_PROJECT = ["board", "timeline", "review"]; // the views that belong to one project
function parseHash() {
  const h = (location.hash || "").replace(/^#/, "");
  let m;
  if ((m = h.match(/^(board|timeline|review)-([A-Za-z0-9_-]+)$/))) return { view: m[1], pid: m[2] };
  if ((m = h.match(/^preset-([A-Za-z0-9_-]+)$/))) return { view: "presets", preset: m[1] };
  if (VIEWS.includes(h)) return { view: h };
  return { view: "board" };
}
const remember = (k, v) => {
  try {
    localStorage.setItem(k, v);
  } catch (e) {}
};
const recall = (k) => {
  try {
    return localStorage.getItem(k);
  } catch (e) {
    return null;
  }
};

function NewProject({ onMade }) {
  const [name, setName] = useState("");
  const make = () => actions.newProject(name.trim()).then(onMade);
  return html`<main className="wrap page">
    <div className="empty">
      <h3>Start an edit</h3>
      <p>Name it, then paste the script. Each sentence becomes a line you can give a reference or a preset.</p>
      <div className="row wrapping">
        <input className="input" style=${{ maxWidth: 320 }} id="new-project" placeholder="Palmer Luckey, part two" aria-label="Project name" value=${name} onChange=${(e) => setName(e.target.value)} onKeyDown=${(e) => e.key === "Enter" && make()} />
        <button className="btn primary" onClick=${make}>Create project</button>
      </div>
    </div>
  </main>`;
}

function App() {
  useStore();
  const [route, setRoute] = useState(parseHash);
  const [pid, setPid] = useState(() => parseHash().pid || recall("cutroom.pid") || null);
  const [picker, setPicker] = useState(null);
  const [refOpen, setRefOpen] = useState(null);
  const [presetOpen, setPresetOpen] = useState(() => parseHash().preset || null);
  const [presetEdit, setPresetEdit] = useState(false);
  const [saving, setSaving] = useState(null);
  const [chooser, setChooser] = useState(null);
  const [compare, setCompare] = useState(null);
  const [copy, setCopy] = useState(null);
  const [naming, setNaming] = useState(false);
  const [target, setTarget] = useState(null); // the line or section picked on the timeline
  const [reel, setReel] = useState(null); // the reel open in the timeline's panel: { rid, range }

  useEffect(() => {
    copyFallback = (text) => setCopy(text);
    const onHash = () => {
      const r = parseHash();
      setRoute(r);
      if (r.pid) setPid(r.pid);
      if (r.preset) setPresetOpen(r.preset);
      refreshCanSend();
    };
    const onFocus = () => refreshCanSend();
    window.addEventListener("hashchange", onHash);
    window.addEventListener("focus", onFocus);
    return () => {
      window.removeEventListener("hashchange", onHash);
      window.removeEventListener("focus", onFocus);
    };
  }, []);

  const projects = col("projects")
    .slice()
    .sort((a, b) => (b.updatedAt || 0) - (a.updatedAt || 0));
  const project = projects.find((p) => p.id === pid) || null;
  // settle on a project once the list is in: the remembered one, else the most recently touched
  useEffect(() => {
    if (!ready("projects")) return;
    if (!project && projects.length && !naming) setPid(projects[0].id);
  }, [S.v]);
  useEffect(() => {
    if (!S.db || !project) return;
    const paths = ["lines", "sections", "clips", "cuts", "notes"].map((s) => "projects/" + project.id + "/" + s);
    paths.forEach(watch);
    remember("cutroom.pid", project.id);
    return () => paths.forEach(unwatch);
  }, [S.db, project && project.id]);
  useEffect(() => {
    // what is on screen, for Claude in the chat beside it: "this part", "this line"
    const t = setTimeout(() => {
      const part = reel && !refOpen && isNum((reel.range || {}).in) ? reel.range.in.toFixed(2) + "-" + reel.range.out.toFixed(2) : "";
      setPresence({ view: route.view, project: (project && project.id) || "", projectName: (project && project.name) || "", preset: presetOpen || "", reference: (refOpen && refOpen.rid) || (reel && reel.rid) || "", part, line: (target && (target.line || target.section)) || "", label: (target && target.label) || "" });
    }, 250);
    return () => clearTimeout(t);
  }, [route.view, project && project.id, presetOpen, refOpen && refOpen.rid, reel, target]);

  // a new section starts at its top
  useEffect(() => {
    try {
      window.scrollTo(0, 0);
    } catch (e) {}
  }, [route.view]);
  const go = (view) => {
    location.hash = OF_PROJECT.includes(view) && project ? view + "-" + project.id : view;
  };
  const pinTo = (dest, pin) => {
    if (!project) return;
    let on = dest.label;
    if (dest.line || dest.section) {
      const path = dest.line ? linesAt(project.id) : "projects/" + project.id + "/sections";
      const d = colNow(path).find((x) => x.id === (dest.line || dest.section));
      if (!d) return;
      const s = setOn(path, d, { pins: (d.pins || []).concat(pin) });
      if (!scriptHost || scriptHost.pid !== project.id) runOps([s.fwd]);
      else scriptHost.act({ fwd: [s.fwd], back: [s.back] }, null); // the timeline is open under this: its Undo covers it
      if (dest.line) on = lineLabel(linesOf(project.id).findIndex((x) => x.id === d.id));
    } else if (dest.slot) {
      const cur = ((project.look || {}).slots || {})[dest.slot];
      actions.patchProject(project.id, { look: { slots: { [dest.slot]: (Array.isArray(cur) ? cur : []).concat(pin) } } });
    }
    touchProject(project.id);
    toast("Pinned to " + on + ".", "", "pinned");
  };
  const ui = {
    project,
    setProject: (id) => {
      setPid(id);
      if (id && OF_PROJECT.includes(route.view)) location.hash = route.view + "-" + id;
    },
    go,
    target,
    setTarget,
    setReel,
    // the timeline, with the presets or the references already open beside it
    toTimeline: (tab) => {
      S.shelf = tab;
      go("timeline");
    },
    pick: (opts) => setPicker(opts),
    // the part of the reel a pin points at, marked again on that reel
    trimPin: (pin, label, onPick) => setPicker({ target: label, refsOnly: true, changing: true, startRef: pin.refId, startRange: isNum(pin.in) && isNum(pin.out) ? { in: pin.in, out: pin.out } : null, onPick }),
    openRef: (rid, range) => setRefOpen({ rid, range: range || null }),
    openPreset: (id, edit) => {
      setPresetEdit(!!edit);
      setPresetOpen(id);
    },
    savePreset: (seed) => setSaving(seed),
    openPin: (pin) => (pin.kind === "preset" ? setPresetOpen(pin.presetId) : setRefOpen({ rid: pin.refId, range: isNum(pin.in) ? { in: pin.in, out: pin.out } : null })),
    choose: (opts) => setChooser(opts),
    pinTo,
    setLook: (presetId) => {
      if (!project) return;
      actions.patchProject(project.id, { look: { preset: presetId } });
      toast("Set as the look of the whole video.");
    },
    compare: (opts) => setCompare(opts),
  };

  const nav = [
    ["board", "Board"],
    ["timeline", "Timeline"],
    ["review", "Review"],
    ["references", "References", col("refs").length],
    ["presets", "Presets", col("presets").filter((p) => p.status !== "in-progress" && p.status !== "archived").length],
    ["rules", "House rules"],
  ];
  const projItems = projects
    .map((p) => ({ label: p.name || "Untitled edit", hint: (p.format || "") + (p.id === pid ? " \u00b7 open" : ""), onClick: () => ui.setProject(p.id) }))
    .concat(projects.length ? ["-"] : [], [
      {
        icon: "plus",
        label: "New project",
        onClick: () => {
          setNaming(true);
          setPid(null);
          location.hash = "board";
        },
      },
    ]);
  const bar = html`<header className="bar">
    <div className="wrap bar-in">
      <a className="brand" href="#board">Cut room</a>
      ${S.phase === "ready" && html`<${Menu} className="btn small" label=${project ? (project.name || "Untitled edit").slice(0, 28) : "Projects"} items=${projItems} align="left" ariaLabel="Switch project" />`}
      <nav className="nav" aria-label="Sections">
        ${nav.map(
          ([v, name, n]) =>
            html`<a
              key=${v}
              href=${"#" + v}
              aria-current=${route.view === v ? "page" : undefined}
              onClick=${(e) => {
                e.preventDefault();
                go(v);
              }}
              >${name}${n ? html`<span className="count">${n}</span>` : null}</a
            >`,
        )}
      </nav>
      <span className="sp"></span>
      <div className="bar-tools"><claude-people></claude-people><claude-comment></claude-comment><claude-share></claude-share></div>
    </div>
  </header>`;

  let body;
  if (S.phase === "connecting") {
    body = html`<main className="wrap boot"><h1>Opening the board\u2026</h1><div className="skel"></div><div className="skel" style=${{ maxWidth: 300 }}></div></main>`;
  } else if (S.phase === "absent") {
    body = html`<main className="wrap boot">
      <h1>Open this board in Claude</h1>
      <p style=${{ maxWidth: "58ch" }}>Cut room keeps your projects, references and presets with the page, so it needs you signed in. Open it from your artifacts in Claude and everything will be here.</p>
    </main>`;
  } else if (S.phase === "lost") {
    body = html`<main className="wrap boot"><h1>This view lost the board</h1><p>Your access changed or the connection dropped. Reload the page to pick it up again.</p></main>`;
  } else if (route.view === "references") body = html`<${ReferencesView} ui=${ui} />`;
  else if (route.view === "presets") body = html`<${PresetsView} ui=${ui} />`;
  else if (route.view === "rules") body = html`<${RulesView} />`;
  else if (!ready("projects")) body = html`<main className="wrap boot"><div className="skel"></div><div className="skel" style=${{ maxWidth: 300 }}></div></main>`;
  else if (!project)
    body = html`<${NewProject}
      onMade=${(id) => {
        setNaming(false);
        ui.setProject(id);
      }}
    />`;
  else if (route.view === "timeline") body = html`<${TimelineView} key=${project.id} pid=${project.id} ui=${ui} />`;
  else if (route.view === "review") body = html`<${ReviewView} key=${project.id} pid=${project.id} ui=${ui} />`;
  else body = html`<${BoardView} key=${project.id} pid=${project.id} ui=${ui} />`;

  return html`<div className=${route.view === "timeline" && project ? "wide" : undefined}>
    ${bar}
    ${S.slow && S.phase === "ready" && html`<div className="wrap" style=${{ paddingTop: 12 }}><div className="notice warn">Can\u2019t reach the board\u2019s data yet. Anything shown may be out of date; it updates by itself when the connection is back.</div></div>`}
    ${body}
    ${picker &&
    html`<${Picker}
      target=${picker.target}
      line=${picker.line}
      pid=${pid}
      tab=${picker.tab}
      looksFirst=${picker.looksFirst}
      refsOnly=${picker.refsOnly}
      changing=${picker.changing}
      startRef=${picker.startRef}
      startRange=${picker.startRange}
      onClose=${() => setPicker(null)}
      onPutOn=${(id, pin) => {
        setPicker(null);
        pinTo({ line: id }, asPin(pin));
      }}
      onPick=${(pin) => {
        const f = picker.onPick;
        setPicker(null);
        f(pin.kind === "ref" ? Object.assign({ match: "exact" }, pin) : pin);
      }}
    />`}
    ${presetOpen &&
    html`<${PresetDetail}
      key=${presetOpen}
      id=${presetOpen}
      startEdit=${presetEdit}
      ui=${ui}
      onClose=${() => {
        setPresetOpen(null);
        setPresetEdit(false);
        if (/^#preset-/.test(location.hash)) location.hash = "presets";
      }}
    />`}
    ${refOpen && html`<${RefDetail} key=${refOpen.rid} rid=${refOpen.rid} startRange=${refOpen.range} pid=${pid} ui=${ui} onClose=${() => setRefOpen(null)} />`}
    ${chooser &&
    html`<${LineChooser}
      pid=${pid}
      what=${chooser.what}
      onClose=${() => setChooser(null)}
      onChoose=${(dest) => {
        const f = chooser.onChoose;
        setChooser(null);
        f(dest);
      }}
    />`}
    ${saving && html`<${SavePreset} seed=${saving} ui=${ui} onClose=${() => setSaving(null)} />`}
    ${compare && html`<${Compare} ...${compare} onClose=${() => setCompare(null)} />`}
    ${copy && html`<${CopyDialog} text=${copy} onClose=${() => setCopy(null)} />`}
    <${Toasts} />
  </div>`;
}

ReactDOM.createRoot(document.getElementById("app")).render(html`<${App} />`);
boot();
