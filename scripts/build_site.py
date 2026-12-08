#!/usr/bin/env python3
"""Build the Academic Monograph / Living Survey Portal under site/ from single-source data and docs/."""

from __future__ import annotations

import hashlib
import html
import json
import pathlib
import re
import shutil

ROOT = pathlib.Path(__file__).resolve().parent.parent
SITE_DIR = ROOT / "site"
WEB_ASSETS_SRC = ROOT / "web" / "assets"
ASSETS_DST = SITE_DIR / "assets"
FIGURES_SRC = ROOT / "figures"
FIGURES_DST = ASSETS_DST / "figures"

REPO_URL = "https://github.com/emliang/Hard-Constrained-ML-Survey"
SITE_URL = "https://emliang.github.io/Hard-Constrained-ML-Survey/"
VISUAL_GUIDE_URL = "https://emliang.github.io/blog/hard-constrained-machine-learning/"
HOMEO_BLOG_URL = "https://emliang.github.io/blog/homeomorphism-methods/"
FAVICON_DATA = (
    "data:image/svg+xml,"
    "%3Csvg xmlns='http://www.w3.org/2000/svg' viewBox='0 0 32 32'%3E"
    "%3Crect width='32' height='32' rx='4' fill='%23151515'/%3E"
    "%3Ctext x='16' y='22' text-anchor='middle' font-family='Georgia,serif' font-style='italic' font-size='18' fill='%23fcfbf9'%3EK%3C/text%3E"
    "%3C/svg%3E"
)

GUIDE_PAGES = [
    ("Start", "start-here", "Start Here", "docs/start-here.md"),
    ("Reading & Evaluation", "which-method-family", "Which Method Family?", "docs/reader-guide/which-method-family.md"),
    ("Reading & Evaluation", "method-selection-checklist", "Method-Selection Checklist", "docs/evaluation/method-selection-checklist.md"),
    ("Reading & Evaluation", "how-to-read-a-hard-constraint-claim", "How to Read a Constraint Claim", "docs/reader-guide/how-to-read-a-hard-constraint-claim.md"),
    ("Reading & Evaluation", "guarantee-terminology", "Guarantee Terminology", "docs/evaluation/guarantee-terminology.md"),
    ("Reading & Evaluation", "reporting-dimensions", "Reporting Dimensions", "docs/evaluation/reporting-dimensions.md"),
    ("Reading & Evaluation", "common-failure-modes", "Common Failure Modes", "docs/reader-guide/common-failure-modes.md"),
    ("Taxonomy Notes", "taxonomy-overview", "Taxonomy Overview", "docs/taxonomy/overview.md"),
    ("Taxonomy Notes", "constraints", "Constraint Families", "docs/taxonomy/constraints.md"),
    ("Taxonomy Notes", "predictive-models", "Predictive Models", "docs/taxonomy/predictive-models.md"),
    ("Taxonomy Notes", "generative-models", "Generative Models", "docs/taxonomy/generative-models.md"),
    ("Applications", "optimization", "Optimization Applications", "docs/applications/optimization.md"),
    ("Applications", "science", "Science Applications", "docs/applications/science.md"),
    ("Applications", "constrained-synthesis", "Constrained Synthesis", "docs/applications/constrained-synthesis.md"),
]

DOC_TO_SITE_ROUTE = {
    "README.md": "",
    "docs/index.md": "guide/",
    "docs/start-here.md": "guide/",
    "docs/papers/surveys.md": "papers/?group=surveys",
    "docs/papers/prediction.md": "papers/?group=prediction",
    "docs/papers/generation.md": "papers/?group=generation",
    "docs/papers/applications.md": "papers/?group=applications",
}
for _, _slug, _, _src in GUIDE_PAGES:
    DOC_TO_SITE_ROUTE[_src] = "guide/" if _slug == "start-here" else f"guide/{_slug}/"


def esc(text: str) -> str:
    return html.escape(str(text), quote=True)


def asset_ver(path: pathlib.Path) -> str:
    return hashlib.sha256(path.read_bytes()).hexdigest()[:8]


def page_shell(
    *,
    title: str,
    description: str,
    active: str,
    depth: int,
    last_updated: str,
    canonical_path: str,
    body: str,
    extra_scripts: str = "",
) -> str:
    prefix = "../" * depth
    nav_items = [
        ("home", "Overview", prefix if depth else "./"),
        ("guide", "Guide", f"{prefix}guide/"),
        ("papers", "Papers", f"{prefix}papers/"),
        ("demos", "Visual Essays", f"{prefix}demos/"),
        ("code", "Code", f"{prefix}code/"),
    ]
    nav_parts = []
    for key, label, href in nav_items:
        cur = ' aria-current="page"' if key == active else ""
        nav_parts.append(f'<a href="{href}"{cur}>{label}</a>')
    nav_html = "".join(nav_parts)
    return f"""<!DOCTYPE html>
<html lang="en">
<head>
  <meta charset="utf-8">
  <meta name="viewport" content="width=device-width, initial-scale=1">
  <title>{esc(title)} — Hard-Constrained Machine Learning</title>
  <meta name="description" content="{esc(description)}">
  <link rel="canonical" href="{SITE_URL}{canonical_path}">
  <meta property="og:type" content="website">
  <meta property="og:title" content="{esc(title)} — Hard-Constrained Machine Learning">
  <meta property="og:description" content="{esc(description)}">
  <meta property="og:url" content="{SITE_URL}{canonical_path}">
  <link rel="icon" type="image/svg+xml" href="{FAVICON_DATA}">
  <link rel="preconnect" href="https://fonts.googleapis.com">
  <link rel="preconnect" href="https://fonts.gstatic.com" crossorigin>
  <link rel="stylesheet" href="https://fonts.googleapis.com/css2?family=IBM+Plex+Sans:ital,wght@0,400;0,500;0,600;1,400&family=Source+Serif+4:ital,wght@0,400;0,600;1,400&display=swap">
  <link rel="stylesheet" href="{prefix}assets/style.css?v={asset_ver(WEB_ASSETS_SRC / 'style.css')}">
</head>
<body>
  <header class="site-header">
    <nav class="nav-bar" aria-label="Primary navigation">
      <a class="site-title" href="{prefix}">Hard-Constrained Machine Learning</a>
      <div class="nav-links">{nav_html}</div>
    </nav>
  </header>
{body}
  <footer class="site-footer">
    <div class="wrap footer-bar">
      <span>Enming Liang &amp; Minghua Chen · Last updated <time datetime="{esc(last_updated)}">{esc(last_updated)}</time></span>
      <span><a href="{REPO_URL}" target="_blank" rel="noopener noreferrer">GitHub</a> · <a href="{VISUAL_GUIDE_URL}" target="_blank" rel="noopener noreferrer">Visual Essay</a> · <a href="{REPO_URL}/issues" target="_blank" rel="noopener noreferrer">Suggest a Paper</a></span>
    </div>
  </footer>
  {extra_scripts}
</body>
</html>
"""


