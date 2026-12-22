/* Cut room: the timeline. One project on one timeline: the voiceover runs the whole length, finished parts and uploaded
   clips sit over it where they belong, and wherever there is no clip the picture is plain black. Clips move, trim, split
   and stack; every change is saved as it is made and can be undone. Notes left here follow the clip they were left on.
     projects/{pid}.vo              { video, dur, rate, peaks[], vol, muted, name, at }   the sound, stored in an MP4; `at`: where on the
                                    timeline it starts (0 when missing), later than 0 when something plays before the script does
     projects/{pid}.layers          { "1": { off } }   a whole track switched off, by its number
     projects/{pid}/clips/{id}      name, video, poster, strip, dur (the file's), fps, w, h, at, in, out (seconds), track (0 is the
                                    lowest; a higher one covers it), off (switched off: not seen, not heard), sound (its own
                                    sound on; a covered clip is silent), vol, fit ("fit"|"fill"), ver, versions[{ ver, video, poster, strip, dur, fps, w, h, note }], by, addedAt */
const TRACK_MAX = 4;
const LANE_H = 56;
const SEC_H = 30;
const lenOf = (c) => Math.max(0, c.out - c.in);
const endOf = (c) => c.at + lenOf(c);
const r4 = (x) => Math.round(x * 10000) / 10000;
const voAt = (vo) => (vo && isNum(vo.at) ? Math.max(0, vo.at) : 0);
const activeAt = (c, t) => t >= c.at - 1e-4 && t < endOf(c) - 1e-4;
/* Is this clip in the film: not switched off itself, and not on a track that is. The clips a page works with carry the answer as `hid`. */
const layerOff = (layers, k) => !!(layers && layers[k] && layers[k].off);
const withHid = (clips, layers) => clips.map((c) => (!!c.hid === !!(c.off || layerOff(layers, c.track)) ? c : Object.assign({}, c, { hid: !c.hid })));
/* What shows at a moment: the clip on the highest track that is switched on, else nothing (black). */
const topAt = (clips, t) => clips.reduce((best, c) => (!c.hid && activeAt(c, t) && (!best || c.track > best.track || (c.track === best.track && c.at > best.at)) ? c : best), null);
const ratioOf = (f) => {
  const m = String(f || "16:9").split(":");
  return [parseFloat(m[0]) || 16, parseFloat(m[1]) || 9];
};
/* The stretches with a picture, merged, to say how much is still black. */
function covered(clips) {
  const xs = clips.filter((c) => !c.hid).map((c) => [c.at, endOf(c)]).sort((a, b) => a[0] - b[0]);
  const out = [];
  xs.forEach((x) => {
    const l = out[out.length - 1];
    if (l && x[0] <= l[1] + 0.02) l[1] = Math.max(l[1], x[1]);
    else out.push([x[0], x[1]]);
  });
  return out;
}

