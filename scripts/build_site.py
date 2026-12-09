#!/usr/bin/env python3
"""Build the Academic Monograph / Living Survey Portal under site/ from single-source data and docs/."""

from __future__ import annotations

import hashlib
import html
import json
import pathlib
import re
import shutil
import xml.etree.ElementTree as ET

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
    "%3Crect x='0.75' y='0.75' width='30.5' height='30.5' rx='7' fill='%23fcfbf9' stroke='%23d4d1c8' stroke-width='1.5'/%3E"
    "%3Cpath d='M15 7 A10 10 0 0 1 25 17' fill='none' stroke='%239fb0aa' stroke-width='1.5' stroke-dasharray='2.6 2'/%3E"
    "%3Cpath d='M15 7 A10 10 0 1 0 25 17 Z' fill='%23d8eae2' stroke='%231f5c57' stroke-width='2' stroke-linejoin='round'/%3E"
    "%3Cpolygon points='14,14.5 17.5,18 14,21.5 10.5,18' fill='%231f5c57'/%3E"
    "%3C/svg%3E"
)

GUIDE_CHAPTERS = [
    {
        "slug": "start-here",
        "title": "Start Here",
        "sources": ["docs/start-here.md"],
        "subitems": [
            ("Claim types", "the-first-distinction"),
            ("Four questions", "the-four-questions-to-ask"),
            ("Why mechanism matters", "why-mechanism-matters"),
        ],
    },
    {
        "slug": "choosing-a-method",
        "title": "Choosing a Method",
        "sources": [
            "docs/reader-guide/which-method-family.md",
            "docs/evaluation/method-selection-checklist.md",
        ],
        "subitems": [
            ("By constraint regime", "by-regime"),
            ("Quick checklist", "quick-checklist"),
        ],
    },
    {
        "slug": "reading-a-claim",
        "title": "Reading a Claim",
        "sources": [
            "docs/reader-guide/how-to-read-a-hard-constraint-claim.md",
            "docs/evaluation/guarantee-terminology.md",
            "docs/evaluation/reporting-dimensions.md",
            "docs/reader-guide/common-failure-modes.md",
        ],
        "subitems": [
            ("Five-step contract", "claim-contract"),
            ("Guarantee terminology", "guarantee-terminology"),
            ("Reporting dimensions", "reporting-dimensions"),
            ("Common failure modes", "common-failure-modes"),
        ],
    },
    {
        "slug": "taxonomy",
        "title": "Taxonomy Notes",
        "sources": [
            "docs/taxonomy/overview.md",
            "docs/taxonomy/constraints.md",
            "docs/taxonomy/predictive-models.md",
            "docs/taxonomy/generative-models.md",
        ],
        "subitems": [
            ("Constraint families", "constraint-families"),
            ("Predictive models", "predictive-models"),
            ("Generative models", "generative-models"),
        ],
    },
    {
        "slug": "applications",
        "title": "Applications",
        "sources": [
            "docs/applications/optimization.md",
            "docs/applications/science.md",
            "docs/applications/constrained-synthesis.md",
        ],
        "subitems": [
            ("Optimization", "optimization"),
            ("Science", "science"),
            ("Constrained synthesis", "constrained-synthesis"),
        ],
    },
]

GUIDE_REDIRECTS = {
    "which-method-family": "../choosing-a-method/",
    "method-selection-checklist": "../choosing-a-method/#quick-checklist",
    "how-to-read-a-hard-constraint-claim": "../reading-a-claim/",
    "guarantee-terminology": "../reading-a-claim/#guarantee-terminology",
    "reporting-dimensions": "../reading-a-claim/#reporting-dimensions",
    "common-failure-modes": "../reading-a-claim/#common-failure-modes",
    "taxonomy-overview": "../taxonomy/",
    "constraints": "../taxonomy/#constraint-families",
    "predictive-models": "../taxonomy/#predictive-models",
    "generative-models": "../taxonomy/#generative-models",
    "optimization": "../applications/#optimization",
    "science": "../applications/#science",
    "constrained-synthesis": "../applications/#constrained-synthesis",
    "formulas": "../../formulas/",
}

DOC_TO_SITE_ROUTE = {
    "README.md": "",
    "docs/index.md": "guide/",
    "docs/start-here.md": "guide/",
    "docs/reader-guide/which-method-family.md": "guide/choosing-a-method/",
    "docs/evaluation/method-selection-checklist.md": "guide/choosing-a-method/#quick-checklist",
    "docs/reader-guide/how-to-read-a-hard-constraint-claim.md": "guide/reading-a-claim/",
    "docs/evaluation/guarantee-terminology.md": "guide/reading-a-claim/#guarantee-terminology",
    "docs/evaluation/reporting-dimensions.md": "guide/reading-a-claim/#reporting-dimensions",
    "docs/reader-guide/common-failure-modes.md": "guide/reading-a-claim/#common-failure-modes",
    "docs/taxonomy/overview.md": "guide/taxonomy/",
    "docs/taxonomy/constraints.md": "guide/taxonomy/#constraint-families",
    "docs/taxonomy/predictive-models.md": "guide/taxonomy/#predictive-models",
    "docs/taxonomy/generative-models.md": "guide/taxonomy/#generative-models",
    "docs/reference/core-mechanisms.md": "formulas/",
    "docs/applications/optimization.md": "guide/applications/#optimization",
    "docs/applications/science.md": "guide/applications/#science",
    "docs/applications/constrained-synthesis.md": "guide/applications/#constrained-synthesis",
    "docs/papers/surveys.md": "papers/?group=surveys",
    "docs/papers/prediction.md": "papers/?group=prediction",
    "docs/papers/generation.md": "papers/?group=generation",
    "docs/papers/applications.md": "papers/?group=applications",
}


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
    extra_head: str = "",
    extra_scripts: str = "",
) -> str:
    prefix = "../" * depth
    nav_items = [
        ("home", "Overview", prefix if depth else "./"),
        ("guide", "Guide", f"{prefix}guide/"),
        ("formulas", "Formulas", f"{prefix}formulas/"),
        ("papers", "Papers", f"{prefix}papers/"),
        ("blogs", "Blogs", f"{prefix}blogs/"),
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
  <link rel="stylesheet" href="{prefix}assets/style.css?v={asset_ver(WEB_ASSETS_SRC / 'style.css')}">{extra_head}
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
      <span><a href="{REPO_URL}" target="_blank" rel="noopener noreferrer">GitHub</a> · <a href="{prefix}formulas/">Formulas</a> · <a href="{prefix}blogs/">Blogs</a> · <a href="{REPO_URL}/issues" target="_blank" rel="noopener noreferrer">Suggest a Paper</a></span>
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


def _slugify_heading(text: str) -> str:
    s = re.sub(r"<[^>]+>", "", text).strip().lower()
    s = re.sub(r"[^a-z0-9\s-]", "", s)
    return re.sub(r"\s+", "-", s).strip("-")


def render_markdown_doc(
    md_path: pathlib.Path,
    source_rel: str,
    site_prefix: str,
    *,
    demote_headings: int = 0,
    first_heading_id: str = "",
    first_heading_override: str = "",
    allow_lead: bool = True,
) -> str:
    lines = md_path.read_text(encoding="utf-8").splitlines()
    out: list[str] = []
    i = 0
    seen_first_heading = False

    while i < len(lines):
        stripped = lines[i].strip()
        if not stripped:
            i += 1
            continue
        if seen_first_heading and stripped.startswith("[Home](") and "·" in stripped:
            i += 1
            continue

        hm = re.match(r"^(#{1,4})\s+(.*)$", stripped)
        if hm:
            raw_lvl = len(hm.group(1))
            lvl = min(4, raw_lvl + demote_headings)
            heading_txt = hm.group(2)
            id_attr = ""
            if not seen_first_heading:
                seen_first_heading = True
                if first_heading_override:
                    heading_txt = first_heading_override
                if first_heading_id:
                    id_attr = f' id="{esc(first_heading_id)}"'
            elif lvl == 2:
                id_attr = f' id="{esc(_slugify_heading(heading_txt))}"'
            out.append(f"<h{lvl}{id_attr}>{render_inline_md(heading_txt, source_rel, site_prefix)}</h{lvl}>")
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
        cls = ' class="guide-lead"' if allow_lead and seen_first_heading and not any(x.startswith("<p") for x in out) else ""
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
          <a href="formulas/">Formulas</a>
          <a href="blogs/">Blogs</a>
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
        <a class="small" href="guide/">All {len(GUIDE_CHAPTERS)} chapters →</a>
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
            <h3>Start Here</h3>
            <p>First distinction among feasibility claim types, the four core questions, and why mechanism beats application labels.</p>
            <span class="guide-entry-meta">Claim types &amp; four questions →</span>
          </div>
        </a>

        <a class="guide-entry" href="guide/choosing-a-method/">
          <span class="guide-entry-glyph" aria-hidden="true">
            <svg viewBox="0 0 26 26" fill="none" stroke="currentColor" stroke-width="1.4" stroke-linecap="round">
              <circle cx="5" cy="13" r="2" fill="currentColor" stroke="none"/>
              <path d="M7 13 H12 M12 6 V20 M12 6 H20 M12 13 H20 M12 20 H20"/>
              <circle cx="21" cy="6" r="1.8"/><circle cx="21" cy="13" r="1.8"/><circle cx="21" cy="20" r="1.8"/>
            </svg>
          </span>
          <div>
            <h3>Choosing a Method</h3>
            <p>Narrow candidate families by constraint geometry, inference-time solver budget, discrete structure, and certification needs.</p>
            <span class="guide-entry-meta">Decision guide &amp; checklist →</span>
          </div>
        </a>

        <a class="guide-entry" href="guide/reading-a-claim/">
          <span class="guide-entry-glyph" aria-hidden="true">
            <svg viewBox="0 0 26 26" fill="none" stroke="currentColor" stroke-width="1.4">
              <polygon points="13,3 23,13 13,23 3,13"/>
              <line x1="13" y1="3" x2="13" y2="23" stroke-opacity="0.45"/>
              <line x1="3" y1="13" x2="23" y2="13" stroke-opacity="0.45"/>
            </svg>
          </span>
          <div>
            <h3>Reading a Claim</h3>
            <p>Treat every hard-constraint paper as a contract: guarantee terminology, reporting dimensions, and common failure modes.</p>
            <span class="guide-entry-meta">Claim contract &amp; guarantee ladder →</span>
          </div>
        </a>

        <a class="guide-entry" href="guide/taxonomy/">
          <span class="guide-entry-glyph" aria-hidden="true">
            <svg viewBox="0 0 26 26" fill="none" stroke="currentColor" stroke-width="1.4" stroke-linecap="round">
              <line x1="4" y1="20" x2="22" y2="6"/>
              <circle cx="8" cy="9" r="2.2" stroke="#9c4a35"/>
              <line x1="9.6" y1="10.8" x2="12.6" y2="13.4" stroke="#9c4a35" stroke-dasharray="2 2"/>
              <circle cx="13.2" cy="13" r="2" fill="currentColor" stroke="none"/>
            </svg>
          </span>
          <div>
            <h3>Taxonomy &amp; Applications</h3>
            <p>Constraint families, predictive and generative branches, and domain benchmarks across optimization, science, and synthesis.</p>
            <span class="guide-entry-meta">Taxonomy notes &amp; domain guides →</span>
          </div>
        </a>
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
        description=f"Living survey companion for hard-constrained machine learning: contents, reading guide, and {s['unique_papers']}-paper bibliography.",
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


def _render_figure(fname: str, caption: str, site_prefix: str) -> str:
    v_desk = asset_ver(FIGURES_SRC / f"{fname}.svg")
    v_mob = asset_ver(FIGURES_SRC / f"{fname}-mobile.svg")
    return (
        '<figure style="margin:24px 0">'
        '<div class="fig-canvas"><picture>'
        f'<source media="(max-width: 560px)" srcset="{site_prefix}assets/figures/{fname}-mobile.svg?v={v_mob}">'
        f'<img src="{site_prefix}assets/figures/{fname}.svg?v={v_desk}" alt="{esc(caption)}">'
        '</picture></div>'
        f'<figcaption><strong>Figure.</strong> {esc(caption)}</figcaption>'
        '</figure>'
    )


def _render_subsection_coverage(prefix_code: str, filter_href: str, heading: str, data: dict, site_prefix: str, rep_limit: int = 4) -> str:
    papers = data["papers"]
    taxonomy = data["taxonomy"]
    sec_counts = data["stats"]["section_counts"]
    total = _count_papers_for_prefix(papers, prefix_code)
    nodes = _find_subtree_by_prefix(taxonomy, prefix_code)
    toc_html = _render_guide_toc_entries(nodes, sec_counts, site_prefix) if nodes else ""

    rep_block = ""
    if rep_limit > 0:
        reps = _select_representative_papers(papers, prefix_code, limit=rep_limit)
        if reps:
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
                '<div class="guide-rep-label">Representative papers</div>'
                + "".join(rep_items)
                + "</div>"
            )

    return (
        '<div class="guide-coverage">'
        '<div class="guide-coverage-head">'
        f'<span class="guide-coverage-title">{esc(heading)}</span>'
        f'<a class="small" href="{site_prefix}{filter_href}">View all {total} papers →</a>'
        '</div>'
        f'{toc_html}'
        f'{rep_block}'
        '</div>'
    )