def render_inline_md(text: str, source_rel: str, site_prefix: str) -> str:
    source_dir = (ROOT / source_rel).parent

    def rewrite_url(raw_url: str) -> tuple[str, bool]:
        if raw_url.startswith(("http://", "https://", "mailto:")):
            return raw_url, True
        path_part, _, frag = raw_url.partition("#")
        if not path_part:
            return f"#{frag}", False
        resolved = (source_dir / path_part).resolve()
        try:
            rel_repo = resolved.relative_to(ROOT).as_posix()
        except ValueError:
            return raw_url, False
        if rel_repo in DOC_TO_SITE_ROUTE:
            dest = DOC_TO_SITE_ROUTE[rel_repo]
            if rel_repo.startswith("docs/papers/") and frag:
                m = re.match(r"^(\d+)-", frag)
                if m:
                    digits = m.group(1)
                    code = ".".join(digits) if len(digits) <= 4 else digits
                    return f"{site_prefix}papers/?section={code}", False
            return f"{site_prefix}{dest}", False
        return f"{REPO_URL}/blob/main/{rel_repo}", True

    tokens: list[str] = []

    def stash(html_chunk: str) -> str:
        idx = len(tokens)
        tokens.append(html_chunk)
        return f"\x00TOK{idx}\x00"

    text = re.sub(r"`([^`]+)`", lambda m: stash(f"<code>{esc(m.group(1))}</code>"), text)

    def repl_link(m: re.Match) -> str:
        label = esc(m.group(1))
        url, external = rewrite_url(m.group(2).strip())
        if external:
            return stash(f'<a href="{esc(url)}" target="_blank" rel="noopener noreferrer">{label} ↗</a>')
        return stash(f'<a href="{esc(url)}">{label}</a>')

    text = re.sub(r"\[([^\]]+)\]\(([^)]+)\)", repl_link, text)
    text = esc(text)
    text = re.sub(r"\*\*([^*]+)\*\*", r"<strong>\1</strong>", text)
    text = re.sub(r"\*([^*]+)\*", r"<em>\1</em>", text)
    for i, chunk in enumerate(tokens):
        text = text.replace(f"\x00TOK{i}\x00", chunk)
    return text


def render_markdown_doc(md_path: pathlib.Path, source_rel: str, site_prefix: str) -> str:
    lines = md_path.read_text(encoding="utf-8").splitlines()
    out: list[str] = []
    i = 0
    seen_h1 = False

    while i < len(lines):
        stripped = lines[i].strip()
        if not stripped:
            i += 1
            continue
        if seen_h1 and stripped.startswith("[Home](") and "·" in stripped:
            i += 1
            continue

        hm = re.match(r"^(#{1,4})\s+(.*)$", stripped)
        if hm:
            lvl = len(hm.group(1))
            if lvl == 1:
                seen_h1 = True
            out.append(f"<h{lvl}>{render_inline_md(hm.group(2), source_rel, site_prefix)}</h{lvl}>")
            i += 1
            continue

        if stripped.startswith("|") and i + 1 < len(lines) and re.match(r"^\|[\s:|-]+\|?$", lines[i + 1].strip()):
            headers = [c.strip() for c in stripped.strip("|").split("|")]
            i += 2
            body_rows = []
            while i < len(lines) and lines[i].strip().startswith("|"):
                body_rows.append([c.strip() for c in lines[i].strip().strip("|").split("|")])
                i += 1
            th = "".join(f"<th>{render_inline_md(h, source_rel, site_prefix)}</th>" for h in headers)
            trs = "".join(
                "<tr>" + "".join(f"<td>{render_inline_md(c, source_rel, site_prefix)}</td>" for c in row) + "</tr>"
                for row in body_rows
            )
            out.append(f'<div class="table-wrap"><table><thead><tr>{th}</tr></thead><tbody>{trs}</tbody></table></div>')
            continue

        if re.match(r"^[-*]\s+", stripped):
            items = []
            while i < len(lines) and re.match(r"^\s*[-*]\s+", lines[i]):
                item_txt = re.sub(r"^\s*[-*]\s+", "", lines[i]).strip()
                items.append(f"<li>{render_inline_md(item_txt, source_rel, site_prefix)}</li>")
                i += 1
            out.append(f"<ul>{''.join(items)}</ul>")
            continue

        if re.match(r"^\d+\.\s+", stripped):
            items = []
            while i < len(lines) and re.match(r"^\s*\d+\.\s+", lines[i]):
                item_txt = re.sub(r"^\s*\d+\.\s+", "", lines[i]).strip()
                items.append(f"<li>{render_inline_md(item_txt, source_rel, site_prefix)}</li>")
                i += 1
            out.append(f"<ol>{''.join(items)}</ol>")
            continue

        para = [stripped]
        i += 1
        while i < len(lines):
            nxt = lines[i].strip()
            if not nxt or nxt.startswith(("#", "|", "- ", "* ")) or re.match(r"^\d+\.\s+", nxt):
                break
            para.append(nxt)
            i += 1
        cls = ' class="guide-lead"' if seen_h1 and not any(x.startswith("<p") for x in out) else ""
        out.append(f"<p{cls}>{render_inline_md(' '.join(para), source_rel, site_prefix)}</p>")

    rendered = "\n".join(out)
    # Pair consecutive "Consider:" + <ul> and "Check:" + <ul> into a crisp 2-column decision block
    rendered = re.sub(
        r"<p>Consider:</p>\s*(<ul>.*?</ul>)\s*<p>Check:</p>\s*(<ul>.*?</ul>)",
        r'<div class="decision-pair">'
        r'<div class="decision-col"><div class="decision-col-label">Consider</div>\1</div>'
        r'<div class="decision-col is-check"><div class="decision-col-label">Check before claiming</div>\2</div>'
        r'</div>',
        rendered,
        flags=re.S,
    )
    return rendered


def render_toc_tree(nodes: list[dict], sec_counts: dict[str, int]) -> str:
    html_parts: list[str] = []
    for n in nodes:
        label = n["name"].split(" ", 1)[1] if " " in n["name"] else n["name"]
        if n.get("leaf"):
            cnt = sec_counts.get(n["name"], 0)
            html_parts.append(
                f'<a class="toc-entry" href="papers/?section={esc(n["code"])}">'
                f'<span class="toc-code">{esc(n["code"])}</span>'
                f'<span class="toc-title">{esc(label)}</span>'
                f'<span class="toc-leader" aria-hidden="true"></span>'
                f'<span class="toc-count">{cnt}</span>'
                f'</a>'
            )
        else:
            html_parts.append(f'<div class="toc-group-label">{esc(n["name"])}</div>')
            if n.get("children"):
                html_parts.append(render_toc_tree(n["children"], sec_counts))
    return "\n".join(html_parts)


def render_year_nav_svg(papers: list[dict]) -> str:
    """Build a compact clickable year-distribution navigation strip for all unique indexed papers."""
    years = sorted({p["year"] for p in papers})
    counts = [sum(1 for p in papers if p["year"] == y) for y in years]
    max_c = max(counts) or 1

    w, h = 860, 112
    pl, pr, pt, pb = 22, 22, 22, 26
    cw = w - pl - pr
    ch = h - pt - pb
    slot = cw / max(1, len(years))
    bar_w = min(44.0, slot * 0.56)

    cols = []
    for i, (y, c) in enumerate(zip(years, counts)):
        cx = pl + slot * (i + 0.5)
        bh = max(3.0, ch * (c / max_c))
        bx = cx - bar_w / 2
        by = pt + ch - bh
        cols.append(
            f'<a class="year-col" href="papers/?year={y}">'
            f'<title>{y}: {c} curated papers</title>'
            f'<rect x="{bx:.1f}" y="{by:.1f}" width="{bar_w:.1f}" height="{bh:.1f}" rx="1.5"/>'
            f'<text x="{cx:.1f}" y="{by - 6:.1f}" text-anchor="middle" fill="#61615c" font-size="10.5" font-family="ui-monospace,monospace">{c}</text>'
            f'<text x="{cx:.1f}" y="{h - 6}" text-anchor="middle" fill="#61615c" font-size="11" font-family="ui-monospace,monospace">{y}</text>'
            f'</a>'
        )

    return f"""<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 {w} {h}" role="img" aria-label="Curated index papers by year from {years[0]} to {years[-1]}">
  <line x1="{pl}" y1="{pt + ch:.1f}" x2="{w - pr}" y2="{pt + ch:.1f}" stroke="#e3e1da" stroke-width="1"/>
  {''.join(cols)}
</svg>"""


