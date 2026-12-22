/* A stand-in for Claude's artifact runtime, for looking at the board locally (cut-room/tools/build.py --dev,
   then cut-room/dev/serve.py). It is never published. The database lives in memory, seeded from window.__SEED
   ({ "collection/doc": {...}, ... }); uploads become object URLs; a hand-off to Claude is logged on window.__sent. */
(function () {
  // like the real one, it gives the fields of an object back in the order of their names
  const tidy = (x) => (Array.isArray(x) ? x.map(tidy) : x && typeof x === "object" ? Object.fromEntries(Object.keys(x).sort().map((k) => [k, tidy(x[k])])) : x);
  const clone = (x) => tidy(JSON.parse(JSON.stringify(x)));
  const docs = new Map(Object.entries(window.__SEED || {}).map(([k, v]) => [k, clone(v)]));
  const colL = new Map();
  const docL = new Map();
  const freeze = (o) => {
    if (o && typeof o === "object") {
      Object.values(o).forEach(freeze);
      Object.freeze(o);
    }
    return o;
  };
  const meta = { fromCache: false, hasPendingWrites: false };
  const parentOf = (p) => p.split("/").slice(0, -1).join("/");
  const snapDoc = (path) => {
    const d = docs.get(path);
    return { id: path.split("/").pop(), exists: d !== undefined, data: () => (d === undefined ? undefined : freeze(clone(d))), metadata: meta };
  };
  const snapCol = (colPath) => {
    const n = colPath.split("/").length + 1;
    const ds = [...docs.keys()]
      .filter((k) => k.startsWith(colPath + "/") && k.split("/").length === n)
      .sort()
      .map(snapDoc);
    return { docs: ds, size: ds.length, empty: !ds.length, docChanges: () => [], metadata: meta };
  };
  const notify = (path) =>
    setTimeout(() => {
      (docL.get(path) || []).forEach((f) => f(snapDoc(path)));
      const c = parentOf(path);
      (colL.get(c) || []).forEach((f) => f(snapCol(c)));
    }, 0);
  const merge = (a, b) => {
    Object.keys(b).forEach((k) => {
      const bv = b[k];
      if (bv && typeof bv === "object" && !Array.isArray(bv) && a[k] && typeof a[k] === "object" && !Array.isArray(a[k])) merge(a[k], bv);
      else a[k] = bv;
    });
    return a;
  };
  const check = (path, even) => {
    const n = path.split("/").length;
    if ((n % 2 === 0) !== even) throw new TypeError("mock db: wrong number of segments in " + path);
  };
  const docRef = (path) => {
    check(path, true);
    return {
      id: path.split("/").pop(),
      path,
      get: async () => snapDoc(path),
      set: async (data) => {
        docs.set(path, clone(data));
        notify(path);
      },
      update: async (data) => {
        if (!docs.has(path)) throw { code: "invalid_argument", message: "no such document: " + path };
        docs.set(path, merge(clone(docs.get(path)), clone(data)));
        notify(path);
      },
      delete: async () => {
        docs.delete(path);
        notify(path);
      },
      onSnapshot: (next) => {
        const set = docL.get(path) || new Set();
        docL.set(path, set);
        set.add(next);
        setTimeout(() => set.has(next) && next(snapDoc(path)), 20);
        return () => set.delete(next);
      },
      collection: (sub) => colRef(path + "/" + sub),
    };
  };
  const colRef = (path) => {
    check(path, false);
    const self = {
      path,
      doc: (id) => docRef(path + "/" + (id || Math.random().toString(36).slice(2, 12))),
      add: async (data) => {
        const r = self.doc();
        await r.set(data);
        return r;
      },
      get: async () => snapCol(path),
      onSnapshot: (next) => {
        const set = colL.get(path) || new Set();
        colL.set(path, set);
        set.add(next);
        setTimeout(() => set.has(next) && next(snapCol(path)), 20);
        return () => set.delete(next);
      },
      where: () => self,
      orderBy: () => self,
      limit: () => self,
    };
    return self;
  };
  const db = { doc: docRef, collection: colRef };
  const assets = {
    upload: async (blob, opts) => {
      const id = "local" + Math.random().toString(36).slice(2, 12);
      return { id, url: URL.createObjectURL(blob), sizeBytes: blob.size, contentType: (opts && opts.type) || blob.type };
    },
    list: async () => ({ assets: [], usage: { files: 0, bytes: 0, maxFiles: 5000, maxBytes: 1e9 } }),
    delete: async () => ({ deleted: true }),
  };
  window.__sent = [];
  const room = {
    canSendToClaudeSession: async () => window.__canSend || "available",
    sendToClaudeSession: async (data) => {
      window.__sent.push(data);
      return { to: "pane" };
    },
    presence: async (p) => {
      window.__presence = p;
    },
    emit: async () => {},
    on: () => () => {},
    peers: () => [],
    onPeers: () => () => {},
    connected: () => true,
    onConnection: () => () => {},
  };
  const me = { id: "u_local0000000000000000", name: "You", avatarUrl: "", color: "#74aaf6", email: null, isOwner: true, canEdit: true };
  const user = {
    me: async () => me,
    id: async () => me.id,
    isOwner: async () => true,
    canEdit: async () => true,
    can: async () => true,
    profiles: async (ids) => Object.fromEntries([].concat(ids).map((id) => [id, { id, name: id === me.id ? "You" : "Teammate", avatarUrl: "", color: "#74aaf6", isMe: id === me.id, guest: false }])),
  };
  const caps = { db, assets, room, user };
  window.__mockDocs = docs;
  window.claude = { use: (name) => new Promise((res) => setTimeout(() => res(caps[name] || null), name === "db" ? 60 : 90)) };
})();
