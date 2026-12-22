/* Cut room: shared building blocks. */
const ICONS = {
  play: ["M7 4.5v15l13-7.5z", true],
  pause: ["M7 5h3.5v14H7zM13.5 5H17v14h-3.5z", true],
  plus: ["M12 5v14M5 12h14"],
  minus: ["M5 12h14"],
  flag: ["M6 21V4M6 5h11l-2.5 4L17 13H6"],
  x: ["M6 6l12 12M18 6L6 18"],
  check: ["M5 12.5l4.5 4.5L19 7.5"],
  down: ["M6 9l6 6 6-6"],
  up: ["M6 15l6-6 6 6"],
  godown: ["M12 5v14M6 13l6 6 6-6"],
  goup: ["M12 19V5M6 11l6-6 6 6"],
  back: ["M15 6l-6 6 6 6"],
  ext: ["M14 5h5v5M19 5l-8 8M11 6H6.5A1.5 1.5 0 005 7.5v10A1.5 1.5 0 006.5 19h10a1.5 1.5 0 001.5-1.5V13"],
  link: ["M10 14a4 4 0 005.7 0l3-3a4 4 0 00-5.7-5.7l-1 1M14 10a4 4 0 00-5.7 0l-3 3A4 4 0 0011 18.7l1-1"],
  copy: ["M9 9h10v11H9zM5 15V4h10"],
  trash: ["M5 7h14M10 7V4.5h4V7M7 7l1 12.5h8L17 7"],
  send: ["M4 12l16-7-6 15-2.5-6.5z"],
  image: ["M4 5.5h16v13H4zM4 15l4.5-4 4 3.5 3-2.5 4.5 4M9 9.5a.6.6 0 100-.01"],
  film: ["M4 5h16v14H4zM8 5v14M16 5v14M4 9.5h4M4 14.5h4M16 9.5h4M16 14.5h4"],
  cut: ["M7 7.5a2 2 0 110-.01zM7 16.5a2 2 0 110-.01zM8.6 8.6L20 18M8.6 15.4L20 6"],
  loop: ["M17 3.5l3 3-3 3M4 11.5v-1a4 4 0 014-4h12M7 20.5l-3-3 3-3M20 12.5v1a4 4 0 01-4 4H4"],
  prev: ["M15.5 6.5l-6 5.5 6 5.5zM7.5 6v12"],
  next: ["M8.5 6.5l6 5.5-6 5.5zM16.5 6v12"],
  search: ["M10.5 17a6.5 6.5 0 110-13 6.5 6.5 0 010 13zM20 20l-4.5-4.5"],
  dots: ["M6 12a.8.8 0 100-.01M12 12a.8.8 0 100-.01M18 12a.8.8 0 100-.01"],
  vol: ["M4.5 9.5v5h3.5l4.5 4v-13l-4.5 4zM16 9a4.5 4.5 0 010 6M18.5 6.5a8 8 0 010 11"],
  mute: ["M4.5 9.5v5h3.5l4.5 4v-13l-4.5 4zM16 9.5l5 5M21 9.5l-5 5"],
  eye: ["M2.8 12S6.2 6 12 6s9.2 6 9.2 6-3.4 6-9.2 6-9.2-6-9.2-6zM12 14.6a2.6 2.6 0 100-5.2 2.6 2.6 0 000 5.2z"],
  eyeoff: ["M4 4l16 16M9.6 6.3A9.7 9.7 0 0112 6c5.8 0 9.2 6 9.2 6a16 16 0 01-3.1 3.7M6 8.1A15.6 15.6 0 002.8 12S6.2 18 12 18c1.5 0 2.8-.4 4-1M10.1 10.2a2.6 2.6 0 003.7 3.7"],
  pin: ["M9 4h6l-1 6 3.5 3.5h-11L10 10zM12 13.5V20"],
  save: ["M6 4h9l4 4v12H6zM9 4v5h6M9 20v-6h6v6"],
  upload: ["M12 16V5M7.5 9.5L12 5l4.5 4.5M5 19h14"],
  note: ["M5 5h14v10H10l-5 4z"],
  book: ["M5 4.5h10a3 3 0 013 3V20H8a3 3 0 01-3-3zM5 17a3 3 0 013-3h10"],
};
function Icon({ name, size }) {
  const d = ICONS[name];
  if (!d) return null;
  const s = size || 16;
  return html`<svg width=${s} height=${s} viewBox="0 0 24 24" fill=${d[1] ? "currentColor" : "none"} stroke=${d[1] ? "none" : "currentColor"} strokeWidth="1.7" strokeLinecap="round" strokeLinejoin="round" aria-hidden="true"><path d=${d[0]} /></svg>`;
}

