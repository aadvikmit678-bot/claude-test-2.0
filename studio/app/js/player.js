// The video player with a filmstrip timeline. With range:true it has in and out handles for
// trimming; with markers it shows review notes. Also small hover-to-play thumbnails.
import { h, ICON, clamp, fmtTime, parseTime } from './core.js';

const FRAME = 1 / 30;

export function createPlayer({ src, range = false, inPoint = 0, outPoint = null, onRange, onTime, onMarker }) {
  let dur = 0, a = inPoint || 0, b = outPoint, loop = range, rafId = 0, drag = null, markers = [], dead = false;

  const video = h('video', { src, playsinline: true, preload: 'auto', 'aria-label': 'Video preview' });
  const stage = h('div', { class: 'trim-stage' }, video);
  const playBtn = h('button', { class: 'btn sm', type: 'button', 'aria-label': 'Play or pause', html: ICON.play });
  const timeEl = h('span', { class: 'time', text: '0:00.0 / 0:00.0' });
  const speeds = [0.25, 0.5, 1];
  const speedSeg = h('div', { class: 'seg', role: 'group', 'aria-label': 'Playback speed' }, speeds.map((s) =>
    h('button', { type: 'button', 'aria-pressed': String(s === 1), onclick: (e) => {
      video.playbackRate = s;
      for (const x of speedSeg.children) x.setAttribute('aria-pressed', String(x === e.currentTarget));
    } }, s === 1 ? '1×' : `${s}×`)));
  const loopBtn = range ? h('button', { class: 'chip on', type: 'button', 'aria-pressed': 'true', title: 'Repeat the selected part', onclick: () => {
    loop = !loop; loopBtn.classList.toggle('on', loop); loopBtn.setAttribute('aria-pressed', String(loop));
  } }, 'Repeat selection') : null;
  const stepB = h('button', { class: 'icon-btn', type: 'button', 'aria-label': 'Back one frame', title: 'Back one frame (←)', html: ICON.stepb, onclick: () => seek(video.currentTime - FRAME) });
  const stepF = h('button', { class: 'icon-btn', type: 'button', 'aria-label': 'Forward one frame', title: 'Forward one frame (→)', html: ICON.stepf, onclick: () => seek(video.currentTime + FRAME) });
  const setIn = range ? h('button', { class: 'btn sm', type: 'button', title: 'Start the selection here (I)', onclick: () => setRange(video.currentTime, b, true) }, 'Set start') : null;
  const setOut = range ? h('button', { class: 'btn sm', type: 'button', title: 'End the selection here (O)', onclick: () => setRange(a, video.currentTime, true) }, 'Set end') : null;
  const transport = h('div', { class: 'transport' }, playBtn, stepB, stepF, timeEl, h('span', { class: 'grow' }), setIn, setOut, loopBtn, speedSeg);

  const canvas = h('canvas');
  const shadeL = h('div', { class: 'shade', style: { left: '0' } });
  const shadeR = h('div', { class: 'shade', style: { right: '0' } });
  const selBox = h('div', { class: 'sel-box' });
  const hIn = h('div', { class: 'handle', role: 'slider', tabindex: '0', 'aria-label': 'Selection start' });
  const hOut = h('div', { class: 'handle', role: 'slider', tabindex: '0', 'aria-label': 'Selection end' });
  const head = h('div', { class: 'playhead' });
  const markerLayer = h('div');
  const timeline = h('div', { class: 'timeline' }, canvas, range ? [shadeL, shadeR, selBox] : null, markerLayer, head, range ? [hIn, hOut] : null);

  const inField = h('input', { type: 'text', class: 'mono', style: { width: '84px' }, 'aria-label': 'Start time', id: 'trim-in' });
  const outField = h('input', { type: 'text', class: 'mono', style: { width: '84px' }, 'aria-label': 'End time', id: 'trim-out' });
  const lenEl = h('b', { text: '0.0 s' });
  const readout = range ? h('div', { class: 'trim-readout' },
    h('span', {}, 'Start '), inField, h('span', {}, 'End '), outField, h('span', {}, 'Length ', lenEl),
    h('span', { class: 'muted' }, h('span', { class: 'kbd', text: 'Space' }), ' play  ', h('span', { class: 'kbd', text: 'I' }), ' ', h('span', { class: 'kbd', text: 'O' }), ' set start and end  ', h('span', { class: 'kbd', text: '←' }), ' ', h('span', { class: 'kbd', text: '→' }), ' one frame')) : null;

  const el = h('div', { class: 'trim', tabindex: '0', 'aria-label': 'Video player. Space plays, arrow keys step a frame.' }, stage, transport, timeline, readout);

  const pct = (t) => `${dur ? clamp(t / dur, 0, 1) * 100 : 0}%`;
  function paint() {
    const t = video.currentTime || 0;
    head.style.left = pct(t);
    timeEl.textContent = `${fmtTime(t, 2)} / ${fmtTime(dur, 1)}`;
    if (range) {
      const out = b == null ? dur : b;
      shadeL.style.width = pct(a);
      shadeR.style.width = `${dur ? clamp(1 - out / dur, 0, 1) * 100 : 0}%`;
      selBox.style.left = pct(a); selBox.style.width = `${dur ? clamp((out - a) / dur, 0, 1) * 100 : 0}%`;
      hIn.style.left = pct(a); hOut.style.left = pct(out);
      if (document.activeElement !== inField) inField.value = fmtTime(a, 2);
      if (document.activeElement !== outField) outField.value = fmtTime(out, 2);
      lenEl.textContent = `${Math.max(0, out - a).toFixed(2)} s`;
    }
  }
  function paintMarkers() {
    markerLayer.replaceChildren(...markers.map((m) => {
      const kids = [];
      if (m.tEnd != null && m.tEnd > m.t) kids.push(h('div', { class: `marker range-bar ${m.done ? 'done' : ''}`, style: { left: pct(m.t), width: `${dur ? ((m.tEnd - m.t) / dur) * 100 : 0}%` } }));
      kids.push(h('div', { class: `marker ${m.done ? 'done' : ''}`, style: { left: pct(m.t) }, title: m.label || '', onpointerdown: (e) => { e.stopPropagation(); seek(m.t); if (onMarker) onMarker(m); } }));
      return kids;
    }).flat());
  }
  function seek(t) { if (dur) { try { video.currentTime = clamp(t, 0, dur); } catch (_) {} } paint(); if (onTime) onTime(video.currentTime); }
  function setRange(na, nb, notify) {
    if (!dur) { a = na || 0; b = nb; return; }
    let out = nb == null ? dur : nb;
    na = clamp(na || 0, 0, dur); out = clamp(out, 0, dur);
    if (out - na < 0.1) { if (drag === 'in' || (na !== a && out === (b == null ? dur : b))) na = Math.max(0, out - 0.1); else out = Math.min(dur, na + 0.1); }
    a = na; b = out; paint();
    if (notify && onRange) onRange(a, b);
  }
  function tick() {
    if (dead) return;
    if (!video.paused) {
      if (range && loop && b != null && video.currentTime >= b - 0.01) video.currentTime = a;
      paint(); if (onTime) onTime(video.currentTime);
      rafId = requestAnimationFrame(tick);
    }
  }
  function toggle() {
    if (video.paused) {
      const out = b == null ? dur : b;
      if (range && loop && (video.currentTime < a - 0.02 || video.currentTime >= out - 0.02)) video.currentTime = a;
      const p = video.play(); if (p && p.catch) p.catch(() => {});
    } else video.pause();
  }
  video.addEventListener('play', () => { playBtn.innerHTML = ICON.pause; cancelAnimationFrame(rafId); rafId = requestAnimationFrame(tick); });
  video.addEventListener('pause', () => { playBtn.innerHTML = ICON.play; paint(); });
  video.addEventListener('seeked', () => { paint(); if (onTime) onTime(video.currentTime); });
  video.addEventListener('click', toggle);
  playBtn.addEventListener('click', toggle);
  video.addEventListener('loadedmetadata', () => {
    dur = Number.isFinite(video.duration) ? video.duration : 0;
    if (video.videoHeight > video.videoWidth) stage.style.maxHeight = '56vh';
    setRange(a, b == null ? dur : Math.min(b, dur), false);
    if (range && a > 0) { try { video.currentTime = a; } catch (_) {} }
    paint(); paintMarkers(); filmstrip();
  });
  video.addEventListener('error', () => { stage.append(h('div', { class: 'none', style: { position: 'absolute', inset: '0', display: 'grid', placeItems: 'center', color: '#bbb' }, text: 'This video could not be loaded.' })); });

  const timeAt = (e) => { const r = timeline.getBoundingClientRect(); return clamp((e.clientX - r.left) / r.width, 0, 1) * dur; };
  timeline.addEventListener('pointerdown', (e) => {
    if (!dur) return;
    drag = e.target === hIn ? 'in' : e.target === hOut ? 'out' : 'seek';
    timeline.setPointerCapture(e.pointerId);
    move(e);
  });
  function move(e) {
    if (!drag) return;
    const t = timeAt(e);
    if (drag === 'in') { setRange(Math.min(t, (b == null ? dur : b) - 0.1), b, false); seek(a); }
    else if (drag === 'out') { setRange(a, Math.max(t, a + 0.1), false); seek(b); }
    else seek(t);
  }
  timeline.addEventListener('pointermove', move);
  const up = () => { if (!drag) return; const was = drag; drag = null; if (was !== 'seek' && onRange) onRange(a, b); };
  timeline.addEventListener('pointerup', up);
  timeline.addEventListener('pointercancel', up);
  const nudge = (which) => (e) => {
    const step = e.shiftKey ? 1 : FRAME;
    if (e.key === 'ArrowLeft' || e.key === 'ArrowRight') {
      e.preventDefault(); e.stopPropagation();
      const d = e.key === 'ArrowLeft' ? -step : step;
      if (which === 'in') { setRange(a + d, b, true); seek(a); } else { setRange(a, (b == null ? dur : b) + d, true); seek(b); }
    }
  };
  hIn.addEventListener('keydown', nudge('in'));
  hOut.addEventListener('keydown', nudge('out'));
  const commitField = (which) => () => {
    const v = parseTime(which === 'in' ? inField.value : outField.value);
    if (v == null) { paint(); return; }
    if (which === 'in') { setRange(v, b, true); seek(a); } else { setRange(a, v, true); seek(b); }
  };
  inField.addEventListener('change', commitField('in'));
  outField.addEventListener('change', commitField('out'));

  el.addEventListener('keydown', (e) => {
    const tag = e.target.tagName;
    if (tag === 'INPUT' || tag === 'TEXTAREA' || tag === 'SELECT') return;
    if (e.key === ' ') { e.preventDefault(); toggle(); }
    else if (e.key === 'ArrowLeft') { e.preventDefault(); seek(video.currentTime - (e.shiftKey ? 1 : FRAME)); }
    else if (e.key === 'ArrowRight') { e.preventDefault(); seek(video.currentTime + (e.shiftKey ? 1 : FRAME)); }
    else if (range && (e.key === 'i' || e.key === 'I')) { e.preventDefault(); setRange(video.currentTime, b, true); }
    else if (range && (e.key === 'o' || e.key === 'O')) { e.preventDefault(); setRange(a, video.currentTime, true); }
  });

  // Filmstrip: a second, silent copy of the video is stepped through and drawn along the timeline.
  async function filmstrip() {
    try {
      const rect = timeline.getBoundingClientRect();
      const W = Math.max(300, Math.round(rect.width)), H = Math.round(rect.height) || 62;
      const dpr = Math.min(2, window.devicePixelRatio || 1);
      canvas.width = W * dpr; canvas.height = H * dpr;
      const ctx = canvas.getContext('2d');
      const ar = (video.videoWidth || 16) / (video.videoHeight || 9);
      const tw = Math.max(24, H * ar), n = Math.min(40, Math.ceil(W / tw));
      const v2 = document.createElement('video');
      v2.muted = true; v2.preload = 'auto'; v2.playsInline = true; v2.src = src;
      await new Promise((res, rej) => { v2.onloadeddata = res; v2.onerror = rej; setTimeout(rej, 12000); });
      for (let i = 0; i < n && !dead; i++) {
        const t = ((i + 0.5) / n) * dur;
        await new Promise((res) => { const to = setTimeout(res, 2500); v2.onseeked = () => { clearTimeout(to); res(); }; v2.currentTime = t; });
        ctx.drawImage(v2, (i * W / n) * dpr, 0, (W / n) * dpr + 1, H * dpr);
      }
      v2.removeAttribute('src'); v2.load();
    } catch (_) { /* the plain dark track is fine */ }
  }

  return {
    el, video,
    getRange: () => [a, b == null ? dur : b],
    setRange: (na, nb) => { setRange(na, nb, false); seek(na || 0); },
    setMarkers: (list) => { markers = list || []; paintMarkers(); },
    seek, time: () => video.currentTime || 0, duration: () => dur,
    destroy: () => { dead = true; cancelAnimationFrame(rafId); try { video.pause(); video.removeAttribute('src'); video.load(); } catch (_) {} },
  };
}