/* A video file read in the browser before it is uploaded: its length and shape, a poster and a 16-frame strip. */
function probeClip(file) {
  return new Promise((resolve) => {
    const url = URL.createObjectURL(file);
    const v = document.createElement("video");
    let done = false;
    const info = { url, dur: 0, w: 0, h: 0 };
    const finish = () => {
      if (done) return;
      done = true;
      clearTimeout(guard);
      v.removeAttribute("src");
      v.load();
      resolve(info);
    };
    const guard = setTimeout(finish, 20000);
    const blobOf = (c, q) => new Promise((r) => c.toBlob(r, "image/jpeg", q));
    const seek = (x) =>
      new Promise((r) => {
        const t = setTimeout(r, 2500);
        v.onseeked = () => {
          clearTimeout(t);
          r();
        };
        v.currentTime = x;
      });
    v.muted = true;
    v.playsInline = true;
    v.preload = "auto";
    v.onerror = finish;
    v.onloadeddata = async () => {
      v.onloadeddata = null;
      try {
        if (!isFinite(v.duration)) await seek(1e6); // a recording without a length in its header
        info.dur = isFinite(v.duration) ? Math.round(v.duration * 1000) / 1000 : 0;
        info.w = v.videoWidth;
        info.h = v.videoHeight;
        if (!info.w || !info.dur) return finish();
        const n = 16;
        const s = document.createElement("canvas");
        s.width = 120 * n;
        s.height = 96;
        const g = s.getContext("2d");
        const k = Math.max(120 / info.w, 96 / info.h);
        for (let i = 0; i < n && !done; i++) {
          await seek(((i + 0.5) / n) * info.dur);
          g.save();
          g.beginPath();
          g.rect(i * 120, 0, 120, 96);
          g.clip();
          g.drawImage(v, i * 120 + 60 - (info.w * k) / 2, 48 - (info.h * k) / 2, info.w * k, info.h * k);
          g.restore();
          if (i === 5) {
            const p = document.createElement("canvas");
            const q = Math.min(1, 640 / Math.max(info.w, info.h));
            p.width = Math.round(info.w * q);
            p.height = Math.round(info.h * q);
            p.getContext("2d").drawImage(v, 0, 0, p.width, p.height);
            info.posterBlob = await blobOf(p, 0.8);
          }
        }
        info.stripBlob = await blobOf(s, 0.72);
      } catch (e) {}
      finish();
    };
    v.src = url;
  });
}

// ---------------------------------------------------------------- the picture
/* Plays the timeline. One <video> per clip near the playhead, stacked in the frame, only the top one showing; the voice
   is the clock while it plays, and each clip is held to it. If the clip that should show is still loading, everything
   waits for it, so nothing plays past a picture that is not there yet. */