def build_home(data: dict) -> str:
    s = data["stats"]
    meta = data.get("meta", {})
    pre = meta.get("preprint", {})
    gc = s["group_counts"]
    sc = s["section_counts"]
    last_updated = s["last_updated"]

    groups_by_id = {g["id"]: g for g in data["taxonomy"]}
    g1, g2, g3, g4 = groups_by_id["1"], groups_by_id["2"], groups_by_id["3"], groups_by_id["4"]

    preprint_url = (pre.get("url") or "").strip()
    preprint_status = pre.get("status", "Survey preprint available soon")
    if preprint_url:
        preprint_byline = f'<a href="{esc(preprint_url)}" target="_blank" rel="noopener noreferrer">{esc(preprint_status)} ↗</a>'
        preprint_link_html = f'<a href="{esc(preprint_url)}" target="_blank" rel="noopener noreferrer">Preprint ↗</a>'
    else:
        preprint_byline = esc(preprint_status)
        preprint_link_html = ""

    paper_bib = (pre.get("paper_bibtex") or "").strip()
    if paper_bib:
        cite_lead = "If you use this survey or literature index, please cite:"
        bibtex = paper_bib
    else:
        cite_lead = "The full survey paper citation will be added when the preprint is available. To reference this companion index:"
        bibtex = meta.get("repo_bibtex", "").strip()

    body = f"""
  <main class="wrap">
    <section class="frontispiece">
      <div class="frontispiece-text">
        <h1>Hard-Constrained Machine Learning</h1>
        <p class="frontispiece-sub">From Constrained Prediction to Constrained Generation</p>
        <p class="byline">
          <span class="byline-row"><strong>Enming Liang</strong> &amp; <strong>Minghua Chen</strong> · {preprint_byline}</span>
          <span class="byline-row">{s['unique_papers']} curated papers ({s['min_year']}–{s['max_year']}) · <span class="nowrap">Updated <time datetime="{esc(last_updated)}">{esc(last_updated)}</time></span></span>
        </p>
        <p class="abstract">
          A mechanism-first survey of machine learning methods whose outputs must satisfy physical, geometric, or symbolic constraints before deployment—organizing prediction by intervention stage, generation by sampling procedure, and claims by guarantee basis, utility, cost, and scope.
        </p>
        <div class="front-links">
          <a href="papers/">Browse {s['unique_papers']} papers →</a>
          {preprint_link_html}
          <a href="guide/">Reading guide</a>
          <a href="{VISUAL_GUIDE_URL}" target="_blank" rel="noopener noreferrer">Visual essay ↗</a>
          <a href="code/">Code</a>
          <a href="#citation">Citation</a>
        </div>
      </div>

      <div class="canvas-plate">
        <div class="canvas-frame">
          <canvas id="hcml-canvas" width="368" height="296" aria-label="Interactive 2D demonstration of hard-constrained prediction projection and constrained sampling"></canvas>
        </div>
        <div class="canvas-bar">
          <div class="canvas-modes" role="group" aria-label="Interactive mode">
            <button type="button" data-canvas-mode="predict" aria-pressed="true">Predict</button>
            <button type="button" data-canvas-mode="sample" aria-pressed="false">Sample</button>
          </div>
          <span class="canvas-readout" id="canvas-readout">Move cursor to probe K</span>
        </div>
      </div>
    </section>

    <section class="section">
      <div class="figure-pair">
        <figure>
          <div class="fig-canvas">
            <picture>
              <source media="(max-width: 560px)" srcset="assets/figures/prediction-map-mobile.svg?v={asset_ver(FIGURES_SRC / 'prediction-map-mobile.svg')}">
              <img src="assets/figures/prediction-map.svg?v={asset_ver(FIGURES_SRC / 'prediction-map.svg')}" alt="Feasible region and final decision for hard-constrained prediction.">
            </picture>
          </div>
          <figcaption>
            <strong>Figure 1. Hard-Constrained Prediction.</strong> Given an instance, the model returns a single feasible decision inside the admissible region. <a href="papers/?group=prediction">View {gc.get('prediction', 0)} papers →</a>
          </figcaption>
        </figure>

        <figure>
          <div class="fig-canvas">
            <picture>
              <source media="(max-width: 560px)" srcset="assets/figures/generation-law-mobile.svg?v={asset_ver(FIGURES_SRC / 'generation-law-mobile.svg')}">
              <img src="assets/figures/generation-law.svg?v={asset_ver(FIGURES_SRC / 'generation-law.svg')}" alt="Samples lying inside a constrained ring for hard-constrained generation.">
            </picture>
          </div>
          <figcaption>
            <strong>Figure 2. Hard-Constrained Generation.</strong> Under a condition, all generated samples must lie within the feasible support without collapsing diversity. <a href="papers/?group=generation">View {gc.get('generation', 0)} papers →</a>
          </figcaption>
        </figure>
      </div>
    </section>

    <section class="section" id="contents">
      <div class="section-header">
        <h2>Survey Contents</h2>
        <span class="small muted">Browse by year ({s['unique_papers']} unique papers) or select a section below</span>
      </div>

      <div class="trend-wrap">
        {render_year_nav_svg(data['papers'])}
      </div>
      <p class="small muted" style="margin:-14px 0 26px;font-size:0.8rem">
        Method-focused curated index by publication year (not an exhaustive tally of all domain-specific application papers). Click any year to filter.
      </p>

      <div class="toc-columns">
        <div>
          <div class="toc-part">
            <div class="toc-part-head">
              <a href="papers/?group=prediction">{esc(g2['title'])}</a>
              <span class="toc-part-total">{gc.get('prediction', 0)} papers</span>
            </div>
            {render_toc_tree(g2['sections'], sc)}
          </div>

          <div class="toc-part">
            <div class="toc-part-head">
              <a href="papers/?group=surveys">{esc(g1['title'])}</a>
              <span class="toc-part-total">{gc.get('surveys', 0)} papers</span>
            </div>
            {render_toc_tree(g1['sections'], sc)}
          </div>
        </div>

        <div>
          <div class="toc-part">
            <div class="toc-part-head">
              <a href="papers/?group=generation">{esc(g3['title'])}</a>
              <span class="toc-part-total">{gc.get('generation', 0)} papers</span>
            </div>
            {render_toc_tree(g3['sections'], sc)}
          </div>

          <div class="toc-part">
            <div class="toc-part-head">
              <a href="papers/?group=applications">{esc(g4['title'])}</a>
              <span class="toc-part-total">{gc.get('applications', 0)} papers</span>
            </div>
            {render_toc_tree(g4['sections'], sc)}
          </div>
        </div>
      </div>
    </section>

    <section class="section">
      <div class="section-header">
        <h2>Reading Guide</h2>
        <a class="small" href="guide/">All 14 guide chapters →</a>
      </div>
      <div class="guide-index-grid">
        <a class="guide-entry" href="guide/">
          <span class="guide-entry-glyph" aria-hidden="true">
            <svg viewBox="0 0 26 26" fill="none" stroke="currentColor" stroke-width="1.4">
              <circle cx="13" cy="13" r="9.5"/>
              <circle cx="13" cy="13" r="4" stroke-dasharray="2.5 2"/>
              <circle cx="13" cy="13" r="1.4" fill="currentColor" stroke="none"/>
            </svg>
          </span>
          <div>
            <span class="guide-entry-num">01 · ONBOARDING</span>
            <h3>Start Here</h3>
            <p>First distinction among feasibility claim types, the four core questions, and why mechanism beats application labels.</p>
            <span class="guide-entry-meta">5 claim types · 4 questions →</span>
          </div>
        </a>

        <a class="guide-entry" href="guide/which-method-family/">
          <span class="guide-entry-glyph" aria-hidden="true">
            <svg viewBox="0 0 26 26" fill="none" stroke="currentColor" stroke-width="1.4" stroke-linecap="round">
              <circle cx="5" cy="13" r="2" fill="currentColor" stroke="none"/>
              <path d="M7 13 H12 M12 6 V20 M12 6 H20 M12 13 H20 M12 20 H20"/>
              <circle cx="21" cy="6" r="1.8"/><circle cx="21" cy="13" r="1.8"/><circle cx="21" cy="20" r="1.8"/>
            </svg>
          </span>
          <div>
            <span class="guide-entry-num">02 · METHOD SELECTION</span>
            <h3>Which Method Family?</h3>
            <p>Narrow candidate families by constraint geometry, inference-time solver budget, discrete structure, and certification needs.</p>
            <span class="guide-entry-meta">5 decision regimes + checklist →</span>
          </div>
        </a>

        <a class="guide-entry" href="guide/how-to-read-a-hard-constraint-claim/">
          <span class="guide-entry-glyph" aria-hidden="true">
            <svg viewBox="0 0 26 26" fill="none" stroke="currentColor" stroke-width="1.4">
              <polygon points="13,3 23,13 13,23 3,13"/>
              <line x1="13" y1="3" x2="13" y2="23" stroke-opacity="0.45"/>
              <line x1="3" y1="13" x2="23" y2="13" stroke-opacity="0.45"/>
            </svg>
          </span>
          <div>
            <span class="guide-entry-num">03 · CRITICAL READING</span>
            <h3>How to Read a Constraint Claim</h3>
            <p>Treat every hard-constraint paper as a contract separating mechanism, guarantee basis, output utility, cost, and scope.</p>
            <span class="guide-entry-meta">5-step claim contract →</span>
          </div>
        </a>

        <a class="guide-entry" href="guide/guarantee-terminology/">
          <span class="guide-entry-glyph" aria-hidden="true">
            <svg viewBox="0 0 26 26" fill="none" stroke="currentColor" stroke-width="1.4" stroke-linecap="round">
              <line x1="4" y1="20" x2="22" y2="6"/>
              <circle cx="8" cy="9" r="2.2" stroke="#9c4a35"/>
              <line x1="9.6" y1="10.8" x2="12.6" y2="13.4" stroke="#9c4a35" stroke-dasharray="2 2"/>
              <circle cx="13.2" cy="13" r="2" fill="currentColor" stroke="none"/>
            </svg>
          </span>
          <div>
            <span class="guide-entry-num">04 · GUARANTEE SPECTRUM</span>
            <h3>Guarantee Terminology</h3>
            <p>Why by-construction, certified, solver-tolerance, asymptotic, probabilistic, and empirical claims are not interchangeable.</p>
            <span class="guide-entry-meta">6 guarantee levels →</span>
          </div>
        </a>
      </div>

      <div class="guide-subindex" aria-label="Additional reading guide chapters">
        <div class="guide-subindex-col">
          <h4>Evaluation &amp; Pitfalls</h4>
          <div class="guide-subindex-links">
            <a href="guide/method-selection-checklist/">Selection Checklist</a>
            <a href="guide/reporting-dimensions/">Reporting Dimensions</a>
            <a href="guide/common-failure-modes/">Common Failure Modes</a>
          </div>
        </div>
        <div class="guide-subindex-col">
          <h4>Taxonomy Notes</h4>
          <div class="guide-subindex-links">
            <a href="guide/taxonomy-overview/">Overview</a>
            <a href="guide/constraints/">Constraint Families</a>
            <a href="guide/predictive-models/">Predictive Models</a>
            <a href="guide/generative-models/">Generative Models</a>
          </div>
        </div>
        <div class="guide-subindex-col">
          <h4>Domain Guides</h4>
          <div class="guide-subindex-links">
            <a href="guide/optimization/">Optimization</a>
            <a href="guide/science/">Science</a>
            <a href="guide/constrained-synthesis/">Constrained Synthesis</a>
          </div>
        </div>
      </div>
    </section>

    <section class="section" id="citation">
      <div class="section-header">
        <h2>Citation</h2>
        <button type="button" class="text-btn small" id="copy-home-bib">Copy BibTeX</button>
      </div>
      <p class="small muted">{esc(cite_lead)}</p>
      <pre><code id="home-bib-code">{esc(bibtex)}</code></pre>
    </section>
  </main>
"""
    script = f"""<script src="assets/frontispiece-canvas.js?v={asset_ver(WEB_ASSETS_SRC / 'frontispiece-canvas.js')}"></script>
    <script>
      document.getElementById("copy-home-bib")?.addEventListener("click", async (e) => {{
        const txt = document.getElementById("home-bib-code")?.textContent || "";
        try {{
          await navigator.clipboard.writeText(txt);
          e.target.textContent = "Copied";
          setTimeout(() => (e.target.textContent = "Copy BibTeX"), 1500);
        }} catch {{}}
      }});
    </script>"""
    return page_shell(
        title="Overview",
        description="Living survey companion for hard-constrained machine learning: contents, reading guide, and 308-paper bibliography.",
        active="home",
        depth=0,
        last_updated=last_updated,
        canonical_path="",
        body=body,
        extra_scripts=script,
    )


