/* Lantern front end: no build step, no network beyond the local server. */
"use strict";

const $ = (sel, el = document) => el.querySelector(sel);
const view = $("#view");
const state = { modules: [], maps: [], byId: {}, ai: null };

const esc = s => String(s ?? "").replace(/[&<>"']/g, c => ({ "&": "&amp;", "<": "&lt;", ">": "&gt;", '"': "&quot;", "'": "&#39;" }[c]));
const api = async (path, opts) => {
  const r = await fetch(path, opts);
  if (!r.ok) {
    const msg = await r.json().then(j => j.error).catch(() => null);
    throw new Error(msg || `${r.status} ${path}`);
  }
  return r.json();
};
const mod = id => state.byId[id] || { title: id, color: "#888" };
const grade = g => `<span class="g g${esc(g)}" title="${{ A: "Official / consensus guidance", B: "Established practice", C: "Traditional or anecdotal: use with care" }[g] || ""}">${esc(g)}</span>`;
const modTag = m => `<span class="modtag" style="--c:${esc(mod(m).color)}">${esc(mod(m).title)}</span>`;
const impPill = a => a.status === "imported" ? '<span class="pill imp" title="Imported automatically from the source document. Not yet reviewed by a person: check the original before relying on it.">imported · unreviewed</span>' : "";
const NOTICE_HTML = `
  <p><strong>Lantern is general reference information, not medical advice.</strong> It is not a substitute for training, a doctor or emergency services. In an emergency, call your local emergency number first.</p>
  <ul>
    <li><strong>Original articles</strong> are checked against the sources cited at the bottom of each one. The medical articles have <strong>not yet been reviewed by a clinician</strong>.</li>
    <li><strong>Imported articles</strong> (labelled "imported · unreviewed") are copied word for word from US government documents. The US Army first aid manual is written for military settings.</li>
    <li>There is no AI in search or answers: nothing is generated while you use Lantern. The optional Ask feature uses a local AI only if you install one yourself, and only quotes the library.</li>
  </ul>
  <p>Use your judgement, check the cited sources, and get trained in first aid if you can.</p>`;
const isMedical = a => a.module === "first-aid" ||
  /survival medicine|first aid|medical|casualty/i.test(`${a.title} ${(a.sources || []).join(" ")}`);
const mb = n => n >= 1e6 ? `${(n / 1e6).toFixed(1)} MB` : `${Math.max(1, Math.round(n / 1e3))} KB`;
const snippet = s => esc(s).replace(/\u0002/g, "<mark>").replace(/\u0003/g, "</mark>");

/* ---------------- Markdown (small, safe subset) ---------------- */
function inline(src, ctx) {
  return src.split(/(`[^`]+`)/).map(part => {
    if (part.length > 1 && part.startsWith("`") && part.endsWith("`")) return `<code>${esc(part.slice(1, -1))}</code>`;
    let t = esc(part);
    t = t.replace(/\[\[([a-z0-9][a-z0-9-]*)(?:\|([^\]]+))?\]\]/g, (m, id, label) =>
      `<a class="wl" href="#/a/${id}">${label || esc(ctx.links[id] || id.replace(/-/g, " "))}</a>`);
    t = t.replace(/\[([^\]]+)\]\((https?:\/\/[^)\s]+)\)/g, '<a href="$2" target="_blank" rel="noopener noreferrer">$1</a>');
    t = t.replace(/\*\*([^*]+)\*\*/g, "<strong>$1</strong>");
    t = t.replace(/(^|[\s(])\*([^*\s][^*]*)\*/g, "$1<em>$2</em>");
    return t;
  }).join("");
}

function markdown(md, ctx) {
  const lines = md.replace(/\r/g, "").split("\n");
  let html = "", i = 0, checkN = 0;
  const para = [];
  const flush = () => { if (para.length) { html += `<p>${inline(para.join(" "), ctx)}</p>`; para.length = 0; } };
  while (i < lines.length) {
    const line = lines[i];
    if (/^```/.test(line)) {
      flush();
      const buf = [];
      for (i++; i < lines.length && !/^```/.test(lines[i]); i++) buf.push(lines[i]);
      html += `<pre><code>${esc(buf.join("\n"))}</code></pre>`;
      i++; continue;
    }
    let m;
    if ((m = line.match(/^(#{2,4})\s+(.*)/))) {
      flush();
      const lvl = m[1].length;
      const id = m[2].toLowerCase().replace(/[^a-z0-9]+/g, "-");
      html += `<h${lvl} id="s-${id}">${inline(m[2], ctx)}</h${lvl}>`;
      i++; continue;
    }
    if ((m = line.match(/^!\[([^\]]*)\]\(([^)\s]+)\)\s*$/))) {
      flush();
      html += `<figure><img loading="lazy" src="/api/asset/${encodeURIComponent(ctx.module)}/${encodeURIComponent(m[2])}" alt="${esc(m[1])}"><figcaption>${esc(m[1])}</figcaption></figure>`;
      i++; continue;
    }
    if (/^>/.test(line)) {
      flush();
      const buf = [];
      while (i < lines.length && /^>/.test(lines[i])) buf.push(lines[i++].replace(/^>\s?/, ""));
      const danger = /^!\s*/.test(buf[0]);
      if (danger) buf[0] = buf[0].replace(/^!\s*/, "");
      html += `<blockquote class="${danger ? "danger" : ""}"><p>${inline(buf.join(" "), ctx)}</p></blockquote>`;
      continue;
    }
    if (/^\|/.test(line)) {
      flush();
      const rows = [];
      while (i < lines.length && /^\|/.test(lines[i])) rows.push(lines[i++]);
      const cells = r => r.trim().replace(/^\|/, "").replace(/(?<!\\)\|\s*$/, "").split(/(?<!\\)\|/).map(c => c.trim().replace(/\\\|/g, "|"));
      const head = cells(rows[0]);
      const body = rows.slice(/^\|[\s:|-]+\|?\s*$/.test(rows[1] || "") ? 2 : 1);
      html += `<table><thead><tr>${head.map(c => `<th>${inline(c, ctx)}</th>`).join("")}</tr></thead><tbody>` +
        body.map(r => `<tr>${cells(r).map(c => `<td>${inline(c, ctx)}</td>`).join("")}</tr>`).join("") + "</tbody></table>";
      continue;
    }
    if (/^\s*- \[[ xX]\] /.test(line)) {
      flush();
      html += '<ul class="check">';
      while (i < lines.length && /^\s*- \[[ xX]\] /.test(lines[i])) {
        const txt = lines[i++].replace(/^\s*- \[[ xX]\] /, "");
        html += `<li data-n="${checkN}"><input type="checkbox" id="ck${checkN}" data-n="${checkN}"><span><label for="ck${checkN}">${inline(txt, ctx)}</label></span></li>`;
        checkN++;
      }
      html += "</ul>";
      continue;
    }
    if (/^\s*([-*]|\d+\.) /.test(line)) {
      flush();
      const ordered = /^\s*\d+\. /.test(line);
      const tag = ordered ? "ol" : "ul";
      html += `<${tag}>`;
      const baseIndent = line.match(/^\s*/)[0].length;
      while (i < lines.length && /^\s*([-*]|\d+\.) /.test(lines[i]) && !/^\s*- \[[ xX]\] /.test(lines[i])
             && lines[i].match(/^\s*/)[0].length <= baseIndent + 1) {
        let item = lines[i++].replace(/^\s*([-*]|\d+\.) /, "");
        while (i < lines.length && /^\s{2,}\S/.test(lines[i]) && !/^\s*([-*]|\d+\.) /.test(lines[i])) item += " " + lines[i++].trim();
        let sub = "";
        while (i < lines.length && /^\s*([-*]|\d+\.) /.test(lines[i]) && lines[i].match(/^\s*/)[0].length >= baseIndent + 2) {
          const nested = /^\s*\d+\. /.test(lines[i]) ? "ol" : "ul";
          sub += `<${nested}><li>${inline(lines[i++].replace(/^\s*([-*]|\d+\.) /, ""), ctx)}</li>`;
          while (i < lines.length && /^\s*([-*]|\d+\.) /.test(lines[i]) && lines[i].match(/^\s*/)[0].length >= baseIndent + 2)
            sub += `<li>${inline(lines[i++].replace(/^\s*([-*]|\d+\.) /, ""), ctx)}</li>`;
          sub += `</${nested}>`;
        }
        html += `<li>${inline(item, ctx)}${sub}</li>`;
      }
      html += `</${tag}>`;
      continue;
    }
    if (!line.trim()) { flush(); i++; continue; }
    para.push(line.trim());
    i++;
  }
  flush();
  return { html, checkN };
}

/* ---------------- routing ---------------- */
const routes = [
  [/^#\/?$/, home],
  [/^#\/search\?(.*)$/, m => search(new URLSearchParams(m[1]))],
  [/^#\/a\/([a-z0-9-]+)(?:\?.*)?$/, m => article(m[1])],
  [/^#\/browse(?:\/([a-z0-9-]+))?$/, m => browse(m[1])],
  [/^#\/checklists$/, checklists],
  [/^#\/modules$/, modulesView],
  [/^#\/about$/, aboutView],
  [/^#\/map$/, mapView],
  [/^#\/ask(?:\?(.*))?$/, m => askView(new URLSearchParams(m[1] || ""))],
];

async function router() {
  const h = location.hash || "#/";
  if (mapState.cleanup) { mapState.cleanup(); mapState.cleanup = null; }
  document.querySelectorAll(".tabs a").forEach(a => a.classList.toggle("on", h.startsWith(`#/${a.dataset.tab}`)));
  document.body.classList.toggle("on-ask", h.startsWith("#/ask"));
  document.title = "Lantern: offline field library";   // article pages set their own title
  for (const [re, fn] of routes) {
    const m = h.match(re);
    if (m) {
      try { await fn(m); } catch (e) { view.innerHTML = `<p class="empty">Something went wrong: ${esc(e.message)}</p>`; }
      window.scrollTo(0, 0);
      return;
    }
  }
  view.innerHTML = '<p class="empty">Page not found.</p>';
}

/* ---------------- views ---------------- */
function home() {
  if (!state.modules.length) {
    view.innerHTML = `
      <section class="hero"><h1>Welcome to Lantern.</h1>
      <p>Lantern is installed and running on this computer, but no modules are installed yet. Modules are the libraries of articles: first aid, survival, food, repair and power, electronics and coding. Download them once while you are online; after that everything works offline.</p></section>
      <div class="tools" style="margin-top:18px"><a class="btn primary" href="#/modules">Get modules</a></div>`;
    return;
  }
  const total = state.modules.reduce((n, m) => n + Number(m.articles), 0);
  const quick = [
    ["severe bleeding tourniquet", "Severe bleeding", true], ["CPR adult", "CPR", true], ["choking", "Choking", true],
    ["purify water bleach", "Make water safe"], ["generator carbon monoxide", "Generator safety"], ["power outage food fridge", "Food in an outage"],
    ["LED resistor", "LED resistor"], ["git undo commit", "Undo a git commit"], ["etch PCB", "Etch a PCB"],
  ];
  view.innerHTML = `
    <section class="hero">
      <h1>Know what to do when it counts.</h1>
      <p>An offline library of ${total} vetted articles in ${state.modules.length} modules. Every article is graded by how strong its evidence is and cites its sources. Search it, print the checklists, map your rally points, and ask a local AI if you have one.</p>
    </section>
    <div class="quick">${quick.map(([q, label, urgent]) => `<a class="${urgent ? "urgent" : ""}" href="#/search?q=${encodeURIComponent(q)}">${esc(label)}</a>`).join("")}</div>
    <h2 class="sec">Modules</h2>
    <div class="grid">${state.modules.map(m => `
      <a class="card" href="#/browse/${esc(m.id)}" style="--c:${esc(m.color)}">
        <h3>${esc(m.title)}</h3><p>${esc(m.description)}</p>
        <div class="meta">${m.articles} articles · ${m.checklists} checklists · v${esc(m.version)}</div>
      </a>`).join("") || '<p class="empty">No modules yet. Run <code>python build_module.py --all</code>.</p>'}
    </div>
    <h2 class="sec">How evidence is graded</h2>
    <div class="grid">
      <div class="card" style="--c:var(--gA)"><h3>${grade("A")} Official / consensus</h3><p>Government manuals, standards bodies, major medical guidelines, official documentation.</p></div>
      <div class="card" style="--c:var(--gB)"><h3>${grade("B")} Established practice</h3><p>Field manuals, long-standing trade practice, expert consensus without a formal standard.</p></div>
      <div class="card" style="--c:var(--gC)"><h3>${grade("C")} Traditional / anecdotal</h3><p>Folk use or field lore. Included where useful and always flagged. Filter it out with the evidence menu.</p></div>
    </div>`;
}

async function search(params) {
  const q = params.get("q") || "";
  $("#q").value = q;
  const qs = new URLSearchParams({ q, module: $("#fModule").value, grade: $("#fGrade").value });
  view.innerHTML = `<p class="note"><span class="spin"></span> Searching…</p>`;
  const data = await api(`/api/search?${qs}`);
  const res = data.results;
  view.innerHTML = `
    <h2 class="sec">${res.length} result${res.length === 1 ? "" : "s"} for “${esc(q)}”</h2>
    <div class="results">${res.map(r => `
      <a class="hit" href="#/a/${esc(r.id)}${r.heading ? "?s=" + encodeURIComponent(r.heading) : ""}">
        <div class="t">${grade(r.grade)} ${esc(r.title)} ${r.kind === "checklist" ? '<span class="pill">checklist</span>' : ""} ${impPill(r)}</div>
        <div class="where">${modTag(r.module)}${r.heading ? " › " + esc(r.heading) : ""}</div>
        <div class="sum">${esc(r.summary)}</div>
        <div class="s">${snippet(r.snippet)}</div>
      </a>`).join("") || `<p class="empty">Nothing matched. Try fewer or simpler words, or <a href="#/ask?q=${encodeURIComponent(q)}">ask the local AI</a>.</p>`}
    </div>`;
}

async function article(id) {
  const [a, g] = await Promise.all([api(`/api/article/${id}`), api(`/api/graph/${id}`)]);
  const { html, checkN } = markdown(a.body, { module: a.module, links: a.link_titles });
  view.innerHTML = `
    <div class="art">
      <article>
        <div class="crumbs">${modTag(a.module)} <span class="gradeTag">${grade(a.grade)} evidence</span>
          ${a.kind === "checklist" ? '<span class="pill">checklist</span>' : ""} ${impPill(a)}</div>
        ${a.status === "imported" ? '<div class="note" style="margin-top:8px">This article was imported automatically from the source below and has not been reviewed yet. Formatting may be rough; check the original document before relying on it.</div>' : ""}
        <h1>${esc(a.title)}</h1>
        ${a.summary ? `<p class="lede">${esc(a.summary)}</p>` : ""}
        ${isMedical(a) ? `<div class="medical-note" role="note"><strong>Not medical advice.</strong> In an emergency, call your local emergency number first. ${a.status === "imported"
          ? "This text is copied from the government source cited below"
          + (/4-02\.11/.test(a.sources.join(" ")) ? ", which is written for military settings" : "") + ", and its conversion has not been reviewed."
          : "This article follows the sources cited below but has not yet been reviewed by a clinician."} <a href="#/about">More</a></div>` : ""}
        ${a.caution ? `<div class="caution">⚠ ${esc(a.caution)}</div>` : ""}
        <div class="body">${html}</div>
        ${checkN ? `<div class="progress" aria-hidden="true"><div id="prog"></div></div>` : ""}
        <div class="tools">
          <button onclick="window.print()">Print ${a.kind === "checklist" ? "card" : "page"}</button>
          ${checkN ? '<button id="resetChecks">Clear ticks</button>' : ""}
          <a class="btn" href="#/ask?q=${encodeURIComponent(a.title)}">Ask about this</a>
        </div>
        ${a.sources.length ? `<div class="sources"><strong>Sources</strong><ol>${a.sources.map(s => `<li>${inline(s, { links: {} })}</li>`).join("")}</ol></div>` : ""}
      </article>
      <aside>
        <div class="panel"><h4>Knowledge map</h4>${graphSvg(g)}</div>
        <div class="panel rel"><h4>Related</h4>${g.nodes.slice(1).map(n =>
          `<a href="#/a/${esc(n.id)}">${esc(n.title)}<br><small>${esc(mod(n.module).title)} · ${esc(n.reason)}</small></a>`).join("") || '<span class="note">No related articles yet.</span>'}</div>
      </aside>
    </div>`;
  document.title = `${a.title} · Lantern`;
  if (checkN) wireChecks(id, checkN);
  const s = new URLSearchParams(location.hash.split("?")[1] || "").get("s");
  if (s) document.getElementById("s-" + s.toLowerCase().replace(/[^a-z0-9]+/g, "-"))?.scrollIntoView({ block: "start" });
}

function wireChecks(id, total) {
  const key = `lantern.check.${id}`;
  const saved = new Set(JSON.parse(localStorage.getItem(key) || "[]"));
  const update = () => {
    view.querySelectorAll("ul.check li").forEach(li => li.classList.toggle("done", saved.has(+li.dataset.n)));
    const p = $("#prog"); if (p) p.style.width = `${(saved.size / total) * 100}%`;
  };
  view.querySelectorAll("ul.check input").forEach(cb => {
    cb.checked = saved.has(+cb.dataset.n);
    cb.addEventListener("change", () => {
      cb.checked ? saved.add(+cb.dataset.n) : saved.delete(+cb.dataset.n);
      localStorage.setItem(key, JSON.stringify([...saved]));
      update();
    });
  });
  $("#resetChecks")?.addEventListener("click", () => {
    saved.clear(); localStorage.removeItem(key);
    view.querySelectorAll("ul.check input").forEach(cb => (cb.checked = false)); update();
  });
  update();
}

function graphSvg(full) {
  const g = { ...full, nodes: full.nodes.slice(0, 9) };
  const W = 320, H = 250, cx = W / 2, cy = H / 2, n = g.nodes.length - 1;
  const wrap = (t, max = 14) => {
    const words = t.split(" "), out = [""];
    for (const w of words) (out[out.length - 1] + " " + w).trim().length > max && out[out.length - 1] ? out.push(w) : (out[out.length - 1] = (out[out.length - 1] + " " + w).trim());
    return out.slice(0, 2);
  };
  const pos = g.nodes.slice(1).map((node, i) => {
    const ang = -Math.PI / 2 + (i / Math.max(n, 1)) * Math.PI * 2;
    const r = n > 7 && i % 2 ? 0.78 : 1;
    return { ...node, x: cx + Math.cos(ang) * r * 72, y: cy + Math.sin(ang) * r * 92 };
  });
  const color = m => g.colors[m] || "#888";
  const label = (t, x, y, anchor) => wrap(t).map((ln, k) => `<text x="${x}" y="${y + k * 12}" text-anchor="${anchor}">${esc(ln)}</text>`).join("");
  return `<svg viewBox="0 0 ${W} ${H}" role="img" aria-label="Related articles">
    ${pos.map(p => `<line x1="${cx}" y1="${cy}" x2="${p.x}" y2="${p.y}" stroke="${color(p.module)}" stroke-opacity=".45" stroke-width="${p.reason === "shares topics" ? 1 : 2}" ${p.reason === "shares topics" ? 'stroke-dasharray="3 3"' : ""}/>`).join("")}
    <circle cx="${cx}" cy="${cy}" r="11" fill="${color(g.nodes[0].module)}"/>
    ${label(g.nodes[0].title, cx, cy + 24, "middle")}
    ${pos.map(p => {
      const anchor = p.x < cx - 20 ? "end" : p.x > cx + 20 ? "start" : "middle";
      const dx = anchor === "end" ? -9 : anchor === "start" ? 9 : 0, dy = anchor === "middle" ? (p.y < cy ? -10 : 18) : 4;
      return `<a href="#/a/${esc(p.id)}"><circle cx="${p.x}" cy="${p.y}" r="6.5" fill="${color(p.module)}"><title>${esc(p.title)} (${esc(p.reason)})</title></circle>${label(p.title, p.x + dx, p.y + dy, anchor)}</a>`;
    }).join("")}
  </svg>`;
}

async function browse(moduleId) {
  const qs = moduleId ? `?module=${encodeURIComponent(moduleId)}` : "";
  const { items } = await api(`/api/browse${qs}`);
  const groups = {};
  items.forEach(a => (groups[a.module] ||= []).push(a));
  const card = (a, m) => `
      <a class="card" href="#/a/${esc(a.id)}" style="--c:${esc(mod(m).color)}">
        <h3>${esc(a.title)}</h3><p>${esc(a.summary)}</p>
        <div class="meta">${grade(a.grade)} ${a.kind === "checklist" ? '<span class="pill">checklist</span>' : ""} ${impPill(a)}</div>
      </a>`;
  view.innerHTML = Object.entries(groups).map(([m, list]) => {
    const curated = list.filter(a => a.status !== "imported"), imported = list.filter(a => a.status === "imported");
    const shownImports = moduleId ? imported : imported.slice(0, 6);
    return `
    <h2 class="sec" style="color:${esc(mod(m).color)}">${esc(mod(m).title)}</h2>
    ${moduleId ? `<p class="note" style="margin-top:-4px">${esc(mod(m).description)}</p>` : ""}
    <div class="grid">${curated.map(a => card(a, m)).join("")}</div>
    ${imported.length ? `<h2 class="sec">Imported from source documents (${imported.length})${!moduleId && imported.length > 6 ? ` · <a href="#/browse/${esc(m)}">see all</a>` : ""}</h2>
      <div class="grid">${shownImports.map(a => card(a, m)).join("")}</div>` : ""}`;
  }).join("") || '<p class="empty">No articles. <a href="#/modules">Get modules</a>.</p>';
}

/* ---------------- modules: install, update, remove ---------------- */
async function modulesView() {
  view.innerHTML = `<section class="hero"><h1>Modules</h1><p>Each module is a single file in your modules folder. Download them once while online; they then work offline for good.</p></section>
    <p class="note" style="margin-top:14px"><span class="spin"></span> Checking for modules…</p>`;
  const c = await api("/api/catalog");
  const installed = Object.fromEntries(c.installed.map(m => [m.id, m]));
  const avail = c.online ? c.modules : [];
  const missing = avail.filter(m => !m.installed_version || m.update);
  const row = m => {
    const have = installed[m.id];
    const action = !m.installed_version ? `<button class="primary" data-install="${esc(m.id)}">Install</button>`
      : m.update ? `<button class="primary" data-install="${esc(m.id)}">Update to v${esc(m.version)}</button>`
      : `<span class="pill" style="border-color:var(--gA);color:var(--gA)">Installed</span>`;
    return `<div class="card modrow" style="--c:${esc(m.color || "#888")}">
      <div><h3>${esc(m.title)}</h3><p>${esc(m.description)}</p>
      <div class="meta">${m.articles} articles${m.imported ? ` (${m.imported} imported)` : ""} · ${mb(m.size)} · v${esc(m.version)}${have && have.version !== m.version ? ` · you have v${esc(have.version)}` : ""}</div></div>
      <div class="modact">${action}${have ? `<button class="x" data-remove="${esc(m.id)}" title="Remove this module">Remove</button>` : ""}</div></div>`;
  };
  const localOnly = c.installed.filter(m => !avail.some(a => a.id === m.id));
  view.innerHTML = `
    <section class="hero"><h1>Modules</h1><p>Each module is a single file in your modules folder. Download them once while online; they then work offline for good.</p></section>
    ${c.online ? "" : `<div class="caution" style="margin-top:16px">${esc(c.error)}</div>`}
    ${missing.length > 1 ? `<div class="tools"><button class="primary" id="installAll">${missing.every(m => m.update) ? "Update all" : missing.some(m => m.update) ? "Install and update all" : "Install all"} (${missing.length}, ${mb(missing.reduce((n, m) => n + m.size, 0))})</button></div>` : ""}
    <div class="results" style="margin-top:16px">${avail.map(row).join("")}
      ${localOnly.map(m => row({ ...m, installed_version: m.version, update: false, size: m.size })).join("")}</div>
    <p class="note" style="margin-top:18px">Modules folder: <code>${esc(c.folder)}</code>. You can also copy <code>.lkm</code> files there by hand, for example from a USB stick, then reload this page.</p>
    <div id="modMsg"></div>`;
  const run = async (ids, verb) => {
    view.querySelectorAll("button").forEach(b => (b.disabled = true));
    for (const id of ids) {
      $("#modMsg").innerHTML = `<p class="note"><span class="spin"></span> ${verb} ${esc(mod(id).title || id)}…</p>`;
      try {
        await api(`/api/${verb === "Removing" ? "remove" : "install"}`, { method: "POST", headers: { "Content-Type": "application/json" }, body: JSON.stringify({ id }) });
      } catch (e) {
        $("#modMsg").innerHTML = `<div class="caution">Could not finish ${esc(id)}: ${esc(e.message)}</div>`;
        return;
      }
    }
    await refreshModules();
    modulesView();
  };
  view.querySelectorAll("[data-install]").forEach(b => (b.onclick = () => run([b.dataset.install], "Installing")));
  view.querySelectorAll("[data-remove]").forEach(b => (b.onclick = () => {
    if (confirm("Remove this module from this computer? You can download it again later.")) run([b.dataset.remove], "Removing");
  }));
  $("#installAll")?.addEventListener("click", () => run(missing.map(m => m.id), "Installing"));
}

async function refreshModules() {
  const data = await api("/api/modules");
  state.modules = data.modules; state.maps = data.maps; state.byId = {};
  state.modules.forEach(m => (state.byId[m.id] = m));
  $("#fModule").innerHTML = '<option value="">All modules</option>' + state.modules.map(m => `<option value="${esc(m.id)}">${esc(m.title)}</option>`).join("");
}

async function checklists() {
  const { items } = await api(`/api/browse?kind=checklist`);
  view.innerHTML = `
    <section class="hero"><h1>Checklists</h1><p>Tick items as you go. Ticks are saved in this browser. Use “Print card” on any checklist to make a paper copy for your kit.</p></section>
    <div class="grid" style="margin-top:18px">${items.map(a => {
      const done = JSON.parse(localStorage.getItem(`lantern.check.${a.id}`) || "[]").length;
      return `<a class="card" href="#/a/${esc(a.id)}" style="--c:${esc(mod(a.module).color)}">
        <h3>${esc(a.title)}</h3><p>${esc(a.summary)}</p>
        <div class="meta">${modTag(a.module)} · ${done ? `${done} ticked` : "not started"}</div></a>`;
    }).join("")}</div>`;
}

/* ---------------- offline map ---------------- */
const mapState = { cleanup: null };
const PIN_COLORS = { rally: "#b5521b", water: "#2f5f9e", shelter: "#2f7d4f", hazard: "#b42318", cache: "#7a4fb0", other: "#555" };

function mapView() {
  const maps = state.maps.filter(m => m.raster);
  const loadPins = () => JSON.parse(localStorage.getItem("lantern.pins") || "[]");
  const savePins = p => localStorage.setItem("lantern.pins", JSON.stringify(p));
  let pins = loadPins();
  view.innerHTML = `
    <div class="mapwrap">
      <div class="mapbox" id="mapbox">
        <canvas id="map"></canvas>
        <div class="mapbar">
          ${maps.length ? `<select id="mapSel">${maps.map(m => `<option value="${esc(m.id)}">${esc(m.name)}</option>`).join("")}</select>` : ""}
          <button id="addPin">+ Pin</button>
          <select id="pinType">${Object.keys(PIN_COLORS).map(k => `<option>${k}</option>`).join("")}</select>
          <button id="zin" aria-label="Zoom in">+</button><button id="zout" aria-label="Zoom out">−</button>
        </div>
        <div class="attrib" id="attrib"></div>
        <div class="coords" id="coords"></div>
      </div>
      <aside>
        <div class="panel"><h4>Your pins</h4><div class="pins" id="pinList"></div>
          <div class="tools"><button id="goto">Go to coords</button><button id="exp">Export</button><label class="btn">Import<input id="imp" type="file" accept=".json" hidden></label></div></div>
        <div class="panel note">${maps.length ? `${maps.length} offline map${maps.length > 1 ? "s" : ""} loaded.` :
          `<strong>No offline map loaded yet.</strong> You can still drop pins on the coordinate grid. To see real maps, put a raster <code>.mbtiles</code> file in the <code>maps/</code> folder and restart. The README explains how to make one for your area.`}
          <br><br>Pins are saved in this browser. Export them to keep a copy.</div>
      </aside>
    </div>`;

  const canvas = $("#map"), ctx = canvas.getContext("2d"), box = $("#mapbox");
  const cache = new Map();
  let cur = maps[0] || null;
  let z = cur ? Math.max(cur.minzoom, Math.min(cur.maxzoom, 4)) : 2;
  let center = { lat: 20, lon: 0 };
  if (cur?.center) { const [lon, lat, cz] = cur.center.split(",").map(Number); center = { lat, lon }; if (!isNaN(cz)) z = cz; }
  else if (cur?.bounds) { const [w, s, e, n] = cur.bounds.split(",").map(Number); center = { lat: (s + n) / 2, lon: (w + e) / 2 }; }
  if (pins.length && !cur) center = { lat: pins[0].lat, lon: pins[0].lon };
  let adding = false, drag = null, dpr = 1;

  const TS = 256;
  const project = (lat, lon, zz) => {
    const s = TS * 2 ** zz, r = Math.PI / 180, sl = Math.sin(Math.max(-85.0511, Math.min(85.0511, lat)) * r);
    return { x: (lon + 180) / 360 * s, y: (0.5 - Math.log((1 + sl) / (1 - sl)) / (4 * Math.PI)) * s };
  };
  const unproject = (x, y, zz) => {
    const s = TS * 2 ** zz;
    return { lon: x / s * 360 - 180, lat: Math.atan(Math.sinh(Math.PI * (1 - 2 * y / s))) * 180 / Math.PI };
  };
  const toScreen = (lat, lon) => {
    const c = project(center.lat, center.lon, z), p = project(lat, lon, z);
    return { x: p.x - c.x + canvas.clientWidth / 2, y: p.y - c.y + canvas.clientHeight / 2 };
  };
  const fromScreen = (sx, sy) => {
    const c = project(center.lat, center.lon, z);
    return unproject(c.x + sx - canvas.clientWidth / 2, c.y + sy - canvas.clientHeight / 2, z);
  };

  function tile(zz, x, y) {
    const key = `${cur.id}/${zz}/${x}/${y}`;
    if (!cache.has(key)) {
      const img = new Image();
      img.onload = draw; img.onerror = () => { img.failed = true; };
      img.src = `/api/tiles/${encodeURIComponent(cur.id)}/${zz}/${x}/${y}`;
      cache.set(key, img);
    }
    const img = cache.get(key);
    return img.complete && !img.failed && img.naturalWidth ? img : null;
  }

  function draw() {
    const w = canvas.clientWidth, h = canvas.clientHeight;
    ctx.setTransform(dpr, 0, 0, dpr, 0, 0);
    ctx.fillStyle = "#dfe7ea"; ctx.fillRect(0, 0, w, h);
    const c = project(center.lat, center.lon, z);
    if (cur) {
      const tz = Math.max(cur.minzoom, Math.min(cur.maxzoom, Math.round(z)));
      const scale = 2 ** (z - tz), size = TS * scale, n = 2 ** tz;
      const ox = c.x / scale - w / 2 / scale, oy = c.y / scale - h / 2 / scale;
      for (let ty = Math.floor(oy / TS); ty <= Math.floor((oy + h / scale) / TS); ty++) {
        if (ty < 0 || ty >= n) continue;
        for (let tx = Math.floor(ox / TS); tx <= Math.floor((ox + w / scale) / TS); tx++) {
          const wx = ((tx % n) + n) % n, img = tile(tz, wx, ty);
          if (img) ctx.drawImage(img, (tx * TS - ox) * scale, (ty * TS - oy) * scale, size + 0.5, size + 0.5);
        }
      }
    }
    // graticule
    const step = [30, 30, 20, 10, 10, 5, 2, 1, 1, 0.5, 0.25, 0.1, 0.05, 0.02, 0.01, 0.005, 0.002, 0.001][Math.max(0, Math.min(17, Math.floor(z)))];
    const tl = fromScreen(0, 0), br = fromScreen(w, h);
    ctx.strokeStyle = cur ? "rgba(0,0,0,.12)" : "rgba(40,70,90,.25)"; ctx.lineWidth = 1;
    ctx.fillStyle = "rgba(30,50,60,.65)"; ctx.font = "11px ui-monospace, Consolas, monospace";
    for (let lon = Math.ceil(tl.lon / step) * step; lon <= br.lon; lon += step) {
      const x = toScreen(0, lon).x; ctx.beginPath(); ctx.moveTo(x, 0); ctx.lineTo(x, h); ctx.stroke();
      if (!cur) ctx.fillText(`${+lon.toFixed(3)}°`, x + 3, 12);
    }
    for (let lat = Math.ceil(br.lat / step) * step; lat <= tl.lat; lat += step) {
      const y = toScreen(lat, 0).y; ctx.beginPath(); ctx.moveTo(0, y); ctx.lineTo(w, y); ctx.stroke();
      if (!cur) ctx.fillText(`${+lat.toFixed(3)}°`, 3, y - 3);
    }
    // pins
    for (const p of pins) {
      const s = toScreen(p.lat, p.lon);
      if (s.x < -50 || s.y < -50 || s.x > w + 50 || s.y > h + 50) continue;
      ctx.fillStyle = PIN_COLORS[p.type] || "#555"; ctx.strokeStyle = "#fff"; ctx.lineWidth = 2;
      ctx.beginPath(); ctx.arc(s.x, s.y, 7, 0, Math.PI * 2); ctx.fill(); ctx.stroke();
      ctx.font = "600 12px Segoe UI, system-ui, sans-serif"; ctx.lineWidth = 3; ctx.strokeStyle = "rgba(255,255,255,.9)";
      ctx.strokeText(p.label, s.x + 11, s.y + 4); ctx.fillStyle = "#1d1b18"; ctx.fillText(p.label, s.x + 11, s.y + 4);
    }
    $("#attrib").textContent = cur?.attribution?.replace(/<[^>]+>/g, "") || (cur ? "" : "Coordinate grid (no map file)");
  }

  function resize() {
    dpr = window.devicePixelRatio || 1;
    canvas.width = canvas.clientWidth * dpr; canvas.height = canvas.clientHeight * dpr; draw();
  }
  const zoomAt = (dz, sx = canvas.clientWidth / 2, sy = canvas.clientHeight / 2) => {
    const before = fromScreen(sx, sy);
    const lo = cur ? Math.max(0, cur.minzoom - 1) : 0, hi = cur ? cur.maxzoom + 2 : 18;
    z = Math.max(lo, Math.min(hi, z + dz));
    const after = fromScreen(sx, sy);
    center = { lat: center.lat + before.lat - after.lat, lon: center.lon + before.lon - after.lon };
    draw();
  };

  canvas.addEventListener("pointerdown", e => {
    canvas.setPointerCapture(e.pointerId);
    drag = { x: e.clientX, y: e.clientY, c: project(center.lat, center.lon, z), moved: false };
  });
  canvas.addEventListener("pointermove", e => {
    const r = canvas.getBoundingClientRect(), ll = fromScreen(e.clientX - r.left, e.clientY - r.top);
    $("#coords").textContent = `${ll.lat.toFixed(5)}, ${ll.lon.toFixed(5)}`;
    if (!drag) return;
    const dx = e.clientX - drag.x, dy = e.clientY - drag.y;
    if (Math.abs(dx) + Math.abs(dy) > 3) drag.moved = true;
    center = unproject(drag.c.x - dx, drag.c.y - dy, z); draw();
  });
  canvas.addEventListener("pointerup", e => {
    const wasClick = drag && !drag.moved; drag = null;
    if (!wasClick) return;
    const r = canvas.getBoundingClientRect(), sx = e.clientX - r.left, sy = e.clientY - r.top;
    if (adding) {
      const ll = fromScreen(sx, sy), label = prompt("Pin label (for example: Rally point A, Creek water, Shelter):");
      if (label) { pins.push({ label: label.slice(0, 60), type: $("#pinType").value, lat: +ll.lat.toFixed(6), lon: +ll.lon.toFixed(6) }); savePins(pins); list(); }
      adding = false; box.classList.remove("adding"); $("#addPin").classList.remove("on"); draw();
    }
  });
  canvas.addEventListener("wheel", e => {
    e.preventDefault(); const r = canvas.getBoundingClientRect();
    zoomAt(e.deltaY < 0 ? 0.5 : -0.5, e.clientX - r.left, e.clientY - r.top);
  }, { passive: false });
  canvas.addEventListener("dblclick", e => { const r = canvas.getBoundingClientRect(); zoomAt(1, e.clientX - r.left, e.clientY - r.top); });
  $("#zin").onclick = () => zoomAt(1); $("#zout").onclick = () => zoomAt(-1);
  $("#addPin").onclick = () => { adding = !adding; box.classList.toggle("adding", adding); $("#addPin").classList.toggle("on", adding); };
  $("#mapSel")?.addEventListener("change", e => { cur = maps.find(m => m.id === e.target.value); draw(); });
  $("#goto").onclick = () => {
    const v = prompt("Latitude, longitude (decimal degrees), e.g. 39.7392, -104.9903");
    const m = v && v.match(/(-?\d+(?:\.\d+)?)[,\s]+(-?\d+(?:\.\d+)?)/);
    if (m) { center = { lat: +m[1], lon: +m[2] }; z = Math.max(z, cur ? Math.min(cur.maxzoom, 12) : 10); draw(); }
  };
  $("#exp").onclick = () => {
    const a = document.createElement("a");
    a.href = URL.createObjectURL(new Blob([JSON.stringify(pins, null, 2)], { type: "application/json" }));
    a.download = "lantern-pins.json"; a.click();
  };
  $("#imp").onchange = async e => {
    try {
      const data = JSON.parse(await e.target.files[0].text());
      const clean = data.filter(p => isFinite(p.lat) && isFinite(p.lon)).map(p => ({ label: String(p.label || "pin").slice(0, 60), type: PIN_COLORS[p.type] ? p.type : "other", lat: +p.lat, lon: +p.lon }));
      pins = pins.concat(clean); savePins(pins); list(); draw();
    } catch { alert("That file is not a Lantern pin export."); }
  };

  function list() {
    $("#pinList").innerHTML = pins.map((p, i) => `
      <div class="pin"><span class="sw" style="background:${PIN_COLORS[p.type] || "#555"}"></span>
        <b data-i="${i}">${esc(p.label)}<small>${p.lat.toFixed(5)}, ${p.lon.toFixed(5)} · ${esc(p.type)}</small></b>
        <button class="x" data-del="${i}" aria-label="Delete pin">✕</button></div>`).join("") || '<p class="note">No pins yet. Click “+ Pin”, then click the map.</p>';
    $("#pinList").querySelectorAll("b").forEach(b => b.onclick = () => { const p = pins[b.dataset.i]; center = { lat: p.lat, lon: p.lon }; z = Math.max(z, 10); draw(); });
    $("#pinList").querySelectorAll("[data-del]").forEach(b => b.onclick = () => { if (confirm("Delete this pin?")) { pins.splice(+b.dataset.del, 1); savePins(pins); list(); draw(); } });
  }
  list();
  window.addEventListener("resize", resize);
  mapState.cleanup = () => window.removeEventListener("resize", resize);
  resize();
}

/* ---------------- ask (shared by the Ask tab and the ask bar on every page) ---------------- */
// Small models often answer in LaTeX despite instructions: turn it into plain text.
const delatex = s => s
  .replace(/\\text\{([^}]*)\}/g, "$1").replace(/\\(?:mathrm|mathbf)\{([^}]*)\}/g, "$1")
  .replace(/\\frac\{([^}]*)\}\{([^}]*)\}/g, "($1) / ($2)")
  .replace(/\\div/g, "÷").replace(/\\times/g, "×").replace(/\\cdot/g, "·").replace(/\\approx/g, "≈")
  .replace(/\\Omega/g, "Ω").replace(/\\mu/g, "µ").replace(/\\pm/g, "±").replace(/\\(?:le|leq)\b/g, "≤").replace(/\\(?:ge|geq)\b/g, "≥")
  .replace(/_\{([^}]*)\}/g, "_$1").replace(/\^\{([^}]*)\}/g, "^$1")
  .replace(/\\[,;: ]/g, " ").replace(/\\\\/g, "").replace(/\$\$?/g, "");