function Stage({ clips, vo, dur, fps, format, apiRef, onTime, onState, overlay }) {
  const box = useRef(null);
  const els = useRef({});
  const voice = useRef(null);
  const st = useRef({ t: 0, playing: false, last: 0, raf: 0, speed: 1, heldAt: 0 });
  const live = useRef({});
  live.current = { clips, vo, dur, fps, onTime, onState };
  const [size, setSize] = useState(null);
  const [playing, setPlaying] = useState(false);
  const [waiting, setWaiting] = useState(false);
  const [started, setStarted] = useState(false);
  const [near, setNear] = useState(0);
  const [aw, ah] = ratioOf(format);

  useLayoutEffect(() => {
    const el = box.current;
    if (!el) return;
    const fit = () => {
      // on a wide screen the picture leaves room for the timeline under it, so both stay in view
      const tall = window.innerWidth >= 1080 ? clamp(window.innerHeight - 566, 220, window.innerHeight * 0.62) : Math.max(200, window.innerHeight * 0.4);
      const s = Math.min((el.clientWidth || 320) / aw, tall / ah);
      setSize({ w: Math.max(2, Math.floor(aw * s)), h: Math.max(2, Math.floor(ah * s)) });
    };
    fit();
    const ro = typeof ResizeObserver !== "undefined" ? new ResizeObserver(fit) : null;
    if (ro) ro.observe(el);
    window.addEventListener("resize", fit);
    return () => {
      if (ro) ro.disconnect();
      window.removeEventListener("resize", fit);
    };
  }, [aw, ah]);

  // a paused seek lands mid-frame, so rounding never shows the frame before
  const still = (c, x) => (Math.floor(clamp(x, 0, Math.max(0, c.dur - 0.001)) * (c.fps || 30) + 1e-3) + 0.5) / (c.fps || 30);
  const seekEl = (el, x) => {
    if (el.seeking) {
      el._want = x; // while scrubbing, only the newest place matters
      return;
    }
    if (Math.abs(el.currentTime - x) < 0.004) return;
    try {
      el.currentTime = x;
    } catch (e) {}
  };
  const playEl = (el) => {
    if (el._starting) return;
    el._starting = true;
    const p = el.play();
    const end = () => (el._starting = false);
    if (!p || !p.then) return end();
    p.then(end, (e) => {
      end();
      if (e && e.name === "NotAllowedError") {
        el._quiet = true; // the browser wants a tap for this one's sound: show it silent rather than not at all
        el.muted = true;
      }
    });
  };
  const apply = useCallback(() => {
    const { t, playing: on, speed } = st.current;
    const { clips: cs } = live.current;
    const top = topAt(cs, t);
    cs.forEach((c) => {
      const el = els.current[c.id];
      if (!el) return;
      const rel = t - c.at;
      const is = activeAt(c, t);
      const seen = !!top && top.id === c.id;
      const vis = seen ? "visible" : "hidden";
      if (el.style.visibility !== vis) el.style.visibility = vis;
      const mute = !seen || !c.sound || !!el._quiet; // you hear the clip you see: two versions of a part never sound together
      if (el.muted !== mute) el.muted = mute;
      const vol = clamp(isNum(c.vol) ? c.vol : 1, 0, 1);
      if (Math.abs(el.volume - vol) > 0.001) el.volume = vol;
      const x = c.in + rel;
      if (is && on) {
        if (el.paused) {
          if (Math.abs(el.currentTime - x) > 0.05) seekEl(el, x);
          playEl(el);
        } else if (!el.seeking) {
          const d = el.currentTime - x;
          let rate = speed;
          if (Math.abs(d) > 0.2) seekEl(el, x + 0.04);
          else if (Math.abs(d) > 0.02) rate = speed * clamp(1 - d * 3, 0.85, 1.15);
          if (Math.abs(el.playbackRate - rate) > 0.004) el.playbackRate = rate;
        }
        return;
      }
      if (!el.paused) el.pause();
      if (is) seekEl(el, still(c, x));
      else if (rel < 0) seekEl(el, still(c, c.in)); // cued on its first frame, ready for the cut
    });
  }, []);
  const show = (x) => live.current.onTime && live.current.onTime(x);
  const hold = () => {
    Object.values(els.current).forEach((el) => el && !el.paused && el.pause());
    if (voice.current && !voice.current.paused) voice.current.pause();
  };
  const pause = useCallback(() => {
    const s = st.current;
    if (!s.playing) return;
    s.playing = false;
    s.until = 0;
    cancelAnimationFrame(s.raf);
    hold();
    s.t = clamp(frameOf(s.t, live.current.fps) / live.current.fps, 0, live.current.dur);
    apply();
    setPlaying(false);
    setWaiting(false);
    show(s.t);
    live.current.onState && live.current.onState(false);
  }, []);
  const tick = useCallback((ts) => {
    const s = st.current;
    if (!s.playing) return;
    const { clips: cs, vo: vd, dur: total } = live.current;
    const dt = Math.min(0.25, Math.max(0, (ts - s.last) / 1000)) * s.speed;
    s.last = ts;
    const v = voice.current;
    const said = s.t - voAt(vd); // where in the recording this moment is; below 0 the voice has not started yet
    const talk = !!(v && vd && !v.error && said > -1e-3 && said < vd.dur - 0.06);
    const top = topAt(cs, s.t);
    const el = top && els.current[top.id];
    const slow = (top && (!el || (!el.error && el.readyState < 2))) || (talk && v.readyState < 3 && !v.seeking);
    if (slow) {
      if (!s.heldAt) s.heldAt = ts;
      if (ts - s.heldAt > 300) setWaiting(true);
      if (ts - s.heldAt < 9000) {
        hold();
        if (el && el.paused) seekEl(el, top.in + s.t - top.at);
        s.raf = requestAnimationFrame(tick);
        return;
      }
    } else if (s.heldAt) {
      s.heldAt = 0;
      setWaiting(false);
    }
    let nt = s.t + dt;
    if (talk) {
      if (v.paused) {
        if (Math.abs(v.currentTime - said) > 0.03 && !v.seeking) v.currentTime = Math.max(0, said);
        playEl(v);
        if (!v._ran) nt = s.t; // the first start waits for the voice rather than running ahead of it
      } else if (!v.seeking) {
        v._ran = true;
        const d = v.currentTime + voAt(vd) - nt;
        nt = Math.abs(d) > 0.25 ? v.currentTime + voAt(vd) : nt + d * 0.12;
      }
    } else if (v && !v.paused) v.pause();
    if (nt >= (s.until || total) - 1e-3) {
      s.t = s.until || total;
      pause();
      return;
    }
    s.t = nt;
    apply();
    show(nt);
    const nb = Math.floor(nt / 2);
    if (nb !== s.near) {
      s.near = nb;
      setNear(nb);
    }
    s.raf = requestAnimationFrame(tick);
  }, []);
  const play = useCallback(() => {
    const s = st.current;
    if (s.playing) return;
    if (s.t >= live.current.dur - 0.02) s.t = 0;
    s.playing = true;
    s.last = performance.now();
    s.heldAt = 0;
    setStarted(true);
    setPlaying(true);
    live.current.onState && live.current.onState(true);
    const v = voice.current;
    const said = s.t - voAt(live.current.vo);
    if (v && live.current.vo && said < live.current.vo.dur - 0.06) {
      if (Math.abs(v.currentTime - Math.max(0, said)) > 0.03) v.currentTime = Math.max(0, said);
      v._ran = said < 0; // before its start the film does not wait for it
      playEl(v); // inside the click, so the browser allows the sound; if its time has not come, the next tick stops it again and it joins in later
    }
    apply();
    s.raf = requestAnimationFrame(tick);
  }, []);
  const seek = useCallback((x) => {
    const s = st.current;
    const { dur: total, fps: f, vo: vd } = live.current;
    s.until = 0;
    s.t = clamp(x, 0, total);
    if (!s.playing) s.t = clamp(Math.floor(s.t * f + 1e-3) / f, 0, total);
    const v = voice.current;
    if (v && vd) seekEl(v, clamp(s.t - voAt(vd), 0, vd.dur));
    apply();
    show(s.t);
    const nb = Math.floor(s.t / 2);
    if (nb !== s.near) {
      s.near = nb;
      setNear(nb);
    }
  }, []);
  /* The frame as a picture, for a note's drawing. */
  const compose = () => {
    const c = document.createElement("canvas");
    const k = 1280 / Math.max(aw, ah);
    c.width = Math.round(aw * k);
    c.height = Math.round(ah * k);
    const g = c.getContext("2d");
    g.fillStyle = "#000";
    g.fillRect(0, 0, c.width, c.height);
    const top = topAt(live.current.clips, st.current.t);
    const el = top && els.current[top.id];
    if (el && el.videoWidth && el.readyState >= 2) {
      const z = (top.fit === "fill" ? Math.max : Math.min)(c.width / el.videoWidth, c.height / el.videoHeight);
      const w = el.videoWidth * z;
      const h = el.videoHeight * z;
      try {
        g.drawImage(el, (c.width - w) / 2, (c.height - h) / 2, w, h);
      } catch (e) {}
    }
    return c;
  };
  useEffect(() => {
    if (apiRef)
      apiRef.current = {
        play,
        pause,
        seek,
        toggle: () => (st.current.playing ? pause() : play()),
        playPart: (a, b) => {
          pause();
          seek(a);
          play();
          st.current.until = b;
        },
        step: (n) => {
          pause();
          seek((Math.max(0, frameOf(st.current.t, live.current.fps) + n) + 0.01) / live.current.fps);
        },
        time: () => st.current.t,
        playing: () => st.current.playing,
        speed: (x) => {
          st.current.speed = x;
          if (voice.current) voice.current.playbackRate = x;
        },
        video: compose,
        settle: (x) =>
          new Promise((r) => {
            pause();
            seek(x);
            const t0 = performance.now();
            const wait = () => {
              const top = topAt(live.current.clips, st.current.t);
              const el = top && els.current[top.id];
              if (!el || (!el.seeking && el.readyState >= 2) || performance.now() - t0 > 2500) r();
              else setTimeout(wait, 30);
            };
            setTimeout(wait, 60);
          }),
      };
  });
  // a clip moved, trimmed or swapped while paused: show what is under the playhead now
  useEffect(() => {
    if (!st.current.playing) {
      if (st.current.t > dur) seek(dur);
      else apply();
    }
  }, [clips, dur]);
  useEffect(() => {
    if (voice.current && vo) {
      voice.current.volume = clamp(isNum(vo.vol) ? vo.vol : 1, 0, 1);
      voice.current.muted = !!vo.muted;
    }
  }, [vo]);
  useEffect(() => {
    const away = () => document.hidden && pause();
    document.addEventListener("visibilitychange", away);
    return () => {
      document.removeEventListener("visibilitychange", away);
      st.current.playing = false;
      cancelAnimationFrame(st.current.raf);
    };
  }, []);

  const at = near * 2;
  const mounted = clips.length <= 14 ? clips : clips.filter((c) => c.at < at + 14 && endOf(c) > at - 5);
  return html`<div className="tl-stage" ref=${box}>
    <div className="tl-frame" style=${size ? { width: size.w, height: size.h } : { width: "100%", aspectRatio: aw + " / " + ah }} onClick=${() => !overlay && apiRef.current && apiRef.current.toggle()}>
      ${mounted.map(
        (c) =>
          html`<video
            key=${c.id + (c.video || c.local)}
            ref=${(el) => {
              if (el) {
                els.current[c.id] = el;
                if (!el._seen) {
                  el._seen = true;
                  el.muted = true;
                  el.style.visibility = "hidden";
                }
              } else delete els.current[c.id];
            }}
            src=${c.local || blobUrl(c.video)}
            style=${{ objectFit: c.fit === "fill" ? "cover" : "contain", zIndex: c.track + 1 }}
            playsInline
            preload="auto"
            onLoadedData=${() => apply()}
            onSeeked=${(e) => {
              const el = e.target;
              if (el._want != null) {
                const x = el._want;
                el._want = null;
                seekEl(el, x);
              }
            }}
          ></video>`,
      )}
      ${vo && vo.video && html`<audio ref=${voice} src=${blobUrl(vo.video)} preload="auto" onSeeked=${(e) => { const el = e.target; if (el._want != null) { const x = el._want; el._want = null; seekEl(el, x); } }}></audio>`}
      ${overlay}
      ${!started && !overlay && html`<span className="tl-play" aria-hidden="true"><span><${Icon} name="play" size="24" /></span></span>`}
      ${waiting && html`<span className="tl-wait" role="status">Loading the clip\u2026</span>`}
    </div>
  </div>`;
}