def _count_papers_for_prefix(papers: list[dict], code_prefix: str) -> int:
    return sum(
        1
        for p in papers
        if any(c == code_prefix or c.startswith(code_prefix + ".") for c in p["section_codes"])
    )


def _find_subtree_by_prefix(taxonomy: list[dict], prefix_code: str) -> list[dict]:
    found: list[dict] = []

    def walk(nodes: list[dict]) -> None:
        for n in nodes:
            code = n.get("code", "")
            if code == prefix_code:
                if n.get("leaf"):
                    found.append(n)
                elif n.get("children"):
                    found.extend(n["children"])
                return
            if n.get("children"):
                walk(n["children"])

    for grp in taxonomy:
        if grp["id"] == prefix_code:
            return grp["sections"]
        walk(grp["sections"])
    return found


def _render_guide_toc_entries(nodes: list[dict], sec_counts: dict[str, int], site_prefix: str) -> str:
    parts: list[str] = []
    for n in nodes:
        label = n["name"].split(" ", 1)[1] if " " in n["name"] else n["name"]
        if n.get("leaf"):
            cnt = sec_counts.get(n["name"], 0)
            parts.append(
                f'<a class="toc-entry" href="{site_prefix}papers/?section={esc(n["code"])}">'
                f'<span class="toc-code">{esc(n["code"])}</span>'
                f'<span class="toc-title">{esc(label)}</span>'
                f'<span class="toc-leader" aria-hidden="true"></span>'
                f'<span class="toc-count">{cnt}</span>'
                f'</a>'
            )
        else:
            parts.append(f'<div class="toc-group-label">{esc(n["name"])}</div>')
            if n.get("children"):
                parts.append(_render_guide_toc_entries(n["children"], sec_counts, site_prefix))
    return "\n".join(parts)


def _select_representative_papers(papers: list[dict], prefix_code: str, limit: int = 5) -> list[dict]:
    matches = [
        p
        for p in papers
        if any(c == prefix_code or c.startswith(prefix_code + ".") for c in p["section_codes"])
    ]
    if not matches:
        return []
    # Prefer peer-reviewed venues and span different subsections for breadth
    def score(p: dict) -> tuple[int, int, str]:
        is_preprint = 1 if p["venue"].lower() in ("arxiv", "preprint") else 0
        return (is_preprint, -p["year"], p["title"].lower())

    ordered = sorted(matches, key=score)
    picked: list[dict] = []
    seen_sec: set[str] = set()
    for p in ordered:
        primary_sec = next(
            (c for c in p["section_codes"] if c == prefix_code or c.startswith(prefix_code + ".")),
            p["section_codes"][0],
        )
        if primary_sec not in seen_sec:
            picked.append(p)
            seen_sec.add(primary_sec)
            if len(picked) >= limit:
                return picked
    for p in ordered:
        if p not in picked:
            picked.append(p)
            if len(picked) >= limit:
                break
    return picked


