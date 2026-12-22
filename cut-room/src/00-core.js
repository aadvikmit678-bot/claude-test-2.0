"use strict";
/* Cut room: core. Utilities, the store over the artifact's shared database, uploads, and the hand-off to Claude.
   Data model (documents Claude also reads and writes with the ArtifactData tool; see the cut-room skill):
     projects/{pid}                 name, format, fps, status, drive, repo, look{preset, slots{type[],motion[],texture[],sound[]}, note}
                                    vo{video, dur, rate, peaks[], vol, muted, name} (the voiceover, stored in an MP4)
     projects/{pid}/lines/{lid}     n (order), text, t0, t1, wt[] (start, end of each word in turn), pins[], note, images[], status,
                                    built{version, note}. Edited as text: see 35-script.js
     projects/{pid}/sections/{sid}  t0, t1 (any moment to any other), pins[], note, images[], status, built{version, note}, createdAt, by
     projects/{pid}/clips/{id}      a clip on the timeline (see 55-timeline.js)
     projects/{pid}/cuts/{cid}      label, video, poster, strip, dur, fps, w, h, note, addedAt, by
     projects/{pid}/notes/{nid}     cut ("timeline" for the timeline's own, which also carry clip, clipT, ver), t, t1, text, pins[],
                                    images[], status, reply, createdAt, by
     refs/{rid}                     title, url, source, status(link|ready|failed), video, poster, strip, dur, fps, w, h, analysis
                                    (one document, one card per reel; the part someone wants lives on the pin that uses it)
     presets/{id}                   title, kind(moment|look), category, status(ready|in-progress|archived), what, how, next, say, source,
                                    refs[], beats[], numbers[], lessons[], inputs[], files[], preview, poster, sheet, versions[], chat
     rules/{id}                     kind(always|never), text, why, off, order
     meta/board                     url, repo, branch
   A pin: {id, kind: "ref"|"preset", refId, in, out, name, presetId, take[], match("exact"|"feel"), note}.
   "exact" asks for the reference frame by frame, every value matched; "feel" for its vibe with the note's direction on top. */
const { useState, useEffect, useRef, useMemo, useCallback, useLayoutEffect } = React;
const html = htm.bind(React.createElement);

