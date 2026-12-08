#!/usr/bin/env python3
"""Single-source-of-truth sync and validation for Hard-Constrained-ML-Survey.

Reads:
  - data/taxonomy.json
  - data/papers.csv
  - data/references.bib

Generates:
  - data/method_timeline.csv
  - docs/papers/{surveys,prediction,generation,applications}.md
  - site/data/papers.json

Validates:
  - CSV schema, taxonomy section membership, URLs, duplicates, BibTeX linkage
  - README.md paper counts
  - Internal Markdown links, heading anchors, image paths, and unreferenced docs/figures
"""

from __future__ import annotations

import argparse
import csv
import datetime
import json
import pathlib
import re
import subprocess
import sys
import unicodedata
from collections import Counter, defaultdict

ROOT = pathlib.Path(__file__).resolve().parent.parent
DATA_DIR = ROOT / "data"
DOCS_DIR = ROOT / "docs"
SITE_DATA_DIR = ROOT / "site" / "data"


def norm_title(text: str) -> str:
    text = re.sub(r"\\[\"'\`^~=.](?:\{([A-Za-z])\}|([A-Za-z]))", lambda m: m.group(1) or m.group(2), text)
    text = re.sub(r"[{}]", "", text)
    text = unicodedata.normalize("NFKD", text).encode("ascii", "ignore").decode("ascii")
    text = re.sub(r"[^a-z0-9]+", " ", text.lower()).strip()
    return text


def gh_slug(heading: str) -> str:
    s = heading.strip().lower()
    s = re.sub(r"`", "", s)
    s = re.sub(r"\[([^\]]+)\]\([^)]+\)", r"\1", s)
    s = re.sub(r"[^\w\s-]", "", s)
    s = re.sub(r"\s+", "-", s)
    return s


def md_escape_cell(text: str) -> str:
    return text.replace("|", "\\|").strip()


def md_escape_link_text(text: str) -> str:
    return text.replace("[", "\\[").replace("]", "\\]").replace("|", "\\|").strip()


def load_taxonomy() -> dict:
    return json.loads((DATA_DIR / "taxonomy.json").read_text(encoding="utf-8"))


def load_site_meta() -> dict:
    return json.loads((DATA_DIR / "site_meta.json").read_text(encoding="utf-8"))


def get_last_updated() -> str:
    """Use latest git commit date (YYYY-MM-DD) so workflow reruns don't churn the timestamp."""
    try:
        out = subprocess.check_output(
            ["git", "-C", str(ROOT), "log", "-1", "--format=%cs"],
            text=True,
            stderr=subprocess.DEVNULL,
        ).strip()
        if re.match(r"^\d{4}-\d{2}-\d{2}$", out):
            return out
    except Exception:
        pass
    return datetime.date.today().isoformat()


def sync_readme(rows: list[dict], taxonomy: dict, meta: dict) -> None:
    """Update auto-managed counts, preprint status, and citation blocks in README.md."""
    readme_path = ROOT / "README.md"
    txt = readme_path.read_text(encoding="utf-8")

    unique_total = len({norm_title(r["title"]) for r in rows})
    by_group: dict[str, set[str]] = defaultdict(set)
    for r in rows:
        gid = r["section"].split(".")[0].strip()
        by_group[gid].add(norm_title(r["title"]))

    # Update total unique papers phrase
    txt = re.sub(r"\*\*\d+ papers on hard-constrained machine learning\*\*", f"**{unique_total} papers on hard-constrained machine learning**", txt)

    # Update each section count in Browse Papers table
    for grp in taxonomy["groups"]:
        cnt = len(by_group[grp["id"]])
        pattern = re.escape(f"**[{grp['title']}]({grp['file']})** · ") + r"\d+ papers"
        replacement = f"**[{grp['title']}]({grp['file']})** · {cnt} papers"
        txt = re.sub(pattern, replacement, txt)

    # Update auto-managed preprint status line if marker present
    pre = meta.get("preprint", {})
    status_text = (pre.get("status") or "Survey preprint available soon").strip().rstrip(".")
    if pre.get("url"):
        status_md = f"**[Survey preprint]({pre['url'].strip()})** ({status_text})." if status_text else f"**[Survey preprint]({pre['url'].strip()})** is available."
    else:
        status_md = f"**{status_text}.**"
    txt = re.sub(
        r"(<!-- AUTO:PREPRINT_STATUS -->).*?(<!-- /AUTO:PREPRINT_STATUS -->)",
        lambda m: f"{m.group(1)}{status_md}{m.group(2)}",
        txt,
        flags=re.S,
    )

    # Update auto-managed citation section if marker present
    if pre.get("paper_bibtex"):
        cite_md = (
            f"If you use this survey or literature index, please cite:\n\n"
            f"```bibtex\n{pre['paper_bibtex'].strip()}\n```"
        )
    else:
        cite_md = (
            "The survey citation will be added when the preprint is available.\n\n"
            "<details>\n<summary>Repository BibTeX</summary>\n\n"
            f"```bibtex\n{meta.get('repo_bibtex', '').strip()}\n```\n\n</details>"
        )
    txt = re.sub(
        r"(<!-- AUTO:CITATION -->).*?(<!-- /AUTO:CITATION -->)",
        lambda m: f"{m.group(1)}\n{cite_md}\n{m.group(2)}",
        txt,
        flags=re.S,
    )

    readme_path.write_text(txt, encoding="utf-8")