def _render_coverage_block(slug: str, data: dict, site_prefix: str) -> str:
    papers = data["papers"]
    taxonomy = data["taxonomy"]
    sec_counts = data["stats"]["section_counts"]
    group_counts = data["stats"]["group_counts"]

    if slug == "taxonomy-overview":
        rows = []
        for grp in taxonomy:
            cnt = group_counts.get(grp["slug"], 0)
            rows.append(
                f'<a class="toc-entry" href="{site_prefix}papers/?group={esc(grp["slug"])}">'
                f'<span class="toc-code">Sec {esc(grp["id"])}</span>'
                f'<span class="toc-title">{esc(grp["short_title"])}</span>'
                f'<span class="toc-leader" aria-hidden="true"></span>'
                f'<span class="toc-count">{cnt}</span>'
                f'</a>'
            )
        return (
            '<section class="guide-coverage">'
            '<div class="guide-coverage-head">'
            '<h2>Indexed Coverage by Branch</h2>'
            f'<a class="small" href="{site_prefix}papers/">Open full {data["stats"]["unique_papers"]}-paper index →</a>'
            '</div>'
            + "\n".join(rows)
            + "</section>"
        )

    spec_map = {
        "predictive-models": ("2", "papers/?group=prediction", "Prediction Subsections in the Index", 5),
        "generative-models": ("3", "papers/?group=generation", "Generation Subsections in the Index", 5),
        "optimization": ("4.1", "papers/?section=4.1", "Optimization & Control Subsections", 5),
        "science": ("4.2", "papers/?section=4.2", "Scientific Computing Subsections", 5),
        "constrained-synthesis": ("4.3", "papers/?section=4.3", "Structured & Evaluator-Guided Papers", 5),
    }
    if slug not in spec_map:
        return ""

    prefix_code, filter_href, heading, rep_limit = spec_map[slug]
    total = _count_papers_for_prefix(papers, prefix_code)
    nodes = _find_subtree_by_prefix(taxonomy, prefix_code)
    toc_html = _render_guide_toc_entries(nodes, sec_counts, site_prefix) if nodes else ""

    reps = _select_representative_papers(papers, prefix_code, limit=rep_limit)
    rep_items = []
    for p in reps:
        kw_line = " · ".join(p["keywords"])
        rep_items.append(
            '<div class="guide-rep-item">'
            '<div class="guide-rep-top">'
            f'<a class="guide-rep-title" href="{esc(p["url"])}" target="_blank" rel="noopener noreferrer">{esc(p["title"])} ↗</a>'
            f'<span class="guide-rep-meta">{esc(p["venue"])}, {p["year"]}</span>'
            '</div>'
            f'<div class="guide-rep-kw">{esc(kw_line)}</div>'
            '</div>'
        )
    rep_block = (
        '<div class="guide-rep-list">'
        '<div class="reading-paths-label" style="margin-top:14px">Representative Curated Papers</div>'
        + "".join(rep_items)
        + "</div>"
    ) if rep_items else ""

    return (
        '<section class="guide-coverage">'
        '<div class="guide-coverage-head">'
        f'<h2>{esc(heading)}</h2>'
        f'<a class="small" href="{site_prefix}{filter_href}">View all {total} papers →</a>'
        '</div>'
        f'{toc_html}'
        f'{rep_block}'
        '</section>'
    )