def _render_guarantee_ladder(section_html: str) -> str:
    row_matches = re.findall(r"<tr><td>(.*?)</td><td>(.*?)</td></tr>", section_html, flags=re.S)
    if not row_matches:
        return section_html
    spec_by_key = [
        ("by construction", 1, 100, False),
        ("certified", 2, 86, False),
        ("solver tolerance", 3, 74, False),
        ("convergence", 4, 56, False),
        ("probabilistic", 5, 38, True),
        ("empirical", 6, 22, True),
    ]
    ladder_items = []
    for idx_g, (g_name, g_desc) in enumerate(row_matches):
        clean_name = re.sub(r"</?strong>", "", g_name).strip()
        lname = clean_name.lower()
        order, w, is_weak = 99, 40, False
        for key, ord_num, bar_w, weak_flag in spec_by_key:
            if key in lname:
                order, w, is_weak = ord_num, bar_w, weak_flag
                break
        weak_cls = " is-weak" if is_weak else ""
        row_html = (
            f'<div class="guarantee-row{weak_cls}">'
            f'<div><div class="guarantee-name">{clean_name}</div>'
            f'<div class="guarantee-bar" aria-hidden="true"><span style="width:{w}%"></span></div></div>'
            f'<div class="guarantee-desc">{g_desc}</div>'
            '</div>'
        )
        ladder_items.append((order, idx_g, row_html))
    ladder_items.sort(key=lambda t: (t[0], t[1]))
    ladder_html = f'<div class="guarantee-ladder" aria-label="Guarantee strength hierarchy">{"".join(t[2] for t in ladder_items)}</div>'
    return re.sub(r'<div class="table-wrap">.*?</div>', ladder_html, section_html, count=1, flags=re.S)


def _render_editorial_subgrid(section_html: str, card_cls: str) -> str:
    parts = re.split(r"(?=<h3>)", section_html)
    if len(parts) <= 1:
        return section_html
    head = parts[0]
    cards = []
    for block in parts[1:]:
        clean_blk = re.sub(r"<h3>\d+\.\s*", "<h3>", block, count=1)
        cards.append(f'<div class="editorial-card {card_cls}">{clean_blk}</div>')
    return head + f'<div class="editorial-grid">{"".join(cards)}</div>'


def _render_formula_figure(fname: str, caption: str, site_prefix: str) -> str:
    source = FIGURES_SRC / f"{fname}.svg"
    url = f"{site_prefix}assets/figures/{source.name}?v={asset_ver(source)}"
    panels = []
    for view in ET.parse(source).findall("{http://www.w3.org/2000/svg}view"):
        fragment = view.get("id", "")
        if fragment.startswith("mobile-"):
            _, _, width, height = view.attrib["viewBox"].split()
            panels.append(f'<img src="{url}#{esc(fragment)}" style="aspect-ratio:{width}/{height}" alt="">')
    return (
        '<figure class="formula-figure">'
        '<div class="fig-canvas">'
        f'<img class="formula-figure-wide" src="{url}" alt="">'
        f'<div class="formula-figure-stacked">{"".join(panels)}</div>'
        '</div>'
        f'<figcaption><strong>Figure.</strong> {caption}</figcaption>'
        '</figure>'
    )


def _sec_tag(code: str, site_prefix: str) -> str:
    return f'<a class="f-sec" href="{site_prefix}papers/?section={esc(code)}">§{esc(code)}</a>'


def _formula_ref(name: str, url: str, locator: str = "") -> str:
    detail = f' <span class="f-ref-locator">({esc(locator)})</span>' if locator else ""
    return f'<a class="f-ref" href="{esc(url)}">{esc(name)}{detail}</a>'


def _render_formula_table(
    headers: tuple[str, str, str],
    sections: list[tuple[str | None, list[tuple[str, str, str, str]]]],
    site_prefix: str,
) -> str:
    headings = "".join(f'<th scope="col" role="columnheader">{esc(header)}</th>' for header in headers)
    rows_html: list[str] = []
    for group_hdr, rows in sections:
        if group_hdr:
            rows_html.append(f'<tr class="formula-group" role="row"><td colspan="3" role="cell">{group_hdr}</td></tr>')
        for name, sec_code, formula, note in rows:
            tag = _sec_tag(sec_code, site_prefix) if sec_code else ""
            name_cell = f'<span class="f-name-txt">{name}</span>{tag}'
            rows_html.append(
                '<tr class="formula-entry" role="row">'
                f'<th class="f-name" scope="row" role="rowheader">{name_cell}</th>'
                f'<td class="f-eq" role="cell">{formula}</td>'
                f'<td class="f-note" role="cell">{note}</td>'
                "</tr>"
            )
    return (
        '<div class="table-wrap formula-table-wrap">'
        f'<table class="formula-table" role="table"><thead role="rowgroup"><tr role="row">{headings}</tr></thead>'
        f'<tbody role="rowgroup">{"".join(rows_html)}</tbody></table>'
        '</div>'
    )


