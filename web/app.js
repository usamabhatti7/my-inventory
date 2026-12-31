"use strict";
/* ============ helpers ============ */
const $ = (s, e = document) => e.querySelector(s), $$ = (s, e = document) => [...e.querySelectorAll(s)];
const esc = s => String(s ?? "").replace(/[&<>"']/g, c => ({ "&": "&amp;", "<": "&lt;", ">": "&gt;", '"': "&quot;", "'": "&#39;" }[c]));
const P = {
  dashboard: '<rect x="3" y="3" width="7" height="9" rx="1.5"/><rect x="14" y="3" width="7" height="5" rx="1.5"/><rect x="14" y="12" width="7" height="9" rx="1.5"/><rect x="3" y="16" width="7" height="5" rx="1.5"/>',
  sheet: '<rect x="3" y="3" width="18" height="18" rx="2"/><path d="M3 9h18M3 15h18M9 3v18"/>',
  box: '<path d="M21 8l-9-5-9 5 9 5 9-5z"/><path d="M3 8v8l9 5 9-5V8M12 13v8"/>',
  users: '<circle cx="9" cy="8" r="3.5"/><path d="M2.5 20c0-3.6 3-6 6.5-6s6.5 2.4 6.5 6"/><path d="M16 4.5a3.5 3.5 0 010 7M18 14.5c2.2.6 3.5 2.5 3.5 5.5"/>',
  building: '<path d="M4 21V5a1 1 0 011-1h8a1 1 0 011 1v16M14 9h5a1 1 0 011 1v11M2 21h20M8 8h2M8 12h2M8 16h2"/>',
  activity: '<path d="M3 12h4l3-8 4 16 3-8h4"/>',
  settings: '<circle cx="12" cy="12" r="3"/><path d="M12 2v3M12 19v3M4.2 4.2l2.1 2.1M17.7 17.7l2.1 2.1M2 12h3M19 12h3M4.2 19.8l2.1-2.1M17.7 6.3l2.1-2.1"/>',
  search: '<circle cx="11" cy="11" r="7"/><path d="M21 21l-4.3-4.3"/>',
  plus: '<path d="M12 5v14M5 12h14"/>', edit: '<path d="M12 20h9"/><path d="M16.5 3.5a2.1 2.1 0 013 3L7 19l-4 1 1-4z"/>',
  trash: '<path d="M3 6h18M8 6V4h8v2M6 6l1 14h10l1-14M10 11v6M14 11v6"/>', x: '<path d="M18 6L6 18M6 6l12 12"/>', check: '<path d="M5 12l5 5L20 7"/>',
  download: '<path d="M12 3v12M7 10l5 5 5-5M4 21h16"/>', upload: '<path d="M12 15V3M7 8l5-5 5 5M4 21h16"/>',
  sun: '<circle cx="12" cy="12" r="4"/><path d="M12 2v2M12 20v2M4.9 4.9l1.4 1.4M17.7 17.7l1.4 1.4M2 12h2M20 12h2M4.9 19.1l1.4-1.4M17.7 6.3l1.4-1.4"/>',
  palette: '<path d="M12 3a9 9 0 100 18c1.1 0 2-.9 2-2 0-.5-.2-1-.5-1.3-.3-.4-.5-.8-.5-1.3 0-1.1.9-2 2-2h2.3A3.7 3.7 0 0021 10.7C21 6.4 17 3 12 3z"/><circle cx="7.5" cy="11" r="1"/><circle cx="10" cy="7" r="1"/><circle cx="15" cy="7" r="1"/>',
  chevup: '<path d="M6 15l6-6 6 6"/>', updown: '<path d="M8 9l4-4 4 4M8 15l4 4 4-4"/>',
  moon: '<path d="M21 13A9 9 0 1111 3a7 7 0 0010 10z"/>', print: '<path d="M6 9V3h12v6M6 18H4v-7h16v7h-2M7 14h10v7H7z"/>',
  undo: '<path d="M9 14L4 9l5-5"/><path d="M4 9h10a6 6 0 010 12h-3"/>', redo: '<path d="M15 14l5-5-5-5"/><path d="M20 9H10a6 6 0 000 12h3"/>', alert: '<path d="M12 3l10 18H2z"/><path d="M12 10v5M12 18v.5"/>',
  laptop: '<rect x="4" y="5" width="16" height="11" rx="1.5"/><path d="M2 20h20"/>', monitor: '<rect x="3" y="4" width="18" height="12" rx="1.5"/><path d="M8 21h8M12 16v5"/>',
  keyboard: '<rect x="2" y="6" width="20" height="12" rx="2"/><path d="M6 10h.01M10 10h.01M14 10h.01M18 10h.01M7 14h10"/>',
  mouse: '<rect x="6" y="3" width="12" height="18" rx="6"/><path d="M12 7v4"/>',
  bag: '<path d="M6 8h12l1 12H5L6 8z"/><path d="M9 8V6a3 3 0 016 0v2"/><path d="M9 13h6"/>',
  headphones: '<path d="M4 15v-3a8 8 0 0116 0v3"/><rect x="3" y="14" width="4" height="7" rx="1.5"/><rect x="17" y="14" width="4" height="7" rx="1.5"/>',
  phone: '<rect x="7" y="2" width="10" height="20" rx="2"/><path d="M11 18h2"/>', drive: '<rect x="3" y="8" width="18" height="9" rx="2"/><path d="M7 13h.01M11 13h2"/>',
  printer: '<path d="M6 9V3h12v6"/><rect x="3" y="9" width="18" height="8" rx="2"/><path d="M7 14h10v7H7z"/>', square: '<rect x="4" y="6" width="16" height="12" rx="2"/>',
  apple: '<path d="M12 7c1-2 3-2.5 3-2.5 0 2-1 3-3 3.5"/><path d="M8 9c-2 0-4 2-3.5 6 .5 3 2.5 6 4.5 5.5 1-.3 1.5-.7 3-.7s2 .4 3 .7c2 .5 4-2.5 4.5-5.5.5-4-1.5-6-3.5-6-1.5 0-2.5 1-4 1S9.5 9 8 9z"/>',
  userx: '<circle cx="9" cy="8" r="3.5"/><path d="M2.5 20c0-3.6 3-6 6.5-6 1.5 0 2.8.4 3.9 1.1M17 9l5 5M22 9l-5 5"/>', refresh: '<path d="M21 12a9 9 0 01-15.5 6.2L3 16"/><path d="M3 12a9 9 0 0115.5-6.2L21 8"/><path d="M21 3v5h-5M3 21v-5h5"/>',
  cpu: '<rect x="6" y="6" width="12" height="12" rx="2"/><rect x="9.5" y="9.5" width="5" height="5" rx="1"/><path d="M9 2v3M15 2v3M9 19v3M15 19v3M2 9h3M2 15h3M19 9h3M19 15h3"/>', ram: '<rect x="2" y="6" width="20" height="9" rx="1.5"/><path d="M6 9.5v2M10 9.5v2M14 9.5v2M18 9.5v2M5 15v3M9 15v3M15 15v3M19 15v3"/>',
  userplus: '<circle cx="9" cy="8" r="3.5"/><path d="M2.5 20c0-3.6 3-6 6.5-6 1.5 0 2.800.4 3.900 1.100M19 8v6M16 11h6"/>',
  link: '<path d="M10 14a4 4 0 005.7 0l3-3a4 4 0 00-5.700-5.700l-1 1M14 10a4 4 0 00-5.700 0l-3 3a4 4 0 005.700 5.700l1-1"/>',
  shield: '<path d="M12 3l8 3v6c0 5-3.500 8-8 9-4.500-1-8-4-8-9V6z"/><path d="M9 12l2 2 4-4"/>', refresh: '<path d="M21 12a9 9 0 11-3-6.700M21 4v5h-5"/>',
};
const ic = (n, s) => `<svg class="i" viewBox="0 0 24 24"${s ? ` style="width:${s}px;height:${s}px"` : ""}>${P[n] || P.box}</svg>`;
let _lg = 0;
const logo = (px = 64) => { const i = "d" + (++_lg); return `<svg viewBox="0 0 128 128" width="${px}" height="${px}" style="flex:none"><defs><linearGradient id="lg${i}" x1="0" y1="0" x2="1" y2="1"><stop offset="0" style="stop-color:var(--brand)"/><stop offset=".55" style="stop-color:var(--mid)"/><stop offset="1" style="stop-color:var(--brand2)"/></linearGradient><linearGradient id="lt${i}" x1="0" y1="0" x2="0" y2="1"><stop offset="0" stop-color="#fff"/><stop offset="1" stop-color="#e0e7ff"/></linearGradient></defs><rect width="128" height="128" rx="30" fill="url(#lg${i})"/><polygon points="27,46 62,66 62,106 27,86" fill="#fff" fill-opacity=".5"/><polygon points="101,46 66,66 66,106 101,86" fill="#fff" fill-opacity=".78"/><polygon points="64,22 100,43 64,64 28,43" fill="url(#lt${i})"/><circle cx="64" cy="43" r="6.5" style="fill:var(--brand)"/><circle cx="64" cy="43" r="2.6" style="fill:var(--brand2)"/><path d="M77 90l5 5 10-11" fill="none" style="stroke:var(--brand)" stroke-width="5" stroke-linecap="round" stroke-linejoin="round"/></svg>`; };
const GITHUB = "https://github.com/usamabhatti7";
const GH_ICON = '<svg viewBox="0 0 24 24" aria-hidden="true"><path d="M12 .3a12 12 0 00-3.8 23.4c.6.1.8-.3.8-.6v-2c-3.3.7-4-1.6-4-1.6-.6-1.4-1.4-1.8-1.4-1.8-1-.7.1-.7.1-.7 1.2.1 1.8 1.2 1.8 1.2 1 1.8 2.8 1.3 3.5 1 .1-.8.4-1.3.7-1.6-2.700-.3-5.500-1.300-5.500-5.900 0-1.300.5-2.400 1.200-3.200-.1-.3-.5-1.500.1-3.200 0 0 1-.3 3.300 1.200a11.500 11.500 0 016 0c2.300-1.500 3.300-1.200 3.300-1.200.7 1.700.2 2.900.1 3.200.8.8 1.200 1.900 1.200 3.200 0 4.600-2.800 5.600-5.500 5.900.4.400.8 1.100.8 2.200v3.300c0 .3.2.7.8.6A12 12 0 0012 .3"/></svg>';
const sleep = ms => new Promise(r => setTimeout(r, ms));
const hue = s => { let h = 0; for (const c of String(s)) h = (h * 31 + c.charCodeAt(0)) % 360; return h; };
const initials = n => String(n || "?").trim().split(/\s+/).slice(0, 2).map(w => w[0]).join("").toUpperCase();
const avatar = n => `<span class="avatar" style="background:linear-gradient(135deg,hsl(${hue(n)} 70% 55%),hsl(${(hue(n) + 40) % 360} 70% 45%))">${esc(initials(n))}</span>`;
const badge = s => `<span class="badge b-${esc(String(s).replace(/\s+/g, "-"))}">${esc(s)}</span>`;
const dateFmt = d => d || "—";
function ago(ts) {
  const t = new Date(String(ts).replace(" ", "T")), s = (Date.now() - t) / 1000;
  if (s < 60) return "just now"; if (s < 3600) return Math.floor(s / 60) + " min ago"; if (s < 86400) return Math.floor(s / 3600) + " h ago";
  if (s < 172800) return "yesterday"; return t.toLocaleDateString(undefined, { day: "numeric", month: "short", year: "numeric" });
}
/* Activity times: relative ("4 h ago") or exact date and time, one switch shared by the Dashboard and the Activity page */
let ACT_EXACT = (() => { try { return localStorage.getItem("mi_act_exact") === "1"; } catch { return false; } })();
const setActExact = on => { ACT_EXACT = on; try { localStorage.setItem("mi_act_exact", on ? "1" : "0"); } catch { } };
/* stored stamps look like "2026-12-22 14:35:08"; shown as DD:MM:YYYY and a 12-hour clock with AM/PM */
const fmtDate = ts => { const m = /^(\d{4})-(\d\d)-(\d\d)/.exec(String(ts)); return m ? `${m[3]}:${m[2]}:${m[1]}` : ""; };
const fmtTime = ts => { const m = /[ T](\d\d):(\d\d)(?::(\d\d))?/.exec(String(ts)); if (!m) return ""; const h = +m[1]; return `${h % 12 || 12}:${m[2]}:${m[3] || "00"} ${h >= 12 ? "PM" : "AM"}`; };
const fmtStamp = ts => `${fmtDate(ts)} ${fmtTime(ts)}`.trim();
const whenHtml = ts => ACT_EXACT ? `<time class="exact" title="${esc(ago(ts))}"><b>${esc(fmtDate(ts))}</b><br>${esc(fmtTime(ts))}</time>` : `<time title="${esc(fmtStamp(ts))}">${ago(ts)}</time>`;
const exactSwitch = () => `<label class="switch act-sw"><input type="checkbox" id="act-exact" ${ACT_EXACT ? "checked" : ""}><i></i> Exact date &amp; time</label>`;
const feedHtml = list => list.map(r => { const [c, i] = ACT_STYLE(r.action); return `<div class="it">${dot(c, i)}<div><b>${esc(r.action)}</b><br><span class="mute">${esc(r.detail)}</span></div>${whenHtml(r.ts)}</div>`; }).join("") || '<div class="mute">Nothing yet</div>';
/* ============ equipment by location (v2.9) ============ */
let LOC_CAT = null;
const locChips = (L, cat) => [["", L.total], ...L.categories.map(c => [c, L.rows.reduce((s, r) => s + (r.counts[c] || 0), 0)]).sort((a, b) => b[1] - a[1])].map(([c, n]) => `<button class="chip ${c === cat ? "on" : ""}" data-cat="${esc(c)}">${c ? esc(c) : "All"} <small>${n}</small></button>`).join("");
function locBody(L, cat) {
  const n = r => cat ? (r.counts[cat] || 0) : r.total, sum = k => L.rows.filter(r => r.kind === k).reduce((s, r) => s + n(r), 0);
  const head = sum("head"), other = sum("location"), none = sum("none"), stock = sum("stock"), tot = head + other + none + stock, what = cat || "equipment";
  if (!tot) return `<div class="mute" style="padding:8px 0">No ${esc(what)} to place yet.</div>`;
  const pct = x => Math.round(100 * x / tot), tile = (name, v, color, loc) => `<div class="loc-tile" data-act="locgo" data-loc="${loc}" data-cat="${esc(cat)}" style="--c:${color}" title="Show these in Assets"><b>${v}</b><span>${name}</span><small>${pct(v)}% of ${tot}</small></div>`;
  const tiles = [["Head office", head, "var(--brand)", "__head"], ["Other locations", other, "#8b5cf6", "__other"], ...(none ? [["No location set", none, "#f59e0b", "__none"]] : []), ["In stock (not issued)", stock, "#3b82f6", "__stock"]];
  const stack = [[head, "var(--brand)"], [other, "#8b5cf6"], [none, "#f59e0b"], [stock, "#3b82f6"]].filter(x => x[0]).map(([v, c]) => `<i style="width:${100 * v / tot}%;background:${c}" title="${v}"></i>`).join("");
  const locs = L.rows.filter(r => r.kind === "location" && n(r) > 0).sort((a, b) => n(b) - n(a) || a.name.localeCompare(b.name)), mx = Math.max(1, ...locs.map(n));
  return `<div class="loc-tiles">${tiles.map(t => tile(...t)).join("")}</div><div class="loc-stack">${stack}</div>
    ${locs.length ? `<div class="loc-list"><div class="loc-sub">Other locations</div>${locs.slice(0, 12).map(r => `<div class="bar-row" data-act="locgo" data-loc="${esc(r.key)}" data-cat="${esc(cat)}" title="Show these in Assets"><div class="nm" title="${esc(r.name)}">${esc(r.name)}</div><div class="bar"><i style="width:${100 * n(r) / mx}%"></i></div><div class="v">${n(r)}</div></div>`).join("")}${locs.length > 12 ? `<div class="mute" style="font-size:12px;margin-top:6px">…and ${locs.length - 12} more locations (use the Location filter in Assets)</div>` : ""}</div>` : ""}
    <div class="mute" style="font-size:12px;margin-top:10px">An item is counted where the person it is issued to works. Retired and lost items are not counted.</div>`;
}
function locCard(L) {
  if (!L || !L.total) return "";
  if (LOC_CAT === null || (LOC_CAT && !L.categories.includes(LOC_CAT))) LOC_CAT = L.categories.includes("Laptop") ? "Laptop" : "";
  return `<div class="card loc-card" style="margin-top:16px"><h3>${ic("building")} Equipment by location</h3><div class="chips" id="loc-chips">${locChips(L, LOC_CAT)}</div><div id="loc-body">${locBody(L, LOC_CAT)}</div></div>`;
}
/* Update check through the browser's own connection (uses Windows proxy, certificates and sign-in) when the app's cannot reach GitHub */
async function browserUpdateCheck(r) {
  try {
    const ctl = new AbortController(), timer = setTimeout(() => ctl.abort(), 9000);
    const res = await fetch(`https://api.github.com/repos/usamabhatti7/my-inventory/releases/latest`, { signal: ctl.signal, credentials: "omit", referrerPolicy: "no-referrer", headers: { Accept: "application/vnd.github+json" } });
    clearTimeout(timer); const d = await res.json(); const latest = String(d.tag_name || "").replace(/^v/i, ""); if (!res.ok || !latest) return null;
    const t = s => { const n = (String(s).match(/\d+/g) || []).slice(0, 3).map(Number); while (n.length < 3) n.push(0); return n; };
    const a = t(latest), c = t(r.current), newer = a[0] - c[0] || a[1] - c[1] || a[2] - c[2];
    return { ...r, error: undefined, reason: undefined, latest, up_to_date: newer <= 0, published: (d.published_at || "").slice(0, 10) };
  } catch { return null; }
}

/* ============ duplicate users (v2.5) ============ */
async function dupNote() {
  try {
    const r = await api("GET", "repair/duplicate-users"), el = $("#u-dups"); if (!el) return;
    el.innerHTML = r.count ? `<div class="note-bar">${ic("alert")}<span><b>${r.count}</b> possible duplicate ${r.count === 1 ? "user" : "users"} found.</span><span class="sp"></span><button class="btn sm" data-act="find-dups">Review &amp; merge</button></div>` : "";
  } catch { }
}
async function reviewDups() {
  const r = await api("GET", "repair/duplicate-users");
  if (!r.count) return toast("No duplicate users found");
  const grp = (g, gi) => `<div class="dup-grp"><label class="dup-head"><input type="checkbox" class="dg-on" data-g="${gi}" ${g.kind === "code" ? "checked" : ""}><b>${esc(g.label)}</b><span class="badge ${g.kind === "code" ? "b-Repair" : "b-Assigned"}">${g.kind === "code" ? "Certain" : "Possible"}</span></label>${g.users.map(u => `<label class="dup-row"><input type="radio" name="keep-${gi}" value="${u.id}" ${u.id === g.keep ? "checked" : ""}><span class="dup-main"><b>${esc(u.name)}</b><small>${esc([u.emp_code ? "ID " + u.emp_code : "no ID", u.department || "no department", u.designation, u.status === "Inactive" ? "former user" : ""].filter(Boolean).join(" · "))}</small></span><span class="tag">${u.asset_count} item${u.asset_count === 1 ? "" : "s"}</span></label>`).join("")}</div>`;
  openModal(`<h2>Duplicate users</h2><p class="sub">${r.count} group${r.count === 1 ? "" : "s"} found. Tick the groups to merge and pick the record to keep: its equipment stays, the others' equipment moves to it, and blank details are filled in. You can undo this.</p><div class="dup-list">${r.groups.map(grp).join("")}</div><div class="modal-foot"><button class="btn" data-act="closemodal">Cancel</button><button class="btn primary" id="dg-go">Merge selected</button></div>`);
  $("#dg-go").onclick = async () => {
    const merges = $$(".dg-on").filter(x => x.checked).map(x => { const keep = +$(`input[name="keep-${x.dataset.g}"]:checked`).value; return { keep, remove: r.groups[+x.dataset.g].users.map(u => u.id).filter(id => id !== keep) }; });
    if (!merges.length) return toast("Tick at least one group to merge", "err");
    $("#dg-go").disabled = true;
    try { const m = await api("POST", "repair/duplicate-users", { merges }); closeModal(); await refresh(true); toast(`Merged ${m.merged} duplicate user${m.merged === 1 ? "" : "s"}; ${m.moved} item${m.moved === 1 ? "" : "s"} moved`); }
    catch (e) { toast(e.message, "err"); $("#dg-go").disabled = false; }
  };
}

/* ============ undo / redo (v2.1) ============ */
let HIST = { undo: null, redo: null }, undoOffer = 0, histBusy = false, drawerRef = null;
const clip = s => s.length > 70 ? s.slice(0, 69) + "…" : s;
function paintHist() {
  [["undo", "undobtn", "Undo", "Ctrl+Z"], ["redo", "redobtn", "Redo", "Ctrl+Y"]].forEach(([k, id, name, key]) => {
    const b = $("#" + id); if (!b) return; if (!b.firstChild) b.innerHTML = ic(k); b.disabled = !HIST[k];
    b.title = HIST[k] ? `${name}: ${clip(HIST[k])} (${key})` : `Nothing to ${k}`;
  });
}
async function loadHist() { try { const r = await fetch("/api/history"); if (r.ok) HIST = await r.json(); } catch { } paintHist(); }
async function stepHist(which) {
  if (histBusy) return; if (!HIST[which]) { toast("Nothing to " + which, "err"); return; }
  histBusy = true;
  try {
    const r = await api("POST", which); undoOffer = 0; await loadHist(); await refresh(true);
    if (drawerRef && $("#drawer-wrap").classList.contains("open")) { try { await (drawerRef[0] === "user" ? openUser(drawerRef[1]) : openAsset(drawerRef[1])); } catch { closeDrawer(); } }
    toast((which === "undo" ? "Undone: " : "Redone: ") + clip(r.label), "ok");
  } finally { histBusy = false; }
}
async function api(method, url, body, raw) {
  const r = await fetch("/api/" + url, { method, headers: { "Content-Type": raw ? "application/octet-stream" : "application/json" }, body: raw || (body ? JSON.stringify(body) : undefined) });
  if (!r.ok) { const e = await r.json().catch(() => ({ error: r.statusText })); throw Object.assign(new Error(e.error), { status: r.status, data: e }); }
  if (method !== "GET" && !/^(undo|redo|settings|open-url|open-github|restore)/.test(url)) { undoOffer = Date.now(); loadHist(); }
  return (r.headers.get("content-type") || "").includes("json") ? r.json() : r.blob();
}
async function download(url, name) {
  try { const b = await api("GET", url); const a = document.createElement("a"); a.href = URL.createObjectURL(b); a.download = name; a.click(); setTimeout(() => URL.revokeObjectURL(a.href), 4000); toast("Downloaded " + name, "ok"); }
  catch (e) { toast(e.message, "err"); }
}
function toast(msg, type = "ok") {
  const offer = type === "ok" && Date.now() - undoOffer < 4000; if (offer) undoOffer = 0;   // first confirmation after a change carries the Undo button
  const t = document.createElement("div"); t.className = "toast " + type; t.innerHTML = ic(type === "err" ? "alert" : "check") + `<span>${esc(msg)}</span>` + (offer ? `<button class="tact" data-act="undo">Undo</button>` : "");
  $("#toasts").appendChild(t); setTimeout(() => { t.classList.add("out"); setTimeout(() => t.remove(), 300); }, type === "err" ? 5000 : offer ? 6500 : 2600);
}
function countUp(el, to, dur = 900) {
  const t0 = performance.now(); (function f(t) { const p = Math.min(1, (t - t0) / dur), e = 1 - Math.pow(1 - p, 3); el.textContent = Math.round(to * e).toLocaleString(); if (p < 1) requestAnimationFrame(f); })(t0);
}
const catIcon = n => (B.categories.find(c => c.name === n) || {}).icon || "box";
const debounce = (f, ms = 160) => { let t; return (...a) => { clearTimeout(t); t = setTimeout(() => f(...a), ms); }; };

/* ============ sorting (v1.3) ============ */
const SORT = { assets: { k: "tag", d: 1 }, users: { k: "name", d: 1, group: true }, iss: { k: "name", d: 1, group: true } };
const DATA = { users: [], iss: [] }, RENDER = {};
const coll = new Intl.Collator(undefined, { numeric: true, sensitivity: "base" });
const G = {
  assets: { specs: r => [r.cpu, r.ram_storage].join(" ").trim(), employee_name: r => r.employee_name || "" },
  users: {}, iss: {},
};
function sortRows(rows, view, get = {}) {
  const { k, d } = SORT[view], g = get[k] || (r => r[k]);
  return [...rows].sort((a, b) => {
    const x = g(a), y = g(b), ex = x === "" || x == null, ey = y === "" || y == null;
    if (ex && ey) return 0; if (ex) return 1; if (ey) return -1;      // blanks always last
    return (typeof x === "number" && typeof y === "number" ? x - y : coll.compare(String(x), String(y))) * d;
  });
}
const th = (view, key, label, attr = "") => {
  const s = SORT[view], on = s.k === key;
  return `<th class="sortable${on ? " sorted" : ""}" data-sort="${key}" data-view="${view}" title="Click to sort" ${attr}>${label}<span class="sort-ind${on && s.d < 0 ? " desc" : ""}">${ic(on ? "chevup" : "updown", 14)}</span></th>`;
};

/* ============ state ============ */
let B = { departments: [], categories: [], statuses: [], counts: {} };
const AF = { q: "", category: "", status: "", unassigned: false, location: "" };
const UF = { q: "", department: "", empty: false };
const IF = { q: "", department: "", device: "", status: "" };
let route = "dashboard", sel = new Set(), usel = new Set(), lastAssets = [];
const PAGES = { dashboard: ["Dashboard", "dashboard"], issuance: ["Issuance Sheet", "sheet"], assets: ["Assets", "box"], users: ["Users", "users"], former: ["Former Users", "userx"], departments: ["Departments", "building"], activity: ["Activity", "activity"], appearance: ["Appearance", "palette"], settings: ["Settings", "settings"] };

async function loadBoot() {
  B = await api("GET", "bootstrap"); $("#ver").textContent = B.version; if (!THEME_LOADED) { THEME_LOADED = true; loadTheme(B.settings && B.settings.appearance); }
  $("#nav").innerHTML = Object.entries(PAGES).map(([k, [t, i]]) => `<a data-go="${k}" class="${k === route ? "on" : ""}">${ic(i)}<span class="t">${t}</span>${k === "assets" ? `<span class="cnt">${B.counts.assets}</span>` : k === "users" ? `<span class="cnt">${B.counts.users}</span>` : k === "former" ? `<span class="cnt">${B.counts.former || 0}</span>` : k === "departments" ? `<span class="cnt">${B.departments.length}</span>` : ""}</a>`).join("");
}
async function go(r) {
  route = PAGES[r] ? r : "dashboard"; if (location.hash !== "#" + route) history.replaceState(null, "", "#" + route);
  $$("#nav a").forEach(a => a.classList.toggle("on", a.dataset.go === route)); $("#title").textContent = PAGES[route][0];
  const v = $("#view"); v.classList.remove("enter"); v.innerHTML = '<div class="spinner"></div>'; sel.clear();
  try { await VIEWS[route](); } catch (e) { v.innerHTML = `<div class="empty"><h3>Something went wrong</h3>${esc(e.message)}</div>`; }
  v.classList.remove("enter"); void v.offsetWidth; v.classList.add("enter"); v.scrollTop = 0;
}
async function refresh(keepScroll) { const y = $("#view").scrollTop; await loadBoot(); await VIEWS[route](true); if (keepScroll) $("#view").scrollTop = y; }

/* ============ modal / drawer / confirm ============ */
function openModal(html, small) { const m = $("#modal"); m.className = small ? "sm" : ""; m.innerHTML = html; $("#modal-wrap").classList.add("open"); setTimeout(() => { const f = $("input:not([type=hidden]),select,textarea", m); f && f.focus(); }, 120); }
function closeModal() { if (typeof closeCombo === "function") closeCombo(false); $("#modal-wrap").classList.remove("open"); }
function openDrawer(html) { $("#drawer").innerHTML = html; $("#drawer-wrap").classList.add("open"); }
function closeDrawer() { drawerRef = null; $("#drawer-wrap").classList.remove("open"); }
function confirmBox({ title, msg, ok = "Confirm", danger }) {
  return new Promise(res => {
    openModal(`<h2>${esc(title)}</h2><p class="sub">${msg}</p><div class="modal-foot"><button class="btn" id="c-no">Cancel</button><button class="btn ${danger ? "danger" : "primary"}" id="c-yes">${esc(ok)}</button></div>`, true);
    $("#c-no").onclick = () => { closeModal(); res(false); }; $("#c-yes").onclick = () => { closeModal(); res(true); };
    $("#c-yes").focus();
  });
}
let _co = 0; const COMBO = {};
function formHtml(title, sub, fields, vals, okLabel = "Save") {
  const f = fields.map(x => {
    const v = vals[x.k] ?? x.def ?? "", cls = `${x.full ? "full" : ""}`;
    let inp;
    if (x.type === "select" && (x.search || x.options.length > 6)) {
      const id = ++_co; COMBO[id] = x.options;
      const hasV = vals[x.k] !== undefined && vals[x.k] !== null, blank = x.options.find(o => String(o.v) === "");
      const o = x.options.find(o => String(o.v) === String(v)) || (!hasV && blank) || null;
      inp = `<div class="combo" data-cid="${id}"><input type="hidden" name="${x.k}" value="${esc(o ? o.v : "")}"><input type="text" class="combo-in" value="${esc(o ? o.l : "")}" placeholder="Type to search or pick from the list…" autocomplete="off" spellcheck="false">${ic("chevup", 16).replace('class="i"', 'class="i combo-ch"')}</div>`;
    } else if (x.type === "select") inp = `<select name="${x.k}">${x.options.map(o => `<option value="${esc(o.v)}" ${String(o.v) === String(v) ? "selected" : ""}>${esc(o.l)}</option>`).join("")}</select>`;
    else if (x.type === "textarea") inp = `<textarea name="${x.k}">${esc(v)}</textarea>`;
    else inp = `<input name="${x.k}" type="${x.type || "text"}" value="${esc(v)}" placeholder="${esc(x.ph || "")}" ${x.req ? "required" : ""}>`;
    return `<label class="${cls}"><span class="${x.req ? "req" : ""}">${esc(x.label)}</span>${inp}</label>`;
  }).join("");
  return `<h2>${esc(title)}</h2><p class="sub">${esc(sub || "")}</p><form class="form" id="mform" autocomplete="off">${f}<div class="modal-foot full" style="grid-column:1/-1"><button type="button" class="btn" data-act="closemodal">Cancel</button><button class="btn primary" type="submit">${esc(okLabel)}</button></div></form>`;
}
function openForm(title, sub, fields, vals, onSave, okLabel) {
  openModal(formHtml(title, sub, fields, vals, okLabel)); initCombos($("#mform"));
  $("#mform").onsubmit = async e => {
    e.preventDefault(); const d = Object.fromEntries(new FormData(e.target));
    const miss = fields.find(f => f.req && !String(d[f.k] ?? "").trim()); if (miss) { toast(`Please choose: ${miss.label}`, "err"); const c = $(`[name="${miss.k}"]`); if (c && c.type === "hidden") c.parentElement.querySelector(".combo-in").focus(); return; }
    const b = $("button.primary", e.target); b.disabled = true;
    try { if ((await onSave(d)) !== "keep-open") closeModal(); } catch (er) { toast(er.message, "err"); b.disabled = false; }
  };
}
const optList = (arr, v = "v", l = "l", blank) => (blank !== undefined ? [{ v: "", l: blank }] : []).concat(arr.map(x => ({ v: x[v], l: x[l] })));

/* ============ searchable dropdowns (v1.4) ============ */
let CUR = null;
const pop = document.createElement("div"); pop.id = "combo-pop"; document.body.appendChild(pop);
function closeCombo(revert = true) {
  if (!CUR) return; const c = CUR; CUR = null; pop.classList.remove("open"); c.box.classList.remove("open");
  if (revert) { const o = c.opts.find(o => String(o.v) === String(c.hid.value)); c.inp.value = o ? o.l : ""; }
}
function drawCombo(q) {
  const c = CUR, words = q.toLowerCase().split(/\s+/).filter(Boolean);
  c.list = c.opts.filter(o => words.every(w => o.l.toLowerCase().includes(w)));
  const si = c.list.findIndex(o => String(o.v) === String(c.hid.value)); c.act = si >= 0 && !words.length ? si : 0;
  pop.innerHTML = `<div class="co-count">${c.list.length} of ${c.opts.length}</div>` + (c.list.map((o, i) => `<div class="co${i === c.act ? " act" : ""}${String(o.v) === String(c.hid.value) && o.v !== "" ? " sel" : ""}" data-i="${i}">${esc(o.l)}</div>`).join("") || '<div class="co-empty">No matches</div>');
  const a = $(".co.act", pop); if (a) a.scrollIntoView({ block: "nearest" });
}
function placeCombo() {
  const c = CUR; if (!c) return; const r = c.inp.getBoundingClientRect(), below = innerHeight - r.bottom - 14, above = r.top - 14, up = below < 200 && above > below, h = Math.max(120, Math.min(300, up ? above : below));
  Object.assign(pop.style, { left: r.left + "px", width: r.width + "px", maxHeight: h + "px", top: up ? "auto" : r.bottom + 6 + "px", bottom: up ? innerHeight - r.top + 6 + "px" : "auto", transformOrigin: up ? "bottom" : "top" });
}
function pickCombo(i) { const c = CUR, o = c.list[i]; if (!o) return; c.hid.value = o.v; c.inp.value = o.l; c.hid.dispatchEvent(new Event("change", { bubbles: true })); closeCombo(false); }
function initCombos(root) {
  $$(".combo", root).forEach(box => {
    const inp = $(".combo-in", box), hid = $("input[type=hidden]", box), opts = COMBO[box.dataset.cid];
    const open = () => { if (CUR && CUR.box === box) return; closeCombo(); CUR = { box, inp, hid, opts, list: [], act: 0 }; box.classList.add("open"); inp.select(); drawCombo(""); placeCombo(); pop.classList.add("open"); };
    inp.addEventListener("focus", open); inp.addEventListener("click", open);
    $(".combo-ch", box).addEventListener("mousedown", e => { e.preventDefault(); CUR && CUR.box === box ? closeCombo() : (inp.focus(), open()); });
    inp.addEventListener("input", () => { open(); drawCombo(inp.value); });
    inp.addEventListener("blur", () => closeCombo());
    inp.addEventListener("keydown", e => {
      if (!CUR || CUR.box !== box) { if (e.key === "ArrowDown") { open(); e.preventDefault(); } return; }
      const n = CUR.list.length;
      if (e.key === "ArrowDown" || e.key === "ArrowUp") { e.preventDefault(); if (n) { CUR.act = (CUR.act + (e.key === "ArrowDown" ? 1 : -1) + n) % n; $$(".co", pop).forEach((el, i) => el.classList.toggle("act", i === CUR.act)); const a = $(".co.act", pop); a && a.scrollIntoView({ block: "nearest" }); } }
      else if (e.key === "Enter") { e.preventDefault(); if (n) pickCombo(CUR.act); }
      else if (e.key === "Escape") { e.preventDefault(); e.stopPropagation(); closeCombo(); }
      else if (e.key === "Tab" && n && inp.value.trim() && !opts.some(o => o.l === inp.value)) pickCombo(CUR.act);
    });
  });
}
pop.addEventListener("mousedown", e => { e.preventDefault(); const el = e.target.closest(".co"); if (el) pickCombo(+el.dataset.i); });
pop.addEventListener("mousemove", e => { const el = e.target.closest(".co"); if (el && CUR) { CUR.act = +el.dataset.i; $$(".co", pop).forEach(x => x.classList.toggle("act", x === el)); } });
addEventListener("resize", () => closeCombo()); addEventListener("scroll", e => { if (CUR && !pop.contains(e.target)) closeCombo(); }, true);

/* ============ forms ============ */
let empCache = [];
async function loadEmps() { empCache = await api("GET", "employees"); return empCache; }
async function assetForm(a = {}, preset = {}) {
  const emps = await loadEmps(); const isNew = !a.id;
  const fields = [
    { k: "category_id", label: "Category", type: "select", options: optList(B.categories, "id", "name"), req: 1 },
    { k: "tag", label: "Asset tag", ph: "Auto-generated if blank" },
    { k: "model", label: "Brand / Model", ph: "e.g. Dell OptiPlex 7040" }, { k: "serial", label: "Serial number" },
    { k: "mac", label: "MAC address", ph: "aa:bb:cc:dd:ee:ff" }, { k: "cpu", label: "CPU" },
    { k: "ram_storage", label: "Storage + Memory", ph: "8 GB RAM | 256 GB SSD" }, { k: "display", label: "Display" },
    { k: "purchase_date", label: "Purchase date", type: "date" }, { k: "warranty_until", label: "Warranty until", type: "date" },
    { k: "status", label: "Status", type: "select", options: B.statuses.map(s => ({ v: s, l: s })) },
    { k: "ownership", label: "Ownership", type: "select", options: [{ v: "Company", l: "Company" }, { v: "Personal", l: "Personal (BYOD)" }] },
    { k: "employee_id", label: "Assigned to", type: "select", search: 1, full: 1, options: [{ v: "", l: "— Not assigned (in stock) —" }].concat(emps.map(e => ({ v: e.id, l: `${e.name}${e.emp_code ? " (" + e.emp_code + ")" : ""} · ${e.department || "No dept"}` }))) },
    { k: "notes", label: "Notes", type: "textarea", full: 1 }];
  const vals = isNew ? { status: "In Stock", ownership: "Company", ...preset } : a;
  openForm(isNew ? "Add asset" : `Edit ${a.tag}`, isNew ? "Register a new device or peripheral." : "Update the details of this asset.", fields, vals, async d => {
    try { isNew ? await api("POST", "assets", d) : await api("PUT", "assets/" + a.id, d); }
    catch (e) { if (e.status === 409 && /MAC/.test(e.message) && await confirmBox({ title: "Duplicate MAC address", msg: esc(e.message) + ".<br>Save anyway?", ok: "Save anyway" })) { d.allow_dup_mac = 1; isNew ? await api("POST", "assets", d) : await api("PUT", "assets/" + a.id, d); } else throw e; }
    toast(isNew ? "Asset added" : "Asset updated"); await refresh(true);
  });
}
async function userForm(u = {}) {
  const isNew = !u.id;
  const fields = [{ k: "name", label: "Full name", req: 1, full: 1 }, { k: "emp_code", label: "Employee ID" }, { k: "designation", label: "Designation" },
    { k: "department_id", label: "Department", type: "select", search: 1, options: optList(B.departments, "id", "name", "— None —") }, { k: "location", label: "Location / Site", ph: "Head office" },
    { k: "email", label: "Email", type: "email" }, { k: "phone", label: "Phone" },
    { k: "status", label: "Status", type: "select", options: [{ v: "Active", l: "Active" }, { v: "Inactive", l: "Inactive (left company)" }] }];
  openForm(isNew ? "Add user" : "Edit user", "People who receive IT equipment.", fields, isNew ? { status: "Active", ...u } : u, async d => {
    const save = force => isNew ? api("POST", "employees", { ...d, force }) : api("PUT", "employees/" + u.id, { ...d, force });
    try { await save(false); }
    catch (er) {
      if (!(er.data && er.data.duplicate === "name")) throw er;                      // an Employee ID clash is reported as an error and the form stays open
      const who = er.data.matches.slice(0, 3).map(x => `<b>${esc(x.name)}</b> — ${esc([x.emp_code ? "ID " + x.emp_code : "no ID", x.department, x.designation, x.status === "Inactive" ? "former user" : ""].filter(Boolean).join(" · "))}`).join("<br>");
      const go = await confirmBox({ title: "Possible duplicate user", ok: isNew ? "Add anyway" : "Save anyway", msg: `Someone with this name is already in the list:<br><br>${who}<br><br>If it is the same person, cancel and use the existing record. If they are different people, continue (giving each their own Employee ID keeps them apart).` });
      if (!go) { userForm({ ...u, ...d }); return "keep-open"; }
      await save(true);
    }
    toast(isNew ? "User added" : "User updated"); await refresh(true); if (!isNew && $("#drawer-wrap.open")) openUser(u.id);
  });
}
function deptForm(d = {}) {
  const isNew = !d.id;
  openForm(isNew ? "Add department" : "Edit department", "", [{ k: "name", label: "Department name", req: 1, full: 1 }, { k: "head", label: "Department head", full: 1 }, { k: "notes", label: "Notes", type: "textarea", full: 1 }], d, async x => {
    isNew ? await api("POST", "departments", x) : await api("PUT", "departments/" + d.id, x); toast(isNew ? "Department added" : "Department updated"); await refresh(true);
  });
}
function catForm(c = {}) {
  const isNew = !c.id;
  openForm(isNew ? "Add category" : "Edit category", "Types of equipment you track.", [{ k: "name", label: "Name", req: 1 }, { k: "prefix", label: "Tag prefix", ph: "e.g. LAP" },
    { k: "icon", label: "Icon", type: "select", full: 1, options: ["box", "monitor", "laptop", "keyboard", "mouse", "headphones", "phone", "drive", "bag", "printer", "square", "apple"].map(x => ({ v: x, l: x })) }], c, async x => {
    isNew ? await api("POST", "categories", x) : await api("PUT", "categories/" + c.id, x); toast("Category saved"); await refresh(true);
  });
}
async function assignForm(aid) {
  const [a, emps] = [await api("GET", "assets/" + aid), await loadEmps()];
  openForm(`Issue ${a.tag}`, a.employee_name ? `Currently with ${a.employee_name} — this will transfer it.` : "Choose who receives this asset.",
    [{ k: "employee_id", label: "Issue to", type: "select", search: 1, full: 1, req: 1, options: emps.filter(e => e.status === "Active").map(e => ({ v: e.id, l: `${e.name}${e.emp_code ? " (" + e.emp_code + ")" : ""} · ${e.department || "No dept"}` })) }], {},
    async d => { await api("POST", `assets/${aid}/assign`, { employee_id: +d.employee_id }); toast("Asset issued"); await refresh(true); if ($("#drawer-wrap.open")) openAsset(aid); }, "Issue");
}
async function returnAsset(aid, from) {
  await api("POST", `assets/${aid}/return`, {}); toast("Asset returned to stock"); await refresh(true);
  if (from === "user") openUser(lastUser); else if ($("#drawer-wrap.open")) openAsset(aid);
}
async function deleteAsset(a) {
  if (!await confirmBox({ title: "Delete asset?", msg: `<b>${esc(a.tag)}</b> ${esc(a.model || "")} will be permanently removed.`, ok: "Delete", danger: 1 })) return;
  await api("DELETE", "assets/" + a.id); closeDrawer(); toast("Asset deleted"); await refresh(true);
}
async function deleteUser(u) {
  const n = u.asset_count ?? (u.assets || []).length;
  if (!await confirmBox({ title: "Delete user?", msg: `<b>${esc(u.name)}</b> will be removed.` + (n ? `<br><br>They hold <b>${n}</b> asset(s). These will be returned to stock.` : ""), ok: n ? "Return assets & delete" : "Delete", danger: 1 })) return;
  await api("DELETE", `employees/${u.id}${n ? "?return=1" : ""}`); closeDrawer(); toast("User deleted"); await refresh(true);
}
function deleteDept(d) {
  if (!d.users) return confirmBox({ title: "Delete department?", msg: `<b>${esc(d.name)}</b> is empty and will be removed.`, ok: "Delete", danger: 1 }).then(async ok => { if (ok) { await api("DELETE", "departments/" + d.id); toast("Department deleted"); await refresh(true); } });
  const others = B.departments.filter(x => x.id !== d.id);
  openForm("Delete department", `${d.users} user(s) belong to "${d.name}". Where should they go?`, [{ k: "to", label: "Move users to", type: "select", search: 1, full: 1, options: [{ v: "none", l: "— No department —" }, ...others.map(o => ({ v: o.id, l: o.name }))] }], {},
    async x => { await api("DELETE", `departments/${d.id}?reassign=${x.to}`); toast("Department deleted"); await refresh(true); }, "Move & delete");
}

/* ============ drawers ============ */
let lastUser = 0;

// Split the free-text "Storage + Memory" field (e.g. "16 GB RAM | 512 GB SSD", "8GB/256GB", "512GB NVMe 16GB DDR4") into RAM and ROM (storage).
function splitSpec(str) {
  const out = { ram: "", rom: "" }; if (!str) return out;
  const toGB = (n, u) => +n * (/^t/i.test(u) ? 1024 : /^m/i.test(u) ? 1 / 1024 : 1);
  const fmt = (n, u) => `${(+n)} ${u.toUpperCase()}`;
  const re = /(\d+(?:\.\d+)?)\s*(TB|GB|MB)\b([^|/+,;&]*?)(?=\s*\d+(?:\.\d+)?\s*(?:TB|GB|MB)\b|[|/+,;&]|$)/gi;
  const found = []; let m;
  const text = String(str);
  // also catch "RAM 16GB" / "SSD 512GB" (keyword before the size)
  const pre = /(ram|memory|ddr\d?|ssd|hdd|nvme|rom|storage|emmc)[^\d|/+,;&]{0,8}(\d+(?:\.\d+)?)\s*(TB|GB|MB)\b/gi;
  while ((m = re.exec(text))) found.push({ n: m[1], u: m[2], tail: m[3] || "", gb: toGB(m[1], m[2]), idx: m.index, len: m[0].length });
  const kind = s => /ram|memory|ddr|unified|lpddr/i.test(s) ? "ram" : /ssd|hdd|nvme|rom|storage|emmc|m\.?2|sata|flash|disk|fusion/i.test(s) ? "rom" : "";
  found.forEach(f => {
    f.k = kind(f.tail);
    if (!f.k) { const st = Math.max(0, f.idx - 14), before = text.slice(st, f.idx); const pm = before.match(/(ram|memory|ddr\d?|ssd|hdd|nvme|rom|storage|emmc)[^\d|/+,;&]{0,8}$/i); if (pm && !found.some(p => p !== f && p.idx + p.len > st + pm.index)) { f.k = kind(pm[1]); f.tail = pm[1] + " " + f.tail; } }
  });
  const un = found.filter(f => !f.k);
  if (un.length) {
    const have = new Set(found.filter(f => f.k).map(f => f.k));
    if (un.length === 1 && have.size === 1) un[0].k = have.has("ram") ? "rom" : "ram";
    else if (un.length === 1) un[0].k = un[0].gb >= 128 ? "rom" : "ram";
    else { const s = [...un].sort((a, b) => a.gb - b.gb); s[0].k = "ram"; s.slice(1).forEach(x => x.k = "rom"); }
  }
  const pick = k => { const fs = found.filter(f => f.k === k); if (!fs.length) return ""; return fs.map(f => { const extra = (f.tail.match(/ddr\d?[a-z]*|lpddr\w*|nvme|ssd|hdd|emmc|sata|m\.?2/gi) || []).filter((v, i, a) => a.indexOf(v) === i).map(v => /^nvme$/i.test(v) ? "NVMe" : v.toUpperCase()).join(" "); return fmt(f.n, f.u) + (extra ? ` ${extra}` : ""); }).join(" + "); };
  out.ram = pick("ram"); out.rom = pick("rom");
  return out;
}
function specTiles(a) {
  const sp = splitSpec(a.ram_storage), t = [];
  if (a.cpu) t.push(["cpu", "Processor", a.cpu, 1]);
  if (sp.ram) t.push(["ram", "RAM", sp.ram]);
  if (sp.rom) t.push(["drive", "ROM / Storage", sp.rom]);
  if (!sp.ram && !sp.rom && a.ram_storage) t.push(["ram", "Memory / Storage", a.ram_storage, 1]);
  if (a.display) t.push(["monitor", "Display", a.display]);
  return t.length ? `<div class="spec-grid">${t.map(([i, k, v, w]) => `<div class="spec${w ? " wide" : ""}"><span class="si">${ic(i, 16)}</span><div><small>${k}</small><b>${esc(v)}</b></div></div>`).join("")}</div>` : "";
}
async function openUser(id) {
  lastUser = id; drawerRef = ["user", id]; const [u, hist] = [await api("GET", "employees/" + id), await api("GET", `log?employee_id=${id}&limit=8`)];
  const lines = u.assets.map((a, i) => {
    const sub = [["Serial", a.serial], ["MAC", a.mac], ["Issued", a.assigned_date], ["Warranty", a.warranty_until], ["Ownership", a.ownership]].filter(x => x[1]);
    return `<div class="asset-card" style="--i:${i}"><div class="ac-top"><input type="checkbox" class="ac-ck" data-id="${a.id}" title="Select for transfer"><span class="ci">${ic(catIcon(a.category))}</span><div class="meta" data-act="open-asset" data-id="${a.id}" title="Open asset"><b>${esc(a.category)} <span class="tag">${esc(a.tag)}</span></b><small>${esc(a.model || "—")}</small></div>${badge(a.status)}<button class="ibtn" title="Return to stock" data-act="ret-user" data-id="${a.id}">${ic("undo")}</button></div>${specTiles(a)}${sub.length ? `<div class="ac-sub">${sub.map(([k, v]) => `<span><small>${k}</small> ${esc(v)}</span>`).join("")}</div>` : ""}</div>`;
  }).join("");
  const comp = u.assets.filter(a => ["Desktop", "Laptop", "Mac"].includes(a.category)).length;
  const since = u.assets.map(a => a.assigned_date).filter(Boolean).sort()[0] || "";
  const kv = [["Employee ID", u.emp_code], ["Department", u.department], ["Designation", u.designation], ["Location", u.location], ["Email", u.email ? `<a href="mailto:${esc(u.email)}">${esc(u.email)}</a>` : ""], ["Phone", u.phone ? `<a href="tel:${esc(u.phone)}">${esc(u.phone)}</a>` : ""], ["Added", (u.created || "").slice(0, 10)]].map(([k, v]) => `<dt>${k}</dt><dd>${v ? (k === "Email" || k === "Phone" ? v : esc(v)) : "—"}</dd>`).join("");
  openDrawer(`<div class="dr-head">${avatar(u.name)}<div><h2>${esc(u.name)}</h2><p>${esc(u.designation || "—")} · ${esc(u.department || "No department")}</p></div></div>
  ${badge(u.status)}
  <div class="dr-acts"><button class="btn primary sm" data-act="issue-to" data-id="${id}">${ic("plus")} Issue asset</button><button class="btn sm" data-act="print-user" data-id="${id}">${ic("print")} Issuance form</button>${u.assets.length ? `<button class="btn sm" id="tr-btn" data-act="transfer-all" data-id="${id}">${ic("userplus")} Transfer all</button>` : ""}<button class="btn sm" data-act="edit-user" data-id="${id}">${ic("edit")} Edit</button><button class="btn sm danger" data-act="del-user" data-id="${id}">${ic("trash")} Delete</button></div>
  <div class="u-stats"><div><b>${u.assets.length}</b><small>Items held</small></div><div><b>${comp}</b><small>Computers</small></div><div><b>${esc(since || "—")}</b><small>Holding since</small></div></div>
  <dl class="kv">${kv}</dl>
  <div class="dr-sec">Equipment held (${u.assets.length})</div>${lines || '<div class="empty" style="padding:26px">No equipment issued yet.</div>'}
  <div class="dr-sec">Recent activity</div><div class="timeline">${hist.map(h => `<div class="t"><b>${esc(h.action)}</b> — ${esc(h.detail)}<br><small>${ago(h.ts)} · ${esc(fmtStamp(h.ts))}</small></div>`).join("") || "<small>No activity yet</small>"}</div>`);
  window._user = u;
  $$(".ac-ck").forEach(c => c.onchange = () => { const n = $$(".ac-ck:checked").length, b = $("#tr-btn"); if (b) b.innerHTML = `${ic("userplus")} ${n ? `Transfer ${n} selected` : "Transfer all"}`; });
}
async function transferEquipment(fromId, ids) {
  const [u, emps] = [await api("GET", "employees/" + fromId), await loadEmps()];
  const list = ids && ids.length ? u.assets.filter(a => ids.includes(a.id)) : u.assets;
  if (!list.length) return toast("Nothing to transfer", "err");
  const summary = list.map(a => `${a.category} ${a.tag}`).join(", ");
  openForm(`Transfer ${list.length} item${list.length > 1 ? "s" : ""} from ${u.name}`, `${summary}. They go straight to the new employee and are not returned to stock.`,
    [{ k: "to", label: "Transfer to", type: "select", search: 1, full: 1, req: 1, options: emps.filter(e => e.status === "Active" && e.id !== fromId).map(e => ({ v: e.id, l: `${e.name}${e.emp_code ? " (" + e.emp_code + ")" : ""} · ${e.department || "No dept"}` })) }], {},
    async d => { const r = await api("POST", `employees/${fromId}/transfer`, { to: +d.to, asset_ids: list.map(a => a.id) }); toast(`${r.n} item(s) moved to ${r.to}`); usel.clear(); await refresh(true); if ($("#drawer-wrap.open")) openUser(fromId); }, "Transfer");
}
async function openAsset(id) {
  drawerRef = ["asset", id];
  const [a, hist] = [await api("GET", "assets/" + id), await api("GET", `log?asset_id=${id}&limit=50`)];
  const kv = [["Category", a.category], ["Model", a.model], ["Serial", a.serial], ["MAC", a.mac], ["CPU", a.cpu], ...(() => { const s = splitSpec(a.ram_storage); return s.ram || s.rom ? [["RAM", s.ram], ["ROM / Storage", s.rom]] : [["Storage + Memory", a.ram_storage]]; })(), ["Display", a.display], ["Ownership", a.ownership], ["Location", a.employee_id ? (a.location || "") : "In stock (not issued)"], ["Purchased", a.purchase_date], ["Warranty until", a.warranty_until], ["Issued on", a.assigned_date], ["Notes", a.notes]].filter(x => x[1]).map(([k, v]) => `<dt>${k}</dt><dd>${esc(v)}</dd>`).join("");
  openDrawer(`<div class="dr-head"><span class="avatar" style="background:var(--grad);width:54px;height:54px">${ic(catIcon(a.category), 24)}</span><div><h2>${esc(a.tag)}</h2><p>${esc(a.model || a.category)}</p></div></div>
  ${badge(a.status)} ${a.employee_name ? `<a style="cursor:pointer;color:var(--brand);margin-left:8px" data-act="open-user" data-id="${a.employee_id}">→ ${esc(a.employee_name)}</a>` : ""}
  <div class="dr-acts"><button class="btn primary sm" data-act="assign" data-id="${id}">${ic("userplus")} ${a.employee_id ? "Transfer" : "Issue"}</button>${a.employee_id ? `<button class="btn sm" data-act="ret-asset" data-id="${id}">${ic("undo")} Return</button>` : ""}<button class="btn sm" data-act="edit-asset" data-id="${id}">${ic("edit")} Edit</button><button class="btn sm danger" data-act="del-asset" data-id="${id}">${ic("trash")} Delete</button></div>
  <dl class="kv">${kv}</dl><div class="dr-sec">History</div><div class="timeline">${hist.map(h => `<div class="t"><b>${esc(h.action)}</b> — ${esc(h.detail)}<br><small>${ago(h.ts)} · ${esc(fmtStamp(h.ts))}</small></div>`).join("") || "<small>No history</small>"}</div>`);
  window._asset = a;
}
function printUser(u) {
  const rows = u.assets.map(a => `<tr><td>${esc(a.tag)}</td><td>${esc(a.category)}</td><td>${esc(a.model)}</td><td>${esc(a.serial || a.mac)}</td><td>${esc(a.assigned_date)}</td></tr>`).join("");
  $("#print-area").innerHTML = `<div style="display:flex;align-items:center;gap:12px"><img src="/assets/logo.svg" width="46"><div><h1>IT Equipment Issuance Form</h1><div>MyInventory v${B.version} · ${new Date().toLocaleDateString()}</div></div></div>
  <table><tr><th>Name</th><td>${esc(u.name)}</td><th>Employee ID</th><td>${esc(u.emp_code)}</td></tr><tr><th>Designation</th><td>${esc(u.designation)}</td><th>Department</th><td>${esc(u.department || "")}</td></tr></table>
  <table><thead><tr><th>Asset tag</th><th>Type</th><th>Model</th><th>Serial / MAC</th><th>Issued on</th></tr></thead><tbody>${rows || '<tr><td colspan="5">No equipment</td></tr>'}</tbody></table>
  <p>I acknowledge receipt of the above equipment in good working condition and agree to use it responsibly and return it on request or when I leave the company.</p>
  <div class="sign"><div>Employee signature</div><div>IT Department</div><div>Date</div></div><div class="sign-foot">Created by Usama Bhatti · UB Labs</div>`;
  setTimeout(() => window.print(), 100);
}

/* ============ views ============ */
const VIEWS = {};
const dot = (c, i) => `<span class="dot" style="background:${c}">${ic(i, 16)}</span>`;
const ACT_STYLE = a => /^(Undo|Redo)$/.test(a) ? ["#f59e0b", a === "Undo" ? "undo" : "redo"] : /delet/i.test(a) ? ["#ef4444", "trash"] : /Issued|Transfer/.test(a) ? ["#10b981", "userplus"] : /Return/.test(a) ? ["#3b82f6", "undo"] : /added/i.test(a) ? ["#6366f1", "plus"] : /Import/.test(a) ? ["#06b6d4", "upload"] : ["#8b5cf6", "edit"];

VIEWS.dashboard = async () => {
  const d = await api("GET", "dashboard"), v = $("#view"), h = new Date().getHours();
  const hello = h < 12 ? "Good morning" : h < 18 ? "Good afternoon" : "Good evening";
  const stats = [["Total assets", d.assets, "var(--brand)", "box", "assets", () => { AF.status = ""; AF.category = ""; AF.unassigned = false; }], ["Assigned", d.assigned, "#10b981", "check", "assets", () => { AF.status = "Assigned"; }], ["In stock", d.in_stock, "#3b82f6", "box", "assets", () => { AF.status = "In Stock"; }],
    ["In repair", d.repair, "#f59e0b", "settings", "assets", () => { AF.status = "Repair"; }], ["Users", d.users, "var(--mid)", "users", "users", () => { }], ["Departments", d.departments, "var(--brand2)", "building", "departments", () => { }]];
  const colors = { Assigned: "#10b981", "In Stock": "#3b82f6", Repair: "#f59e0b", Inactive: "#9ca3af", Retired: "#6b7280", Lost: "#ef4444" };
  const tot = d.by_status.reduce((s, x) => s + x.n, 0) || 1, R = 64, C = 2 * Math.PI * R; let off = 0;
  const segs = d.by_status.map(s => { const len = C * s.n / tot, o = `<circle cx="85" cy="85" r="${R}" stroke="${colors[s.name] || "#999"}" stroke-dasharray="0 ${C}" data-len="${len}" data-c="${C}" stroke-dashoffset="${-off}"/>`; off += len; return o; }).join("");
  const maxC = Math.max(1, ...d.by_category.map(x => x.n)), maxD = Math.max(1, ...d.by_department.map(x => x.n));
  const al = d.alerts, items = [];
  al.duplicate_macs.slice(0, 4).forEach(m => items.push(["#ef4444", "alert", "Duplicate MAC address", `${m.mac} → ${m.tags}`, `search:${m.mac}`]));
  al.inactive_holders.slice(0, 4).forEach(u => items.push(["#f59e0b", "former", `${u.name} has left`, `Still holds ${u.n} asset(s) — collect & return`, `user:${u.id}`]));
  al.warranty.slice(0, 4).forEach(a => items.push(["#8b5cf6", "shield", `Warranty ${a.warranty_until < new Date().toISOString().slice(0, 10) ? "expired" : "ending"}: ${a.tag}`, `${a.model || ""} · ${a.warranty_until}`, `asset:${a.id}`]));
  if (al.no_devices) items.push(["#3b82f6", "users", `${al.no_devices} active user(s) with no equipment`, "Click to review", "nodev"]);
  v.innerHTML = (d.assets === 0 ? `<div class="card hero">${logo(64)}<div><h2>Welcome to MyInventory</h2><p>Your inventory is empty. Import your existing Excel issuance sheet or start adding devices.</p></div><div class="acts"><button class="btn" data-act="import">${ic("upload")} Import Excel sheet</button><button class="btn" data-act="new-asset">${ic("plus")} Add first asset</button></div></div>`
    : `<div class="card hero"><div><h2>${hello} 👋</h2><p>${d.assigned} of ${d.assets} assets are issued to ${d.users} users across ${d.departments} departments.</p></div><div class="acts"><button class="btn" data-act="new-asset">${ic("plus")} Add asset</button><button class="btn" data-act="new-user">${ic("userplus")} Add user</button><button class="btn" data-act="export-issuance">${ic("download")} Export sheet</button></div></div>`) +
    `<div class="grid g6">${stats.map((s, i) => `<div class="card stat" data-act="stat" data-i="${i}" style="--c:${s[2]}"><div class="ico">${ic(s[3])}</div><div class="num" data-count="${s[1]}">0</div><div class="lbl">${s[0]}</div></div>`).join("")}</div>${locCard(d.locations)}
    <div class="grid g2" style="margin-top:16px"><div class="card"><h3>${ic("box")} Assets by category</h3>${d.by_category.map(c => `<div class="bar-row"><div class="nm">${ic(c.icon, 15)} ${esc(c.name)}</div><div class="bar"><i data-w="${100 * c.n / maxC}"></i><i class="b2" data-w="${100 * (c.n - c.assigned) / maxC}"></i></div><div class="v">${c.n}</div></div>`).join("") || '<div class="mute">No data yet</div>'}</div>
    <div class="card"><h3>${ic("activity")} Status overview</h3><div class="donut-wrap"><div class="donut"><svg width="170" height="170" viewBox="0 0 170 170"><circle cx="85" cy="85" r="${R}" stroke="var(--card2)"/>${segs}</svg><div class="mid"><b data-count="${d.assets}">0</b><span>assets</span></div></div><div class="legend" style="flex:1;min-width:150px">${d.by_status.map(s => `<div><i style="background:${colors[s.name] || "#999"}"></i>${esc(s.name)}<b>${s.n}</b></div>`).join("")}</div></div></div></div>
    <div class="grid g2" style="margin-top:16px"><div class="card"><h3>${ic("building")} Assets by department</h3>${d.by_department.map(c => `<div class="bar-row"><div class="nm" title="${esc(c.name)}">${esc(c.name)}</div><div class="bar"><i data-w="${100 * c.n / maxD}"></i></div><div class="v">${c.n}</div></div>`).join("") || '<div class="mute">No data yet</div>'}</div>
    <div class="card"><h3>${ic("alert")} Needs attention</h3>${items.map((x, i) => `<div class="alert-item" data-act="alert" data-t="${esc(x[4])}">${dot(x[0], x[1])}<div><b>${esc(x[2])}</b><small>${esc(x[3])}</small></div></div>`).join("") || `<div class="good">${ic("shield")} All clear — nothing needs attention.</div>`}</div></div>
    <div class="card" style="margin-top:16px"><h3>${ic("activity")} Recent activity${exactSwitch()}</h3><div class="feed" id="d-feed">${feedHtml(d.recent)}</div></div>`;
  window._stats = stats;
  if ($("#loc-chips")) $("#loc-chips").onclick = e => { const b = e.target.closest(".chip"); if (!b) return; LOC_CAT = b.dataset.cat; $("#loc-chips").innerHTML = locChips(d.locations, LOC_CAT); $("#loc-body").innerHTML = locBody(d.locations, LOC_CAT); };
  $("#act-exact").onchange = e => { setActExact(e.target.checked); $("#d-feed").innerHTML = feedHtml(d.recent); };
  $$("[data-count]", v).forEach(el => countUp(el, +el.dataset.count));
  requestAnimationFrame(() => setTimeout(() => { $$("[data-w]", v).forEach(el => el.style.width = el.dataset.w + "%"); $$("circle[data-len]", v).forEach(c => c.style.strokeDasharray = `${c.dataset.len} ${c.dataset.c}`); }, 120));
};

VIEWS.issuance = async (re) => {
  const v = $("#view"); v.innerHTML = `<div class="toolbar"><div class="search">${ic("search")}<input id="i-q" placeholder="Search name, model, MAC, department…" value="${esc(IF.q)}"></div>
   <select id="i-dep"><option value="">All departments</option>${B.departments.map(d => `<option ${IF.department === d.name ? "selected" : ""}>${esc(d.name)}</option>`).join("")}</select>
   <select id="i-dev"><option value="">All devices</option>${["Desktop", "Laptop", "Mac"].map(x => `<option ${IF.device === x ? "selected" : ""}>${x}</option>`).join("")}</select>
   <select id="i-st"><option value="">All status</option>${[...B.statuses, "No device"].map(x => `<option ${IF.status === x ? "selected" : ""}>${x}</option>`).join("")}</select>
   <label class="switch"><input type="checkbox" id="i-grp" ${SORT.iss.group ? "checked" : ""}><i></i> Group by department</label><span class="sp"></span><span class="mute" id="i-cnt"></span><button class="btn" data-act="export-issuance">${ic("download")} Export Excel</button></div><div class="card tbl-card"><div class="tbl-scroll" id="i-tbl"></div></div>`;
  const draw = async () => {
    const qs = new URLSearchParams(Object.fromEntries(Object.entries(IF).filter(([, x]) => x))); DATA.iss = await api("GET", "issuance?" + qs); renderI();
  };
  const renderI = () => {
    const gr = SORT.iss.group; let rows = DATA.iss;
    if (gr) { const m = new Map(); rows.forEach(r => { if (!m.has(r.department)) m.set(r.department, []); m.get(r.department).push(r); }); rows = [...m.values()].flatMap(a => sortRows(a, "iss", G.iss)); }
    else rows = sortRows(rows, "iss", G.iss);
    $("#i-cnt").textContent = rows.length + " rows";
    if (!rows.length) { $("#i-tbl").innerHTML = emptyState("No matching records", "Try different filters, or import your Excel sheet from Settings."); return; }
    let last = null, i = 0, out = "";
    for (const r of rows) {
      if (gr && r.department !== last) { last = r.department; out += `<tr class="banner"><td colspan="16">${esc(last)}</td></tr>`; }
      const yn = x => x === "Yes" ? '<span class="badge b-Yes">Yes</span>' : '<span class="mute">—</span>';
      out += `<tr data-act="open-user" data-id="${r.employee_id}" style="--i:${i}"><td class="num">${++i}</td><td class="nw mute">${esc(r.emp_code)}</td><td><div class="who">${avatar(r.name)}<div><b>${esc(r.name)}</b><small>${esc(r.designation)}</small></div></div></td><td><span class="ci">${r.device ? ic(catIcon(r.device)) + esc(r.device) : '<span class="mute">—</span>'}</span>${r.ownership === "Personal" ? ' <small class="mute">(personal)</small>' : ""}</td><td class="nw">${r.tag ? `<span class="tag">${esc(r.tag)}</span>` : ""}</td><td class="wrap">${esc(r.model)}</td><td class="mono nw">${esc(r.mac)}</td><td class="wrap">${esc(r.cpu)}</td><td class="wrap">${esc(r.ram_storage)}</td><td>${esc(r.display)}</td><td class="wrap">${esc(r.kb_mouse)}</td><td>${yn(r.mousepad)}</td><td>${yn(r.laptop_bag)}</td><td>${yn(r.headphones)}</td><td>${esc(r.usb_hdd)}</td><td>${badge(r.status)}</td></tr>`;
    }
    $("#i-tbl").innerHTML = `<table><thead><tr><th class="num">#</th>${th("iss", "emp_code", "Emp ID")}${th("iss", "name", "User")}${th("iss", "device", "Device")}${th("iss", "tag", "Tag")}${th("iss", "model", "Model")}${th("iss", "mac", "MAC")}${th("iss", "cpu", "CPU")}${th("iss", "ram_storage", "Storage + Memory")}${th("iss", "display", "Display")}${th("iss", "kb_mouse", "Keyboard / Mouse")}${th("iss", "mousepad", "Pad")}${th("iss", "laptop_bag", "Laptop bag")}${th("iss", "headphones", "Headset")}${th("iss", "usb_hdd", "USB/HDD")}${th("iss", "status", "Status")}</tr></thead><tbody>${out}</tbody></table>`;
  };
  RENDER.iss = renderI; $("#i-grp").onchange = e => { SORT.iss.group = e.target.checked; renderI(); };
  $("#i-q").oninput = debounce(e => { IF.q = e.target.value; draw(); }); $("#i-dep").onchange = e => { IF.department = e.target.value; draw(); };
  $("#i-dev").onchange = e => { IF.device = e.target.value; draw(); }; $("#i-st").onchange = e => { IF.status = e.target.value; draw(); };
  await draw();
};
const emptyState = (t, s) => `<div class="empty">${logo(76)}<h3>${t}</h3>${s}</div>`;

VIEWS.assets = async () => {
  const v = $("#view"); const cats = B.categories.filter(c => c.assets > 0);
  const LS = await api("GET", "locations"), lsum = k => LS.rows.filter(r => r.kind === k).reduce((s, r) => s + r.total, 0), lrows = LS.rows.filter(r => r.kind === "location");
  const locOpts = () => `<option value="">All locations</option><option value="__head" ${AF.location === "__head" ? "selected" : ""}>Head office (${lsum("head")})</option><option value="__other" ${AF.location === "__other" ? "selected" : ""}>Other locations (${lsum("location")})</option>${lrows.length ? `<optgroup label="Each location">${lrows.map(r => `<option value="${esc(r.key)}" ${AF.location === r.key ? "selected" : ""}>${esc(r.name)} (${r.total})</option>`).join("")}</optgroup>` : ""}<option value="__none" ${AF.location === "__none" ? "selected" : ""}>No location set (${lsum("none")})</option><option value="__stock" ${AF.location === "__stock" ? "selected" : ""}>In stock, not issued (${lsum("stock")})</option>${AF.location && !["__head", "__other", "__none", "__stock"].includes(AF.location) && !lrows.some(r => r.key === AF.location) ? `<option value="${esc(AF.location)}" selected>${esc(AF.location)}</option>` : ""}`;
  v.innerHTML = `<div class="toolbar"><div class="search">${ic("search")}<input id="a-q" placeholder="Search tag, model, serial, MAC, user…" value="${esc(AF.q)}"></div>
   <select id="a-st"><option value="">All status</option>${B.statuses.map(s => `<option ${AF.status === s ? "selected" : ""}>${s}</option>`).join("")}</select>
   <select id="a-loc" title="Where the item is: the location of the person it is issued to">${locOpts()}</select>
   <label class="switch"><input type="checkbox" id="a-un" ${AF.unassigned ? "checked" : ""}><i></i> Unassigned only</label><span class="sp"></span><span class="mute" id="a-cnt"></span>
   <button class="btn" data-act="export-assets">${ic("download")} Export</button><button class="btn primary" data-act="new-asset">${ic("plus")} Add asset</button></div>
   <div class="chips" id="a-chips"><button class="chip ${AF.category ? "" : "on"}" data-cat="">All <small>${B.counts.assets}</small></button>${cats.map(c => `<button class="chip ${AF.category === c.name ? "on" : ""}" data-cat="${esc(c.name)}">${ic(c.icon, 15)} ${esc(c.name)} <small>${c.assets}</small></button>`).join("")}</div>
   <div id="a-bulk"></div><div class="card tbl-card"><div class="tbl-scroll" id="a-tbl"></div></div>`;
  const draw = async () => {
    const qs = new URLSearchParams({ q: AF.q, category: AF.category, status: AF.status, location: AF.location, unassigned: AF.unassigned ? "1" : "" }); [...qs.keys()].forEach(k => !qs.get(k) && qs.delete(k));
    lastAssets = await api("GET", "assets?" + qs); sel.clear(); bulk(); renderA();
  };
  const renderA = () => {
    const rows = sortRows(lastAssets, "assets", G.assets); $("#a-cnt").textContent = rows.length + " assets";
    if (!rows.length) { $("#a-tbl").innerHTML = emptyState("No assets found", "Adjust the filters or add a new asset."); return; }
    $("#a-tbl").innerHTML = `<table><thead><tr><th style="width:34px"><input type="checkbox" id="a-all" title="Select all" ${rows.length && rows.every(r => sel.has(r.id)) ? "checked" : ""}></th><th class="num">#</th>${th("assets", "tag", "Tag")}${th("assets", "category", "Category")}${th("assets", "model", "Model")}${th("assets", "specs", "Specs")}${th("assets", "mac", "MAC")}${th("assets", "status", "Status")}${th("assets", "employee_name", "Assigned to")}${th("assets", "location", "Location")}${th("assets", "warranty_until", "Warranty")}<th></th></tr></thead><tbody>${rows.map((a, i) => `<tr data-act="open-asset" data-id="${a.id}" style="--i:${i}"><td data-stop><input type="checkbox" class="a-ck" data-id="${a.id}" ${sel.has(a.id) ? "checked" : ""}></td><td class="num">${i + 1}</td><td><span class="tag">${esc(a.tag)}</span></td><td><span class="ci">${ic(a.icon)}${esc(a.category)}</span></td><td class="wrap">${esc(a.model)}</td><td class="wrap mute">${esc([a.cpu.replace(/Intel\s*\(R\)\s*Core\s*™?\s*/i, ""), a.ram_storage].filter(Boolean).join(" · "))}</td><td class="mono nw">${esc(a.mac)}</td><td>${badge(a.status)}</td><td class="nw">${a.employee_name ? `<div class="who">${avatar(a.employee_name)}<div><b>${esc(a.employee_name)}</b><small>${esc(a.department || "")}</small></div></div>` : '<span class="mute">—</span>'}</td><td class="nw">${a.employee_id ? (a.location ? esc(a.location) : '<span class="mute">—</span>') : '<span class="mute">In stock</span>'}</td><td class="nw mute">${dateFmt(a.warranty_until)}</td><td class="nw" data-stop><button class="ibtn" title="Edit" data-act="edit-asset" data-id="${a.id}">${ic("edit")}</button><button class="ibtn del" title="Delete" data-act="del-asset" data-id="${a.id}">${ic("trash")}</button></td></tr>`).join("")}</tbody></table>`;
    $("#a-all").onchange = e => { $$(".a-ck").forEach(c => { c.checked = e.target.checked; e.target.checked ? sel.add(+c.dataset.id) : sel.delete(+c.dataset.id); }); bulk(); };
    $$(".a-ck").forEach(c => c.onchange = () => { c.checked ? sel.add(+c.dataset.id) : sel.delete(+c.dataset.id); bulk(); });
  };
  window._drawAssets = draw; RENDER.assets = renderA;
  $("#a-q").oninput = debounce(e => { AF.q = e.target.value; draw(); }); $("#a-st").onchange = e => { AF.status = e.target.value; draw(); }; $("#a-loc").onchange = e => { AF.location = e.target.value; draw(); };
  $("#a-un").onchange = e => { AF.unassigned = e.target.checked; draw(); };
  $("#a-chips").onclick = e => { const b = e.target.closest(".chip"); if (!b) return; AF.category = b.dataset.cat; $$(".chip").forEach(x => x.classList.toggle("on", x === b)); draw(); };
  await draw();
};
function bulk() {
  const el = $("#a-bulk"); if (!el) return;
  el.innerHTML = sel.size ? `<div class="bulk"><b>${sel.size} selected</b><span style="flex:1"></span><select id="b-st"><option value="">Set status…</option>${B.statuses.map(s => `<option>${s}</option>`).join("")}</select><button class="btn sm" data-act="bulk-export">${ic("download")} Export</button><button class="btn sm" data-act="bulk-return">${ic("undo")} Return to stock</button><button class="btn sm" data-act="bulk-del">${ic("trash")} Delete</button></div>` : "";
  const s = $("#b-st"); if (s) s.onchange = async () => { if (!s.value) return; await api("POST", "bulk", { action: "status", ids: [...sel], status: s.value }); toast("Status updated"); await refresh(true); };
}

VIEWS.users = () => usersView("Active");
VIEWS.former = () => usersView("Inactive");
async function usersView(MODE) {
  const v = $("#view"), FORMER = MODE === "Inactive";
  v.innerHTML = `<div class="toolbar"><div class="search">${ic("search")}<input id="u-q" placeholder="${FORMER ? "Search former users…" : "Search name, ID, designation, site…"}" value="${esc(UF.q)}"></div>
   <select id="u-dep"><option value="">All departments</option>${B.departments.map(d => `<option ${UF.department === d.name ? "selected" : ""}>${esc(d.name)}</option>`).join("")}</select>
   ${FORMER ? `<label class="switch"><input type="checkbox" id="u-em" ${UF.holding ? "checked" : ""}><i></i> Still holding equipment</label>` : `<label class="switch"><input type="checkbox" id="u-em" ${UF.empty ? "checked" : ""}><i></i> No equipment</label>`}<label class="switch"><input type="checkbox" id="u-grp" ${SORT.users.group ? "checked" : ""}><i></i> Group by department</label><span class="sp"></span><span class="mute" id="u-cnt"></span>
   <button class="btn" data-act="export-users">${ic("download")} Export</button>${FORMER ? "" : `<button class="btn primary" data-act="new-user">${ic("userplus")} Add user</button>`}</div><div id="u-dups"></div>${FORMER ? `<div class="note-bar">${ic("userx")}<span>Employees who have <b>left the company</b>. Their history is kept. Collect any equipment they still hold, or <b>Reinstate</b> them if they return.</span></div>` : ""}<div id="u-bulk"></div><div class="card tbl-card"><div class="tbl-scroll" id="u-tbl"></div></div>`;
  const draw = async () => {
    const qs = new URLSearchParams({ q: UF.q, department: UF.department, status: MODE }); [...qs.keys()].forEach(k => !qs.get(k) && qs.delete(k));
    let rows = await api("GET", "employees?" + qs); if (!FORMER && UF.empty) rows = rows.filter(u => !u.asset_count); if (FORMER && UF.holding) rows = rows.filter(u => u.asset_count); DATA.users = rows; usel.clear(); ubulk(); renderU();
  };
  const renderU = () => {
    const gr = SORT.users.group, dk = u => u.department || "No department"; let rows = DATA.users;
    if (gr) {                                                    // departments A-Z (users without one last); the chosen sort applies inside each group
      const m = new Map(); rows.forEach(r => { if (!m.has(dk(r))) m.set(dk(r), []); m.get(dk(r)).push(r); });
      rows = [...m.keys()].sort((a, b) => (a === "No department") - (b === "No department") || coll.compare(a, b)).flatMap(k => sortRows(m.get(k), "users", G.users));
    } else rows = sortRows(rows, "users", G.users);
    $("#u-cnt").textContent = rows.length + " users";
    const cnt = new Map(); if (gr) rows.forEach(r => cnt.set(dk(r), (cnt.get(dk(r)) || 0) + 1)); let last = null;
    const banner = u => { if (!gr || dk(u) === last) return ""; last = dk(u); const n = cnt.get(last); return `<tr class="banner"><td colspan="9">${esc(last)} <span class="mute" style="font-weight:500">· ${n} user${n === 1 ? "" : "s"}</span></td></tr>`; };
    if (!rows.length) { $("#u-tbl").innerHTML = (FORMER ? emptyState("No former users", "Anyone you mark as left will appear here.") : emptyState("No users found", "Add a user or change the filters.")); return; }
    $("#u-tbl").innerHTML = `<table><thead><tr><th style="width:34px"><input type="checkbox" id="u-all" title="Select all ${rows.length}" ${rows.length && rows.every(r => usel.has(r.id)) ? "checked" : ""}></th><th class="num">#</th>${th("users", "name", "User")}${th("users", "emp_code", "Emp ID")}${th("users", "department", "Department")}${th("users", "location", "Location")}${th("users", "asset_count", "Equipment")}${th("users", "status", "Status")}<th></th></tr></thead><tbody>${rows.map((u, i) => banner(u) + `<tr data-act="open-user" data-id="${u.id}" style="--i:${i}"><td data-stop><input type="checkbox" class="u-ck" data-id="${u.id}" ${usel.has(u.id) ? "checked" : ""}></td><td class="num">${i + 1}</td><td><div class="who">${avatar(u.name)}<div><b>${esc(u.name)}</b><small>${esc(u.designation)}</small></div></div></td><td class="mute">${esc(u.emp_code)}</td><td>${esc(u.department || "—")}</td><td>${esc(u.location || "—")}</td><td><span class="tag">${u.asset_count} item${u.asset_count === 1 ? "" : "s"}</span></td><td>${FORMER && u.asset_count ? `<span class="badge b-Repair" title="Still holds equipment">Holds ${u.asset_count}</span>` : badge(u.status)}</td><td class="nw" data-stop>${FORMER && u.asset_count ? `<button class="ibtn" title="Transfer all equipment to another employee" data-act="u-transfer" data-id="${u.id}">${ic("userplus")}</button>` : ""}${FORMER ? `<button class="ibtn" title="Reinstate (back to Users)" data-act="u-rejoin" data-id="${u.id}">${ic("undo")}</button>` : `<button class="ibtn" title="Mark as left company" data-act="u-left" data-id="${u.id}">${ic("userx")}</button>`}<button class="ibtn" title="Edit" data-act="edit-user" data-id="${u.id}">${ic("edit")}</button><button class="ibtn del" title="Delete" data-act="del-user" data-id="${u.id}">${ic("trash")}</button></td></tr>`).join("")}</tbody></table>`;
    const all = $("#u-all"); all.indeterminate = !all.checked && rows.some(r => usel.has(r.id));
    all.onchange = e => { rows.forEach(r => e.target.checked ? usel.add(r.id) : usel.delete(r.id)); $$(".u-ck").forEach(c => c.checked = e.target.checked); ubulk(); };
    let lastI = -1; $$(".u-ck").forEach((c, i) => c.onclick = e => { if (e.shiftKey && lastI > -1) { const [a, b] = [Math.min(lastI, i), Math.max(lastI, i)]; $$(".u-ck").slice(a, b + 1).forEach(x => { x.checked = c.checked; c.checked ? usel.add(+x.dataset.id) : usel.delete(+x.dataset.id); }); } else c.checked ? usel.add(+c.dataset.id) : usel.delete(+c.dataset.id); lastI = i; ubulk(); });
  };
  RENDER.users = renderU;
  $("#u-q").oninput = debounce(e => { UF.q = e.target.value; draw(); }); $("#u-dep").onchange = e => { UF.department = e.target.value; draw(); }; $("#u-em").onchange = e => { UF[FORMER ? "holding" : "empty"] = e.target.checked; draw(); }; $("#u-grp").onchange = e => { SORT.users.group = e.target.checked; renderU(); };
  window.__umode = MODE;
  await draw(); if (!FORMER) dupNote();
}

function ubulk() {
  const el = $("#u-bulk"); if (!el) return; const n = usel.size;
  const all = $("#u-all"); if (all) { const rows = DATA.users || []; all.checked = !!rows.length && rows.every(r => usel.has(r.id)); all.indeterminate = !all.checked && rows.some(r => usel.has(r.id)); }
  el.innerHTML = n ? `<div class="bulk"><b>${n} selected</b><button class="btn sm" data-act="u-selall">Select all ${(DATA.users || []).length}</button><button class="btn sm" data-act="u-clear">Clear</button><span style="flex:1"></span>${window.__umode === "Inactive" ? `<button class="btn sm" data-act="u-reinstate">${ic("undo")} Reinstate</button>` : `<button class="btn sm" data-act="u-markleft">${ic("userx")} Mark as left</button>`}<select id="ub-dep"><option value="">Move to department…</option>${B.departments.map(d => `<option value="${d.id}">${esc(d.name)}</option>`).join("")}</select><button class="btn sm" data-act="u-export">${ic("download")} Export</button><button class="btn sm" data-act="u-del">${ic("trash")} Delete</button></div>` : "";
  const dp = $("#ub-dep");
  if (dp) dp.onchange = async () => { if (!dp.value) return; await api("POST", "bulk-users", { action: "department", ids: [...usel], department_id: dp.value }); toast(n + " user(s) moved"); await refresh(true); };
}

VIEWS.departments = async () => {
  const v = $("#view"), tot = Math.max(1, ...B.departments.map(d => d.assets));
  v.innerHTML = `<div class="grid" style="grid-template-columns:repeat(auto-fill,minmax(260px,1fr))">${B.departments.map((d, i) => `<div class="card dept" style="--i:${i}" data-act="dept-users" data-name="${esc(d.name)}"><div class="acts"><button class="ibtn" data-act="edit-dept" data-id="${d.id}">${ic("edit")}</button><button class="ibtn del" data-act="del-dept" data-id="${d.id}">${ic("trash")}</button></div><h4>${esc(d.name)}</h4><div class="head">${d.head ? "Head: " + esc(d.head) : "&nbsp;"}</div><div class="nums"><div><b>${d.users}</b><span>users</span></div><div><b>${d.assets}</b><span>assets</span></div></div><div class="bar"><i data-w="${100 * d.assets / tot}"></i></div></div>`).join("")}
  <div class="card dept add" data-act="new-dept" style="--i:${B.departments.length}"><div style="text-align:center">${ic("plus", 30)}<div style="margin-top:6px;font-weight:600">Add department</div></div></div></div>`;
  setTimeout(() => $$("[data-w]", v).forEach(el => el.style.width = el.dataset.w + "%"), 150);
};

VIEWS.activity = async () => {
  const v = $("#view"), rows = await api("GET", "log?limit=400");
  v.innerHTML = `<div class="toolbar"><div class="search">${ic("search")}<input id="l-q" placeholder="Filter activity…"></div><span class="sp"></span>${exactSwitch()}<span class="mute">${rows.length} most recent events</span></div><div class="card feed" id="l-list"></div>`;
  const draw = q => { const f = rows.filter(r => (r.action + " " + r.detail).toLowerCase().includes(q.toLowerCase())); $("#l-list").innerHTML = f.map((r, i) => { const [c, ico] = ACT_STYLE(r.action); return `<div class="it" style="animation:rowIn .35s var(--ease) both;animation-delay:${Math.min(i, 20) * 20}ms">${dot(c, ico)}<div><b>${esc(r.action)}</b><br><span class="mute">${esc(r.detail)}</span></div>${whenHtml(r.ts)}</div>`; }).join("") || emptyState("No activity", ""); };
  $("#l-q").oninput = debounce(e => draw(e.target.value)); draw("");
  $("#act-exact").onchange = e => { setActExact(e.target.checked); draw($("#l-q").value); };
};

VIEWS.settings = async () => {
  const v = $("#view"), dark = document.documentElement.dataset.theme === "dark";
  v.innerHTML = `<div class="grid g2"><div class="card"><h3>${ic("box")} Equipment categories</h3>${B.categories.map(c => `<div class="set-row"><span class="ci">${ic(c.icon)}</span><div class="grow"><b>${esc(c.name)}</b><small>Prefix ${esc(c.prefix)} · ${c.assets} asset(s)</small></div><button class="ibtn" data-act="edit-cat" data-id="${c.id}">${ic("edit")}</button><button class="ibtn del" data-act="del-cat" data-id="${c.id}">${ic("trash")}</button></div>`).join("")}<div style="margin-top:12px"><button class="btn primary sm" data-act="new-cat">${ic("plus")} Add category</button></div></div>
  <div style="display:grid;gap:16px;align-content:start"><div class="card"><h3>${ic("palette")} Appearance</h3><div class="set-row"><div class="grow"><b>Colours &amp; theme</b><small>Presets, custom colours, dark mode</small></div><button class="btn sm primary" data-go="appearance">${ic("palette")} Customise</button></div></div>
  <div class="card"><h3>${ic("download")} Import / Export</h3><div class="set-row"><div class="grow"><b>Import Excel sheet</b><small>Reads the Device Issuance Master Sheet layout (adds to existing data)</small></div><button class="btn sm" data-act="import">${ic("upload")} Import</button></div>
  <div class="set-row"><div class="grow"><b>Issuance master sheet</b><small>Excel with one row per user device</small></div><button class="btn sm" data-act="export-issuance">${ic("download")} Excel</button></div>
  <div class="set-row"><div class="grow"><b>All assets</b></div><button class="btn sm" data-act="export-assets">${ic("download")} Excel</button></div><div class="set-row"><div class="grow"><b>All users</b></div><button class="btn sm" data-act="export-users">${ic("download")} Excel</button></div></div>
  <div class="card"><h3>${ic("shield")} About</h3><div class="about">${logo(56)}<div><b style="font-size:17px">MyInventory</b> <span class="badge b-In-Stock">v${B.version}</span><p>Created by <b>Usama Bhatti</b></p><p>by <b>UB Labs</b></p><p><a class="gh-link" data-act="github" href="${GITHUB}" title="Open on GitHub">${GH_ICON} github.com/usamabhatti7</a></p><p style="margin-top:10px"><button class="btn sm" data-act="check-update">${ic("refresh")} Check for updates</button></p></div></div></div>
  <div class="card"><h3>${ic("shield")} Backup & data</h3><div class="set-row"><div class="grow"><b>Find duplicate users</b><small>Lists people entered twice and merges them, keeping their equipment</small></div><button class="btn sm" data-act="find-dups">${ic("users")} Review</button></div>
  <div class="set-row"><div class="grow"><b>Fix combined keyboard + mouse items</b><small>Splits entries like “Dell Keyboard Logitech Mouse” into separate assets</small></div><button class="btn sm" data-act="fix-periph">${ic("check")} Fix</button></div>
  <div class="set-row"><div class="grow"><b>Backup database</b><small>Download a copy of all your data</small></div><button class="btn sm" data-act="backup">${ic("download")} Backup</button></div>
  <div class="set-row"><div class="grow"><b>Restore from backup</b><small>Replaces everything with the backup file</small></div><button class="btn sm" data-act="restore">${ic("upload")} Restore</button></div>
  <div class="set-row"><div class="grow"><b>Erase all data</b><small>Removes users, departments and assets</small></div><button class="btn sm danger" data-act="reset">${ic("trash")} Erase</button></div></div></div></div>`;
};


/* ============ theme engine (v1.2) ============ */
const DEF_ACC = { brand: "#4f46e5", mid: "#7c3aed", brand2: "#06b6d4", side1: "#15173f", side2: "#0d0f26" };
const DEF_SURF = { light: { bg: "#f4f5fb", card: "#ffffff", text: "#171a30" }, dark: { bg: "#0c0e1d", card: "#15182f", text: "#e8eaff" } };
const PRESETS = [
  { id: "indigo", name: "Indigo", acc: { ...DEF_ACC } },
  { id: "ocean", name: "Ocean", acc: { brand: "#0284c7", mid: "#2563eb", brand2: "#14b8a6", side1: "#0b2a4a", side2: "#06152a" } },
  { id: "emerald", name: "Emerald", acc: { brand: "#059669", mid: "#10b981", brand2: "#84cc16", side1: "#0f3a2e", side2: "#071f19" } },
  { id: "sunset", name: "Sunset", acc: { brand: "#ea580c", mid: "#dc2626", brand2: "#f59e0b", side1: "#3a1d12", side2: "#1c0e0a" } },
  { id: "rose", name: "Rose", acc: { brand: "#db2777", mid: "#c026d3", brand2: "#fb7185", side1: "#3b1030", side2: "#1d0818" } },
  { id: "midnight", name: "Midnight", acc: { brand: "#8b5cf6", mid: "#6366f1", brand2: "#22d3ee", side1: "#0b1026", side2: "#05070f" } },
  { id: "graphite", name: "Graphite", acc: { brand: "#475569", mid: "#334155", brand2: "#0ea5e9", side1: "#1f2937", side2: "#0b1220" } },
  { id: "snow", name: "Snow", acc: { brand: "#4f46e5", mid: "#6366f1", brand2: "#06b6d4", side1: "#ffffff", side2: "#eceffb" } },
];
const defaultTH = () => ({ mode: "auto", preset: "indigo", acc: { ...DEF_ACC }, surf: { light: {}, dark: {} }, radius: 14, anim: true });
let TH = defaultTH(), THEME_LOADED = false;
const HEX = /^#[0-9a-fA-F]{6}$/;
const lum = h => { const [r, g, b] = [1, 3, 5].map(i => { let v = parseInt(h.substr(i, 2), 16) / 255; return v <= .03928 ? v / 12.92 : Math.pow((v + .055) / 1.055, 2.4); }); return .2126 * r + .7152 * g + .0722 * b; };
const effMode = () => TH.mode === "auto" ? (matchMedia("(prefers-color-scheme:dark)").matches ? "dark" : "light") : TH.mode;
function loadTheme(a) {
  TH = defaultTH();
  if (a && typeof a === "object") {
    if (["light", "dark", "auto"].includes(a.mode)) TH.mode = a.mode;
    TH.preset = typeof a.preset === "string" ? a.preset : "custom";
    for (const k in DEF_ACC) if (a.acc && HEX.test(a.acc[k])) TH.acc[k] = a.acc[k];
    for (const m of ["light", "dark"]) for (const k of ["bg", "card", "text"]) if (a.surf && a.surf[m] && HEX.test(a.surf[m][k])) TH.surf[m][k] = a.surf[m][k];
    if (+a.radius >= 4 && +a.radius <= 28) TH.radius = +a.radius;
    TH.anim = a.anim !== false;
  }
  applyTheme(false);
}
function applyTheme(animate) {
  const root = document.documentElement, st = root.style;
  if (animate) { root.classList.add("theme-anim"); clearTimeout(applyTheme.t); applyTheme.t = setTimeout(() => root.classList.remove("theme-anim"), 650); }
  const m = effMode(); root.dataset.theme = m;
  for (const k in DEF_ACC) st.setProperty("--" + k, TH.acc[k]);
  const sf = TH.surf[m] || {}; for (const k of ["bg", "card", "text"]) sf[k] ? st.setProperty("--" + k, sf[k]) : st.removeProperty("--" + k);
  st.setProperty("--r", TH.radius + "px");
  st.setProperty("--on-brand", (lum(TH.acc.brand) + lum(TH.acc.mid) + lum(TH.acc.brand2)) / 3 > .45 ? "#111827" : "#ffffff");
  const light = (lum(TH.acc.side1) + lum(TH.acc.side2)) / 2 > .45;
  st.setProperty("--side-fg", light ? "#2b2f55" : "#c9cdf5"); st.setProperty("--side-hi", light ? "#0f1230" : "#ffffff");
  root.classList.toggle("no-anim", !TH.anim);
  const b = $("#themebtn"); if (b) b.innerHTML = ic(m === "dark" ? "sun" : "moon");
}
const saveTheme = debounce(() => api("PUT", "settings", { appearance: TH }).catch(() => toast("Could not save theme", "err")), 350);
matchMedia("(prefers-color-scheme:dark)").addEventListener("change", () => { if (TH.mode === "auto") applyTheme(true); });

VIEWS.appearance = async () => {
  const v = $("#view"), m = effMode(), cur = (g, k) => g === "acc" ? TH.acc[k] : (TH.surf[m][k] || DEF_SURF[m][k]);
  const row = (g, k, label, sub) => `<div class="crow"><div><b>${label}</b><small>${sub}</small></div><input type="color" data-g="${g}" data-k="${k}" value="${cur(g, k)}"><input type="text" data-hex="${g}.${k}" value="${cur(g, k)}" maxlength="7" spellcheck="false"></div>`;
  const miniP = p => `<div class="mini" style="--pg:${m === "dark" ? "#14172e" : "#f4f5fb"}"><i style="background:linear-gradient(185deg,${p.acc.side1},${p.acc.side2})"></i><div><b style="width:80%;background:linear-gradient(90deg,${p.acc.brand},${p.acc.mid},${p.acc.brand2})"></b><b style="width:55%;background:${p.acc.brand};opacity:.55"></b><b style="width:68%;background:${p.acc.brand2};opacity:.4"></b></div></div>`;
  v.innerHTML = `<div class="grid g2">
  <div class="card"><h3>${ic("palette")} Colour themes</h3>
    <div class="sub-h" style="margin-top:0">Mode</div>
    <div class="seg" id="mode-seg">${[["light", "sun", "Light"], ["dark", "moon", "Dark"], ["auto", "settings", "Match Windows"]].map(([k, i, l]) => `<button data-mode="${k}" class="${TH.mode === k ? "on" : ""}">${ic(i, 16)} ${l}</button>`).join("")}</div>
    <div class="sub-h">Presets</div>
    <div class="presets">${PRESETS.map((p, i) => `<button class="preset ${TH.preset === p.id ? "on" : ""}" data-preset="${p.id}" style="--i:${i}">${miniP(p)}<span>${p.name}</span></button>`).join("")}</div>
    <div class="sub-h">Live preview</div>
    <div class="sample"><button class="btn primary">${ic("plus")} Primary</button><button class="btn">Secondary</button><span class="chip on">Chip</span><span class="badge b-Assigned">Assigned</span><span class="tag">LAP-0001</span><div class="bar" style="width:140px"><i style="width:70%"></i></div></div>
  </div>
  <div class="card"><h3>${ic("settings")} Fine-tune every colour</h3>
    <div class="sub-h" style="margin-top:0">Accent colours</div>
    ${row("acc", "brand", "Primary", "Buttons, links, highlights")}${row("acc", "mid", "Gradient middle", "Blends primary into highlight")}${row("acc", "brand2", "Highlight", "Gradient end, charts, accents")}
    <div class="sub-h">Sidebar</div>
    ${row("acc", "side1", "Sidebar top", "Gradient start")}${row("acc", "side2", "Sidebar bottom", "Gradient end")}
    <div class="sub-h">Surfaces <span style="text-transform:none;letter-spacing:0;font-weight:500">(${m} mode)</span></div>
    ${row("surf", "bg", "Page background", "Behind the cards")}${row("surf", "card", "Cards &amp; panels", "Tables, dialogs, forms")}${row("surf", "text", "Text", "Main text colour")}
    <div class="sub-h">Style</div>
    <div class="crow"><div><b>Corner roundness</b><small>Buttons, cards, dialogs</small></div><input type="range" id="th-r" min="4" max="28" value="${TH.radius}"><span id="th-rv" class="mute">${TH.radius}px</span></div>
    <div class="crow"><div><b>Animations</b><small>Turn off for a calmer, faster feel</small></div><label class="switch"><input type="checkbox" id="th-anim" ${TH.anim ? "checked" : ""}><i></i></label><span></span></div>
    <div style="margin-top:14px"><button class="btn danger sm" id="th-reset">${ic("refresh")} Reset to default theme</button></div>
  </div></div>`;
  const touch = anim => { TH.preset = "custom"; $$(".preset").forEach(x => x.classList.remove("on")); applyTheme(anim); saveTheme(); };
  const setCol = (g, k, val) => { if (g === "acc") TH.acc[k] = val; else TH.surf[m][k] = val; touch(false); };
  $$("#mode-seg button").forEach(b => b.onclick = () => { TH.mode = b.dataset.mode; applyTheme(true); saveTheme(); VIEWS.appearance(); });
  $$(".preset").forEach(b => b.onclick = () => { const p = PRESETS.find(x => x.id === b.dataset.preset); TH.preset = p.id; TH.acc = { ...p.acc }; applyTheme(true); saveTheme(); $$(".preset").forEach(x => x.classList.toggle("on", x === b)); $$("input[type=color]").forEach(i => { if (i.dataset.g === "acc") { i.value = TH.acc[i.dataset.k]; $(`[data-hex="acc.${i.dataset.k}"]`).value = TH.acc[i.dataset.k]; } }); });
  $$("input[type=color]").forEach(i => i.oninput = () => { $(`[data-hex="${i.dataset.g}.${i.dataset.k}"]`).value = i.value; setCol(i.dataset.g, i.dataset.k, i.value); });
  $$("input[data-hex]").forEach(i => i.onchange = () => { let val = i.value.trim(); if (!val.startsWith("#")) val = "#" + val; const [g, k] = i.dataset.hex.split("."); if (!HEX.test(val)) { i.value = cur(g, k); return toast("Use a colour like #4f46e5", "err"); } i.value = val; $(`input[type=color][data-g="${g}"][data-k="${k}"]`).value = val; setCol(g, k, val); });
  $("#th-r").oninput = e => { TH.radius = +e.target.value; $("#th-rv").textContent = TH.radius + "px"; applyTheme(false); saveTheme(); };
  $("#th-anim").onchange = e => { TH.anim = e.target.checked; applyTheme(false); saveTheme(); };
  $("#th-reset").onclick = () => { TH = defaultTH(); applyTheme(true); saveTheme(); VIEWS.appearance(); toast("Theme reset to default"); };
};

/* ============ actions ============ */
const A = {
  locgo: el => { AF.q = ""; AF.status = ""; AF.unassigned = false; AF.category = el.dataset.cat || ""; AF.location = el.dataset.loc || ""; go("assets"); },
  undo: () => stepHist("undo"), redo: () => stepHist("redo"),
  github: async (el, e) => { e.preventDefault(); try { await api("POST", "open-github"); } catch { window.open(GITHUB, "_blank", "noopener"); } },
  closemodal: closeModal, closedrawer: closeDrawer, closepalette: () => $("#palette-wrap").classList.remove("open"),
  palette: openPalette, theme: () => { TH.mode = effMode() === "dark" ? "light" : "dark"; applyTheme(true); saveTheme(); if (route === "appearance") VIEWS.appearance(); },
  newmenu: () => $("#newmenu").classList.toggle("open"),
  "new-asset": () => assetForm(), "new-user": () => userForm(), "new-dept": () => deptForm(), "new-cat": () => catForm(),
  "open-asset": (el) => openAsset(+el.dataset.id), "open-user": (el) => { openUser(+el.dataset.id); },
  "edit-asset": async el => { closeDrawer(); assetForm(await api("GET", "assets/" + el.dataset.id)); }, "del-asset": async el => deleteAsset(await api("GET", "assets/" + el.dataset.id)),
  "edit-user": async el => userForm(await api("GET", "employees/" + el.dataset.id)), "del-user": async el => deleteUser(await api("GET", "employees/" + el.dataset.id)),
  "edit-dept": el => deptForm(B.departments.find(d => d.id == el.dataset.id)), "del-dept": el => deleteDept(B.departments.find(d => d.id == el.dataset.id)),
  "edit-cat": el => catForm(B.categories.find(c => c.id == el.dataset.id)),
  "del-cat": async el => { const c = B.categories.find(x => x.id == el.dataset.id); if (await confirmBox({ title: "Delete category?", msg: `<b>${esc(c.name)}</b> will be removed.`, ok: "Delete", danger: 1 })) { await api("DELETE", "categories/" + c.id); toast("Category deleted"); await refresh(true); } },
  assign: el => assignForm(+el.dataset.id), "ret-asset": el => returnAsset(+el.dataset.id), "ret-user": el => returnAsset(+el.dataset.id, "user"),
  "issue-to": async el => { const u = window._user; const free = await api("GET", "assets?status=In%20Stock&unassigned=1"); if (!free.length) return toast("No assets in stock — add one first", "err");
    openForm(`Issue to ${u.name}`, `${free.length} item(s) available in stock.`, [{ k: "aid", label: "Asset", type: "select", search: 1, full: 1, req: 1, options: free.map(a => ({ v: a.id, l: `${a.tag} · ${a.category} · ${a.model || "—"}` })) }], {}, async d => { await api("POST", `assets/${d.aid}/assign`, { employee_id: u.id }); toast("Asset issued"); await refresh(true); openUser(u.id); }, "Issue"); },
  "print-user": () => printUser(window._user), "dept-users": el => { UF.department = el.dataset.name; UF.q = ""; UF.empty = false; go("users"); },
  stat: el => { const s = window._stats[+el.dataset.i]; AF.q = ""; AF.category = ""; AF.status = ""; AF.unassigned = false; AF.location = ""; s[5](); go(s[4]); },
  alert: async el => { const [t, id] = el.dataset.t.split(":"); if (t === "search") { AF.q = id + (el.dataset.t.split(":").slice(2).map(x => ":" + x).join("")); AF.status = ""; AF.category = ""; AF.location = ""; go("assets"); } else if (t === "user") openUser(+id); else if (t === "asset") openAsset(+id); else { UF.empty = true; UF.department = ""; UF.q = ""; go("users"); } },
  "find-dups": () => reviewDups(),
  "fix-periph": async () => {
    const p = await api("GET", "repair/peripherals");
    if (!p.count) return toast("Nothing to fix: no combined keyboard + mouse items found");
    const eg = p.items.slice(0, 5).map(x => `<b>${esc(x.tag)}</b>: ${esc(x.model)} → ${x.to.map(t => esc(t.model)).join(" + ")}`).join("<br>");
    const more = p.count > 5 ? `<br>…and ${p.count - 5} more` : "";
    if (!await confirmBox({ title: "Split combined items?", ok: "Split them", msg: `<b>${p.count}</b> item(s) hold a keyboard and a mouse in a single entry. Each will become separate assets (<b>${p.new_assets}</b> new), issued to the same user. You can undo this.<br><br>${eg}${more}` })) return;
    const r = await api("POST", "repair/peripherals"); await refresh(true);
    toast(`Split ${r.split} item(s) and created ${r.created} new asset(s)`);
  },
  "export-issuance": () => download("export/issuance", "MyInventory_Issuance_Master.xlsx"), "export-assets": () => download("export/assets", "MyInventory_Assets.xlsx"), "export-users": () => download("export/users", "MyInventory_Users.xlsx"),
  import: () => $("#file-import").click(), backup: () => download("backup", `MyInventory_backup_${new Date().toISOString().slice(0, 10)}.db`), restore: () => $("#file-restore").click(),
  reset: () => { openForm("Erase all data", "This permanently deletes every user, department and asset. Type RESET to confirm.", [{ k: "confirm", label: "Type RESET", full: 1, req: 1 }], {}, async d => { await api("POST", "reset", d); toast("All data erased"); await refresh(); }, "Erase everything"); },
  "u-markleft": async () => { const n = usel.size; if (!await confirmBox({ title: `Mark ${n} user(s) as left?`, msg: "They move to <b>Former Users</b>. Equipment they hold stays assigned until you collect it.", ok: "Mark as left" })) return; await api("POST", "bulk-users", { action: "status", ids: [...usel], status: "Inactive" }); toast(n + " moved to Former Users"); await refresh(true); },
  "u-reinstate": async () => { const n = usel.size; await api("POST", "bulk-users", { action: "status", ids: [...usel], status: "Active" }); toast(n + " reinstated"); await refresh(true); },
  "u-left": async el => { const u = DATA.users.find(x => x.id == el.dataset.id); if (!await confirmBox({ title: "Mark as left company?", msg: `<b>${esc(u.name)}</b> moves to <b>Former Users</b>.` + (u.asset_count ? `<br><br>They still hold <b>${u.asset_count}</b> item(s) — remember to collect them.` : ""), ok: "Mark as left" })) return; await api("POST", "bulk-users", { action: "status", ids: [u.id], status: "Inactive" }); toast(u.name + " moved to Former Users"); await refresh(true); },
  "u-rejoin": async el => { await api("POST", "bulk-users", { action: "status", ids: [+el.dataset.id], status: "Active" }); toast("User reinstated"); await refresh(true); },
  "check-update": async el => {
    const b = $$('[data-act="check-update"]'); b.forEach(x => x.classList.add("spin"));
    let r; try { r = await api("GET", "check-update"); } catch (e) { r = { error: e.message }; }
    if (r.error && r.reason) r = await browserUpdateCheck(r) || r;          // the app window often reaches GitHub when the app's own connection cannot
    b.forEach(x => x.classList.remove("spin"));
    if (r.error) {
      if (await confirmBox({ title: "Couldn't check for updates", msg: `${esc(r.error)}<br><br>You can still look for new versions on the releases page, which opens in your browser.`, ok: "Open releases page" })) { try { await api("POST", "open-url", { url: r.page }); } catch { window.open(r.page, "_blank", "noopener"); } }
      return;
    }
    if (r.up_to_date) { b.forEach(x => x.classList.remove("has-upd")); return toast(`You're up to date — v${r.current} is the latest.`); }
    b.forEach(x => x.classList.add("has-upd"));
    if (await confirmBox({ title: `Update available: v${r.latest}`, msg: `You have <b>v${r.current}</b>. ${r.published ? `Released ${esc(r.published)}.` : ""}<br><br>Download the new installer and run it — it upgrades in place and keeps your data.`, ok: "Download" })) { try { await api("POST", "open-url", { url: r.download }); } catch { window.open(r.download, "_blank", "noopener"); } }
  },
  "transfer-all": el => transferEquipment(+el.dataset.id, $$(".ac-ck:checked").map(c => +c.dataset.id)),
  "u-transfer": el => transferEquipment(+el.dataset.id),
  "u-selall": () => { (DATA.users || []).forEach(r => usel.add(r.id)); $$(".u-ck").forEach(c => c.checked = true); ubulk(); },
  "u-clear": () => { usel.clear(); $$(".u-ck").forEach(c => c.checked = false); ubulk(); },
  "u-export": () => download("export/users?ids=" + [...usel].join(","), "MyInventory_Users_selected.xlsx"),
  "u-del": async () => {
    const held = (DATA.users || []).filter(u => usel.has(u.id) && u.asset_count).length;
    if (!await confirmBox({ title: `Delete ${usel.size} user(s)?`, msg: "This cannot be undone." + (held ? `<br><br><b>${held}</b> of them hold equipment, which will be returned to stock.` : ""), ok: held ? "Return assets & delete" : "Delete", danger: 1 })) return;
    try { await api("POST", "bulk-users", { action: "delete", ids: [...usel], return: 1 }); toast("Users deleted"); await refresh(true); } catch (e) { toast(e.message, "err"); }
  },
  "bulk-export": () => download("export/assets?ids=" + [...sel].join(","), "MyInventory_Assets_selected.xlsx"),
  "bulk-return": async () => { await api("POST", "bulk", { action: "return", ids: [...sel] }); toast("Returned to stock"); await refresh(true); },
  "bulk-del": async () => { if (await confirmBox({ title: `Delete ${sel.size} assets?`, msg: "This cannot be undone.", ok: "Delete", danger: 1 })) { await api("DELETE", "assets?ids=" + [...sel].join(",")); toast("Deleted"); await refresh(true); } },
};
document.addEventListener("click", async e => {
  const sh = e.target.closest("th[data-sort]");
  if (sh) { const st = SORT[sh.dataset.view], k = sh.dataset.sort; if (st.k === k) st.d *= -1; else { st.k = k; st.d = 1; } RENDER[sh.dataset.view](); const sc = $(".tbl-scroll"); if (sc) sc.scrollTop = 0; return; }
  if (!e.target.closest(".menu-wrap")) $("#newmenu").classList.remove("open");
  const nav = e.target.closest("[data-go]"); if (nav) { closeDrawer(); return go(nav.dataset.go); }
  const stop = e.target.closest("[data-stop]"); const el = e.target.closest("[data-act]");
  if (stop && el && el.tagName === "TR") return;
  if (!el || e.target.closest("[data-stop]") && el.tagName === "TR") return;
  const f = A[el.dataset.act]; if (f) { try { await f(el, e); } catch (er) { toast(er.message, "err"); } }
});

/* import / restore */
$("#file-import").onchange = async e => {
  const f = e.target.files[0]; e.target.value = ""; if (!f) return;
  openModal(`<h2>Importing…</h2><p class="sub">Reading ${esc(f.name)}</p><div class="spinner"></div>`, true);
  try { const r = await api("POST", "import", null, await f.arrayBuffer()); closeModal(); if (r.skipped_sheets && r.skipped_sheets.length) setTimeout(() => toast(`Skipped ${r.skipped_sheets.length} sheet${r.skipped_sheets.length === 1 ? "" : "s"} with no header row: ${r.skipped_sheets.join(", ")}`, "err"), 600); if (r.inferred) setTimeout(() => toast(`${r.inferred} row${r.inferred === 1 ? "" : "s"} had a place name under "Device provided": used as the location, device taken as the sheet's usual one`), 1200); toast(`Imported ${r.users} users and ${r.assets} assets` + (r.existing ? `. ${r.existing} user${r.existing === 1 ? "" : "s"} already existed and ${r.existing === 1 ? "was" : "were"} reused, not duplicated` : "") + (r.merged ? `. ${r.merged} extra row${r.merged === 1 ? "" : "s"} matched a person already listed (same name and role), so no duplicate user was created` : "") + (r.duplicates ? ` (${r.duplicates} duplicate MACs left blank)` : "")); await refresh(); }
  catch (er) {
    closeModal(); const sh = er.data && er.data.sheets && er.data.sheets.length ? `<br><br>Sheets checked: ${er.data.sheets.map(esc).join(", ")}.` : "";
    await confirmBox({ title: "Couldn't import that file", ok: "OK", msg: esc(er.message) + sh + "<br><br>The header row can be in any order. It needs at least <b>Name</b> and <b>Device provided</b>; Employee Code, Designation, Location, Department, Model, CPU, Storage + Memory, Display, Mouse Keyboard, Mousepad, Headphones, Laptop Bag, USB/HDD and Status are used when present." });
  }
};
$("#file-restore").onchange = async e => {
  const f = e.target.files[0]; e.target.value = ""; if (!f) return;
  if (!await confirmBox({ title: "Restore backup?", msg: "All current data will be replaced by the contents of this backup.", ok: "Restore", danger: 1 })) return;
  try { await api("POST", "restore", null, await f.arrayBuffer()); toast("Backup restored"); await refresh(); } catch (er) { toast(er.message, "err"); }
};

/* command palette */
let palSel = 0, palItems = [];
function openPalette() { $("#palette").innerHTML = `<input id="pal-q" placeholder="Search assets, users, or jump to a page…" autocomplete="off"><div id="pal-res"></div>`; $("#palette-wrap").classList.add("open"); const q = $("#pal-q"); q.focus(); q.oninput = debounce(() => palSearch(q.value), 120); q.onkeydown = palKey; palSearch(""); }
async function palSearch(t) {
  palItems = [];
  const pages = Object.entries(PAGES).filter(([k, [n]]) => n.toLowerCase().includes(t.toLowerCase())).map(([k, [n, i]]) => ({ g: "Pages", t: n, i, f: () => go(k) }));
  const acts = [["Add asset", "box", () => assetForm()], ["Add user", "userplus", () => userForm()], ["Add department", "building", () => deptForm()]].filter(a => a[0].toLowerCase().includes(t.toLowerCase())).map(a => ({ g: "Actions", t: a[0], i: a[1], f: a[2] }));
  palItems = [...pages.slice(0, t ? 3 : 7), ...acts];
  if (t.length > 1) { const r = await api("GET", "search?q=" + encodeURIComponent(t)); if ($("#pal-q").value !== t) return;
    palItems.unshift(...r.assets.map(a => ({ g: "Assets", t: `${a.tag} · ${a.model || a.category}`, s: a.employee_name || a.status, i: a.icon, f: () => openAsset(a.id) })), ...r.users.map(u => ({ g: "Users", t: u.name, s: u.department || "", i: "users", f: () => openUser(u.id) })), ...r.departments.map(d => ({ g: "Departments", t: d.name, i: "building", f: () => { UF.department = d.name; go("users"); } }))); }
  palSel = 0; palDraw();
}
function palDraw() { let g = "", out = ""; palItems.forEach((x, i) => { if (x.g !== g) { g = x.g; out += `<div class="pal-sec">${g}</div>`; } out += `<div class="pal-it ${i === palSel ? "sel" : ""}" data-i="${i}">${ic(x.i)}${esc(x.t)}<small>${esc(x.s || "")}</small></div>`; }); $("#pal-res").innerHTML = out || '<div class="empty" style="padding:30px">No results</div>';
  $$(".pal-it").forEach(el => el.onclick = () => palGo(+el.dataset.i)); }
function palGo(i) { const x = palItems[i]; if (!x) return; $("#palette-wrap").classList.remove("open"); x.f(); }
function palKey(e) { if (e.key === "ArrowDown") { palSel = Math.min(palItems.length - 1, palSel + 1); palDraw(); e.preventDefault(); } else if (e.key === "ArrowUp") { palSel = Math.max(0, palSel - 1); palDraw(); e.preventDefault(); } else if (e.key === "Enter") palGo(palSel); }
document.addEventListener("keydown", e => {
  if ((e.ctrlKey || e.metaKey) && e.key.toLowerCase() === "k") { e.preventDefault(); openPalette(); }
  else if ((e.ctrlKey || e.metaKey) && !e.altKey && ["z", "y"].includes(e.key.toLowerCase())) {
    if (e.target.closest && e.target.closest("input,textarea,select,[contenteditable]")) return;           // leave text-field undo alone
    if ($("#modal-wrap").classList.contains("open") || $("#palette-wrap").classList.contains("open")) return;
    e.preventDefault(); (e.key.toLowerCase() === "y" || e.shiftKey ? A.redo : A.undo)().catch(er => toast(er.message, "err"));
  }
  else if (e.key === "Escape") { closeModal(); closeDrawer(); $("#palette-wrap").classList.remove("open"); }
});

/* ============ boot ============ */
(async function init() {
  $$(".i-plus").forEach(e => e.innerHTML = ic("plus")); $("#ic-search").innerHTML = ic("search");
  applyTheme(false);
  $("#newmenu").innerHTML = [["new-asset", "box", "New asset"], ["new-user", "userplus", "New user"], ["new-dept", "building", "New department"], ["import", "upload", "Import Excel…"]].map(([a, i, l]) => `<button data-act="${a}">${ic(i)} ${l}</button>`).join("");
  route = (location.hash || "#dashboard").slice(1); if (!PAGES[route]) route = "dashboard";
  loadHist();
  try { await loadBoot(); await go(route); } catch (e) { document.body.insertAdjacentHTML("beforeend", `<pre style="position:fixed;z-index:200;top:0;background:#fff;color:#b00;padding:20px">${esc(e.stack || e.message)}</pre>`); }
  await sleep(900); $("#splash").classList.add("out");
  setInterval(() => fetch("/api/ping").catch(() => { }), 8000); fetch("/api/ping");
  addEventListener("pagehide", () => navigator.sendBeacon("/api/bye"));
})();
