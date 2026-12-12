(() => {
  const state = {
    data: null,
    group: "all",
    scenario: "all",
    scenarioView: "matches",
    section: "all",
    formerSection: null,
    venue: "all",
    year: "all",
    query: "",
  };
  const scenarios = new Map();
  const scenarioRoles = ["prediction", "generation"];
  const scenarioGroups = new Map([
    ["structure", "Constraint structure"],
    ["requirement", "Additional requirements"],
  ]);
  const groupLabels = new Map([["all", "All categories"]]);
  const sections = new Map();
  let lastScenario;
  let renderedSearch;

  const els = {
    fullControls: document.getElementById("full-index-controls"),
    tabs: document.getElementById("group-tabs"),
    search: document.getElementById("search-input"),
    modeNav: document.getElementById("paper-mode-nav"),
    constraintPicker: document.getElementById("constraint-picker"),
    scenarioHeader: document.getElementById("scenario-result-header"),
    scenarioTitle: document.getElementById("scenario-result-title"),
    scenarioViews: document.getElementById("scenario-views"),
    scenarioMatches: document.getElementById("scenario-matches"),
    scenarioStart: document.getElementById("scenario-start"),
    starterNote: document.getElementById("starter-selection-note"),
    constraintCoverage: document.getElementById("constraint-coverage"),
    scenarioGroupLinks: document.getElementById("scenario-group-links"),
    viewAll: document.getElementById("view-all-papers"),
    viewByConstraint: document.getElementById("view-by-constraint"),
    facets: document.getElementById("index-facets"),
    sectionControl: document.getElementById("section-control"),
    section: document.getElementById("section-filter"),
    sectionValue: document.getElementById("section-filter-value"),
    clearSection: document.getElementById("clear-section-filter"),
    formerSection: document.getElementById("former-section"),
    clearYear: document.getElementById("clear-year-filter"),
    clearVenue: document.getElementById("clear-venue-filter"),
    count: document.getElementById("result-count"),
    order: document.getElementById("paper-order"),
    list: document.getElementById("paper-list"),
    exportMenu: document.getElementById("paper-export"),
    exportToggle: document.getElementById("export-toggle"),
    exportStatus: document.getElementById("export-status"),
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

  function queryTerms() {
    return [...new Set(state.query.trim().toLowerCase().split(/[\s›]+/).filter(Boolean))];
  }

  function highlightPattern(terms) {
    const alternatives = terms.filter((term) => term.length > 1)
      .sort((a, b) => b.length - a.length)
      .map((term) => term.replace(/[.*+?^${}()|[\]\\]/g, "\\$&"));
    return alternatives.length ? new RegExp(`(${alternatives.join("|")})`, "gi") : null;
  }

  function highlight(str, pattern) {
    return pattern
      ? str.split(pattern).map((part, i) => i % 2 ? `<mark>${esc(part)}</mark>` : esc(part)).join("")
      : esc(str);
  }

  function indexTaxonomy(taxonomy) {
    function walk(nodes, group, parent) {
      for (const node of nodes) {
        const { code, name } = node;
        const ownNumber = name.match(/^(\d+(?:\.\d+)*)\.?\s/)?.[1];
        const path = [...(parent?.path ?? []), name];
        const section = {
          code,
          name,
          publicId: node.public_id ?? ownNumber ?? code,
          previousNames: node.previous_names ?? [],
          group: group.slug,
          isGroup: code === group.id,
          number: ownNumber ?? parent?.number,
          label: ownNumber || !parent?.number ? name : `${parent.number} › ${name}`,
          path,
          searchText: path.join(" ").toLowerCase(),
        };
        sections.set(code, section);
        if (node.children) walk(node.children, group, section);
      }
    }
    for (const group of taxonomy) {
      groupLabels.set(group.slug, group.short_title.replace(/^Hard-Constrained /, ""));
      walk(group.sections, group);
      if (!sections.has(group.id)) {
        walk([{ code: group.id, name: group.title }], group);
      }
    }
  }

  function readQueryParams() {
    const params = new URLSearchParams(window.location.search);
    const scenario = params.get("scenario");
    state.scenario = scenarios.has(scenario) ? scenario : "all";
    state.scenarioView = state.scenario !== "all" && params.get("view") === "start" ? "start" : "matches";
    const filters = state.scenario === "all" ? params : new URLSearchParams();
    if (state.scenario !== "all") lastScenario = state.scenario;
    const group = filters.get("group");
    state.group = groupLabels.has(group) ? group : "all";
    const section = filters.get("section")?.trim().replace(/^§\s*/, "");
    const code = section?.split(/\s/, 1)[0];
    const entries = [...sections.values()];
    const named = entries.find((s) => s.name === section || s.label === section || s.previousNames.includes(section));
    const printed = entries.find((s) => s.publicId === code);
    const legacy = sections.get(state.data.section_aliases?.[code] ?? code);
    // Old application codes overlap current prediction numbers. Honor an explicit
    // category; a bare number opens the preprint and offers the former destination.
    const match = named ?? (legacy?.group === group ? legacy : printed ?? legacy);
    state.formerSection = !named && state.group === "all" && printed && legacy && printed !== legacy
      ? legacy : null;
    state.section = match?.code ?? "all";
    state.venue = filters.get("venue") || "all";
    state.year = filters.get("year") || "all";
    state.query = filters.get("q") || "";
  }

  function syncQueryParams() {
    const params = new URLSearchParams();
    if (state.scenario !== "all") {
      params.set("scenario", state.scenario);
      if (state.scenarioView === "start") params.set("view", "start");
    } else {
      if (state.group !== "all") params.set("group", state.group);
      if (state.section !== "all") params.set("section", sections.get(state.section).publicId);
      if (state.venue !== "all") params.set("venue", state.venue);
      if (state.year !== "all") params.set("year", state.year);
      if (state.query.trim()) params.set("q", state.query.trim());
    }
    const { pathname, hash } = window.location;
    const query = params.toString();
    const url = `${pathname}${query ? `?${query}` : ""}${hash}`;
    window.history.replaceState(null, "", url);
    renderedSearch = window.location.search;
  }

  function inSection(code, scope) {
    return code === scope || code.startsWith(scope + ".");
  }

  function scenarioHref(scenario, view = "matches") {
    const params = new URLSearchParams({ scenario });
    if (view === "start") params.set("view", "start");
    return `?${params}`;
  }

  function newestFirst(a, b) {
    return b.year - a.year || a.title.localeCompare(b.title);
  }

  function paperSearchText(p) {
    return `${p.title} ${p.venue} ${p.year} ${p.keywords.join(" ")}`.toLowerCase();
  }

  function visiblePapers(terms = queryTerms()) {
    const scenario = scenarios.get(state.scenario);
    if (scenario) return state.scenarioView === "start" ? scenario.representatives : scenario.matches;
    const filtered = state.data.papers.filter((p) => {
      if (state.group !== "all" && !p.groups.includes(state.group)) return false;
      if (state.section !== "all" && !p.section_codes.some((c) => inSection(c, state.section))) return false;
      if (state.venue !== "all" && p.venue !== state.venue) return false;
      if (state.year !== "all" && String(p.year) !== state.year) return false;
      if (terms.length) {
        const paths = p.section_codes.map((code, i) => sections.get(code)?.searchText ?? p.sections[i]?.toLowerCase());
        const hay = [paperSearchText(p), ...paths].join(" ");
        if (!terms.every((term) => hay.includes(term))) return false;
      }
      return true;
    });

    return filtered.sort(newestFirst);
  }

  function uniquePapers(papers) {
    return [...new Map(papers.map((p) => [p.id, p])).values()];
  }

  function displayedGroup() {
    return state.group !== "all" ? state.group : sections.get(state.section)?.group ?? "all";
  }

  function setSection(code) {
    state.group = displayedGroup();
    state.section = code;
  }

  function renderFullControls() {
    const group = displayedGroup();
    const selected = sections.get(state.section);
    for (const btn of els.tabs.querySelectorAll(".tab-item")) {
      btn.setAttribute("aria-pressed", String(btn.dataset.group === group));
    }

    const options = [...sections.values()].filter((s) => s.group === group && !s.isGroup);
    if (selected && !options.includes(selected)) options.unshift(selected);
    els.sectionControl.hidden = !options.length;
    els.section.innerHTML = '<option value="all">All sections</option>' +
      options.map((s) => `<option value="${esc(s.code)}">${esc(s.label)}</option>`).join("");
    els.section.value = state.section;
    els.section.title = selected?.label ?? "All sections";
    if (els.sectionValue) els.sectionValue.textContent = els.section.title;
    els.clearSection.hidden = !selected;
    const former = selected && state.group === "all" && state.formerSection;
    els.formerSection.hidden = !former;
    if (former) {
      const params = new URLSearchParams(window.location.search);
      params.set("section", former.publicId);
      params.set("group", former.group);
      els.formerSection.href = "?" + params;
      els.formerSection.textContent = "From an older bookmark? " + former.label;
    }
    for (const [label, value, button] of [["Year", state.year, els.clearYear], ["Venue", state.venue, els.clearVenue]]) {
      button.hidden = value === "all";
      button.textContent = `${label}: ${value} ×`;
      button.setAttribute("aria-label", `Clear ${label.toLowerCase()} filter: ${value}`);
    }
    els.facets.hidden = els.sectionControl.hidden && els.clearYear.hidden && els.clearVenue.hidden;
  }

  function populateScenarioOptions() {
    const source = state.data.constraint_scenarios ?? [];
    if (!source.length) return;

    const byId = new Map(state.data.papers.map((p) => [p.id, p]));
    for (const scenario of source) {
      const representatives = scenario.papers.map((pick) => {
        const section = sections.get(pick.section);
        // Use the paper's role in this shortlist, not its other index listings.
        return {
          ...byId.get(pick.id),
          sections: [section.name],
          section_codes: [section.code],
          scenarioRole: pick.role ?? section.group,
          scenarioNote: pick.note,
        };
      });
      const matches = (scenario.matches ?? []).map(({ id, role }) => ({
        ...byId.get(id),
        scenarioRole: role,
      })).sort(newestFirst);
      scenarios.set(scenario.id, {
        label: scenario.label,
        group: scenario.group ?? "structure",
        reviewComplete: scenario.review_complete !== false,
        representatives,
        matches,
      });
    }
    lastScenario = scenarios.keys().next().value;
    els.constraintPicker.innerHTML = [...scenarioGroups].map(([group, label]) => {
      const links = [...scenarios].filter(([, s]) => s.group === group).map(([id, s]) =>
        `<li><a href="${esc(scenarioHref(id))}" data-scenario="${esc(id)}">${esc(s.label)}</a></li>`
      ).join("");
      return links ? `
        <div class="constraint-group" role="group" aria-labelledby="constraint-group-${group}">
          <p class="constraint-group-label" id="constraint-group-${group}">${label}</p>
          <ul class="constraint-options">${links}</ul>
        </div>` : "";
    }).join("");
  }

  function clearFullFilters() {
    state.group = "all";
    state.section = "all";
    state.venue = "all";
    state.year = "all";
    state.query = "";
    els.search.value = "";
    render();
  }

  function listingLabel(p, terms) {
    const scoped = p.section_codes.find((code) => state.section !== "all"
      ? inSection(code, state.section) : sections.get(code)?.group === (p.scenarioRole ?? state.group));
    const preferred = sections.get(scoped ?? p.section_codes[0])?.label ?? p.sections[0];
    if (!terms.length) return preferred;

    const paperText = paperSearchText(p);
    const chapterTerms = terms.filter((term) => !paperText.includes(term));
    const matches = [];
    for (const code of p.section_codes) {
      const section = sections.get(code);
      if (!section) continue;
      const hits = chapterTerms.filter((term) => section.searchText.includes(term));
      if (!hits.length) continue;
      const compact = section.label.toLowerCase();
      const label = hits.every((term) => compact.includes(term))
        ? section.label : section.path.join(" › ");
      matches.push({ code, label });
    }
    if (!matches.length) return preferred;
    if (scoped && !matches.some(({ code }) => code === scoped)) {
      matches.unshift({ code: scoped, label: preferred });
    }
    return [...new Set(matches.map(({ label }) => label))].join(" · ");
  }

  function paperRow(p, idx, terms, pattern) {
    const bibBtn = p.bibtex ? `<button type="button" class="text-btn small" data-bib-idx="${idx}" aria-controls="bib-${idx}" aria-expanded="false">BibTeX</button>` : "";
    const bibBlock = p.bibtex
      ? `<div class="bib-box" id="bib-${idx}" hidden>
           <div class="toolbar-line">
             <span>Key: <code>${esc(p.id)}</code></span>
             <button type="button" class="text-btn small" data-copy-bib="${idx}">Copy</button>
           </div>
           <pre><code>${esc(p.bibtex)}</code></pre>
         </div>`
      : "";
    const detail = p.scenarioNote
      ? esc(p.scenarioNote)
      : `${highlight(p.keywords.join(" · "), pattern)} — ${highlight(listingLabel(p, terms), pattern)}`;
    return `
      <article class="bib-entry">
        <div class="bib-row-1">
          <a class="bib-title" href="${esc(p.url)}" target="_blank" rel="noopener noreferrer">${highlight(p.title, pattern)}</a>
          <span class="bib-venue">${highlight(`${p.venue}, ${p.year}`, pattern)}</span>
        </div>
        <div class="bib-row-2">
          <span>${detail}</span>
          ${bibBtn}
        </div>
        ${bibBlock}
      </article>
    `;
  }

  function render() {
    syncQueryParams();
    const scenario = scenarios.get(state.scenario);
    const isScenario = Boolean(scenario);
    const isStart = isScenario && state.scenarioView === "start";
    const pending = state.data.constraint_audit?.pending ?? state.data.stats.unique_papers;
    const partialScenario = scenario?.reviewComplete === false;
    const incomplete = partialScenario || pending > 0;
    const terms = queryTerms();
    const papers = visiblePapers(terms);
    const paperCount = isScenario ? uniquePapers(papers).length : papers.length;
    const groups = isScenario ? scenarioRoles.map((role) => ({
      role,
      label: groupLabels.get(role),
      indexes: papers.flatMap((p, index) => p.scenarioRole === role ? [index] : []),
    })).filter((group) => group.indexes.length) : [];
    els.modeNav.hidden = false;
    els.viewAll.setAttribute("aria-current", isScenario ? "false" : "page");
    els.viewByConstraint.hidden = !lastScenario;
    if (lastScenario) els.viewByConstraint.href = scenarioHref(lastScenario);
    els.viewByConstraint.setAttribute("aria-current", isScenario ? "page" : "false");
    els.constraintPicker.hidden = !isScenario;
    els.scenarioHeader.hidden = !isScenario;
    els.starterNote.hidden = !isStart;
    els.constraintCoverage.hidden = !isScenario || isStart || !incomplete;
    els.scenarioGroupLinks.hidden = groups.length < 2;
    els.scenarioGroupLinks.innerHTML = groups.length < 2 ? "" :
      '<span class="scenario-jump-label">Jump to</span>' + groups.map(({ role, label, indexes }) =>
        `<a href="#bib-group-${role}">${esc(label)} (${indexes.length})</a>`
      ).join("");
    if (isScenario) {
      els.scenarioTitle.textContent = scenario.label;
      for (const link of els.constraintPicker.querySelectorAll("[data-scenario]")) {
        link.setAttribute("aria-current", link.dataset.scenario === state.scenario ? "page" : "false");
      }
      els.scenarioMatches.href = scenarioHref(state.scenario);
      els.scenarioStart.href = scenarioHref(state.scenario, "start");
      els.scenarioMatches.textContent = incomplete ? "Reviewed matches" : "All matching papers";
      els.scenarioMatches.setAttribute("aria-current", isStart ? "false" : "page");
      els.scenarioStart.setAttribute("aria-current", isStart ? "page" : "false");
      els.constraintCoverage.textContent = pending === 1 ? "1 paper in the index still needs a constraint decision."
        : pending ? `${pending} papers in the index still need a constraint decision.`
        : "Coverage is not exhaustive.";
    }
    const listLabel = isStart ? "Representative papers" : incomplete ? "Reviewed matches" : "Matching papers";
    els.list.setAttribute("aria-label", isScenario ? listLabel : "Full paper list");
    els.fullControls.hidden = isScenario;
    if (!isScenario) renderFullControls();
    const total = state.data.stats.unique_papers;
    const paperNoun = paperCount === 1 ? "paper" : "papers";
    const scenarioCount = isStart ? `${paperCount} representative ${paperNoun}`
      : `${paperCount} ${paperNoun}`;
    els.count.textContent = isScenario
      ? scenarioCount
      : paperCount === total ? `${total} papers` : `${paperCount} of ${total} papers`;
    if (els.order) els.order.hidden = isStart || paperCount < 2;
    for (const action of [els.copyCite, els.dlCsv, els.dlBib]) action.disabled = papers.length === 0;

    if (!papers.length) {
      if (isScenario) {
        els.list.innerHTML = `<div class="bib-empty"><p class="muted">No ${listLabel.toLowerCase()} for this constraint.</p></div>`;
        return;
      }
      const recovery = terms.length ? "Clear search" : "Clear filters";
      els.list.innerHTML = `<div class="bib-empty"><p class="muted">No matching papers.</p><button type="button" class="text-btn small">${recovery}</button></div>`;
      els.list.querySelector("button").addEventListener("click", () => {
        if (terms.length) {
          state.query = "";
          els.search.value = "";
          render();
        } else {
          clearFullFilters();
        }
        els.search.focus();
      });
      return;
    }

    const pattern = highlightPattern(terms);
    const rows = papers.map((paper, i) => paperRow(paper, i, terms, pattern));
    els.list.innerHTML = isScenario
      ? groups.map(({ role, label, indexes }) => `
          <section class="bib-group" aria-labelledby="bib-group-${role}">
            <h3 class="bib-group-heading" id="bib-group-${role}" tabindex="-1">
              <span>${esc(label)}</span>
              <span class="bib-group-count">${indexes.length} ${indexes.length === 1 ? "paper" : "papers"}</span>
            </h3>
            ${indexes.map((i) => rows[i]).join("")}
          </section>`
        ).join("")
      : rows.join("");

    els.list.querySelectorAll("[data-bib-idx]").forEach((btn) => {
      btn.addEventListener("click", () => {
        const box = document.getElementById(`bib-${btn.dataset.bibIdx}`);
        if (box) {
          box.hidden = !box.hidden;
          btn.setAttribute("aria-expanded", String(!box.hidden));
        }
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

  function closeExport() {
    els.exportMenu.open = false;
    els.exportToggle.focus();
  }

  function restoreIndexView() {
    readQueryParams();
    els.search.value = state.query;
    els.exportMenu.open = false;
    render();
    const groupHeading = document.getElementById(window.location.hash.slice(1));
    if (groupHeading?.parentElement?.classList.contains("bib-group")) groupHeading.scrollIntoView();
  }

  function followIndexLink(event) {
    const link = event.target.closest("a[href]");
    if (!link || event.defaultPrevented || event.button !== 0 || event.metaKey || event.ctrlKey || event.altKey || event.shiftKey) return;
    event.preventDefault();
    if (link.href === window.location.href) return;
    window.history.pushState(null, "", link.href);
    restoreIndexView();
  }

  async function init() {
    try {
      const resp = await fetch(els.list.dataset.source ?? "../data/papers.json");
      if (!resp.ok) throw new Error(`HTTP ${resp.status}`);
      state.data = await resp.json();
    } catch (err) {
      els.count.textContent = "Filters unavailable. Showing all papers.";
      console.error(err);
      return;
    }

    indexTaxonomy(state.data.taxonomy);
    populateScenarioOptions();
    els.exportMenu.hidden = false;

    els.tabs.innerHTML = [...groupLabels].map(([group, label]) => {
      const count = group === "all" ? state.data.stats.unique_papers : state.data.stats.group_counts[group] || 0;
      return `<button type="button" class="tab-item" data-group="${esc(group)}" aria-pressed="false">${esc(label)}<span class="tab-num">(${count})</span></button>`;
    }).join("");
    els.tabs.querySelectorAll(".tab-item").forEach((btn) => {
      btn.addEventListener("click", () => {
        if (btn.dataset.group === displayedGroup()) return;
        state.group = btn.dataset.group;
        state.section = "all";
        render();
      });
    });

    els.section.addEventListener("change", () => { setSection(els.section.value); render(); });
    els.search.addEventListener("input", () => { state.query = els.search.value; render(); });
    for (const [key, button] of [["section", els.clearSection], ["year", els.clearYear], ["venue", els.clearVenue]]) {
      button.addEventListener("click", () => {
        if (key === "section") setSection("all");
        else state[key] = "all";
        render();
        (key === "section" && !els.sectionControl.hidden ? els.section : els.search).focus();
      });
    }
    els.modeNav.addEventListener("click", followIndexLink);
    els.constraintPicker.addEventListener("click", followIndexLink);
    els.scenarioViews.addEventListener("click", followIndexLink);
    window.addEventListener("popstate", () => {
      if (window.location.search !== renderedSearch) restoreIndexView();
    });

    document.addEventListener("click", (event) => {
      if (!els.exportMenu.contains(event.target)) els.exportMenu.open = false;
    });
    els.exportMenu.addEventListener("keydown", (event) => {
      if (event.key === "Escape" && els.exportMenu.open) {
        event.preventDefault();
        closeExport();
      }
    });
    els.exportMenu.addEventListener("toggle", () => {
      if (!els.exportMenu.open) els.exportStatus.textContent = "";
    });

    els.copyCite.addEventListener("click", async () => {
      const papers = uniquePapers(visiblePapers());
      const citeStr = `\\cite{${papers.map((p) => p.id).join(",")}}`;
      try {
        await navigator.clipboard.writeText(citeStr);
        els.exportStatus.textContent = `Copied ${papers.length} ${papers.length === 1 ? "citation" : "citations"}.`;
      } catch {
        els.exportStatus.textContent = "Could not copy to clipboard.";
      }
    });

    els.dlCsv.addEventListener("click", () => {
      const papers = uniquePapers(visiblePapers());
      const header = "sections,keywords,title,venue,year,url\n";
      const csvCell = (v) => `"${String(v).replace(/"/g, '""')}"`;
      const body = papers
        .map((p) => [p.sections.join("; "), p.keywords.join("; "), p.title, p.venue, p.year, p.url].map(csvCell).join(","))
        .join("\n");
      triggerDownload("hard-constrained-ml-papers.csv", header + body + "\n", "text/csv;charset=utf-8");
      closeExport();
    });

    els.dlBib.addEventListener("click", () => {
      const papers = uniquePapers(visiblePapers());
      const bib = papers.map((p) => p.bibtex).filter(Boolean).join("\n\n") + "\n";
      triggerDownload("hard-constrained-ml-papers.bib", bib, "application/x-bibtex;charset=utf-8");
      closeExport();
    });

    restoreIndexView();
  }

  init();
})();