def build_formulas(data: dict) -> str:
    last_updated = data["stats"]["last_updated"]
    gc = data["stats"]["group_counts"]
    site_prefix = "../"
    markdown_url = f"{REPO_URL}/blob/main/docs/reference/core-mechanisms.md"
    sparsemax_paper = "https://proceedings.mlr.press/v48/martins16.pdf#page=2"
    dc3_paper = "https://arxiv.org/html/2104.12225v1"
    rayen_update = "https://arxiv.org/html/2307.08336v2#S4.E10"
    safety_paper = "https://arxiv.org/html/2611.19366v1"
    soc_paper = "https://arxiv.org/html/2611.34136v1"
    one_step_paper = "https://proceedings.neurips.cc/paper_files/paper/2023/file/f3716db40060004d0629d4051b2c57ab-Paper-Conference.pdf#page=3"
    twister_paper = "https://arxiv.org/html/2609.35609v1"

    fig_ellipsoid = _render_formula_figure(
        "mechanism-ellipsoid-compare",
        "Same constraint, different returned points. A: ellipsoid $q(\\mathbf{s})=s_1^2+4s_2^2\\le 1$ with candidate $\\mathbf{u}=(1,1)$ and $\\mathbf{s}_0=(0,0)$. B: affine equality $y_1+y_2=1$ with $\\mathbf{u}=(0.8,0.8)$.",
        site_prefix,
    )
    fig_gen = _render_formula_figure(
        "mechanism-generation-compare",
        "Four continuous-state constraint-handling pathways: boundary reflection along the inward unit normal, feasible coordinates and convex PolyFlow steps, soft gradient guidance vs. exact projection, and ECI terminal correction with interpolation.",
        site_prefix,
    )
    fig_disc = _render_formula_figure(
        "mechanism-discrete-compare",
        "Discrete decoding mechanisms: current-proposal masking (MAP vs. conditional law $q_k$), probability-space KL correction (CDD), and multi-step trajectory conditioning (frozen $M_{k+1}$ with TWISTER reweighting vs. exact Doob $h$-transform $K^*_{k+1}$).",
        site_prefix,
    )

    feas_table = _render_formula_table(
        ("Layer", "Forward map or update", "Returned output & scope"),
        [
            (
                "<strong>Probability simplex</strong> &nbsp; $\\mathbf{y}\\ge 0,\\ \\mathbf{1}^\\top\\mathbf{y}=1$, with the same scores $\\mathbf{u}$",
                [
                    (_formula_ref("Softmax", sparsemax_paper, "Eq. 1"), "2.2.1", "$y_{L,i} = e^{u_i} / \\sum_k e^{u_k}$", "Strictly positive mass in every coordinate for finite scores."),
                    (_formula_ref("Sparsemax", sparsemax_paper, "Eq. 3"), "2.2.1", "$y_{L,i} = [u_i - \\tau]_+,\\quad \\sum_i [u_i - \\tau]_+ = 1$", "Exact Euclidean projection onto the simplex; scores at or below $\\tau$ receive zero mass."),
                ],
            ),
            (
                "<strong>Affine equalities</strong> &nbsp; $B\\mathbf{y} = \\mathbf{b}_{\\mathbf{x}}$ (worked example: $y_1 + y_2 = 1$)",
                [
                    (_formula_ref("KKT-hPINN", "https://arxiv.org/html/2402.07251v1#S3.E2", "Eq. 2"), "2.2.1", "$\\mathbf{y}_L = \\mathbf{u} - B^\\top(BB^\\top)^{-1}(B\\mathbf{u} - \\mathbf{b}_{\\mathbf{x}})$", "Nearest point (assumes full row rank for $B$). Candidate <code>(0.8, 0.8)</code> gives <code>(0.5, 0.5)</code>."),
                    (_formula_ref("DC3 completion", f"{dc3_paper}#S3.SS1", "§3.1, affine case"), "2.2.2", "$\\mathbf{y}_L = (\\mathbf{z},\\, B_D^{-1}(\\mathbf{b}_{\\mathbf{x}} - B_F\\mathbf{z})),\\quad B=[B_F\\ B_D]$", "Preserves free coordinates $\\mathbf{z}$ ($B_D$ nonsingular). Predicting $z=0.8$ gives <code>(0.8, 0.2)</code>."),
                ],
            ),
            (
                "<strong>Inequality constraints</strong> &nbsp; $\\operatorname{clip}$ acts componentwise on $[\\boldsymbol{\\ell}, \\mathbf{h}]$",
                [
                    (_formula_ref("HardNet-Aff", "https://arxiv.org/html/2410.10807v4#S4.E5", "Eq. 5"), "2.2.1", "$\\mathbf{y}_L = \\mathbf{u} + A^\\dagger[\\operatorname{clip}(A\\mathbf{u}) - A\\mathbf{u}]$", "Realizes the clipped measurements in one closed-form step when $A$ has full row rank."),
                    (
                        _formula_ref("HardNet++", "https://arxiv.org/html/2604.19669v2#S3.E4", "Eq. 4"),
                        "2.2.3",
                        "$\\mathbf{r}_j = \\mathbf{g}(\\mathbf{s}_j) - \\operatorname{clip}(\\mathbf{g}(\\mathbf{s}_j)),\\quad J_j = D\\mathbf{g}(\\mathbf{s}_j)$<br>$\\mathbf{s}_{j+1} = \\mathbf{s}_j - J_j^\\top(J_jJ_j^\\top + \\delta I)^{-1}\\mathbf{r}_j$",
                        "Starts at $\\mathbf{u}$ ($\\delta > 0$); recovers HardNet-Aff at $\\delta=0$ for affine full-row-rank $\\mathbf{g}$. Residual $\\mathbf{r}_J$ measures remaining violation.",
                    ),
                    (
                        _formula_ref("CAffNet", "https://arxiv.org/html/2605.24437v2#S3.SS2", "§3.2"),
                        "2.2.1",
                        "$\\mathbf{v}_S = \\mathbf{u} + A_S^\\dagger(\\mathbf{b}_S - A_S\\mathbf{u}) + (I - A_S^\\dagger A_S)\\mathbf{w}$<br>$\\mathbf{y}_L = \\mathbf{u}$ if $A\\mathbf{u}\\le\\mathbf{b}$, else $\\mathbf{v}_{S^\\star}$, &nbsp;$S^\\star\\in\\arg\\min_{S:\\,A\\mathbf{v}_S\\le\\mathbf{b}}\\|\\mathbf{v}_S - \\mathbf{u}\\|_p$",
                        "Uses learned $\\mathbf{w}$ and row subsets of size $1\\le |S|\\le\\min(m,n)$ for $A\\in\\mathbb{R}^{m\\times n}$.",
                    ),
                ],
            ),
            (
                "<strong>Radial maps and cone constraints</strong> &nbsp; Candidate $\\mathbf{p} + t\\mathbf{d}$ ($t\\ge 0$, unit direction $\\mathbf{d}$, boundary distance $R$)",
                [
                    (_formula_ref("RAYEN", rayen_update, "Eq. 10"), "2.3.3", "$\\mathbf{z}_L = \\mathbf{p} + \\min\\{t, R\\}\\,\\mathbf{d}$", "Keeps feasible ray lengths and caps exterior ones at the boundary; eliminates affine equalities first via $\\mathbf{y}_L = \\mathbf{y}_p + N\\mathbf{z}_L$."),
                    (_formula_ref("Soft-radial projection", "https://arxiv.org/html/2602.03461v2#S2.Thmtheorem1", "Def. 2.1"), "2.3.3", "$\\mathbf{z}_L = \\mathbf{p} + \\omega(t^2)\\min\\{t, R\\}\\,\\mathbf{d},\\quad 0 \\lt \\omega(t^2) \\lt 1$", "From an interior anchor $\\mathbf{p}$ of a closed convex set, returns a strictly interior output."),
                    (_formula_ref("Ray and scale", "https://mdpi-res.com/d_attachment/mathematics/mathematics-12-03788/article_deploy/mathematics-12-03788.pdf#page=6", "Eq. 15"), "2.3.3", "$\\mathbf{z}_L = \\mathbf{p} + \\alpha R\\,\\mathbf{d},\\quad 0\\le\\alpha\\le 1$", "Predicted fraction $\\alpha$ selects a point on the bounded feasible segment ($R \\lt \\infty$)."),
                    (
                        _formula_ref("SOC-Net", f"{soc_paper}#S3.E7", "Eq. 7"),
                        "2.2.1",
                        "$\\mathbf{w} = M\\mathbf{u} + \\mathbf{h},\\quad \\mathcal{A} = \\mathbf{h} + \\operatorname{range}(M)$<br>$\\mathbf{y}_L = \\mathbf{u} + M^\\dagger[\\Pi_{\\mathcal{A}\\cap Q}(\\mathbf{w}) - \\mathbf{w}]$",
                        "Nearest point in reachable cone coordinates, mapped back to output space (closed-form $\\Pi_Q$ below when $M$ is surjective).",
                    ),
                ],
            ),
            (
                "<strong>Worked example: same ellipsoid and candidate</strong> &nbsp; $q(\\mathbf{s}) = \\mathbf{s}^\\top H\\mathbf{s}\\le 1,\\ H=\\operatorname{diag}(1,4),\\ \\mathbf{u}=(1,1),\\ \\mathbf{s}_0=\\mathbf{0}$",
                [
                    (
                        f"{_formula_ref('RAYEN', rayen_update)} &amp; {_formula_ref('SOC-Net', f'{soc_paper}#S3.E7')}",
                        "2.3.3",
                        "$\\mathbf{y}_L = \\mathbf{u} / \\max\\{1, \\sqrt{q(\\mathbf{u})}\\}$<br><span class=\"muted small\">Center $\\mathbf{0}$ for RAYEN; lift $(1, H^{1/2}\\mathbf{y})$ for SOC-Net.</span>",
                        "<code>(0.447, 0.447)</code> — both preserve the ray direction from the origin.",
                    ),
                    (
                        _formula_ref("DFWLayer", "https://arxiv.org/html/2308.10806v2#S2", "§2, ellipsoid case"),
                        "2.2.3",
                        "$\\mathbf{a}_j = -H^{-1}\\mathbf{g}_j / \\sqrt{\\mathbf{g}_j^\\top H^{-1}\\mathbf{g}_j},\\quad \\mathbf{g}_j = \\mathbf{s}_j - \\mathbf{u}$<br>$\\mathbf{s}_{j+1} = \\mathbf{s}_j + \\eta_j(\\mathbf{a}_j - \\mathbf{s}_j)$",
                        "<code>(0.894, 0.224)</code> after one feasible Frank–Wolfe step with exact line search $\\eta_0 = 1$.",
                    ),
                    (
                        _formula_ref("Polynomial safety layer", f"{safety_paper}#S2.E2", "Eq. 2"),
                        "2.2.3",
                        "$\\mathbf{s}_{j+1} = \\mathbf{s}_j - \\gamma_j[\\mathbf{g}_j + 2m\\,q(\\mathbf{s}_j)^{k_j - 1} H\\mathbf{s}_j]$",
                        "<code>(0.111, 0.111)</code> after one feasible interior step ($m = k_0 = 1,\\ \\gamma_0 = 1/9$; adds $(m/k_j)q(\\mathbf{s})^{k_j}$ with gradient $2mH\\mathbf{s}$ at $k_j=1$).",
                    ),
                    (_formula_ref("Euclidean projection", f"{safety_paper}#S2.E1", "KKT of Eq. 1"), "2.4.2", "$\\mathbf{y}_L = (I + \\lambda H)^{-1}\\mathbf{u},\\quad \\lambda > 0,\\ q(\\mathbf{y}_L)=1$", "<code>(0.693, 0.361)</code> — nearest-point reference for $q(\\mathbf{u})>1$ (keeps feasible $\\mathbf{u}$ unchanged)."),
                ],
            ),
            (
                "<strong>Optimization and finite projection</strong> &nbsp; $\\mathcal{C} = \\{\\mathbf{s}:A\\mathbf{s}=\\mathbf{b},\\ 0\\le\\mathbf{s}\\le\\mathbf{h}\\}$ (OptNet, GLinSAT); $\\{\\mathbf{s}:A\\mathbf{s}=\\mathbf{b},\\ \\mathbf{s}\\ge\\mathbf{0}\\}$ (ProjectNet)",
                [
                    (_formula_ref("OptNet", "https://proceedings.mlr.press/v70/amos17a/amos17a.pdf#page=3", "Eq. 2, box case"), "2.2.3", "$\\mathbf{s}^\\star = \\arg\\min_{\\mathbf{s}\\in\\mathcal{C}}\\bigl(\\tfrac{1}{2}\\mathbf{s}^\\top Q\\mathbf{s} + \\mathbf{q}^\\top\\mathbf{s}\\bigr),\\quad Q\\succ 0$", "Solves the QP specified by $(Q,\\mathbf{q})$ to solver accuracy ($Q=I,\\ \\mathbf{q}=-\\mathbf{u}$ gives Euclidean projection)."),
                    (
                        _formula_ref("GLinSAT", "https://proceedings.neurips.cc/paper_files/paper/2024/file/dd73f39426a03131c38c8d943153d44b-Paper-Conference.pdf#page=5", "Eqs. 3, 6"),
                        "2.2.3",
                        "$\\mathbf{s}^\\star = \\arg\\min_{\\mathbf{s}\\in\\mathcal{C}}\\bigl(-\\mathbf{c}^\\top\\mathbf{s} + \\beta^{-1}\\sum_i \\phi(s_i/h_i)\\bigr)$<br>$\\phi(t)=t\\log t+(1-t)\\log(1-t)$<br>$\\mathbf{a}_j = \\mathbf{h}\\odot\\sigma(\\beta\\,\\mathbf{h}\\odot(\\mathbf{c} + A^\\top\\boldsymbol{\\lambda}_j))$",
                        "Box-bounded running average $\\mathbf{s}_j = (1-\\tau_j)\\mathbf{s}_{j-1} + \\tau_j\\mathbf{a}_j$, stopped when $\\|A\\mathbf{s}_j - \\mathbf{b}\\|_2 \\le \\varepsilon$.",
                    ),
                    (
                        _formula_ref("ProjectNet", "https://ojs.aaai.org/index.php/AAAI/article/download/25884/25656#page=4", "Alg. 1"),
                        "2.2.3",
                        "$\\mathbf{a} = P_E(\\mathbf{z}+\\mathbf{p}),\\quad \\mathbf{p}^+ = \\mathbf{z}+\\mathbf{p}-\\mathbf{a}$<br>$\\mathbf{z}^+ = [\\mathbf{a}+\\mathbf{q}]_+,\\quad \\mathbf{q}^+ = \\mathbf{a}+\\mathbf{q}-\\mathbf{z}^+$",
                        "Each Dykstra sweep (with $P_E(\\mathbf{t}) = \\mathbf{t} - A^\\dagger(A\\mathbf{t}-\\mathbf{b})$) ends nonnegative; the equality can keep a finite residual.",
                    ),
                ],
            ),
        ],
        site_prefix,
    )

    backward_table = _render_formula_table(
        ("Backward rule", "Jacobian computation", "Differentiated quantity & scope"),
        [
            (
                None,
                [
                    (_formula_ref("Unrolled differentiation", one_step_paper, "Eqs. 1–2"), "2.2.3", "$G_{j+1} = A_j G_j + B_j,\\qquad G_0 = D_{\\mathbf{u}}\\mathbf{s}_0$", "Exact Jacobian $G_J$ of the $J$ executed steps, including any dependence of $\\mathbf{s}_0$ on $\\mathbf{u}$."),
                    (_formula_ref("Implicit differentiation", "https://proceedings.neurips.cc/paper_files/paper/2022/file/228b9279ecf9bbafe582406850c57115-Paper-Conference.pdf#page=3", "Eqs. 1–2"), "2.2.3", "$R_{\\mathbf{s}} G_\\star = -R_{\\mathbf{u}},\\qquad R(\\mathbf{s}^\\star, \\mathbf{u}) = 0$", "Computes solution sensitivity $G_\\star = D_{\\mathbf{u}}\\mathbf{s}^\\star$ where $R$ is smooth and $R_{\\mathbf{s}}$ is invertible."),
                    (_formula_ref("One-step approximation", one_step_paper, "Eq. 4"), "2.2.3", "$\\widetilde{G}_J = B_{J-1}$", "Differentiates only the final update with $\\mathbf{s}_{J-1}$ held fixed; requires $\\mathcal{T}_{J-1}$ to depend explicitly on $\\mathbf{u}$ (otherwise $\\widetilde{G}_J = 0$)."),
                ],
            )
        ],
        site_prefix,
    )

    gen_table = _render_formula_table(
        ("Mechanism", "Computation", "Effect on sampling & feasibility"),
        [
            (
                "<strong>Training-Based Methods</strong>",
                [
                    (
                        _formula_ref("Terminal-loss training", f"{markdown_url}#3-continuous-diffusion-and-flow-sampling", "survey summary"),
                        "3.3.1",
                        "$\\theta^\\star \\in \\arg\\min_\\theta \\bigl[\\mathcal{L}_{\\mathrm{gen}}(\\theta) + \\eta\\,\\mathbb{E}[V_{\\mathbf{c}}(\\mathbf{X}_T)]\\bigr]$<br>$\\mathbf{X}_T \\sim p_\\theta(\\cdot\\mid\\mathbf{c}),\\qquad \\eta \\ge 0$",
                        "Shapes the sampler parameters; a finite penalty can still leave violations in some draws.",
                    ),
                ],
            ),
            (
                "<strong>Geometry-Aware Sampling</strong>",
                [
                    (
                        _formula_ref("Boundary reflection", "https://proceedings.mlr.press/v202/lou23a/lou23a.pdf#page=3", "Eqs. 10, 12"),
                        "3.3.2.1",
                        "$\\mathrm{d}\\mathbf{x}_t = \\mathbf{v}_\\theta\\,\\mathrm{d}t + \\sigma(t)\\,\\mathrm{d}\\mathbf{w}_t + \\mathbf{n}_{\\mathbf{c}}(\\mathbf{x}_t)\\,\\mathrm{d}L_t$",
                        "From a feasible start, reflection along the inward unit normal $\\mathbf{n}_{\\mathbf{c}}(\\mathbf{x}_t)$ keeps the continuous path in $\\mathcal{K}_{\\mathbf{c}}$; nondecreasing local time $L_t$ grows only on $\\partial\\mathcal{K}_{\\mathbf{c}}$.",
                    ),
                    (
                        _formula_ref("Manifold step", "https://proceedings.neurips.cc/paper_files/paper/2022/file/105112d52254f86d5854f3da734a52b4-Paper-Conference.pdf#page=4", "Alg. 1"),
                        "3.3.2.2",
                        "$\\mathbf{x}_{k+1} = \\operatorname{Exp}_{\\mathbf{x}_k}\\bigl(\\Delta t_k\\,\\mathbf{v}_k + \\sigma_k\\sqrt{\\Delta t_k}\\,\\boldsymbol{\\xi}_k\\bigr)$<br>$\\mathbf{v}_k, \\boldsymbol{\\xi}_k \\in T_{\\mathbf{x}_k}\\mathcal{K}_{\\mathbf{c}},\\qquad \\Delta t_k = t_{k+1} - t_k$",
                        "With a feasible start and tangent Gaussian $\\boldsymbol{\\xi}_k$, the exponential map stays on a geodesically complete manifold.",
                    ),
                ],
            ),
            (
                "<strong>Constraint Parameterization</strong>",
                [
                    (
                        _formula_ref("Feasible coordinates", "https://proceedings.neurips.cc/paper_files/paper/2023/file/85f5c7372625d1e0df0e3996f85062d6-Paper-Conference.pdf#page=5", "§3.1"),
                        "3.3.3",
                        "$\\mathbf{u}_T \\sim q_\\theta(\\cdot\\mid\\mathbf{c})\\ \\text{on }\\mathcal{U}_{\\mathbf{c}},\\quad \\mathbf{x}_T = \\Psi_{\\mathbf{c}}(\\mathbf{u}_T),\\quad \\Psi_{\\mathbf{c}}(\\mathcal{U}_{\\mathbf{c}}) \\subseteq \\mathcal{K}_{\\mathbf{c}}$",
                        "Evolves unconstrained reference coordinates and maps to $\\mathcal{K}_{\\mathbf{c}}$ (mirror diffusion uses the inverse mirror map $\\Psi_{\\mathbf{c}} = \\nabla\\varphi^*$).",
                    ),
                    (
                        _formula_ref("Feasibility-preserving step (PolyFlow)", "https://arxiv.org/html/2606.13400v1#S4.SS3", "Eq. 13"),
                        "3.3.3",
                        "$\\mathbf{x}_{k+1} = (1 - \\alpha_k)\\mathbf{x}_k + \\alpha_k\\mathbf{b}_k,\\qquad 0\\le\\alpha_k\\le 1,\\quad \\mathbf{x}_k, \\mathbf{b}_k \\in \\mathcal{K}_{\\mathbf{c}}$",
                        "If $\\mathcal{K}_{\\mathbf{c}}$ is convex, every step remains feasible; PolyFlow follows a predicted ray to the polytope boundary to obtain $\\mathbf{b}_k$.",
                    ),
                ],
            ),
            (
                "<strong>Guidance, Correction, and Search</strong>",
                [
                    (
                        _formula_ref("Gradient guidance", "https://proceedings.iclr.cc/paper_files/paper/2024/file/dfbb3d1807b21dadee735eb75069ada4-Paper-Conference.pdf#page=5", "gradient in Eq. 7"),
                        "3.3.4.1",
                        "$\\mathbf{x}_{k+1} = \\widetilde{\\mathbf{x}}_{k+1} - \\gamma_k J_k^\\top \\nabla V_{\\mathbf{c}}(\\widehat{\\mathbf{x}}_{T\\mid k})$",
                        "Illustrative state correction using the gradient through $D_\\theta$; does not guarantee feasibility.",
                    ),
                    (
                        _formula_ref("State projection", "https://arxiv.org/html/2402.03559v3#S4.SS2", "Alg. 1"),
                        "3.3.4.2",
                        "$\\mathbf{x}_{k+1} = \\Pi_{\\mathcal{K}_{\\mathbf{c}}}(\\widetilde{\\mathbf{x}}_{k+1})$",
                        "An exact projection snaps each iterate into $\\mathcal{K}_{\\mathbf{c}}$; sampling continues from the projected state.",
                    ),
                    (
                        _formula_ref("Terminal correction with interpolation (ECI)", "https://arxiv.org/html/2412.01786v2#S3.SS2", "adapted from Alg. 2"),
                        "3.3.4.2",
                        "$\\widehat{\\mathbf{x}}_{T\\mid k} = \\mathbf{x}_k + (T - t_k)\\mathbf{v}_k,\\qquad \\mathbf{x}_{T\\mid k}^{\\mathrm{corr}} = \\Pi_{\\mathcal{K}_{\\mathbf{c}}}(\\widehat{\\mathbf{x}}_{T\\mid k})$<br>$\\mathbf{x}_{k+1} = (1 - a)\\mathbf{x}_0 + a\\,\\mathbf{x}_{T\\mid k}^{\\mathrm{corr}},\\qquad a = t_{k+1}/T$",
                        "With $\\mathbf{v}_k = \\mathbf{v}_\\theta(\\mathbf{x}_k, t_k, \\mathbf{c})$, exact correction guarantees feasibility at $a=1$, not at intermediate interpolants.",
                    ),
                    (
                        _formula_ref("Candidate selection (SCG)", "https://arxiv.org/html/2402.14285v4#S4.SS3", "Eq. 15"),
                        "3.3.4.4",
                        "$\\mathbf{x}_{k+1}^{(j)} = \\Phi_\\theta(\\mathbf{x}_k, t_k, \\mathbf{c}, \\boldsymbol{\\epsilon}_k^{(j)}),\\quad j = 1,\\dots,M$<br>$j^\\star \\in \\arg\\min_j V_{\\mathbf{c}}(\\widehat{\\mathbf{x}}_{T\\mid k+1}^{(j)}),\\qquad \\mathbf{x}_{k+1} = \\mathbf{x}_{k+1}^{(j^\\star)}$",
                        "Keeps the best of $M$ proposals under a possibly nondifferentiable loss; selection alone does not guarantee feasibility.",
                    ),
                ],
            ),
        ],
        site_prefix,
    )

    disc_table = _render_formula_table(
        ("Mechanism", "Computation", "Output or sampling law"),
        [
            (
                None,
                [
                    (
                        _formula_ref("Joint decoding of the current proposal", "https://arxiv.org/html/2607.07026v1#S4.E4", "conditional law, Eq. 4"),
                        "3.3.4.3",
                        "$\\mathbf{x}^\\star \\in \\arg\\max_{\\mathbf{x}'\\in\\mathcal{K}_{\\mathbf{c}}} r_k(\\mathbf{x}'\\mid\\mathbf{s},\\mathbf{c})$<br>$q_k(\\mathbf{x}\\mid\\mathbf{s},\\mathbf{c}) = \\dfrac{r_k(\\mathbf{x}\\mid\\mathbf{s},\\mathbf{c})\\,\\mathbf{1}\\{\\mathbf{x}\\in\\mathcal{K}_{\\mathbf{c}}\\}}{Z(\\mathbf{s};\\mathbf{s})}$<br><span class=\"muted small\">with $Z(\\mathbf{s};\\mathbf{s}) > 0$</span>",
                        "MAP selects the highest-scoring valid completion; $q_k$ preserves relative probabilities among valid completions. "
                        + _formula_ref("COFFEE", "https://arxiv.org/html/2609.35924v1#A1.Thmtheorem4", "Cor. A.4")
                        + " conditions dependent scores on its retained graph.",
                    ),
                    (
                        _formula_ref("Categorical probability correction (CDD)", "https://arxiv.org/html/2503.09790v3#S4.E5", "Eq. 5"),
                        "3.3.4.3",
                        "$\\inf_{\\boldsymbol{\\pi}\\in\\Delta_{\\mathcal{V}}^n} D_{\\mathrm{KL}}(\\boldsymbol{\\pi}_k \\Vert \\boldsymbol{\\pi})$<br>subject to $\\operatorname{decode}_{\\max}(\\boldsymbol{\\pi}) \\in \\mathcal{K}_{\\mathbf{c}}$",
                        "Adjusts one distribution on $\\Delta_{\\mathcal{V}}$ per position. When attained, greedy decoding under the tie rule is valid; random draws can still violate $\\mathcal{K}_{\\mathbf{c}}$.",
                    ),
                    (
                        _formula_ref("Frozen one-step transition (TWISTER proposal)", f"{twister_paper}#S3.Thmtheorem8", "Prop. 3.8"),
                        "3.3.4.3",
                        "$M_{k+1}(\\mathbf{s}'\\mid\\mathbf{s}) = K_{k+1}(\\mathbf{s}'\\mid\\mathbf{s})\\,\\dfrac{Z(\\mathbf{s}';\\mathbf{s})}{Z(\\mathbf{s};\\mathbf{s})}$",
                        "With $Z(\\mathbf{s};\\mathbf{s})>0$, exact conditioned transition when token probabilities stay frozen at their predictions from $\\mathbf{s}$.",
                    ),
                    (
                        _formula_ref("Full trajectory conditioning (Doob $h$-transform)", f"{twister_paper}#S3.E5", "Eq. 5"),
                        "3.3.4.3",
                        "$K^*_{k+1}(\\mathbf{s}'\\mid\\mathbf{s}) = K_{k+1}(\\mathbf{s}'\\mid\\mathbf{s})\\,\\dfrac{h_{k+1}(\\mathbf{s}')}{h_k(\\mathbf{s})}$",
                        "With $h_k(\\mathbf{s})>0$, conditions the actual base transition on final validity, accounting for later denoiser updates (random start reweighted by $h_0$).",
                    ),
                ],
            )
        ],
        site_prefix,
    )

    body = f"""
  <main class="wrap formulas-main">
    <section class="page-head">
      <h1>Core Mechanism Formulas</h1>
      <p class="small muted" style="margin:0 0 14px">Equations and worked examples adapted from the cited papers and the survey's Appendices A–C · Updated <time datetime="{esc(last_updated)}">{esc(last_updated)}</time></p>
      <nav class="formula-jump" aria-label="Formula sections">
        <a href="#feasibility-layers">1. Feasibility layers</a>
        <a href="#backward-rules">2. Backward rules</a>
        <a href="#continuous-generation">3. Continuous generation</a>
        <a href="#discrete-decoding">4. Discrete decoding</a>
        <a class="muted" href="{markdown_url}" target="_blank" rel="noopener noreferrer">Markdown version ↗</a>
      </nav>
    </section>

    <section class="formula-legend" aria-label="Shared notation">
      <div class="formula-legend-col">
        <span class="formula-legend-label">Prediction notation</span>
        <span>$\\mathbf{{u}}$ raw candidate / scores · $\\mathbf{{y}}_L$ layer output · $\\mathbf{{z}}$ free coordinates · $A^\\dagger$ pseudoinverse · $\\Pi_C$ Euclidean projection · $[v]_+=\\max(v,0)$</span>
      </div>
      <div class="formula-legend-col">
        <span class="formula-legend-label">Generation &amp; decoding notation</span>
        <span>$\\mathcal{{K}}_{{\\mathbf{{c}}}}$ feasible set · $\\Phi_\\theta$ base step · $\\widehat{{\\mathbf{{x}}}}_{{T\\mid k}}=D_\\theta$ terminal estimate · $Z(\\mathbf{{s}}';\\mathbf{{s}})$ frozen valid-completion mass · $h_k(\\mathbf{{s}})$ true success probability</span>
      </div>
    </section>

    <section class="section" id="feasibility-layers">
      <div class="section-header">
        <h2>1. Predictive Feasibility Layers</h2>
        <a class="small" href="../papers/?group=prediction">Browse {gc.get('prediction', 0)} prediction papers →</a>
      </div>
      <p class="formula-lead">Two layers can satisfy the exact same constraint and return different points—differing in distance to $\\mathbf{{u}}$, boundary vs. interior placement, and active-set structure.</p>
      {fig_ellipsoid}
      {feas_table}

      <div class="formula-notes-grid">
        <div class="formula-note">
          <p class="formula-note-title">{_formula_ref("DC3 inequality step", f"{dc3_paper}#S3.SS2", "§3.2, affine case")} &amp; polyhedral ray distance</p>
          <p>Completing free coordinates with $C_{{\\mathbf{{x}}}}(\\mathbf{{z}})$ and taking $\\mathbf{{d}}=\\nabla\\|[\\mathbf{{g}}(C_{{\\mathbf{{x}}}}(\\mathbf{{z}}))]_+\\|_2^2$ yields
          $$C_{{\\mathbf{{x}}}}(\\mathbf{{z}}-\\eta\\mathbf{{d}}) = C_{{\\mathbf{{x}}}}(\\mathbf{{z}}) - \\eta\\bigl(\\mathbf{{d}},\\,-B_D^{{-1}}B_F\\mathbf{{d}}\\bigr),$$
          whose perturbations cancel identically in $B\\mathbf{{y}}$.</p>
          <p style="margin-bottom:0">For a polyhedron $a_i^\\top\\mathbf{{z}}\\le b_i$ with interior center $\\mathbf{{p}}$, the boundary distance along unit direction $\\mathbf{{d}}$ is $R=\\min_{{i:\\,a_i^\\top\\mathbf{{d}}>0}}(b_i-a_i^\\top\\mathbf{{p}})/(a_i^\\top\\mathbf{{d}})$ ($R=\\infty$ on unbounded rays).</p>
        </div>

        <div class="formula-note">
          <p class="formula-note-title">Closed-form Lorentz cone projection · {_formula_ref("SOC-Net", f"{soc_paper}#S3.E9", "Eq. 9")}</p>
          <p>For $\\|A\\mathbf{{y}}+\\mathbf{{b}}\\|_2\\le\\mathbf{{c}}^\\top\\mathbf{{y}}+d$, SOC-Net stacks $\\mathbf{{c}}^\\top$ above $A$ in $M$ with $\\mathbf{{h}}=(d,\\mathbf{{b}})$. When $M$ is surjective, the reachable slice is the Lorentz cone $Q=\\{{(a,\\mathbf{{v}}):\\rho=\\|\\mathbf{{v}}\\|_2\\le a\\}}$:</p>
          $$\\Pi_Q(a,\\mathbf{{v}}) = \\begin{{cases}}(a,\\mathbf{{v}}), & \\rho \\le a, \\\\ (0,\\mathbf{{0}}), & a \\le -\\rho, \\\\ \\tfrac{{a+\\rho}}{{2}}(1,\\mathbf{{v}}/\\rho), & |a| \\lt \\rho.\\end{{cases}}$$
        </div>
      </div>

      <div class="formula-note" style="margin-top:16px">
        <p class="formula-note-title">{_formula_ref("Polynomial safety layer step-size and depth error bounds", f"{safety_paper}#Thmtheorem1", "Thm. 1")}</p>
        <p style="margin-bottom:4px">Adding $(m/k_j)q(\\mathbf{{s}})^{{k_j}}$ to $\\frac{{1}}{{2}}\\|\\mathbf{{s}}-\\mathbf{{u}}\\|_2^2$ and starting at $\\mathbf{{s}}_0=\\mathbf{{0}}$ keeps every iterate feasible ($q(\\mathbf{{s}}_j)\\le 1$, including the boundary) and guarantees $\\|\\mathbf{{s}}_J-\\Pi_{{\\mathcal{{K}}}}(\\mathbf{{u}})\\|_2^2\\le E_J$ under</p>
        $$\\begin{{gathered}}m\\ge\\frac{{[\\sqrt{{q(\\mathbf{{u}})}}-1]_+}}{{2\\lambda_{{\\min}}(H)}},\\quad k_j\\in\\{{1,2,\\ldots\\}},\\\\ 0 \\lt \\gamma_j \\le \\frac{{1}}{{1+(4k_j-2)m\\lambda_{{\\max}}(H)}}.\\end{{gathered}}$$
        $$E_0=\\frac{{1}}{{\\lambda_{{\\min}}(H)}},\\qquad E_{{j+1}}=\\frac{{1-\\gamma_j}}{{1+\\gamma_j}}E_j+\\frac{{2\\gamma_j m}}{{(1+\\gamma_j)k_j}}.$$
      </div>
    </section>

    <section class="section" id="backward-rules">
      <div class="section-header">
        <h2>2. Backward Differentiation in Optimization Layers</h2>
        <a class="small" href="../papers/?section=2.2.3">Browse §2.2.3 optimization layers →</a>
      </div>
      <p class="formula-lead">Writing each forward step as $\\mathbf{{s}}_{{j+1}}=\\mathcal{{T}}_j(\\mathbf{{s}}_j,\\mathbf{{u}})$ with $A_j=D_{{\\mathbf{{s}}}}\\mathcal{{T}}_j$, $B_j=D_{{\\mathbf{{u}}}}\\mathcal{{T}}_j$, and $G_j=D_{{\\mathbf{{u}}}}\\mathbf{{s}}_j$, the backward pass forms $G^\\top\\bar{{\\mathbf{{s}}}}$ for upstream gradient $\\bar{{\\mathbf{{s}}}}$. Feasibility depends solely on the forward solver; the backward rule controls memory, speed, and gradient accuracy.</p>
      {backward_table}
    </section>

    <section class="section" id="continuous-generation">
      <div class="section-header">
        <h2>3. Continuous Diffusion and Flow Sampling</h2>
        <a class="small" href="../papers/?group=generation">Browse {gc.get('generation', 0)} generation papers →</a>
      </div>
      <p class="formula-lead">For condition $\\mathbf{{c}}$, the sampler advances from $\\mathbf{{x}}_0$ through states $\\mathbf{{x}}_k$ at times $0=t_0\\lt\\cdots\\lt t_N=T$, using base proposal $\\widetilde{{\\mathbf{{x}}}}_{{k+1}}=\\Phi_\\theta(\\mathbf{{x}}_k,t_k,\\mathbf{{c}},\\boldsymbol{{\\epsilon}}_k)$ and terminal estimate $\\widehat{{\\mathbf{{x}}}}_{{T\\mid k}}=D_\\theta(\\mathbf{{x}}_k,t_k,\\mathbf{{c}})$ with Jacobian $J_k=\\partial\\widehat{{\\mathbf{{x}}}}_{{T\\mid k}}/\\partial\\mathbf{{x}}_k$.</p>
      {fig_gen}
      {gen_table}
    </section>

    <section class="section" id="discrete-decoding">
      <div class="section-header">
        <h2>4. Discrete Constrained Decoding and Conditional Sampling</h2>
        <a class="small" href="../papers/?section=3.3.4.3">Browse §3.3.4.3 discrete decoding →</a>
      </div>
      <p class="formula-lead">Two decoders can both guarantee valid sequences yet induce different output distributions. Conditioning a local step differs from conditioning the full multi-step sampling trajectory whenever later denoiser evaluations shift token probabilities.</p>
      {fig_disc}

      <div class="formula-note" style="margin-bottom:20px">
        <p class="formula-note-title">Autoregressive global conditioning vs. legality masking · {_formula_ref("Grammar-Aligned Decoding", "https://arxiv.org/html/2405.21047v4#S2.E2", "Eq. 2")}</p>
        <p style="margin-bottom:4px">A legality mask removes tokens with no valid continuations. For $H_{{i-1}}>0$, exact global conditioning weights each choice by its future completion probability $H_i(\\mathbf{{x}}_{{\\le i}},\\mathbf{{c}})=\\Pr_{{p_\\theta}}(\\mathbf{{X}}\\in\\mathcal{{K}}_{{\\mathbf{{c}}}}\\mid\\mathbf{{X}}_{{\\le i}}=\\mathbf{{x}}_{{\\le i}},\\mathbf{{c}})$:</p>
        $$\\begin{{aligned}}&p_\\theta(x_i\\mid\\mathbf{{x}}_{{\\lt i}},\\mathbf{{c}},\\mathbf{{X}}\\in\\mathcal{{K}}_{{\\mathbf{{c}}}})\\\\
        &\\quad = p_\\theta(x_i\\mid\\mathbf{{x}}_{{\\lt i}},\\mathbf{{c}})\\,\\frac{{H_i(\\mathbf{{x}}_{{\\le i}},\\mathbf{{c}})}}{{H_{{i-1}}(\\mathbf{{x}}_{{\\lt i}},\\mathbf{{c}})}}.\\end{{aligned}}$$
      </div>

      <p class="small muted" style="margin:0 0 10px">For masked diffusion with base transition $K_{{k+1}}(\\mathbf{{s}}'\\mid\\mathbf{{s}})$, completed sequence $\\mathbf{{X}}_N$ of length $n$, and factorized proposal $r_k(\\cdot\\mid\\mathbf{{s}},\\mathbf{{c}})$, $Z(\\mathbf{{s}}';\\mathbf{{s}})$ is the valid-completion mass of $\\mathbf{{s}}'$ using token probabilities from $\\mathbf{{s}}$ on positions still masked in $\\mathbf{{s}}'$ (so $Z_k(\\mathbf{{s}},\\mathbf{{c}})=Z(\\mathbf{{s}};\\mathbf{{s}})$), and $h_k(\\mathbf{{s}})=\\Pr_\\theta(\\mathbf{{X}}_N\\in\\mathcal{{K}}_{{\\mathbf{{c}}}}\\mid\\mathbf{{X}}_k=\\mathbf{{s}})$.</p>
      {disc_table}

      <div class="formula-note">
        <p class="formula-note-title">{_formula_ref("TWISTER particle importance reweighting", f"{twister_paper}#S4.Thmtheorem2", "Thm. 4.2")}</p>
        <p style="margin-bottom:0">From a fixed start, propose $\\mathbf{{s}}'\\sim M_{{k+1}}(\\cdot\\mid\\mathbf{{s}})$ and multiply each weight by $Z(\\mathbf{{s}}';\\mathbf{{s}}')/Z(\\mathbf{{s}}';\\mathbf{{s}})$ ($1$ on proposed terminal sequences). If proposals cover every valid base trajectory, the normalized weighted path law matches the base law conditioned on final validity; finite particles approximate it.</p>
      </div>

      <div class="guide-related">
        <a href="../code/">Run executable 2D PyTorch baselines in <code>hcml</code> →</a> &nbsp;·&nbsp;
        <a href="../guide/choosing-a-method/">Method selection guide →</a> &nbsp;·&nbsp;
        <a href="../blogs/">Interactive visual blogs →</a>
      </div>
    </section>
  </main>
"""

    extra_head = (
        '\n  <link rel="stylesheet" href="https://cdn.jsdelivr.net/npm/katex@0.16.11/dist/katex.min.css" crossorigin="anonymous">'
    )
    extra_scripts = """<script defer src="https://cdn.jsdelivr.net/npm/katex@0.16.11/dist/katex.min.js" crossorigin="anonymous"></script>
  <script defer src="https://cdn.jsdelivr.net/npm/katex@0.16.11/dist/contrib/auto-render.min.js" crossorigin="anonymous" onload="renderMathInElement(document.querySelector('main.formulas-main'), {delimiters:[{left:'$$',right:'$$',display:true},{left:'$',right:'$',display:false}],throwOnError:false});"></script>"""

    return page_shell(
        title="Formulas",
        description="Core mechanism formulas and geometric comparisons for hard-constrained prediction, optimization backward rules, continuous flows, and discrete decoding.",
        active="formulas",
        depth=1,
        last_updated=last_updated,
        canonical_path="formulas/",
        body=body,
        extra_head=extra_head,
        extra_scripts=extra_scripts,
    )


