#!/usr/bin/env python3
"""Build the Academic Monograph / Living Survey Portal under site/ from single-source data and docs/."""

from __future__ import annotations

import ast
import base64
import hashlib
import html
import json
import math
import pathlib
import re
import shutil
import zlib
from collections import Counter, defaultdict
from dataclasses import dataclass
from urllib.parse import urlencode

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

FRAMEWORK_TITLE = "3. Problem Setting and Comparison Framework"
FRAMEWORK_LINKS = (
    ("3.1 Prediction, Generation, and Feasibility", "guide/#prediction-generation-and-feasibility"),
    ("3.2 Constraint Settings", "guide/taxonomy/#constraint-families"),
    ("3.3 Evaluation Dimensions and Feasibility Claims", "guide/reading-a-claim/#reporting-dimensions"),
)

GUIDE_CHAPTERS = [
    {
        "slug": "start-here",
        "title": "Start Here",
        "sources": ["docs/start-here.md"],
        "subitems": [
            ("Prediction and generation", "prediction-generation-and-feasibility"),
            ("Claim types", "the-first-distinction"),
            ("Four questions", "the-four-questions-to-ask"),
            ("Why mechanism matters", "why-mechanism-matters"),
        ],
    },
    {
        "slug": "taxonomy",
        "title": "Survey Map",
        "sources": [
            "docs/taxonomy/overview.md",
            "docs/taxonomy/constraints.md",
            "docs/taxonomy/predictive-models.md",
            "docs/taxonomy/generative-models.md",
        ],
        "subitems": [
            ("3. Comparison Framework", "comparison-framework"),
            ("3.2 Constraint Settings", "constraint-families"),
            ("4. Hard-Constrained Prediction", "predictive-models"),
            ("5. Hard-Constrained Generation", "generative-models"),
        ],
    },
    {
        "slug": "applications",
        "title": "Applications and Evaluation",
        "sources": [
            "docs/applications/optimization.md",
            "docs/applications/science.md",
            "docs/applications/constrained-synthesis.md",
        ],
        "subitems": [
            ("Optimization", "optimization"),
            ("Science", "science"),
            ("Evaluating generated content", "constrained-synthesis"),
            ("Cross-domain evaluation", "cross-domain-evaluation"),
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


def reader_styles(prefix: str) -> str:
    version = asset_ver(WEB_ASSETS_SRC / "reader.css")
    return f'\n  <link rel="stylesheet" href="{prefix}assets/reader.css?v={version}">'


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
    page_title = title if active == "home" else f"{title} — Hard-Constrained Machine Learning"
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
  <title>{esc(page_title)}</title>
  <meta name="description" content="{esc(description)}">
  <link rel="canonical" href="{SITE_URL}{canonical_path}">
  <meta property="og:type" content="website">
  <meta property="og:title" content="{esc(page_title)}">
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
      <span><a href="{REPO_URL}" target="_blank" rel="noopener noreferrer">GitHub</a> · <a href="{prefix}formulas/">Formulas</a> · <a href="{prefix}blogs/">Blogs</a> · <a href="{REPO_URL}/issues" target="_blank" rel="noopener noreferrer">Report a missing paper</a></span>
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
        # Legacy GitHub anchors are separate from the Guide's stable heading IDs.
        if re.fullmatch(r'<a name="[\w-]+"></a>', stripped):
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


def section_heading_parts(name: str) -> tuple[str, str]:
    match = re.fullmatch(r"(\d+(?:\.\d+)*)\.?\s+(.+)", name)
    return (match[1], match[2]) if match else ("", name)


def toc_entry(name: str, href: str, count: int | None = None) -> str:
    number, label = section_heading_parts(name)
    code = f'<span class="toc-code">{esc(number)}</span>' if number else ""
    tally = f'<span class="toc-count">{count}</span>' if count is not None else ""
    return (
        f'<a class="toc-entry" href="{esc(href)}">'
        f'{code}<span class="toc-title">{esc(label)}</span>{tally}</a>'
    )


def paper_section_href(node: dict) -> str:
    return "papers/?" + urlencode({"group": node["group_slug"], "section": node["public_id"]})


def render_toc_tree(nodes: list[dict], sec_counts: dict[str, int], site_prefix: str = "") -> str:
    items: list[str] = []
    for node in nodes:
        name = node["name"]
        children = node.get("children", [])
        count = sec_counts.get(name, 0) if node.get("leaf") else None
        link = toc_entry(name, site_prefix + paper_section_href(node), count)
        branch = render_toc_tree(children, sec_counts, site_prefix) if children else ""
        cls = ' class="toc-branch"' if children else ""
        items.append(f'<li{cls}>{link}{branch}</li>')
    return '<ul class="toc-tree" role="list">' + "\n".join(items) + "</ul>"


def render_year_chart(papers: list[dict]) -> str:
    """Count the same unique papers as the group and year filters in the index."""
    annual = defaultdict(Counter)
    outside = 0
    for paper in papers:
        counts = annual[paper["year"]]
        counts["total"] += 1
        counts.update(paper["groups"])
        if not {"prediction", "generation"}.intersection(paper["groups"]):
            outside += 1

    peak = max(max(row["prediction"], row["generation"]) for row in annual.values())
    tick = 5 * max(1, math.ceil(peak / 20))  # Four equal intervals on a shared scale.
    ticks = "".join(f"<span>{i * tick}</span>" for i in range(4, -1, -1))

    def bar(year: int, group: str, count: int) -> str:
        share = count / (4 * tick)
        attrs = f'class="year-bar {group}" style="--share:{share:.5f}"'
        if not count:
            return f'<span {attrs}>0</span>'
        query = urlencode({"group": group, "year": year})
        label = f'{year}: {count} {group} {"paper" if count == 1 else "papers"}'
        return f'<a {attrs} href="papers/?{esc(query)}" aria-label="{label}">{count}</a>'

    columns = []
    for year, counts in sorted(annual.items()):
        total = counts["total"]
        columns.append(
            '<div class="year-col">'
            f'{bar(year, "prediction", counts["prediction"])}'
            f'{bar(year, "generation", counts["generation"])}'
            f'<a class="year-total" href="papers/?year={year}" aria-label="{year}: all {total} papers">'
            f'<span>{year}</span><strong>{total}</strong></a></div>'
        )

    return f"""
      <figure class="year-trend" aria-labelledby="year-heading">
        <h3 id="year-heading">Indexed papers by year</h3>
        <div class="year-labels" aria-hidden="true">
          <span>Year</span><span class="prediction">Prediction</span><span class="generation">Generation</span><span>Total</span>
        </div>
        <div class="year-plot">
          <div class="year-axis" aria-hidden="true">{ticks}</div>
          {"".join(columns)}
        </div>
        <figcaption>
          The index focuses on methods and omits many applied studies, especially in prediction;
          totals include {outside} additional survey and application papers.
        </figcaption>
      </figure>"""


def citation_meta(data: dict) -> str:
    meta = data["meta"]
    paper = meta["preprint"]
    authors = meta["authors"]
    year = paper["publication_year"]
    pdf = paper["pdf_url"]
    # Keep this page at the site root so the stable PDF is under its URL directory.
    tags = [
        ("citation_title", paper["title"]),
        *(("citation_author", author) for author in authors),
        ("citation_publication_date", year),
        ("citation_pdf_url", SITE_URL + pdf),
    ]
    return "".join(f'\n  <meta name="{name}" content="{esc(value)}">' for name, value in tags)


def overview_frames() -> str:
    """Extract every eighth reflected particle, keeping its identity across steps."""
    source = WEB_ASSETS_SRC / "benchmark-frames.json"
    run = json.loads(source.read_text(encoding="utf-8"))["annulus"]["runs"]["reflected"]
    count = len(run["endpoint"])
    steps = len(run["n"])
    data = zlib.decompress(base64.b64decode(run["xy"]))
    if count != 800 or run["n"] != [count] * 36 or len(data) != steps * count * 2:
        raise ValueError("Unexpected reflected-flow benchmark frames")
    # Same delta coding and coordinate scale as benchmark-animations.js.
    indices = range(0, count, 8)
    coords = [0] * (count * 2)
    frames = []
    for step in range(steps - 1):
        offset = step * count * 2
        for j in range(count * 2):
            coords[j] = (coords[j] + data[offset + j]) % 256
        frames.append([
            [round(coords[2 * i + a] * 7.6 / 255 - 3.8, 4) for a in (0, 1)]
            for i in indices
        ])
    frames.append([run["endpoint"][i] for i in indices])
    target = ASSETS_DST / "overview-flow.json"
    target.write_text(json.dumps(frames, separators=(",", ":")), encoding="utf-8")
    return asset_ver(target)


def build_home(data: dict) -> str:
    s = data["stats"]
    meta = data.get("meta", {})
    pre = meta.get("preprint", {})
    gc = s["group_counts"]
    sc = s["section_counts"]
    last_updated = s["last_updated"]

    groups = {g["slug"]: g for g in data["taxonomy"]}

    def contents_group(slug: str) -> str:
        group = groups[slug]
        tree = render_toc_tree(group["sections"], sc)
        return (
            f'<div class="toc-part" id="contents-{slug}"><div class="toc-part-head">'
            f'<a href="papers/?group={slug}">{esc(group["title"])}</a>'
            f'<span class="toc-part-total">{gc[slug]} papers</span></div>{tree}</div>'
        )

    preprint_url = (pre.get("pdf_url") or pre.get("url") or "").strip()
    preprint_status = pre.get("status", "Survey preprint available soon")
    if preprint_url:
        preprint_byline = f'<a class="nowrap" href="{esc(preprint_url)}" target="_blank" rel="noopener noreferrer">{esc(preprint_status)} ↗</a>'
    else:
        preprint_byline = esc(preprint_status)

    paper_bib = (pre.get("paper_bibtex") or "").strip()
    if paper_bib:
        cite_lead = "If you use this survey or literature index, please cite:"
        bibtex = paper_bib
    else:
        cite_lead = f"The citation for {pre['title']} will be added when the preprint is available. To reference this companion index:"
        bibtex = meta.get("repo_bibtex", "").strip()

    title, sep, subtitle = pre["title"].partition(": ")
    heading = esc(title)
    if sep:
        heading += f': <span class="frontispiece-sub">{esc(subtitle)}</span>'
    body = f"""
  <main class="wrap">
    <section class="frontispiece">
      <div class="frontispiece-text">
        <h1>{heading}</h1>
        <p class="byline">
          <span class="byline-row"><strong>{esc(" and ".join(meta["authors"]))}</strong> · {esc(pre["publication_year"])}</span>
          <span class="byline-row paper-stats">{s['unique_papers']} curated papers ({s['min_year']}–{s['max_year']}) <span class="nowrap">Updated <time datetime="{esc(last_updated)}">{esc(last_updated)}</time></span></span>
        </p>
        <div class="front-links">
          {preprint_byline}
          <a href="#citation">Citation</a>
        </div>
      </div>

      <section class="frontispiece-abstract" aria-labelledby="abstract-heading">
        <h2 id="abstract-heading">Abstract</h2>
        <p class="abstract" id="abstract">{esc(pre["abstract"])}</p>
      </section>

    </section>

    <section class="section overview-pair" aria-label="Prediction and generation">
      <div class="figure-pair">
        <figure>
          <div class="fig-canvas">
            <picture>
              <source media="(max-width: 560px)" srcset="assets/figures/prediction-map-mobile.svg?v={asset_ver(FIGURES_SRC / 'prediction-map-mobile.svg')}">
              <img src="assets/figures/prediction-map.svg?v={asset_ver(FIGURES_SRC / 'prediction-map.svg')}" alt="Feasible region and final decision for hard-constrained prediction.">
            </picture>
          </div>
          <figcaption>
            <strong>Hard-Constrained Prediction.</strong> Projection moves one infeasible prediction to the nearest feasible decision.
            <a href="papers/?group=prediction">View {gc.get('prediction', 0)} papers →</a>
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
            <strong>Hard-Constrained Generation.</strong> Reflected flow starts uniformly in the ring and keeps each sampled state inside it.
            <a href="papers/?group=generation">View {gc.get('generation', 0)} papers →</a>
          </figcaption>
        </figure>
      </div>
    </section>

    <section class="section" id="contents">
      <div class="section-header">
        <h2>Survey Contents</h2>
        <a class="small" href="guide/taxonomy/">Survey map →</a>
      </div>

      <div class="toc-part toc-framework">
        <div class="toc-part-head"><a href="guide/taxonomy/#comparison-framework">{FRAMEWORK_TITLE}</a></div>
        <nav aria-label="Comparison framework">
          {"".join(toc_entry(label, link) for label, link in FRAMEWORK_LINKS)}
        </nav>
      </div>

      <div class="toc-columns">
        {"".join(contents_group(slug) for slug in ("prediction", "generation"))}
      </div>

      <div class="toc-secondary" id="contents-applications">
        <a href="guide/applications/">{esc(groups["applications"]["title"])} <span aria-hidden="true">→</span></a>
      </div>

      {render_year_chart(data["papers"])}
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
            <span class="guide-entry-meta">Guarantees &amp; evaluation dimensions →</span>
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
            <h3>Survey Map</h3>
            <p>Comparison framework, prediction and generation methods, and applications.</p>
            <span class="guide-entry-meta">Preprint sections &amp; paper lists →</span>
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
    script = f"""<script src="assets/overview-pair.js?v={asset_ver(WEB_ASSETS_SRC / 'overview-pair.js')}"
      data-frames="assets/overview-flow.json?v={overview_frames()}"></script>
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
        title=pre["title"],
        description=f"Living survey companion for hard-constrained machine learning: contents, reading guide, and {s['unique_papers']}-paper bibliography.",
        active="home",
        extra_head=citation_meta(data),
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
    toc_html = render_toc_tree(nodes, sec_counts, site_prefix) if nodes else ""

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
        f'<a class="small" href="{site_prefix}{esc(filter_href)}">View all {total} papers →</a>'
        '</div>'
        f'{toc_html}'
        f'{rep_block}'
        '</div>'
    )


def _render_guarantee_rows(section_html: str) -> str:
    row_matches = re.findall(r"<tr><td>(.*?)</td><td>(.*?)</td></tr>", section_html, flags=re.S)
    if not row_matches:
        return section_html
    # These forms of evidence apply to different objects, not a single strength scale.
    rows = "".join(
        f'<div class="guarantee-row" role="listitem"><div class="guarantee-name">{name}</div>'
        f'<div class="guarantee-desc">{description}</div></div>'
        for name, description in row_matches
    )
    html = f'<div class="guarantee-ladder" role="list" aria-label="Evidence for feasibility">{rows}</div>'
    return re.sub(r'<div class="table-wrap">.*?</div>', lambda _: html, section_html, count=1, flags=re.S)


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


def _section_index(data: dict) -> dict[str, dict]:
    index = {}
    nodes = [node for group in data["taxonomy"] for node in group["sections"]]
    while nodes:
        node = nodes.pop()
        index[node["code"]] = node
        nodes.extend(node.get("children", []))
    return index


def _section_number(code: str, section_index: dict[str, dict]) -> str:
    number, _ = section_heading_parts(section_index[code]["name"])
    if not number:
        # Unnumbered paragraphs share the parent section's printed number.
        number, _ = section_heading_parts(section_index[code.rsplit(".", 1)[0]]["name"])
    return number


def _sec_tag(code: str, site_prefix: str, section_index: dict[str, dict]) -> str:
    node = section_index[code]
    number = _section_number(code, section_index)
    return f'<a class="f-sec" href="{site_prefix}{esc(paper_section_href(node))}" title="{esc(node["name"])}">§{esc(number)}</a>'


def _formula_ref(name: str, url: str, locator: str = "") -> str:
    detail = f' <span class="f-ref-locator">({esc(locator)})</span>' if locator else ""
    return f'<a class="f-ref" href="{esc(url)}">{esc(name)}{detail}</a>'


def _functional_code_link(module: str, name: str) -> str:
    path = f"code/src/hcml/functional/{module}.py"
    tree = ast.parse((ROOT / path).read_text(encoding="utf-8"))
    for node in tree.body:
        if isinstance(node, ast.FunctionDef) and node.name == name:
            return f"{REPO_URL}/blob/main/{path}#L{node.lineno}"
    raise ValueError(f"Missing formula reference: {name} in {path}")


def _escape_inline_math(fragment: str) -> str:
    # Escape TeX text without altering intentional HTML such as links and line breaks.
    return re.sub(r"\$[^$]+\$", lambda match: html.escape(match[0], quote=False), fragment)


@dataclass(frozen=True)
class Formula:
    slug: str
    name: str
    section: str
    equation: str
    guarantee: str
    conditions: str
    source: str
    code: str = ""

    @property
    def anchor(self) -> str:
        return f"formula-{self.slug}"


FormulaGroup = tuple[str, str, str, list[Formula]]


@dataclass(frozen=True)
class FormulaComparison:
    slug: str
    label: str
    title: str
    page: int
    setup: str
    equation: str
    columns: tuple[str, ...]  # Headers after the method name
    rows: tuple[tuple[str, ...], ...]  # Formula slug, short name, one cell per header


# The comparison view puts a shared calculation above the terms that vary.
# Each row links back to a full Formula, which owns the sources and conditions.
COMPARISONS = (
    ("compare-prediction", "Prediction", "A", (
        FormulaComparison(
            "hardnet", "HardNet", "HardNet · From affine correction to screened nonlinear steps", 75,
            r"The residual $\mathbf r_j$ is the difference between the current measurements and their clipped values. "
            r"The update uses the rows in $S_j$ of both the residual and the measurement Jacobian $J_j$.",
            r"$\boldsymbol\Delta_j\in\arg\min_{\boldsymbol\Delta}\ \|(\mathbf r_j+J_j\boldsymbol\Delta)_{S_j}\|_2^2"
            r"+\delta\|\boldsymbol\Delta\|_2^2$"
            r" $\mathbf s_{j+1}=\mathbf s_j+\boldsymbol\Delta_j$",
            ("Jacobian, damping and rows", "How the correction changes"),
            (
                ("hardnet-aff", "HardNet-Aff", r"$J_j=A,\quad\delta=0$<br>All rows",
                 r"When $A$ has full row rank, the minimum-norm step reaches the clipped values in one solve."),
                ("hardnet-plus-plus", "HardNet++", r"$J_j=D\mathbf g(\mathbf s_j),\quad\delta>0$<br>All rows",
                 r"Relinearize at each step and damp the update. Even a satisfied row contributes $(\nabla g_i^\top\boldsymbol\Delta)^2$ to the cost."),
                ("screened-hardnet-plus-plus", "Screened HardNet++",
                 r"$J_j=D\mathbf g(\mathbf s_j),\quad\delta>0$<br>"
                 r"$S_j=S_{\rm always}\cup\{i\in I:m_{ij}\le\tau\}$",
                 r"Keep equalities and unscreened rows. Drop a row in $I$ from both $J_j$ and $\mathbf r_j$ if its minimum scaled slack $m_{ij}$ across the batch exceeds $\tau$."),
            ),
        ),
        FormulaComparison(
            "caffnet", "CAffNet", "CAffNet · Reducing the candidate set", 74,
            r"Let $d=\min(m,n)$ for $m$ inequalities in $n$ variables. Both layers keep a feasible input $\mathbf u$. "
            r"Otherwise they build candidates from row subsets $S$ of $A\mathbf y\le\mathbf b$ with a shared learned vector $\mathbf w$. "
            r"They test all $m$ inequalities and choose the feasible candidate minimizing $\|\mathbf v_S-\mathbf u\|_p$.",
            r"$\mathbf v_S=\mathbf u+A_S^\dagger(\mathbf b_S-A_S\mathbf u)+(I-A_S^\dagger A_S)\mathbf w$",
            ("Subsets tested", "Which sizes contribute?"),
            (
                ("caffnet", "CAffNet", r"$\displaystyle\sum_{k=1}^{d}\binom{m}{k}$",
                 r"Use every size from $1$ to $d$. With six inequalities in three variables, this gives 41 subsets."),
                ("caffnet-lite", "CAffNet-Lite", r"$\displaystyle\sum_{k\in\{1,d\}}\binom{m}{k}$",
                 r"Keep only sizes $1$ and $d$. Skipping the 15 pairs leaves 26 subsets in the same example."),
            ),
        ),
        FormulaComparison(
            "skm", "SKM layers", "SKM layers · Row sampling and block correction", 77,
            r"Use coordinates $\mathbf w$ that preserve equalities. For a row with normal $\mathbf a_i$, the signed residual is "
            r"$r_i=\mathbf a_i^\top\mathbf w-b_i$. <span class='method-name'>T-SKM-Net</span> and <span class='method-name'>AT-SKM-Net</span> draw $\beta$ rows differently but apply the same single-row update to the most violated row in the sample $S$.",
            r"$i^\star\in\arg\max_{i\in S}[r_i]_+$"
            r" $\Delta\mathbf w=-\eta\,\dfrac{[r_{i^\star}]_+}{\|\mathbf a_{i^\star}\|_2^2}\mathbf a_{i^\star}$",
            ("Constraint selection", "Correction"),
            (
                ("t-skm-net", "T-SKM-Net", r"Draw all $\beta$ rows uniformly.",
                 r"At $\eta=1$ the step projects onto the selected halfspace."),
                ("at-skm-net", "AT-SKM-Net",
                 r"$p_i\propto\sigma(z_i)$<br>Draw $\lfloor\rho\beta\rfloor$ rows using activity logits $z_i$. Fill the remaining slots uniformly without replacement.",
                 r"Activity scores change which rows compete. The step size still depends on the measured violation."),
                ("convex-skm-net", "Convex-SKM-Net",
                 r"$B=\operatorname{Top}_k\!\left(\dfrac{[r_i]_+}{\|\mathbf a_i\|_2}\right)$<br>"
                 r"Rank supporting halfspaces of convex constraints by distance.",
                 r"$\Delta\mathbf w=-U_B^\top\boldsymbol\lambda^J$<br>"
                 r"Approximate the joint projection with $J$ dual steps using the normalized rows $U_B$ and their signed residuals."),
            ),
        ),
        FormulaComparison(
            "loop-lc", "LOOP-LC", "LOOP-LC · Scaling a coordinate or clipping a step", 75,
            r"Start at an interior point $\mathbf p$ and write $\mathbf u=t\mathbf d$ with $t\ge0$ and unit direction $\mathbf d$. "
            r"If the polyhedral boundary lies a finite distance $R$ along this ray, the gauge is $\gamma(\mathbf u)=t/R$.",
            r"$\mathbf z_L=\mathbf p+r\mathbf d$",
            ("Returned radius", "What the model predicts"),
            (
                ("loop-lc-gauge-map", "LOOP-LC", r"$r=R\|\mathbf u\|_\infty$",
                 r"A coordinate in the unit box specifies a fraction of the finite distance to the boundary."),
                ("generalized-gauge-clamp", "LOOP-LC 2.0", r"$r=\min\{t,R\}$",
                 r'As in <a href="#formula-rayen">RAYEN</a>, clip only displacements that cross the boundary. On an unbounded ray every proposed step passes through unchanged.'),
            ),
        ),
        FormulaComparison(
            "bisection", "Bisection paths", "Bisection · Where does the search take place?", 79,
            r"Start with $(\ell,r)=(0,1)$ on a path from a feasible anchor to the infeasible prediction $\widehat{\mathbf y}$. "
            r"Test the midpoint in the original feasible set. Keep it as the lower endpoint if feasible and the upper endpoint otherwise.",
            r"$a=(\ell+r)/2,\qquad \mathbf y=\boldsymbol\gamma(\ell_J)$ after $J$ steps",
            ("Path in output space", "Effect"),
            (
                ("bisection-projection", "Bisection Projection", r"$\boldsymbol\gamma(a)=\mathbf p+a(\widehat{\mathbf y}-\mathbf p)$",
                 r"Move on the line segment from the interior point $\mathbf p$ to the prediction."),
                ("homeomorphic-projection", "Homeomorphic Projection",
                 r"$\boldsymbol\gamma(a)=\Phi_{\mathbf x}\big(a\Phi_{\mathbf x}^{-1}(\widehat{\mathbf y})\big)$",
                 r"Move along a straight line in learned coordinates. Its image can curve in output space, starting at $\Phi_{\mathbf x}(\mathbf0)$."),
            ),
        ),
    )),
    ("compare-continuous", "Continuous samples", "B", (
        FormulaComparison(
            "velocity", "Affine constraints", "Affine constraints · Project the state or the velocity?", 83,
            r"Suppose $\mathbf x_k$ satisfies the fixed equalities $A\mathbf x=\mathbf b_{\mathbf c}$. "
            r"Projecting the Euler proposal onto this affine set gives the same next state as removing the normal part of the proposed velocity.",
            r"$\Pi_{\mathcal K_{\mathbf c}}(\mathbf x_k+\Delta t_k\widetilde{\mathbf v}_k)"
            r"=\mathbf x_k+\Delta t_k(I-A^\dagger A)\widetilde{\mathbf v}_k$",
            ("Quantity updated", "Effect"),
            (
                ("state-projection", "State projection", r"$\mathbf x_{k+1}=\Pi_{\mathcal K_{\mathbf c}}(\widetilde{\mathbf x}_{k+1})$",
                 "Take the full Euler step first. Euclidean projection removes the resulting error in the equalities."),
                ("affine-velocity-projection", "PerFlow", r"$\mathbf v_k=(I-A^\dagger A)\widetilde{\mathbf v}_k$",
                 r"Project the velocity before stepping. Since $A\mathbf v_k=\mathbf0$, the equalities hold throughout the step."),
                ("masked-observation-velocity", "Fixed observations", r"$\mathbf v_k=(\mathbf1-\mathbf m)\odot\widetilde{\mathbf v}_k$",
                 r"When $A$ selects individual coordinates, the binary mask $\mathbf m$ simply freezes the observed entries."),
            ),
        ),
        FormulaComparison(
            "ray-steps", "Ray steps", "Ray steps · How far can the sampler move?", 86,
            r'From a feasible point $\mathbf x_k$, choose a unit direction $\mathbf d_k$. In a polytope, the boundary distance $R_k$ '
            r'can scale or limit a step, as in the two <a href="#compare-loop-lc">LOOP-LC variants</a>. A binary oracle requires a search along the segment.',
            r"$\mathbf x_{k+1}=\mathbf x_k+s_k\mathbf d_k$",
            ("Step length", "How the step is chosen"),
            (
                ("polyflow", "PolyFlow", r"$s_k=\alpha_k R_k,\quad 0\le\alpha_k\le1$",
                 r"The model predicts a fraction of the available distance in its chosen direction."),
                ("actsafeguard-step", "ActSafeGuard", r"$s_k=\min\{L_k,R_k\}$",
                 r"Clip the proposed length $L_k$ only when the step crosses the boundary."),
                ("binary-oracle-ray-step", "Binary oracle",
                 r"$s_k=\begin{cases}L_k&\text{all checks pass}\\\ell_J&\text{otherwise}\end{cases}$",
                 r"Scan up to $L_k$. At the first detected crossing, bisect the bracket $J$ times. Its feasible end $\ell_J$ gives the checked step length."),
            ),
        ),
        FormulaComparison(
            "balance", "Flow balance", "Flow balance · Preserving sampled leaks", 84,
            r"Given sampled pipe flows $\mathbf w$ and leaks $\boldsymbol\ell$, construct flows $\mathbf f$ and leaks $\boldsymbol\ell'$ that balance the network. "
            r"Let $C=[A\ B]$ with $A$ of full row rank.",
            r"$\mathbf r=A\mathbf w+B\boldsymbol\ell,\qquad A\mathbf f+B\boldsymbol\ell'=\mathbf0$",
            ("Output construction", "Effect on leaks"),
            (
                ("joint-balance-projection", "Joint projection",
                 r"$\dbinom{\mathbf f}{\boldsymbol\ell'}=\dbinom{\mathbf w}{\boldsymbol\ell}-C^\dagger\mathbf r$",
                 r"Flows and leaks share the correction. For independent standard Gaussian inputs this can reduce the variance of the leaks."),
                ("deconflow", "DeConFlow",
                 r"$\mathbf f=(I-A^\dagger A)\mathbf w-A^\dagger B\boldsymbol\ell$<br>$\boldsymbol\ell'=\boldsymbol\ell$",
                 r"The first term redistributes flow without changing the balance. The second supplies exactly the sampled leaks."),
            ),
        ),
        FormulaComparison(
            "endpoint", "Endpoint correction", "Endpoint correction · Updating the sampling step", 85,
            r"Both samplers estimate a clean endpoint $\widehat{\mathbf x}$ from the proposal $\widetilde{\mathbf x}_{k+1}$ and find a feasible endpoint $\mathbf y^\star$. "
            r"At intermediate steps they scale the correction by $\alpha$, the coefficient of the clean sample at $t_{k+1}$, and add it to the proposal. "
            r"The last step returns $\mathbf y^\star$.",
            r"$\mathbf y^\star\in\arg\min_{\mathbf y\in\mathcal K_{\mathbf c}}\bigl[C(\mathbf y)"
            r"+\dfrac{\rho\alpha^2}{2\Delta t_k}\|\mathbf y-\widehat{\mathbf x}\|_2^2\bigr]$<br>"
            r"$\mathbf x_{k+1}=\widetilde{\mathbf x}_{k+1}+\alpha(\mathbf y^\star-\widehat{\mathbf x})$",
            ("Penalty factor", "Cost of moving the endpoint"),
            (
                ("hardflow-terminal-control", "HardFlow", r"$\rho=\lambda_{\rm oc}$",
                 "The control weight sets the displacement penalty for a deterministic Euler proposal."),
                ("direct-terminal-solve", "DiRecT", r"$\rho=1/(\lambda g^2)$",
                 r"With cost weight $\lambda>0$, a larger diffusion variance $g^2\Delta t_k$ makes the same displacement cheaper."),
            ),
        ),
        FormulaComparison(
            "weights", "Particle weights", "Particle weights · Proposals and terminal targets", 86,
            r"Start each particle with weight $\psi_0(\mathbf x_0)$ and multiply by $G_{k+1}$ after each move. "
            r"The first ratio corrects for using proposal $Q$ in place of the base transition $P$. "
            r"The second guides resampling. Multiplying the potential ratios by the initial weight leaves only $\psi_N$.",
            r"$G_{k+1}=\dfrac{P(\mathbf x'\mid\mathbf x)}{Q(\mathbf x'\mid\mathbf x)}"
            r"\dfrac{\psi_{k+1}(\mathbf x')}{\psi_k(\mathbf x)}$",
            ("Proposal", "Intermediate potential", "Terminal weight"),
            (
                ("twisted-diffusion-weights", "TDS", r"Guided by $\nabla\log\psi_k$",
                 r"$\psi_k$ estimates the terminal likelihood.",
                 r"$W_{\mathbf c}(\mathbf x_N)$<br>Target likelihood"),
                ("feynman-kac-steering", "Feynman–Kac steering\nDifference potential", r"$Q=P$",
                 r"$e^{\lambda r_k(\mathbf x_k)}$<br>Weight by the change in estimated reward $r_{k+1}-r_k$.",
                 r"$e^{\lambda r(\mathbf x_N)}$<br>Finite rewards give positive weights."),
                ("ua-smc", "UA-SMC", r"$Q=P$",
                 r"$\sigma(\alpha_k m(\widehat{\mathbf x}_{T\mid k}))$<br>Increasing $\alpha_k$ sharpens the test on the estimated margin $m$.",
                 r"$\mathbf1_{\mathcal K_{\mathbf c}}(\mathbf x_N)$<br>Only feasible samples retain weight."),
            ),
        ),
    )),
    ("compare-discrete", "Discrete outputs", "C", (
        FormulaComparison(
            "tokens", "Token proposals", "Token proposals · The probability of a valid suffix", 88,
            r"After a prefix $\mathbf u$, the language model assigns probability $p_a$ to token $a$. "
            r"For a fixed sequence length, exact conditioning also accounts for the probability $H_a^{\rm LM}$ that the model generates a valid suffix after $a$. "
            r"A hidden Markov model provides the corresponding estimates $r_a$ and $H_a^r$.",
            r"$q^\star(a\mid\mathbf u)\propto p_a H_a^{\rm LM}$",
            ("Relative token weight", "How completions affect the draw"),
            (
                ("grammar-token-mask", "Legality mask", r"$p_a\,\mathbf1\{a\in\mathcal A_i\}$",
                 r"Keep the set $\mathcal A_i$ of tokens that admit a valid completion. Their relative odds stay the same."),
                ("ctrl-g", "Ctrl-G", r"$p_a H_a^r$",
                 "Favor tokens whose valid completions carry more probability under the proxy."),
                ("p-gcd", "P-GCD", r"$p_a^w(r_a H_a^r)^{1-w},\quad 0<w<1$",
                 r'Blend the base token scores with the proxy’s conditional scores. <a href="#compare-weights">Particle weights</a> correct the proposal to target the conditioned language model.'),
            ),
        ),
        FormulaComparison(
            "beams", "Beam allocation", "Beam allocation · Which prefixes compete?", 87,
            r"A prefix can drop out of a beam before it completes a required phrase. For $m$ required tokens, the number of retained prefixes $|\mathcal B_t|$ "
            r"depends on how the search groups them and whether $b$ slots go to each group or to the entire beam.",
            "",
            ("Total capacity", "How slots are allocated"),
            (
                ("state-beams", "State beams", r"$|\mathcal B_t|\le b|\mathcal S|$",
                 r"Each automaton state in $\mathcal S$ gets $b$ slots. Prefixes covering different phrases can survive in separate beams."),
                ("grid-beam-search", "Grid beam search", r"$|\mathcal B_t|\le b(m+1)$",
                 r"Each coverage count from $0$ to $m$ gets $b$ slots. Prefixes covering the same number of required tokens compete."),
                ("dynamic-beam-allocation", "Dynamic allocation", r"$|\mathcal B_t|\le\sum_j b_{t,j}\le b$",
                 r"Coverage groups share $b$ slots. At step $t$, group $j$ receives $b_{t,j}$ slots and releases any it cannot fill."),
            ),
        ),
        FormulaComparison(
            "factors", "Field constraints", "Field constraints · Existence and probability mass", 90,
            r"Let $\mathcal X_v$ contain all completions of the fixed fields with $x_i=v$. "
            r"The Boolean function $F$ checks all the rules on a completed record.",
            "",
            ("Elimination over completions", "How the result is used"),
            (
                ("factorspec-support", "FactorSpec\nAutoregressive", r"$\displaystyle\bigvee_{\mathbf x\in\mathcal X_v} F(\mathbf x)$",
                 r"A single valid completion makes $v$ eligible for field $i$."),
                ("factordlm-mass", "FactorDLM\nMasked diffusion", r"$\displaystyle\sum_{\mathbf x\in\mathcal X_v} r_k(\mathbf x)F(\mathbf x)$",
                 r"Sum the current proposal mass $r_k$ of valid completions. Normalizing over $v$ gives the field marginal for this step when the total is positive."),
            ),
        ),
    )),
)


COMPARISON_FOR = {
    slug: group for _, _, _, groups in COMPARISONS for group in groups
    for slug, *_ in group.rows
}


def _render_comparisons(pdf_url: str) -> str:
    parts = []
    for anchor, label, appendix, groups in COMPARISONS:
        parts.append(f'<section class="formula-output" id="{anchor}" tabindex="-1" aria-label="{esc(label)}">')
        for group in groups:
            heading = f"compare-{group.slug}"
            title = esc(group.title).replace(" · ", "&nbsp;· ")
            source = (
                f'<a href="{esc(pdf_url)}#page={group.page}" target="_blank" rel="noopener noreferrer">'
                f'Appendix {appendix} · p. {group.page}&nbsp;↗</a>' if pdf_url else ""
            )
            parts.append(
                f'<section class="formula-group formula-comparison" id="{heading}" tabindex="-1">'
                f'<div class="comparison-heading"><h2 id="{heading}-title">{title}</h2>'
                f'{source}</div>'
                f'<p class="comparison-setup">{_escape_inline_math(group.setup)}</p>'
            )
            if group.equation:
                parts.append(f'<div class="comparison-equation">{_escape_inline_math(group.equation)}</div>')
            headers = "".join(f'<th scope="col">{esc(title)}</th>' for title in group.columns)
            parts.append(
                f'<table aria-labelledby="{heading}-title"><thead><tr><th scope="col">Method</th>'
                f'{headers}</tr></thead><tbody>'
            )
            for slug, name, *cells in group.rows:
                if len(cells) != len(group.columns):
                    raise ValueError(f"Wrong number of comparison cells for {slug}")
                method, _, context = name.partition("\n")
                subtitle = f'<small>{esc(context)}</small>' if context else ""
                parts.append(f'<tr><th scope="row"><a href="#formula-{slug}">{esc(method)}</a>{subtitle}</th>')
                for title, cell in zip(group.columns, cells):
                    parts.append(
                        f'<td data-label="{esc(title)}"><div class="comparison-term">'
                        f'{_escape_inline_math(cell)}</div></td>'
                    )
                parts.append('</tr>')
            parts.append('</tbody></table></section>')
        parts.append('</section>')
    return "".join(parts)


def _render_formula_chapter(
    slug: str, title: str, choices: list[tuple[str, str]] | None = None,
    jumps: dict[str, list[tuple[str, str]]] | None = None,
) -> str:
    parts = []
    for anchor, label in choices or []:
        parts.append(f'<a href="#{esc(anchor)}">{esc(label)}</a>')
        sections = (jumps or {}).get(anchor, [])
        if sections:
            links = "".join(f'<a href="#{esc(section)}">{esc(name)}</a>' for section, name in sections)
            parts.append(f'<div class="formula-group-links">{links}</div>')
    links = "".join(parts)
    sub = f'<div class="guide-toc-sub">{links}</div>' if links else ""
    return (f'<div class="guide-toc-chapter"><a data-formula-view href="#{esc(slug)}">{esc(title)}</a>'
            f'{sub}</div>')


def _render_formula_rows(
    sections: list[FormulaGroup],
    site_prefix: str,
    section_index: dict[str, dict],
    *,
    heading_level: int = 3,
    result_label: str = "Result",
    details: dict[str, str] | None = None,
) -> str:
    groups: list[str] = []
    for slug, title, notation, rows in sections:
        heading = f'<h{heading_level}>{esc(title)}</h{heading_level}>' if title else ""
        if notation:
            heading += f'<p class="formula-condition">{_escape_inline_math(notation)}</p>'
        items: list[str] = []
        for row in rows:
            tag = _sec_tag(row.section, site_prefix, section_index) if row.section else ""
            code = f'<a href="{esc(row.code)}">Reference code</a>' if row.code else ""
            group = COMPARISON_FOR.get(row.slug)
            compare = f'<a href="#compare-{group.slug}">Compare methods</a>' if group else ""
            links = f'<span class="f-links">{compare}{code}{tag}</span>' if compare or code or tag else ""
            note = details.get(row.anchor, "") if details else ""
            items.append(
                f'<li class="formula-entry" id="{row.anchor}" tabindex="-1">'
                f'<div class="f-name"><strong>{esc(row.name)}</strong>{links}</div>'
                f'<div class="f-eq">{_escape_inline_math(row.equation)}</div>'
                f'<dl class="f-contract"><div><dt>{esc(result_label)}</dt><dd>{_escape_inline_math(row.guarantee)}</dd></div>'
                f'<div><dt>Conditions</dt><dd>{_escape_inline_math(row.conditions)}</dd></div>'
                f'<div><dt>Source</dt><dd class="f-sources">{_escape_inline_math(row.source)}</dd></div></dl>'
                f'{note}</li>'
            )
        extra = details.get(slug, "") if details else ""
        groups.append(
            f'<section class="formula-group" id="{esc(slug)}" tabindex="-1">{heading}'
            f'<ul class="formula-rows" role="list">{"".join(items)}</ul>{extra}</section>'
        )
    return "\n".join(groups)


def build_formulas(data: dict) -> str:
    last_updated = data["stats"]["last_updated"]
    site_prefix = "../"
    pre = data.get("meta", {}).get("preprint", {})
    appendices = "survey appendices"
    if pre.get("pdf_url"):
        pdf = site_prefix + pre["pdf_url"]
        if pre.get("appendix_page"):
            pdf += f"#page={pre['appendix_page']}"
        appendices = f'<a href="{esc(pdf)}" target="_blank" rel="noopener noreferrer">survey appendices (PDF) ↗</a>'
    section_index = _section_index(data)
    optimization_section, _ = section_heading_parts(section_index["2.2.3"]["name"])
    markdown_url = f"{REPO_URL}/blob/main/docs/reference/core-mechanisms.md"
    sparsemax_paper = "https://proceedings.mlr.press/v48/martins16.pdf#page=2"
    dc3_paper = "https://arxiv.org/html/2104.12225v1"
    rayen_update = "https://arxiv.org/html/2307.08336v2#S4.E10"
    safety_paper = "https://arxiv.org/html/2611.19366v1"
    soc_paper = "https://arxiv.org/html/2611.34136v1"
    one_step_paper = "https://proceedings.neurips.cc/paper_files/paper/2023/file/f3716db40060004d0629d4051b2c57ab-Paper-Conference.pdf#page=3"
    twister_paper = "https://arxiv.org/html/2609.35609v1"

    skm_coordinates = (
        r"For consistent $C\mathbf y=\mathbf d$, set $\mathbf y_{\mathrm{eq}}=\mathbf u-C^\dagger(C\mathbf u-\mathbf d)$"
        r" and decode $\mathbf y=\mathbf y_{\mathrm{eq}}+N\mathbf w$ with $N$ an orthonormal nullspace basis."
    )
    prediction: list[FormulaGroup] = [
        (
            "affine-equalities", "Affine equalities",
            r"Same constraint $B\mathbf y=\mathbf b_{\mathbf x}$, different inputs: projection adjusts a full candidate $\mathbf u$;"
            r" completion holds the predicted free coordinates $\mathbf z$ fixed. For $y_1+y_2=1$, compare $\mathbf u=(0.8,0.8)$ and $z=u_1$.",
            [
                Formula(
                    "kkt-hpinn", "KKT-hPINN", "2.2.1",
                    r"$\mathbf{y}_L = \mathbf{u} - B^\top(BB^\top)^{-1}(B\mathbf{u} - \mathbf{b}_{\mathbf{x}})$",
                    "Nearest feasible prediction to the candidate. For (0.8, 0.8), the result is (0.5, 0.5).",
                    r"Full row rank for $B$.",
                    _formula_ref("Chen et al.", "https://arxiv.org/html/2402.07251v1#S3.E2", "Eq. 2; input term absorbed"),
                    code=_functional_code_link("projection", "project_affine_eq"),
                ),
                Formula(
                    "dc3-completion", "DC3 completion", "2.2.2",
                    r"$\mathbf{y}_L = (\mathbf{z},\, B_D^{-1}(\mathbf{b}_{\mathbf{x}} - B_F\mathbf{z})),\quad B=[B_F\ B_D]$",
                    r"Satisfies the equality and preserves the free coordinates $\mathbf{z}$. For $z=0.8$, the result is (0.8, 0.2).",
                    r"The dependent-coordinate block $B_D$ is invertible.",
                    _formula_ref("Paper", f"{dc3_paper}#S3.SS1", "§3.1, affine case"),
                    code=_functional_code_link("completion", "linear_equality_complete"),
                ),
                Formula(
                    "patch-conservation", "Patch mean conservation (Harder et al.)", "2.2.1",
                    r"$y_i^{\mathrm{add}}=u_i+x-\bar u$<br>"
                    r"$y_i^{\mathrm{mult}}=xu_i/\bar u$<br>"
                    r"$y_i^{\mathrm{softmax}}=nx\,\operatorname{softmax}(\mathbf u)_i$",
                    r"All three enforce $\frac{1}{n}\sum_i y_i=x$ for the patch. Only the softmax version guarantees nonnegative outputs from arbitrary logits when $x\ge0$.",
                    r"$\bar u$ is the mean of the $n$ raw patch values and must be nonzero for multiplicative rescaling. The constraint is on this mean, not on other physical residuals.",
                    _formula_ref("Harder et al.", "https://jmlr.org/papers/volume24/23-0158/23-0158.pdf#page=6", "Eqs. 1, 3, 5, 7"),
                ),
            ],
        ),
        (
            "probability-simplex", "Probability simplex",
            r"Both use the same scores $\mathbf u$ and return $\mathbf y_L\ge0$ with $\mathbf 1^\top\mathbf y_L=1$."
            r" Softmax normalizes exponentials; Sparsemax takes the nearest point and can return exact zeros.",
            [
                Formula(
                    "softmax", "Softmax", "2.2.1",
                    r"$y_{L,i} = e^{u_i} / \sum_k e^{u_k}$",
                    "A probability vector with strictly positive entries.",
                    r"Finite scores $u_i$ (strict positivity in exact arithmetic).",
                    _formula_ref("Sparsemax paper", sparsemax_paper, "Eq. 1"),
                ),
                Formula(
                    "sparsemax", "Sparsemax", "2.2.1",
                    r"$y_{L,i} = [u_i - \tau]_+,\quad \sum_i [u_i - \tau]_+ = 1$",
                    r"Nearest probability vector to $\mathbf{u}$; scores at or below $\tau$ receive zero mass.",
                    r"$\tau$ is chosen to normalize the sum; $[v]_+=\max(v,0)$.",
                    _formula_ref("Paper", sparsemax_paper, "Eq. 3"),
                    code=_functional_code_link("projection", "project_simplex"),
                ),
            ],
        ),
        (
            "linear-inequalities", "Linear inequalities",
            r"Box projection clips coordinates. For general linear inequalities, a layer can adjust measurements, construct a feasible candidate or correct selected rows.",
            [
                Formula(
                    "box-projection", "Box projection", "2.2.1",
                    r"$y_{L,i} = \min\{h_i,\max\{\ell_i,u_i\}\}$",
                    "Returns the Euclidean nearest point in the box and leaves feasible candidates unchanged.",
                    r"Nonempty intervals $[\ell_i,h_i]$ for every coordinate (the case $A=I$).",
                    _formula_ref("Proximal Algorithms", "https://web.stanford.edu/~boyd/papers/pdf/prox_algs.pdf#page=64", "§6.2.4"),
                    code=_functional_code_link("projection", "project_box"),
                ),
                Formula(
                    "constraintnet", "ConstraintNet", "2.3.1",
                    r"$\mathbf{y}_L=\sum_j \alpha_j\mathbf{v}_j(\mathbf{s}),"
                    r"\quad \alpha_j=\operatorname{softmax}(\mathbf{u})_j$",
                    "Returns a point in the relative interior of the represented hull for finite logits; its proper faces require zero weights.",
                    r"$\mathbf s$ is the separately supplied constraint parameter. Use a nonempty list of feasible vertices for $\mathbf s$ and one logit per vertex.",
                    _formula_ref("Brosowsky et al.", "https://cdn.aaai.org/ojs/16841/16841-13-20335-1-2-20210518.pdf#page=4", "Eq. 7; shared notation"),
                    code="https://github.com/mbroso/constraintnet_facial_detect",
                ),
                Formula(
                    "conic-ray-combination", "Nonnegative ray combination (Frerix et al.)", "2.3.1",
                    r"$\mathbf y_L=\sum_j|u_j|\mathbf r_j,\qquad A\mathbf r_j\le0$",
                    r"Returns $A\mathbf y_L\le0$. Unlike a convex combination of vertices, the weights need not sum to one.",
                    "Use valid generators of the homogeneous feasible cone. Using only a subset of its generators can restrict the reachable outputs.",
                    _formula_ref("Frerix et al.", "https://arxiv.org/html/1902.01785v4#S3.SS2", "Eq. 4 and §§3.1–3.2; ray-weight form"),
                ),
                Formula(
                    "hardnet-aff", "HardNet-Aff", "2.2.1",
                    r"$\mathbf r=A\mathbf u-\operatorname{clip}(A\mathbf u)$<br>"
                    r"$\mathbf y_L=\mathbf u-A^\dagger\mathbf r$",
                    r"The minimum-norm correction gives $A\mathbf y_L=\operatorname{clip}(A\mathbf u)$ in one step.",
                    r'$A$ has full row rank. Clip each measurement to its nonempty interval. For nonlinear measurements, see <a href="#formula-hardnet-plus-plus">HardNet++</a>.',
                    _formula_ref("HardNet", "https://www.jmlr.org/papers/volume27/25-2409/25-2409.pdf#page=8", "Eq. 5"),
                ),
                Formula(
                    "caffnet", "CAffNet", "2.2.1",
                    r"$1\le |S|\le d,\quad P_S=I-A_S^\dagger A_S$<br>"
                    r"$\mathbf v_S=\mathbf u+A_S^\dagger(\mathbf b_S-A_S\mathbf u)+P_S\mathbf w$<br>"
                    r"$S^\star\in\arg\min_{S:\,A\mathbf v_S\le\mathbf b}\|\mathbf v_S-\mathbf u\|_p$",
                    r"Keep $\mathbf u$ if feasible. Otherwise return $\mathbf v_{S^\star}$, the nearest feasible candidate in the list.",
                    r"For $A\in\mathbb R^{m\times n}$, set $d=\min(m,n)$. All subsets share the learned $\mathbf w$. The construction assumes a nonempty polyhedron and continuous $A(\mathbf x),\mathbf b(\mathbf x)$.",
                    _formula_ref("CAffNet", "https://arxiv.org/html/2605.24437v2#S3.SS2", "Eq. 7, Lemma 3.3 and Thm. 3.4"),
                ),
                Formula(
                    "caffnet-lite", "CAffNet-Lite", "2.2.1",
                    r"$\mathcal S_{\rm Lite}=\{S:|S|\in\{1,d\}\}$<br>"
                    r"$S^\star\in\arg\min_{S\in\mathcal S_{\rm Lite}:\,A\mathbf v_S\le\mathbf b}\|\mathbf v_S-\mathbf u\|_p$",
                    r"Lite skips intermediate subset sizes. It keeps feasible inputs and otherwise selects the closest candidate that passes all $m$ inequalities.",
                    r'Use the <a href="#formula-caffnet">CAffNet</a> candidates and feasibility test with $d=\min(m,n)$. For $d\le 2$ the two lists coincide.',
                    _formula_ref("CAffNet-Lite", "https://arxiv.org/html/2605.26534v1#S3.SS1", "§III-A, Eqs. 7–9"),
                ),
                Formula(
                    "t-skm-net", "T-SKM-Net", "2.2.3",
                    r"$r_i(\mathbf w)=\mathbf a_i^\top\mathbf w-b_i$<br>"
                    r"$i^\star\in\arg\max_{i\in S}[r_i(\mathbf w)]_+$<br>"
                    r"$\mathbf w^+=\mathbf w-\eta\,\dfrac{[r_{i^\star}(\mathbf w)]_+}{\|\mathbf a_{i^\star}\|_2^2}\mathbf a_{i^\star}$",
                    r"Sample $\beta$ rows uniformly and correct the largest raw violation. At $\eta=1$ this projects onto the selected halfspace while preserving the equalities.",
                    skm_coordinates + r" Start at $\mathbf w=\mathbf 0$. Use a nonzero row for a correction and $0<\eta<2$. Check all inequalities at the final iterate."
                    ' <a href="#row-block-corrections">Compare row and block updates</a>.',
                    _formula_ref("T-SKM-Net", "https://ojs.aaai.org/index.php/AAAI/article/download/38459/42421#page=3", "Alg. 1, lines 8–10"),
                ),
                Formula(
                    "at-skm-net", "AT-SKM-Net", "2.2.3",
                    r"$p_i=\dfrac{\sigma(z_i)}{\sum_\ell\sigma(z_\ell)},\quad k=\lfloor\rho\beta\rfloor$<br>"
                    r"$S=S_{\rm guided}\cup S_{\rm uniform}$<br>"
                    r"$i^\star\in\arg\max_{i\in S}[r_i(\mathbf w)]_+$",
                    r'Predicted activity changes which rows compete. The largest measured violation still determines the <a href="#formula-t-skm-net">T-SKM-Net correction</a>.',
                    r"Apply the sigmoid $\sigma$ to graph-predicted activity logits $z_i$. Draw $k$ rows with weights $p_i$, then draw $\beta-k$ uniformly from the remaining rows, with $0<\rho\le1$.",
                    _formula_ref("AT-SKM-Net", "https://arxiv.org/html/2609.30088v1#S4.SS1", "§4.1.1, Eqs. 3 and 6"),
                ),
            ],
        ),
        (
            "equalities-with-bounds", "Equalities with bounds",
            r"OptNet and GLinSAT use $\mathcal C=\{\mathbf s:A\mathbf s=\mathbf b,\ 0\le\mathbf s\le\mathbf h\}$ below;"
            r" this ProjectNet case omits the upper bound. Compare a joint QP solve, repeated projections, and box-feasible iterates whose equality residual must still be checked.",
            [
                Formula(
                    "optimization-layer-return", "Exact layer solution vs. finite solver return", "2.2.3",
                    r"$\mathbf y^\star\in\arg\min_{\mathbf y\in\mathcal S_{\mathbf x}(\mathbf u)}f_{\mathbf x}(\mathbf y;\mathbf u)$<br>"
                    r"$\mathbf s_{j+1}=\mathcal T_j(\mathbf s_j,\mathbf u)$<br>"
                    r"$\widehat{\mathbf y}=\mathcal O_{\mathbf x}(\mathbf s_J,\mathbf u)$",
                    r"The exact solution satisfies the encoded constraints. A finite run need not, and the encoded set can differ from the task's feasible set.",
                    r"Assume a minimizer exists. Check the original constraints on the returned $\widehat{\mathbf y}$ to tolerance. The output map may select primal variables or apply a final transformation, as in "
                    '<a href="#formula-lmi-net">LMI-Net</a>.',
                    "Survey §4.2.3 and Appendix A (finite return)",
                ),
                Formula(
                    "optnet", "OptNet", "2.2.3",
                    r"$\mathbf{s}^\star = \arg\min_{\mathbf{s}\in\mathcal{C}}\bigl(\tfrac{1}{2}\mathbf{s}^\top Q\mathbf{s} + \mathbf{q}^\top\mathbf{s}\bigr),\quad Q\succ 0$",
                    r"The solution satisfies both constraints to solver accuracy; $Q=I,\ \mathbf{q}=-\mathbf{u}$ targets Euclidean projection.",
                    r"Nonempty $\mathcal{C}$, positive definite $Q$, and a successful solve at the reported tolerance.",
                    _formula_ref("Amos and Kolter", "https://proceedings.mlr.press/v70/amos17a/amos17a.pdf#page=3", "Eq. 2, strictly convex box case"),
                ),
                Formula(
                    "projectnet", "ProjectNet", "2.2.3",
                    r"$\mathbf v=\mathbf s+\eta L_\theta([\mathbf u;\mathbf s])$<br>"
                    r"$\mathbf{a} = P_E(\mathbf{z}+\mathbf{p}),\quad \mathbf{p}^+ = \mathbf{z}+\mathbf{p}-\mathbf{a}$<br>"
                    r"$\mathbf{z}^+ = [\mathbf{a}+\mathbf{q}]_+,\quad \mathbf{q}^+ = \mathbf{a}+\mathbf{q}-\mathbf{z}^+$",
                    r"Each inner sweep ends with a nonnegative $\mathbf z^+$. The final outer iterate can still have an equality residual if the inner solve is truncated.",
                    r"For each outer proposal $\mathbf v$, start the inner sweeps at $(\mathbf z,\mathbf p,\mathbf q)=(\mathbf v,0,0)$. Use the last $\mathbf z^+$ as the next $\mathbf s$."
                    r" For a consistent equality system, $P_E(\mathbf t)=\mathbf t-A^\dagger(A\mathbf t-\mathbf b)$; convergence to the joint projection needs a nonempty intersection.",
                    _formula_ref("Cristian et al.", "https://ojs.aaai.org/index.php/AAAI/article/download/25884/25656#page=4", "Alg. 1, Eqs. 4–8; inner sweep with pseudoinverse")
                    + " Reference code covers the inner Dykstra sweeps only.",
                    code=_functional_code_link("projection", "project_dykstra"),
                ),
                Formula(
                    "glinsat", "GLinSAT", "2.2.3",
                    r"$\mathbf{s}^\star = \arg\min_{\mathbf{s}\in\mathcal{C}}\bigl(-\mathbf{c}^\top\mathbf{s} + \beta^{-1}\sum_i \phi(s_i/h_i)\bigr)$<br>"
                    r"$\phi(t)=t\log t+(1-t)\log(1-t),\quad 0\log 0:=0$<br>"
                    r"$\mathbf{a}_j = \mathbf{h}\odot\sigma(\beta\,\mathbf{h}\odot(\mathbf{c} + A^\top\boldsymbol{\lambda}_j))$<br>"
                    r"$\mathbf s_j=(1-\tau_j)\mathbf s_{j-1}+\tau_j\mathbf a_j,\quad \tau_j=\dfrac{\alpha_j}{\sum_{i=1}^j\alpha_i}$",
                    "The running average stays in the box. Equality is checked to tolerance, not exact at every step.",
                    r"Nonempty $\mathcal C$, $h_i,\beta,\alpha_j>0$, and a box-bounded start. The average passes the equality tolerance when $\|A\mathbf s_j-\mathbf b\|_2\le\varepsilon$."
                    r" The paper's iteration bound also uses a bounded optimal dual solution.",
                    _formula_ref("Zeng et al.", "https://proceedings.neurips.cc/paper_files/paper/2024/file/dd73f39426a03131c38c8d943153d44b-Paper-Conference.pdf#page=5", "Eqs. 3a–b, 6; Alg. 1 and Cor. 1"),
                ),
            ],
        ),
        (
            "general-convex-inequalities", "General convex inequalities",
            "The original inequalities may be nonlinear. Supporting halfspaces are an intermediate approximation, not the original constraints.",
            [
                Formula(
                    "convex-skm-net", "Convex-SKM-Net", "2.2.3",
                    r"$\mathbf a_i\in\partial g_i(\mathbf s),\quad b_i=\mathbf a_i^\top\mathbf s-g_i(\mathbf s)$<br>"
                    r"$\mathbf r_B=U_B\mathbf w-\boldsymbol\beta_B,\quad G_B=U_BU_B^\top$<br>"
                    r"$\boldsymbol\lambda^{j+1}=\left[\boldsymbol\lambda^j+\dfrac{\mathbf r_B-G_B\boldsymbol\lambda^j}{L_B}\right]_+$<br>"
                    r"$\mathbf w^+=\mathbf w-U_B^\top\boldsymbol\lambda^J$",
                    r"At outer iterate $\mathbf s$, each supporting halfspace contains the feasible set. The inner steps approximate projection onto the block $B$ with the largest normalized violations. Check the original $g_i$ at a finite stop.",
                    skm_coordinates + r" For convex $g_i$, normalize each nonzero row and bound by $\|\mathbf a_i\|_2$ to form $U_B,\boldsymbol\beta_B$. Keep $\mathbf r_B$ signed. Start at $\boldsymbol\lambda^0=\mathbf0$ and use $\lambda_{\max}(G_B)\le L_B\le\bar L$ for nonzero blocks. Skip zero blocks."
                    ' <a href="#row-block-corrections">Compare row and block updates</a>.',
                    _formula_ref("Convex-SKM-Net", "https://arxiv.org/html/2610.38197v1#S3", "Eqs. 2–4 and Alg. 1, Euclidean block"),
                ),
            ],
        ),
        (
            "star-shaped-regions", "Star-shaped sets and convex radial maps",
            r"Use the same anchor $\mathbf p$, unit direction $\mathbf d$, and ray limit $R$."
            r" For a finite polyhedral ray, the gauge of $t\mathbf d$ is $t/R$, so the hard ray and gauge clamps agree."
            r" Soft-radial shrinks further; ray-and-scale and reference maps choose a radius rather than correct a full candidate.",
            [
                Formula(
                    "rayen", "RAYEN", "2.2.1",
                    r"$\mathbf{z}_L = \mathbf{p} + \min\{t, R\}\,\mathbf{d}$",
                    r"Returns a feasible point on the ray. The lift $\mathbf{y}_L=\mathbf{y}_p+N\mathbf{z}_L$ also preserves affine equalities.",
                    r"Interior anchor in reduced coordinates, $t\ge0$, $\mathbf d$ unit, and exact ray limit $R$ (possibly infinite). A zero displacement returns $\mathbf p$.",
                    _formula_ref("RAYEN", rayen_update, "Eqs. 7, 10; ray-distance notation"),
                ),
                Formula(
                    "generalized-gauge-clamp", "Candidate gauge clamp (LOOP-LC 2.0)", "2.2.1",
                    r"$\gamma(\mathbf u)=\max_i\frac{a_i^\top\mathbf u}{b_i-a_i^\top\mathbf p}$<br>"
                    r"$\mathbf z_L=\mathbf p+\frac{\mathbf u}{\max\{1,\gamma(\mathbf u)\}}$",
                    r"If $\mathbf p+\mathbf u$ is feasible, the layer keeps it. Otherwise it clips the displacement along the same ray to reach the boundary.",
                    r"Use a polyhedron with rows $a_i^\top\mathbf z\le b_i$ and strictly interior $\mathbf p$. Here $\mathbf u$ is the proposed displacement.",
                    _formula_ref("Li and Mohammadi", "https://arxiv.org/html/2311.04838v1#S3.E9", "Eqs. 8–9"),
                ),
                Formula(
                    "soft-radial-projection", "Soft-radial projection", "2.2.1",
                    r"$\mathbf{z}_L = \mathbf{p} + \omega(t^2)\min\{t, R\}\,\mathbf{d},\quad 0 \lt \omega(t^2) \lt 1$",
                    "Returns a strictly interior output.",
                    r"Closed convex set with interior anchor $\mathbf p$ and finite $t\ge0$. The paper chooses a continuous, strictly increasing $\omega$ that tends to one.",
                    _formula_ref("Schneider and Kuhn", "https://arxiv.org/html/2602.03461v2#S2", "Defs. 2.1, 2.5–2.6; ray-distance form"),
                ),
                Formula(
                    "ray-and-scale", "Ray and scale", "2.2.1",
                    r"$\mathbf{z}_L = \mathbf{p} + \alpha R\,\mathbf{d},\quad 0\le\alpha\le 1$",
                    r"Returns a feasible point at fraction $\alpha$ along the ray segment.",
                    r"Start at a star center, with a certified finite ray segment. The endpoint must be feasible if $\alpha=1$; sigmoid radii take values in $(0,1)$.",
                    _formula_ref("Konstantinov and Utkin", "https://www.mdpi.com/2227-7390/12/23/3788", "§5.1, Eq. 15; shared notation"),
                ),
                Formula(
                    "loop-lc-gauge-map", "Gauge map (LOOP-LC)", "2.3.3",
                    r"$\gamma(\mathbf u)=\max_i\frac{a_i^\top\mathbf u}{b_i-a_i^\top\mathbf p}$<br>"
                    r"$\mathbf z_L=\mathbf p+\frac{\|\mathbf u\|_\infty}{\gamma(\mathbf u)}\,\mathbf u$",
                    r"The reference coordinate selects a fraction $\|\mathbf u\|_\infty$ of the distance from the anchor to the boundary.",
                    r"Use the centered gauge with a reference vector $\|\mathbf u\|_\infty\le1$."
                    r" In a bounded polytope with strictly interior $\mathbf p$, set $\mathbf z_L=\mathbf p$ at $\mathbf u=\mathbf0$.",
                    _formula_ref("Paper", "https://arxiv.org/html/2208.10611v3#S5.SS2", "Eqs. 9, 11"),
                ),
                Formula(
                    "hop-polar-map", "Polar reference coordinates (HoP, semi-unbounded map)", "2.3.3",
                    r"$\psi=\alpha\arctan R(\mathbf d),\quad 0<\alpha<1$<br>"
                    r"$\mathbf y_L=\mathbf p+\mathbf d\tan\psi$",
                    "The open radial interval gives a feasible point strictly between the center and the ray endpoint; it does not cover those endpoints.",
                    r"$\mathbf d$ is a normalized nonzero angular output and $\alpha=\mathcal B(|z_r|)$ is the bounded radial coordinate."
                    r" Use a valid star center and certified ray limit, with $\arctan(\infty)=\pi/2$.",
                    _formula_ref("HoP", "https://arxiv.org/html/2502.00304v1#S3.E8", "Eqs. 6–9, Alg. 1; semi-unbounded branch"),
                ),
            ],
        ),
        (
            "second-order-cones", "Second-order cones and matrix inequalities",
            r"Both use an affine lift of the candidate. SOC-Net constrains $M\mathbf y+\mathbf h$ to a Lorentz cone;"
            r" LMI-Net matches $F(\mathbf y)$ to a positive-semidefinite matrix. A cone-feasible auxiliary variable alone does not certify the original prediction.",
            [
                Formula(
                    "soc-net", "SOC-Net", "2.2.1",
                    r"$\mathbf{w} = M\mathbf{u} + \mathbf{h},\quad \mathcal{A} = \mathbf{h} + \operatorname{range}(M)$<br>"
                    r"$\mathbf{y}_L = \mathbf{u} + M^\dagger[\Pi_{\mathcal{A}\cap Q}(\mathbf{w}) - \mathbf{w}]$",
                    r"For the exact solve, $M\mathbf y_L+\mathbf h$ is nearest to $\mathbf w$ in the reachable slice, not generally nearest to $\mathbf u$ in output space.",
                    r'Nonempty reachable slice. Surjectivity gives the <a href="#lorentz-cone-projection">closed form</a>.'
                    " For an approximate slice root, use the SOC-Net paper's reconstruction and check the returned point.",
                    _formula_ref("SOC-Net", f"{soc_paper}#S3.E7", "Eq. 7 and Appendix A.2"),
                ),
                Formula(
                    "lmi-net", "Affine / PSD splitting (LMI-Net)", "2.2.3",
                    r"$\mathbf s=(\mathbf y,\operatorname{vec}X),\quad \operatorname{vec}F(\mathbf y)=L\mathbf y+\mathbf f_0$<br>"
                    r"$\mathbf y_{\rm avg}=(2\sigma\mathbf u+\bar{\mathbf y})/(1+2\sigma)$<br>"
                    r"$\mathbf y^+=(I+L^\top L)^{-1}[\mathbf y_{\rm avg}+L^\top(\operatorname{vec}\bar X-\mathbf f_0)]$<br>"
                    r"$\mathcal A_{\mathbf u}(\bar{\mathbf s})=(\mathbf y^+,L\mathbf y^++\mathbf f_0)$<br>"
                    r"$\mathbf w_{j+1}=\mathcal A_{\mathbf u}(\mathbf s_j)$<br>"
                    r"$\mathbf v_{j+1}=\mathcal P_+(2\mathbf w_{j+1}-\mathbf s_j)$<br>"
                    r"$\mathbf s_{j+1}=\mathbf s_j+\mathbf v_{j+1}-\mathbf w_{j+1}$<br>"
                    r"$\mathbf y_L=[\mathcal A_{\mathbf u}(\mathbf s_J)]_{\mathbf y}$",
                    r"The final affine map pairs $\mathbf y_L$ with $F(\mathbf y_L)$. Only the separate $\mathbf v$ step enforces positive semidefiniteness. At finite depth, check the smallest eigenvalue of $F(\mathbf y_L)$ against tolerance.",
                    r"Use a symmetric affine $F$, $\sigma>0$ and input state $\bar{\mathbf s}=(\bar{\mathbf y},\operatorname{vec}\bar X)$. The map $\mathcal P_+$ keeps the vector and clips negative matrix eigenvalues to zero.",
                    _formula_ref("LMI-Net", "https://arxiv.org/html/2604.05374v1#S3.SS3", "Eqs. 9, 11, 15 and Alg. 1"),
                ),
            ],
        ),
        (
            "ellipsoids", "Ellipsoids",
            r"Use the same candidate $\mathbf u$ and set $q(\mathbf s)=\mathbf s^\top H\mathbf s\le1$, $H\succ0$."
            r" The radial map preserves direction; Euclidean projection minimizes distance to $\mathbf u$."
            r" Frank-Wolfe and the polynomial safety layer return feasible iterates, not generally that exact minimizer.",
            [
                Formula(
                    "ellipsoid-radial", "RAYEN / SOC-Net on an ellipsoid", "2.2.1",
                    r"$\mathbf{y}_L = \mathbf{u} / \max\{1, \sqrt{q(\mathbf{u})}\}$"
                    r'<br><span class="muted small">Center $\mathbf{0}$ for RAYEN; lift $(1, H^{1/2}\mathbf{y})$ for SOC-Net.</span>',
                    "The prediction is feasible and retains its direction from the origin.",
                    "For this centered ellipsoid and the indicated anchor and cone lift.",
                    _formula_ref("RAYEN", rayen_update, "Eq. 10")
                    + _formula_ref("SOC-Net", f"{soc_paper}#S3.E7", "Eq. 7; shared ellipsoid special case"),
                ),
                Formula(
                    "ellipsoid-projection", "Euclidean projection", "2.2.3",
                    r"$\mathbf{y}_L = (I + \lambda H)^{-1}\mathbf{u},\quad \lambda > 0,\ q(\mathbf{y}_L)=1$",
                    r"Returns the closest point in the ellipsoid; leaves feasible $\mathbf{u}$ unchanged.",
                    r"For $q(\mathbf u)>1$, solve for the unique positive root. If reporting a numerical approximation, check its feasibility residual.",
                    _formula_ref("Findeisen et al.", f"{safety_paper}#S2.E1", "Eq. 1; KKT-derived form"),
                ),
                Formula(
                    "dfwlayer", "DFWLayer (ellipsoid comparison)", "2.2.3",
                    r"$\mathbf{a}_j = -H^{-1}\mathbf{g}_j / \sqrt{\mathbf{g}_j^\top H^{-1}\mathbf{g}_j},\quad \mathbf{g}_j = \mathbf{s}_j - \mathbf{u}$<br>"
                    r"$\mathbf e_j=\mathbf a_j-\mathbf s_j,\quad \mathbf s_{j+1}=\mathbf s_j+\eta_j\mathbf e_j$<br>"
                    r"$\eta_j=\operatorname{clip}_{[0,1]}(-\mathbf g_j^\top\mathbf e_j/\|\mathbf e_j\|_2^2)$",
                    "Every Frank–Wolfe iterate is feasible; a finite run need not find the nearest point.",
                    r"Feasible start and $\eta_j\in[0,1]$; stop if the gradient or update direction is zero."
                    r" Diagonal $H$ gives the paper's weighted $\ell_2$ case; the full-matrix oracle is a survey extension.",
                    _formula_ref("DFWLayer", "https://arxiv.org/html/2308.10806v2#S2", "§2; survey Appendix A gives this exact line search"),
                ),
                Formula(
                    "polynomial-safety-layer", "Polynomial safety layer", "2.2.3",
                    r"$\mathbf{s}_{j+1} = \mathbf{s}_j - \gamma_j[\mathbf{g}_j + 2m\,q(\mathbf{s}_j)^{k_j - 1} H\mathbf{s}_j]$",
                    r"Every iterate satisfies $q(\mathbf{s}_j)\le1$ under the bounds. The returned iterate need not equal the projection.",
                    r'Start at $\mathbf 0$, set $\mathbf g_j=\mathbf s_j-\mathbf u$, keep $m$ fixed per evaluation, and use the <a href="#safety-layer-bounds">penalty and step-size bounds</a>. For $k_j=1$ the penalty gradient is $2mH\mathbf s_j$.',
                    _formula_ref("Findeisen et al.", f"{safety_paper}#S2.E2", "Eqs. 2–4, Thm. 1; centered form"),
                ),
            ],
        ),
        (
            "nonlinear-equalities", "Nonlinear equalities",
            r"$\mathbf{h}_{\mathbf{x}}(\mathbf{z},\mathbf{v})=\mathbf{0}$, with predicted free coordinates $\mathbf{z}$ held fixed",
            [
                Formula(
                    "dc3-newton-completion", "DC3 Newton completion", "2.2.2",
                    r"$D_{\mathbf{v}}\mathbf{h}_{\mathbf{x}}(\mathbf{z},\mathbf{v}_j)\,\Delta\mathbf{v}_j"
                    r" = -\mathbf{h}_{\mathbf{x}}(\mathbf{z},\mathbf{v}_j)$<br>"
                    r"$\mathbf v_{j+1}=\mathbf v_j+\Delta\mathbf v_j$",
                    "Holds the free coordinates fixed. In DC3's AC power-flow example, the Newton block is followed by closed-form completion of the remaining variables.",
                    "Requires a nonsingular dependent Jacobian and initialization on the intended branch. The original step-size/iteration stopping rule is not an equality certificate; check the final full residual separately.",
                    _formula_ref("DC3", f"{dc3_paper}#A3.SS3", "Eq. C.2; Newton block schematic"),
                    code="https://github.com/locuslab/DC3",
                ),
            ],
        ),
        (
            "nonlinear-inequalities", "Nonlinear inequalities",
            r'Both variants of HardNet++ linearize the measurements at each step. They differ in which rows enter the solve.',
            [
                Formula(
                    "hardnet-plus-plus", "HardNet++", "2.2.3",
                    r"$\mathbf r_j=\mathbf g(\mathbf s_j)-\operatorname{clip}(\mathbf g(\mathbf s_j))$<br>"
                    r"$J_j=D\mathbf g(\mathbf s_j),\quad H_j=J_jJ_j^\top+\delta I$<br>"
                    r"$\mathbf s_{j+1}=\mathbf s_j-J_j^\top H_j^{-1}\mathbf r_j$",
                    r"All measurement rows enter the damped step. Even a satisfied row penalizes movement along its gradient. The final residual $\mathbf r_J$ measures the remaining violation.",
                    r'Start at $\mathbf s_0=\mathbf u$ with differentiable $\mathbf g$ and $\delta>0$. For $\mathbf g(\mathbf s)=A\mathbf s$ with full row rank, setting $\delta=0$ recovers <a href="#formula-hardnet-aff">HardNet-Aff</a>.',
                    _formula_ref("HardNet++", "https://arxiv.org/pdf/2604.19669#page=3", "Eqs. 4 and 10"),
                ),
                Formula(
                    "screened-hardnet-plus-plus", "Screened HardNet++", "2.2.3",
                    r"$m_{ij}=\min_b\{d_{ij}^{(b)}/a_i^{(b)}\}$<br>"
                    r"$S_j=S_{\rm always}\cup\{i\in I:m_{ij}\le\tau\}$<br>"
                    r"$\widetilde J_j=(J_j)_{S_j},\quad\widetilde{\mathbf r}_j=(\mathbf r_j)_{S_j}$",
                    r'Use these rows in the <a href="#formula-hardnet-plus-plus">HardNet++ step</a>. A row near or beyond a bound for any sample stays in the solve for the entire batch.',
                    r"For eligible inequalities $i\in I$, $d_{ij}^{(b)}$ is sample $b$'s smallest signed slack. Scale by the interval half-width $a_i^{(b)}>0$ or a positive one-sided scale. Keep equalities and unscreened rows in $S_{\rm always}$. Use $0\le\tau\le1$.",
                    _formula_ref("Screened HardNet++", "https://arxiv.org/html/2611.41793v1#S3", "Eqs. 5–7"),
                ),
            ],
        ),
        (
            "other-continuous-sets", "Nonconvex sets with a membership test",
            r"For an infeasible prediction $\widehat{\mathbf y}$, start with $(\ell_0,r_0)=(0,1)$ and test $a_j=(\ell_j+r_j)/2$. "
            r"If $\boldsymbol\gamma(a_j)\in\mathcal K_{\mathbf x}$, replace the lower endpoint by $a_j$. Otherwise replace the upper endpoint. "
            r"Both paths return the last checked feasible endpoint. A feasible prediction passes through unchanged.",
            [
                Formula(
                    "bisection-projection", "Bisection Projection", "2.4.3",
                    r"$\boldsymbol\gamma(a)=\mathbf p+a(\widehat{\mathbf y}-\mathbf p)$<br>"
                    r"$\mathbf y=\boldsymbol\gamma(\ell_J)$",
                    "The returned point lies on the straight segment. When the segment crosses several feasible intervals, bisection can miss the one closest to the prediction.",
                    r"Start at an interior point $\mathbf p$ and test membership in $\mathcal K_{\mathbf x}$ at each step.",
                    _formula_ref("Liang and Chen", "https://raw.githubusercontent.com/mlresearch/v267/main/assets/liang25b/liang25b.pdf#page=4", "Eq. 2, Alg. 1"),
                ),
                Formula(
                    "homeomorphic-projection", "Homeomorphic Projection (H-Proj)", "2.4.3",
                    r"$\boldsymbol\gamma(a)=\Phi_{\mathbf x}\big(a\,\Phi_{\mathbf x}^{-1}(\widehat{\mathbf y})\big)$<br>"
                    r"$\mathbf y=\boldsymbol\gamma(\ell_J)$",
                    "The learned map can bend the search path in output space. The same membership test certifies the returned point.",
                    r"Use an invertible $\Phi_{\mathbf x}$ with a feasible $\Phi_{\mathbf x}(\mathbf0)$. Check each mapped midpoint in the original set.",
                    _formula_ref("Liang, Chen and Low", "https://www.jmlr.org/papers/volume25/23-1577/23-1577.pdf#page=9", "Eq. 5, Alg. 1"),
                ),
            ],
        ),
        (
            "polyhedral-union-comparison", "Disjunctive linear constraints",
            r"A prediction is feasible if it satisfies at least one full system of linear constraints $P_i$ in $\mathcal K=\bigcup_i P_i$."
            r" For the same candidate $\mathbf u$, DRL keeps each prefix completable;"
            r" ShardNet projects within a selected branch; DisjunctiveNet seeks an optimal lifted vertex over the full union.",
            [
                Formula(
                    "disjunctive-refinement", "Disjunctive refinement layer (DRL)", "2.2.1",
                    r"$\mathcal K_i=\operatorname{pr}_{1:i}(\mathcal K)$<br>"
                    r"$y_i\in\arg\min_{z:\,(\mathbf{y}_{<i},z)\in\mathcal K_i}|z-u_i|$",
                    "Each corrected prefix can be completed to a feasible output. The full vector is feasible, but depends on the variable order.",
                    "Compile the prefix sets by exact elimination for a finite, satisfiable conjunction of disjunctions of non-strict linear inequalities. Solve each coordinate choice exactly.",
                    _formula_ref("Stoian and Giunchiglia", "https://arxiv.org/html/2502.18237v1#S3.SS2", "Eq. 9, Alg. 1, Thm. 3.5"),
                ),
                Formula(
                    "shardnet", "Selected-branch projection (ShardNet)", "2.2.3",
                    r"$\hat i\in\arg\min_i\rho_i,\qquad \mathbf y_L=\Pi_{P_{\hat i}}(\mathbf u)$",
                    "The returned prediction belongs to the union. Inaccurate learned scores can select a farther branch but do not invalidate membership.",
                    r"Use exact branch tests, a nonempty union and a successful QP. The selector sets $\rho_i=1$ for an empty branch, $0$ if $\mathbf u\in P_i$, and $\operatorname{sigmoid}(\sigma(s_i-\mu))$ otherwise.",
                    _formula_ref("ShardNet", "https://arxiv.org/html/2606.30935v1#S4.E16", "Eqs. 16–17, Thm. 2"),
                ),
                Formula(
                    "disjunctivenet-dnf", "Lifted DNF vertex (DisjunctiveNet)", "2.2.3",
                    r"$T_i(\mathbf u)=\{(\mathbf y,\boldsymbol\eta):\mathbf y\in P_i,\ \boldsymbol\eta\ge|\mathbf y-\mathbf u|\}$<br>"
                    r"$\mathcal H_{\mathbf u}=\operatorname{conv}\bigl(\bigcup_i T_i(\mathbf u)\bigr)$<br>"
                    r"$(\mathbf y_L,\boldsymbol\eta^\star)\in\operatorname{ext}(\mathcal H_{\mathbf u})$"
                    r" and minimizes $\mathbf1^\top\boldsymbol\eta$.",
                    r"The vertex returns an $\ell_1$-nearest member of the union. An arbitrary optimum can be invalid: for $P_1=\{-1\}$, $P_2=\{1\}$ and $u=0$, the lifted midpoint $(0,1)$ is optimal but $0$ is infeasible.",
                    r"Bounded output domain, nonempty full DNF including the common constraints, componentwise epigraph and an optimal vertex of the lifted LP. This is not a guarantee for the CNF relaxation.",
                    _formula_ref("DisjunctiveNet", "https://arxiv.org/html/2605.30456v3#S3.SS2", "Eqs. 11–12, Thm. 3.6, App. B.3"),
                ),
            ],
        ),
        (
            "logical-label-constraints", "Hierarchical labels and stratified rules",
            "Both layers raise raw label scores. C-HMCNN propagates descendant maxima; CCN also supports conjunctions and stratified negation.",
            [
                Formula(
                    "c-hmcnn", "C-HMCNN", "2.2.1",
                    r"$y_A=\max_{B\in\mathcal{D}_A}u_B,"
                    r"\quad \widehat{y}_A=\mathbf{1}\{y_A>\tau\}$",
                    "The predicted label set is closed under ancestors: selecting a child also selects its parents.",
                    r"$\mathcal{D}_A$ contains all descendants of $A$, including $A$. Use a common threshold $\tau$ on the corrected scores.",
                    _formula_ref("Paper", "https://arxiv.org/html/2103.13427v1#S2.SS3", "Eq. 7, Thm. 2.4"),
                    code="https://github.com/EGiunchiglia/C-HMCNN",
                ),
                Formula(
                    "stratified-label-rules", "Stratified logical rules (CCN)", "2.2.1",
                    r"$b_r=\min\bigl(\{v_B:B\in B^+(r)\}\cup\{1-y_B:B\in B^-(r)\}\bigr)$<br>"
                    r"$y_A=\max\bigl(\{u_A\}\cup\{b_r:r\in\mathcal R_{i,A}^{*}\}\bigr)$",
                    r"Each head score is at least its rule body's minimum score. Predicting $A$ when $y_A>1/2$ satisfies the Boolean rules if no negated label scores exactly $1/2$.",
                    r"Use scores in $[0,1]$ and same-stratum rule closure $\mathcal R_{i,A}^{*}$. Set $v_B=u_B$ in this stratum and $v_B=y_B$ in earlier ones. Negate only earlier labels. An empty body scores one.",
                    _formula_ref("Giunchiglia and Lukasiewicz", "https://arxiv.org/html/2103.13427v1#S3.SS3.SSS1", "Eqs. 7, 10, 18 and Thm. 3.17"),
                ),
            ],
        ),
        (
            "prediction-feasible-distributions", "Distributions supported on feasible outputs",
            "The guarantee is on a joint sample or a valid mode, not on averaging coordinates or selecting each marginal separately.",
            [
                Formula(
                    "feasible-particle-sampling", "Sampling feasible particles", "2.3.2",
                    r"$J\sim\operatorname{Cat}(\boldsymbol\alpha),\quad \mathbf Y=\mathbf v_J$<br>"
                    r"$\mathbb E[\mathbf Y]=\sum_j\alpha_j\mathbf v_j$",
                    r"Each draw is feasible. On a nonconvex set the mean can be infeasible, unlike the convex hull construction in <a href='#formula-constraintnet'>ConstraintNet</a>.",
                    r"Every particle with positive weight belongs to $\mathcal K_{\mathbf x}$ and the weights form a probability vector.",
                    _formula_ref("Kratsios et al.", "https://arxiv.org/pdf/2110.03303#page=3", "Eqs. 3–4; input-dependent adaptation"),
                ),
                Formula(
                    "semantic-probabilistic-layer", "Semantic Probabilistic Layer (SPL)", "2.3.2",
                    r"$p(\mathbf{y}\mid\mathbf{x})"
                    r"=\frac{q_\theta(\mathbf{y}\mid\mathbf{x})\,\mathbf{1}\{(\mathbf{x},\mathbf{y})\models K\}}{Z(\mathbf{x})}$",
                    "Only valid joint label assignments have positive probability. A joint sample or joint MAP prediction is valid; separate marginal choices need not be.",
                    r"The circuit must encode $K$ correctly and $Z(\mathbf{x})$, the total base mass of valid assignments, must be positive.",
                    _formula_ref("Paper", "https://proceedings.neurips.cc/paper_files/paper/2022/file/c182ec594f38926b7fcb827635b9a8f4-Paper-Conference.pdf#page=3", "Eq. 2"),
                    code="https://github.com/KareemYousrii/SPL",
                ),
                Formula(
                    "probabilistic-algebraic-layer", "Probabilistic Algebraic Layer (PAL)", "2.3.2",
                    r"$p(\mathbf y\mid\mathbf x)=\dfrac{q_\theta(\mathbf y\mid\mathbf x)\mathbf1\{\mathbf y\in\mathcal K_{\mathbf x}\}}{Z(\mathbf x)}$<br>"
                    r"$Z(\mathbf x)=\int_{\mathcal K_{\mathbf x}}q_\theta(\mathbf s\mid\mathbf x)\,\mathrm d\mathbf s$",
                    "The law is supported on the algebraically feasible region. Unlike SPL, normalization integrates a continuous density rather than summing discrete assignments.",
                    "Use a nonnegative piecewise polynomial density on a region defined by Boolean combinations of linear inequalities. For a fixed region and basis, reuse the monomial integrals. Their coefficient-weighted sum must be finite and positive.",
                    _formula_ref("Kurscheidt et al.", "https://arxiv.org/html/2503.19466v2#S3", "PAL density and WMI normalizer"),
                ),
            ],
        ),
        (
            "prediction-training", "Training and verification",
            r"The deployed output is $F_{\theta^\star}(\mathbf x)$ in all cases. A fixed penalty trades off violations against task loss;"
            r" multiplier updates target a specified training constraint; certification bounds the returned model over the stated input domain.",
            [
                Formula(
                    "prediction-penalty", "Fixed violation penalty", "2.1.1",
                    r"$\min_\theta\;\mathcal L_{\mathrm{task}}(\theta)+\eta\,\mathcal V(\theta),"
                    r"\qquad \eta\ge 0$",
                    "A fixed weight trades task loss against training violations. It does not make the deployed predictions feasible by construction.",
                    r"$\mathcal V$ aggregates a specified nonnegative violation measure over the training inputs.",
                    "Survey §4.1.1 (generic objective). "
                    + _formula_ref("Nellikkath and Chatzivasileiadis", "https://arxiv.org/pdf/2107.00465", "Eq. 19, example"),
                ),
                Formula(
                    "prediction-primal-dual", "Lagrangian and multiplier updates", "2.1.2",
                    r"$\mathcal L(\theta,\boldsymbol\lambda)=\mathcal L_{\mathrm{task}}(\theta)"
                    r"+\boldsymbol\lambda^\top\mathbf r(\theta)$<br>"
                    r"$\boldsymbol\lambda^+=[\boldsymbol\lambda+\rho\,\mathbf r(\theta^+)]_+$",
                    r"Targets the specified training constraints $\mathbf r(\theta)\le0$. A finite primal-dual run, or feasibility on training examples, is not an input-domain certificate.",
                    r"$\rho>0$ and $\boldsymbol\lambda\ge0$ for inequalities; $\theta^+$ is the updated predictor. The meaning of $\mathbf r$ determines what is constrained.",
                    "Survey §4.1.2 (generic Lagrangian). "
                    + _formula_ref("Chamon et al.", "https://arxiv.org/pdf/2103.05134#page=8", "Eq. 10, Alg. 1; projected dual step"),
                ),
                Formula(
                    "prediction-input-certificate", "Worst-case input-domain certificate", "2.1.3",
                    r"$U_\theta\ge\sup_{\mathbf{x}\in\mathcal X}"
                    r"V_{\mathbf{x}}\bigl(F_\theta(\mathbf{x})\bigr)$<br>"
                    r"$U_\theta\le\varepsilon\;\Longrightarrow\;"
                    r"V_{\mathbf{x}}\bigl(F_\theta(\mathbf{x})\bigr)\le\varepsilon\quad(\mathbf{x}\in\mathcal X)$",
                    "The upper bound certifies the deployed predictor on the stated input domain, rather than only on tested examples. Training with verifier feedback is not itself a certificate.",
                    r"$V_{\mathbf{x}}\ge0$ is zero exactly when the modeled output constraints hold. Use a sound upper bound for the returned model on all of $\mathcal X$.",
                    "Survey §4.1.3 (generic certificate). "
                    + _formula_ref("Nellikkath and Chatzivasileiadis", "https://arxiv.org/pdf/2107.00465", "Eqs. 25–30, worst-case checks"),
                ),
            ],
        ),
        (
            "regional-affinity", "Affine behavior on one or several input regions",
            r"Let $R_i=\operatorname{conv} V_i$. At a given neuron, $\mathbf u_{iv}$ is the activation entering its layer"
            r" from vertex $v\in V_i$, and $z(\mathbf u)=\mathbf w^\top\mathbf u+b$."
            " Both methods construct regional affinity; the last formula separately checks the deployed output.",
            [
                Formula(
                    "police-vertex-certificate", "Single-region bias shift (POLICE)", "2.1.3",
                    r"$c=s_1\max_{v\in V_1}[-s_1 z(\mathbf u_{1v})]_+$<br>"
                    r"$b^+=b+c,\quad s_1 z^+(\mathbf u_{1v})\ge0$",
                    "The deployed network is affine on the specified input hull. This alone does not enforce a prescribed affine output constraint.",
                    r"Choose a sign $s_1\in\{-1,1\}$ per neuron, propagate vertices through adjusted layers, and fold the shifts into deployed biases."
                    " The formula covers (leaky-)ReLU and absolute value.",
                    _formula_ref("POLICE", "https://arxiv.org/pdf/2211.01340v3#page=3", "Prop. 1, Eq. 9, Alg. 1"),
                ),
                Formula(
                    "mpolice-regional-qp", "Multi-region sign assignments (mPOLICE)", "2.1.3",
                    r"$\min_{\Delta\mathbf w,\Delta b}\;\|\Delta\mathbf w\|_2^2+(\Delta b)^2$<br>"
                    r"$s_i[z(\mathbf u_{iv})+\Delta\mathbf w^\top\mathbf u_{iv}+\Delta b]\ge\delta$<br>"
                    r"for every $i$ and $v\in V_i$.",
                    "Each input region is affine. Distinct realized patterns with a positive margin give distinct activation cells, not necessarily different output affine maps.",
                    r"One QP per neuron shares its parameter update across all regions. The assigned signs must be feasible with $\delta>0$ on the propagated vertices of every ReLU layer."
                    " Disjoint input polytopes alone do not ensure this.",
                    _formula_ref("mPOLICE", "https://arxiv.org/html/2502.02434v2#S2.SS6", "§§2.4, 2.6; App. A"),
                ),
                Formula(
                    "regional-affine-output-test", "Output certificate for both methods", "2.1.3",
                    r"$\max_{\mathbf x\in R_i}r_i(\mathbf x,F(\mathbf x))$<br>"
                    r"$\qquad=\max_{v\in V_i}r_i(v,F(v))$",
                    "Checking the vertex maximum against a tolerance certifies that same bound on the entire region. Check both signs for an equality.",
                    r"$F$ is the returned checkpoint, affine on $R_i$, and $r_i$ is affine in input and output."
                    " A low training penalty or consistent signs alone do not establish the output bound.",
                    _formula_ref("mPOLICE", "https://arxiv.org/html/2502.02434v2#S2.SS2", "Eqs. 2–5; vertex reduction")
                    + _formula_ref("Checkpoint selection", "https://arxiv.org/html/2502.02434v2#S2.SS7", "Alg. 1"),
                ),
            ],
        ),
        (
            "prediction-recovery", "Post-processing and hybrid pipelines",
            r"Warm starting uses the learned state only as an initializer for the original objective."
            r" Recovery minimizes displacement from $\widehat{\mathbf y}$; completion-based pipelines enforce some constraints in the output construction and handle the rest separately.",
            [
                Formula(
                    "learned-warm-start", "Learned warm start", "2.4.1",
                    r"$\widehat{\mathbf{s}}=F_\theta(\mathbf{x}),\quad"
                    r"\mathbf{y}_L=\operatorname{Solve}_{\mathbf{x}}(\widehat{\mathbf{s}})$",
                    "The downstream solver optimizes the original task. Any feasibility guarantee applies to the accepted solver output, not to the learned initialization.",
                    "Use a compatible initializer and a solver that reaches the required residual tolerance. A fixed iteration budget is not a feasibility certificate.",
                    "Survey §4.4.1 (deployment schematic). "
                    + _formula_ref("Sambharya et al.", "https://proceedings.mlr.press/v211/sambharya23a/sambharya23a.pdf#page=5", "§3, Alg. 1 and Fig. 1"),
                ),
                Formula(
                    "assignment-dual-warm-start", "RowDualNet (seeded assignment solve)", "2.4.1",
                    r"$\widehat v_j=\min_i(C_{ij}-\widehat u_i)$<br>"
                    r"$X^\star=\operatorname{LAPJV}(C;\widehat{\mathbf u},\widehat{\mathbf v})$",
                    r"The minimum makes the dual initializer satisfy $\widehat u_i+\widehat v_j\le C_{ij}$. The assignment solver, not the network, produces the feasible primal assignment.",
                    r"$C$ is the assignment cost matrix and $\widehat{\mathbf u}$ is predicted. Complete the LAPJV solve."
                    r" The paper falls back to a cold start when the near-tight edge-degree check fails; that check is not an optimality test.",
                    _formula_ref("RowDualNet", "https://arxiv.org/html/2605.09382v1#S3.SS3", "§§3.3–3.5, Prop. 1; seeded branch"),
                ),
                Formula(
                    "metric-recovery", "Metric projection of a prediction", "2.4.2",
                    r"$\widehat{\mathbf{y}}=F_\theta(\mathbf{x}),\quad"
                    r"\mathbf{y}_L\in\arg\min_{\mathbf{y}\in\mathcal K_{\mathbf{x}}}"
                    r"\|\mathbf{y}-\widehat{\mathbf{y}}\|_2^2$",
                    "An exact solution is a closest feasible output to the prediction. Unlike a warm-start solve, it minimizes a recovery objective, not the original task objective.",
                    r"$\mathcal K_{\mathbf{x}}$ is nonempty and closed. The projection may not be unique on a nonconvex set; check a numerical return against the required tolerance.",
                    "Survey §4.4.2 (Euclidean recovery case)"
                    + _formula_ref("Πnet", "https://arxiv.org/html/2508.10480#S2.SS1", "Eq. 1; convex case"),
                ),
                Formula(
                    "deepopf-l1-recovery", "Conditional L1 recovery (DeepOPF)", "2.4.2",
                    r"$P_G^L=\widehat P_G$ if it passes the modeled checks;<br>"
                    r"otherwise $P_G^L\in\arg\min_{P_G\in\mathcal K_{\mathrm{SC\text{-}DC}}(P_D)}"
                    r"\|P_G-\widehat P_G\|_1$.",
                    r"The recovery LP minimizes movement in generation coordinates, not dispatch cost. Reconstruct angles and flows from $P_G^L$ for the full reported output.",
                    "Use the security-constrained DC set for the current demand, with the stipulated contingencies. Check generation and reconstructed flows to the required tolerance.",
                    _formula_ref("DeepOPF", "https://arxiv.org/pdf/1910.14448#page=5", "Eqs. 2–4, 7, 14; §IV-F"),
                ),
                Formula(
                    "dc3-completion-correction", "Completion + correction (affine DC3)", "2.5",
                    r"$\mathbf{z}_0=F_\theta(\mathbf{x}),\quad "
                    r"J(\mathbf{z})=\|[\,\mathbf{g}_{\mathbf{x}}(C_{\mathbf{x}}(\mathbf{z}))\,]_+\|_2^2$<br>"
                    r"$\mathbf{z}_{j+1}=\mathbf{z}_j-\eta_j\nabla J(\mathbf{z}_j),\quad"
                    r"\mathbf{y}_L=C_{\mathbf{x}}(\mathbf{z}_J)$",
                    "Affine completion preserves the equalities through the reduced-coordinate updates. A finite run can still leave inequality residuals.",
                    r'Use the <a href="#formula-dc3-completion">affine completion map</a> and check the final inequalities. The <a href="#dc3-inequality-step">affine step derivation</a> does not imply exact preservation for nonlinear tangent updates.',
                    _formula_ref("DC3", f"{dc3_paper}#S3.SS2", "Alg. 1 and §3.2, affine case"),
                ),
                Formula(
                    "preventive-training-completion", "Tightened bounds + completion (DeepOPF+)", "2.5",
                    r"$\widehat b_j=b_j-\Delta s_j$<br>"
                    r"$\sup_{\mathbf x\in\mathcal X}\max_j"
                    r"\frac{g_j(\mathbf x,\mathbf y_L)-\widehat b_j}{s_j}\le\Delta$",
                    "A sound bound on the deployed model implies the original inequalities. Separately, the slack generation and phase-angle reconstruction enforce modeled DC balance.",
                    r"For DeepOPF+, $s_j$ is the line capacity for a signed flow bound and $P_{\rm slack}^{\max}-P_{\rm slack}^{\min}$ for either slack bound."
                    r" Use positive scales and a certificate for the completed output on the full load domain; tightened targets alone are insufficient.",
                    _formula_ref("Preventive learning", "https://www.mhchen.com/papers/PL.ICLR.23.pdf#page=22", "Cor. 1; App. L, Eqs. 45–46 and 62–67"),
                ),
            ],
        ),
    ]

    backward: list[FormulaGroup] = [
        (
            "backward-formulas", "",
            r"For $\mathbf{s}_{j+1}=\mathcal{T}_j(\mathbf{s}_j,\mathbf{u})$, write $A_j=D_{\mathbf{s}}\mathcal{T}_j$, "
            r"$B_j=D_{\mathbf{u}}\mathcal{T}_j$, and $G_j=D_{\mathbf{u}}\mathbf{s}_j$."
            r" For a differentiable return $\mathbf y=\mathcal O_{\mathbf x}(\mathbf s,\mathbf u)$, the output Jacobian is"
            r" $D_{\mathbf u}\mathbf y=D_{\mathbf s}\mathcal O_{\mathbf x}\,G+D_{\mathbf u}\mathcal O_{\mathbf x}$."
            r" Evaluate both terms at $\mathbf s_J$ for unrolling or $\mathbf s^\star$ for implicit differentiation."
            r" Simply selecting primal variables takes the corresponding rows of $G$. The backward rule does not change the forward return (survey Appendix A).",
            [
                Formula(
                    "unrolled-differentiation", "Unrolled differentiation", "2.2.3",
                    r"$G_{j+1} = A_j G_j + B_j,\qquad G_0 = D_{\mathbf{u}}\mathbf{s}_0$",
                    r"Exact Jacobian of the $J$ executed steps.",
                    r"The executed steps are differentiable. Include the derivative of $\mathbf{s}_0$ when it depends on $\mathbf{u}$.",
                    _formula_ref("Paper", one_step_paper, "Eqs. 1–2"),
                ),
                Formula(
                    "implicit-differentiation", "Implicit differentiation", "2.2.3",
                    r"$R_{\mathbf{s}} G_\star = -R_{\mathbf{u}},\qquad R(\mathbf{s}^\star, \mathbf{u}) = 0$",
                    r"Solution sensitivity $G_\star=D_{\mathbf{u}}\mathbf{s}^\star$, not the Jacobian of a finite solver run.",
                    r"Smooth residual $R$ with invertible $R_{\mathbf{s}}$ at the solution. Using a nearby numerical state instead approximates the solution sensitivity, not the derivative of the executed steps.",
                    _formula_ref("Paper", "https://proceedings.neurips.cc/paper_files/paper/2022/file/228b9279ecf9bbafe582406850c57115-Paper-Conference.pdf#page=3", "Eqs. 1–2"),
                ),
                Formula(
                    "affine-solver-affine", "Affine–solver–affine differentiation (CVXPYlayers)", "2.2.3",
                    r"$S(\mathbf u)=(\mathcal R\circ s\circ\mathcal C)(\mathbf u)$<br>"
                    r"$D S^\top\bar{\mathbf y}=D\mathcal C^\top\,D s^\top\,D\mathcal R^\top\bar{\mathbf y}$",
                    "Backpropagates through the solution map: affine canonicalization, differentiation of the cone-program solution, then affine recovery. It does not unroll the numerical solver.",
                    r"The problem must satisfy disciplined parametrized programming. The displayed classical pullback requires a single-valued and differentiable solution map at the evaluation point.",
                    _formula_ref("Agrawal et al.", "https://papers.nips.cc/paper_files/paper/2019/file/9ce3c52fc54362e22053399d3181c638-Paper.pdf#page=4", "§4; ASA form and derivative"),
                ),
                Formula(
                    "active-set-qp-differentiation", "Active-set QP differentiation (dQP)", "2.2.3",
                    r"$Q\mathbf s^\star+C^\top\boldsymbol\nu=-\mathbf q,\qquad C\mathbf s^\star=\mathbf d$<br>"
                    r"$\begin{bmatrix}Q&C^\top\\C&0\end{bmatrix}\begin{bmatrix}\mathrm d\mathbf s^\star\\\mathrm d\boldsymbol\nu\end{bmatrix}$<br>"
                    r"$=-\begin{bmatrix}(\mathrm dQ)\mathbf s^\star+\mathrm d\mathbf q+(\mathrm dC)^\top\boldsymbol\nu\\(\mathrm dC)\mathbf s^\star-\mathrm d\mathbf d\end{bmatrix}$",
                    "Specializes implicit differentiation to a QP using the equality rows and active inequalities only. It does not differentiate the solver's iterations.",
                    r"$Q\succ0$, exact primal/dual solution, independent active rows in $C$, and strict complementarity for a locally stable active set. At an active-set transition this smooth formula need not apply.",
                    _formula_ref("dQP", "https://arxiv.org/html/2410.06324v2#S3.SS2", "§3.2; directional form of the reduced KKT system"),
                ),
                Formula(
                    "han-sun-jacobian", "Nonsmooth projection differentiation (Han-Sun)", "2.2.3",
                    r"$\mathbf y^\star=\Pi_{\mathcal P}(\mathbf u),\quad \mathcal I=\{i:A_i\mathbf y^\star=b_i\}$<br>"
                    r"$C=\begin{bmatrix}A_{\mathcal I}\\E\end{bmatrix},\quad G_{\rm HS}=I-C^\top(CC^\top)^\dagger C$<br>"
                    r"$\bar{\mathbf u}=G_{\rm HS}^{\top}\bar{\mathbf y}$",
                    "A selection from the conservative Jacobian of the exact projection, including where the classical derivative does not exist. It is a backward rule, not a forward feasibility guarantee.",
                    r"Fixed nonempty $\mathcal P=\{\mathbf y:A\mathbf y\le b,\ E\mathbf y=f\}$, full row rank $E$, and the exact active set. Redundant active inequalities are allowed. Under LICQ, the HS-Jacobian set equals the B-subdifferential.",
                    _formula_ref("Yang, Gu and Yuan", "https://arxiv.org/html/2605.11526v1#S2", "Eq. 6, Thms. 1-2"),
                ),
                Formula(
                    "one-step-differentiation", "One-step approximation", "2.2.3",
                    r"$\widetilde{G}_J = B_{J-1}$",
                    r"Derivative of the last update with $\mathbf{s}_{J-1}$ held fixed.",
                    r"Drops $A_{J-1}G_{J-1}$. The last update needs direct input dependence for a nonzero derivative, which can still vanish at the evaluation point.",
                    _formula_ref("Bolte et al.", one_step_paper, "Eq. 4; step-dependent notation"),
                ),
            ],
        ),
    ]

    particle_weight_update = (
        r"$\omega_{k+1}=\begin{cases}"
        r"\omega_k G_{k+1}&\text{without resampling}\\"
        r"G_{k+1}&\text{after resampling}\end{cases}$"
    )
    continuous: list[FormulaGroup] = [
        (
            "final-sample", "Feasible output maps",
            r"A direct generator maps a latent draw to a complete candidate. A feasibility map controls where the sample can lie;"
            r" the coordinate law and the map's volume change control how often regions are sampled.",
            [
                Formula(
                    "direct-output-pushforward", "Direct sample map and returned law", "3.1",
                    r"$\mathbf Z\sim p_Z,\quad \widetilde{\mathbf X}_T=G_\theta(\mathbf Z,\mathbf c)$<br>"
                    r"$\mathbf X_T=\mathcal E_{\mathbf c}(\widetilde{\mathbf X}_T)$<br>"
                    r"$p_{\mathrm{out}}=(\mathcal E_{\mathbf c}\circ G_{\theta,\mathbf c})_\# p_Z$",
                    "Feasibility concerns the image of the complete returned map. Its pushforward law is not generally the base law conditioned on feasibility.",
                    r"The maps must be measurable. The complete map must take $p_Z$-almost every latent draw to the feasible set; include decoder noise in $\mathbf Z$ if used.",
                    "Survey §5.1 (direct generation; composition in pushforward notation)",
                ),
                Formula(
                    "direct-feasible-decoding", "Direct feasible decoding (PMosFM)", "3.1",
                    r"$\mathbf{r}_0\sim p_0(\cdot\mid\mathbf{c})$<br>"
                    r"$\mathbf u_T=T_\theta^{0,1}(\mathbf r_0,\mathbf c),\quad"
                    r"\mathbf x_T=\Psi_{\mathbf c}(\mathbf u_T)$",
                    r"The decoded sample satisfies the constraints encoded by $\Psi_{\mathbf{c}}$. Its law is induced by the transport and decoder, not by conditioning an ambient sampler.",
                    "The endpoint lies in the valid coordinate domain, and the decoder enforces the modeled constraints there. A numerical decoder can leave a residual.",
                    _formula_ref("PMosFM", "https://arxiv.org/html/2609.40287v1#S3", "Alg. 1, lines 15–17; adapted notation"),
                ),
                Formula(
                    "feasible-coordinates", "Feasible coordinates", "3.3.3",
                    r"$\mathbf{u}_T \sim q_\theta(\cdot\mid\mathbf{c})\ \text{on }\mathcal{U}_{\mathbf{c}},$<br>"
                    r"$\mathbf{x}_T = \Psi_{\mathbf{c}}(\mathbf{u}_T),\quad \Psi_{\mathbf{c}}(\mathcal{U}_{\mathbf{c}}) \subseteq \mathcal{K}_{\mathbf{c}}$",
                    r"The mapped final sample $\mathbf{x}_T$ is feasible. The reference coordinates need not belong to the feasible set.",
                    r"The map sends the sampled domain into $\mathcal{K}_{\mathbf{c}}$. Mirror diffusion uses $\Psi_{\mathbf{c}}=\nabla\varphi^*$.",
                    _formula_ref("Mirror Diffusion Models", "https://proceedings.neurips.cc/paper_files/paper/2023/file/85f5c7372625d1e0df0e3996f85062d6-Paper-Conference.pdf#page=5", "Eqs. 6–8; survey schematic"),
                ),
                Formula(
                    "coordinate-density", "Density after a feasible coordinate map", "3.3.3",
                    r"$p_{\mathrm{out}}(\Psi_{\mathbf c}(\mathbf u)\mid\mathbf c)"
                    r"=\dfrac{q_\theta(\mathbf u\mid\mathbf c)}{|\det D\Psi_{\mathbf c}(\mathbf u)|}$",
                    "Computes the density of the mapped distribution, not a conditional ambient density. Local volume expansion reduces density at the image of a coordinate.",
                    r"A continuously differentiable bijection between equal-dimensional Euclidean domains with nonsingular Jacobian. Both densities here are relative to Lebesgue measure; lower-dimensional targets need a different volume element.",
                    "Survey §5.3.3 (change of variables)",
                ),
                Formula(
                    "joint-balance-projection", "Joint projection of flows and leaks", "3.3.3",
                    r"$C=[A\ B],\quad\mathbf r=A\mathbf w+B\boldsymbol\ell$<br>"
                    r"$\binom{\mathbf f}{\boldsymbol\ell'}=\binom{\mathbf w}{\boldsymbol\ell}-C^\dagger\mathbf r$<br>"
                    r"$\operatorname{Cov}(\boldsymbol\ell')=I-B^\top(CC^\top)^{-1}B$",
                    r"Adjusting both blocks balances the network, $A\mathbf f+B\boldsymbol\ell'=\mathbf0$, but can reduce the variance of the sampled leaks.",
                    r"Use scaled network variables with $A$ of full row rank. Balance holds for any input. The initial covariance assumes independent standard Gaussian flows $\mathbf w$ and leaks $\boldsymbol\ell$.",
                    _formula_ref("DeConFlow", "https://arxiv.org/html/2612.27854v1#S3.SS2", "Eqs. 4–6, joint projection"),
                ),
                Formula(
                    "deconflow", "Preserving the sampled leaks (DeConFlow)", "3.3.3",
                    r"$\mathbf r=A\mathbf w+B\boldsymbol\ell$<br>"
                    r"$\mathbf f=\mathbf w-A^\dagger\mathbf r,\quad \boldsymbol\ell'=\boldsymbol\ell$<br>"
                    r"$\operatorname{Cov}(\boldsymbol\ell')=I$",
                    r"Only the flows absorb the imbalance. The term $(I-A^\dagger A)\mathbf w$ redistributes flow, while $-A^\dagger B\boldsymbol\ell$ supplies the leaks.",
                    r"If $A$ has full row rank, the output satisfies $A\mathbf f+B\boldsymbol\ell'=\mathbf0$ for any input. The initial covariance shown is for standard Gaussian leaks.",
                    _formula_ref("DeConFlow", "https://arxiv.org/html/2612.27854v1#S3.SS2", "Eqs. 4–6, decoupled map"),
                ),
            ],
        ),
        (
            "terminal-repair", "Final-sample repair and filtering",
            r"Use the same complete proposal law $p_\theta(\cdot\mid\mathbf c)$ and target set $\mathcal K_{\mathbf c}$."
            r" Projection moves samples; rejection keeps accepted samples and renormalizes the law."
            r" For a uniform draw on $[-1,1]$ with target $[0,1]$, projection puts half its mass at zero, while rejection returns a uniform draw on $[0,1]$.",
            [
                Formula(
                    "final-output-projection", "Final Euclidean projection", "3.3.4.restriction",
                    r"$\widetilde{\mathbf X}_T\sim p_\theta(\cdot\mid\mathbf{c})$<br>"
                    r"$\mathbf{X}_T=\Pi_{\mathcal K_{\mathbf{c}}}(\widetilde{\mathbf X}_T)$",
                    "The returned sample is feasible. Its law is the pushforward under the projection, which can accumulate mass at the boundary rather than preserve the conditional law.",
                    "Use a nonempty closed set and an exact projection with a measurable selection if there are ties. For a numerical projection, check the returned residual.",
                    _formula_ref("Projected Diffusion Models", "https://arxiv.org/html/2402.03559v3#S6", "Post+ baseline; survey schematic"),
                ),
                Formula(
                    "full-output-rejection", "Whole-output rejection", "",
                    r"$\widetilde{\mathbf X}_T^{(j)}\stackrel{\mathrm{iid}}{\sim}p_\theta(\cdot\mid\mathbf{c})$<br>"
                    r"$J=\min\{j:\widetilde{\mathbf X}_T^{(j)}\in\mathcal K_{\mathbf{c}}\},"
                    r"\qquad \mathbf{X}_T=\widetilde{\mathbf X}_T^{(J)}$",
                    r"The accepted output has the base law conditioned on $\widetilde{\mathbf X}_T\in\mathcal K_{\mathbf c}$."
                    r" This applies to full continuous samples or completed discrete sequences.",
                    "Feasibility must be checked exactly and have positive base probability. A fixed trial cap can return no sample; returning a rejected proposal breaks the guarantee.",
                    _formula_ref("Grammar-Aligned Decoding", "https://arxiv.org/html/2405.21047v4#S2", "§2, exact rejection; generalized to complete draws"),
                ),
                Formula(
                    "first-hitting-diffusion", "First-hitting diffusion", "3.3.4.guidance",
                    r"$\tau_{\mathcal K}=\inf\{t\ge0:\mathbf Z_t\in\mathcal K_{\mathbf c}\}$<br>"
                    r"$\mathbf X=\mathbf Z_{\tau_{\mathcal K}}$",
                    "Returns a feasible hit location. This is a learned exit law at a random stopping time, not a fixed-time conditional distribution; pre-hit states need not be feasible.",
                    r"Use a process absorbed on $\mathcal K_{\mathbf c}$ with a finite hit almost surely and a numerical rule that returns a valid hit. A finite simulation that never hits cannot return a valid sample by this rule.",
                    _formula_ref("First Hitting Diffusion Models", "https://proceedings.neurips.cc/paper_files/paper/2022/file/ae87d80f5a0f3ee5c5643448f9599d1b-Paper-Conference.pdf#page=2", "§2.1, Eq. 14, Alg. 1"),
                ),
            ],
        ),
        (
            "endpoint-correction", "Clean endpoint estimates and terminal control",
            r"ECI interpolates from the starting noise. HardFlow and DiRecT solve for a feasible endpoint and transfer its displacement to the proposal."
            r" Write $\widehat{\mathbf x}_{T\mid k+1}$ for the clean estimate from $\widetilde{\mathbf x}_{k+1}$ and $\alpha$ for the clean coefficient at $t_{k+1}$."
            r" MintFlow changes an earlier state and lets the original flow carry that change to the endpoint.",
            [
                Formula(
                    "clean-endpoint-recovery", "Recover a feasible clean estimate", "3.3.4.restriction",
                    r"$\widehat{\mathbf x}_{T\mid k}=D_\theta(\mathbf x_k,t_k,\mathbf c)$<br>"
                    r"$\mathbf x^{\mathrm{corr}}_{T\mid k}\in\arg\min_{\mathbf y\in\mathcal K_{\mathbf c}}d(\mathbf y,\widehat{\mathbf x}_{T\mid k})$",
                    "An exact solution is a feasible clean estimate. How it affects the next state and the returned sample depends on the update that uses it.",
                    r"The minimizer must exist. The choice of $d$ determines which feasible estimates are preferred. For a numerical solve, check the residual of the estimate it returns.",
                    "Survey §5.3.4 (clean-endpoint recovery, not a sampler update)",
                ),
                Formula(
                    "eci", "Terminal correction (ECI, fixed initial noise)", "3.3.4.restriction",
                    r"$\widehat{\mathbf{x}}_{T\mid k} = \mathbf{x}_k + (T - t_k)\mathbf{v}_k,$<br>"
                    r"$\mathbf{x}_{T\mid k}^{\mathrm{corr}} = C_{\mathbf c}(\widehat{\mathbf{x}}_{T\mid k})$<br>"
                    r"$\mathbf{x}_{k+1} = (1 - a)\mathbf{x}_0 + a\,\mathbf{x}_{T\mid k}^{\mathrm{corr}},\qquad a = t_{k+1}/T$",
                    "The final sample is feasible. Intermediate interpolants need not be.",
                    r"$C_{\mathbf c}$ must return a feasible endpoint; exact Euclidean projection is one choice."
                    r" The last step must have $a=1$, and $\mathbf v_k$ is the base velocity at $(\mathbf x_k,t_k)$.",
                    _formula_ref("Cheng et al.", "https://arxiv.org/html/2412.01786v2#S3.SS2", "Alg. 2 and §3.3; fixed-noise case"),
                ),
                Formula(
                    "hardflow-terminal-control", "Euler proposal (HardFlow)", "3.3.4.restriction",
                    r"$\rho=\lambda_{\rm oc}$<br>"
                    r"$\mathbf y^\star\in\arg\min_{\mathbf y\in\mathcal K_{\mathbf c}}"
                    r"\big[C(\mathbf y)+\tfrac{\rho\alpha^2}{2\Delta t_k}\|\mathbf y-\widehat{\mathbf x}_{T\mid k+1}\|_2^2\big]$<br>"
                    r"$\mathbf x_{k+1}=\widetilde{\mathbf x}_{k+1}+\alpha(\mathbf y^\star-\widehat{\mathbf x}_{T\mid k+1})$",
                    r"The control weight $\lambda_{\rm oc}$ penalizes displacement from the clean estimate. At the last step $\mathbf x_N=\mathbf y^\star$, so the final solve determines feasibility.",
                    r"Use the deterministic Euler proposal, $\alpha\dot\beta-\dot\alpha\beta\ne0$ at evaluation times and terminal coefficients $(\alpha(T),\beta(T))=(1,0)$.",
                    _formula_ref("HardFlow", "https://arxiv.org/html/2511.08425v3#S5", "Eqs. 9–11, Alg. 1, Prop. 1"),
                ),
                Formula(
                    "direct-terminal-solve", "Diffusion proposal (DiRecT)", "3.3.4.restriction",
                    r"$\rho=1/(\lambda g^2)$<br>"
                    r"$\mathbf y^\star\in\arg\min_{\mathbf y\in\mathcal K_{\mathbf c}}"
                    r"\big[C(\mathbf y)+\tfrac{\rho\alpha^2}{2\Delta t_k}\|\mathbf y-\widehat{\mathbf x}_{T\mid k+1}\|_2^2\big]$<br>"
                    r"$\mathbf x_{k+1}=\widetilde{\mathbf x}_{k+1}+\alpha(\mathbf y^\star-\widehat{\mathbf x}_{T\mid k+1})$",
                    r"A larger step variance $g^2\Delta t_k$ reduces the displacement penalty. At the last step the sampler returns the constrained solution $\mathbf y^\star$ directly.",
                    r"Divide the original cost by its weight $\lambda>0$. Evaluate the diffusion coefficient $g$ at the start of the step and require $g^2\Delta t_k>0$.",
                    _formula_ref("DiRecT", "https://arxiv.org/html/2606.15359v1#alg1", "Alg. 1, Eq. 10, Prop. 1"),
                ),
                Formula(
                    "mintflow-intervention", "Minimum-norm state intervention (MintFlow)", "3.3.4.restriction",
                    r"$\mathbf x^{\rm base}_{T\mid k}=\mathcal F_{T,t_k}(\mathbf x_k)$<br>"
                    r"$A_k=D H(\mathbf x^{\rm base}_{T\mid k})\,D\mathcal F_{T,t_k}(\mathbf x_k)$<br>"
                    r"$\boldsymbol\delta_k^\star=-A_k^\dagger H(\mathbf x^{\rm base}_{T\mid k})$<br>"
                    r"$\mathbf x_T^{\mathrm{corr}}=\mathcal F_{T,t_k}(\mathbf x_k+\boldsymbol\delta_k^\star)$",
                    r"With full row rank of $A_k$, this is the minimum-norm correction for the linearized equality. MintFlow then integrates the original flow from the corrected state.",
                    r"Compute $A_k$ through the unchanged flow. If $H\circ\mathcal F_{T,t_k}$ has bounded second derivative along the correction segment, the terminal residual is $O(\|\boldsymbol\delta_k^\star\|_2^2)$ under that rank condition. Check the final endpoint.",
                    _formula_ref("MintFlow", "https://arxiv.org/html/2610.02260v2#S3.SS2", "Eqs. 4–7, Thm. A.1"),
                ),
                Formula(
                    "lagrangian-dual-flow", "Lagrangian dual flow (terminal limit)", "3.3.4.guidance",
                    r"$\dot{\mathbf x}_t=\mathbf v_\theta(\mathbf x_t,t)"
                    r"-Dg(\mathbf x_t)^\top[\boldsymbol\lambda_t+\mu g(\mathbf x_t)]$<br>"
                    r"$\dot{\boldsymbol\lambda}_t=g(\mathbf x_t)/(1-t)^2,"
                    r"\qquad \boldsymbol\lambda_0=\mathbf 0$",
                    r"The equality residual $g(\mathbf x_t)$ tends to zero as $t\uparrow1$ for the ideal flow. This is not a finite-step guarantee like a successful terminal solve.",
                    r"$\mu>0$; Theorem 1 assumes smoothness, bounded drift, a compact primal trajectory, and a uniformly full-row-rank Jacobian with sufficiently small Gram-matrix variation."
                    r" Check the residual after regularized numerical integration.",
                    _formula_ref("Lagrangian Dual Flows", "https://arxiv.org/html/2607.04513v2#S4", "Eqs. 5a–b, Thm. 1"),
                ),
            ],
        ),
        (
            "sampling-states", "Intermediate sampling states",
            'On a fixed affine set, <a href="#compare-velocity">projecting the state or its velocity</a> gives the same Euler step from a feasible point. '
            'On a curved surface a straight tangent step can leave the surface, so the choice of update matters.',
            [
                Formula(
                    "state-projection", "State projection", "3.3.4.restriction",
                    r"$\mathbf{x}_{k+1} = \Pi_{\mathcal{K}_{\mathbf{c}}}(\widetilde{\mathbf{x}}_{k+1})$",
                    "Every projected state is feasible. The sampler continues from that state, not the raw proposal.",
                    r"Exact projection onto a nonempty closed feasible set at each update. The paper's initial Gaussian draw is not covered by this guarantee.",
                    _formula_ref("Projected Diffusion Models", "https://arxiv.org/html/2402.03559v3#S4.SS2", "Eqs. 7–8, Alg. 1; survey notation"),
                ),
                Formula(
                    "affine-velocity-projection", "Null-space velocity (PerFlow)", "3.3.2.2",
                    r"$\mathcal K_{\mathbf c}=\{\mathbf x:A\mathbf x=\mathbf b_{\mathbf c}\}$<br>"
                    r"$\mathbf v_k=(I-A^\dagger A)\widetilde{\mathbf v}_k$<br>"
                    r"$\mathbf x_{k+1}=\mathbf x_k+\Delta t_k\,\mathbf v_k$",
                    r"Since $A\mathbf v_k=\mathbf0$, the Euler step preserves the equalities. It gives the same state as projecting the full Euler proposal onto $\mathcal K_{\mathbf c}$.",
                    r"Start feasible and keep the affine constraints fixed. The equivalence uses Euclidean projection and need not hold on a curved manifold.",
                    _formula_ref("PerFlow", "https://ijcai.org/proceedings/2026/630", "§3.5, Eq. 14, Thm. 1, affine Euler form"),
                ),
                Formula(
                    "masked-observation-velocity", "Fixed observations by velocity masking", "3.3.2.2",
                    r"$\mathbf m\odot\mathbf x_0=\mathbf y$<br>"
                    r"$\mathbf v_k=(\mathbf1-\mathbf m)\odot\widetilde{\mathbf v}_k$<br>"
                    r"$\mathbf x_{k+1}=\mathbf x_k+\Delta t_k\,\mathbf v_k$",
                    r"When $A$ selects observed coordinates, the null-space projection simply zeros their velocities. Only missing traces evolve.",
                    r"The binary mask $\mathbf m$ marks observations. Set unobserved entries of $\mathbf y$ to zero and mask every velocity evaluation.",
                    _formula_ref("Wang et al.", "https://arxiv.org/pdf/2612.28541#page=6", "Eqs. 10–12, Euler step"),
                ),
                Formula(
                    "chance-flow-state-projection", "Noise-level chance projection (CCFM)", "3.3.4.restriction",
                    r"$s=t/T,\quad\mathbf Z_0\sim\mu_0,\quad\mathbf y=(\mathbf x-(1-s)\mathbf Z_0)/s$<br>"
                    r"$\mathcal K_t^{\rm cc}=\{\mathbf x:\Pr_{\mathbf Z_0}[\mathbf g(\mathbf y)\le\mathbf 0]\ge a_t\}$<br>"
                    r"$\mathbf x_{k+1}=\Pi_{\mathcal K_{t_{k+1}}^{\rm cc}}(\widetilde{\mathbf x}_{k+1})$",
                    r"The probability is over an auxiliary prior draw, not the sampler's success rate. At $s=1$, $\mathbf y=\mathbf x$, so any $a_T>0$ recovers the original set and exact final projection gives a feasible sample.",
                    r"Use $0<s\le1$ and $0<a_t\le1$. A high threshold can empty the intermediate set. Require a well-defined projection at every step and check approximate returns.",
                    _formula_ref("CCFM", "https://arxiv.org/html/2509.25157v2#S4.SS1", "Eqs. 6–8, Cor. 4.3"),
                ),
                Formula(
                    "casal-split-langevin", "Split projected Langevin (CASAL)", "3.3.4.restriction",
                    r"$\mathbf x^+=\mathbf x-\tau\,[\nabla f(\mathbf x)"
                    r"+\rho(\mathbf x-\mathbf z+\boldsymbol\mu)]+\sqrt{2\tau}\,\boldsymbol\xi$<br>"
                    r"$\mathbf z^+=\Pi_{\mathcal K_{\mathbf c}}(\mathbf z-\tau\rho(\mathbf z-\mathbf x^+-\boldsymbol\mu))$<br>"
                    r"$\boldsymbol\mu^+=\boldsymbol\mu+(\tau/\rho)(\mathbf x^+-\mathbf z^+)$",
                    r"Returns the projected state $\mathbf z_N$, not the exploratory state $\mathbf x_N$. Feasibility of the returned state does not certify its finite-run sampling law.",
                    r"$f$ is the sampling potential, $\boldsymbol\xi$ is standard Gaussian noise, $\tau,\rho>0$, and the projection is exact. The projected initial $\mathbf z_0$ is feasible.",
                    _formula_ref("CASAL", "https://arxiv.org/html/2505.18017v4#S3.SS2", "Eqs. 3.6a–c, Alg. 1"),
                ),
                Formula(
                    "boundary-reflection", "Boundary reflection", "3.3.2.1",
                    r"$\mathrm{d}\mathbf{x}_t = \mathbf{v}_\theta\,\mathrm{d}t + \sigma(t)\,\mathrm{d}\mathbf{w}_t + \mathbf{n}_{\mathbf{c}}(\mathbf{x}_t)\,\mathrm{d}L_t$",
                    "The reflected continuous path stays feasible. This is not a guarantee for an arbitrary discretization.",
                    r"Feasible start and well-defined reflected dynamics with inward unit normal $\mathbf{n}_{\mathbf{c}}$; local time $L_t$ grows only on the boundary.",
                    _formula_ref("Reflected Diffusion Models", "https://proceedings.mlr.press/v202/lou23a/lou23a.pdf#page=3", "Eqs. 10, 12"),
                ),
                Formula(
                    "intrinsic-tangent-flow", "Intrinsic tangent flow (Riemannian Flow Matching)", "3.3.2.2",
                    r"$\mathbf x_0\in\mathcal K_{\mathbf c}$<br>"
                    r"$\dot{\mathbf x}_t=\mathbf v_\theta^{\mathrm{geo}}(\mathbf x_t,t,\mathbf c)"
                    r"\in T_{\mathbf x_t}\mathcal K_{\mathbf c}$",
                    "The exact trajectory stays on the manifold. In contrast to boundary reflection it needs a tangent field, not a boundary local-time term.",
                    "Use a smooth boundaryless manifold and a tangent field with a solution through the final time. An ambient Euler step need not stay on a curved manifold; use a geometric update for discrete states.",
                    _formula_ref("Chen and Lipman", "https://proceedings.iclr.cc/paper_files/paper/2024/file/d1f9936d3be6997ffffab692977eebe6-Paper-Conference.pdf#page=2", "§2, Eq. 1; sampling ODE"),
                ),
                Formula(
                    "manifold-step", "Manifold step", "3.3.2.2",
                    r"$\mathbf{x}_{k+1} = \operatorname{Exp}_{\mathbf{x}_k}\bigl(\Delta t_k\,\mathbf{v}_k + \sigma_k\sqrt{\Delta t_k}\,\boldsymbol{\xi}_k\bigr)$<br>"
                    r"$\mathbf{v}_k, \boldsymbol{\xi}_k \in T_{\mathbf{x}_k}\mathcal{K}_{\mathbf{c}},\qquad \Delta t_k = t_{k+1} - t_k$",
                    "Each sampled state stays on the manifold.",
                    r"Geodesically complete manifold, feasible start, tangent drift and standard tangent Gaussian $\boldsymbol\xi_k$, and exact exponential map."
                    r" On-manifold updates do not certify the exact diffusion law.",
                    _formula_ref("Riemannian Score-Based Generative Modelling", "https://proceedings.neurips.cc/paper_files/paper/2022/file/105112d52254f86d5854f3da734a52b4-Paper-Conference.pdf#page=4", "Alg. 1, scalar-noise form"),
                ),
                Formula(
                    "landing-diffusion", "Landing drift for constrained diffusion", "3.3.2.2",
                    r"$A(\mathbf x)=D J(\mathbf x),\qquad G=A A^\top$<br>"
                    r"$b_{\mathrm{land}}=-\alpha\,\sigma(t)^2 A^\top G^\dagger J(\mathbf x)$<br>"
                    r"$A b_{\mathrm{land}}=-\alpha\,\sigma(t)^2 G G^\dagger J(\mathbf x)$",
                    r"The full continuous process preserves feasibility from a feasible start under the paper's assumptions. The displayed normal drift is not the full SDE or a discrete guarantee.",
                    r"$J$ stacks equality and shifted active-inequality residuals. The target identity $\mathrm dJ=-\alpha\sigma(t)^2J\,\mathrm dt$ uses the full SDE and a compatible residual $J\in\operatorname{range}(G)$ on the active stratum.",
                    _formula_ref("Landing diffusion", "https://arxiv.org/html/2604.17838v2#S4.SS1", "Lemma 1, Prop. 1; normal term and its residual action"),
                ),
                Formula(
                    "constricting-barrier", "Constricting barrier filtering", "3.3.4.restriction",
                    r"$b_t(\mathbf x)=b(\mathbf x)+e_t,\quad e_t\downarrow e_T=0$<br>"
                    r"$\mathbf x_{k+1}=\widetilde{\mathbf x}_{k+1}+\Delta t_k\,\mathbf u_k$<br>"
                    r"$b_{t_{k+1}}(\mathbf x_{k+1})\ge(1-\kappa\Delta t_k)b_{t_k}(\mathbf x_k)$",
                    r"Each state stays inside its time-dependent tube. Only the final state must satisfy the original constraint $b(\mathbf x_N)\ge0$.",
                    r"Start with $b_0(\mathbf x_0)\ge0$ and use $0\le\kappa\Delta t_k\le1$. Choose the control after observing the step noise. Check the nonlinear inequality at every step; the linearized QP alone is insufficient.",
                    _formula_ref("Gadginmath et al.", "https://arxiv.org/html/2602.21429v3#S4.SS2", "Eqs. 11–12, Thm. 4.2, §4.3; increasing time as in survey Appendix B"),
                ),
            ],
        ),
        (
            "boundary-step-comparison", "Rejecting an endpoint or reflecting at a collision",
            r"Both boundary rules start at $\mathbf x_k\in G$ and consider the displacement $h\mathbf w_k$."
            " Metropolis tests its endpoint; specular transport handles a collision along the path. Their underlying dynamics are different.",
            [
                Formula(
                    "metropolis-boundary-step", "Endpoint rejection (Metropolis noising)", "3.3.2.1",
                    r"$\widetilde{\mathbf x}_{k+1}=\mathbf x_k+h\mathbf w_k$<br>"
                    r"$\mathbf x_{k+1}=\begin{cases}\widetilde{\mathbf x}_{k+1},&\widetilde{\mathbf x}_{k+1}\in G\\"
                    r"\mathbf x_k,&\text{otherwise}\end{cases}$",
                    "Every noising grid state stays in the domain. In a nonconvex domain, an accepted chord can still leave it between grid points.",
                    r"Start feasible, test membership exactly, and use $\mathbf w_k=\boldsymbol\xi_k/\sqrt h$ with standard Gaussian noise in the Euclidean case."
                    r" On the paper's bounded smooth domain, the noising process converges weakly to reflected Brownian motion as $h\to0$. This limit does not certify the finite-step reverse sampler.",
                    _formula_ref("Fishman et al.", "https://arxiv.org/html/2307.05439v2#S3.SS2", "Alg. 1, §3.2, Thm. 2"),
                ),
                Formula(
                    "specular-boundary-step", "Collision reflection (confined Langevin)", "3.3.2.1",
                    r"$\mathbf x_b=\mathbf x_k+\tau\mathbf w_k$<br>"
                    r"$\mathbf w_k^+=\mathbf w_k-2(\mathbf n^\top\mathbf w_k)\mathbf n$<br>"
                    r"$\mathbf x_{k+1}=\mathbf x_b+(h-\tau)\mathbf w_k^+$",
                    "Exact specular dynamics confine the position path, not the velocity. With one correctly located collision and no later exit, the step confines the full transport segment.",
                    r"$\mathbf w_k$ is signed transport velocity, $\tau$ is the first transverse hit, and $\mathbf n$ is the outward unit normal there."
                    " A nonconvex crossing can be missed by an endpoint-only check; handle additional hits separately. Feasibility does not certify the generated law.",
                    _formula_ref("Nordenhög and Sharma", "https://arxiv.org/html/2510.23985v1#S3.SS1", "§3.1 collision step")
                    + _formula_ref("Continuous dynamics", "https://arxiv.org/html/2510.23985v1#S2.SS2", "Eqs. 2.8–2.9, 2.13–2.14"),
                ),
            ],
        ),
        (
            "ray-safeguard-comparison", "Step lengths along a ray",
            r"From a feasible $\mathbf x_k$, move along $\mathbf z_k(s)=\mathbf x_k+s\mathbf d_k$ with unit direction $\mathbf d_k$."
            r" For a polytope $A\mathbf x\le\mathbf b$ with rows $\mathbf a_i^\top$, the distance to the boundary is"
            r" $R_k=\min_{i:\mathbf a_i^\top\mathbf d_k>0}(b_i-\mathbf a_i^\top\mathbf x_k)/(\mathbf a_i^\top\mathbf d_k)$."
            r" With only a membership test, the sampler must search the ray.",
            [
                Formula(
                    "polyflow", "Learned fraction of the ray (PolyFlow)", "3.3.3",
                    r"$s_k=\alpha_k R_k,\quad 0\le\alpha_k\le1$<br>"
                    r"$\mathbf x_{k+1}=\mathbf z_k(s_k)$",
                    r"The network predicts a direction and a fraction of the available distance. The full segment stays feasible by convexity.",
                    r"Start in the polytope and use its exact boundary distance $R_k$ along the predicted direction.",
                    _formula_ref("PolyFlow", "https://arxiv.org/html/2606.13400v1#S4.SS3", "Eq. 13, Alg. 2, unit direction"),
                ),
                Formula(
                    "actsafeguard-step", "Clipped proposal (ActSafeGuard)", "3.3.4.restriction",
                    r"$L_k\mathbf d_k=\mathbf v_\phi/N$<br>"
                    r"$s_k=\min\{L_k,R_k\}$<br>"
                    r"$\mathbf x_{k+1}=\mathbf z_k(s_k)$",
                    r"Feasible proposals pass through unchanged. A longer proposal stops at the boundary, keeping the full segment in the polytope.",
                    r"Use a feasible start and the exact ray bound for the constrained dimensions. A zero proposal leaves the state unchanged.",
                    _formula_ref("ActSafeGuard", "https://arxiv.org/html/2609.11697v1#Sx4.SSx2", "Eqs. 5–9, Prop. 1"),
                ),
                Formula(
                    "binary-oracle-ray-step", "Checked step (binary oracle)", "3.3.4.restriction",
                    r"$s_k^\star=\sup\{s\in[0,L_k]:O(\mathbf z_k(a))=1\ \forall a\in[0,s]\}$<br>"
                    r"$\mathbf x_{k+1}=\mathbf z_k(\widehat s_k),\quad O(\mathbf x_{k+1})=1$",
                    r"The ideal step ends at the first exit or the proposed length $L_k$. A finite scan can miss an infeasible interval between checked points.",
                    r"Use a correct oracle $O$. Bisect the first detected feasible–infeasible bracket and return a checked point or keep $\mathbf x_k$.",
                    _formula_ref("Ma et al.", "https://arxiv.org/html/2610.40075v1#S3", "Eqs. 4–5, Apps. B and D.1"),
                ),
            ],
        ),
        (
            "final-distribution", "Conditional and weighted distributions",
            'Two samplers can return feasible points with different frequencies. For a positive-probability event, '
            '<a href="#formula-full-output-rejection">whole-output rejection</a> gives a reference conditional law. '
            'An equality on a surface of zero probability requires a model of how the observations arise.',
            [
                Formula(
                    "affine-conditional-gaussian", "Gaussian conditioning on affine equalities", "3.3.4.restriction",
                    r"$\mathbf{z}\sim\mathcal{N}(\boldsymbol{\mu},\Sigma)$<br>"
                    r"$\mathbf{x}=\mathbf{z}+\Sigma A^\top(A\Sigma A^\top)^{-1}(\mathbf{b}-A\mathbf{z})$",
                    r"The sample satisfies $A\mathbf{x}=\mathbf{b}$ and follows the conditional Gaussian on that affine set. Ordinary Euclidean projection need not preserve this law.",
                    r"Full row rank for $A$ and $\Sigma\succ0$. Applies to the Gaussian variable being constrained, not to an arbitrary decoder's output.",
                    _formula_ref("Li et al.", "https://arxiv.org/html/2502.05416v1#A8.SS1", "Prop. H.1, conditional moments")
                    + _formula_ref("Matheron's rule", "https://www.jmlr.org/papers/volume22/20-1260/20-1260.pdf#page=6", "Thm. 1, equivalent sampler"),
                ),
                Formula(
                    "manifold-conditional-density", "Residual-noise limit on a regular level set", "3.3.2.2",
                    r"$\mathcal M=\{\mathbf x:\mathbf r(\mathbf x)=0\},\quad J=D\mathbf r(\mathbf x)$<br>"
                    r"$p_\delta(\mathbf x)\propto \pi(\mathbf x)\ell(\mathbf x)e^{-\|\mathbf r(\mathbf x)\|^2/(2\delta^2)}$<br>"
                    r"$p^\star(\mathbf x)\propto \dfrac{\pi(\mathbf x)\ell(\mathbf x)}{\sqrt{\det(JJ^\top)}},\quad\mathbf x\in\mathcal M$",
                    r"As $\delta\to0$, the ambient posterior converges weakly to the law with density $p^\star$ relative to surface measure. Restricting the prior times likelihood to the surface without this factor generally gives a different law.",
                    r"$\pi$ is the prior density and $\ell$ the likelihood not already encoded by $\mathbf r$. Use the stated Gaussian residual model, full row rank on $\mathcal M$, and the regularity, integrability, and confinement assumptions in Theorem 1.",
                    _formula_ref("CoCoS", "https://arxiv.org/html/2606.04804v4#S4", "Eq. 1, Thm. 1")
                    + _formula_ref("Lelièvre, Rousset and Stoltz", "https://arxiv.org/pdf/1006.4914#page=11", "Prop. 2.1, Eq. 2.18; coarea disintegration"),
                ),
                Formula(
                    "cocos-acceptance", "Manifold acceptance step (CoCoS)", "3.3.2.2",
                    r"$U=-\log p^\star,\quad \mathbf v\sim\mathcal N(0,s^2P_{T_{\mathbf x}\mathcal M})$<br>"
                    r"$\mathbf v'=P_{T_{\mathbf x'}\mathcal M}(\mathbf x-\mathbf x')$<br>"
                    r"$\log R=U(\mathbf x)-U(\mathbf x')+(\|\mathbf v\|^2-\|\mathbf v'\|^2)/(2s^2)$<br>"
                    r"Accept with probability $\min(1,e^{\log R})$ after the reverse check.",
                    r"The checked transition leaves $p^\star$ invariant. This is not a finite-run sampling guarantee from arbitrary initialization.",
                    r"Start on $\mathcal M$ with $s>0$. Project $\mathbf x+\mathbf v$ along the normal space at $\mathbf x$; reject if either exact projection fails or the reverse move does not return to $\mathbf x$. Convergence requires the paper's additional reachability assumptions.",
                    _formula_ref("CoCoS", "https://arxiv.org/html/2606.04804v4#S5", "Eq. 7, Alg. 1, Thm. 2"),
                ),
                Formula(
                    "endpoint-weighted-law", "Hard-event versus soft-reward weighting", "3.3.4.search",
                    r"$\pi(\mathrm d\mathbf x\mid\mathbf c)=Z^{-1}W_{\mathbf c}(\mathbf x)\,p_\theta(\mathrm d\mathbf x\mid\mathbf c)$<br>"
                    r"$W_{\mathbf c}(\mathbf x)=\mathbf1\{\mathbf x\in\mathcal K_{\mathbf c}\}\quad\text{or}\quad W_{\mathbf c}(\mathbf x)=e^{-\beta V(\mathbf x)}$",
                    "The indicator gives the exact conditional target. A strictly positive reward weight favors lower violations without removing invalid base mass.",
                    r"$Z=\mathbb E_{p_\theta}[W_{\mathbf c}]$ must be finite and positive; the soft case uses finite $V$ and $\beta>0$. This defines a target, not a guarantee about finite particles or a construction for zero-mass events.",
                    "Survey §5.3.4 (weighted endpoint law; hard and soft cases)",
                ),
                Formula(
                    "continuous-doob-guidance", "Doob guidance (continuous diffusion)", "3.3.4.guidance",
                    r"$h_t(\mathbf{x})=\Pr_\theta(\mathbf{X}_T\in\mathcal{K}_{\mathbf{c}}\mid\mathbf{X}_t=\mathbf{x})$<br>"
                    r"$\mathbf v_t^*=\mathbf v_\theta(\mathbf x,t)+\sigma(t)^2\nabla_{\mathbf x}\log h_t$<br>"
                    r"$\mu_0^*(\mathrm d\mathbf x)"
                    r"=\frac{h_0(\mathbf x)\mu_0(\mathrm d\mathbf x)}{\Pr_\theta(\mathbf X_T\in\mathcal K_{\mathbf c})}$",
                    "The exact conditioned diffusion has the base model's final law conditioned on feasibility. Intermediate states need not be feasible.",
                    r"Require a positive event probability, exact dynamics with scalar noise $\sigma(t)$ and a regular Doob transform with $h_t>0$ where evaluated. A learned $h_t$ or an untilted random start generally changes the terminal law.",
                    _formula_ref("Guo et al.", "https://arxiv.org/html/2602.05533v1#S3.SS1", "Eqs. 3.3, 3.6–3.7, Prop. 3.1; normalized initial tilt"),
                ),
                Formula(
                    "twisted-diffusion-weights", "Guided proposal (TDS)", "3.3.4.search",
                    r"$\mathbf x_0\sim\mu_0,\quad\omega_0=\psi_0(\mathbf x_0),\quad\psi_N=W_{\mathbf c}$<br>"
                    r"$\mathbf x'\sim Q_{k+1}(\cdot\mid\mathbf x)$<br>"
                    r"$G_{k+1}=\dfrac{P_{k+1}(\mathbf x'\mid\mathbf x)}{Q_{k+1}(\mathbf x'\mid\mathbf x)}"
                    r"\dfrac{\psi_{k+1}(\mathbf x')}{\psi_k(\mathbf x)}$<br>"
                    + particle_weight_update,
                    r"The Twisted Diffusion Sampler guides $Q$ with $\nabla\log\psi_k$. The first ratio corrects for changing the base transition $P$. The second telescopes to the terminal weight after including $\omega_0$.",
                    r"With proposal coverage, exact ratios, a positive normalizer and the paper's regularity conditions, the weighted population converges to the target as its size grows.",
                    _formula_ref("Wu et al.", "https://proceedings.neurips.cc/paper_files/paper/2023/file/63e8bc7bbf1cfea36d1d1b6538aecce5-Paper-Conference.pdf#page=4", "Alg. 1, Eq. 11, Thm. 1"),
                ),
                Formula(
                    "feynman-kac-steering", "Reward differences (Feynman–Kac steering)", "3.3.4.search",
                    r"$Q=P,\quad\psi_0=1,\quad\psi_k=e^{\lambda r_k(\mathbf x_k)}$<br>"
                    r"$G_{k+1}=e^{\lambda(r_{k+1}-r_k)}$<br>"
                    r"$\psi_N=e^{\lambda r(\mathbf x_N)}$",
                    r"With the base proposal the transition ratio is one. Reward increments favor improving trajectories during resampling. Finite rewards leave positive weight on infeasible outputs.",
                    r"Use the difference potential with $r_0=0$, estimates $r_k$ of the final reward, $r_N=r$ and a finite normalizer. The target is proportional to $p_\theta e^{\lambda r}$.",
                    _formula_ref("FK Steering", "https://arxiv.org/html/2501.06848v5#S3.SS3", "§3.3, difference potential, Alg. 1"),
                    code="https://github.com/zacharyhorvitz/FK-Diffusion-Steering",
                ),
                Formula(
                    "ua-smc", "From soft margins to a hard test (UA-SMC)", "3.3.4.search",
                    r"$Q=P,\quad\psi_0=1,\quad G_{k+1}=\psi_{k+1}(\mathbf x')/\psi_k(\mathbf x)$<br>"
                    r"$\psi_k=\sigma(\alpha_k m(\widehat{\mathbf x}_{T\mid k})),\quad 0<k<N$<br>"
                    r"$\psi_N=\mathbf1_{\mathcal K_{\mathbf c}}(\mathbf x_N)$",
                    r"As uncertainty falls, increasing $\alpha_k$ sharpens the sigmoid test on the estimated endpoint. Only feasible terminal particles retain positive weight.",
                    r"Use a margin $m$ with $m\ge0$ exactly on the feasible set and test the final sample itself. If all final weights vanish, sampling fails.",
                    _formula_ref("UA-SMC", "https://arxiv.org/html/2612.29660v1#S3", "Alg. 1, increasing sampling time"),
                ),
            ],
        ),
        (
            "generation-training", "Training objectives and population constraints",
            r"A violation loss changes the objective; normal perturbations change the training distribution before a final projection."
            r" Mean and validity-rate bounds constrain statistics of the returned law rather than individual draws.",
            [
                Formula(
                    "terminal-loss-training", "Terminal-loss training", "3.3.1",
                    r"$\theta^\star \in \arg\min_\theta \bigl[\mathcal{L}_{\mathrm{gen}}(\theta) + \eta\,\mathbb{E}[V_{\mathbf{c}}(\mathbf{X}_T)]\bigr]$<br>"
                    r"$\mathbf{X}_T \sim p_\theta(\cdot\mid\mathbf{c}),\qquad \eta \ge 0$",
                    "Shapes the distribution of final samples; a finite penalty does not enforce validity of each sample.",
                    r"Training uses a finite weight $\eta$ on the expected terminal violation $V_{\mathbf{c}}$.",
                    _formula_ref("Survey reference", f"{markdown_url}#3-continuous-diffusion-and-flow-sampling", "generic objective"),
                ),
                Formula(
                    "manifold-normal-perturbations", "Train with normal perturbations, then project", "3.3.1",
                    r"$\mathbf Z\sim\mu,\quad\boldsymbol\epsilon\mid\mathbf Z=\mathbf z"
                    r"\sim\mathcal N(0,\delta^2P_{N_{\mathbf z}\mathcal M})$<br>"
                    r"$p_{\theta,\delta}\approx\operatorname{Law}(\mathbf Z+\boldsymbol\epsilon)$<br>"
                    r"$\widetilde{\mathbf X}\sim p_{\theta,\delta},\quad \mathbf X_T=\Pi_{\mathcal M}(\widetilde{\mathbf X})$",
                    r"Exact final projection returns a point on $\mathcal M$; intermediate states need not lie on it. For an affine $\mathcal M$, projecting the ideal perturbed law recovers $\mu$ exactly.",
                    r"$\mu$ is supported on $\mathcal M$, $\delta>0$, and the noise is normal rather than tangent. Recovery on curved manifolds depends on geometry and noise scale; fitting the perturbed law adds a separate approximation.",
                    _formula_ref("Keegan and Ruthotto", "https://proceedings.mlr.press/v306/keegan26a.html", "Def. 3.1, Alg. 1, Thms. 4.5-4.6"),
                ),
                Formula(
                    "projection-aware-flow-training", "Train on the projected endpoint (CAFM)", "3.3.1",
                    r"$\widehat{\mathbf x}_1=\mathbf x_0+\mathbf v_\theta(\mathbf x_t,t)$<br>"
                    r"$\ell_{\mathrm{FM}}=\|\widehat{\mathbf x}_1-\mathbf x_1\|^2,\quad"
                    r"\ell_{\mathrm{CAFM}}=\|\Pi_{\mathcal K}(\widehat{\mathbf x}_1)-\mathbf x_1\|^2$",
                    "The loss fits the projected estimate rather than penalizing the raw estimate's residual. At inference, feasibility comes from a successful enforcement step, not from the training loss.",
                    r"The paper uses paired source and feasible target draws on a linear interpolant and differentiates through the projection routine. Numerical feasibility is limited by the routine used at inference.",
                    _formula_ref("CAFM", "https://arxiv.org/html/2605.12754v1#S5.SS1", "Eqs. 8a–b; comparison with the FM loss"),
                ),
                Formula(
                    "generation-mean-constraint", "Population-mean constraint", "3.3.1",
                    r"$\min_\theta\;\mathcal L_{\mathrm{gen}}(\theta)$ subject to<br>"
                    r"$\mathbb E[f(\mathbf X_T,\mathbf c)]\le b$",
                    "Constrains a mean under the returned law. Individual draws can exceed the bound; zero mean of a nonnegative violation instead implies zero violation almost surely.",
                    "The expectation must exist and the learned distribution must actually satisfy the bound. A finite empirical estimate is not a population certificate.",
                    "Survey §5.3.1 (generic mean requirement)"
                    + _formula_ref("Gutjahr et al.", "https://arxiv.org/html/2605.30610v1#S3", "Eqs. 5–6; fine-tuning objective"),
                ),
                Formula(
                    "generation-chance-constraint", "Minimum probability of a valid draw", "3.3.1",
                    r"$\min_\theta\;\mathcal L_{\mathrm{gen}}(\theta)$ subject to<br>"
                    r"$\mathbb P\{\mathbf X_T\in\mathcal K_{\mathbf c}\}\ge1-\delta,"
                    r"\qquad 0\le\delta\le 1$",
                    r"Bounds the invalid-draw probability by $\delta$ when the returned law satisfies the constraint. Only $\delta=0$ requires almost-sure validity.",
                    "Specify the validity event for the final output. A calibration or generalization result is needed to transfer finite-sample evidence to the population.",
                    "Survey §5.3.1 (generic validity-rate requirement)"
                    + _formula_ref("Huan et al.", "https://arxiv.org/html/2610.12699v1#S2", "§2, OPT; interior bound"),
                ),
                Formula(
                    "ccfo-validity-rate", "Chance-constrained fine-tuning (CCFO)", "3.3.1",
                    r"$\max_p\{\mathbb E_p[r(\mathbf X)]-\alpha D_{\mathrm{KL}}(p\Vert p_{\mathrm{pre}})\},"
                    r"\quad p(\mathcal K)\ge1-\beta$<br>"
                    r"$\lambda^\star=\alpha\left[\log\frac{(1-\beta)A}{\beta B}\right]_+$<br>"
                    r"$p^\star\propto p_{\mathrm{pre}}\exp((r+\lambda^\star\mathbf 1_{\mathcal K})/\alpha)$",
                    "The ideal tilted law satisfies the validity-rate requirement, not a per-draw certificate. Estimating the multiplier and fitting a model to that law can introduce errors.",
                    r"$A$ and $B$ are the unnormalized $e^{r/\alpha}$-weighted base masses outside and inside $\mathcal K$. Require finite total mass, $B>0$, $\alpha>0$, and $0<\beta<1$. Use zero multiplier when $A=0$.",
                    _formula_ref("CCFO", "https://arxiv.org/html/2612.05770v1#S3", "Eq. 2, Thm. 1, Alg. 1"),
                ),
            ],
        ),
        (
            "soft-generation-methods", "Gradient guidance and candidate selection",
            'Guidance changes a proposed state or its predicted noise. Search ranks candidate states directly. '
            'For methods that retain and reweight several paths, see <a href="#compare-weights">particle weights</a>.',
            [
                Formula(
                    "additive-endpoint-guidance", "Add guidance to a proposed state", "3.3.4.guidance",
                    r"$\mathbf a_k=-J_k^\top\nabla V_{\mathbf c}(\widehat{\mathbf x}_{T\mid k})$<br>"
                    r"$\mathbf x_{k+1}=\mathcal C_{\mathbf c,k}(\widetilde{\mathbf x}_{k+1}+\gamma_k\mathbf a_k)$",
                    "The gradient is evaluated through the clean estimate and shifts the base state proposal. Any hard guarantee comes from a separately justified correction, not the gradient.",
                    r"Use differentiable $D_\theta$ and $V_{\mathbf c}$; $J_k=D_{\mathbf x_k}\widehat{\mathbf x}_{T\mid k}$ is the denoiser Jacobian at the current state. Set $\mathcal C_{\mathbf c,k}=I$ for guidance alone."
                    " This schematic is not the predicted-noise update below.",
                    "Survey §5.3.4 and Appendix B (additive state guidance)",
                ),
                Formula(
                    "gradient-guidance", "Forward Universal Guidance", "3.3.4.guidance",
                    r"$\widehat{\boldsymbol\epsilon}_k=\boldsymbol\epsilon_\theta(\mathbf x_k,t_k)"
                    r"+s(t_k)J_k^\top\nabla V_{\mathbf c}(\widehat{\mathbf x}_{T\mid k})$<br>"
                    r"$\mathbf x_{k+1}=S(\mathbf x_k,\widehat{\boldsymbol\epsilon}_k,t_k)$",
                    "The gradient modifies predicted noise before the sampler step, not the completed state by a fixed additive rule. It does not certify the endpoint.",
                    r"Use a differentiable loss $V_{\mathbf c}$ and denoised estimate with $J_k=D_{\mathbf x_k}\widehat{\mathbf x}_{T\mid k}$. Here $k$ advances along the reverse sampling schedule.",
                    _formula_ref("Universal Guidance", "https://proceedings.iclr.cc/paper_files/paper/2024/file/dfbb3d1807b21dadee735eb75069ada4-Paper-Conference.pdf#page=5", "Eqs. 3, 7 and Alg. 1; forward part"),
                ),
                Formula(
                    "scg", "Candidate selection (SCG)", "3.3.4.search",
                    r"$\mathbf{x}_{k+1}^{(j)} = \Phi_\theta(\mathbf{x}_k, t_k, \mathbf{c}, \boldsymbol{\epsilon}_k^{(j)}),\quad j = 1,\dots,M$<br>"
                    r"$j^\star \in \arg\min_j V_{\mathbf{c}}(\widehat{\mathbf{x}}_{T\mid k+1}^{(j)}),\qquad \mathbf{x}_{k+1} = \mathbf{x}_{k+1}^{(j^\star)}$",
                    "Advances the state whose estimated endpoint scores best, not the estimated endpoint itself. This does not certify the final sample.",
                    r"The DDPM algorithm ranks candidate-specific clean estimates for nonfinal updates and uses the reverse mean alone at the last step. $V_{\mathbf c}$ need not be differentiable.",
                    _formula_ref("SCG", "https://arxiv.org/html/2402.14285v4#S4.SS3", "Eq. 15 and Alg. 1; survey schematic"),
                ),
            ],
        ),
    ]

    discrete: list[FormulaGroup] = [
        (
            "prefix-validity", "Valid token continuations", "",
            [
                Formula(
                    "grammar-token-mask", "Grammar-constrained token masking", "3.2",
                    r"$q_i(a\mid\mathbf{x}_{\lt i},\mathbf{c})"
                    r"=\frac{p_\theta(a\mid\mathbf{x}_{\lt i},\mathbf{c})\,\mathbf{1}\{a\in\mathcal{A}_i\}}{Z_i}$<br>"
                    r"$Z_i=\sum_{a\in\mathcal{A}_i}p_\theta(a\mid\mathbf{x}_{\lt i},\mathbf{c})$",
                    "A successfully completed sequence obeys the grammar; local renormalization need not preserve the base model's conditional law.",
                    r"$\mathcal{A}_i$ admits only tokens with valid completions, with positive retained mass $Z_i$."
                    " The stop token is allowed only for a complete valid sequence. A truncated prefix is not a valid return.",
                    _formula_ref("GCD", "https://aclanthology.org/2023.emnlp-main.674.pdf#page=4", "§2.2")
                    + _formula_ref("Local decoding law", "https://arxiv.org/html/2504.05410v1#S2.E1", "Eq. 1"),
                    code="https://github.com/epfl-dlab/GCD",
                ),
            ],
        ),
        (
            "structured-continuation", "Joint record completion and scoped references",
            r"Both decoders mask next tokens against permitted strings $\mathcal T$ for the current field or fragment."
            r" If $\mathbf u$ is the emitted prefix, an ordinary next token $a$ needs some suffix $\mathbf z$ with $\mathbf u a\mathbf z\in\mathcal T$.",
            [
                Formula(
                    "factorspec-support", "Joint field support (FactorSpec)", "3.2",
                    r"$F(\mathbf x)=\prod_\alpha f_\alpha(\mathbf x_{S_\alpha})$<br>"
                    r"$\mathbf1\{v\in C_i(e)\}=\bigvee_{\mathbf x\in\mathcal X_v}F(\mathbf x)$",
                    r'A field value $v$ needs only one valid completion. Exact speculative verification preserves the serial masked law. <a href="#formula-factordlm-mass">FactorDLM</a> also weighs the completions.',
                    r"$\mathcal X_v$ contains the records extending committed fields $e$ with $x_i=v$. Each Boolean factor checks a relation on fields $S_\alpha$."
                    " Use exact inference over finite domains and tokenize supported continuations in context.",
                    _formula_ref("FactorSpec", "https://arxiv.org/html/2611.02297v1#S3.SS4", "§§2.3, 3.4–3.5")
                    + _formula_ref("Speculative verification", "https://arxiv.org/html/2611.02297v1#S3.SS1", "§3.1"),
                ),
                Formula(
                    "decode-time-grammar-scope", "Scoped slot instantiation (Decode-Time Grammars)", "3.2",
                    r"$C_i(\Gamma)=\operatorname{query}_i(\Gamma)\subseteq\operatorname{dom}(\Gamma)$<br>"
                    r"$\mathcal T=L_{\mathrm{tok}}\bigl(G[\Gamma]\bigr)$",
                    "Each covered reference in a completed program is visible where it was emitted. This does not certify compilation or functional correctness.",
                    r"$G[\Gamma]$ inserts escaped candidates from the active environment, which later holes see after declaration updates."
                    " The whole-program guarantee needs exact recognition, faithful scope tracking, and nonempty scoped slots at every reference. Open-identifier fallback loses the guarantee there.",
                    _formula_ref("Decode-Time Grammars", "https://arxiv.org/html/2607.18357v1#S4.SS2", "§§4.1–4.3, Thm. 1 and Cor. 2"),
                ),
            ],
        ),
        (
            "beam-search", "Beam allocation for required phrases",
            r"A single beam can discard a promising prefix before it completes a required phrase. Grouping prefixes changes which ones compete for slots."
            r" $\mathcal B_t$ denotes the prefixes retained at step $t$. Only completed hypotheses satisfying every requirement qualify for return.",
            [
                Formula(
                    "state-beams", "Automaton state beams", "3.2",
                    r"$|\mathcal B_{t,s}|\le b,\quad s\in\mathcal S$<br>"
                    r"$|\mathcal B_t|\le b|\mathcal S|$",
                    "Two prefixes that cover different phrases can survive in separate beams even if they cover the same number of tokens.",
                    r"Each state $s$ of the constraint automaton has up to $b$ slots. Its incoming transitions determine which extensions compete for them.",
                    _formula_ref("Constrained beam search", "https://arxiv.org/pdf/1612.00576#page=3", "Eq. 2"),
                ),
                Formula(
                    "grid-beam-search", "Grid beam search", "3.2",
                    r"$|\mathcal B_{t,j}|\le b,\quad j=0,\ldots,m$<br>"
                    r"$|\mathcal B_t|\le b(m+1)$",
                    "Prefixes with equal coverage compete in one beam, even if they cover different phrases.",
                    r"Group prefixes by the number $j$ of required tokens covered out of $m$. Each prefix tracks completed phrases and any phrase in progress.",
                    _formula_ref("Grid beam search", "https://aclanthology.org/P17-1141.pdf#page=4", "Alg. 1"),
                ),
                Formula(
                    "dynamic-beam-allocation", "Dynamic beam allocation", "3.2",
                    r"$|\mathcal B_{t,j}|\le b_{t,j}$<br>"
                    r"$|\mathcal B_t|\le\sum_{j=0}^m b_{t,j}\le b$",
                    r"The total number of retained prefixes stays within $b$ as the number of required tokens grows.",
                    r"The coverage groups share one budget. At each step, groups with too few candidates release unused slots to other groups.",
                    _formula_ref("Dynamic beam allocation", "https://arxiv.org/pdf/1804.06609#page=4", "§§3.1–3.3, Alg. 2"),
                ),
            ],
        ),
        (
            "local-validity", "Local validity and proposal conditioning",
            r"$r_k$ is the current joint proposal. Joint MAP returns a single completion; local conditioning samples from $r_k$ restricted to valid completions."
            r" TWISTER conditions one transition using frozen token probabilities, not the full sampler.",
            [
                Formula(
                    "joint-decoding", "Joint decoding of the current proposal", "3.3.4.restriction",
                    r"$\mathbf{x}^\star \in \arg\max_{\mathbf{x}'\in\mathcal{K}_{\mathbf{c}}\cap\operatorname{supp}r_k} r_k(\mathbf{x}'\mid\mathbf{s},\mathbf{c})$<br>"
                    r"$q_k(\mathbf{x}\mid\mathbf{s},\mathbf{c}) = \dfrac{r_k(\mathbf{x}\mid\mathbf{s},\mathbf{c})\,\mathbf{1}\{\mathbf{x}\in\mathcal{K}_{\mathbf{c}}\}}{Z_k}$"
                    r"<br>$Z_k=r_k(\mathcal K_{\mathbf{c}}\mid\mathbf{s},\mathbf{c})$",
                    r"MAP chooses a highest-scoring valid completion. $q_k$ preserves relative probabilities among valid completions of this proposal, not of the full sampler.",
                    r"Positive $Z_k$ and exact constrained inference. For COFFEE, use the dependent joint mass for $r_k$ on the retained graph. Backward messages normalize this mass; unit ancestral sampling temperature and hard-only weights recover the joint law conditioned on acceptance.",
                    _formula_ref("FactorDLM", "https://arxiv.org/html/2609.32900v1#S3.SS1", "Eq. 1, Alg. 1; MAP")
                    + _formula_ref("Dang–Ermon", "https://arxiv.org/html/2607.07026v1#S4.E4", "Eq. 4; sampling")
                    + _formula_ref("COFFEE", "https://arxiv.org/html/2609.35924v1#A1.SS6", "Eqs. 15, 19, Prop. A.2"),
                ),
                Formula(
                    "factordlm-mass", "Valid completion mass (FactorDLM)", "3.3.4.restriction",
                    r"$Z_{k,i}(v)=\sum_{\mathbf x\in\mathcal X_v}r_k(\mathbf x\mid\mathbf s,\mathbf c)F(\mathbf x)$<br>"
                    r"$q_{k,i}(v)=Z_{k,i}(v)/Z_k,\quad Z_k=\sum_v Z_{k,i}(v)$",
                    "The marginal gives the probability of $v$ given validity at this step. Backward sampling preserves dependencies among fields in the joint draw.",
                    r'As in <a href="#formula-factorspec-support">FactorSpec</a>, $F$ checks all relations and $\mathcal X_v$ extends the fixed fields with $x_i=v$.'
                    r" Use the current factorized proposal, exact sum-product elimination and $Z_k>0$.",
                    _formula_ref("FactorDLM", "https://arxiv.org/html/2609.32900v1#S3.SS1", "§3.1, Eq. 1")
                    + _formula_ref("Backward sampling", "https://arxiv.org/html/2609.32900v1#A4.SS1", "Alg. 1"),
                ),
                Formula(
                    "cdd", "Categorical probability correction (CDD)", "3.3.4.restriction",
                    r"$\inf_{\boldsymbol{\pi}\in\Delta_{\mathcal{V}}^n} D_{\mathrm{KL}}(\boldsymbol{\pi}_k \Vert \boldsymbol{\pi})$<br>"
                    r"subject to $\operatorname{decode}_{\max}(\boldsymbol{\pi}) \in \mathcal{K}_{\mathbf{c}}$",
                    "The greedily decoded sequence is valid. Sampling tokens at random from the corrected probabilities can still violate the constraint.",
                    r"One distribution on $\Delta_{\mathcal{V}}$ per position. The returned solution must pass the constraint under the chosen tie rule; the approximate solve need not attain the ideal feasible set.",
                    _formula_ref("Constrained Discrete Diffusion", "https://arxiv.org/html/2503.09790v3#S4.E5", "Eq. 5"),
                ),
                Formula(
                    "twister-proposal", "Frozen one-step transition (TWISTER proposal)", "3.3.4.restriction",
                    r"$M_{k+1}(\mathbf{s}'\mid\mathbf{s}) = K_{k+1}(\mathbf{s}'\mid\mathbf{s})\,\dfrac{Z(\mathbf{s}';\mathbf{s})}{Z(\mathbf{s};\mathbf{s})}$",
                    "Exact conditioning for one transition under frozen token probabilities, not the base sampler's full conditional law.",
                    r"$Z(\mathbf s';\mathbf s)$ is the valid completion mass for the remaining masks in $\mathbf s'$ under independent token predictions frozen at $\mathbf s$. Require $Z(\mathbf s;\mathbf s)>0$. Select positions independently of the sampled completion and never remask revealed tokens.",
                    _formula_ref("TWISTER", f"{twister_paper}#S3.Thmtheorem8", "Defs. 2.2, 3.5; Prop. 3.8"),
                ),
            ],
        ),
        (
            "masked-grammar-commit", "Completion checks and parser repair",
            r"For a partial assignment $\mathbf s$, $\mathbf s\oplus B$ applies a proposed token batch."
            r" EPIC checks for a grammar witness; Dgrammar repairs the first rejected token in the consumed prefix.",
            [
                Formula(
                    "epic-joint-commit", "Verify a joint commit (EPIC)", "3.3.4.restriction",
                    r"$\mathbf s^+=\mathbf s\oplus B$ only if $L(G)\cap L(\mathcal A_{\mathbf s\oplus B})\ne\varnothing$",
                    "Preserves a grammar witness in the lexeme completion graph, not necessarily a completion that fits the original token slots.",
                    r"Start with a witness and check every batch or singleton exactly. The regular cover is only a filter. At the rejection cap, witness extraction can time out even when a witness exists. A retrieved witness is not a conditional model draw.",
                    _formula_ref("EPIC", "https://arxiv.org/html/2606.00722v2#S4.SS2", "§§4.2–4.4, 5; Algs. 1, 3–4")
                    + _formula_ref("Completion language", "https://arxiv.org/html/2508.10111v1#A1", "App. A; token-length limitation"),
                ),
                Formula(
                    "dgrammar-frontier-repair", "Repair the parser frontier (Dgrammar)", "3.3.4.restriction",
                    r"$\ell_j(s_j)\gets-\infty,\qquad a\in\arg\max_{v\in\mathcal V}\ell_j(v)$<br>"
                    r"Accept $a$ at $j$ only if $M(\mathbf s_{<j},a)=1$.",
                    "Repairs the first token the matcher rejects, leaving the consumed prefix unchanged. Tokens ahead are unchecked; a bounded tail can still stop short of acceptance.",
                    r"Re-mask $j$ and retry with the same denoising scores $\ell_j$ and accepted-prefix matcher state $M$. On reaching the retry cap the decoder attempts bounded suffix completion; it is not a whole-assignment witness or a conditional sampler.",
                    _formula_ref("Dgrammar", "https://aclanthology.org/2026.aacl-long.225.pdf#page=6", "Alg. 1")
                    + _formula_ref("Frontier and tail", "https://aclanthology.org/2026.aacl-long.225.pdf#page=4", "§4.3; bounded tail"),
                ),
            ],
        ),
        (
            "categorical-probabilities", "Categorical probabilities",
            "A valid probability vector does not guarantee that a sample decoded from it satisfies a graph or sequence rule.",
            [
                Formula(
                    "categorical-flow-map", "Simplex endpoint (Categorical Flow Maps)", "3.3.3",
                    r"$\boldsymbol\pi_{s,t}(\mathbf x_s)\in\Delta^{K},\quad \gamma_{s,t}=(t-s)/(1-s)$<br>"
                    r"$\mathbf x_t=(1-\gamma_{s,t})\mathbf x_s+\gamma_{s,t}\boldsymbol\pi_{s,t}(\mathbf x_s)$",
                    "At time one, each predicted categorical endpoint is a probability vector. Intermediate states are on the simplex if they start there, not necessarily for an ambient start.",
                    r"$0\le s<1$ and $s\le t\le1$; use a simplex-valued endpoint predictor for each categorical factor. Decoding does not automatically enforce joint graph or sequence rules.",
                    _formula_ref("Categorical Flow Maps", "https://arxiv.org/html/2602.12233v1#S3.SS1", "Eq. 10 and §3.1; linear schedule"),
                ),
            ],
        ),
        (
            "discrete-structured-generation", "Graphs and integer decisions",
            "ConStruct checks proposed edge additions. CGMD-IP rules out infeasible partial assignments and verifies the final decision. LSFlow constructs a decision by solving for a sampled cost.",
            [
                Formula(
                    "construct-edge-insertion", "Checked edge insertion (ConStruct, topology only)", "3.3.4.restriction",
                    r"$E\gets E^t$<br>"
                    r"$E\gets E\cup\{e\}$ only if $P(E\cup\{e\})$,"
                    r" for proposed edges $e\in\widehat E^{t-1}\setminus E^t$.",
                    "Every reverse graph has the structural property if the start does. This is a checked update, not conditioning the base graph distribution.",
                    "Visit the new edges in random order; use an exact edge predicate and a feasible seed. If the predicate also depends on updated node labels, the refreshed seed must pass it before insertions. Edge-deletion invariance concerns the forward process.",
                    _formula_ref("ConStruct", "https://arxiv.org/html/2406.17341v2#A1.SS3", "Algs. 2–3; edge-only case"),
                ),
                Formula(
                    "cgmd-ip-completion", "LP screening and endpoint fixing (CGMD-IP)", "3.3.4.restriction",
                    r"$\mathcal F_{\rm LP}(\sigma)=\{\mathbf x\in[\boldsymbol\ell,\mathbf u]:A\mathbf x\le\mathbf b\}$<br>"
                    r"$\mathcal F_{\rm IP}(\sigma)=\mathcal F_{\rm LP}(\sigma)\cap\mathbb Z^n$<br>"
                    r"$t_i=\begin{cases}\ell_i&c_i>0\\u_i&c_i<0\end{cases}$<br>"
                    r"Fix $x_i=t_i$ if $\max_{\mathbf x\in[\boldsymbol\ell,\mathbf u]}\mathbf a_j^\top\mathbf x\le b_j$"
                    r" for every row $j$ with $a_{ji}c_i<0$.",
                    r"LP infeasibility rules out integer completion; LP feasibility does not prove it. Fixing preserves at least one optimum if one exists, but can exclude other feasible samples.",
                    r"Minimize $\mathbf c^\top\mathbf x$ with finite integer bounds fixing visible coordinates in $\sigma$. Apply the rule only for $c_i\ne0$. Roll back blocks on certified LP infeasibility. Check the original integer constraints on return; recovery can fail.",
                    _formula_ref("CGMD-IP", "https://arxiv.org/html/2612.04722v1#S4", "§§4.2–4.3, Alg. 1, Thm. A.2"),
                ),
                Formula(
                    "solver-induced-generation", "Sample a cost, solve for an action (LSFlow)", "3.4",
                    r"$\mathbf C\sim\pi_\theta(\cdot\mid\mathbf s)"
                    r"\quad\text{on }\mathbb S^{m-1}$<br>"
                    r"$\mathbf A\in\arg\min_{\mathbf a\in\mathcal A(\mathbf s)}\mathbf C^\top\mathbf a$",
                    "The downstream solve constructs the discrete action from the sampled cost; it does not repair or warm-start a proposed action. Feasibility is a property of the solver's return.",
                    "The modeled action set must be nonempty and the solver must supply a feasible result. Exact optimization and tie selection determine the ideal induced law.",
                    _formula_ref("LSFlow", "https://arxiv.org/html/2601.22211v2#S3.SS1", "Eq. 2 and §3.1"),
                ),
            ],
        ),
        (
            "conditional-distribution", "Conditional sampling of complete sequences",
            r"Let $p(\mathbf x)=p_\theta(\mathbf x\mid\mathbf c)$ and $\mathbf u=\mathbf x_{\lt i}$. A legality mask preserves a tie between two equally likely legal tokens."
            r" If a valid completion is twice as likely after one token, conditioning on validity favors it two to one.",
            [
                Formula(
                    "grammar-aligned-decoding", "Grammar-Aligned Decoding", "3.2",
                    r"$p(a\mid\mathbf u,\mathbf X\in\mathcal K_{\mathbf c})"
                    r"=p(a\mid\mathbf u)\dfrac{H_i(\mathbf u a)}{H_{i-1}(\mathbf u)}$",
                    "The exact rule samples from the base autoregressive law conditioned on final validity.",
                    r"$H_i$ is the base probability of a valid completion after $\mathbf u a$. Require $H_{i-1}(\mathbf u)>0$."
                    " ASAp estimates these probabilities and recovers the target asymptotically under almost-sure base termination.",
                    _formula_ref("GAD", "https://arxiv.org/html/2405.21047v4#S2.E2", "Eq. 2, Thm. 2"),
                ),
                Formula(
                    "ctrl-g", "Completion probabilities from a proxy (Ctrl-G)", "3.2",
                    r"$q_{\rm Ctrl}(a\mid\mathbf u)\propto p(a\mid\mathbf u)H_i^r(\mathbf u a)$",
                    "Ctrl-G favors tokens with a high chance of a valid continuation under the proxy. This can differ from the base model’s preference.",
                    r"For fixed length $n$, $H_i^r$ is the probability that a deterministic finite automaton accepts after the remaining $n-i$ tokens under a distilled hidden Markov model $r$."
                    " The proxy must support the evaluated prefixes and the proposal must have positive total mass.",
                    _formula_ref("Ctrl-G", "https://proceedings.neurips.cc/paper_files/paper/2024/file/d15c16cf5619a2b1606da5fc88e3f1a9-Paper-Conference.pdf#page=4", "Eq. 1"),
                ),
                Formula(
                    "p-gcd", "Proxy proposals with particle weights (P-GCD)", "3.2",
                    r"$q_{\rm P}(a\mid\mathbf u)\propto p(a\mid\mathbf u)^w"
                    r"[r(a\mid\mathbf u)H_i^r(\mathbf u a)]^{1-w}$<br>"
                    r"$G_i=\dfrac{p(a\mid\mathbf u)}{q_{\rm P}(a\mid\mathbf u)}"
                    r"\dfrac{H_i^r(\mathbf u a)}{H_{i-1}^r(\mathbf u)}$",
                    r"P-GCD also uses the proxy’s next-token probabilities. The intermediate completion probabilities cancel in the product of weights $G_i$, leaving the base law conditioned on validity as the target. A finite particle pool approximates it.",
                    r'Use the <a href="#formula-ctrl-g">proxy</a> with $0\lt w\lt1$ and $H_n^r(\mathbf x)=\mathbf1\{\mathbf x\in\mathcal K_{\mathbf c}\}$.'
                    " Validity must have positive base probability and the proposal must cover every valid base path.",
                    _formula_ref("P-GCD", "https://arxiv.org/html/2606.01926v2#S4.SS3", "§§4.2–4.3, Alg. 1"),
                ),
                Formula(
                    "constrained-adaptive-rejection", "Adaptive prefix rejection (CARS)", "3.2",
                    r"$R(\mathbf u)=\Pr_p(E\mid\mathbf u)$<br>"
                    r"$q_E(a\mid\mathbf u)=p(a\mid\mathbf u)\dfrac{R(\mathbf u a)}{R(\mathbf u)},\quad R(\mathbf u)>0$",
                    "All valid complete sequences keep their relative base probabilities. Rejecting the remaining invalid proposals gives the exact conditional law on acceptance.",
                    r"$\mathbf u$ is the prefix, and $E$ means avoiding the cache. Use almost-sure base termination, sound exclusions, exact retained mass and final validation, and positive base probability of validity.",
                    _formula_ref("CARS", "https://arxiv.org/html/2510.01902v2#S3", "Eq. 1, Alg. 1, Thm. 3.2; retained-mass notation"),
                ),
                Formula(
                    "locally-constrained-resampling", "Locally Constrained Resampling (LCR)", "3.2",
                    r"$\widetilde{\mathbf x}\sim p,\quad r_{\widetilde{\mathbf x}}(\mathbf x)=\prod_i p(x_i\mid\widetilde{\mathbf x}_{-i})$<br>"
                    r"$q_{\widetilde{\mathbf x}}(\mathbf x)=\dfrac{r_{\widetilde{\mathbf x}}(\mathbf x)\mathbf1\{\mathbf x\in\mathcal A\}}{r_{\widetilde{\mathbf x}}(\mathcal A)}$<br>"
                    r"$w(\mathbf x,\widetilde{\mathbf x})=\dfrac{p(\mathbf x)\mathbf1\{\mathbf x\in\mathcal K_{\mathbf c}\}r_{\mathbf x}(\widetilde{\mathbf x})}"
                    r"{p(\widetilde{\mathbf x})\,q_{\widetilde{\mathbf x}}(\mathbf x)}$",
                    "A positive-weight return passes final validation. Unlike CARS, finite weighted resampling only approximates the conditional base law; exact circuit conditioning applies to the local proposal, not the base model.",
                    r"$\mathcal A$ is the circuit event and $\mathcal K_{\mathbf c}$ checks the canonical tokenization. Use positive circuit mass and at least one positive weight. For conditional-law recovery, the joint proposal must cover the augmented target including the reverse factor.",
                    _formula_ref("Ahmed et al.", "https://proceedings.iclr.cc/paper_files/paper/2025/file/d98ce7a82af78cd02968e79ea3fe89e8-Paper-Conference.pdf#page=6", "Eqs. 5, 7–8; Algs. 1–2, Thm. 1"),
                ),
                Formula(
                    "grammar-aligned-mcmc", "Grammar-aligned Metropolis–Hastings", "3.2",
                    r"$I=\{i:0\le i\le\min(|\mathbf x|,|\mathbf y|),\,\mathbf x_{\le i}=\mathbf y_{\le i}\}$<br>"
                    r"$q(\mathbf y\mid\mathbf x)=\sum_{i\in I}\rho_i(\mathbf x)\prod_{j=i+1}^{|\mathbf y|}g(y_j\mid\mathbf y_{<j})$<br>"
                    r"$a(\mathbf x,\mathbf y)=\min\left\{1,"
                    r"\frac{p_\theta(\mathbf y)q(\mathbf x\mid\mathbf y)}{p_\theta(\mathbf x)q(\mathbf y\mid\mathbf x)}\right\}$",
                    "From a valid start, every retained string stays valid. The base law conditioned on validity is stationary, not generally the law after a fixed number of moves.",
                    r"For a fixed grammar, $\rho_i$ selects a prefix length and $g$ regenerates the suffix. Count every shared cut in both directions and include the end-of-sequence decision. Convergence requires terminating proposals, positive full regeneration probability and coverage of the valid base support.",
                    _formula_ref("Anaya Gonzalez et al.", "https://papers.nips.cc/paper_files/paper/2025/file/5681251fa039cf49d6d11b906eded1b3-Paper-Conference.pdf#page=5", "§3, Eq. 2, Alg. 1, App. F"),
                ),
                Formula(
                    "awrs-smc", "Adaptive weighted rejection (AWRS-SMC)", "3.2",
                    r"$w_i=w_{i-1}\widehat{Z}_i,\quad"
                    r"\widehat{Z}_i=\frac{1-\psi_0}{n_0+n_1+1}$",
                    "The first acceptance supplies the next token. Both rejection counts enter the unbiased estimate of allowed mass used for weighting. A finite particle pool only approximates the conditional sequence law.",
                    r"Retained local mass must be positive; do not prune valid base paths. Remove newly rejected tokens across both traces; leave accepts eligible. $n_0,n_1$ count new rejects before each acceptance; $\psi_0$ is the base mass removed before the first acceptance.",
                    _formula_ref("AWRS-SMC", "https://arxiv.org/html/2504.05410v1#S3.SS2", "Def. 2, App. A Alg. 2, App. D Prop. 10"),
                    code="https://arxiv.org/html/2504.05410v1#A5",
                ),
            ],
        ),
        (
            "masked-conditional-distribution", "Conditioning the full masked trajectory",
            r'Unlike <a href="#local-validity">single-proposal conditioning</a>, the target law accounts for denoiser predictions recomputed at every later step.',
            [
                Formula(
                    "doob-transform", "Doob h-transform", "3.3.4.search",
                    r"$K^*_{k+1}(\mathbf{s}'\mid\mathbf{s}) = K_{k+1}(\mathbf{s}'\mid\mathbf{s})\,\dfrac{h_{k+1}(\mathbf{s}')}{h_k(\mathbf{s})}$",
                    "Conditions the actual base transition on final validity, including the effects of later denoiser updates.",
                    r"Exact $h_k(\mathbf{s})=\Pr_\theta(\mathbf{X}_N\in\mathcal{K}_{\mathbf{c}}\mid\mathbf{X}_k=\mathbf{s})>0$ at the current state. For a random start, reweight the initial law by $h_0$ and renormalize.",
                    _formula_ref("TWISTER", f"{twister_paper}#S3.E5", "Eq. 5"),
                ),
                Formula(
                    "twister-particle-weights", "TWISTER particle weights", "3.3.4.search",
                    r"$\mathbf s'\sim M_{k+1}(\cdot\mid\mathbf s),\quad G_{k+1}=\dfrac{Z(\mathbf s';\mathbf s')}{Z(\mathbf s';\mathbf s)}$<br>"
                    + particle_weight_update,
                    "Normalizing the proposal path law weighted by the product of increments gives the base law conditioned on final validity. A finite particle population only approximates it.",
                    r'Use a fixed start, positive validity probability and a <a href="#formula-twister-proposal">proposal</a> covering every valid base path.'
                    r" The numerator refreshes predictions; the denominator freezes them. The final increment is one. Resampling by normalized parent weight already accounts for $\omega_k$.",
                    _formula_ref("TWISTER", f"{twister_paper}#S4.SS1", "Thm. 4.2, Alg. 1"),
                ),
            ],
        ),
    ]

    dc3_derivation = rf"""
        <details class="formula-support">
          <summary>DC3: inequality correction</summary>
          <div class="formula-note" id="dc3-inequality-step" tabindex="-1">
            <h3>{_formula_ref("DC3", f"{dc3_paper}#S3.SS2", "§3.2, affine case")}</h3>
            <p>For the completion map $C_{{\mathbf{{x}}}}$ and $\mathbf{{d}}=\nabla\|[\mathbf{{g}}(C_{{\mathbf{{x}}}}(\mathbf{{z}}))]_+\|_2^2$, the perturbations cancel in $B\mathbf{{y}}$:</p>
            $$C_{{\mathbf{{x}}}}(\mathbf{{z}}-\eta\mathbf{{d}}) = C_{{\mathbf{{x}}}}(\mathbf{{z}}) - \eta\bigl(\mathbf{{d}},\,-B_D^{{-1}}B_F\mathbf{{d}}\bigr).$$
          </div>
        </details>"""
    prediction_details = {
        "affine-equalities": '<a class="formula-paper-index" href="../papers/?scenario=affine-equalities">Affine equality papers&nbsp;→</a>',
        "linear-inequalities": r"""
        <details class="formula-support" id="row-block-corrections" tabindex="-1">
          <summary>Compare single-row and block correction</summary>
          <div class="formula-note">
            <p>For the normalized rows $U_B$ and bounds $\boldsymbol\beta_B$ of a selected block, the joint correction solves</p>
            $$\min_{\mathbf z}\tfrac12\|\mathbf z-\mathbf w\|_2^2
              \quad\text{subject to}\quad U_B\mathbf z\le\boldsymbol\beta_B.$$
            <p><a href="#formula-convex-skm-net">Convex-SKM-Net</a> approximates this projection by dual updates.
            For one nonzero affine row, a single update from zero with $L_B=1$ gives exactly the
            <a href="#formula-t-skm-net">T-SKM-Net</a> step at $\eta=1$.
            The <a href="#compare-skm">row selection rules</a> determine whether the two methods choose that same row.</p>
          </div>
        </details>""",
        "formula-dc3-completion-correction": dc3_derivation,
        "formula-rayen": rf"""
        <details class="formula-support">
          <summary>Derivation: polyhedral ray distance</summary>
          <div class="formula-note" id="polyhedral-ray-distance" tabindex="-1">
            <h3>{_formula_ref("RAYEN", "https://arxiv.org/html/2307.08336v2#S4.SS1", "§4.1; reciprocal form")}</h3>
            <p>For $a_i^\top\mathbf{{z}}\le b_i$ with interior center $\mathbf{{p}}$ and unit direction $\mathbf{{d}}$, substitute $\mathbf{{z}}=\mathbf{{p}}+t\mathbf{{d}}$. Only rows with $a_i^\top\mathbf{{d}}>0$ bound $t$ ($R=\infty$ if none do):</p>
            $$R=\min_{{i:\,a_i^\top\mathbf{{d}}>0}}\frac{{b_i-a_i^\top\mathbf{{p}}}}{{a_i^\top\mathbf{{d}}}}.$$
          </div>
        </details>""",
        "formula-soc-net": rf"""
        <details class="formula-support">
          <summary>Closed-form Lorentz cone projection</summary>
          <div class="formula-note" id="lorentz-cone-projection" tabindex="-1">
            <h3>{_formula_ref("SOC-Net", f"{soc_paper}#S3.E9", "Eq. 9")}</h3>
            <p>For $\|A\mathbf{{y}}+\mathbf{{b}}\|_2\le\mathbf{{c}}^\top\mathbf{{y}}+d$, stack $\mathbf{{c}}^\top$ above $A$ in $M$ and set $\mathbf{{h}}=(d,\mathbf{{b}})$. When $M$ is surjective, the reachable slice is the Lorentz cone $Q=\{{(a,\mathbf{{v}}):\rho=\|\mathbf{{v}}\|_2\le a\}}$:</p>
            $$\Pi_Q(a,\mathbf{{v}}) = \begin{{cases}}(a,\mathbf{{v}}), & \rho \le a, \\ (0,\mathbf{{0}}), & a \le -\rho, \\ \tfrac{{a+\rho}}{{2}}(1,\mathbf{{v}}/\rho), & |a| \lt \rho.\end{{cases}}$$
          </div>
        </details>""",
        "ellipsoids": rf"""
        <details class="formula-support">
          <summary>Worked comparison</summary>
          <div class="formula-note">
            <p>Use $H=\operatorname{{diag}}(1,4)$ and $\mathbf{{u}}=(1,1)$ for all four methods; start both iterations at $\mathbf{{s}}_0=\mathbf{{0}}$. The one-step points illustrate different updates, not a comparison of solver accuracy at matched cost.</p>
            <ul>
              <li><a href="#formula-ellipsoid-radial">Radial maps</a>: $(0.447,0.447)$.</li>
              <li><a href="#formula-ellipsoid-projection">Euclidean projection</a>: $(0.693,0.361)$.</li>
              <li><a href="#formula-dfwlayer">DFWLayer</a>, one step with exact line search ($\eta_0=1$): $(0.894,0.224)$.</li>
              <li><a href="#formula-polynomial-safety-layer">Polynomial safety layer</a>, one step ($m=k_0=1,\ \gamma_0=1/9$): $(0.111,0.111)$.</li>
            </ul>
          </div>
        </details>""",
        "formula-polynomial-safety-layer": rf"""
        <details class="formula-support">
          <summary>Polynomial safety layer: step-size and error bounds</summary>
          <div class="formula-note" id="safety-layer-bounds" tabindex="-1">
            <h3>{_formula_ref("Polynomial safety layer", f"{safety_paper}#S2.SS2", "Thm. 1, Eqs. 3–4; centered form")}</h3>
            <p>Adding $(m/k_j)q(\mathbf{{s}})^{{k_j}}$ to $\frac{{1}}{{2}}\|\mathbf{{s}}-\mathbf{{u}}\|_2^2$ and starting at $\mathbf{{s}}_0=\mathbf{{0}}$ keeps every iterate feasible ($q(\mathbf{{s}}_j)\le 1$, including the boundary) and gives $\|\mathbf{{s}}_J-\Pi_{{\mathcal{{K}}}}(\mathbf{{u}})\|_2^2\le E_J$ under</p>
            $$\begin{{gathered}}m\ge\frac{{[\sqrt{{q(\mathbf{{u}})}}-1]_+}}{{2\lambda_{{\min}}(H)}},\quad k_j\in\{{1,2,\ldots\}},\\ 0 \lt \gamma_j \le \frac{{1}}{{1+(4k_j-2)m\lambda_{{\max}}(H)}}.\end{{gathered}}$$
            $$E_0=\frac{{1}}{{\lambda_{{\min}}(H)}},\qquad E_{{j+1}}=\frac{{1-\gamma_j}}{{1+\gamma_j}}E_j+\frac{{2\gamma_j m}}{{(1+\gamma_j)k_j}}.$$
            <p>For the survey's $H=\operatorname{{diag}}(1,4)$ and $\mathbf u=(1,1)$, $m=k_0=1$ and $\gamma_0=1/9$ give $E_1=E_0=1$. The first iterate is feasible and closer to the projection even though the bound is unchanged.</p>
          </div>
        </details>""",
    }
    technical_ids = {"prediction-training", "regional-affinity", "prediction-recovery"}
    technical_groups = [group for group in prediction if group[0] in technical_ids]
    distribution_groups = [group for group in prediction if group[0] == "prediction-feasible-distributions"]
    constraint_groups = [group for group in prediction
                         if group[0] not in technical_ids and group[0] != "prediction-feasible-distributions"]
    constraint_rows = _render_formula_rows(constraint_groups, site_prefix, section_index, heading_level=2, details=prediction_details)
    distribution_rows = _render_formula_rows(distribution_groups, site_prefix, section_index, heading_level=2)
    technical_rows = _render_formula_rows(technical_groups, site_prefix, section_index, heading_level=2, details=prediction_details)
    backward_rows = _render_formula_rows(backward, site_prefix, section_index, result_label="Computes")
    continuous_groups = {group[0]: group for group in continuous}
    continuous_topics = [
        ("final-sample-feasibility", "Feasible final samples",
         ("final-sample", "terminal-repair", "endpoint-correction")),
        ("sampling-feasibility", "Feasibility during sampling",
         ("sampling-states", "boundary-step-comparison", "ray-safeguard-comparison")),
        ("sampling-distributions", "Sampling distributions", ("final-distribution",)),
        ("training-and-guidance", "Training and guidance",
         ("generation-training", "soft-generation-methods")),
    ]
    continuous_rows = "\n".join(
        f'<section class="formula-topic" id="{slug}" tabindex="-1"><h2>{esc(title)}</h2>'
        + _render_formula_rows([continuous_groups[key] for key in groups], site_prefix, section_index)
        + "</section>"
        for slug, title, groups in continuous_topics
    )
    discrete_groups = {group[0]: group for group in discrete}
    autoregressive = [discrete_groups[key] for key in ("prefix-validity", "structured-continuation", "beam-search", "conditional-distribution")]
    masked = [discrete_groups[key] for key in ("masked-grammar-commit", "local-validity", "masked-conditional-distribution")]
    structured = [discrete_groups["discrete-structured-generation"], discrete_groups["categorical-probabilities"]]
    autoregressive_rows = _render_formula_rows(autoregressive, site_prefix, section_index, heading_level=4)
    masked_rows = _render_formula_rows(masked, site_prefix, section_index, heading_level=4)
    structured_links = {
        "discrete-structured-generation": """
          <nav class="formula-paper-links" aria-label="Graph and integer programming papers">
            <a href="../papers/?group=generation&amp;q=graph">Graph papers&nbsp;→</a>
            <a href="../papers/?group=generation&amp;q=integer">Integer programming papers&nbsp;→</a>
          </nav>""",
    }
    structured_rows = _render_formula_rows(structured, site_prefix, section_index, heading_level=2, details=structured_links)
    short_labels = {
        "probability-simplex": "Probabilities sum to one",
        "linear-inequalities": "Bounds and linear inequalities",
        "equalities-with-bounds": "Equalities and bounds",
        "star-shaped-regions": "Star-shaped sets",
        "second-order-cones": "Cones and LMIs",
        "other-continuous-sets": "Nonconvex sets",
        "polyhedral-union-comparison": "Either-or linear rules",
        "logical-label-constraints": "Rules between labels",
        "prediction-feasible-distributions": "Feasible distributions",
        "regional-affinity": "Regional affinity",
        "prediction-recovery": "Solvers and repair",
    }
    def group_jumps(groups: list[FormulaGroup]) -> list[tuple[str, str]]:
        return [(slug, short_labels.get(slug, title)) for slug, title, _, _ in groups]

    available = {row.slug for groups in (prediction, continuous, discrete)
                 for _, _, _, rows in groups for row in rows}
    if missing := COMPARISON_FOR.keys() - available:
        raise ValueError(f"Missing comparison targets: {sorted(missing)}")
    comparisons = _render_comparisons(site_prefix + pre["pdf_url"] if pre.get("pdf_url") else "")
    sidebar = "".join([
        _render_formula_chapter("comparisons", "Compare methods",
                                [(key, label) for key, label, _, _ in COMPARISONS],
                                {key: [(f"compare-{group.slug}", group.label) for group in groups]
                                 for key, _, _, groups in COMPARISONS}),
        _render_formula_chapter("feasibility-layers", "Prediction formulas",
                                [("prediction-by-constraint", "By constraint"),
                                 ("prediction-distributions", "Feasible distributions"),
                                 ("prediction-technical", "Training and solvers")],
                                {"prediction-by-constraint": group_jumps(constraint_groups),
                                 "prediction-technical": group_jumps(technical_groups)
                                 + [("backward-rules", "Backward differentiation")]}),
        _render_formula_chapter("generation", "Generation formulas",
                                [("continuous-generation", "Continuous samples"),
                                 ("discrete-decoding", "Discrete outputs")],
                                {"continuous-generation": [(slug, title) for slug, title, _ in continuous_topics],
                                 "discrete-decoding": [("sequence-decoding", "Sequences")] + group_jumps(structured)}),
    ])

    body = rf"""
  <main class="wrap formulas-main">
    <div class="guide-layout formula-reference formula-layout">
      <details class="guide-toc-mobile">
        <summary>Formula contents</summary>
        <nav class="guide-toc-list formula-toc" aria-label="Formula views">{sidebar}</nav>
      </details>
      <nav class="guide-toc formula-toc" id="formula-views" aria-label="Formula views">{sidebar}</nav>
      <div class="formula-content">
        <header class="formula-page-head" id="find-a-method">
          <h1>Core Mechanism Formulas</h1>
          <p class="formula-provenance small muted">Follow a method name to its full formula and source, or open the {appendices}.</p>
        </header>

      <section class="formula-view" id="comparisons" tabindex="-1" aria-label="Compare methods">
        <nav class="comparison-tabs" aria-label="Compare by task">
          {"".join(f'<a href="#{key}">{esc(label)}</a>' for key, label, _, _ in COMPARISONS)}
        </nav>
        {comparisons}
      </section>
      <section class="formula-view" id="feasibility-layers" tabindex="-1" aria-label="Prediction">
        <section class="formula-output" id="prediction-by-constraint" tabindex="-1" aria-label="Prediction by constraint">
          {constraint_rows}
        </section>
        <section class="formula-output" id="prediction-distributions" tabindex="-1" aria-label="Feasible distributions">
          {distribution_rows}
        </section>
        <section class="formula-output" id="prediction-technical" tabindex="-1" aria-label="Training and solvers">
          {technical_rows}
          <section class="formula-group" id="backward-rules" tabindex="-1">
            <h2>Backward differentiation</h2>
            {backward_rows}
            <a class="formula-paper-index" href="../{esc(paper_section_href(section_index["2.2.3"]))}">Optimization layers (§{optimization_section})&nbsp;→</a>
          </section>
        </section>
        <a class="formula-paper-index" href="../papers/?group=prediction">Prediction papers&nbsp;→</a>
      </section>

      <section class="formula-view" id="generation" tabindex="-1" aria-label="Generation">
        <section class="formula-output" id="continuous-generation" tabindex="-1" aria-label="Continuous samples">
          {continuous_rows}
          <details class="formula-support">
            <summary>Notation for continuous sampling</summary>
            <div class="formula-note">
              <p>$\mathcal{{K}}_{{\mathbf{{c}}}}$ is the feasible set for condition $\mathbf{{c}}$, and $\widetilde{{\mathbf{{x}}}}_{{k+1}}=\Phi_\theta(\mathbf{{x}}_k,t_k,\mathbf{{c}},\boldsymbol{{\epsilon}}_k)$ is the base proposal. The estimated endpoint is $\widehat{{\mathbf{{x}}}}_{{T\mid k}}=D_\theta(\mathbf{{x}}_k,t_k,\mathbf{{c}})$.</p>
            </div>
          </details>
          <a class="formula-paper-index" href="../{esc(paper_section_href(section_index["3.3"]))}">Diffusion and flow papers&nbsp;→</a>
        </section>
        <section class="formula-output" id="discrete-decoding" tabindex="-1" aria-label="Discrete outputs">
          <section class="formula-topic" id="sequence-decoding" tabindex="-1">
            <h2>Sequences</h2>
            <section class="formula-subtopic">
              <h3>Autoregressive decoding</h3>
              {autoregressive_rows}
            </section>
            <section class="formula-subtopic">
              <h3>Masked diffusion</h3>
              {masked_rows}
            </section>
            <a class="formula-paper-index" href="../papers/?scenario=sequence-rules">Grammar and sequence papers&nbsp;→</a>
          </section>
          {structured_rows}
        </section>
      </section>

        <nav class="formula-resources" aria-label="Related resources">
          <a href="{markdown_url}">Markdown reference&nbsp;↗</a>
          <a href="../code/">Reference code&nbsp;→</a>
          <a href="../guide/choosing-a-method/">Method selection&nbsp;→</a>
          <a href="../blogs/">Visual guides&nbsp;→</a>
        </nav>
      </div>
    </div>
  </main>
"""

    extra_head = (
        '\n  <link rel="stylesheet" href="https://cdn.jsdelivr.net/npm/katex@0.16.11/dist/katex.min.css" crossorigin="anonymous">'
    )
    extra_head += f'\n  <link rel="stylesheet" href="../assets/formulas.css?v={asset_ver(WEB_ASSETS_SRC / "formulas.css")}">'
    extra_scripts = f'<script defer src="../assets/formulas.js?v={asset_ver(WEB_ASSETS_SRC / "formulas.js")}"></script>' + """
  <script defer src="https://cdn.jsdelivr.net/npm/katex@0.16.11/dist/katex.min.js" crossorigin="anonymous"></script>
  <script defer src="https://cdn.jsdelivr.net/npm/katex@0.16.11/dist/contrib/auto-render.min.js" crossorigin="anonymous" onload="renderMathInElement(document.querySelector('main.formulas-main'), {delimiters:[{left:'$$',right:'$$',display:true},{left:'$',right:'$',display:false}],throwOnError:false});"></script>"""

    return page_shell(
        title="Formulas",
        description="Compare related methods for constrained prediction and generation, then explore their update rules, feasibility conditions and sources.",
        active="formulas",
        depth=1,
        last_updated=last_updated,
        canonical_path="formulas/",
        body=body,
        extra_head=reader_styles(site_prefix) + extra_head,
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
        section_index = _section_index(data)
        regime_links = [
            ("2.2.1", "2.2.2", "2.3", "3.3.3"),
            ("2.2.3", "2.4", "3.3.4.restriction"),
            ("2.2.2", "2.3.3", "3.3.2", "3.3.4"),
            ("3.2", "3.3.4.restriction", "4.3"),
            ("2.1.3", "2.1.2", "2.5"),
        ]
        parts = re.split(r"(?=<h2\b)", main_md)
        head = parts[0] + '<h2 id="by-regime">By constraint regime</h2>'
        regimes_out = []
        for idx_r, blk in enumerate(parts[1:]):
            # Demote regime headings to h3 under "By constraint regime"
            blk_h3 = re.sub(r"<h2[^>]*>(.*?)</h2>", r"<h3>\1</h3>", blk, count=1, flags=re.S)
            if idx_r < len(regime_links):
                links = []
                for scode in regime_links[idx_r]:
                    number = _section_number(scode, section_index)
                    _, slabel = section_heading_parts(section_index[scode]["name"])
                    cnt = _count_papers_for_prefix(papers, scode)
                    links.append(
                        f'<a class="regime-sec-link" href="{site_prefix}{esc(paper_section_href(section_index[scode]))}">'
                        f'{esc(number)} {esc(slabel)} <span class="regime-sec-count">({cnt})</span></a>'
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
        guar_html = _render_guarantee_rows(guar_md)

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
            "Constraint satisfaction, output quality, computational cost, and applicability and assumptions.",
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
        groups = {group["slug"]: group for group in data["taxonomy"]}
        ov_md = render_markdown_doc(
            ROOT / "docs/taxonomy/overview.md",
            "docs/taxonomy/overview.md",
            site_prefix,
        )

        con_md = render_markdown_doc(
            ROOT / "docs/taxonomy/constraints.md",
            "docs/taxonomy/constraints.md",
            site_prefix,
            demote_headings=2,
            first_heading_id="constraint-families",
            first_heading_override="3.2 Constraint Settings",
            allow_lead=False,
        )
        framework = (
            f'<h2 id="comparison-framework">{FRAMEWORK_TITLE}</h2>'
            '<nav aria-label="Comparison framework">'
            + "".join(toc_entry(label, f"{site_prefix}{route}") for label, route in FRAMEWORK_LINKS)
            + "</nav>"
        )
        con_html = framework + con_md + "\n" + _render_figure(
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
            first_heading_override=groups["prediction"]["title"],
            allow_lead=False,
        )
        pred_html = (
            pred_md
            + "\n"
            + _render_figure("prediction-map", "Hard-constrained prediction returns one feasible decision inside the admissible region.", site_prefix)
            + "\n"
            + _render_subsection_coverage("2", "papers/?group=prediction", "Prediction paper lists", data, site_prefix, rep_limit=0)
        )

        gen_md = render_markdown_doc(
            ROOT / "docs/taxonomy/generative-models.md",
            "docs/taxonomy/generative-models.md",
            site_prefix,
            demote_headings=1,
            first_heading_id="generative-models",
            first_heading_override=groups["generation"]["title"],
            allow_lead=False,
        )
        gen_md = re.sub(r"<h3[^>]*>Numbered Sections</h3>.*$", "", gen_md, flags=re.S).strip()
        gen_html = (
            gen_md
            + "\n"
            + _render_figure("generation-law", "A constrained target distribution supports samples within the feasible set.", site_prefix)
            + "\n"
            + _render_subsection_coverage("3", "papers/?group=generation", "Generation paper lists", data, site_prefix, rep_limit=0)
        )
        app_link = (
            '<h2 id="applications-and-evaluation">6. Applications and Evaluation</h2>'
            f'<p><a href="{site_prefix}guide/applications/">Application papers and cross-domain evaluation →</a></p>'
        )
        return "\n".join([ov_md, con_html, pred_html, gen_html, app_link])

    if slug == "applications":
        section_index = _section_index(data)
        sections = {node["code"]: node["name"] for node in _find_subtree_by_prefix(data["taxonomy"], "4")}
        intro = (
            "<h1>6. Applications and Evaluation</h1>"
            '<p class="guide-lead">What does the application use: a decision, a starting point for a solver, or a set of candidates? Check feasibility and quality at that stage.</p>'
            + _render_figure(
                "applications",
                "Five recurring application areas in the preprint.",
                site_prefix,
            )
        )
        opt_md = render_markdown_doc(
            ROOT / "docs/applications/optimization.md",
            "docs/applications/optimization.md",
            site_prefix,
            demote_headings=1,
            first_heading_id="optimization",
            first_heading_override=sections["4.1"],
            allow_lead=False,
        )
        opt_html = opt_md + "\n" + _render_subsection_coverage("4.1", paper_section_href(section_index["4.1"]), "Indexed subsections", data, site_prefix, rep_limit=4)

        sci_md = render_markdown_doc(
            ROOT / "docs/applications/science.md",
            "docs/applications/science.md",
            site_prefix,
            demote_headings=1,
            first_heading_id="science",
            first_heading_override=sections["4.2"],
            allow_lead=False,
        )
        sci_html = sci_md + "\n" + _render_subsection_coverage("4.2", paper_section_href(section_index["4.2"]), "Indexed subsections", data, site_prefix, rep_limit=4)

        syn_md = render_markdown_doc(
            ROOT / "docs/applications/constrained-synthesis.md",
            "docs/applications/constrained-synthesis.md",
            site_prefix,
            demote_headings=1,
            first_heading_id="constrained-synthesis",
            first_heading_override=sections["4.3"],
            allow_lead=False,
        )
        syn_html = syn_md + "\n" + _render_subsection_coverage("4.3", paper_section_href(section_index["4.3"]), "Indexed subsection", data, site_prefix, rep_limit=4)
        evaluation = (
            f'<h2 id="cross-domain-evaluation">{esc(sections["4.4"])}</h2>'
            '<p>Fix the constraints, tolerances and time budget. Report success over all test cases, then compare quality on cases both methods solve. '
            'If every prediction violates one of 100 constraints, 99% of checks pass but no prediction is feasible.</p>'
            '<p>For generation, report both the fraction of valid returns and the fraction of attempts that yield a valid sample. '
            'Include failed corrections and rejected candidates in cost per valid sample. For distribution matching, compare regional probabilities. For design, count distinct high-quality solutions under the same budget.</p>'
            '<p>On Hopper and Walker, adding projection during DDAT training changed admissibility errors little when the denoising projector stayed fixed. Open-loop fall rates varied more with the choice of projector.</p>'
            f'<p><a href="{site_prefix}{esc(paper_section_href(section_index["4.4"]))}">Benchmark papers →</a> '
            f'· <a href="{site_prefix}guide/reading-a-claim/#reporting-dimensions">Evaluation dimensions →</a></p>'
        )
        return "\n".join([intro, opt_html, sci_html, syn_html, evaluation])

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
        <summary>Guide contents</summary>
        <nav class="guide-toc-list" aria-label="Reading guide chapters">{sidebar_html}</nav>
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
            extra_head=reader_styles(prefix),
            extra_scripts=f'<script defer src="{prefix}assets/guide.js?v={asset_ver(WEB_ASSETS_SRC / "guide.js")}"></script>',
        )

    for old_slug, target in GUIDE_REDIRECTS.items():
        pages[SITE_DIR / "guide" / old_slug / "index.html"] = redirect_page(target)

    return pages


def _static_paper_list(papers: list[dict]) -> str:
    # Keep the complete bibliography readable until the interactive index is ready.
    return "\n".join(
        '<article class="bib-entry"><div class="bib-row-1">'
        f'<a class="bib-title" href="{esc(p["url"])}" target="_blank" rel="noopener noreferrer">{esc(p["title"])}</a>'
        f'<span class="bib-venue">{esc(p["venue"])}, {p["year"]}</span></div>'
        f'<div class="bib-row-2"><span>{esc(" · ".join(p["keywords"]))} — {esc(" · ".join(p["sections"]))}</span></div>'
        '</article>'
        for p in papers
    )


def build_papers(data: dict) -> str:
    s = data["stats"]
    last_updated = s["last_updated"]
    index_version = asset_ver(SITE_DIR / "data" / "papers.json")
    body = f"""
  <main class="wrap paper-index">
    <section class="page-head">
      <h1>Paper Index</h1>
      <p class="small muted" style="margin:0">{s['unique_papers']} unique papers ({s['total_listings']} listings, {s['min_year']}–{s['max_year']}) · Updated <time datetime="{esc(last_updated)}">{esc(last_updated)}</time></p>
    </section>

    <section class="bib-controls">
      <nav class="paper-mode-nav" id="paper-mode-nav" aria-label="Paper views" hidden>
        <a id="view-all-papers" href="./" aria-label="View all papers">All papers</a>
        <a id="view-by-constraint" href="./" hidden>By constraint</a>
      </nav>

      <nav class="constraint-picker" id="constraint-picker" aria-label="Constraint scenarios" hidden></nav>
      <div class="scenario-result-header" id="scenario-result-header" hidden>
        <h2 id="scenario-result-title"></h2>
        <nav class="scenario-views" id="scenario-views" aria-label="Constraint results">
          <a id="scenario-matches" href="./">All matching papers</a>
          <a id="scenario-start" href="./">Start here</a>
        </nav>
      </div>
      <p class="small muted" id="starter-selection-note" hidden>Selected to illustrate different ways to enforce this constraint. Reading order, not a ranking.</p>

      <div id="full-index-controls" hidden>
        <input type="search" id="search-input" class="search-input" placeholder="Search papers or sections" aria-label="Search papers">
        <div class="tab-strip" id="group-tabs" role="group" aria-label="Paper categories"></div>
        <div class="index-facets" id="index-facets" hidden>
          <div class="section-control" id="section-control" hidden>
            <label for="section-filter">Section</label>
            <div class="section-picker">
              <span class="section-picker-value" id="section-filter-value" aria-hidden="true">All sections</span>
              <select id="section-filter" class="select"></select>
            </div>
            <button type="button" class="text-btn clear-section" id="clear-section-filter" title="Clear section filter" aria-label="Clear section filter" hidden>×</button>
          </div>
          <button type="button" class="text-btn link-filter" id="clear-year-filter" title="Clear year filter" hidden></button>
          <button type="button" class="text-btn link-filter" id="clear-venue-filter" title="Clear venue filter" hidden></button>
        </div>
        <a class="small" id="former-section" hidden></a>
      </div>

      <div class="toolbar-line">
        <div>
          <span id="result-count" role="status">{s['unique_papers']} papers</span>
          <small id="paper-order" class="muted" hidden> · Newest first</small>
          <small id="constraint-coverage" class="muted" hidden></small>
          <nav class="scenario-group-links" id="scenario-group-links" aria-label="Jump to paper group" hidden></nav>
        </div>
        <div class="paper-actions">
          <a href="{REPO_URL}/issues" target="_blank" rel="noopener noreferrer">Report a missing paper <span aria-hidden="true">↗</span></a>
          <details class="paper-export" id="paper-export" hidden>
            <summary class="text-btn small" id="export-toggle">Export <span aria-hidden="true">▾</span></summary>
            <div class="export-options">
              <button type="button" class="text-btn small" id="copy-cite" disabled>Copy LaTeX citations</button>
              <button type="button" class="text-btn small" id="download-csv" disabled>Download CSV</button>
              <button type="button" class="text-btn small" id="download-bib" disabled>Download BibTeX</button>
              <p class="export-status" id="export-status" role="status"></p>
            </div>
          </details>
        </div>
      </div>
    </section>

    <section class="bib-list" id="paper-list" data-source="../data/papers.json?v={index_version}" aria-label="Full paper list">
      {_static_paper_list(data["papers"])}
    </section>
  </main>
"""
    return page_shell(
        title="Paper Index",
        description=f"Search {s['unique_papers']} hard-constrained machine learning papers or browse Prediction and Generation papers by constraint.",
        active="papers",
        depth=1,
        last_updated=last_updated,
        canonical_path="papers/",
        body=body,
        extra_head=reader_styles("../"),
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
            <p>Compare how prediction methods handle constraints, then explore constrained sampling with diffusion and flow models.</p>
            <span class="guide-entry-meta">Main visual guide · 15 min · 3 interactive figures</span>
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
            <p>See how gauge maps take a ball onto a feasible set for prediction, projection-free optimization, and sampling.</p>
            <span class="guide-entry-meta">Companion post · 10 min · coordinate explorer</span>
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
        extra_head=reader_styles("../"),
    )


def _render_bench_table(records: dict, utility_key: str, utility_label: str) -> str:
    rows_html = []
    for method, r in records.items():
        spec = r["spec"]
        util = r["utility_metrics"][utility_key]
        ms_1k = r["infer_ms_per_sample"] * 1000.0
        basis = spec["guarantee_basis"]
        guarantee = {
            "by_construction": "By construction",
            "solver_tolerance": "Check returned residual",
            "empirical": "No feasibility guarantee",
        }.get(basis, basis.replace("_", " ").capitalize())
        rows_html.append(
            "<tr>"
            f'<th scope="row">{esc(method)}</th>'
            f"<td>{esc(guarantee)}</td>"
            f"<td>{r['feasible_rate'] * 100:.1f}%</td>"
            f"<td><code>{r['max_violation']:.2e}</code></td>"
            f"<td>{util:.4f}</td>"
            f"<td>{ms_1k:.2f}</td>"
            "</tr>"
        )
    return (
        '<div class="table-wrap" role="region" aria-label="Benchmark results table" tabindex="0"><table>'
        f"<thead><tr><th>Method</th><th>Feasibility basis</th><th>Observed feasible @ 1e-6</th><th>Max residual</th><th>{esc(utility_label)}</th><th>Inference (ms/1k)</th></tr></thead>"
        f"<tbody>{''.join(rows_html)}</tbody>"
        "</table></div>"
    )


def _bench_records(results: pathlib.Path, stem: str, layout: dict) -> dict:
    rows = json.loads((results / f"{stem}.json").read_text(encoding="utf-8"))
    examples_only = {panel[1] for panel in layout["examples_only"]}
    return {row["method"]: row for row in rows if row["method"] not in examples_only}


def _render_bench_study(
    results: pathlib.Path, task: str, key: str, constraint: str, layout: dict,
    records: dict, viewport: dict, context: str,
) -> str:
    metric, label = ("mse", "Test MSE ↓") if task == "prediction" else ("sliced_w2", "Sliced W₂ ↓")
    matched = layout["matched"]
    other = [panel for panel in layout["other"] if panel[1] in records]
    panels = matched + other
    methods = [panel[1] for panel in panels]
    methods = [method for method in methods if method is not None]
    if len(methods) != len(records) or set(methods) != records.keys():
        raise ValueError(f"Plot layout must include every {task} method exactly once.")

    def panel_label(panel: list) -> str:
        _, method, *custom = panel
        if custom:
            return custom[0]
        return method.removesuffix(f" ({records[method]['spec']['family']})")

    by_slug = {p[0]: p for p in panels}
    replay = {k: by_slug[s] for k, s in layout["playback"].items() if s in by_slug}
    animated = list(replay.values())
    additional = [p for p in panels if p not in animated]
    table = _render_bench_table(
        {panel_label(p): records[p[1]] for p in animated + additional if p[1]}, metric, label,
    )
    player = _benchmark_player(
        task, layout["studies"][key]["domain"], viewport["limit"],
        {k: panel_label(p) for k, p in replay.items()},
    )
    utility_label = label.removesuffix(" ↓")

    def render_panel(panel: list) -> str:
        slug, method = panel[:2]
        label = panel_label(panel)
        image_path = results / f"panel-{key}-{slug}.png"
        image_url = f"../assets/benchmarks/{image_path.name}?v={asset_ver(image_path)}"
        stats = ""
        notes = []
        off_frame = viewport["off_frame"][slug]
        if off_frame:
            noun = "point" if off_frame == 1 else "points"
            notes.append(f"{off_frame} {noun} outside frame")
        if method is None:
            notes.append("Reference distribution")
        else:
            row = records[method]
            rate_class = ' class="bench-rate-miss"' if row["feasible_rate"] < 1 else ""
            stats = (
                '<dl class="bench-panel-stats">'
                f"<div{rate_class}><dt>Feasible</dt><dd>{row['feasible_rate']:.1%}</dd></div>"
                f"<div><dt>Max residual</dt><dd>{row['max_violation']:.1e}</dd></div>"
                f"<div><dt>{esc(utility_label)}</dt><dd>{row['utility_metrics'][metric]:.4f}</dd></div>"
                "</dl>"
            )
            if task == "generation" and panel in matched:
                calls = int(row["oracle_calls_per_sample"])
                noun = "projection" if calls == 1 else "projections"
                notes.append(f"{calls} {noun} / sample")
            basis = row["spec"]["guarantee_basis"]
            if slug in {"gauge", "gauge-flow"}:
                notes.append("Decoder returns an interior point; the boundary is a limit.")
            elif slug == "radial":
                notes.append("Same raw MLP. Outside points stop at the ray boundary, not generally the nearest point.")
            elif slug == "post-descent":
                notes.append("12 updates after prediction by the unconstrained MLP. Check the final residual.")
            elif slug == "unrolled":
                notes.append("Trained through the same 12 updates, so the starting prediction differs. Check the final residual.")
            elif slug == "reflected":
                notes.append("Reflected states are feasible; the paths between them need not be.")
            elif slug == "prior-proj":
                notes.append("No training or flow steps. Check the projected endpoint's residual." if basis == "solver_tolerance"
                             else "No training or flow steps. The projected endpoint is feasible.")
            elif slug in {"each", "periodic"}:
                notes.append("Check residuals at the projected steps; intermediate points are not certified." if basis == "solver_tolerance"
                             else "Feasible at projected steps, not necessarily between them.")
            elif basis == "empirical":
                notes.append("No per-output feasibility guarantee.")
            elif basis == "solver_tolerance":
                notes.append("Check the returned point's residual.")
            else:
                notes.append("Projection makes the returned point feasible.")
            if "particles_per_output" in row["extra"]:
                notes.append(f'{row["extra"]["particles_per_output"]} particles per output.')
            if task == "generation":
                prior = row["extra"]["prior"]
                space = row["extra"]["prior_space"]
                notes.append("Uniform prior on the annulus." if prior == "uniform on the feasible set"
                             else f"Gaussian prior in {space} coordinates.")
        panel_note = f'<p class="bench-panel-note">{esc(" · ".join(notes))}</p>' if notes else ""
        return (
            '<figure class="bench-panel">'
            f'<figcaption><strong>{esc(label)}</strong>{stats}</figcaption>'
            f'<img loading="lazy" src="{image_url}" width="589" height="589" '
            f'alt="{esc(label)}: scatter plot on the {esc(constraint)}.">'
            f"{panel_note}</figure>"
        )

    gallery = "".join(render_panel(panel) for panel in animated)
    extra_gallery = "".join(render_panel(panel) for panel in additional)
    extras = "Additional baselines" if task == "prediction" else "Reference and additional baselines"
    result_title = "Test results · 800 inputs" if task == "prediction" else "Final results · 800 samples per method"
    legacy_anchor = {"prediction-ellipse-polygon": "prediction", "generation-ellipse-polygon": "generation-disk"}.get(key)
    alias = f' id="compare-{task}"' if legacy_anchor else ""
    original_anchor = f'<span id="benchmark-{legacy_anchor}"></span>' if legacy_anchor else ""
    return f"""
      <section class="bench-study" id="benchmark-{key}" aria-labelledby="bench-{key}-heading">
        {original_anchor}
        <div class="bench-study-heading"{alias}>
          <h3 id="bench-{key}-heading">{esc(constraint.capitalize())} <span>({len(records)} methods)</span></h3>
        </div>
        {player}
        <h4 class="bench-extra-heading">{result_title}</h4>
        {_benchmark_legend()}
        <div class="bench-grid">{gallery}</div>
        <h4 class="bench-extra-heading">{extras}</h4>
        <div class="bench-grid">{extra_gallery}</div>
        <p class="bench-study-note">Plot window: ±{viewport["limit"]:g}. {esc(context)}</p>
        <details class="bench-detail">
          <summary>Results table: {esc(constraint)}</summary>
          {table}
        </details>
      </section>
"""


def _code_trace_description(generation: dict) -> str:
    states = "; ".join(
        f"{label}: {', '.join(f'{value:g}' for value in trace['states'])}"
        for label, trace in generation.items()
    )
    return f"Horizontal coordinate at each Euler step. {states}."


def _render_code_trace(template: str, generation: dict, shape: str, outer: float, inner: float) -> str:
    def vertical(x1: float) -> float:
        return 138 - 36 * x1

    bands = [(-outer, -inner), (inner, outer)] if inner else [(-outer, outer)]
    band_markup = "".join(
        f'<rect x="46" y="{vertical(high):g}" width="288" height="{36 * (high - low):g}" fill="#e6f2ed"/>'
        for low, high in bands
    )
    template = template.replace("<!-- feasible-bands -->", band_markup)
    template = template.replace("<!-- trace-title -->", f"Discrete sampling states on the {esc(shape)}")
    template = template.replace(
        "<!-- trace-description -->", esc(_code_trace_description(generation)),
    )
    for label, marker, dash, radius in (
        ("Final only", "<!-- final-only -->", ' stroke-dasharray="5 4"', 5.2),
        ("Every step", "<!-- every-step -->", "", 3.5),
    ):
        states = generation[label]["states"]
        points = [(46 + 72 * i, vertical(value)) for i, value in enumerate(states)]
        series = " ".join(f"{x:g},{y:g}" for x, y in points)
        marks = "".join(
            f'<circle cx="{x:g}" cy="{y:g}" r="{radius:g}" stroke-width="1.4"/>' for x, y in points
        )
        template = template.replace(
            marker, f'<polyline points="{series}" fill="none" stroke-width="2"{dash}/>{marks}',
        )
    return template


def _benchmark_legend() -> str:
    return """
        <ul class="bench-keys" aria-label="Plot legend">
          <li><span class="bench-key-set" aria-hidden="true"></span>Feasible region</li>
          <li><span class="bench-key-pass" aria-hidden="true"></span>Feasible output</li>
          <li><span class="bench-key-fail" aria-hidden="true">&#215;</span>Infeasible output</li>
          <li><span class="bench-key-ref" aria-hidden="true"></span>Reference data</li>
        </ul>"""


def _benchmark_player(task: str, domain: str, limit: float, methods: dict) -> str:
    prediction = task == "prediction"
    label = task.capitalize() + (" on the annulus" if domain == "annulus" else " on the convex intersection")
    title = "Single test input" if prediction else "Sampling trajectories"
    options = """
            <select class="sample" aria-label="Test input"></select>""" if prediction else """
            <select class="compare" aria-label="Generation methods">
              <option value="0">Selected methods</option><option value="1">Projection timing</option>
            </select>
            <label class="range-toggle"><input class="fit" type="checkbox"> Full range</label>"""
    view = """
          <div class="series">
            <div class="chart">
              <canvas class="field" role="img" aria-label="Predictions for a fixed test input"></canvas>
              <div class="legend">
                <span>&#9733; Target</span><span><i class="bench-key-set"></i>Feasible set</span>
                <span class="start-label"><b class="bench-key-fail">&#10005;</b>Raw prediction</span>
              </div>
            </div>
            <div class="readout">
              <div class="target-text"></div>
              <div class="target muted"></div>
              <table class="rows" aria-label="Per-input Euclidean errors and constraint residuals">
                <thead><tr><th scope="col">Direct predictions</th><th scope="col">L₂ error</th><th scope="col">Residual</th></tr></thead>
                <tbody></tbody>
              </table>
              <div class="overlap muted"></div>
              <div class="trace-head"><strong>Residual by update</strong><span class="muted">Tolerance 10⁻⁶</span></div>
              <canvas class="resplot" role="img" aria-label="Constraint residual by update on a log scale"></canvas>
            </div>
          </div>""" if prediction else """
          <div class="legend">
            <span><i class="bench-key-pass"></i>Feasible</span><span><b class="bench-key-fail">&#215;</b>Infeasible</span>
            <span title="Estimated from 800 reference samples; the contour encloses approximately 75% of them."><i class="contour"></i>Target density</span>
          </div>
          <div class="cloud-grid"></div>"""
    return f"""
        <div class="bench-player" data-task="{task}" data-domain="{domain}" data-limit="{limit}"
             data-methods="{esc(json.dumps(methods))}" role="group" aria-label="{label} animation" hidden>
          <div class="controls">
            <h4 class="view-title">{title}</h4>{options}
          </div>
          <div class="transport">
            <button type="button" class="play">Play</button>
            <input type="range" min="0" max="{12 if prediction else 35}" step="1" class="scrub" aria-label="{label} step">
            <span class="step"></span>
          </div>{view}
        </div>"""


def build_code(data: dict) -> str:
    last_updated = data["stats"]["last_updated"]
    results = ROOT / "code" / "results"
    layout = json.loads((ROOT / "code" / "benchmarks" / "plot_layout.json").read_text(encoding="utf-8"))
    viewports = json.loads((results / "panel_viewports.json").read_text(encoding="utf-8"))
    benchmarks, jumps = {}, {}
    for task, config in layout.items():
        studies = config["studies"]
        records = {key: _bench_records(results, study["stem"], config) for key, study in studies.items()}
        jumps[task] = "\n            ".join(
            f'<a href="#benchmark-{esc(key)}" aria-label="{task.capitalize()}: {esc(study["constraint"])}">{esc(study["nav"])}</a>'
            for key, study in studies.items()
        )
        benchmarks[task] = "\n        ".join(
            _render_bench_study(
                results, task, key, study["constraint"], config, records[key], viewports[key], study["note"],
            )
            for key, study in studies.items()
        )

    body = f"""
  <main class="wrap code-page code-bench">
    <section class="page-head" aria-labelledby="code-package-heading">
      <h1 id="code-package-heading">Minimal Implementations (hcml)</h1>
      <p class="small muted">PyTorch reference implementations for hard-constrained prediction and generation.</p>
      <div class="code-resources" id="setup">
        <a class="small" href="{REPO_URL}/tree/main/code">Package on GitHub &#8599;</a>
        <a class="small" href="#benchmark-results">Benchmark results &#8595;</a>
      </div>
    </section>
    <div class="bench-content" id="benchmark-results">
      <div class="bench-nav-slot">
        <nav class="bench-jumps" aria-label="Benchmarks">
          <div class="bench-nav-group">
            <strong><a href="#prediction">Prediction</a></strong>
            {jumps["prediction"]}
          </div>
          <div class="bench-nav-group">
            <strong><a href="#generation">Generation</a></strong>
            {jumps["generation"]}
          </div>
        </nav>
      </div>
      <section class="code-section" id="prediction" aria-labelledby="code-prediction-heading">
        <h2 id="code-prediction-heading">Prediction</h2>
        <p class="bench-study-note">L₂ error measures one prediction. Test MSE averages squared errors over both coordinates and all 800 inputs. Feasibility tolerance: 10⁻⁶.</p>
        {benchmarks["prediction"]}
      </section>
      <section class="code-section" id="generation" aria-labelledby="code-generation-heading">
        <h2 id="code-generation-heading">Generation</h2>
        <p class="bench-study-note">Feasibility counts track the current step at tolerance 10⁻⁶. Sliced W₂ compares the final 800 samples with the target for that set.</p>
        {benchmarks["generation"]}
      </section>
    </div>

    <div class="bench-footer">
      <p class="small muted">Single seed (42), CPU float64, one PyTorch thread. Detailed tables report descriptive inference times: the median of 15 batches after 3 warmups, normalized per 1,000 outputs.</p>
      <div class="code-resources">
        <a class="small" href="{REPO_URL}/blob/main/code/README.md#reference-benchmarks">Reproduce the benchmarks &#8599;</a>
      </div>
    </div>
  </main>
"""
    return page_shell(
        title="Minimal Implementations (hcml)",
        description="The hcml PyTorch package and benchmarks of hard-constrained prediction and generation on convex and nonconvex sets.",
        active="code",
        depth=1,
        last_updated=last_updated,
        canonical_path="code/",
        body=body,
        extra_head=(
            reader_styles("../")
            + f'\n  <link rel="stylesheet" href="../assets/benchmark-animations.css?v={asset_ver(WEB_ASSETS_SRC / "benchmark-animations.css")}">'
        ),
        extra_scripts=(
            f'<script defer src="../assets/benchmark-animations.js?v={asset_ver(WEB_ASSETS_SRC / "benchmark-animations.js")}" '
            f'data-frames="../assets/benchmark-frames.json?v={asset_ver(WEB_ASSETS_SRC / "benchmark-frames.json")}"></script>'
        ),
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
    examples_src = ROOT / "code" / "examples"
    example_outputs = json.loads((examples_src / "expected.json").read_text(encoding="utf-8"))

    ASSETS_DST.mkdir(parents=True, exist_ok=True)
    for asset in WEB_ASSETS_SRC.glob("*"):
        if asset.name == "code-annulus-trace.svg":
            template = asset.read_text(encoding="utf-8")
            geometry = example_outputs["geometry"]
            for shape, inner in (("disk", 0.0), ("annulus", geometry["inner_radius"])):
                trace = _render_code_trace(template, geometry["generation"][shape], shape, geometry["outer_radius"], inner)
                (ASSETS_DST / f"code-{shape}-trace.svg").write_text(trace, encoding="utf-8")
        elif asset.is_file():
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

    examples_dst = ASSETS_DST / "examples"
    examples_dst.mkdir(parents=True, exist_ok=True)
    for source in examples_src.glob("*.py"):
        shutil.copy2(source, examples_dst / source.name)

    pages: dict[pathlib.Path, str] = {
        SITE_DIR / "index.html": build_home(data),
        SITE_DIR / "preprint.html": redirect_page("./"),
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