// ---------------------------------------------------------------- what sits on the timeline: clips, lines, sections, the voice
const ClipBar = React.memo(function ClipBar({ c, pps, sel, onDown, onFocus, dragging }) {
  const w = lenOf(c) * pps;
  const cell = Math.round((LANE_H - 10) * 1.25);
  const n = c.strip && w > 6 ? Math.min(80, Math.ceil(w / cell)) : 0;
  const cells = [];
  for (let i = 0; i < n; i++) {
    const x = c.in + ((i + 0.5) * cell) / pps;
    const k = clamp(Math.floor((x / (c.dur || 1)) * 16), 0, 15);
    cells.push(html`<i key=${i} style=${{ width: cell, backgroundImage: "url(" + (c.localStrip || blobUrl(c.strip)) + ")", backgroundSize: cell * 16 + "px 100%", backgroundPosition: -k * cell + "px 0" }}></i>`);
  }
  return html`<div
    className=${cx("tl-clip", sel && "sel", dragging && "drag", c.pending && "pending", c.hid && "hid", w < 46 && "thin")}
    style=${{ left: c.at * pps, width: Math.max(3, w) }}
    data-clip=${c.id}
    tabIndex="0"
    role="button"
    aria-pressed=${sel}
    aria-label=${(c.name || "Clip") + ", " + fmtRange(c.at, endOf(c)) + ", track " + (c.track + 1) + (c.hid ? ", switched off" : "")}
    title=${(c.name || "Clip") + " \u00b7 " + fmtRange(c.at, endOf(c)) + (c.off ? " \u00b7 off (V switches it on)" : c.hid ? " \u00b7 its layer is off" : "")}
    onPointerDown=${(e) => onDown(e, c, "move")}
    onFocus=${() => onFocus(c.id)}
  >
    <span className="cells">${cells}</span>
    <span className="nm">${c.pending ? "Uploading\u2026 " : ""}${c.name || "Clip"}${c.ver && (c.versions || []).length > 1 ? html`<small>${c.ver}</small>` : null}</span>
    ${c.hid && w > 24 ? html`<span className="off"><${Icon} name="eyeoff" size="12" /></span>` : !c.sound && w > 70 && html`<span className="off"><${Icon} name="mute" size="12" /></span>`}
    <span className="edge l" onPointerDown=${(e) => onDown(e, c, "in")}></span>
    <span className="edge r" onPointerDown=${(e) => onDown(e, c, "out")}></span>
  </div>`;
});