def _compose_chapter_html(slug: str, data: dict, site_prefix: str) -> str:
    papers = data["papers"]

    if slug == "start-here":
        html_body = render_markdown_doc(ROOT / "docs/start-here.md", "docs/start-here.md", site_prefix)
        fig = _render_figure(
            "evaluation-dimensions",
            "Four core dimensions for reading any hard-constrained machine learning paper.",
            site_prefix,
        )
        return html_body + "\n" + fig

    if slug == "choosing-a-method":
        main_md = render_markdown_doc(
            ROOT / "docs/reader-guide/which-method-family.md",
            "docs/reader-guide/which-method-family.md",
            site_prefix,
            first_heading_override="Choosing a Method",
        )
        regime_links = [
            [("2.2.1", "Explicit Layers"), ("2.2.2", "Equality Completion"), ("2.3", "Constraint Parameterization"), ("3.3.3", "Gen. Parameterization")],
            [("2.2.3", "Optimization Layers"), ("2.4", "Post-Processing"), ("3.3.4.2", "Continuous Correction")],
            [("2.2.2", "Equality Completion"), ("2.3.3", "Global Feasible-Set Maps"), ("3.3.2", "Geometry-Aware Sampling"), ("3.3.4", "Guidance & Correction")],
            [("3.2", "Autoregressive Decoding"), ("3.3.4.3", "Discrete Diffusion Decoding"), ("4.3", "Structured Generation")],
            [("2.1.3", "Verification-Guided"), ("2.1.2", "Lagrangian Training"), ("2.5", "Hybrid Pipelines")],
        ]
        parts = re.split(r"(?=<h2\b)", main_md)
        head = parts[0] + '<h2 id="by-regime">By constraint regime</h2>'
        regimes_out = []
        for idx_r, blk in enumerate(parts[1:]):
            # Demote regime headings to h3 under "By constraint regime"
            blk_h3 = re.sub(r"<h2[^>]*>(.*?)</h2>", r"<h3>\1</h3>", blk, count=1, flags=re.S)
            if idx_r < len(regime_links):
                links = []
                for scode, slabel in regime_links[idx_r]:
                    cnt = _count_papers_for_prefix(papers, scode)
                    links.append(
                        f'<a class="regime-sec-link" href="{site_prefix}papers/?section={esc(scode)}">'
                        f'{esc(scode)} {esc(slabel)} <span class="regime-sec-count">({cnt})</span></a>'
                    )
                blk_h3 += '<div class="regime-sections"><span class="regime-sections-label">Related sections:</span>' + "".join(links) + "</div>"
            regimes_out.append(blk_h3)

        checklist_md = render_markdown_doc(
            ROOT / "docs/evaluation/method-selection-checklist.md",
            "docs/evaluation/method-selection-checklist.md",
            site_prefix,
            demote_headings=1,
            first_heading_id="quick-checklist",
            first_heading_override="Quick checklist",
            allow_lead=False,
        )
        return head + "\n" + "\n".join(regimes_out) + "\n" + checklist_md

    if slug == "reading-a-claim":
        claim_md = render_markdown_doc(
            ROOT / "docs/reader-guide/how-to-read-a-hard-constraint-claim.md",
            "docs/reader-guide/how-to-read-a-hard-constraint-claim.md",
            site_prefix,
            first_heading_override="Reading a Claim",
        )
        # Demote the 5 steps inside the contract to h3 under a single "Five-step contract" h2
        claim_parts = re.split(r"(?=<h2\b)", claim_md)
        claim_head = claim_parts[0] + '<h2 id="claim-contract">Five-step contract</h2>'
        claim_steps = []
        for s_idx, blk in enumerate(claim_parts[1:]):
            blk_h3 = re.sub(r"<h2[^>]*>(.*?)</h2>", r"<h3>\1</h3>", blk, count=1, flags=re.S)
            if s_idx == 0:
                blk_h3 = re.sub(r"<ul>", '<ul class="compact-cols">', blk_h3, count=1)
            claim_steps.append(blk_h3)
        claim_html = claim_head + "\n" + "\n".join(claim_steps)

        guar_md = render_markdown_doc(
            ROOT / "docs/evaluation/guarantee-terminology.md",
            "docs/evaluation/guarantee-terminology.md",
            site_prefix,
            demote_headings=1,
            first_heading_id="guarantee-terminology",
            allow_lead=False,
        )
        guar_html = _render_guarantee_ladder(guar_md)

        rep_md = render_markdown_doc(
            ROOT / "docs/evaluation/reporting-dimensions.md",
            "docs/evaluation/reporting-dimensions.md",
            site_prefix,
            demote_headings=1,
            first_heading_id="reporting-dimensions",
            allow_lead=False,
        )
        rep_html = _render_editorial_subgrid(rep_md, "is-axis") + "\n" + _render_figure(
            "evaluation-dimensions",
            "Four reporting axes separating constraint satisfaction, utility, cost, and scope.",
            site_prefix,
        )

        fail_md = render_markdown_doc(
            ROOT / "docs/reader-guide/common-failure-modes.md",
            "docs/reader-guide/common-failure-modes.md",
            site_prefix,
            demote_headings=1,
            first_heading_id="common-failure-modes",
            allow_lead=False,
        )
        fail_html = _render_editorial_subgrid(fail_md, "is-warn")
        return "\n".join([claim_html, guar_html, rep_html, fail_html])

    if slug == "taxonomy":
        ov_md = render_markdown_doc(
            ROOT / "docs/taxonomy/overview.md",
            "docs/taxonomy/overview.md",
            site_prefix,
            first_heading_override="Taxonomy Notes",
        )
        # Demote "Main branches" inside overview to h3 so top-level h2s match sidebar sub-items cleanly
        ov_md = re.sub(r"<h2[^>]*>(.*?)</h2>", r"<h3>\1</h3>", ov_md)

        con_md = render_markdown_doc(
            ROOT / "docs/taxonomy/constraints.md",
            "docs/taxonomy/constraints.md",
            site_prefix,
            demote_headings=1,
            first_heading_id="constraint-families",
            allow_lead=False,
        )
        con_html = con_md + "\n" + _render_figure(
            "classification-overview",
            "Representative feasible-set geometries: equality manifolds, nonconvex domains, and discrete cube vertices.",
            site_prefix,
        )

        pred_md = render_markdown_doc(
            ROOT / "docs/taxonomy/predictive-models.md",
            "docs/taxonomy/predictive-models.md",
            site_prefix,
            demote_headings=1,
            first_heading_id="predictive-models",
            first_heading_override="Predictive Models",
            allow_lead=False,
        )
        pred_html = (
            pred_md
            + "\n"
            + _render_figure("prediction-map", "Hard-constrained prediction returns one feasible decision inside the admissible region.", site_prefix)
            + "\n"
            + _render_subsection_coverage("2", "papers/?group=prediction", "Section 2 subsections", data, site_prefix, rep_limit=0)
        )

        gen_md = render_markdown_doc(
            ROOT / "docs/taxonomy/generative-models.md",
            "docs/taxonomy/generative-models.md",
            site_prefix,
            demote_headings=1,
            first_heading_id="generative-models",
            first_heading_override="Generative Models",
            allow_lead=False,
        )
        gen_md = re.sub(r"<h3[^>]*>Numbered Sections</h3>.*$", "", gen_md, flags=re.S).strip()
        gen_html = (
            gen_md
            + "\n"
            + _render_figure("generation-law", "Hard-constrained generation produces samples supported strictly within the feasible set.", site_prefix)
            + "\n"
            + _render_subsection_coverage("3", "papers/?group=generation", "Section 3 subsections", data, site_prefix, rep_limit=0)
        )
        return "\n".join([ov_md, con_html, pred_html, gen_html])

    if slug == "applications":
        intro = (
            "<h1>Applications</h1>"
            '<p class="guide-lead">Domain benchmarks share the same underlying constraint mechanisms while emphasizing domain-specific utility, latency, and verification standards.</p>'
            + _render_figure(
                "applications",
                "Five recurring application domains covered in Section 4.",
                site_prefix,
            )
        )
        opt_md = render_markdown_doc(
            ROOT / "docs/applications/optimization.md",
            "docs/applications/optimization.md",
            site_prefix,
            demote_headings=1,
            first_heading_id="optimization",
            first_heading_override="Optimization and Control",
            allow_lead=False,
        )
        opt_html = opt_md + "\n" + _render_subsection_coverage("4.1", "papers/?section=4.1", "Indexed subsections", data, site_prefix, rep_limit=4)

        sci_md = render_markdown_doc(
            ROOT / "docs/applications/science.md",
            "docs/applications/science.md",
            site_prefix,
            demote_headings=1,
            first_heading_id="science",
            first_heading_override="Scientific Computing and Discovery",
            allow_lead=False,
        )
        sci_html = sci_md + "\n" + _render_subsection_coverage("4.2", "papers/?section=4.2", "Indexed subsections", data, site_prefix, rep_limit=4)

        syn_md = render_markdown_doc(
            ROOT / "docs/applications/constrained-synthesis.md",
            "docs/applications/constrained-synthesis.md",
            site_prefix,
            demote_headings=1,
            first_heading_id="constrained-synthesis",
            first_heading_override="Constrained Synthesis",
            allow_lead=False,
        )
        syn_html = syn_md + "\n" + _render_subsection_coverage("4.3", "papers/?section=4.3", "Indexed subsection", data, site_prefix, rep_limit=4)
        return "\n".join([intro, opt_html, sci_html, syn_html])

    return ""