let askSeq = 0;
async function runAsk(question, out, model, compact = false) {
  if (!question) return;
  const seq = ++askSeq;
  out.innerHTML = `<p class="note" style="margin-top:10px"><span class="spin"></span> ${state.ai?.available ? "Thinking… a CPU-only model can take up to a minute." : "Searching…"}</p>`;
  let r;
  try {
    r = await api("/api/ask", { method: "POST", headers: { "Content-Type": "application/json" },
      body: JSON.stringify({ q: question, model, grade: $("#fGrade").value }) });
  } catch (e) {
    out.innerHTML = `<div class="caution">Could not get an answer: ${esc(e.message)}</div>`;
    return;
  }
  if (seq !== askSeq) return;   // a newer question was asked meanwhile
  const answer = r.answer ? esc(delatex(r.answer))
    .replace(/\*\*([^*]+)\*\*/g, "<strong>$1</strong>")
    .replace(/\[(\d+)\]/g, (m, n) => { const s = r.sources[n - 1]; return s ? `<a class="cite" href="#/a/${esc(s.id)}" title="${esc(s.title)}">[${n}]</a>` : m; }) : "";
  const passages = compact ? r.sources.slice(0, answer ? 4 : 5) : r.sources;
  out.innerHTML = `
    ${answer ? `<div class="answer">${answer}</div><p class="note">Answered by ${esc(r.model)} from the passages below. Check the cited articles before acting.</p>` : `<p class="note" style="margin-top:10px">${esc(r.note || "")}</p>`}
    <h2 class="sec">${r.sources.length ? (answer ? "Passages used" : "Most relevant passages") : "No matching passages"}</h2>
    ${passages.map(s => `<a class="passage hit" href="#/a/${esc(s.id)}">
      <div class="t">[${s.n}] ${grade(s.grade)} ${esc(s.title)}${s.heading ? " › " + esc(s.heading) : ""} ${impPill(s)}</div>
      <div class="where">${modTag(s.module)}</div><p>${esc(s.text.slice(0, compact ? 220 : 360))}${s.text.length > (compact ? 220 : 360) ? "…" : ""}</p></a>`).join("")}`;
}