/* Where the words of a line stand when zoomed in: each at its own moment, or just after the one before if that is in the way. */
let ruler = null;
const wordW = {};
function widthOf(w) {
  if (!wordW[w]) {
    ruler = ruler || document.createElement("canvas").getContext("2d");
    ruler.font = "12px " + getComputedStyle(document.body).fontFamily;
    wordW[w] = ruler.measureText(w).width;
  }
  return wordW[w];
}
function wordsAt(l, pps) {
  let end = 0;
  return wordsOf(l).map((x) => {
    const at = Math.max((x.a - l.t0) * pps + 5, end);
    end = at + widthOf(x.w) + 4;
    return { w: x.w, at };
  });
}
/* A line of the script where it is spoken, with what is pinned to it. A click puts the playhead on the word under it, a double
   click opens the words to edit, and an edge takes in words from the line beside it, or gives some up. */
const LineBlock = React.memo(function LineBlock({ l, label, pps, on, sel, over, first, last, dragging, onPick, onWrite, onEdge }) {
  const w = Math.max(3, (l.t1 - l.t0) * pps - 2);
  const pins = l.pins || [];
  const fit = Math.max(0, Math.floor((w - 40) / 27));
  const show = pins.length > fit ? Math.max(0, fit - 1) : pins.length;
  const ws = pps >= 120 ? wordsAt(l, pps) : [];
  return html`<div
    role="button"
    tabIndex="0"
    className=${cx("ln", on && "on", sel && "sel", over && "over", dragging && "drag", lineState(l))}
    style=${{ left: l.t0 * pps, width: w }}
    data-drop=${"line:" + l.id}
    data-line=${l.id}
    title=${l.text}
    aria-pressed=${sel}
    aria-label=${label + ": " + l.text}
    onClick=${(e) => onPick(l, e)}
    onDoubleClick=${(e) => onWrite(l, e)}
    onKeyDown=${(e) => {
      if (e.key !== "Enter" || e.target !== e.currentTarget) return;
      e.preventDefault();
      e.stopPropagation();
      if (sel) onWrite(l);
      else onPick(l);
    }}
  >
    <span className="top"><b>${w > 26 ? label : ""}</b>${pins.slice(0, show).map((pin) => html`<${PinThumb} key=${pin.id} pin=${pin} />`)}${pins.length > show && w > 44 ? html`<em>${show ? "+" + (pins.length - show) : pins.length}</em>` : null}</span>
    ${ws.length ? ws.map((x, i) => html`<i key=${i} className="wd" style=${{ left: x.at }}>${x.w}</i>`) : w > 30 && html`<span className="tx">${l.text}</span>`}
    ${w > 24 && !first && html`<span className="edge l" onPointerDown=${(e) => onEdge(e, l, "l")}></span>`}
    ${w > 24 && !last && html`<span className="edge r" onPointerDown=${(e) => onEdge(e, l, "r")}></span>`}
  </div>`;
});
/* The words of one line, open over its block. It follows the cursor: after Enter it is on the new line. */
function LineEditor({ pid, l, label, x, width, now, onCaret, onMark, onClose }) {
  const box = useRef(null);
  return html`<div
    className="ln-edit"
    ref=${box}
    style=${{ left: x, width }}
    onPointerDown=${(e) => e.stopPropagation()}
    onBlur=${() => setTimeout(() => box.current && !box.current.contains(document.activeElement) && onClose(), 0)}
  >
    <div className="row"><b>${label}</b><span className="mono">${fmtRange(l.t0, l.t1)}</span><span className="sp"></span><button type="button" className="btn icon small quiet" onClick=${onClose} aria-label="Close"><${Icon} name="x" size="13" /></button></div>
    <${ScriptLine} key=${l.id} pid=${pid} line=${l} where="row" now=${now} placeholder="The words of this line" onCaret=${onCaret} onMark=${onMark} onLeave=${onClose} />
  </div>`;
}