def iter_leaves(nodes: list[dict], group_id: str, parents: list[str] | None = None):
    parents = parents or []
    for node in nodes:
        if node.get("leaf"):
            yield node, group_id, parents
        if node.get("children"):
            yield from iter_leaves(node["children"], group_id, parents + [node["name"]])


def parse_bibtex(bib_path: pathlib.Path) -> tuple[dict[str, dict], dict[str, str]]:
    """Return (by_norm_title -> {key, raw}, by_key -> raw)."""
    text = bib_path.read_text(encoding="utf-8")
    raw_entries = [chunk.strip() for chunk in re.split(r"\n(?=@\w+\{)", text.strip()) if chunk.strip()]
    by_norm_title: dict[str, dict] = {}
    by_key: dict[str, str] = {}
    for entry in raw_entries:
        km = re.match(r"@\w+\{([^,\s]+),", entry)
        if not km:
            continue
        key = km.group(1)
        by_key[key] = entry
        tm = re.search(r"\btitle\s*=\s*(?:\{((?:[^{}]|\{[^{}]*\})*)\}|\"([^\"]*)\")", entry, re.I | re.S)
        if tm:
            raw_title = re.sub(r"\s+", " ", (tm.group(1) or tm.group(2))).strip()
            by_norm_title[norm_title(raw_title)] = {"key": key, "raw": entry, "title": raw_title}
    return by_norm_title, by_key


def load_and_validate_csv(taxonomy: dict) -> tuple[list[dict], list[str]]:
    errors: list[str] = []
    valid_sections: dict[str, str] = {}
    section_order: dict[str, int] = {}
    idx = 0
    for grp in taxonomy["groups"]:
        for leaf, gid, _ in iter_leaves(grp["sections"], grp["id"]):
            valid_sections[leaf["name"]] = gid
            section_order[leaf["name"]] = idx
            idx += 1

    with (DATA_DIR / "papers.csv").open(encoding="utf-8", newline="") as fh:
        rows = list(csv.DictReader(fh))

    required = ["section", "keywords", "title", "venue", "year", "url"]
    seen_pairs: set[tuple[str, str]] = set()
    for lineno, r in enumerate(rows, start=2):
        for col in required:
            if not (r.get(col) or "").strip():
                errors.append(f"data/papers.csv:{lineno}: missing required column '{col}'")
        sec = r["section"].strip()
        if sec not in valid_sections:
            errors.append(f"data/papers.csv:{lineno}: unknown section '{sec}' (not in taxonomy.json)")
        url = r["url"].strip()
        if url and not url.startswith(("http://", "https://")):
            errors.append(f"data/papers.csv:{lineno}: invalid URL '{url}'")
        try:
            int(r["year"].strip())
        except ValueError:
            errors.append(f"data/papers.csv:{lineno}: non-integer year '{r['year']}'")
        pair = (sec, r["title"].strip().lower())
        if pair in seen_pairs:
            errors.append(f"data/papers.csv:{lineno}: duplicate (section, title) = {pair}")
        seen_pairs.add(pair)

    return rows, errors