def build_guide_pages(data: dict) -> dict[pathlib.Path, str]:
    pages: dict[pathlib.Path, str] = {}
    last_updated = data["stats"]["last_updated"]
    total_chapters = len(GUIDE_CHAPTERS)

    for idx, ch in enumerate(GUIDE_CHAPTERS):
        slug = ch["slug"]
        title = ch["title"]
        is_index = slug == "start-here"
        depth = 1 if is_index else 2
        prefix = "../" * depth
        canonical = "guide/" if is_index else f"guide/{slug}/"
        out_path = (SITE_DIR / "guide" / "index.html") if is_index else (SITE_DIR / "guide" / slug / "index.html")

        sidebar_parts: list[str] = []
        for c in GUIDE_CHAPTERS:
            c_slug = c["slug"]
            c_href = f"{prefix}guide/" if c_slug == "start-here" else f"{prefix}guide/{c_slug}/"
            is_cur = c_slug == slug
            cur_attr = ' aria-current="page"' if is_cur else ""
            sub_html = ""
            if is_cur and c["subitems"]:
                sub_links = "".join(f'<a href="#{esc(anchor)}">{esc(sub_lbl)}</a>' for sub_lbl, anchor in c["subitems"])
                sub_html = f'<div class="guide-toc-sub">{sub_links}</div>'
            sidebar_parts.append(f'<div class="guide-toc-chapter"><a href="{c_href}"{cur_attr}>{esc(c["title"])}</a>{sub_html}</div>')
        sidebar_html = "".join(sidebar_parts)

        article_html = _compose_chapter_html(slug, data, prefix)

        prev_link = ""
        if idx > 0:
            prev_ch = GUIDE_CHAPTERS[idx - 1]
            phref = f"{prefix}guide/" if prev_ch["slug"] == "start-here" else f"{prefix}guide/{prev_ch['slug']}/"
            prev_link = f'<a href="{phref}">← {esc(prev_ch["title"])}</a>'
        next_link = ""
        if idx + 1 < total_chapters:
            next_ch = GUIDE_CHAPTERS[idx + 1]
            nhref = f"{prefix}guide/" if next_ch["slug"] == "start-here" else f"{prefix}guide/{next_ch['slug']}/"
            next_link = f'<a href="{nhref}">{esc(next_ch["title"])} →</a>'

        src_links = " · ".join(
            f'<a href="{REPO_URL}/blob/main/{esc(s)}" target="_blank" rel="noopener noreferrer">{esc(pathlib.Path(s).name)} ↗</a>'
            for s in ch["sources"]
        )

        body = f"""
  <main class="wrap">
    <div class="guide-layout">
      <details class="guide-toc-mobile">
        <summary>{esc(title)}</summary>
        <div class="guide-toc-list">{sidebar_html}</div>
      </details>
      <nav class="guide-toc" aria-label="Reading guide chapters">
        {sidebar_html}
      </nav>
      <article class="prose">
        {article_html}
        <nav class="guide-pager" aria-label="Chapter navigation">
          <span>{prev_link}</span>
          <span>{next_link}</span>
        </nav>
        <p class="small muted" style="margin-top:16px">Source: {src_links}</p>
      </article>
    </div>
  </main>
"""
        pages[out_path] = page_shell(
            title=f"{title} · Guide",
            description=f"{title} — in-site reading guide for Hard-Constrained Machine Learning.",
            active="guide",
            depth=depth,
            last_updated=last_updated,
            canonical_path=canonical,
            body=body,
        )

    for old_slug, target in GUIDE_REDIRECTS.items():
        pages[SITE_DIR / "guide" / old_slug / "index.html"] = redirect_page(target)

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
        description=f"Searchable bibliography of {s['unique_papers']} hard-constrained machine learning papers with BibTeX export.",
        active="papers",
        depth=1,
        last_updated=last_updated,
        canonical_path="papers/",
        body=body,
        extra_scripts=f'<script src="../assets/papers.js?v={asset_ver(WEB_ASSETS_SRC / "papers.js")}"></script>',
    )