/* A marked section: drag it to move it, its edges to stretch it. */
const SecBar = React.memo(function SecBar({ s, label, row, pps, sel, over, dragging, onDown, onPick }) {
  const w = Math.max(6, (s.t1 - s.t0) * pps);
  const pins = s.pins || [];
  const fit = Math.max(0, Math.floor((w - 34) / 27));
  return html`<div
    className=${cx("sec", sel && "sel", over && "over", dragging && "drag", lineState(s))}
    style=${{ left: s.t0 * pps, width: w, top: 4 + row * SEC_H }}
    data-drop=${"sec:" + s.id}
    data-sec=${s.id}
    role="button"
    tabIndex="0"
    aria-pressed=${sel}
    aria-label=${"Section " + label + ", " + fmtRange(s.t0, s.t1)}
    title=${label + " \u00b7 " + fmtRange(s.t0, s.t1) + (s.note ? "\n" + s.note : "")}
    onPointerDown=${(e) => onDown(e, s, "sec-move")}
    onKeyDown=${(e) => e.key === "Enter" && onPick("sec", s.id)}
  >
    ${w > 24 && html`<b>${label}</b>`}
    ${pins.slice(0, fit).map((pin) => html`<${PinThumb} key=${pin.id} pin=${pin} />`)}
    ${w > 60 + Math.min(fit, pins.length) * 27 && s.note && html`<span className="tx">${s.note}</span>`}
    <span className="edge l" onPointerDown=${(e) => onDown(e, s, "sec-in")}></span>
    <span className="edge r" onPointerDown=${(e) => onDown(e, s, "sec-out")}></span>
  </div>`;
});

const Wave = React.memo(function Wave({ vo }) {
  const d = useMemo(() => {
    const p = vo.peaks || [];
    if (!p.length) return "";
    const top = p.map((v, i) => i + "," + (50 - Math.max(1, v * 0.46)).toFixed(1));
    const low = p.map((v, i) => i + "," + (50 + Math.max(1, v * 0.46)).toFixed(1)).reverse();
    return "M" + top.concat(low).join("L") + "Z";
  }, [vo.peaks]);
  return html`<svg className=${cx("tl-wave", vo.muted && "off")} viewBox=${"0 0 " + Math.max(1, (vo.peaks || []).length) + " 100"} preserveAspectRatio="none" aria-hidden="true"><path d=${d} /></svg>`;
});

/* Seconds you can type. */
function Sec({ id, label, value, onCommit, disabled }) {
  return html`<label className="tl-sec" htmlFor=${id}
    ><span>${label}</span
    ><${Field}
      id=${id}
      className="tcin"
      value=${value.toFixed(2)}
      inputMode="decimal"
      onCommit=${(v) => {
        const x = parseFloat(v);
        if (isFinite(x) && !disabled) onCommit(x);
      }}
  /></label>`;
}