def write_method_timeline(rows: list[dict], taxonomy: dict) -> None:
    section_order: dict[str, int] = {}
    idx = 0
    for grp in taxonomy["groups"]:
        for leaf, _, _ in iter_leaves(grp["sections"], grp["id"]):
            section_order[leaf["name"]] = idx
            idx += 1

    ordered = sorted(
        rows,
        key=lambda r: (
            int(r["year"].strip()),
            section_order.get(r["section"].strip(), 999),
            r["title"].strip().lower(),
        ),
    )
    fieldnames = ["section", "keywords", "title", "venue", "year", "url"]
    with (DATA_DIR / "method_timeline.csv").open("w", encoding="utf-8", newline="") as fh:
        writer = csv.DictWriter(fh, fieldnames=fieldnames, lineterminator="\n")
        writer.writeheader()
        for r in ordered:
            writer.writerow({k: r[k].strip() for k in fieldnames})


def render_toc(nodes: list[dict], depth: int = 0) -> list[str]:
    lines: list[str] = []
    for node in nodes:
        indent = "  " * depth
        lines.append(f"{indent}- [{node['name']}](#{gh_slug(node['name'])})")
        if node.get("children"):
            lines.extend(render_toc(node["children"], depth + 1))
    return lines


def render_table(papers: list[dict]) -> list[str]:
    lines = [
        "| # | Keywords | Paper | Venue | Year |",
        "|---:|---|---|---|---:|",
    ]
    sorted_papers = sorted(papers, key=lambda r: (int(r["year"]), r["title"].lower()))
    for i, r in enumerate(sorted_papers, start=1):
        kw = md_escape_cell(r["keywords"])
        title = md_escape_link_text(r["title"])
        url = r["url"].strip()
        venue = md_escape_cell(r["venue"])
        year = r["year"].strip()
        lines.append(f"| {i} | {kw} | [{title}]({url}) | {venue} | {year} |")
    return lines


def render_section_nodes(nodes: list[dict], by_section: dict[str, list[dict]], is_single_root: bool) -> list[str]:
    lines: list[str] = []
    for node in nodes:
        if not is_single_root:
            hashes = "#" * node["level"]
            lines.append(f"{hashes} {node['name']}")
            lines.append("")
        if node.get("leaf"):
            papers = by_section.get(node["name"], [])
            lines.extend(render_table(papers))
            lines.append("")
            if not is_single_root:
                lines.append("[Back to contents](#contents) · [All categories](../../README.md#browse-papers)")
                lines.append("")
        if node.get("children"):
            lines.extend(render_section_nodes(node["children"], by_section, is_single_root=False))
    return lines


def write_paper_markdowns(rows: list[dict], taxonomy: dict) -> None:
    by_section: dict[str, list[dict]] = defaultdict(list)
    for r in rows:
        by_section[r["section"].strip()].append(r)

    groups = taxonomy["groups"]
    for grp in groups:
        nav_parts = ["[Home](../../README.md#browse-papers)"]
        for other in groups:
            if other["id"] == grp["id"]:
                continue
            nav_parts.append(f"[{other['short_title']}]({other['slug']}.md)")
        nav_line = " · ".join(nav_parts)

        is_single_root = len(grp["sections"]) == 1 and grp["sections"][0].get("leaf", False)
        out: list[str] = [
            f"# {grp['title']}",
            "",
            nav_line,
            "",
            grp["intro"],
            "",
        ]
        if not is_single_root:
            out.append("## Contents")
            out.append("")
            out.extend(render_toc(grp["sections"]))
            out.append("")

        out.extend(render_section_nodes(grp["sections"], by_section, is_single_root=is_single_root))
        out.append(f"[Back to top](#{gh_slug(grp['title'])}) · [All categories](../../README.md#browse-papers)")
        out.append("")

        target = ROOT / grp["file"]
        target.write_text("\n".join(out), encoding="utf-8")