def build_blogs(last_updated: str) -> str:
    body = f"""
  <main class="wrap">
    <section class="page-head">
      <h1>Blogs</h1>
      <p class="small muted" style="margin:0">Interactive visual walkthroughs accompanying the survey · Updated <time datetime="{esc(last_updated)}">{esc(last_updated)}</time></p>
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
            <h3>Hard-Constrained Machine Learning ↗</h3>
            <p>Interactive 2D budget-triangle prediction demo comparing penalties, differentiable layers, feasible coordinates, and post-processing repair, followed by diffusion and flow sampling under constraints.</p>
            <span class="guide-entry-meta">Main visual guide · 15 min · 3 interactive figures →</span>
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
            <h3>Homeomorphism Methods ↗</h3>
            <p>One change of coordinates, three uses: move from a simple ball onto a feasible set via gauge maps for prediction recovery, projection-free optimization, and constrained sampling.</p>
            <span class="guide-entry-meta">Companion post · 10 min · coordinate explorer →</span>
          </div>
        </a>
      </div>
    </section>
  </main>
"""
    return page_shell(
        title="Blogs",
        description="Interactive visual blog posts accompanying the Hard-Constrained Machine Learning Survey.",
        active="blogs",
        depth=1,
        last_updated=last_updated,
        canonical_path="blogs/",
        body=body,
    )