def _enhance_guide_article(slug: str, article_html: str, data: dict, site_prefix: str) -> tuple[str, str]:
    """Apply chapter-specific editorial structure and optional lightweight interactivity."""
    papers = data["papers"]
    extra_script = ""

    if slug == "start-here":
        paths_html = (
            '<div class="reading-paths">'
            '<div class="reading-paths-label">Choose a Reading Path</div>'
            '<div class="reading-paths-grid">'
            '<div class="reading-path">'
            '<div class="reading-path-title">New to hard-constrained ML</div>'
            '<div class="reading-path-desc">Build intuition for constraint geometry and the mechanism-first split.</div>'
            f'<div class="reading-path-links"><a href="{site_prefix}guide/taxonomy-overview/">Taxonomy Overview</a> · '
            f'<a href="{site_prefix}guide/constraints/">Constraint Families</a> · '
            f'<a href="{VISUAL_GUIDE_URL}" target="_blank" rel="noopener noreferrer">Visual Essay ↗</a></div>'
            '</div>'
            '<div class="reading-path">'
            '<div class="reading-path-title">Choosing a method for a task</div>'
            '<div class="reading-path-desc">Filter candidate families by geometry, solver budget, and certification needs.</div>'
            f'<div class="reading-path-links"><a href="{site_prefix}guide/which-method-family/">Which Method Family?</a> · '
            f'<a href="{site_prefix}guide/method-selection-checklist/">Selection Checklist</a></div>'
            '</div>'
            '<div class="reading-path">'
            '<div class="reading-path-title">Reviewing or auditing a paper</div>'
            '<div class="reading-path-desc">Separate guarantee basis from empirical validity and spot common pitfalls.</div>'
            f'<div class="reading-path-links"><a href="{site_prefix}guide/how-to-read-a-hard-constraint-claim/">Claim Contract</a> · '
            f'<a href="{site_prefix}guide/guarantee-terminology/">Guarantee Ladder</a> · '
            f'<a href="{site_prefix}guide/common-failure-modes/">Failure Modes</a></div>'
            '</div>'
            '<div class="reading-path">'
            '<div class="reading-path-title">Exploring domain benchmarks</div>'
            '<div class="reading-path-desc">Inspect domain-specific reporting metrics across optimization, science, and synthesis.</div>'
            f'<div class="reading-path-links"><a href="{site_prefix}guide/optimization/">Optimization</a> · '
            f'<a href="{site_prefix}guide/science/">Science</a> · '
            f'<a href="{site_prefix}guide/constrained-synthesis/">Constrained Synthesis</a></div>'
            '</div>'
            '</div>'
            '</div>'
        )
        article_html = re.sub(r"(<p class=\"guide-lead\">.*?</p>)", r"\1\n" + paths_html, article_html, count=1, flags=re.S)

    elif slug == "which-method-family":
        regime_defs = [
            (
                "simple",
                "Simple continuous set",
                [("2.2.1", "Explicit Layers"), ("2.2.2", "Equality Completion"), ("2.3", "Constraint Parameterization"), ("3.3.3", "Gen. Parameterization")],
            ),
            (
                "solver",
                "Inference-time solver",
                [("2.2.3", "Optimization Layers"), ("2.4", "Post-Processing"), ("3.3.4.2", "Continuous Correction")],
            ),
            (
                "input-dep",
                "Input-dependent",
                [("2.2.2", "Equality Completion"), ("2.3.3", "Global Feasible-Set Maps"), ("3.3.2", "Geometry-Aware Sampling"), ("3.3.4", "Guidance & Correction")],
            ),
            (
                "discrete",
                "Discrete / symbolic",
                [("3.2", "Autoregressive Decoding"), ("3.3.4.3", "Discrete Diffusion Decoding"), ("4.3", "Structured Generation")],
            ),
            (
                "certified",
                "Strict certification",
                [("2.1.3", "Verification-Guided"), ("2.1.2", "Lagrangian Training"), ("2.5", "Hybrid Pipelines")],
            ),
        ]
        triage_buttons = ['<button type="button" class="triage-btn" data-regime-filter="all" aria-pressed="true">All regimes (5)</button>']
        for rkey, rlabel, _ in regime_defs:
            triage_buttons.append(f'<button type="button" class="triage-btn" data-regime-filter="{rkey}" aria-pressed="false">{esc(rlabel)}</button>')
        triage_html = (
            '<div class="triage-bar">'
            '<div class="triage-label">Filter by your constraint regime</div>'
            f'<div class="triage-tabs" role="group" aria-label="Filter decision regimes">{"".join(triage_buttons)}</div>'
            '</div>'
        )

        # Split article at each <h2> and wrap each regime with its live survey links
        parts = re.split(r"(?=<h2>)", article_html)
        head = parts[0]
        regimes_html = []
        for idx_r, block in enumerate(parts[1:]):
            if idx_r < len(regime_defs):
                rkey, _, sec_links = regime_defs[idx_r]
                links_html = []
                for scode, slabel in sec_links:
                    cnt = _count_papers_for_prefix(papers, scode)
                    links_html.append(
                        f'<a class="regime-sec-link" href="{site_prefix}papers/?section={esc(scode)}">'
                        f'{esc(scode)} {esc(slabel)} <span class="regime-sec-count">({cnt})</span></a>'
                    )
                sec_strip = (
                    '<div class="regime-sections">'
                    '<span class="regime-sections-label">Survey sections</span>'
                    + "".join(links_html)
                    + '</div>'
                )
                regimes_html.append(f'<div class="regime-block" data-regime="{rkey}">{block}{sec_strip}</div>')
            else:
                regimes_html.append(block)
        article_html = head + triage_html + "\n".join(regimes_html)
        extra_script = """<script>
(() => {
  const btns = Array.from(document.querySelectorAll("[data-regime-filter]"));
  const blocks = Array.from(document.querySelectorAll(".regime-block"));
  if (!btns.length || !blocks.length) return;
  function apply(target) {
    for (const b of btns) b.setAttribute("aria-pressed", String(b.dataset.regimeFilter === target));
    for (const blk of blocks) blk.hidden = target !== "all" && blk.dataset.regime !== target;
  }
  for (const b of btns) b.addEventListener("click", () => apply(b.dataset.regimeFilter));
})();
</script>"""

    elif slug == "how-to-read-a-hard-constraint-claim":
        steps = [
            ("01", "Mechanism"),
            ("02", "Guarantee basis"),
            ("03", "Output utility"),
            ("04", "Enforcement cost"),
            ("05", "Scope"),
        ]
        ribbon_items = [
            f'<a class="contract-step" href="#step-{i + 1}"><span class="contract-step-num">{num}</span><span class="contract-step-name">{lbl}</span></a>'
            for i, (num, lbl) in enumerate(steps)
        ]
        ribbon_html = f'<nav class="contract-ribbon" aria-label="Five-step claim contract">{"".join(ribbon_items)}</nav>'
        article_html = re.sub(r"(<p class=\"guide-lead\">.*?</p>)", r"\1\n" + ribbon_html, article_html, count=1, flags=re.S)
        step_counter = [0]

        def add_step_id(m: re.Match) -> str:
            step_counter[0] += 1
            return f'<h2 id="step-{step_counter[0]}">{m.group(1)}</h2>'

        article_html = re.sub(r"<h2>(.*?)</h2>", add_step_id, article_html)
        # Compact the first <ul> (9 mechanisms) into 2 tidy columns
        article_html = re.sub(r"<ul>", '<ul class="compact-cols">', article_html, count=1)

    elif slug == "guarantee-terminology":
        # Upgrade the 6-row terminology table into a ranked archival Guarantee Strength Ladder
        row_matches = re.findall(r"<tr><td>(.*?)</td><td>(.*?)</td></tr>", article_html, flags=re.S)
        if row_matches:
            spec_by_key = [
                ("by construction", 1, "01 · Structural", 100, False),
                ("certified", 2, "02 · Domain-verified", 86, False),
                ("solver tolerance", 3, "03 · Numerical tolerance", 74, False),
                ("convergence", 4, "04 · Algorithmic limit", 56, False),
                ("probabilistic", 5, "05 · Distributional", 38, True),
                ("empirical", 6, "06 · Observed only", 22, True),
            ]
            ladder_items = []
            for idx_g, (g_name, g_desc) in enumerate(row_matches):
                clean_name = re.sub(r"</?strong>", "", g_name).strip()
                lname = clean_name.lower()
                order, rk, w, is_weak = 99, f"{idx_g + 1:02d}", 40, False
                for key, ord_num, label_rk, bar_w, weak_flag in spec_by_key:
                    if key in lname:
                        order, rk, w, is_weak = ord_num, label_rk, bar_w, weak_flag
                        break
                weak_cls = " is-weak" if is_weak else ""
                row_html = (
                    f'<div class="guarantee-row{weak_cls}">'
                    f'<div><span class="guarantee-rank">{rk}</span><div class="guarantee-name">{clean_name}</div>'
                    f'<div class="guarantee-bar" aria-hidden="true"><span style="width:{w}%"></span></div></div>'
                    f'<div class="guarantee-desc">{g_desc}</div>'
                    '</div>'
                )
                ladder_items.append((order, idx_g, row_html))
            ladder_items.sort(key=lambda t: (t[0], t[1]))
            ladder_html = f'<div class="guarantee-ladder" aria-label="Guarantee strength hierarchy">{"".join(t[2] for t in ladder_items)}</div>'
            article_html = re.sub(r'<div class="table-wrap">.*?</div>', ladder_html, article_html, count=1, flags=re.S)

    elif slug == "generative-models":
        # Replace static markdown Numbered Sections list with the live count-backed coverage block
        article_html = re.sub(r"<h2>Numbered Sections</h2>.*$", "", article_html, flags=re.S).strip()

    elif slug in ("common-failure-modes", "reporting-dimensions"):
        parts = re.split(r"(?=<h2>)", article_html)
        if len(parts) > 1:
            head = parts[0]
            cls = "is-warn" if slug == "common-failure-modes" else "is-axis"
            prefix_tag = "PITFALL" if slug == "common-failure-modes" else "AXIS"
            cards = []
            for idx_c, block in enumerate(parts[1:], start=1):
                clean_blk = re.sub(r"<h2>\d+\.\s*", "<h2>", block, count=1)
                cards.append(
                    f'<div class="editorial-card {cls}">'
                    f'<span class="editorial-num">{idx_c:02d} · {prefix_tag}</span>'
                    f'{clean_blk}'
                    '</div>'
                )
            article_html = head + f'<div class="editorial-grid">{"".join(cards)}</div>'

    return article_html, extra_script


