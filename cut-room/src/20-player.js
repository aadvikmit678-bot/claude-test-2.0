/* Cut room: the player. Frame stepping at the video's own rate, in and out marks you can drag or type,
   looping the marked range, and note markers on the timeline for review. Times are seconds; the frame
   number shown is at the video's frame rate, the way the edit specs quote them ("5.67-8.0 s, frames 136-192").
   The picture is sized in pixels to its own shape, so a layer drawn over it (review drawings) lines up exactly.
   `compact` is the player in the panel beside the timeline; there the picture can also be picked up and dragged. */
function Player({ video, poster, strip, fps, dur: durProp, w, h, range, onRange, markers, activeMarker, onMarker, startAt, onTime, apiRef, maxVh, overlay, hint, compact, onGrab, onPlaying }) {
  const rate0 = fps || 30;
  const vref = useRef(null);
  const tl = useRef(null);
  const stage = useRef(null);
  const [t, setT] = useState(isNum(startAt) ? startAt : range ? range.in : 0);
  const [dur, setDur] = useState(durProp || 0);
  const [playing, setPlaying] = useState(false);
  const [speed, setSpeed] = useState(1);
  const [loop, setLoop] = useState(true);
  const [muted, setMuted] = useState(false);
  const [err, setErr] = useState(false);
  const [started, setStarted] = useState(false);
  const [nat, setNat] = useState({ w: w || 16, h: h || 9 });
  const [box, setBox] = useState(null);
  const live = useRef({});
  live.current = { range, loop, dur, onTime, onRange };

  useLayoutEffect(() => {
    const el = stage.current;
    if (!el) return;
    const fit = () => {
      const cw = el.clientWidth || 320;
      const mh = Math.max(compact ? 150 : 200, window.innerHeight * (maxVh || 0.62));
      const s = Math.min(cw / nat.w, mh / nat.h);
      setBox({ w: Math.max(2, Math.floor(nat.w * s)), h: Math.max(2, Math.floor(nat.h * s)) });
    };
    fit();
    let ro = null;
    if (typeof ResizeObserver !== "undefined") {
      ro = new ResizeObserver(fit);
      ro.observe(el);
    }
    window.addEventListener("resize", fit);
    return () => {
      if (ro) ro.disconnect();
      window.removeEventListener("resize", fit);
    };
  }, [nat.w, nat.h, maxVh]);

  const seek = useCallback((time, keepPlaying) => {
    const v = vref.current;
    const d = live.current.dur || (v && v.duration) || 0;
    const x = clamp(time, 0, Math.max(0, d - 0.001));
    if (v) {
      if (!keepPlaying && !v.paused) v.pause();
      try {
        v.currentTime = x;
      } catch (e) {}
    }
    setT(x);
    live.current.onTime && live.current.onTime(x);
  }, []);
  const play = useCallback(() => {
    const v = vref.current;
    if (!v) return;
    const r = live.current.range;
    if (r && live.current.loop && (v.currentTime < r.in - 0.02 || v.currentTime >= r.out - 0.02)) {
      try {
        v.currentTime = r.in;
      } catch (e) {}
    }
    const p = v.play();
    if (p && p.catch) p.catch(() => {});
  }, []);
  const toggle = useCallback(() => {
    const v = vref.current;
    if (!v) return;
    if (v.paused) play();
    else v.pause();
  }, [play]);
  const step = useCallback(
    (n) => {
      const v = vref.current;
      const cur = v ? v.currentTime : 0;
      seek((Math.max(0, frameOf(cur, rate0) + n) + 0.5) / rate0);
    },
    [rate0, seek],
  );
  useEffect(() => {
    if (apiRef)
      apiRef.current = {
        seek,
        toggle,
        play,
        pause: () => vref.current && !vref.current.paused && vref.current.pause(),
        time: () => (vref.current ? vref.current.currentTime : 0),
        video: () => vref.current,
      };
  });

  // a smooth playhead and the range loop while playing
  useEffect(() => {
    if (!playing) return;
    let raf;
    const tick = () => {
      const v = vref.current;
      if (v) {
        let ct = v.currentTime;
        const r = live.current.range;
        if (r && live.current.loop && r.out > r.in && ct >= r.out) {
          try {
            v.currentTime = r.in;
          } catch (e) {}
          ct = r.in;
        }
        setT(ct);
        live.current.onTime && live.current.onTime(ct);
      }
      raf = requestAnimationFrame(tick);
    };
    raf = requestAnimationFrame(tick);
    return () => cancelAnimationFrame(raf);
  }, [playing]);
  useEffect(() => {
    if (vref.current) vref.current.playbackRate = speed;
  }, [speed]);
  useEffect(() => {
    setErr(false);
    setStarted(false);
  }, [video]);

  const snap = (time) => Math.round(time * rate0) / rate0;
  // the video's own clock, so a mark is right even if the last frame's redraw has not landed yet
  const nowT = () => (vref.current && isFinite(vref.current.currentTime) ? vref.current.currentTime : t);
  const markIn = () => {
    if (!onRange) return;
    const a = snap(frameOf(nowT(), rate0) / rate0);
    const out = range && range.out > a ? range.out : Math.min(dur || a + 2, a + 2);
    onRange({ in: a, out: snap(out) });
  };
  const markOut = () => {
    if (!onRange) return;
    const b = snap((frameOf(nowT(), rate0) + 1) / rate0);
    const a = range && range.in < b ? range.in : Math.max(0, b - 2);
    onRange({ in: snap(a), out: b });
  };

  // timeline: scrub, or drag an in/out handle
  const drag = useRef(null);
  const timeAt = (clientX) => {
    const r = tl.current.getBoundingClientRect();
    return clamp((clientX - r.left) / Math.max(1, r.width), 0, 1) * (dur || 0);
  };
  const onMove = (e) => {
    if (!drag.current) return;
    const x = timeAt(e.clientX);
    if (drag.current === "head") seek(x);
    else if (range && onRange) {
      const min = 1 / rate0;
      if (drag.current === "in") {
        const a = snap(clamp(x, 0, range.out - min));
        onRange({ in: a, out: range.out });
        seek(a);
      } else {
        const b = snap(clamp(x, range.in + min, dur));
        onRange({ in: range.in, out: b });
        seek(Math.max(range.in, b - min));
      }
    }
  };
  const onDown = (e) => {
    if (!dur) return;
    const which = e.target.getAttribute && e.target.getAttribute("data-h");
    drag.current = which || "head";
    if (e.currentTarget.setPointerCapture) {
      try {
        e.currentTarget.setPointerCapture(e.pointerId);
      } catch (x) {}
    }
    onMove(e);
  };
  const onUp = () => {
    drag.current = null;
  };
  const onKey = (e) => {
    const tag = e.target.tagName;
    if (tag === "INPUT" || tag === "SELECT" || tag === "TEXTAREA") return;
    const k = e.key;
    if (k === " " || k === "k") {
      e.preventDefault();
      toggle();
    } else if (k === "ArrowLeft") {
      e.preventDefault();
      step(e.shiftKey ? -10 : -1);
    } else if (k === "ArrowRight") {
      e.preventDefault();
      step(e.shiftKey ? 10 : 1);
    } else if ((k === "i" || k === "I") && onRange) {
      e.preventDefault();
      markIn();
    } else if ((k === "o" || k === "O") && onRange) {
      e.preventDefault();
      markOut();
    } else if (k === "l" || k === "L") {
      e.preventDefault();
      setLoop(!loop);
    }
  };
  const pct = (x) => (dur ? clamp(x / dur, 0, 1) * 100 : 0) + "%";
  const frames = range ? Math.max(1, Math.round((range.out - range.in) * rate0)) : 0;
  const typed = (which) => (val) => {
    const x = parseFloat(val);
    if (!isFinite(x) || !range || !onRange) return;
    // the picture goes to the frame that was typed
    if (which === "in") {
      const a = snap(clamp(x, 0, range.out - 1 / rate0));
      onRange({ in: a, out: range.out });
      seek(a + 0.5 / rate0);
    } else {
      const b = snap(clamp(x, range.in + 1 / rate0, dur || x));
      onRange({ in: range.in, out: b });
      seek(b - 0.5 / rate0);
    }
  };

  if (!video) {
    return html`<div className="player"><div className="stage" style=${{ aspectRatio: "16 / 9" }}><div className="err">No video yet.</div></div></div>`;
  }
  const whole = !range || (range.in < 0.02 && range.out > dur - 0.05);
  return html`<div className=${cx("player", compact && "compact")} tabIndex="0" onKeyDown=${onKey} aria-label="Video player. Space plays, arrow keys step a frame, I and O mark the range.">
    <div className=${cx("stage", onGrab && "grab")} ref=${stage} onPointerDown=${onGrab} onDragStart=${onGrab && ((e) => e.preventDefault())}>
      <div className="vwrap" style=${box ? { width: box.w, height: box.h } : { width: "100%", aspectRatio: nat.w + " / " + nat.h }}>
        <video
          ref=${vref}
          src=${blobUrl(video)}
          poster=${poster ? blobUrl(poster) : undefined}
          playsInline
          preload="metadata"
          muted=${muted}
          onClick=${toggle}
          onLoadedMetadata=${(e) => {
            const el = e.target;
            if (isFinite(el.duration) && el.duration > 0) setDur(el.duration);
            if (el.videoWidth && el.videoHeight && (el.videoWidth !== nat.w || el.videoHeight !== nat.h)) setNat({ w: el.videoWidth, h: el.videoHeight });
            if (t > 0) {
              try {
                el.currentTime = t;
              } catch (x) {}
            }
          }}
          onPlay=${() => {
            setPlaying(true);
            setStarted(true);
            onPlaying && onPlaying();
          }}
          onPause=${() => setPlaying(false)}
          onSeeked=${(e) => {
            const ct = e.target.currentTime;
            if (Math.abs(ct - t) > 0.004) {
              setT(ct);
              live.current.onTime && live.current.onTime(ct);
            }
          }}
          onError=${() => setErr(true)}
        ></video>
        ${overlay}
        ${!started && !err && !overlay && html`<button className="big-play" onClick=${toggle} aria-label="Play"><span><${Icon} name="play" size="24" /></span></button>`}
        ${err && html`<div className="err">This video can\u2019t be played here. It may still be uploading, or its file was removed.</div>`}
      </div>
    </div>
    <div className="transport">
      <button className="tbtn" onClick=${toggle} aria-label=${playing ? "Pause" : "Play"}><${Icon} name=${playing ? "pause" : "play"} /></button>
      <button className="tbtn" onClick=${() => step(-1)} aria-label="Back one frame"><${Icon} name="prev" /></button>
      <button className="tbtn" onClick=${() => step(1)} aria-label="Forward one frame"><${Icon} name="next" /></button>
      <span className="tc">${fmtT(t)} <small>/ ${fmtT(dur)}${compact ? "" : " \u00b7 f" + frameOf(t, rate0) + " @ " + rate0}</small></span>
      <span className="sp"></span>
      <select value=${String(speed)} onChange=${(e) => setSpeed(parseFloat(e.target.value))} aria-label="Playback speed">
        <option value="0.25">0.25\u00d7</option>
        <option value="0.5">0.5\u00d7</option>
        <option value="1">1\u00d7</option>
      </select>
      <button className="tbtn" onClick=${() => setMuted(!muted)} aria-label=${muted ? "Unmute" : "Mute"}><${Icon} name=${muted ? "mute" : "vol"} /></button>
      ${(range || onRange) && !compact && html`<button className=${cx("tbtn", loop && "on")} onClick=${() => setLoop(!loop)} aria-pressed=${loop} aria-label="Loop the marked range"><${Icon} name="loop" /></button>`}
    </div>
    <div
      className="timeline"
      ref=${tl}
      style=${strip ? { backgroundImage: "url(" + blobUrl(strip) + ")" } : undefined}
      onPointerDown=${onDown}
      onPointerMove=${onMove}
      onPointerUp=${onUp}
      onPointerCancel=${onUp}
    >
      ${range &&
      html`<span className="shade" style=${{ left: 0, width: pct(range.in) }}></span>
        <span className="shade" style=${{ left: pct(range.out), right: 0 }}></span>
        <span className="sel" style=${{ left: pct(range.in), width: "calc(" + pct(range.out) + " - " + pct(range.in) + ")" }}></span>`}
      ${(markers || []).map((m) =>
        isNum(m.t1) && m.t1 > m.t ? html`<span key=${"r" + m.id} className=${cx("mkr", m.done && "done")} style=${{ left: pct(m.t), width: "calc(" + pct(m.t1) + " - " + pct(m.t) + ")" }}></span>` : null,
      )}
      <span className="head" style=${{ left: pct(t) }}></span>
      ${range &&
      onRange &&
      html`<span className="handle" data-h="in" style=${{ left: pct(range.in) }} role="slider" aria-label="In point" aria-valuenow=${range.in}></span>
        <span className="handle" data-h="out" style=${{ left: pct(range.out) }} role="slider" aria-label="Out point" aria-valuenow=${range.out}></span>`}
      ${(markers || []).map(
        (m) =>
          html`<button
            key=${m.id}
            className=${cx("mk", m.done && "done", activeMarker === m.id && "active")}
            style=${{ left: pct(m.t) }}
            aria-label=${"Note at " + fmtT(m.t)}
            onPointerDown=${(e) => e.stopPropagation()}
            onClick=${(e) => {
              e.stopPropagation();
              seek(m.t);
              onMarker && onMarker(m.id);
            }}
          ></button>`,
      )}
    </div>
    ${range &&
    onRange &&
    html`<div className="inout">
      <button className="tbtn mark" onClick=${markIn} title="The part starts at this frame (I)">Start here${!compact && html` <span className="kbd">I</span>`}</button>
      <${Field} id="p-in" className="tcin" value=${range.in.toFixed(2)} onCommit=${typed("in")} inputMode="decimal" ariaLabel="In point, seconds" />
      <button className="tbtn mark" onClick=${markOut} title="The part ends at this frame (O)">End here${!compact && html` <span className="kbd">O</span>`}</button>
      <${Field} id="p-out" className="tcin" value=${range.out.toFixed(2)} onCommit=${typed("out")} inputMode="decimal" ariaLabel="Out point, seconds" />
      <span className="len">${(range.out - range.in).toFixed(2)} s${compact ? "" : " \u00b7 " + plural(frames, "frame")}</span>
      ${!compact && html`<span className="sp"></span>`}
      ${!whole && !compact && html`<button className="tbtn plain" onClick=${() => onRange(null)}>Whole video</button>`}
    </div>`}
    ${hint && html`<div className="phint">${hint}</div>`}
  </div>`;
}