// ---------------------------------------------------------------- small utilities
const cx = (...a) => a.filter(Boolean).join(" ");
const uid = () => Math.random().toString(36).slice(2, 10);
const clamp = (v, a, b) => Math.min(b, Math.max(a, v));
const isNum = (v) => typeof v === "number" && isFinite(v);
const fmtT = (t) => {
  if (!isNum(t)) return "\u2013";
  const m = Math.floor(t / 60);
  const s = t - m * 60;
  return m + ":" + (s < 10 ? "0" : "") + s.toFixed(2);
};
const fmtRange = (a, b) => fmtT(a) + "\u2013" + fmtT(b);
const fmtDur = (d) => (!isNum(d) || d <= 0 ? "" : d < 60 ? d.toFixed(1) + " s" : Math.floor(d / 60) + ":" + String(Math.round(d % 60)).padStart(2, "0"));
const frameOf = (t, fps) => Math.floor(t * (fps || 30) + 1e-4);
const httpsOnly = (u) => (typeof u === "string" && /^https:\/\//.test(u) ? u : "");
const plural = (n, one, many) => n + " " + (n === 1 ? one : many || one + "s");
const byN = (a, b) => (a.n || 0) - (b.n || 0);
const TAKES = [
  ["all", "Everything"],
  ["type", "Type"],
  ["motion", "Motion"],
  ["transition", "Transition"],
  ["layout", "Layout"],
  ["texture", "Texture"],
  ["sound", "Sound"],
];
const CATEGORIES = [
  ["opener", "Openers"],
  ["typography", "Typography"],
  ["transition", "Transitions"],
  ["motion-graphic", "Motion graphics"],
  ["caption-style", "Captions"],
  ["texture", "Texture"],
];
const LOOK_SLOTS = [
  ["type", "Typography", "Fonts, sizes, how words arrive and leave"],
  ["motion", "Motion and pace", "Cut rate, camera, how things move and settle"],
  ["texture", "Texture and colour", "Grade, grain, overlays, paper, halftone"],
  ["sound", "Sound", "Music feel, effects, how loud and how many"],
];
const LINE_STATUS = { planned: "Planned", built: "Built", changes: "Needs changes", approved: "Approved" };

function parseLink(raw) {
  const u = String(raw || "").trim();
  let m;
  if ((m = u.match(/instagram\.com\/(?:[^/?#]+\/)?(?:reel|reels|p|tv)\/([A-Za-z0-9_-]+)/))) {
    return { source: "instagram", code: m[1], url: "https://www.instagram.com/reel/" + m[1] + "/" };
  }
  if ((m = u.match(/(?:youtube\.com\/(?:watch\?[^#]*v=|shorts\/)|youtu\.be\/)([A-Za-z0-9_-]{6,})/))) {
    return { source: "youtube", code: m[1], url: u };
  }
  if (/^https:\/\/(drive|docs)\.google\.com\//.test(u)) return { source: "drive", url: u };
  if (/^https:\/\//.test(u)) return { source: "link", url: u };
  return null;
}
const SOURCE_NAME = { instagram: "Instagram", youtube: "YouTube", drive: "Drive", link: "Link", upload: "Upload", edit: "Our edit" };
/* A reference's id comes from its link where it can, so the same reel pasted twice is one reference. */
const refIdFor = (l) => (l.source === "instagram" ? "ig-" : l.source === "youtube" ? "yt-" : "") + (l.code && (l.source === "instagram" || l.source === "youtube") ? l.code.replace(/[^A-Za-z0-9]/g, "-") : "");
/* Every link in a pasted block: one or many, separated by spaces, commas or new lines. Each comes back with its id. */
function parseLinks(raw) {
  const out = [];
  const seen = {};
  String(raw || "")
    .split(/[\s,]+/)
    .forEach((piece) => {
      const l = parseLink(piece);
      if (!l || seen[l.url]) return;
      seen[l.url] = 1;
      l.id = refIdFor(l) || uid();
      if (out.some((x) => x.id === l.id)) return;
      out.push(l);
    });
  return out;
}
const slugify = (s) =>
  String(s || "")
    .toLowerCase()
    .replace(/[^a-z0-9]+/g, "-")
    .replace(/^-+|-+$/g, "")
    .slice(0, 48);

// ---------------------------------------------------------------- the store
const S = {
  phase: "connecting", // connecting | ready | absent | lost
  slow: false,
  db: null,
  assets: null,
  room: null,
  user: null,
  dict: null,
  me: null,
  canSend: "off",
  cols: {},
  unsub: {},
  urls: {},
  profiles: {},
  toasts: [],
  shelf: "", // the panel open beside the timeline: presets | refs | notes
  fly: {}, // changes shown before the database has them: { path: { id: { doc (added), data (changed), gone } } }
  v: 0,
};
const listeners = new Set();
const bump = () => {
  S.v++;
  listeners.forEach((f) => f());
};
const subscribe = (cb) => {
  listeners.add(cb);
  return () => listeners.delete(cb);
};
const useStore = () => React.useSyncExternalStore(subscribe, () => S.v);

let slowTimer = null;
function watch(path) {
  if (!S.db || S.unsub[path]) return;
  if (!S.cols[path]) S.cols[path] = { docs: [], ready: false };
  S.unsub[path] = S.db.collection(path).onSnapshot(
    (snap) => {
      const prev = S.cols[path] || {};
      const confirmed = !snap.metadata.fromCache;
      S.cols[path] = {
        docs: snap.docs.map((d) => Object.assign({ id: d.id }, d.data())),
        ready: prev.ready || confirmed || snap.docs.length > 0,
      };
      landed(path);
      if (confirmed) {
        S.slow = false;
        clearTimeout(slowTimer);
      }
      bump();
    },
    (err) => {
      S.cols[path] = Object.assign({}, S.cols[path], { ready: true, error: err && err.code });
      if (err && (err.code === "revoked" || err.code === "not_granted")) S.phase = "lost";
      bump();
    },
  );
}
function unwatch(path) {
  if (S.unsub[path]) {
    try {
      S.unsub[path]();
    } catch (e) {}
    delete S.unsub[path];
    delete S.cols[path];
    shown.delete(path);
  }
}
const col = (path) => (S.cols[path] && S.cols[path].docs) || [];
const ready = (path) => !!(S.cols[path] && S.cols[path].ready);
const byId = (path, id) => col(path).find((d) => d.id === id) || null;

/* What is on screen: the saved list with the changes that are still on their way in it. The same list comes back until
   something in it changes, so it can be compared by identity. */
const shown = new Map();
function colNow(path) {
  const docs = col(path);
  const fly = S.fly[path];
  if (!fly) return docs;
  const was = shown.get(path);
  if (was && was.docs === docs && was.fly === fly) return was.out;
  const out = [];
  docs.forEach((d) => {
    const f = fly[d.id];
    if (!f) out.push(d);
    else if (!f.gone) out.push(f.data ? Object.assign({}, d, f.data) : d);
  });
  Object.keys(fly).forEach((id) => {
    const f = fly[id];
    if (f.doc && !f.gone && !docs.some((d) => d.id === id)) out.push(Object.assign({ id }, f.doc, f.data));
  });
  shown.set(path, { docs, fly, out });
  return out;
}
function setFly(path, id, f) {
  const at = Object.assign({}, S.fly[path]);
  if (f) at[id] = f;
  else delete at[id];
  S.fly = Object.assign({}, S.fly, { [path]: Object.keys(at).length ? at : undefined });
}
/* The same value, whatever order its fields came back in. */
function same(a, b) {
  if (a === b || (a == null && b == null)) return true;
  if (isNum(a) && isNum(b)) return Math.abs(a - b) < 1e-6;
  if (!a || !b || typeof a !== "object" || typeof b !== "object" || Array.isArray(a) !== Array.isArray(b)) return false;
  if (Array.isArray(a) && a.length !== b.length) return false;
  return Object.keys(a)
    .concat(Object.keys(b))
    .every((k) => same(a[k], b[k]));
}
/* Once a snapshot shows a change, the copy kept for the screen is dropped. */
function landed(path) {
  const fly = S.fly[path];
  if (!fly) return;
  Object.keys(fly).forEach((id) => {
    const f = fly[id];
    const d = byId(path, id);
    if (f.gone ? !d : d && (!f.data || Object.keys(f.data).every((k) => same(f.data[k], d[k])))) setFly(path, id, null);
  });
}
/* A change to a document while it is being made (a drag): on screen only. */
function preview(path, id, data) {
  const f = (S.fly[path] || {})[id];
  setFly(path, id, Object.assign({}, f, { data: Object.assign({}, f && f.data, data) }));
  bump();
}
/* Carry out a list of changes, { k: "add" | "set" | "del", base, id, doc | data }: on screen at once, then saved. */
function runOps(ops) {
  ops.forEach((o) => {
    const drop = () => {
      setFly(o.base, o.id, null);
      bump();
    };
    if (o.k === "add") {
      setFly(o.base, o.id, { doc: o.doc });
      api.create(o.base, o.doc, o.id).catch(drop);
    } else if (o.k === "del") {
      setFly(o.base, o.id, { gone: true });
      api.remove(o.base + "/" + o.id).catch(drop);
    } else {
      const f = (S.fly[o.base] || {})[o.id];
      setFly(o.base, o.id, Object.assign({}, f, { data: Object.assign({}, f && f.data, o.data) }));
      api.patch(o.base + "/" + o.id, o.data).catch(drop);
    }
  });
  bump();
}

function boot() {
  const c = window.claude;
  if (!c || typeof c.use !== "function") {
    S.phase = "absent";
    bump();
    return;
  }
  c.use("db").then((db) => {
    if (!db) {
      S.phase = "absent";
      bump();
      return;
    }
    S.db = db;
    S.phase = "ready";
    ["projects", "refs", "presets", "rules", "meta"].forEach(watch);
    slowTimer = setTimeout(() => {
      S.slow = true;
      bump();
    }, 10000);
    bump();
  });
  c.use("assets").then((a) => {
    S.assets = a;
    bump();
  });
  c.use("room").then((r) => {
    S.room = r;
    refreshCanSend();
  });
  c.use("dictation").then((d) => {
    S.dict = d;
    bump();
  });
  c.use("user").then((u) => {
    S.user = u;
    if (!u) return;
    u.me().then(
      (me) => {
        S.me = me;
        bump();
      },
      () => {},
    );
  });
}

/* Names for the people whose ids the notes carry. Only ids are stored; names are looked up for each viewer. */
function needProfiles(ids) {
  const want = ids.filter((id) => id && !(id in S.profiles));
  if (!want.length || !S.user || typeof S.user.profiles !== "function") return;
  want.forEach((id) => (S.profiles[id] = null));
  S.user.profiles(want).then(
    (ps) => {
      want.forEach((id) => (S.profiles[id] = (ps && ps[id]) || null));
      bump();
    },
    () => {},
  );
}

// ---------------------------------------------------------------- writes (one at a time per document)
const queues = new Map();
function enqueue(path, fn) {
  const prev = queues.get(path) || Promise.resolve();
  const next = prev.catch(() => {}).then(fn);
  queues.set(path, next);
  next.catch((e) => {
    const code = e && e.code;
    toast(
      code === "quota_exceeded"
        ? "The board is full. Remove old projects or references, then try again."
        : code === "invalid_argument"
          ? "That change wasn\u2019t saved. You may have view-only access to this board."
          : "That change wasn\u2019t saved. Check your connection and try again.",
      "bad",
    );
  });
  return next;
}
const api = {
  create(colPath, data, id) {
    const ref = id ? S.db.collection(colPath).doc(id) : S.db.collection(colPath).doc();
    return enqueue(ref.path, () => ref.set(data)).then(() => ref.id);
  },
  patch(docPath, data) {
    return enqueue(docPath, () => S.db.doc(docPath).update(data));
  },
  remove(docPath) {
    return enqueue(docPath, () => S.db.doc(docPath).delete());
  },
};
const now = () => Date.now();
const touchProject = (pid) => api.patch("projects/" + pid, { updatedAt: now() });
const actions = {
  newProject(name) {
    const id = uid();
    return api
      .create(
        "projects",
        { name: name || "Untitled edit", format: "16:9", fps: 30, status: "planning", drive: "", repo: "", look: { preset: null, slots: {}, note: "" }, createdAt: now(), updatedAt: now() },
        id,
      )
      .then(() => id);
  },
  patchProject: (pid, data) => api.patch("projects/" + pid, Object.assign({ updatedAt: now() }, data)),
  addLine(pid, text, n) {
    return api.create("projects/" + pid + "/lines", { n, text: text || "", pins: [], note: "", images: [], status: "" });
  },
  patchLine: (pid, lid, data) => api.patch("projects/" + pid + "/lines/" + lid, data),
  removeLine: (pid, lid) => api.remove("projects/" + pid + "/lines/" + lid),
  patchSection: (pid, sid, data) => api.patch("projects/" + pid + "/sections/" + sid, data),
  removeSection: (pid, sid) => api.remove("projects/" + pid + "/sections/" + sid),
  addRefLink(link) {
    const id = link.id || refIdFor(link) || uid();
    if (byId("refs", id)) return Promise.resolve(id);
    return api.create("refs", { title: "", url: link.url, source: link.source, status: "link", addedAt: now() }, id);
  },
  addRefLinks: (links) => Promise.all(links.map((l) => actions.addRefLink(l))),
  addPreset(data) {
    const base = slugify(data.title) || "preset";
    let id = base;
    for (let n = 2; byId("presets", id); n++) id = base + "-" + n;
    const doc = Object.assign({ title: "", kind: "moment", category: "motion-graphic", status: "ready", what: "", how: "", next: [], refs: [], lessons: [], inputs: [], files: [], addedAt: now(), by: "user" }, data);
    return api.create("presets", doc, id);
  },
  patchPreset: (id, data) => api.patch("presets/" + id, Object.assign({ updatedAt: now() }, data)),
  removePreset: (id) => api.remove("presets/" + id),
  patchRef: (rid, data) => api.patch("refs/" + rid, data),
  removeRef: (rid) => api.remove("refs/" + rid),
  addRule: (kind, text) => api.create("rules", { kind, text, why: "", order: now(), addedAt: now() }),
  patchRule: (id, data) => api.patch("rules/" + id, data),
  removeRule: (id) => api.remove("rules/" + id),
  addNote: (pid, data) => api.create("projects/" + pid + "/notes", Object.assign({ status: "open", reply: "", pins: [], images: [], createdAt: now(), by: (S.me && S.me.id) || null }, data)),
  patchNote: (pid, nid, data) => api.patch("projects/" + pid + "/notes/" + nid, data),
  removeNote: (pid, nid) => api.remove("projects/" + pid + "/notes/" + nid),
  addCut: (pid, data) => api.create("projects/" + pid + "/cuts", Object.assign({ addedAt: now(), by: "user" }, data)),
};

// ---------------------------------------------------------------- uploads
const blobUrl = (id) => (id ? S.urls[id] || "/_blob/" + id : "");
async function upload(file, type) {
  if (!S.assets) throw { code: "no_assets" };
  const res = await S.assets.upload(file, type ? { type } : undefined);
  S.urls[res.id] = res.url;
  return res.id;
}
function uploadMessage(e) {
  switch (e && e.code) {
    case "too_large":
      return "That file is over 32 MB. Ask Claude to add it: it stores a lighter copy on the board.";
    case "unsupported_type":
      return "That file type can\u2019t be stored here. Use MP4 or WebM for video, JPEG or PNG for pictures.";
    case "quota_or_state":
      return "The board\u2019s storage is full. Remove references you no longer need.";
    case "rate_limited":
      return "Uploading too fast. Try again in a moment.";
    case "no_assets":
      return "Only the board\u2019s editors can add files. Ask the owner to make you an editor.";
    default:
      return "The upload didn\u2019t go through. Try again.";
  }
}
function probeVideo(file) {
  return new Promise((resolve) => {
    const url = URL.createObjectURL(file);
    const v = document.createElement("video");
    let done = false;
    const finish = (o) => {
      if (done) return;
      done = true;
      URL.revokeObjectURL(url);
      resolve(o);
    };
    v.muted = true;
    v.playsInline = true;
    v.preload = "auto";
    v.onloadedmetadata = () => {
      const info = { dur: isFinite(v.duration) ? Math.round(v.duration * 1000) / 1000 : 0, w: v.videoWidth, h: v.videoHeight };
      v.onseeked = () => {
        try {
          const k = Math.min(1, 640 / Math.max(info.w, info.h, 1));
          const c = document.createElement("canvas");
          c.width = Math.max(2, Math.round(info.w * k));
          c.height = Math.max(2, Math.round(info.h * k));
          c.getContext("2d").drawImage(v, 0, 0, c.width, c.height);
          c.toBlob((b) => finish(Object.assign(info, { posterBlob: b })), "image/jpeg", 0.8);
        } catch (e) {
          finish(info);
        }
      };
      try {
        v.currentTime = Math.min(0.6, (info.dur || 1) / 3);
      } catch (e) {
        finish(info);
      }
    };
    v.onerror = () => finish({ dur: 0, w: 0, h: 0 });
    setTimeout(() => finish({ dur: 0, w: 0, h: 0 }), 9000);
    v.src = url;
  });
}
async function uploadVideo(file) {
  const type = /webm$/i.test(file.name) || file.type === "video/webm" ? "video/webm" : "video/mp4";
  const info = await probeVideo(file);
  const video = await upload(file, type);
  let poster = null;
  if (info.posterBlob) {
    try {
      poster = await upload(info.posterBlob, "image/jpeg");
    } catch (e) {}
  }
  return { video, poster, dur: info.dur, w: info.w, h: info.h };
}
async function uploadImage(file) {
  const type = { "image/png": "image/png", "image/jpeg": "image/jpeg", "image/webp": "image/webp", "image/gif": "image/gif" }[file.type] || "image/png";
  return upload(file, type);
}

// ---------------------------------------------------------------- toasts, clipboard
/* A short message. At most two show at once, and one with a key takes the place of the last with that key. */
function toast(msg, kind, key) {
  const t = { id: uid(), msg, kind, key };
  S.toasts = S.toasts
    .filter((x) => !key || x.key !== key)
    .slice(-1)
    .concat(t);
  bump();
  setTimeout(
    () => {
      S.toasts = S.toasts.filter((x) => x.id !== t.id);
      bump();
    },
    kind === "bad" ? 6500 : 4200,
  );
}
function untoast(key) {
  if (!S.toasts.some((x) => x.key === key)) return;
  S.toasts = S.toasts.filter((x) => x.key !== key);
  bump();
}
let copyFallback = null; // set by the app: opens a dialog with the text selected
function copyText(text, okMsg) {
  const fail = () => copyFallback && copyFallback(text);
  try {
    navigator.clipboard.writeText(text).then(() => toast(okMsg || "Copied."), fail);
  } catch (e) {
    fail();
  }
}

// ---------------------------------------------------------------- hand-off to Claude
function refreshCanSend() {
  const r = S.room;
  if (!r || typeof r.canSendToClaudeSession !== "function") {
    S.canSend = "off";
    bump();
    return;
  }
  r.canSendToClaudeSession().then(
    (v) => {
      S.canSend = v;
      bump();
    },
    () => {
      S.canSend = "off";
      bump();
    },
  );
}
const canSendNow = () => S.canSend === "available" || S.canSend === "available_if_opened" || S.canSend === "available_if_summoned";
const cleanStr = (s) =>
  String(s == null ? "" : s)
    .replace(/[\u0000-\u0008\u000B\u000C\u000E-\u001F\u007F-\u009F\u00AD\u061C\u180E\u200B-\u200F\u202A-\u202E\u2060-\u206F\uFEFF\uE000-\uF8FF\uFFF9-\uFFFB]/g, "")
    .slice(0, 400);
function cleanPayload(o) {
  const out = {};
  Object.keys(o).forEach((k) => {
    const v = o[k];
    if (v == null) return;
    if (Array.isArray(v)) out[k] = v.slice(0, 60).map((x) => (typeof x === "string" ? cleanStr(x) : x));
    else if (typeof v === "string") out[k] = cleanStr(v);
    else out[k] = v;
  });
  return out;
}
const boardUrl = () => {
  const m = byId("meta", "board");
  return (m && httpsOnly(m.url)) || "";
};
/* Called synchronously from a click. `payload` is a small pointer (ids and an action); Claude reads the rest
   from the board's database. `text` is the same request in words, copied when Claude is not beside the page. */
function sendToClaude(payload, text) {
  const words = "Cut room board" + (boardUrl() ? " (" + boardUrl() + ")" : "") + ": " + text;
  if (S.room && canSendNow()) {
    const data = cleanPayload(Object.assign({ board: "cut-room" }, payload));
    const opts = S.canSend === "available_if_summoned" ? { deliver: "send" } : undefined;
    let p;
    try {
      p = S.room.sendToClaudeSession(data, opts);
    } catch (e) {
      p = Promise.reject(e);
    }
    p.then(
      (r) => toast(r && r.to === "pane" ? "It\u2019s in your chat with Claude. Send it when you\u2019re ready." : "Handed to Claude. Check your chat."),
      () => {
        refreshCanSend();
        copyText(words, "Claude isn\u2019t open beside this page, so the request was copied. Paste it in your chat.");
      },
    );
  } else {
    copyText(words, "Copied. Paste it in your chat with Claude.");
  }
}
let lastPresence = "";
function setPresence(p) {
  const s = JSON.stringify(p);
  if (!S.room || s === lastPresence) return;
  lastPresence = s;
  try {
    S.room.presence(cleanPayload(p)).catch(() => {});
  } catch (e) {}
}

// ---------------------------------------------------------------- lookups used across views
const newSection = (t0, t1, pins) => ({ t0, t1, pins: pins || [], note: "", images: [], status: "", createdAt: now(), by: (S.me && S.me.id) || null });
/* Sections in the order they play; the first is S1. */
const sectionsOf = (list) => list.filter((s) => isNum(s.t0) && isNum(s.t1)).sort((a, b) => a.t0 - b.t0 || a.t1 - b.t1 || (a.id < b.id ? -1 : 1));
const secLabel = (i) => "S" + (i + 1);
/* The words of a timed line, each with when it is said. */
function wordsOf(l) {
  const ws = String((l && l.text) || "").trim().split(/\s+/);
  const wt = (l && l.wt) || [];
  if (!wt.length || wt.length !== ws.length * 2) return []; // not timed, or its words were changed since
  return ws.map((w, i) => ({ w, a: wt[i * 2], b: wt[i * 2 + 1] }));
}
/* What the voiceover says between two moments. */
function saidIn(lines, a, b) {
  const out = [];
  lines.forEach((l) =>
    wordsOf(l).forEach((x) => {
      const m = (x.a + x.b) / 2;
      if (m >= a && m < b) out.push(x.w);
    }),
  );
  return out.join(" ");
}
/* A part of a reel: { in, out }, or the whole of it. A pin on the whole reel carries no times. */
const wholeOf = (r) => ({ in: 0, out: (r && r.dur) || 0 });
const isWhole = (r, x) => !x || !isNum(x.in) || !isNum(x.out) || (x.in < 0.02 && !!(r && r.dur) && x.out > r.dur - 0.05);
const partPin = (r, x) => Object.assign({ kind: "ref", refId: r.id }, isWhole(r, x) ? null : { in: x.in, out: x.out });
const refTitle = (r) => (r && (r.title || (r.source === "instagram" ? "Instagram reel" : SOURCE_NAME[r.source] || "Reference"))) || "Missing reference";
const presetTitle = (p) => (p && (p.title || p.id)) || "Missing preset";
/* What a preset shows: its own demo clip, else the part of the reference it was saved from. */
function presetMedia(p) {
  if (!p) return { poster: null, video: null, range: null };
  if (p.preview || p.poster || p.sheet) return { poster: p.poster || p.sheet || null, video: p.preview || null, range: null, w: p.w, h: p.h };
  const x = (p.refs || []).find((r) => r.refId && (byId("refs", r.refId) || {}).video);
  if (!x) return { poster: null, video: null, range: null, w: p.w, h: p.h };
  const r = byId("refs", x.refId);
  return { poster: r.poster || null, video: r.video, range: isNum(x.in) && isNum(x.out) ? { in: x.in, out: x.out } : null, w: r.w, h: r.h, fps: r.fps, fromRef: true };
}
const presetClip = (p) => {
  const m = presetMedia(p);
  return { poster: m.poster, video: m.video, range: m.range };
};
/* The words for a reference that has no video yet. */
const refState = (r) => (r.status === "failed" ? "Couldn\u2019t fetch" : r.status === "fetching" ? "Downloading\u2026" : "Waiting for download");
/* Ask Claude to download link-only references. Call it straight from the click that added them. */
function askFetch(links) {
  const ids = links.map((l) => l.id);
  sendToClaude(
    { action: "fetch_refs", refs: ids, label: "Download " + plural(ids.length, "reference reel") },
    "download " + plural(ids.length, "reference") + " (" + links.map((l) => l.url).join(", ") + ") and put the videos on the board so I can trim them. Use the cut-room skill.",
  );
}
const presetFrom = (p) => (p && p.source && p.source.edit) || (p && p.built === false ? "From a reference" : "");
function pinInfo(pin) {
  if (!pin) return null;
  if (pin.kind === "preset") {
    const p = byId("presets", pin.presetId);
    const m = presetMedia(p);
    return {
      title: presetTitle(p),
      sub: p ? (p.kind === "look" ? "Look preset" : "Preset") + (presetFrom(p) ? " \u00b7 " + presetFrom(p) : "") : "This preset is no longer on the board",
      poster: m.poster,
      video: m.video,
      range: m.range,
      missing: !p,
    };
  }
  const r = byId("refs", pin.refId);
  const fps = (r && r.fps) || 30;
  const has = isNum(pin.in) && isNum(pin.out);
  return {
    title: (pin.name ? pin.name + " \u00b7 " : "") + refTitle(r),
    sub: has ? fmtRange(pin.in, pin.out) + " \u00b7 " + plural(Math.max(1, Math.round((pin.out - pin.in) * fps)), "frame") : r && r.status !== "ready" ? "Link only: no preview yet" : "Whole video",
    poster: r && r.poster,
    video: r && r.video,
    range: has ? { in: pin.in, out: pin.out } : null,
    missing: !r,
  };
}
function describePin(pin) {
  const i = pinInfo(pin);
  if (!i) return "";
  const takes = (pin.take || []).filter((t) => t !== "all");
  const how = pin.kind === "ref" ? (pin.match === "feel" ? "feel" : "exact") : "";
  return i.title + (pin.kind === "ref" && i.range ? " " + fmtRange(pin.in, pin.out) : "") + " [" + [how].concat(takes).filter(Boolean).join(", ") + "]" + (pin.note ? ": " + pin.note : "");
}