def build_guide_pages(data: dict) -> dict[pathlib.Path, str]:
    pages: dict[pathlib.Path, str] = {}
    last_updated = data["stats"]["last_updated"]
    gc = data["stats"]["group_counts"]
    total_chapters = len(GUIDE_PAGES)

    for idx, (group, slug, label, src_rel) in enumerate(GUIDE_PAGES):
        is_index = slug == "start-here"
        depth = 1 if is_index else 2
        prefix = "../" * depth
        canonical = "guide/" if is_index else f"guide/{slug}/"
        out_path = (SITE_DIR / "guide" / "index.html") if is_index else (SITE_DIR / "guide" / slug / "index.html")

        sidebar: list[str] = []
        last_group = None
        for ch_idx, (g, s, lbl, _) in enumerate(GUIDE_PAGES, start=1):
            if g != last_group:
                sidebar.append(f'<div class="guide-toc-group">{esc(g)}</div>')
                last_group = g
            href = f"{prefix}guide/" if s == "start-here" else f"{prefix}guide/{s}/"
            cur = ' aria-current="page"' if s == slug else ""
            sidebar.append(f'<a href="{href}"{cur}><span class="guide-toc-num">{ch_idx:02d}</span><span>{esc(lbl)}</span></a>')
        sidebar_html = "".join(sidebar)

        article_html = render_markdown_doc(ROOT / src_rel, src_rel, prefix)
        article_html, extra_script = _enhance_guide_article(slug, article_html, data, prefix)
        coverage_html = _render_coverage_block(slug, data, prefix)

        fig_map = {
            "start-here": ("evaluation-dimensions", "Figure. Four core dimensions for reading any hard-constrained machine learning paper."),
            "taxonomy-overview": ("applications", "Figure. Five recurring application domains organized by shared constraint-handling mechanisms."),
            "constraints": ("classification-overview", "Figure. Representative feasible-set geometries: equality manifolds, nonconvex domains, and discrete cube vertices."),
            "predictive-models": ("prediction-map", "Figure. Hard-constrained prediction returns one feasible decision inside the admissible region."),
            "generative-models": ("generation-law", "Figure. Hard-constrained generation produces samples supported strictly within the feasible set."),
            "reporting-dimensions": ("evaluation-dimensions", "Figure. Four reporting axes separating constraint satisfaction, utility, cost, and scope."),
        }
        fig_html = ""
        if slug in fig_map:
            fname, fcap = fig_map[slug]
            v_desk = asset_ver(FIGURES_SRC / f"{fname}.svg")
            v_mob = asset_ver(FIGURES_SRC / f"{fname}-mobile.svg")
            fig_html = f"""<figure style="margin:26px 0">
              <div class="fig-canvas">
                <picture>
                  <source media="(max-width: 560px)" srcset="{prefix}assets/figures/{fname}-mobile.svg?v={v_mob}">
                  <img src="{prefix}assets/figures/{fname}.svg?v={v_desk}" alt="{esc(fcap)}">
                </picture>
              </div>
              <figcaption><strong>Figure.</strong> {esc(fcap.removeprefix('Figure. '))}</figcaption>
            </figure>"""

        related_map = {
            "start-here": ("Next: narrow candidate methods in Which Method Family? →", f"{prefix}guide/which-method-family/"),
            "which-method-family": ("See the compact one-page Method-Selection Checklist →", f"{prefix}guide/method-selection-checklist/"),
            "method-selection-checklist": ("Learn how to audit a paper's claim contract →", f"{prefix}guide/how-to-read-a-hard-constraint-claim/"),
            "how-to-read-a-hard-constraint-claim": ("Compare the six Guarantee Terminology levels →", f"{prefix}guide/guarantee-terminology/"),
            "guarantee-terminology": ("Check the six Common Failure Modes when reading claims →", f"{prefix}guide/common-failure-modes/"),
            "common-failure-modes": ("Review the four Reporting Dimensions →", f"{prefix}guide/reporting-dimensions/"),
            "predictive-models": (f"Explore all {gc.get('prediction', 0)} prediction papers in the Paper Index →", f"{prefix}papers/?group=prediction"),
            "generative-models": (f"Explore all {gc.get('generation', 0)} generation papers in the Paper Index →", f"{prefix}papers/?group=generation"),
        }
        related_html = ""
        if slug in related_map:
            rtxt, rhref = related_map[slug]
            related_html = f'<div class="guide-related"><a href="{rhref}">{esc(rtxt)}</a></div>'

        prev_slot = '<div class="guide-pager-slot"></div>'
        if idx > 0:
            _, ps, plbl, _ = GUIDE_PAGES[idx - 1]
            phref = f"{prefix}guide/" if ps == "start-here" else f"{prefix}guide/{ps}/"
            prev_slot = (
                '<div class="guide-pager-slot">'
                '<span class="guide-pager-dir">Previous chapter</span>'
                f'<a href="{phref}">← {esc(plbl)}</a>'
                '</div>'
            )
        next_slot = '<div class="guide-pager-slot is-next"></div>'
        if idx + 1 < total_chapters:
            _, ns, nlbl, _ = GUIDE_PAGES[idx + 1]
            nhref = f"{prefix}guide/" if ns == "start-here" else f"{prefix}guide/{ns}/"
            next_slot = (
                '<div class="guide-pager-slot is-next">'
                '<span class="guide-pager-dir">Next chapter</span>'
                f'<a href="{nhref}">{esc(nlbl)} →</a>'
                '</div>'
            )

        body = f"""
  <main class="wrap">
    <div class="guide-layout">
      <details class="guide-toc-mobile">
        <summary>{idx + 1:02d} · {esc(label)}</summary>
        <div class="guide-toc-list">{sidebar_html}</div>
      </details>
      <nav class="guide-toc" aria-label="Reading guide chapters">
        {sidebar_html}
      </nav>
      <article class="prose">
        <div class="guide-kicker">Reading Guide · {idx + 1:02d} / {total_chapters:02d} · {esc(group)}</div>
        {article_html}
        {fig_html}
        {coverage_html}
        {related_html}
        <nav class="guide-pager" aria-label="Chapter navigation">
          {prev_slot}
          {next_slot}
        </nav>
        <p class="small muted" style="margin-top:16px">Source: <a href="{REPO_URL}/blob/main/{esc(src_rel)}" target="_blank" rel="noopener noreferrer">{esc(src_rel)} ↗</a></p>
      </article>
    </div>
  </main>
"""
        pages[out_path] = page_shell(
            title=f"{label} · Guide",
            description=f"{label} — in-site reading guide for Hard-Constrained Machine Learning.",
            active="guide",
            depth=depth,
            last_updated=last_updated,
            canonical_path=canonical,
            body=body,
            extra_scripts=extra_script,
        )
    return pages


def build_papers(data: dict) -> str:
    s = data["stats"]
    last_updated = s["last_updated"]
    body = f"""
  <main class="wrap">
    <section class="page-head">
      <h1>Paper Index</h1>
      <p class="small muted" style="margin:0">{s['unique_papers']} unique papers ({s['total_listings']} listings, {s['min_year']}–{s['max_year']}) · Updated <time datetime="{esc(last_updated)}">{esc(last_updated)}</time></p>
    </section>

    <section class="bib-controls">
      <div class="search-line">
        <input type="search" id="search-input" class="search-input" placeholder="Search title, mechanism keywords, venue, or section..." aria-label="Search papers">
      </div>

      <div class="tab-strip" id="group-tabs" role="tablist" aria-label="Filter by survey section"></div>

      <div class="toolbar-line">
        <span id="result-count">Loading...</span>
        <div class="toolbar-actions">
          <button type="button" class="text-btn small" id="toggle-filters" aria-expanded="false">Filters</button>
          <button type="button" class="text-btn small" id="copy-cite">Copy \\cite{{}}</button>
          <button type="button" class="text-btn small" id="download-csv">CSV</button>
          <button type="button" class="text-btn small" id="download-bib">BibTeX</button>
          <a class="small" href="{REPO_URL}/issues" target="_blank" rel="noopener noreferrer">Suggest a paper ↗</a>
        </div>
      </div>

      <div class="filter-panel" id="filter-panel" hidden>
        <select id="section-filter" class="select" aria-label="Filter by section"></select>
        <select id="venue-filter" class="select" aria-label="Filter by venue"></select>
        <select id="year-filter" class="select" aria-label="Filter by year"></select>
        <select id="sort-filter" class="select" aria-label="Sort papers">
          <option value="year-desc">Year ↓</option>
          <option value="year-asc">Year ↑</option>
          <option value="title-asc">Title A–Z</option>
        </select>
        <button type="button" class="text-btn small" id="reset-filters">Reset</button>
      </div>
    </section>

    <section class="bib-list" id="paper-list" aria-live="polite"></section>
  </main>
"""
    return page_shell(
        title="Paper Index",
        description="Searchable bibliography of 308 hard-constrained machine learning papers with BibTeX export.",
        active="papers",
        depth=1,
        last_updated=last_updated,
        canonical_path="papers/",
        body=body,
        extra_scripts=f'<script src="../assets/papers.js?v={asset_ver(WEB_ASSETS_SRC / "papers.js")}"></script>',
    )