def _render_bench_table(json_path: pathlib.Path, utility_key: str, utility_label: str) -> str:
    if not json_path.exists():
        return '<p class="small muted">Benchmark JSON not yet generated.</p>'
    records = json.loads(json_path.read_text(encoding="utf-8"))
    rows_html = []
    for r in records:
        spec = r["spec"]
        util = r["utility_metrics"].get(utility_key, 0.0)
        ms_1k = r["infer_ms_per_sample"] * 1000.0
        rows_html.append(
            "<tr>"
            f"<td>{esc(r['method'])}</td>"
            f"<td><code>{esc(spec['guarantee_basis'])}</code></td>"
            f"<td>{r['feasible_rate'] * 100:.1f}%</td>"
            f"<td><code>{r['max_violation']:.2e}</code></td>"
            f"<td>{util:.4f}</td>"
            f"<td>{ms_1k:.2f}</td>"
            "</tr>"
        )
    return (
        '<div class="table-wrap"><table>'
        f"<thead><tr><th>Method</th><th>Guarantee basis</th><th>Feasible @ 1e-6</th><th>Max viol.</th><th>{esc(utility_label)}</th><th>Infer (ms/1k)</th></tr></thead>"
        f"<tbody>{''.join(rows_html)}</tbody>"
        "</table></div>"
    )