/* A text field that keeps what you type while you type it, saves after a pause and on blur,
   and takes a newer saved value only when you are not in it. */
function Field({ value, onCommit, multiline, className, placeholder, id, ariaLabel, inputMode, onEnter, autoFocus, minRows }) {
  const str = value == null ? "" : String(value);
  const [v, setV] = useState(str);
  const el = useRef(null);
  const st = useRef({ focused: false, last: str, cur: str, timer: null, commit: onCommit });
  st.current.commit = onCommit;
  useEffect(() => {
    if (!st.current.focused && str !== st.current.cur) {
      st.current.last = str;
      st.current.cur = str;
      setV(str);
    }
  }, [str]);
  const flush = () => {
    const s = st.current;
    clearTimeout(s.timer);
    if (s.cur !== s.last) {
      s.last = s.cur;
      s.commit(s.cur);
    }
  };
  useEffect(() => flush, []);
  useLayoutEffect(() => {
    const t = el.current;
    if (multiline && t) {
      t.style.height = "auto";
      t.style.height = t.scrollHeight + 2 + "px";
    }
  }, [v, multiline]);
  const props = {
    ref: el,
    id,
    className: className || (multiline ? "area" : "input"),
    placeholder,
    value: v,
    "aria-label": ariaLabel,
    inputMode,
    autoFocus,
    rows: multiline ? minRows || 1 : undefined,
    onFocus: () => {
      st.current.focused = true;
    },
    onBlur: () => {
      st.current.focused = false;
      flush();
    },
    onChange: (e) => {
      const s = st.current;
      s.cur = e.target.value;
      setV(s.cur);
      clearTimeout(s.timer);
      s.timer = setTimeout(flush, 900);
    },
    onKeyDown: (e) => {
      if (e.key === "Enter" && (!multiline || e.metaKey || e.ctrlKey)) {
        flush();
        if (onEnter) {
          e.preventDefault();
          onEnter(st.current.cur);
        } else if (!multiline) e.target.blur();
      }
    },
  };
  return multiline ? html`<textarea ...${props}></textarea>` : html`<input type="text" ...${props} />`;
}

const overlayStack = [];
function Overlay({ title, onClose, children, narrow, head, banner }) {
  const sheet = useRef(null);
  const close = useRef(onClose);
  close.current = onClose;
  useEffect(() => {
    const me = {};
    overlayStack.push(me);
    const prev = document.activeElement;
    const root = document.documentElement;
    const old = root.style.overflow;
    root.style.overflow = "hidden";
    const key = (e) => {
      // only the sheet on top answers Escape
      if (e.key === "Escape" && overlayStack[overlayStack.length - 1] === me) {
        e.preventDefault();
        close.current();
      }
    };
    document.addEventListener("keydown", key);
    if (sheet.current) sheet.current.focus();
    return () => {
      const i = overlayStack.indexOf(me);
      if (i >= 0) overlayStack.splice(i, 1);
      root.style.overflow = old;
      document.removeEventListener("keydown", key);
      if (prev && prev.focus) {
        try {
          prev.focus();
        } catch (e) {}
      }
    };
  }, []);
  return html`<div className="scrim" onMouseDown=${(e) => e.target === e.currentTarget && onClose()}>
    <div className=${cx("sheet", narrow && "narrow")} role="dialog" aria-modal="true" aria-label=${title} tabIndex="-1" ref=${sheet} style=${{ outline: "none" }}>
      <div className="sheet-head">
        ${head || html`<h2>${title}</h2>`}
        <span className="sp"></span>
        <button className="btn icon quiet" onClick=${onClose} aria-label="Close"><${Icon} name="x" /></button>
      </div>
      ${banner}
      <div className="sheet-body">${children}</div>
    </div>
  </div>`;
}

