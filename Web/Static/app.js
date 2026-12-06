/* Fulg de Zăpadă — chatbot educațional pentru IT */
(() => {
  "use strict";

  const $ = (s, el = document) => el.querySelector(s);
  const $$ = (s, el = document) => [...el.querySelectorAll(s)];
  const esc = (s) => String(s ?? "").replace(/[&<>"']/g, (c) => ({ "&": "&amp;", "<": "&lt;", ">": "&gt;", '"': "&quot;", "'": "&#39;" }[c]));
  const reduceMotion = matchMedia("(prefers-reduced-motion: reduce)").matches;
  const sleep = (ms) => new Promise((r) => setTimeout(r, ms));

  const LEVEL_LABEL = { beginner: "Începător", intermediate: "Intermediar", advanced: "Avansat" };
  const LANG_LABEL = { python: "Python", c: "C", cpp: "C++" };
  const LANG_FILE = { python: "main.py", c: "main.c", cpp: "main.cpp" };
  const LANG_MODE = { python: "python", c: "text/x-csrc", cpp: "text/x-c++src" };
  const TOPIC_COLORS = { python: "#ffd27a", sql: "#8fd8ff", oracle: "#ff8fb1", retele: "#6ee7c8", algoritmi: "#a78bfa", general: "#c9ecff" };
  const RANKS = [[0, "Fulguleț"], [100, "Ninsoare"], [300, "Viscol"], [700, "Avalanșă"], [1500, "Era glaciară"]];
  const REQ_TOPIC_CONCEPT = { sortare: "Algoritmi de sortare", cautare: "Complexitatea algoritmilor", recursivitate: "Recursivitatea",
    clase: "Clase și obiecte", IoT: "Internet of Things", "frecvență": "Structuri de date", "numere prime": "Complexitatea algoritmilor",
    Fibonacci: "Recursivitatea", factorial: "Recursivitatea" };

  const EXAMPLES = {
    python: { stdin: "", code: `# Fulg de Zăpadă — compilator online
# TODO: scrie o funcție care verifică dacă un număr este prim

def este_prim(n):
    pass


numere = [2, 3, 4, 17, 20]
for i in range(len(numere)):
    print(numere[i], este_prim(numere[i]))
` },
    c: { stdin: "3\n9 10 8\n", code: `#include <stdio.h>

// cerinta: calculeaza media notelor citite de la tastatura

int main(void) {
    int n;
    float note[50];
    printf("Cate note? ");
    scanf("%d", &n);
    for (int i = 0; i < n; i++) {
        scanf("%f", &note[i]);
    }
    /* ... */
    return 0;
}
` },
    cpp: { stdin: "", code: `#include <iostream>
#include <string>
using namespace std;

// TODO: adauga clasei Cont o metoda retrage() care nu permite sold negativ
class Cont {
public:
    Cont(string titular) : titular(titular), sold(0) {}
    void depune(double suma) { sold += suma; }
    double getSold() const { return sold; }
private:
    string titular;
    double sold;
};

int main() {
    Cont c("Ana");
    c.depune(150);
    cout << "Sold: " << c.getSold() << endl;
    return 0;
}
` },
  };

  const store = {
    get(k) { try { return localStorage.getItem(k); } catch { return null; } },
    set(k, v) { try { localStorage.setItem(k, v); } catch {} },
    del(k) { try { localStorage.removeItem(k); } catch {} },
  };

  /* ------------------------------------------------------------ snowfall --- */
  function snowfall() {
    const c = $("#snow"), ctx = c.getContext("2d");
    let W, H, dpr, flakes = [], wind = 0, targetWind = 0;
    const mk = (anywhere) => {
      const z = Math.random() ** 1.6;
      return { x: Math.random() * W, y: anywhere ? Math.random() * H : -10 * dpr, z, r: (0.6 + z * 2.6) * dpr,
        vy: (0.25 + z * 1.1) * dpr, ph: Math.random() * Math.PI * 2, sw: 0.3 + Math.random() * 0.9, a: 0.25 + z * 0.65 };
    };
    const resize = () => {
      dpr = Math.min(devicePixelRatio || 1, 2);
      W = c.width = innerWidth * dpr; H = c.height = innerHeight * dpr;
      c.style.width = innerWidth + "px"; c.style.height = innerHeight + "px";
      flakes = Array.from({ length: Math.round(Math.min(200, (innerWidth * innerHeight) / 7500)) }, () => mk(true));
    };
    addEventListener("resize", resize);
    addEventListener("pointermove", (e) => { targetWind = ((e.clientX / innerWidth) - 0.5) * 1.6; });
    resize();
    let t0 = performance.now();
    const draw = (t) => {
      const dt = Math.min(48, t - t0) / 16.67; t0 = t;
      wind += (targetWind - wind) * 0.02;
      ctx.clearRect(0, 0, W, H);
      for (const f of flakes) {
        if (!reduceMotion) {
          f.ph += 0.01 * dt * f.sw; f.y += f.vy * dt;
          f.x += (Math.sin(f.ph) * 0.35 + wind * (0.3 + f.z)) * dpr * dt;
        }
        if (f.y > H + 10) Object.assign(f, mk(false));
        if (f.x > W + 10) f.x = -10; else if (f.x < -10) f.x = W + 10;
        ctx.globalAlpha = f.a; ctx.fillStyle = f.z > 0.75 ? "#e9f6ff" : "#bcd8ff";
        ctx.beginPath(); ctx.arc(f.x, f.y, f.r, 0, Math.PI * 2); ctx.fill();
      }
      if (!reduceMotion) requestAnimationFrame(draw);
    };
    requestAnimationFrame(draw);
  }

  /* ---------------------------------------------- snowflakes & mascot --- */
  function rng(seed) {
    let a = seed >>> 0;
    return () => { a |= 0; a = (a + 0x6d2b79f5) | 0; let t = Math.imul(a ^ (a >>> 15), 1 | a); t = (t + Math.imul(t ^ (t >>> 7), 61 | t)) ^ t; return ((t ^ (t >>> 14)) >>> 0) / 4294967296; };
  }
  function hashStr(s) { let h = 2166136261; for (const ch of String(s)) { h ^= ch.charCodeAt(0); h = Math.imul(h, 16777619); } return h >>> 0; }

  let uid = 0;
  function snowflakeSVG(seed, { stroke = 2.2, draw = true, glow = true } = {}) {
    const r = rng(typeof seed === "number" ? seed : hashStr(seed));
    const R = 46, id = "g" + (++uid), parts = [`M0 0 L0 ${-R}`];
    const nb = 2 + Math.floor(r() * 3);
    for (let i = 0; i < nb; i++) {
      const t = (0.28 + (i / nb) * 0.55 + r() * 0.08) * R, L = (0.18 + r() * 0.26) * R * (1 - i / (nb + 2));
      const ang = (r() > 0.3 ? 60 : 45) * Math.PI / 180, dx = Math.sin(ang) * L, dy = Math.cos(ang) * L;
      parts.push(`M0 ${-t} L${dx.toFixed(2)} ${(-t - dy).toFixed(2)}`, `M0 ${-t} L${(-dx).toFixed(2)} ${(-t - dy).toFixed(2)}`);
      if (r() > 0.55) {
        const s = L * 0.45, mx = dx * 0.55, my = -t - dy * 0.55;
        parts.push(`M${mx.toFixed(2)} ${my.toFixed(2)} l0 ${(-s).toFixed(2)}`, `M${(-mx).toFixed(2)} ${my.toFixed(2)} l0 ${(-s).toFixed(2)}`);
      }
    }
    const tip = 3 + r() * 4;
    parts.push(`M0 ${-R + tip * 2} L${tip} ${-R + tip} L0 ${-R} L${-tip} ${-R + tip} Z`);
    const d = parts.join(" ");
    const hex = r() > 0.4 ? `<polygon points="${Array.from({ length: 6 }, (_, k) => { const a = (k * 60 + 30) * Math.PI / 180, rr = 6 + r() * 6; return `${(Math.cos(a) * rr).toFixed(2)},${(Math.sin(a) * rr).toFixed(2)}`; }).join(" ")}" pathLength="1" class="fl"/>` : "";
    const arms = Array.from({ length: 6 }, (_, k) => `<path d="${d}" transform="rotate(${k * 60})" pathLength="1" class="fl" style="--d:${k * 0.08}s"/>`).join("");
    return `<svg viewBox="-50 -50 100 100" aria-hidden="true"><defs>
      <linearGradient id="${id}" x1="0" y1="-1" x2="0" y2="1"><stop offset="0" stop-color="#ffffff"/><stop offset=".5" stop-color="#8fd8ff"/><stop offset="1" stop-color="#a78bfa"/></linearGradient>
      ${glow ? `<filter id="${id}f" x="-50%" y="-50%" width="200%" height="200%"><feGaussianBlur stdDeviation="1.4" result="b"/><feMerge><feMergeNode in="b"/><feMergeNode in="SourceGraphic"/></feMerge></filter>` : ""}</defs>
      <g fill="none" stroke="url(#${id})" stroke-width="${stroke}" stroke-linecap="round" stroke-linejoin="round" ${glow ? `filter="url(#${id}f)"` : ""} class="${draw && !reduceMotion ? "drawing" : ""}">${arms}${hex}</g></svg>`;
  }

  /** Fulgi — mascota: un fulg de nea cu față (moods: happy, think, wink, wow) */
  function mascotSVG(mood = "happy") {
    const id = "m" + (++uid);
    const arms = Array.from({ length: 6 }, (_, k) => `<g transform="rotate(${k * 60 + 30})"><path d="M0 -21 L0 -46 M0 -31 L-8 -39 M0 -31 L8 -39 M0 -40 L-5 -45 M0 -40 L5 -45"/></g>`).join("");
    const ink = "#0b1430";
    const eyes = {
      happy: `<ellipse cx="-6.5" cy="-3" rx="2.6" ry="3.2"/><ellipse cx="6.5" cy="-3" rx="2.6" ry="3.2"/><circle cx="-5.6" cy="-4.2" r="1" fill="#fff"/><circle cx="7.4" cy="-4.2" r="1" fill="#fff"/>`,
      think: `<ellipse cx="-5" cy="-6" rx="2.4" ry="3"/><ellipse cx="8" cy="-6" rx="2.4" ry="3"/>`,
      wink: `<ellipse cx="-6.5" cy="-3" rx="2.6" ry="3.2"/><path d="M3.5 -3 q3 -3.4 6 0" stroke="${ink}" stroke-width="2" fill="none" stroke-linecap="round"/>`,
      wow: `<circle cx="-6.5" cy="-3" r="3.4"/><circle cx="6.5" cy="-3" r="3.4"/><circle cx="-5.4" cy="-4.3" r="1.1" fill="#fff"/><circle cx="7.6" cy="-4.3" r="1.1" fill="#fff"/>`,
    }[mood] || "";
    const mouth = {
      happy: `<path d="M-6 5 q6 6.5 12 0" fill="none" stroke="${ink}" stroke-width="2.2" stroke-linecap="round"/>`,
      think: `<path d="M-3 8 h6" stroke="${ink}" stroke-width="2.2" stroke-linecap="round"/>`,
      wink: `<path d="M-6 5 q6 6.5 12 0" fill="none" stroke="${ink}" stroke-width="2.2" stroke-linecap="round"/>`,
      wow: `<ellipse cx="0" cy="8" rx="3" ry="3.6" fill="${ink}"/>`,
    }[mood] || "";
    return `<svg viewBox="-50 -50 100 100" aria-hidden="true"><defs>
      <linearGradient id="${id}a" x1="0" y1="-1" x2="0" y2="1"><stop offset="0" stop-color="#fff"/><stop offset=".55" stop-color="#8fd8ff"/><stop offset="1" stop-color="#a78bfa"/></linearGradient>
      <radialGradient id="${id}f" cx=".4" cy=".35" r=".75"><stop offset="0" stop-color="#ffffff"/><stop offset=".65" stop-color="#e3f4ff"/><stop offset="1" stop-color="#b3ddff"/></radialGradient></defs>
      <g stroke="url(#${id}a)" stroke-width="4.2" stroke-linecap="round" fill="none">${arms}</g>
      <circle r="21" fill="url(#${id}f)" stroke="#c9ecff" stroke-width="1.5"/>
      <g fill="${ink}">${eyes}</g>
      <ellipse cx="-12.5" cy="4.5" rx="3.4" ry="2.4" fill="#ffb3c7" opacity=".75"/><ellipse cx="12.5" cy="4.5" rx="3.4" ry="2.4" fill="#ffb3c7" opacity=".75"/>
      ${mouth}</svg>`;
  }
  const dyn = document.createElement("style");
  dyn.textContent = `.drawing .fl{stroke-dasharray:1;stroke-dashoffset:1;animation:flakeDraw 2.2s var(--d,0s) cubic-bezier(.6,.1,.2,1) forwards}@keyframes flakeDraw{to{stroke-dashoffset:0}}`;
  document.head.appendChild(dyn);

  /* ----------------------------------------------------------------- api --- */
  let token = store.get("fulg.token");
  async function api(path, body, method) {
    const res = await fetch(path, {
      method: method || (body ? "POST" : "GET"),
      headers: { "Content-Type": "application/json", ...(token ? { Authorization: "Bearer " + token } : {}) },
      body: body ? JSON.stringify(body) : undefined,
    });
    const data = await res.json().catch(() => ({}));
    if (!res.ok) { const err = new Error(data.error || "Eroare de rețea"); err.status = res.status; throw err; }
    return data;
  }
  const onAuthLost = (err) => { if (err.status === 401) { token = null; store.del("fulg.token"); showAuth(); return true; } return false; };

  /* --------------------------------------------------------------- utils --- */
  const parseTime = (s) => new Date(String(s).replace(" ", "T") + "Z");
  function ago(s) {
    const d = parseTime(s), diff = (Date.now() - d) / 1000;
    if (isNaN(diff)) return "";
    if (diff < 60) return "acum";
    if (diff < 3600) return `acum ${Math.floor(diff / 60)} min`;
    if (diff < 86400) return `acum ${Math.floor(diff / 3600)} h`;
    return d.toLocaleDateString("ro-RO", { day: "2-digit", month: "short" });
  }
  function highlight(code, lang) {
    if (window.CodeMirror?.runMode) {
      const el = document.createElement("div");
      try { CodeMirror.runMode(code, LANG_MODE[lang] || "python", el); return el.innerHTML; } catch {}
    }
    return esc(code);
  }
  function paintRange(input) { input.style.setProperty("--p", ((input.value - input.min) / (input.max - input.min)) * 100 + "%"); }
  function moveInk(group, inkSel = ".seg-ink") {
    const on = $("button.on", group), ink = $(inkSel, group);
    if (!on || !ink) return;
    ink.style.width = on.offsetWidth + "px";
    ink.style.transform = `translateX(${on.offsetLeft}px)`;
  }
  function toast(html, mood = "happy") {
    const t = document.createElement("div");
    t.className = "toast";
    t.innerHTML = `<div class="t-flake">${snowflakeSVG(Math.random() * 1e9 | 0, { stroke: 3, glow: false, draw: false })}</div><span>${html}</span>`;
    $("#toasts").appendChild(t);
    setTimeout(() => { t.classList.add("out"); setTimeout(() => t.remove(), 450); }, 2600);
  }
  const tt = $("#tooltip");
  function tip(e, html) {
    tt.innerHTML = html; tt.classList.add("show");
    tt.style.left = Math.min(innerWidth - tt.offsetWidth - 8, e.clientX + 14) + "px";
    tt.style.top = Math.max(8, e.clientY - tt.offsetHeight - 12) + "px";
  }
  function hideTip() { tt.classList.remove("show"); }

  /* ---------------------------------------------------------------- auth --- */
  function showAuth() {
    $("#app").hidden = true; $("#auth").hidden = false;
    $("#heroFlake").innerHTML = snowflakeSVG(20261125, { stroke: 1.1 });
    $("#authMascot").innerHTML = mascotSVG("wink");
  }
  function initAuth() {
    const tabs = $(".tabs");
    $$(".tab").forEach((b) => b.addEventListener("click", () => {
      const t = b.dataset.tab;
      tabs.dataset.active = t;
      $$(".tab").forEach((x) => { x.classList.toggle("active", x === b); x.setAttribute("aria-selected", x === b); });
      $("#loginForm").hidden = t !== "login"; $("#registerForm").hidden = t !== "register";
      $("#authError").textContent = "";
      (t === "login" ? $("#loginForm") : $("#registerForm")).querySelector("input").focus();
    }));
    const submit = (form, path, validate) => form.addEventListener("submit", async (e) => {
      e.preventDefault();
      const f = Object.fromEntries(new FormData(form));
      const v = validate?.(f); if (v) { $("#authError").textContent = v; return; }
      const btn = form.querySelector(".btn"); btn.classList.add("loading");
      try {
        const r = await api(path, { username: f.username, password: f.password });
        token = r.token; store.set("fulg.token", token);
        form.reset(); $("#authError").textContent = "";
        enterApp();
      } catch (err) {
        $("#authError").textContent = err.message;
        form.animate([{ transform: "translateX(0)" }, { transform: "translateX(-8px)" }, { transform: "translateX(8px)" }, { transform: "translateX(0)" }], { duration: 320 });
      } finally { btn.classList.remove("loading"); }
    });
    submit($("#loginForm"), "/api/login");
    submit($("#registerForm"), "/api/register", (f) => {
      if (!f.username.trim() || !f.password) return "Completați toate câmpurile";
      if (f.password !== f.confirm) return "Parolele nu coincid";
    });
  }

  /* ----------------------------------------------------------------- app --- */
  const state = {
    view: "chat", mode: "research", level: "beginner", maxTime: 90, generations: 15,
    threads: [], threadId: null, me: null, busy: false, attached: null,
    lang: store.get("fulg.lang") || "python", concepts: [],
  };

  async function enterApp() {
    try { state.me = await api("/api/me"); }
    catch { token = null; store.del("fulg.token"); return showAuth(); }
    $("#auth").hidden = true; $("#app").hidden = false;
    $("#meName").textContent = state.me.username;
    $("#avatar").textContent = state.me.username.slice(0, 1);
    $("#brandFlake").innerHTML = snowflakeSVG("brand", { stroke: 3, glow: false });
    $("#emptyMascot").innerHTML = mascotSVG("happy");
    $("#assistMascot").innerHTML = mascotSVG("think");
    setLevel(state.me.current_level || "beginner");
    updateMe(state.me);
    state.concepts = await api("/api/concepts").catch(() => []);
    renderSuggestions();
    newConversation();
    await loadThreads();
    requestAnimationFrame(() => { moveInk($("#views"), ".views-ink"); moveInk($("#levelSeg")); moveInk($("#modeSeg")); });
  }

  function updateMe(me) {
    state.me = me;
    const xp = me.xp || 0;
    let idx = 0;
    RANKS.forEach(([min], i) => { if (xp >= min) idx = i; });
    const [cur, name] = RANKS[idx], next = RANKS[idx + 1];
    $("#rankName").textContent = name;
    $("#streak").textContent = `❄ ${me.streak || 0} ${me.streak === 1 ? "zi" : "zile"}`;
    $("#xpText").textContent = `${xp} XP`;
    $("#xpNext").textContent = next ? `${next[0] - xp} până la ${next[1]}` : "nivel maxim";
    $("#xpBar").style.width = next ? ((xp - cur) / (next[0] - cur)) * 100 + "%" : "100%";
    $("#meLevel").textContent = LEVEL_LABEL[state.level];
  }
  function gained(res, label) {
    if (res?.me) updateMe(res.me);
    if (res?.xp_gained) toast(`<b>+${res.xp_gained} XP</b> ${label}`);
  }

  function setLevel(level) {
    state.level = level;
    $$("#levelSeg button").forEach((b) => { const on = b.dataset.level === level; b.classList.toggle("on", on); b.setAttribute("aria-checked", on); });
    $("#meLevel").textContent = LEVEL_LABEL[level] || level;
    requestAnimationFrame(() => moveInk($("#levelSeg")));
  }
  function setMode(mode) {
    state.mode = mode;
    $$("#modeSeg button").forEach((b) => { const on = b.dataset.mode === mode; b.classList.toggle("on", on); b.setAttribute("aria-checked", on); });
    $("#planControls").hidden = mode !== "plan";
    $("#question").placeholder = mode === "plan" ? "ex. Vreau să învăț SQL pentru examen…" : "ex. Ce este polimorfismul?";
    requestAnimationFrame(() => moveInk($("#modeSeg")));
  }
  function setView(view) {
    state.view = view;
    $$("#views button").forEach((b) => { const on = b.dataset.view === view; b.classList.toggle("on", on); b.setAttribute("aria-selected", on); });
    $("#chatView").hidden = view !== "chat"; $("#codeView").hidden = view !== "code";
    moveInk($("#views"), ".views-ink");
    if (view === "code") { Editor.ensure(); setTimeout(() => Editor.refresh(), 30); }
    $("#topMeta").textContent = view === "code" ? `${LANG_LABEL[state.lang]} · rulare locală` : "";
    $("#sidebar").classList.remove("open");
  }

  function renderSuggestions() {
    const pick = ["polimorfismul", "principiile solid", "recursivitatea", "pointeri", "modelul osi", "internet of things", "sql", "complexitatea"];
    const chosen = state.concepts.filter((c) => pick.some((p) => c.title.toLowerCase().includes(p))).slice(0, 8);
    $("#suggestions").innerHTML = chosen.map((c) => `<button type="button" class="chip" data-ask="Explică-mi ${esc(c.title)}"><small>${esc(c.area)}</small>${esc(c.title)}</button>`).join("");
  }

  /* -------------------------------------------------------------- threads --- */
  async function loadThreads() {
    try { state.threads = await api("/api/threads"); } catch (e) { if (onAuthLost(e)) return; state.threads = []; }
    renderThreads();
  }
  function renderThreads() {
    const nav = $("#threads");
    if (!state.threads.length) { nav.innerHTML = `<p class="threads-empty">Nicio conversație încă. Pune prima întrebare!</p>`; return; }
    nav.innerHTML = state.threads.map((t) => `
      <div class="thread ${t.id === state.threadId ? "active" : ""}" data-id="${t.id}" role="button" tabindex="0">
        <span class="t-icon">${t.mode === "plan" ? "⟡" : "❄"}</span>
        <span class="t-text">${esc(t.title)}</span>
        <span class="t-sub">${t.count} ${t.count === 1 ? "mesaj" : "mesaje"} · ${ago(t.updated_at)}</span>
        <button class="t-del" data-del="${t.id}" title="Șterge conversația" aria-label="Șterge conversația"><svg viewBox="0 0 24 24"><path d="M5 7h14M10 7V4h4v3M7 7l1 13h8l1-13"/></svg></button>
      </div>`).join("");
  }
  function newConversation() {
    state.threadId = null;
    $$("#feed .msg").forEach((m) => m.remove());
    $("#empty").hidden = false;
    renderThreads();
  }
  async function openThread(id) {
    let data;
    try { data = await api(`/api/threads/${id}`); } catch (e) { if (!onAuthLost(e)) toast("Conversația nu a putut fi deschisă"); return; }
    state.threadId = id;
    $$("#feed .msg").forEach((m) => m.remove());
    $("#empty").hidden = data.messages.length > 0;
    for (const m of data.messages) {
      addUser(m.question, m.time, m.payload?.verification);
      feed().appendChild(renderBot(m, false));
    }
    renderThreads();
    setView("chat");
    requestAnimationFrame(() => feed().scrollTo({ top: feed().scrollHeight }));
  }
  async function deleteThread(id) {
    try { await api(`/api/threads/${id}`, null, "DELETE"); } catch (e) { if (onAuthLost(e)) return; }
    if (state.threadId === id) newConversation();
    await loadThreads();
  }

  /* ----------------------------------------------------------------- feed --- */
  const feed = () => $("#feed");
  const scrollTo = (el) => requestAnimationFrame(() => feed().scrollTo({ top: Math.max(0, el.offsetTop - 12), behavior: reduceMotion ? "auto" : "smooth" }));

  function addUser(text, time, verification) {
    $("#empty").hidden = true;
    const el = document.createElement("div");
    el.className = "msg user";
    const t = time ? parseTime(time) : new Date();
    const chip = verification ? `<span class="code-chip">{ } ${LANG_LABEL[verification.language] || "cod"} · ${verification.code.split("\n").length} linii atașate</span>` : "";
    el.innerHTML = `<div class="bubble">${esc(text)}<small>${t.toLocaleTimeString("ro-RO", { hour: "2-digit", minute: "2-digit" })}</small></div>${chip}`;
    feed().appendChild(el);
    return el;
  }

  function addThinking() {
    const el = document.createElement("div");
    el.className = "msg bot";
    el.innerHTML = `<div class="bot-avatar">${mascotSVG("think")}</div><div class="thinking"><span>${state.mode === "plan" ? "Populația de planuri evoluează" : "Fulgi se gândește"}</span><span class="dots-anim"><i></i><i></i><i></i></span></div>`;
    feed().appendChild(el);
    requestAnimationFrame(() => feed().scrollTo({ top: feed().scrollHeight, behavior: "smooth" }));
    return () => el.remove();
  }

  async function ask(textOverride) {
    const q = $("#question");
    const question = (textOverride ?? q.value).trim();
    const att = state.attached;
    if ((!question && !att) || state.busy) return;
    state.busy = true; $(".send").disabled = true;
    if (textOverride === undefined) { q.value = ""; q.style.height = "auto"; }
    setView("chat");
    const userEl = addUser(question || "Poți să-mi verifici codul?", null, att);
    scrollTo(userEl);
    const stop = addThinking();
    try {
      const [res] = await Promise.all([
        api("/api/ask", { thread_id: state.threadId, mode: state.mode, question, level: state.level,
          code: att?.code, language: att?.language, max_time: state.maxTime, generations: state.generations }),
        sleep(reduceMotion ? 0 : 700),
      ]);
      stop();
      detach();
      state.threadId = res.thread_id;
      const bot = renderBot(res.message, true);
      feed().appendChild(bot);
      scrollTo(userEl);
      gained(res, state.mode === "plan" ? "pentru planul de studiu" : "pentru curiozitate");
      loadThreads();
    } catch (err) {
      stop();
      if (onAuthLost(err)) return;
      const f = document.createElement("div");
      f.className = "msg"; f.innerHTML = `<div class="fail">${esc(err.message)}</div>`;
      feed().appendChild(f);
    } finally { state.busy = false; $(".send").disabled = false; q.focus(); }
  }

  /* ---------------------------------------------------- assistant replies --- */
  function renderBot(m, animate) {
    const p = m.payload || { kind: "text", text: m.answer };
    const el = document.createElement("div");
    el.className = "msg bot";
    const mood = p.kind === "guidance" ? "wink" : p.kind === "unknown" ? "think" : p.kind === "plan" ? "wow" : "happy";
    el.innerHTML = `<div class="bot-avatar">${mascotSVG(mood)}</div><div class="bot-body"></div>`;
    const body = $(".bot-body", el);
    if (p.kind === "plan") {
      if (!p.selected?.length || p.fitness === 0) body.innerHTML = `<div class="fail">${esc(p.text)}</div>`;
      else body.appendChild(planCard(p, animate));
      return el;
    }
    const card = document.createElement("article");
    card.className = "card glass";
    let html = "";
    if (p.kind === "concept") html += conceptHTML(p.concept, p.level, animate);
    else if (p.kind === "guidance") {
      html += `<div class="callout warn"><div class="mini">${mascotSVG("wink")}</div><p><b>Fulgi nu rezolvă teme.</b> ${esc(p.text)}</p></div>`;
      html += stepsHTML(p.steps, animate);
      if (p.concept) html += `<div class="sec-title">Conceptul din spate</div><p class="text"><b>${esc(p.concept.title)}</b> — ${esc(p.concept.summary)}</p>
        <div class="related"><button class="chip" data-ask="Explică-mi ${esc(p.concept.title)}">Explică-mi ${esc(p.concept.title)}</button></div>`;
    } else if (p.kind === "verification") {
      html += `<p class="summary">${esc(p.text)}</p>`;
    } else {
      html += `<p class="summary">${esc(p.text || m.answer)}</p>`;
      if (p.suggestions?.length) html += `<div class="related">${p.suggestions.map((s) => `<button class="chip" data-ask="Explică-mi ${esc(s)}">${esc(s)}</button>`).join("")}</div>`;
    }
    if (p.verification) html += verificationHTML(p.verification);
    if (p.kind === "concept" && p.also?.length) html += `<div class="sec-title">Ar putea să te intereseze și</div><div class="related">${p.also.map((a) => `<button class="chip" data-ask="Explică-mi ${esc(a.title)}">${esc(a.title)}</button>`).join("")}</div>`;
    html += `<div class="feedback" data-mid="${m.id}"><span>A fost clar?</span>
      <button data-rate="1" class="${m.rating === 1 ? "on" : ""}" aria-label="Da, a fost clar">👍 Da</button>
      <button data-rate="-1" class="${m.rating === -1 ? "on" : ""}" aria-label="Nu prea">👎 Nu prea</button>
      <span class="xp-chip">${m.mode === "plan" ? "" : "+10 XP"}</span></div>`;
    card.innerHTML = html;
    card.dataset.mid = m.id;
    if (p.kind === "concept" && p.concept.quiz) wireQuiz(card, m, p.concept.quiz);
    body.appendChild(card);
    return el;
  }

  function stepsHTML(steps, animate) {
    return `<div class="sec-title">Pas cu pas</div><ol class="steps">${steps.map((s, i) => `<li style="animation-delay:${animate ? 0.15 + i * 0.09 : 0}s">${esc(s)}</li>`).join("")}</ol>`;
  }

  function codeHTML(ex, label = "Exemplu") {
    return `<div class="codeblock" data-lang="${ex.lang}"><div class="codeblock-bar"><span class="lang">${esc(label)} · ${LANG_LABEL[ex.lang] || ex.lang}</span>
      <button data-copy>Copiază</button><button data-open>Deschide în compilator</button></div>
      <pre class="cm-s-default">${highlight(ex.code, ex.lang)}</pre><textarea hidden>${esc(ex.code)}</textarea></div>`;
  }

  function conceptHTML(c, level, animate) {
    let h = `<header class="card-head"><div class="concept-flake">${snowflakeSVG(c.id, { stroke: 2.4 })}</div>
      <div><p class="eyebrow">${esc(c.area)}</p><h3>${esc(c.title)}</h3></div>
      <span class="level-badge">${esc(LEVEL_LABEL[level] || level)}</span></header>
      <p class="summary">${esc(c.summary)}</p>`;
    if (c.analogy) h += `<div class="callout"><div class="mini">${mascotSVG("happy")}</div><p><b>Pe scurt, ca în viața reală:</b> ${esc(c.analogy)}</p></div>`;
    h += stepsHTML(c.steps, animate);
    if (c.deeper) h += `<details class="deeper" ${level === "advanced" ? "open" : ""}><summary>Aprofundare</summary><p>${esc(c.deeper)}</p></details>`;
    if (c.example) h += `<div class="sec-title">Exemplu</div>${codeHTML(c.example)}`;
    if (c.pitfalls?.length) h += `<div class="sec-title">Greșeli frecvente</div><ul class="pitfalls">${c.pitfalls.map((x) => `<li>${esc(x)}</li>`).join("")}</ul>`;
    if (c.quiz) h += `<div class="sec-title">Verifică-ți înțelegerea</div><div class="quiz"><p class="quiz-q">${esc(c.quiz.q)}</p>
      <div class="quiz-opts">${c.quiz.options.map((o, i) => `<button data-opt="${i}">${esc(o)}</button>`).join("")}</div><p class="quiz-why" hidden></p></div>`;
    if (c.related?.length) h += `<div class="sec-title">Concepte înrudite</div><div class="related">${c.related.map((r) => `<button class="chip" data-ask="Explică-mi ${esc(r.title)}">${esc(r.title)}</button>`).join("")}</div>`;
    return h;
  }

  function sugHTML(s, clickable) {
    const icon = { error: "×", warning: "!", hint: "→", idea: "✦" }[s.severity];
    const tag = clickable ? "button" : "div";
    return `<${tag} class="sug" ${clickable ? `data-line="${s.line}"` : ""}><span class="sev ${s.severity}">${icon}</span>
      <div><b>${esc(s.title)}<small>linia ${s.line}</small></b><span>${esc(s.detail)}</span></div></${tag}>`;
  }
  function reqHTML(r, inEditor) {
    const concept = REQ_TOPIC_CONCEPT[r.topic];
    return `<div class="req" data-line="${r.line}"><div class="req-head"><span class="tag">Cerință · linia ${r.line}</span></div>
      <div class="req-head"><q>${esc(r.text)}</q></div>
      <ul>${r.hints.map((h) => `<li>${esc(h)}</li>`).join("")}</ul>
      <div class="related">${inEditor ? `<button class="btn ghost sm" data-skel="${r.line}">Inserează un schelet</button>` : ""}
      ${concept ? `<button class="btn ghost sm" data-ask="Explică-mi ${esc(concept)}">Explică-mi ${esc(concept)}</button>` : ""}</div></div>`;
  }
  function verificationHTML(v) {
    let h = `<div class="sec-title">Verificarea codului · ${LANG_LABEL[v.language]}</div><p class="text">${esc(v.summary)}</p>`;
    if (v.requirements?.length) h += `<div class="sug-list">${v.requirements.map((r) => reqHTML(r, false)).join("")}</div>`;
    if (v.suggestions?.length) h += `<div class="sug-list" style="margin-top:8px">${v.suggestions.map((s) => sugHTML(s, false)).join("")}</div>`;
    h += `<div style="margin-top:12px">${codeHTML({ lang: v.language, code: v.code }, "Codul tău")}</div>`;
    return h;
  }

  function wireQuiz(card, m, quiz) {
    const box = $(".quiz", card); if (!box) return;
    const btns = $$(".quiz-opts button", box), why = $(".quiz-why", box);
    const reveal = (chosen) => {
      btns.forEach((b, i) => { b.disabled = true; if (i === quiz.answer) b.classList.add("right"); else if (i === chosen) b.classList.add("wrong"); });
      why.hidden = false;
      why.textContent = (chosen === undefined ? "" : chosen === quiz.answer ? "Corect! " : "Nu chiar. ") + quiz.why;
    };
    if (m.quiz_done) { reveal(undefined); return; }
    btns.forEach((b, i) => b.addEventListener("click", async () => {
      reveal(i);
      try { gained(await api("/api/quiz", { message_id: m.id, correct: i === quiz.answer }), "pentru răspunsul corect"); }
      catch (e) { onAuthLost(e); }
    }));
  }

  /* ------------------------------------------------------- plan card (GA) --- */
  function ring(pct, color) {
    const r = 22, C = 2 * Math.PI * r;
    return `<div class="ring"><svg viewBox="0 0 54 54"><circle class="track" cx="27" cy="27" r="${r}"/><circle class="val" cx="27" cy="27" r="${r}" stroke="${color}" data-len="${(Math.max(0, Math.min(1, pct)) * C).toFixed(1)}" data-c="${C.toFixed(1)}"/></svg></div>`;
  }
  function countUp(node, to, ms) {
    if (!ms || reduceMotion) { node.textContent = to; return; }
    const t0 = performance.now();
    const step = (t) => { const k = Math.min(1, (t - t0) / ms); node.textContent = Math.round(to * (1 - (1 - k) ** 3)); if (k < 1) requestAnimationFrame(step); };
    requestAnimationFrame(step);
  }
  function planCard(p, animate) {
    const el = document.createElement("article");
    el.className = "card glass";
    const seed = hashStr(p.chromosome.join("") + p.topic + p.level);
    const diffMax = Math.max(p.target_difficulty * 2, p.total_difficulty, 10);
    el.innerHTML = `<header class="card-head">
        <div class="plan-flake">${snowflakeSVG(seed, { stroke: 2.4 })}</div>
        <div><p class="eyebrow">Plan de studiu unic · ${esc(p.topic)} · ${esc(LEVEL_LABEL[p.level] || p.level)}</p>
          <h3>${p.selected.length} module, <em>${p.total_time} minute</em></h3></div>
        <div class="badge"><b>0</b><span>fitness / 100</span></div></header>
      <div class="stats">
        <div class="stat">${ring(p.total_time / p.max_time, "#8fd8ff")}<div><label>Timp folosit</label><strong>${p.total_time}<small> / ${p.max_time} min</small></strong></div></div>
        <div class="stat"><div class="stat-grow"><label>Dificultate vs țintă</label><strong>${p.total_difficulty}<small> / țintă ${p.target_difficulty}</small></strong>
          <div class="meter"><i data-w="${(p.total_difficulty / diffMax) * 100}"></i><u style="left:${(p.target_difficulty / diffMax) * 100}%"></u></div></div></div>
        <div class="stat">${ring(p.fitness / 100, "#6ee7c8")}<div><label>Evoluție</label><strong>${p.history.length - 1}<small> generații · ${p.params.population} planuri</small></strong></div></div>
      </div>
      <div class="modules">${p.selected.map((m, i) => `
        <div class="module" style="animation-delay:${animate ? 0.25 + i * 0.08 : 0}s"><span class="idx">${String(i + 1).padStart(2, "0")}</span>
          <div class="title"><span class="topic" style="color:${TOPIC_COLORS[m.topic] || "#fff"};background:${TOPIC_COLORS[m.topic] || "#ffffff"}1f">${esc(m.topic)}</span>${esc(m.title)}</div>
          <div class="dots" title="Dificultate ${m.difficulty}/10">${Array.from({ length: 10 }, (_, k) => `<i class="${k < m.difficulty ? "on" : ""}"></i>`).join("")}</div>
          <span class="dur">${m.duration_minutes} min</span></div>`).join("")}</div>
      <div class="sec-title">Cum a evoluat planul · ${p.modules.length} gene · mutație ${p.params.mutation * 100}%</div>
      <div class="evo">
        <div class="panel chart"><div class="panel-head"><span>Fitness pe generații</span>
          <span class="legend"><span><i style="background:#8fd8ff"></i>cel mai bun</span><span><i style="background:#a78bfa"></i>medie</span></span></div><div class="chart-svg"></div></div>
        <div class="panel"><div class="panel-head"><span>Populația de planuri</span><span class="gen-label">gen 0</span></div>
          <div class="genome"></div>
          <div class="player"><button class="icon-btn play" aria-label="Redă evoluția"><svg viewBox="0 0 24 24"><path d="M7 5l12 7-12 7z"/></svg></button>
            <input type="range" min="0" max="${p.history.length - 1}" value="0" aria-label="Generația" /><output>0 / ${p.history.length - 1}</output></div></div>
      </div>`;
    requestAnimationFrame(() => requestAnimationFrame(() => {
      $$(".ring .val", el).forEach((c) => c.style.strokeDasharray = `${c.dataset.len} ${c.dataset.c}`);
      $$(".meter i", el).forEach((i) => i.style.width = Math.min(100, i.dataset.w) + "%");
      countUp($(".badge b", el), p.fitness, animate ? 1400 : 0);
      const chart = buildChart($(".chart-svg", el), p.history, animate);
      const genome = buildGenome($(".genome", el), p);
      const slider = $(".player input", el), out = $(".player output", el), label = $(".gen-label", el), playBtn = $(".play", el);
      const last = p.history.length - 1;
      const show = (g) => { slider.value = g; paintRange(slider); out.textContent = `${g} / ${last}`; label.textContent = g === last ? "final" : `gen ${g}`; chart.cursor(g); genome.show(g); };
      let timer = null;
      const stopPlay = () => { clearInterval(timer); timer = null; playBtn.innerHTML = `<svg viewBox="0 0 24 24"><path d="M7 5l12 7-12 7z"/></svg>`; };
      const play = () => {
        if (timer) return stopPlay();
        let g = +slider.value >= last ? 0 : +slider.value;
        show(g);
        playBtn.innerHTML = `<svg viewBox="0 0 24 24"><path d="M8 5v14M16 5v14"/></svg>`;
        timer = setInterval(() => { g++; show(g); if (g >= last) stopPlay(); }, Math.max(70, 2600 / last));
      };
      slider.addEventListener("input", () => { stopPlay(); show(+slider.value); });
      playBtn.addEventListener("click", play);
      show(animate && !reduceMotion ? 0 : last);
      if (animate && !reduceMotion) setTimeout(play, 700);
    }));
    return el;
  }
  function buildChart(host, history, animate) {
    const W = Math.max(240, host.clientWidth || 400), H = 190, P = { l: 30, r: 10, t: 10, b: 22 };
    const n = history.length, x = (i) => P.l + (i / Math.max(1, n - 1)) * (W - P.l - P.r), y = (v) => P.t + (1 - v / 100) * (H - P.t - P.b);
    const line = (key) => history.map((h, i) => `${i ? "L" : "M"}${x(i).toFixed(1)} ${y(h[key]).toFixed(1)}`).join(" ");
    const gid = "cg" + (++uid);
    const ticksY = [0, 25, 50, 75, 100], stepX = Math.max(1, Math.ceil((n - 1) / 6));
    const ticksX = history.map((_, i) => i).filter((i) => i % stepX === 0 || i === n - 1);
    host.innerHTML = `<svg viewBox="0 0 ${W} ${H}">
      <defs><linearGradient id="${gid}" x1="0" y1="0" x2="0" y2="1"><stop offset="0" stop-color="#8fd8ff" stop-opacity=".35"/><stop offset="1" stop-color="#8fd8ff" stop-opacity="0"/></linearGradient></defs>
      <g class="grid">${ticksY.map((v) => `<line x1="${P.l}" x2="${W - P.r}" y1="${y(v)}" y2="${y(v)}"/>`).join("")}</g>
      <g class="axis">${ticksY.map((v) => `<text x="${P.l - 6}" y="${y(v) + 3}" text-anchor="end">${v}</text>`).join("")}${ticksX.map((i) => `<text x="${x(i)}" y="${H - 6}" text-anchor="middle">${i}</text>`).join("")}</g>
      <path d="${line("best")} L${x(n - 1)} ${y(0)} L${x(0)} ${y(0)} Z" fill="url(#${gid})" stroke="none" class="area"/>
      <path d="${line("avg")}" class="avg" fill="none"/><path d="${line("best")}" class="best" fill="none" pathLength="1"/>
      <line class="cursor" y1="${P.t}" y2="${H - P.b}"/><circle class="pt" r="4"/></svg>`;
    const svg = $("svg", host), cur = $(".cursor", svg), pt = $(".pt", svg);
    if (animate && !reduceMotion) {
      $(".best", svg).animate([{ strokeDasharray: "1", strokeDashoffset: 1 }, { strokeDasharray: "1", strokeDashoffset: 0 }], { duration: 1600, easing: "cubic-bezier(.6,.1,.2,1)", fill: "forwards" });
      $(".area", svg).animate([{ opacity: 0 }, { opacity: 1 }], { duration: 1600, delay: 400, fill: "both" });
    }
    svg.addEventListener("pointermove", (e) => {
      const b = svg.getBoundingClientRect(); const i = Math.round(((e.clientX - b.left) / b.width * W - P.l) / (W - P.l - P.r) * (n - 1));
      const h = history[Math.max(0, Math.min(n - 1, i))];
      tip(e, `<b>Generația ${h.generation}</b><br>cel mai bun: ${h.best}<br>medie: ${h.avg}`);
    });
    svg.addEventListener("pointerleave", hideTip);
    return { cursor(i) { const cx = x(i); cur.setAttribute("x1", cx); cur.setAttribute("x2", cx); pt.setAttribute("cx", cx); pt.setAttribute("cy", y(history[i].best)); } };
  }
  function buildGenome(host, p) {
    const n = p.modules.length;
    const fit = (c) => {
      let t = 0, d = 0, k = 0;
      c.forEach((g, i) => { if (g) { t += p.modules[i].duration_minutes; d += p.modules[i].difficulty; k++; } });
      return !k || t > p.max_time ? 0 : Math.max(1, 100 - Math.abs(p.target_difficulty - d) * 5);
    };
    const rows = p.history[0].population.length;
    host.innerHTML = Array.from({ length: rows }, () => `<div class="genome-row" style="grid-template-columns:repeat(${n},1fr)">${Array.from({ length: n }, (_, j) => `<div class="gene" data-j="${j}" style="height:${Math.max(5, Math.min(9, 180 / rows - 2))}px"></div>`).join("")}</div>`).join("");
    const rowEls = $$(".genome-row", host), last = p.history.length - 1;
    host.addEventListener("pointermove", (e) => {
      const g = e.target.closest(".gene"); if (!g) return hideTip();
      const m = p.modules[+g.dataset.j];
      tip(e, `<b>${esc(m.title)}</b><br>${esc(m.topic)} · ${m.difficulty}/10 · ${m.duration_minutes} min${p.chromosome[+g.dataset.j] ? "<br><span style='color:#ffd27a'>✓ în planul final</span>" : ""}`);
    });
    host.addEventListener("pointerleave", hideTip);
    return { show(gen) {
      const pop = p.history[gen].population;
      rowEls.forEach((row, r) => {
        const c = pop[r] || [];
        row.classList.toggle("elite", r === 0); row.classList.toggle("dead", fit(c) === 0); row.classList.toggle("col-hit", gen === last && r === 0);
        [...row.children].forEach((cell, j) => { cell.classList.toggle("on", !!c[j]); cell.classList.toggle("sel", !!p.chromosome[j]); });
      });
    } };
  }

  /* --------------------------------------------------------------- editor --- */
  const Editor = {
    cm: null, ta: null, ready: false, lineClasses: [], timer: null,
    ensure() {
      if (this.ready) return;
      this.ready = true;
      const host = $("#editor");
      const value = store.get("fulg.code." + state.lang) ?? EXAMPLES[state.lang].code;
      const run = () => runCode();
      if (window.CodeMirror) {
        this.cm = CodeMirror(host, {
          value, mode: LANG_MODE[state.lang], lineNumbers: true, indentUnit: 4, tabSize: 4, matchBrackets: true, autoCloseBrackets: true,
          styleActiveLine: true, gutters: ["CodeMirror-linenumbers", "fulg-gutter"], lineWrapping: false,
          extraKeys: { "Ctrl-Enter": run, "Cmd-Enter": run, Tab: (cm) => cm.somethingSelected() ? cm.indentSelection("add") : cm.replaceSelection("    ", "end") },
        });
        this.cm.on("change", () => this.changed());
      } else {
        this.ta = document.createElement("textarea");
        this.ta.className = "fallback"; this.ta.spellcheck = false; this.ta.value = value;
        this.ta.addEventListener("input", () => this.changed());
        this.ta.addEventListener("keydown", (e) => {
          if ((e.ctrlKey || e.metaKey) && e.key === "Enter") { e.preventDefault(); run(); }
          if (e.key === "Tab") { e.preventDefault(); this.ta.setRangeText("    ", this.ta.selectionStart, this.ta.selectionEnd, "end"); this.changed(); }
        });
        host.appendChild(this.ta);
      }
      $("#langSelect").value = state.lang;
      $("#fileName").textContent = LANG_FILE[state.lang];
      $("#stdin").value = store.get("fulg.stdin." + state.lang) ?? EXAMPLES[state.lang].stdin;
      analyzeNow();
    },
    get() { this.ensureSilently(); return this.cm ? this.cm.getValue() : this.ta ? this.ta.value : (store.get("fulg.code." + state.lang) ?? EXAMPLES[state.lang].code); },
    ensureSilently() {},
    set(v) { if (this.cm) this.cm.setValue(v); else if (this.ta) { this.ta.value = v; this.changed(); } },
    setMode(lang) { if (this.cm) this.cm.setOption("mode", LANG_MODE[lang]); },
    refresh() { this.cm?.refresh(); },
    changed() {
      store.set("fulg.code." + state.lang, this.get());
      $("#assistStatus").textContent = "scrii… analizez când faci o pauză"; $("#assistStatus").classList.add("busy");
      clearTimeout(this.timer);
      this.timer = setTimeout(analyzeNow, 800);
    },
    jump(line) {
      if (this.cm) {
        const l = Math.min(this.cm.lineCount() - 1, Math.max(0, line - 1));
        this.cm.setCursor(l, 0); this.cm.scrollIntoView({ line: l, ch: 0 }, 80); this.cm.focus();
        this.cm.addLineClass(l, "background", "line-flash");
        setTimeout(() => this.cm.removeLineClass(l, "background", "line-flash"), 1200);
      } else if (this.ta) {
        const lines = this.ta.value.split("\n"); let pos = 0;
        for (let i = 0; i < Math.min(line - 1, lines.length); i++) pos += lines[i].length + 1;
        this.ta.focus(); this.ta.setSelectionRange(pos, pos);
      }
    },
    marks(sugs) {
      if (!this.cm) return;
      this.cm.clearGutter("fulg-gutter");
      this.lineClasses.forEach((l) => this.cm.removeLineClass(l, "background", "line-error"));
      this.lineClasses = [];
      const rank = { error: 0, warning: 1, hint: 2, idea: 3 }, best = {};
      sugs.forEach((s) => { if (!best[s.line] || rank[s.severity] < rank[best[s.line].severity]) best[s.line] = s; });
      Object.values(best).forEach((s) => {
        const l = s.line - 1; if (l < 0 || l >= this.cm.lineCount()) return;
        const dot = document.createElement("div"); dot.className = "gmark " + s.severity; dot.title = s.title;
        this.cm.setGutterMarker(l, "fulg-gutter", dot);
        if (s.severity === "error") { this.cm.addLineClass(l, "background", "line-error"); this.lineClasses.push(l); }
      });
    },
    insertAfter(line, text) {
      if (this.cm) {
        const l = Math.min(this.cm.lineCount() - 1, line - 1);
        this.cm.replaceRange("\n" + text.replace(/\n$/, ""), { line: l, ch: this.cm.getLine(l).length });
        this.jump(line + 1);
      } else if (this.ta) {
        const lines = this.ta.value.split("\n"); lines.splice(line, 0, text.replace(/\n$/, "")); this.set(lines.join("\n"));
      }
    },
  };

  let analyzeSeq = 0;
  async function analyzeNow() {
    const seq = ++analyzeSeq;
    const status = $("#assistStatus");
    status.textContent = "analizez…"; status.classList.add("busy");
    let res;
    try { res = await api("/api/analyze", { language: state.lang, code: Editor.get(), level: state.level }); }
    catch (e) { if (onAuthLost(e)) return; status.textContent = "analiza nu a reușit"; return; }
    if (seq !== analyzeSeq) return;
    status.classList.remove("busy");
    const total = res.suggestions.length + res.requirements.length;
    status.textContent = total ? `${total} ${total === 1 ? "observație" : "observații"} · actualizat acum` : "totul arată bine";
    $("#assistMascot").innerHTML = mascotSVG(res.counts.error ? "wow" : total ? "think" : "happy");
    $("#assistSummary").textContent = res.summary;
    $("#assistList").innerHTML = res.requirements.map((r) => reqHTML(r, true)).join("") + res.suggestions.map((s) => sugHTML(s, true)).join("");
    $("#assistList").dataset.req = JSON.stringify(res.requirements);
    Editor.marks(res.suggestions);
  }

  async function runCode() {
    Editor.ensure();
    const out = $("#consoleOut"), meta = $("#runMeta"), btn = $("#runBtn");
    setConsoleTab("output");
    btn.classList.add("loading"); meta.className = "run-meta"; meta.textContent = state.lang === "python" ? "rulez…" : "compilez și rulez…";
    out.innerHTML = `<span class="muted">${meta.textContent}</span>`;
    try {
      const res = await api("/api/run", { language: state.lang, code: Editor.get(), stdin: $("#stdin").value });
      const r = res.result;
      let html = "";
      if (r.stage === "compile") html += `<span class="cmp">${esc(r.compile_output)}</span>`;
      else {
        if (r.compile_output) html += `<span class="cmp">${esc(r.compile_output)}</span>\n`;
        html += esc(r.stdout);
        if (r.stderr) html += `${r.stdout ? "\n" : ""}<span class="err">${esc(r.stderr)}</span>`;
        if (!r.stdout && !r.stderr) html += `<span class="muted">(programul nu a afișat nimic)</span>`;
      }
      out.innerHTML = html;
      meta.className = "run-meta " + (r.ok ? "ok" : "err");
      meta.textContent = r.stage === "compile" ? "eroare de compilare" : `${r.ok ? "✓" : "✕"} cod ieșire ${r.exit_code} · ${r.time_ms} ms`;
      gained(res, "pentru exercițiu");
    } catch (e) {
      if (onAuthLost(e)) return;
      out.innerHTML = `<span class="err">${esc(e.message)}</span>`; meta.className = "run-meta err"; meta.textContent = "eroare";
    } finally { btn.classList.remove("loading"); }
  }

  function setConsoleTab(t) {
    $$(".console-tabs button[data-ct]").forEach((b) => b.classList.toggle("on", b.dataset.ct === t));
    $("#consoleOut").hidden = t !== "output"; $("#stdin").hidden = t !== "stdin";
  }

  function switchLang(lang) {
    if (Editor.ready) store.set("fulg.code." + state.lang, Editor.get());
    store.set("fulg.stdin." + state.lang, $("#stdin").value);
    state.lang = lang; store.set("fulg.lang", lang);
    $("#fileName").textContent = LANG_FILE[lang];
    $("#topMeta").textContent = `${LANG_LABEL[lang]} · rulare locală`;
    if (Editor.ready) {
      Editor.setMode(lang);
      Editor.set(store.get("fulg.code." + lang) ?? EXAMPLES[lang].code);
      $("#stdin").value = store.get("fulg.stdin." + lang) ?? EXAMPLES[lang].stdin;
      analyzeNow();
    }
  }

  function openInCompiler(lang, code) {
    setView("code");
    if ($("#langSelect").value !== lang) { $("#langSelect").value = lang; switchLang(lang); }
    Editor.set(code);
    analyzeNow();
  }

  function attach() {
    const code = Editor.get();
    if (!code.trim()) { toast("Compilatorul e gol — scrie întâi niște cod."); return; }
    state.attached = { code, language: state.lang };
    $("#attached").hidden = false;
    $("#attachedText").textContent = `${LANG_LABEL[state.lang]} · ${code.split("\n").length} linii din compilator`;
    $("#attachBtn").classList.add("on");
    setMode("research");
  }
  function detach() {
    state.attached = null;
    $("#attached").hidden = true;
    $("#attachBtn").classList.remove("on");
  }

  /* ---------------------------------------------------------------- wiring --- */
  function initApp() {
    $("#views").addEventListener("click", (e) => { const b = e.target.closest("button[data-view]"); if (b) setView(b.dataset.view); });
    $("#levelSeg").addEventListener("click", (e) => { const b = e.target.closest("button"); if (b) { setLevel(b.dataset.level); updateMe(state.me); if (Editor.ready) analyzeNow(); } });
    $("#modeSeg").addEventListener("click", (e) => { const b = e.target.closest("button"); if (b) setMode(b.dataset.mode); });
    const inks = new ResizeObserver(() => { moveInk($("#views"), ".views-ink"); moveInk($("#levelSeg")); moveInk($("#modeSeg")); });
    [$("#composer"), $("#views"), $("#levelSeg"), $("#modeSeg")].forEach((el) => inks.observe(el));
    document.fonts?.ready.then(() => { moveInk($("#views"), ".views-ink"); moveInk($("#levelSeg")); moveInk($("#modeSeg")); });

    const tr = $("#timeRange"), gr = $("#genRange");
    const sync = () => { state.maxTime = +tr.value; state.generations = +gr.value; $("#timeVal").textContent = tr.value; $("#genVal").textContent = gr.value; paintRange(tr); paintRange(gr); };
    tr.addEventListener("input", sync); gr.addEventListener("input", sync); sync();

    const q = $("#question");
    q.addEventListener("input", () => { q.style.height = "auto"; q.style.height = Math.min(160, q.scrollHeight) + "px"; });
    q.addEventListener("keydown", (e) => { if (e.key === "Enter" && !e.shiftKey) { e.preventDefault(); ask(); } });
    $("#composer").addEventListener("submit", (e) => { e.preventDefault(); ask(); });
    $("#attachBtn").addEventListener("click", () => (state.attached ? detach() : attach()));
    $("#detach").addEventListener("click", detach);

    $("#newChat").addEventListener("click", () => { newConversation(); setView("chat"); q.focus(); });
    $("#menuBtn").addEventListener("click", () => $("#sidebar").classList.toggle("open"));
    $("#logout").addEventListener("click", async () => { await api("/api/logout", {}).catch(() => {}); token = null; store.del("fulg.token"); showAuth(); });

    $("#threads").addEventListener("click", (e) => {
      const del = e.target.closest("[data-del]");
      if (del) { e.stopPropagation(); if (confirm("Ștergi această conversație?")) deleteThread(+del.dataset.del); return; }
      const t = e.target.closest(".thread"); if (t) openThread(+t.dataset.id);
    });
    $("#threads").addEventListener("keydown", (e) => { const t = e.target.closest(".thread"); if (t && e.key === "Enter") openThread(+t.dataset.id); });

    $(".feature-cards").addEventListener("click", (e) => {
      const c = e.target.closest(".fcard"); if (!c) return;
      if (c.dataset.action === "code") setView("code");
      else { setMode(c.dataset.action); q.focus(); }
    });

    // delegated actions inside the feed and the assistant panel
    document.addEventListener("click", async (e) => {
      const askBtn = e.target.closest("[data-ask]");
      if (askBtn && !askBtn.closest(".thread")) { setMode("research"); ask(askBtn.dataset.ask); return; }
      const cb = e.target.closest(".codeblock");
      if (cb && e.target.closest("[data-copy]")) {
        try { await navigator.clipboard.writeText($("textarea", cb).value); toast("Cod copiat"); } catch { toast("Nu am putut copia"); }
        return;
      }
      if (cb && e.target.closest("[data-open]")) { openInCompiler(cb.dataset.lang, $("textarea", cb).value); return; }
      const rate = e.target.closest("[data-rate]");
      if (rate) {
        const box = rate.closest(".feedback"), mid = +box.dataset.mid;
        $$("[data-rate]", box).forEach((b) => b.classList.toggle("on", b === rate));
        api("/api/rate", { message_id: mid, rating: +rate.dataset.rate }).then(() => toast(+rate.dataset.rate === 1 ? "Mulțumesc! ❄" : "Mulțumesc — încerc să explic mai bine.")).catch(() => {});
        return;
      }
      const skel = e.target.closest("[data-skel]");
      if (skel) {
        const reqs = JSON.parse($("#assistList").dataset.req || "[]"), r = reqs.find((x) => x.line === +skel.dataset.skel);
        if (r) Editor.insertAfter(r.line, r.skeleton);
        return;
      }
      const jump = e.target.closest("#assistList .sug[data-line]");
      if (jump) Editor.jump(+jump.dataset.line);
    });

    $("#langSelect").addEventListener("change", (e) => switchLang(e.target.value));
    $("#runBtn").addEventListener("click", runCode);
    $("#resetCode").addEventListener("click", () => { Editor.set(EXAMPLES[state.lang].code); $("#stdin").value = EXAMPLES[state.lang].stdin; analyzeNow(); });
    $("#sendToChat").addEventListener("click", () => { attach(); setView("chat"); const qq = $("#question"); if (!qq.value) qq.value = "Poți să-mi verifici codul?"; qq.focus(); });
    $$(".console-tabs button[data-ct]").forEach((b) => b.addEventListener("click", () => setConsoleTab(b.dataset.ct)));
    $("#stdin").addEventListener("input", () => store.set("fulg.stdin." + state.lang, $("#stdin").value));
  }

  /* ---------------------------------------------------------------- boot --- */
  snowfall();
  initAuth();
  initApp();
  if (token) enterApp(); else showAuth();
})();