def build_code(data: dict) -> str:
    last_updated = data["stats"]["last_updated"]
    gc = data["stats"]["group_counts"]
    pred_table = _render_bench_table(ROOT / "code" / "results" / "prediction_2d.json", "mse", "Test MSE ↓")
    gen_table = _render_bench_table(ROOT / "code" / "results" / "generation_2d.json", "sliced_w2", "Sliced W2 ↓")

    body = f"""
  <main class="wrap">
    <section class="page-head">
      <h1>Minimal Implementations (<code>hcml</code>)</h1>
      <p class="small muted" style="margin:0">Pure-PyTorch primitives, contract tests, and 2D reference benchmarks · Updated <time datetime="{esc(last_updated)}">{esc(last_updated)}</time></p>
    </section>

    <section class="section">
      <div class="prose" style="max-width:86ch">
        <p class="guide-lead"><code>hcml</code> provides concise, pure-PyTorch reference implementations organized as an installable package under <a href="{REPO_URL}/tree/main/code" target="_blank" rel="noopener noreferrer"><code>code/</code> ↗</a>. Constraint geometry, stateless functional math, enforcement modules, and 4-axis evaluation are decoupled so individual mechanisms can be reused directly or copied into external projects.</p>

        <h2>Quickstart</h2>
        <pre><code>git clone {REPO_URL}.git
cd Hard-Constrained-ML-Survey/code
pip install -e ".[dev]"
pytest</code></pre>

        <h2>Benchmark 1: 2D Clipped Disk Prediction</h2>
        <p>Matches Figure 1 (<code>||y||₂ ≤ 1</code> and <code>nᵀy ≤ 0.55</code>). All methods share the same 4→64→64→2 MLP backbone, training budget, and seed (<code>bench_prediction_2d.py</code>).</p>
        <figure style="margin:18px 0 22px">
          <div class="fig-canvas"><img src="../assets/benchmarks/prediction_2d_comparison.png?v={asset_ver(ROOT / 'code' / 'results' / 'prediction_2d_comparison.png')}" alt="2D Clipped Disk prediction comparison across nine hard-constrained ML methods."></div>
          <figcaption><strong>Visual comparison (Prediction, 9 methods).</strong> Mineral green points satisfy the constraint within <code>1e-6</code>; terracotta crosses violate either the disk or halfspace bound. Reproduced in <a href="{REPO_URL}/blob/main/code/notebooks/hcml_2d_visual_comparison.ipynb" target="_blank" rel="noopener noreferrer">hcml_2d_visual_comparison.ipynb ↗</a>.</figcaption>
        </figure>
        {pred_table}

        <h2>Benchmark 2: 2D Annulus Ring Generation</h2>
        <p>Matches Figure 2 (nonconvex ring <code>1 ≤ ||x||₂ ≤ 2</code> with a bimodal curved target). All methods share the same 2→64→64→2 Flow Matching velocity backbone and 35 Euler steps (<code>bench_generation_2d.py</code>).</p>
        <figure style="margin:18px 0 22px">
          <div class="fig-canvas"><img src="../assets/benchmarks/generation_2d_comparison.png?v={asset_ver(ROOT / 'code' / 'results' / 'generation_2d_comparison.png')}" alt="2D Annulus Ring generation comparison across eight constrained Flow Matching methods."></div>
          <figcaption><strong>Visual comparison (Generation, 8 methods).</strong> Empirical methods and derivative-free SMC search trade off feasibility against distribution fidelity; Reflected, Polar Parameterization, Projected, and Hybrid flows preserve 100% feasibility.</figcaption>
        </figure>
        {gen_table}

        <h2>Package Architecture &amp; Contract Tests</h2>
        <ul>
          <li><code>hcml.constraints</code> — batch-first <code>ConstraintSet</code> sets (<code>Box</code>, <code>Ball</code>, <code>Simplex</code>, <code>Halfspace</code>, <code>AffineEquality</code>, <code>BudgetSimplex</code>, <code>ClippedDisk</code>, <code>Annulus</code>) with optional oracle protocols (<code>project</code>, <code>reflect</code>, <code>boundary_distance</code>).</li>
          <li><code>hcml.functional</code> — stateless single-file PyTorch operators (projection, Dykstra, NaN-safe radial gauge maps, linear equality completion).</li>
          <li><code>hcml.prediction</code> &amp; <code>hcml.generation</code> — thin <code>nn.Module</code> / sampler wrappers carrying explicit <code>GuaranteeSpec</code> and <code>backward_mode</code> declarations.</li>
          <li><code>tests/</code> — 34 <code>pytest</code> contract checks covering out-of-distribution feasibility, finite gradients at boundary and origin points, unrolled repair, SMC search, and non-backpropagating post-hoc repair.</li>
        </ul>

        <div class="guide-related">
          <a href="../formulas/">Core mechanism formulas →</a> &nbsp;·&nbsp;
          <a href="{REPO_URL}/blob/main/code/notebooks/hcml_2d_visual_comparison.ipynb" target="_blank" rel="noopener noreferrer">Open visual comparison notebook ↗</a> &nbsp;·&nbsp;
          <a href="{REPO_URL}/tree/main/code" target="_blank" rel="noopener noreferrer">Browse <code>code/</code> on GitHub ↗</a> &nbsp;·&nbsp;
          <a href="../papers/?group=prediction">Prediction papers ({gc.get('prediction', 0)}) →</a> &nbsp;·&nbsp;
          <a href="../papers/?group=generation">Generation papers ({gc.get('generation', 0)}) →</a>
        </div>
      </div>
    </section>
  </main>
"""
    return page_shell(
        title="Code",
        description="hcml: minimal pure-PyTorch primitives, contract tests, and 2D reference benchmarks for hard-constrained machine learning.",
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

    bench_src = ROOT / "code" / "results"
    bench_dst = ASSETS_DST / "benchmarks"
    if bench_src.exists():
        bench_dst.mkdir(parents=True, exist_ok=True)
        for png in bench_src.glob("*.png"):
            shutil.copy2(png, bench_dst / png.name)

    pages: dict[pathlib.Path, str] = {
        SITE_DIR / "index.html": build_home(data),
        SITE_DIR / "formulas" / "index.html": build_formulas(data),
        SITE_DIR / "papers" / "index.html": build_papers(data),
        SITE_DIR / "blogs" / "index.html": build_blogs(last_updated),
        SITE_DIR / "code" / "index.html": build_code(data),
        SITE_DIR / "blog" / "index.html": redirect_page("../blogs/"),
        SITE_DIR / "demos" / "index.html": redirect_page("../blogs/"),
        SITE_DIR / "taxonomy" / "index.html": redirect_page("../guide/taxonomy/"),
        SITE_DIR / "implementations" / "index.html": redirect_page("../code/"),
    }
    pages.update(build_guide_pages(data))

    for path, content in pages.items():
        path.parent.mkdir(parents=True, exist_ok=True)
        path.write_text(content, encoding="utf-8")

    (SITE_DIR / ".nojekyll").write_text("", encoding="utf-8")
    print(f"Built {len(pages)} monograph portal pages ({len(GUIDE_CHAPTERS)} guide chapters, updated {last_updated}).")


if __name__ == "__main__":
    main()