def write_site_papers_json(rows: list[dict], taxonomy: dict, bib_by_norm: dict[str, dict], site_meta: dict) -> list[str]:
    warnings: list[str] = []
    leaf_meta: dict[str, dict] = {}
    for grp in taxonomy["groups"]:
        for leaf, gid, parents in iter_leaves(grp["sections"], grp["id"]):
            leaf_meta[leaf["name"]] = {
                "group_id": gid,
                "group_slug": grp["slug"],
                "group_title": grp["short_title"],
                "code": leaf["code"],
                "parents": parents,
            }

    # Aggregate unique papers while preserving multi-section memberships
    grouped: dict[str, dict] = {}
    for r in rows:
        nt = norm_title(r["title"])
        sec = r["section"].strip()
        lmeta = leaf_meta[sec]
        if nt not in grouped:
            bib = bib_by_norm.get(nt)
            if not bib:
                warnings.append(f"No BibTeX match for title: {r['title']}")
            grouped[nt] = {
                "id": bib["key"] if bib else re.sub(r"[^a-z0-9]+", "-", nt)[:48],
                "title": r["title"].strip(),
                "venue": r["venue"].strip(),
                "year": int(r["year"].strip()),
                "url": r["url"].strip(),
                "keywords": [r["keywords"].strip()],
                "sections": [sec],
                "section_codes": [lmeta["code"]],
                "groups": [lmeta["group_slug"]],
                "bibtex": bib["raw"] if bib else "",
            }
        else:
            item = grouped[nt]
            if sec not in item["sections"]:
                item["sections"].append(sec)
            if lmeta["code"] not in item["section_codes"]:
                item["section_codes"].append(lmeta["code"])
            if lmeta["group_slug"] not in item["groups"]:
                item["groups"].append(lmeta["group_slug"])
            kw = r["keywords"].strip()
            if kw not in item["keywords"]:
                item["keywords"].append(kw)

    papers_list = sorted(grouped.values(), key=lambda p: (-p["year"], p["title"].lower()))

    # Count per group, section, and year (unique papers per year)
    group_counts: dict[str, int] = {}
    section_counts: dict[str, int] = Counter(r["section"].strip() for r in rows)
    year_counts: dict[str, int] = Counter(str(p["year"]) for p in papers_list)
    for grp in taxonomy["groups"]:
        gslug = grp["slug"]
        group_counts[gslug] = sum(1 for p in papers_list if gslug in p["groups"])

    last_updated = get_last_updated()

    payload = {
        "generated_from": "data/papers.csv + data/references.bib + data/taxonomy.json + data/site_meta.json",
        "meta": site_meta,
        "stats": {
            "last_updated": last_updated,
            "unique_papers": len(papers_list),
            "total_listings": len(rows),
            "group_counts": group_counts,
            "section_counts": dict(section_counts),
            "year_counts": dict(sorted(year_counts.items())),
            "min_year": min(p["year"] for p in papers_list),
            "max_year": max(p["year"] for p in papers_list),
            "venues": sorted({p["venue"] for p in papers_list}),
        },
        "taxonomy": taxonomy["groups"],
        "papers": papers_list,
    }
    SITE_DATA_DIR.mkdir(parents=True, exist_ok=True)
    (SITE_DATA_DIR / "papers.json").write_text(
        json.dumps(payload, ensure_ascii=False, indent=2) + "\n", encoding="utf-8"
    )
    return warnings