function Menu({ label, icon, items, className, align, ariaLabel, primary }) {
  const [open, setOpen] = useState(false);
  const wrap = useRef(null);
  useEffect(() => {
    if (!open) return;
    const away = (e) => {
      if (wrap.current && !wrap.current.contains(e.target)) setOpen(false);
    };
    const key = (e) => e.key === "Escape" && setOpen(false);
    document.addEventListener("mousedown", away);
    document.addEventListener("keydown", key);
    return () => {
      document.removeEventListener("mousedown", away);
      document.removeEventListener("keydown", key);
    };
  }, [open]);
  return html`<span className="menu-wrap" ref=${wrap}>
    <button className=${className || cx("btn", primary && "primary")} aria-haspopup="menu" aria-expanded=${open} aria-label=${ariaLabel} onClick=${() => setOpen(!open)}>
      ${icon && html`<${Icon} name=${icon} />`}${label}${label && html`<${Icon} name="down" size="14" />`}
    </button>
    ${open &&
    html`<div className=${cx("menu", align === "left" && "left")} role="menu">
      ${items.map((it, i) =>
        it === "-"
          ? html`<hr key=${i} />`
          : html`<button
              key=${i}
              role="menuitem"
              disabled=${it.disabled}
              onClick=${(e) => {
                setOpen(false);
                it.onClick(e);
              }}
            >
              ${it.icon && html`<span style=${{ paddingTop: 2 }}><${Icon} name=${it.icon} /></span>`}
              <span>${it.label}${it.hint && html`<small>${it.hint}</small>`}</span>
            </button>`,
      )}
    </div>`}
  </span>`;
}

/* True while the element is on screen or near it, so only the thumbnails in view hold a video. */
function useNear(ref) {
  const [near, setNear] = useState(false);
  useEffect(() => {
    const el = ref.current;
    if (!el || typeof IntersectionObserver === "undefined") {
      setNear(true);
      return;
    }
    const io = new IntersectionObserver((es) => es.forEach((e) => setNear(e.isIntersecting)), { rootMargin: "300px" });
    io.observe(el);
    return () => io.disconnect();
  }, []);
  return near;
}
/* A still that plays its clip (or one range of it) while the pointer is over it. With a range, the still is a
   frame of that range, taken from the video, so a pin shows the moment it means. */
function Clip({ poster, video, range, placeholder, badge, tag, aspect, onClick, contain, className, label }) {
  const [on, setOn] = useState(false);
  const [bad, setBad] = useState(false);
  const box = useRef(null);
  const v = useRef(null);
  const near = useNear(box);
  const a = range ? range.in : 0;
  const b = range ? range.out : Infinity;
  /* The still sits a third of the way into the range: a cut often opens on a flash or a black frame. */
  const still = range ? a + (b - a) * 0.34 : 0.5;
  const frameStill = !!video && (!!range || !poster || bad);
  const showVideo = !!video && near && (frameStill || on);
  useEffect(() => {
    const el = v.current;
    if (!el || !showVideo) return;
    if (!on) {
      el.pause();
      try {
        if (frameStill && Math.abs(el.currentTime - still) > 0.05) el.currentTime = still;
      } catch (e) {}
      return;
    }
    const start = () => {
      try {
        el.currentTime = a;
      } catch (e) {}
      const p = el.play();
      if (p && p.catch) p.catch(() => {});
    };
    if (el.readyState >= 1) start();
    else el.addEventListener("loadedmetadata", start, { once: true });
    const tick = () => {
      if (el.currentTime >= b || el.currentTime < a - 0.3) {
        try {
          el.currentTime = a;
        } catch (e) {}
      }
    };
    el.addEventListener("timeupdate", tick);
    return () => {
      el.removeEventListener("timeupdate", tick);
      el.pause();
    };
  }, [on, showVideo, a, b]);
  const inner = html`
    ${poster && !bad ? html`<img src=${blobUrl(poster)} alt="" loading="lazy" onError=${() => setBad(true)} />` : !frameStill || !near ? html`<span className="ph">${placeholder || ""}</span>` : null}
    ${showVideo && html`<video ref=${v} src=${blobUrl(video) + "#t=" + still.toFixed(3)} muted playsInline loop=${!range} preload="metadata"></video>`}
    ${tag && html`<span className="tag">${tag}</span>`} ${badge && html`<span className="badge">${badge}</span>`}
  `;
  const props = {
    ref: box,
    className: cx("thumb", contain && "contain", className),
    style: aspect ? { aspectRatio: aspect } : undefined,
    onMouseEnter: () => video && setOn(true),
    onMouseLeave: () => setOn(false),
    onFocus: () => video && setOn(true),
    onBlur: () => setOn(false),
  };
  return onClick ? html`<button ...${props} onClick=${onClick} aria-label=${label || "Open"}>${inner}</button>` : html`<span ...${props}>${inner}</span>`;
}

