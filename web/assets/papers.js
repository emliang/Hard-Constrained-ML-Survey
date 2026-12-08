(() => {
  const state = {
    data: null,
    group: "all",
    section: "all",
    venue: "all",
    year: "all",
    sort: "year-desc",
    query: "",
  };

  const els = {
    tabs: document.getElementById("group-tabs"),
    search: document.getElementById("search-input"),
    filterToggle: document.getElementById("toggle-filters"),
    filterPanel: document.getElementById("filter-panel"),
    section: document.getElementById("section-filter"),
    venue: document.getElementById("venue-filter"),
    year: document.getElementById("year-filter"),
    sort: document.getElementById("sort-filter"),
    reset: document.getElementById("reset-filters"),
    count: document.getElementById("result-count"),
    list: document.getElementById("paper-list"),
    copyCite: document.getElementById("copy-cite"),
    dlCsv: document.getElementById("download-csv"),
    dlBib: document.getElementById("download-bib"),
  };

  if (!els.list) return;

  function esc(str) {
    return String(str)
      .replace(/&/g, "&amp;")
      .replace(/</g, "&lt;")
      .replace(/>/g, "&gt;")
      .replace(/"/g, "&quot;");
  }

  function highlight(str, query) {
    const safe = esc(str);
    const q = query.trim();
    if (!q || q.length < 2) return safe;
    const escapedQ = q.replace(/[.*+?^${}()|[\]\\]/g, "\\$&");
    return safe.replace(new RegExp(`(${escapedQ})`, "gi"), "<mark>$1</mark>");
  }

  function flattenSections(taxonomy) {
    const out = [];
    function walk(nodes, groupSlug) {
      for (const n of nodes) {
        if (n.leaf) out.push({ code: n.code, name: n.name, group: groupSlug });
        if (n.children) walk(n.children, groupSlug);
      }
    }
    for (const g of taxonomy) walk(g.sections, g.slug);
    return out;
  }

  function readQueryParams() {
    const params = new URLSearchParams(window.location.search);
    if (params.get("group")) state.group = params.get("group");
    if (params.get("section")) state.section = params.get("section");
    if (params.get("venue")) state.venue = params.get("venue");
    if (params.get("year")) state.year = params.get("year");
    if (params.get("q")) state.query = params.get("q");
  }

  function syncQueryParams() {
    const params = new URLSearchParams();
    if (state.group !== "all") params.set("group", state.group);
    if (state.section !== "all") params.set("section", state.section);
    if (state.venue !== "all") params.set("venue", state.venue);
    if (state.year !== "all") params.set("year", state.year);
    if (state.query.trim()) params.set("q", state.query.trim());
    const qs = params.toString();
    const url = qs ? `${window.location.pathname}?${qs}` : window.location.pathname;
    window.history.replaceState(null, "", url);
  }

  function getFiltered() {
    const q = state.query.trim().toLowerCase();
    const filtered = state.data.papers.filter((p) => {
      if (state.group !== "all" && !p.groups.includes(state.group)) return false;
      if (state.section !== "all") {
        const matchCode = p.section_codes.some((c) => c === state.section || c.startsWith(state.section + "."));
        const matchName = p.sections.includes(state.section);
        if (!matchCode && !matchName) return false;
      }
      if (state.venue !== "all" && p.venue !== state.venue) return false;
      if (state.year !== "all" && String(p.year) !== state.year) return false;
      if (q) {
        const hay = `${p.title} ${p.venue} ${p.year} ${p.keywords.join(" ")} ${p.sections.join(" ")}`.toLowerCase();
        if (!hay.includes(q)) return false;
      }
      return true;
    });

    filtered.sort((a, b) => {
      if (state.sort === "year-asc") return a.year - b.year || a.title.localeCompare(b.title);
      if (state.sort === "title-asc") return a.title.localeCompare(b.title);
      return b.year - a.year || a.title.localeCompare(b.title);
    });
    return filtered;
  }

  function populateSectionOptions() {
    const leaves = flattenSections(state.data.taxonomy).filter(
      (s) => state.group === "all" || s.group === state.group
    );
    const prev = state.section;
    els.section.innerHTML = `<option value="all">All sections</option>` +
      leaves.map((s) => `<option value="${esc(s.code)}">${esc(s.name)}</option>`).join("");
    if (leaves.some((s) => s.code === prev || s.name === prev)) {
      const exact = leaves.find((s) => s.code === prev || s.name === prev);
      els.section.value = exact.code;
      state.section = exact.code;
    } else if (prev !== "all") {
      const opt = document.createElement("option");
      opt.value = prev;
      opt.textContent = `Section ${prev}.*`;
      els.section.appendChild(opt);
      els.section.value = prev;
    } else {
      els.section.value = "all";
      state.section = "all";
    }
  }

  function render() {
    syncQueryParams();
    const papers = getFiltered();
    els.count.textContent = `${papers.length} of ${state.data.stats.unique_papers} papers`;

    const activeCount = [state.section !== "all", state.venue !== "all", state.year !== "all"].filter(Boolean).length;
    els.filterToggle.textContent = activeCount ? `Filters (${activeCount})` : "Filters";

    for (const btn of els.tabs.querySelectorAll(".tab-item")) {
      btn.setAttribute("aria-selected", String(btn.dataset.group === state.group));
    }

    if (!papers.length) {
      els.list.innerHTML = `<p class="muted" style="padding:24px 0">No matching papers.</p>`;
      return;
    }

    els.list.innerHTML = papers
      .map((p, idx) => {
        const bibBtn = p.bibtex ? `<button type="button" class="text-btn small" data-bib-idx="${idx}">BibTeX</button>` : "";
        const bibBlock = p.bibtex
          ? `<div class="bib-box" id="bib-${idx}" hidden>
               <div class="toolbar-line">
                 <span>Key: <code>${esc(p.id)}</code></span>
                 <button type="button" class="text-btn small" data-copy-bib="${idx}">Copy</button>
               </div>
               <pre><code>${esc(p.bibtex)}</code></pre>
             </div>`
          : "";
        return `
          <article class="bib-entry">
            <div class="bib-row-1">
              <a class="bib-title" href="${esc(p.url)}" target="_blank" rel="noopener noreferrer">${highlight(p.title, state.query)}</a>
              <span class="bib-venue">${esc(p.venue)}, ${esc(p.year)}</span>
            </div>
            <div class="bib-row-2">
              <span>${highlight(p.keywords.join(" · "), state.query)} — ${esc(p.sections[0])}</span>
              ${bibBtn}
            </div>
            ${bibBlock}
          </article>
        `;
      })
      .join("");

    els.list.querySelectorAll("[data-bib-idx]").forEach((btn) => {
      btn.addEventListener("click", () => {
        const box = document.getElementById(`bib-${btn.dataset.bibIdx}`);
        if (box) box.hidden = !box.hidden;
      });
    });

    els.list.querySelectorAll("[data-copy-bib]").forEach((btn) => {
      btn.addEventListener("click", async () => {
        const paper = papers[Number(btn.dataset.copyBib)];
        if (!paper || !paper.bibtex) return;
        try {
          await navigator.clipboard.writeText(paper.bibtex);
          btn.textContent = "Copied";
          setTimeout(() => (btn.textContent = "Copy"), 1400);
        } catch {}
      });
    });
  }

  function triggerDownload(filename, content, mime) {
    const blob = new Blob([content], { type: mime });
    const a = document.createElement("a");
    a.href = URL.createObjectURL(blob);
    a.download = filename;
    document.body.appendChild(a);
    a.click();
    a.remove();
    setTimeout(() => URL.revokeObjectURL(a.href), 1000);
  }

  async function init() {
    try {
      const resp = await fetch("../data/papers.json");
      if (!resp.ok) throw new Error(`HTTP ${resp.status}`);
      state.data = await resp.json();
    } catch (err) {
      els.list.innerHTML = `<p class="muted" style="padding:24px 0">Failed to load paper index (${esc(err.message)}).</p>`;
      return;
    }

    readQueryParams();

    const groupDefs = [
      { slug: "all", label: "All", count: state.data.stats.unique_papers },
      ...state.data.taxonomy.map((g) => ({
        slug: g.slug,
        label: g.short_title.replace(/^Hard-Constrained /, ""),
        count: state.data.stats.group_counts[g.slug] || 0,
      })),
    ];
    els.tabs.innerHTML = groupDefs
      .map((g) => `<button type="button" role="tab" class="tab-item" data-group="${esc(g.slug)}" aria-selected="false">${esc(g.label)}<span class="tab-num">(${g.count})</span></button>`)
      .join("");
    els.tabs.querySelectorAll(".tab-item").forEach((btn) => {
      btn.addEventListener("click", () => {
        state.group = btn.dataset.group;
        state.section = "all";
        populateSectionOptions();
        render();
      });
    });

    els.venue.innerHTML = `<option value="all">All venues</option>` +
      state.data.stats.venues.map((v) => `<option value="${esc(v)}">${esc(v)}</option>`).join("");
    const years = [];
    for (let y = state.data.stats.max_year; y >= state.data.stats.min_year; y--) years.push(y);
    els.year.innerHTML = `<option value="all">All years</option>` +
      years.map((y) => `<option value="${y}">${y}</option>`).join("");

    populateSectionOptions();
    els.venue.value = state.venue;
    els.year.value = state.year;
    els.search.value = state.query;

    if (state.section !== "all" || state.venue !== "all" || state.year !== "all") {
      els.filterPanel.hidden = false;
      els.filterToggle.setAttribute("aria-expanded", "true");
    }

    els.filterToggle.addEventListener("click", () => {
      const opening = els.filterPanel.hidden;
      els.filterPanel.hidden = !opening;
      els.filterToggle.setAttribute("aria-expanded", String(opening));
    });

    els.section.addEventListener("change", () => { state.section = els.section.value; render(); });
    els.venue.addEventListener("change", () => { state.venue = els.venue.value; render(); });
    els.year.addEventListener("change", () => { state.year = els.year.value; render(); });
    els.sort.addEventListener("change", () => { state.sort = els.sort.value; render(); });
    els.search.addEventListener("input", () => { state.query = els.search.value; render(); });

    els.reset.addEventListener("click", () => {
      state.group = "all";
      state.section = "all";
      state.venue = "all";
      state.year = "all";
      state.query = "";
      state.sort = "year-desc";
      els.venue.value = "all";
      els.year.value = "all";
      els.sort.value = "year-desc";
      els.search.value = "";
      populateSectionOptions();
      render();
    });

    els.copyCite.addEventListener("click", async () => {
      const papers = getFiltered();
      const citeStr = `\\cite{${papers.map((p) => p.id).join(",")}}`;
      try {
        await navigator.clipboard.writeText(citeStr);
        els.copyCite.textContent = `Copied (${papers.length})`;
        setTimeout(() => (els.copyCite.textContent = "Copy \\cite{}"), 1500);
      } catch {}
    });

    els.dlCsv.addEventListener("click", () => {
      const papers = getFiltered();
      const header = "sections,keywords,title,venue,year,url\n";
      const csvCell = (v) => `"${String(v).replace(/"/g, '""')}"`;
      const body = papers
        .map((p) => [p.sections.join("; "), p.keywords.join("; "), p.title, p.venue, p.year, p.url].map(csvCell).join(","))
        .join("\n");
      triggerDownload("hard-constrained-ml-papers.csv", header + body + "\n", "text/csv;charset=utf-8");
    });

    els.dlBib.addEventListener("click", () => {
      const papers = getFiltered();
      const bib = papers.map((p) => p.bibtex).filter(Boolean).join("\n\n") + "\n";
      triggerDownload("hard-constrained-ml-papers.bib", bib, "application/x-bibtex;charset=utf-8");
    });

    render();
  }

  init();
})();