def build_demos(last_updated: str) -> str:
    body = f"""
  <main class="wrap">
    <section class="page-head">
      <h1>Visual Essays</h1>
      <p class="small muted" style="margin:0">Interactive 2D walkthroughs accompanying the survey · Updated <time datetime="{esc(last_updated)}">{esc(last_updated)}</time></p>
    </section>

    <section class="section">
      <div class="guide-index-grid">
        <a class="guide-entry" href="{VISUAL_GUIDE_URL}" target="_blank" rel="noopener noreferrer">
          <span class="guide-entry-glyph" aria-hidden="true">
            <svg viewBox="0 0 26 26" fill="none" stroke="currentColor" stroke-width="1.4">
              <polygon points="4,22 22,22 4,4"/>
              <circle cx="18" cy="8" r="2.2" stroke="#9c4a35"/>
              <line x1="16.4" y1="9.6" x2="13.5" y2="12.5" stroke="#9c4a35" stroke-dasharray="2 2"/>
              <circle cx="13" cy="13" r="2" fill="currentColor" stroke="none"/>
            </svg>
          </span>
          <div>
            <span class="guide-entry-num">01 · MAIN VISUAL ESSAY · 15 MIN</span>
            <h3>Hard-Constrained Machine Learning ↗</h3>
            <p>Interactive 2D budget-triangle prediction demo comparing penalties, differentiable layers, feasible coordinates, and post-processing repair, followed by diffusion and flow sampling under constraints.</p>
            <span class="guide-entry-meta">3 interactive figures · emliang.github.io →</span>
          </div>
        </a>

        <a class="guide-entry" href="{HOMEO_BLOG_URL}" target="_blank" rel="noopener noreferrer">
          <span class="guide-entry-glyph" aria-hidden="true">
            <svg viewBox="0 0 26 26" fill="none" stroke="currentColor" stroke-width="1.4">
              <circle cx="13" cy="13" r="8.5" stroke-dasharray="2.5 2" stroke-opacity="0.55"/>
              <path d="M13 3.5 C19 4, 22 9, 20.5 15 C19 20.5, 13.5 22.5, 8 20.5 C3.5 18.8, 3.5 11, 6.5 7 C8.5 4.4, 10.5 3.3, 13 3.5 Z"/>
              <circle cx="13" cy="13" r="1.6" fill="currentColor" stroke="none"/>
            </svg>
          </span>
          <div>
            <span class="guide-entry-num">02 · COMPANION ESSAY · 10 MIN</span>
            <h3>Homeomorphism Methods ↗</h3>
            <p>One change of coordinates, three uses: move from a simple ball onto a feasible set via gauge maps for prediction recovery, projection-free optimization, and constrained sampling.</p>
            <span class="guide-entry-meta">Interactive coordinate explorer · emliang.github.io →</span>
          </div>
        </a>
      </div>
    </section>
  </main>
"""
    return page_shell(
        title="Visual Essays",
        description="Interactive visual essays accompanying the Hard-Constrained Machine Learning Survey.",
        active="demos",
        depth=1,
        last_updated=last_updated,
        canonical_path="demos/",
        body=body,
    )


def build_code(data: dict) -> str:
    last_updated = data["stats"]["last_updated"]
    gc = data["stats"]["group_counts"]
    body = f"""
  <main class="wrap">
    <section class="page-head">
      <h1>Minimal Implementations</h1>
      <p class="small muted" style="margin:0">Planned reference benchmarks for side-by-side comparison · Updated <time datetime="{esc(last_updated)}">{esc(last_updated)}</time></p>
    </section>

    <section class="section">
      <div class="prose" style="max-width:74ch">
        <p class="guide-lead">Rather than a heavy framework, this section will provide concise (50–120 line) PyTorch implementations on two shared toy benchmarks so every mechanism family can be compared directly on constraint residual, output utility, and inference latency.</p>

        <div class="table-wrap">
          <table>
            <thead>
              <tr><th>Benchmark</th><th>Feasible set</th><th>Planned mechanism baselines</th><th>Status</th></tr>
            </thead>
            <tbody>
              <tr>
                <td>2D Budget Simplex<br><span class="small muted" style="font-weight:400">Prediction</span></td>
                <td><code>y₁, y₂ ≥ 0</code>, <code>y₁ + y₂ ≤ 1</code></td>
                <td>Soft penalty, primal-dual Lagrangian, differentiable QP/completion layer, simplex/gauge parameterization, post-hoc projection</td>
                <td>Planned (Phase 3)</td>
              </tr>
              <tr>
                <td>2D Annulus Ring<br><span class="small muted" style="font-weight:400">Generation</span></td>
                <td><code>1 ≤ x₁² + x₂² ≤ 4</code></td>
                <td>Penalty/dual fine-tuned flow matching, reflected &amp; manifold sampling, polar parameterization, step-wise guidance &amp; projection</td>
                <td>Planned (Phase 3)</td>
              </tr>
            </tbody>
          </table>
        </div>

        <h2>Evaluation Contract</h2>
        <p>Each script will be CI-tested with <code>pytest</code> and report four standardized quantities: maximum and mean constraint residual, task objective or sample fidelity, wall-clock runtime, and supported constraint scope.</p>
        <div class="guide-related">
          <a href="../papers/?group=prediction">Browse {gc.get('prediction', 0)} prediction papers →</a> &nbsp;·&nbsp;
          <a href="../papers/?group=generation">Browse {gc.get('generation', 0)} generation papers →</a> &nbsp;·&nbsp;
          <a href="{REPO_URL}/blob/main/CONTRIBUTING.md" target="_blank" rel="noopener noreferrer">Contribute code ↗</a>
        </div>
      </div>
    </section>
  </main>
"""
    return page_shell(
        title="Code",
        description="Planned minimal PyTorch reference benchmarks for hard-constrained machine learning.",
        active="code",
        depth=1,
        last_updated=last_updated,
        canonical_path="code/",
        body=body,
    )


def redirect_page(target: str) -> str:
    return (
        f'<!DOCTYPE html><html lang="en"><head><meta charset="utf-8">'
        f'<meta http-equiv="refresh" content="0; url={esc(target)}">'
        f'<link rel="canonical" href="{esc(target)}">'
        f'<title>Redirecting...</title></head>'
        f'<body><p>Redirecting to <a href="{esc(target)}">{esc(target)}</a>.</p></body></html>\n'
    )


def main() -> None:
    data = json.loads((SITE_DIR / "data" / "papers.json").read_text(encoding="utf-8"))
    last_updated = data["stats"]["last_updated"]

    ASSETS_DST.mkdir(parents=True, exist_ok=True)
    for asset in WEB_ASSETS_SRC.glob("*"):
        if asset.is_file():
            shutil.copy2(asset, ASSETS_DST / asset.name)

    FIGURES_DST.mkdir(parents=True, exist_ok=True)
    for svg in FIGURES_SRC.glob("*.svg"):
        shutil.copy2(svg, FIGURES_DST / svg.name)

    pages: dict[pathlib.Path, str] = {
        SITE_DIR / "index.html": build_home(data),
        SITE_DIR / "papers" / "index.html": build_papers(data),
        SITE_DIR / "demos" / "index.html": build_demos(last_updated),
        SITE_DIR / "code" / "index.html": build_code(data),
        SITE_DIR / "taxonomy" / "index.html": redirect_page("../guide/taxonomy-overview/"),
        SITE_DIR / "blogs" / "index.html": redirect_page("../demos/"),
        SITE_DIR / "implementations" / "index.html": redirect_page("../code/"),
    }
    pages.update(build_guide_pages(data))

    for path, content in pages.items():
        path.parent.mkdir(parents=True, exist_ok=True)
        path.write_text(content, encoding="utf-8")

    (SITE_DIR / ".nojekyll").write_text("", encoding="utf-8")
    print(f"Built {len(pages)} monograph portal pages ({len(GUIDE_PAGES)} native guide pages, updated {last_updated}).")


if __name__ == "__main__":
    main()