function wireAskBar() {
  const panel = $("#askPanel"), out = $("#askPanelOut"), input = $("#askBarQ");
  input.placeholder = state.ai?.available
    ? "Ask anything: how do I purify water without bleach?"
    : "Ask a question: you'll get the most relevant passages";
  $("#askBar").onsubmit = e => {
    e.preventDefault();
    const q = input.value.trim();
    if (!q) return;
    panel.hidden = false;
    $("#askPanelFull").href = `#/ask?q=${encodeURIComponent(q)}`;
    runAsk(q, out, undefined, true);
  };
  const close = () => { panel.hidden = true; };
  $("#askPanelClose").onclick = close;
  panel.addEventListener("click", e => { if (e.target.closest("a[href^='#/']")) close(); });
  document.addEventListener("keydown", e => { if (e.key === "Escape" && !panel.hidden) close(); });
}

/* ---------------- ask (local AI) ---------------- */
async function askView(params) {
  const q = params.get("q") || "";
  const ai = state.ai;
  view.innerHTML = `
    <section class="ask">
      <div class="hero"><h1>Ask the library</h1>
      <p>${ai?.available ? `Local AI is on (${esc(ai.default)}). It answers <em>only</em> from passages in your modules and cites them. Nothing leaves this computer.` :
        `Local AI is off, so you'll get the most relevant passages instead of a written answer. To turn it on, install <strong>Ollama</strong>, run <code>ollama pull llama3.2:3b</code> (about 2 GB, runs on a CPU), then reload this page.`}</p></div>
      <form id="askForm" style="margin-top:14px">
        <textarea id="askQ" placeholder="e.g. My neighbour's arm is bleeding heavily and won't stop. What do I do?">${esc(q)}</textarea>
        <div class="tools">
          <button class="primary" type="submit">Ask</button>
          ${ai?.available && ai.models.length > 1 ? `<select id="askModel">${ai.models.map(m => `<option ${m === ai.default ? "selected" : ""}>${esc(m)}</option>`).join("")}</select>` : ""}
          <span class="note" style="align-self:center">Life-threatening emergency? Call your local emergency number first.</span>
        </div>
      </form>
      <div id="askOut"></div>
    </section>`;
  $("#askForm").onsubmit = e => {
    e.preventDefault();
    runAsk($("#askQ").value.trim(), $("#askOut"), $("#askModel")?.value);
  };
  if (q) $("#askForm").requestSubmit();
}

/* ---------------- about + first-launch notice ---------------- */
async function aboutView() {
  const v = await api("/api/version").catch(() => ({}));
  view.innerHTML = `
    <section class="hero"><h1>About Lantern</h1>
      <p>An offline search engine for practical knowledge${v.version ? `, version ${esc(v.version)}` : ""}.</p></section>
    <div class="card notice-card" style="margin-top:16px">${NOTICE_HTML}</div>
    <h2 class="sec">Evidence grades</h2>
    <p class="note">${grade("A")} official / consensus guidance · ${grade("B")} established practice · ${grade("C")} traditional or anecdotal, always flagged.</p>
    <h2 class="sec">Privacy</h2>
    <p class="note">Lantern runs on this computer. It sends nothing anywhere, and only connects to the internet when you install modules from the Modules page.</p>
    <p class="note">Copyright © 2026 marckaz. All rights reserved. Personal, non-commercial use of the official releases is permitted. Imported US government works are in the public domain.</p>`;
}

function firstLaunchNotice() {
  if (localStorage.getItem("lantern.noticeAck") === "1") return;
  const d = document.createElement("dialog");
  d.className = "notice";
  d.innerHTML = `<h2>Before you start</h2>${NOTICE_HTML}<div class="tools"><button class="primary" id="noticeOk">I understand</button></div>`;
  document.body.appendChild(d);
  d.querySelector("#noticeOk").onclick = () => { localStorage.setItem("lantern.noticeAck", "1"); d.close(); d.remove(); };
  d.addEventListener("cancel", e => e.preventDefault());   // must be acknowledged once
  d.showModal();
}

/* ---------------- boot ---------------- */
async function boot() {
  await refreshModules();
  $("#fGrade").value = localStorage.getItem("lantern.grade") || "C";
  $("#searchForm").onsubmit = e => {
    e.preventDefault();
    const q = $("#q").value.trim();
    if (q) location.hash = `#/search?q=${encodeURIComponent(q)}&t=${Date.now() % 100000}`;
  };
  const refilter = () => { localStorage.setItem("lantern.grade", $("#fGrade").value); if (location.hash.startsWith("#/search")) router(); };
  $("#fGrade").onchange = refilter; $("#fModule").onchange = refilter;
  window.addEventListener("hashchange", router);
  state.ai = await api("/api/ai").catch(() => ({ available: false, models: [] }));
  $("#aiDot").classList.toggle("on", state.ai.available);
  $("#aiDot").title = state.ai.available ? `Local AI on: ${state.ai.default}` : "Local AI off";
  wireAskBar();
  router();
  firstLaunchNotice();
}
boot();