def validate_repo_links_and_counts(rows: list[dict], taxonomy: dict) -> list[str]:
    errors: list[str] = []
    unique_total = len({norm_title(r["title"]) for r in rows})
    by_group: dict[str, set[str]] = defaultdict(set)
    for r in rows:
        gid = r["section"].split(".")[0].strip()
        by_group[gid].add(norm_title(r["title"]))

    readme = (ROOT / "README.md").read_text(encoding="utf-8")
    if f"**{unique_total} papers" not in readme:
        errors.append(f"README.md total paper count mismatch (expected '**{unique_total} papers')")
    for grp in taxonomy["groups"]:
        expected = len(by_group[grp["id"]])
        marker = f"**[{grp['title']}]({grp['file']})** · {expected} papers"
        if marker not in readme:
            errors.append(f"README.md missing or stale count for '{grp['title']}' (expected '{marker}')")

    # Validate all internal markdown links & anchors
    md_files = sorted(p for p in ROOT.rglob("*.md") if ".git" not in p.parts and "site" not in p.parts)
    anchors: dict[pathlib.Path, set[str]] = {}
    for f in md_files:
        txt = f.read_text(encoding="utf-8", errors="replace")
        file_anchors: set[str] = set()
        seen: dict[str, int] = {}
        for line in txt.splitlines():
            m = re.match(r"^#{1,6}\s+(.*)$", line)
            if m:
                slug = gh_slug(m.group(1))
                if slug in seen:
                    seen[slug] += 1
                    file_anchors.add(f"{slug}-{seen[slug]}")
                else:
                    seen[slug] = 0
                    file_anchors.add(slug)
            for am in re.finditer(r"<a\s+(?:name|id)=[\"']([^\"']+)[\"']", line):
                file_anchors.add(am.group(1))
        anchors[f.resolve()] = file_anchors

    referenced: set[pathlib.Path] = set()
    for f in md_files:
        raw_txt = f.read_text(encoding="utf-8", errors="replace")
        # Strip fenced code blocks and inline code spans before scanning links
        txt = re.sub(r"```.*?```", "", raw_txt, flags=re.S)
        txt = re.sub(r"`[^`\n]+`", "", txt)
        for m in re.finditer(r"!?\[[^\]]*\]\(([^)]+)\)", txt):
            raw = m.group(1).strip().split()[0]
            if raw.startswith(("http://", "https://", "mailto:")):
                continue
            if raw.startswith("#"):
                target = f.resolve()
                frag = raw[1:]
            else:
                parts = raw.split("#", 1)
                target = (f.parent / parts[0]).resolve()
                frag = parts[1] if len(parts) > 1 else None
            if not target.exists():
                errors.append(f"Broken link in {f.relative_to(ROOT)}: {raw}")
            else:
                referenced.add(target)
                if frag and target.suffix == ".md" and frag not in anchors.get(target, set()):
                    errors.append(f"Broken anchor in {f.relative_to(ROOT)}: {raw}")
        for m in re.finditer(r"(?:src|srcset|href)=[\"']([^\"']+)[\"']", txt):
            raw = m.group(1).strip()
            if raw.startswith(("http://", "https://", "mailto:", "#")):
                continue
            parts = raw.split("#", 1)
            target = (f.parent / parts[0]).resolve()
            if not target.exists():
                errors.append(f"Broken asset/href in {f.relative_to(ROOT)}: {raw}")
            else:
                referenced.add(target)

    # Check orphaned docs or figures
    for f in sorted(ROOT.rglob("*")):
        if ".git" in f.parts or "site" in f.parts or "scripts" in f.parts or ".github" in f.parts or "web" in f.parts or "code" in f.parts:
            continue
        if f.is_dir():
            continue
        if f.name in ("README.md", "LICENSE", "CITATION.cff", ".gitignore", ".DS_Store", "taxonomy.json", "site_meta.json"):
            continue
        if f.resolve() not in referenced:
            errors.append(f"Unreferenced file: {f.relative_to(ROOT)}")

    return errors


def main() -> int:
    parser = argparse.ArgumentParser(description="Sync and validate Hard-Constrained-ML-Survey")
    parser.add_argument("--check", action="store_true", help="Validate only without rewriting generated files")
    args = parser.parse_args()

    taxonomy = load_taxonomy()
    meta = load_site_meta()
    rows, errors = load_and_validate_csv(taxonomy)
    bib_by_norm, _ = parse_bibtex(DATA_DIR / "references.bib")

    if not args.check and not errors:
        write_method_timeline(rows, taxonomy)
        write_paper_markdowns(rows, taxonomy)
        sync_readme(rows, taxonomy, meta)
        bib_warnings = write_site_papers_json(rows, taxonomy, bib_by_norm, meta)
        for w in bib_warnings:
            print(f"[WARN] {w}")

    errors.extend(validate_repo_links_and_counts(rows, taxonomy))
    if errors:
        print(f"Validation FAILED ({len(errors)} issues):")
        for e in errors:
            print(f"  - {e}")
        return 1

    unique_count = len({norm_title(r["title"]) for r in rows})
    print(f"Validation PASSED: {unique_count} unique papers ({len(rows)} total listings), 0 link/count/orphan errors.")
    return 0


if __name__ == "__main__":
    sys.exit(main())