function Toasts() {
  useStore();
  return html`<div className="toasts" role="status" aria-live="polite">${S.toasts.map((t) => html`<div key=${t.id} className=${cx("toast", t.kind)}>${t.msg}</div>`)}</div>`;
}

function CopyDialog({ text, onClose }) {
  const ta = useRef(null);
  useEffect(() => {
    if (ta.current) {
      ta.current.focus();
      ta.current.select();
    }
  }, []);
  return html`<${Overlay} title="Copy this into your chat with Claude" onClose=${onClose} narrow>
    <p className="muted" style=${{ marginBottom: 10 }}>Copying isn\u2019t allowed here. Select the text and copy it yourself.</p>
    <textarea ref=${ta} className="area" style=${{ overflow: "auto", minHeight: 140 }} readOnly value=${text}></textarea>
  <//>`;
}

/* Asks before something that cannot be undone. The page has no confirm() dialog. */
function ConfirmButton({ label, confirmLabel, onConfirm, className, icon, ariaLabel }) {
  const [arm, setArm] = useState(false);
  useEffect(() => {
    if (!arm) return;
    const t = setTimeout(() => setArm(false), 3500);
    return () => clearTimeout(t);
  }, [arm]);
  return html`<button
    className=${cx(className || "btn small quiet", arm && "danger")}
    aria-label=${arm ? confirmLabel || "Confirm" : ariaLabel}
    onClick=${() => {
      if (arm) {
        setArm(false);
        onConfirm();
      } else setArm(true);
    }}
  >
    ${icon && !arm && html`<${Icon} name=${icon} />`}${arm ? confirmLabel || "Click again to delete" : label}
  </button>`;
}

function FileButton({ accept, onFiles, children, className, multiple, disabled, ariaLabel }) {
  const inp = useRef(null);
  return html`<button className=${className || "btn"} disabled=${disabled} aria-label=${ariaLabel} onClick=${() => inp.current && inp.current.click()}>
      ${children}
    </button>
    <input
      ref=${inp}
      type="file"
      accept=${accept}
      multiple=${multiple}
      hidden
      onChange=${(e) => {
        const files = Array.from(e.target.files || []);
        e.target.value = "";
        if (files.length) onFiles(files);
      }}
    />`;
}

function Images({ ids, onRemove }) {
  if (!ids || !ids.length) return null;
  return html`<div className="imgs">
    ${ids.map(
      (id) =>
        html`<span className="im" key=${id}>
          <a href=${blobUrl(id)} target="_blank" rel="noopener" aria-label="Open picture"><img src=${blobUrl(id)} alt="" loading="lazy" /></a>
          ${onRemove && html`<button className="x" aria-label="Remove picture" onClick=${() => onRemove(id)}><${Icon} name="x" size="11" /></button>`}
        </span>`,
    )}
  </div>`;
}
/* Pictures arrive by paste, by drop or from the file button; each is stored on the board and its id handed back. */
function useImageIntake(onAdd) {
  const busy = useRef(0);
  const take = async (files) => {
    const imgs = files.filter((f) => /^image\//.test(f.type));
    if (!imgs.length) return false;
    for (const f of imgs) {
      busy.current++;
      try {
        onAdd(await uploadImage(f));
      } catch (e) {
        toast(uploadMessage(e), "bad");
      }
      busy.current--;
    }
    return true;
  };
  return {
    onPaste: (e) => {
      const files = Array.from((e.clipboardData && e.clipboardData.files) || []);
      if (files.some((f) => /^image\//.test(f.type))) {
        e.preventDefault();
        take(files);
      }
    },
    onDrop: (e) => {
      const files = Array.from((e.dataTransfer && e.dataTransfer.files) || []);
      if (files.some((f) => /^image\//.test(f.type))) {
        e.preventDefault();
        take(files);
      }
    },
    onDragOver: (e) => {
      if (e.dataTransfer && Array.from(e.dataTransfer.types || []).includes("Files")) e.preventDefault();
    },
    take,
  };
}