// A small thumbnail that plays its range when the pointer is over it or it has focus.
export function rangeThumb({ url, inPoint = 0, outPoint = null, poster = null, size = 'md', badge = null }) {
  const box = h('div', { class: `thumb ${size}` });
  if (!url) { if (poster) box.append(h('img', { src: poster, alt: '', loading: 'lazy' })); else box.append(h('div', { class: 'none', text: badge ? `Link only\n${badge}` : 'No preview yet', style: { whiteSpace: 'pre-line' } })); return box; }
  const start = Math.max(0, inPoint || 0);
  // With a poster, nothing is fetched until the pointer arrives; without one, the frame at the start is shown.
  const v = poster
    ? h('video', { muted: true, playsinline: true, preload: 'none', src: url, poster, tabindex: '-1' })
    : h('video', { muted: true, playsinline: true, preload: 'metadata', src: `${url}#t=${(start + 0.05).toFixed(2)}`, tabindex: '-1' });
  v.addEventListener('loadedmetadata', () => { if (v.videoHeight > v.videoWidth) box.classList.add('tall'); });
  const stopAt = () => { if (outPoint != null && v.currentTime >= outPoint) v.currentTime = start; };
  v.addEventListener('timeupdate', stopAt);
  v.addEventListener('ended', () => { v.currentTime = start; const p = v.play(); if (p && p.catch) p.catch(() => {}); });
  const go = () => { try { if (v.currentTime < start || (outPoint != null && v.currentTime >= outPoint)) v.currentTime = start; } catch (_) {} const p = v.play(); if (p && p.catch) p.catch(() => {}); };
  const halt = () => { v.pause(); };
  box.addEventListener('pointerenter', go);
  box.addEventListener('pointerleave', halt);
  box.append(v);
  if (badge) box.append(h('span', { class: 'tc-badge', text: badge }));
  return box;
}
export const rangeBadge = (a, b) => `${fmtTime(a)}–${fmtTime(b)}`;
