#!/usr/bin/env python3
"""Compare the local Overleaf LaTeX preprint against Hard-Constrained-ML-Survey.

Checks:
  1. Section / subsection heading alignment between preprint/Sections/*.tex and data/taxonomy.json
  2. Cited paper titles in preprint vs data/papers.csv (with LaTeX diacritic normalization)
  3. Optionally exports missing preprint citations as draft CSV + BibTeX (--export-missing DIR)

Usage:
  python3 scripts/check_preprint_sync.py
  python3 scripts/check_preprint_sync.py --preprint-dir /path/to/ACM-Survey-Submission/preprint
  python3 scripts/check_preprint_sync.py --export-missing /tmp/preprint_delta
"""

from __future__ import annotations

import argparse
import csv
import json
import pathlib
import re
import sys
import unicodedata

ROOT = pathlib.Path(__file__).resolve().parent.parent
DEFAULT_PREPRINT_DIR = pathlib.Path("/Users/lem/Dropbox/Apps/Overleaf/ACM-Survey-Submission/preprint")


def _extract_brace_group(text: str, pos: int) -> tuple[str, int] | None:
    if pos >= len(text) or text[pos] != "{":
        return None
    depth = 0
    for i in range(pos, len(text)):
        if text[i] == "{":
            depth += 1
        elif text[i] == "}":
            depth -= 1
            if depth == 0:
                return text[pos + 1 : i], i + 1
    return None


def _unwrap_texorpdfstring(text: str) -> str:
    marker = "\\texorpdfstring"
    while marker in text:
        idx = text.find(marker)
        g1 = _extract_brace_group(text, idx + len(marker))
        if not g1:
            break
        g2 = _extract_brace_group(text, g1[1])
        if not g2:
            break
        text = text[:idx] + g2[0] + text[g2[1] :]
    return text


def strip_latex_macros(text: str) -> str:
    # Strip any inline \label{...} first before removing braces
    text = re.sub(r"\\label\{[^}]*\}", "", text)
    text = _unwrap_texorpdfstring(text)
    for _ in range(4):
        text = re.sub(r"\\(?:rev|textbf|textit|emph|mathrm|text)\{([^{}]*)\}", r"\1", text)
    # Replace common LaTeX accents like \"o, \'e, \`a, \~n, \^o
    text = re.sub(r"\\[\"'\`^~=.](?:\{([A-Za-z])\}|([A-Za-z]))", lambda m: m.group(1) or m.group(2), text)
    text = re.sub(r"[{}]", "", text)
    text = unicodedata.normalize("NFKD", text).encode("ascii", "ignore").decode("ascii")
    return re.sub(r"\s+", " ", text).strip()


def norm_key(text: str) -> str:
    s = strip_latex_macros(text).lower()
    return re.sub(r"[^a-z0-9]+", " ", s).strip()


def extract_preprint_headings(preprint_dir: pathlib.Path) -> list[tuple[str, str]]:
    files = [
        "Sections/Part1.tex",
        "Sections/Part2.tex",
        "Sections/3.Application.tex",
        "Sections/3.Application_Generation_Extension.tex",
    ]
    headings: list[tuple[str, str]] = []
    for rel in files:
        p = preprint_dir / rel
        if not p.exists():
            continue
        for line in p.read_text(encoding="utf-8", errors="replace").splitlines():
            # Strip LaTeX comments and \label{...} before matching section braces
            raw = re.sub(r"(?<!\\)%.*$", "", line)
            is_generation_topic = re.search(
                r"\\label\{part2:(?:reflected|manifold|continuous-guidance|continuous-correction|search)\}", raw
            )
            raw = re.sub(r"\\label\{[^}]*\}", "", raw).strip()
            m = re.match(r"^\\(?:sub)*section\*?\{(.+)\}$", raw)
            if not m and is_generation_topic:
                m = re.match(r"^\\paragraph\{(.+)\}$", raw)
            if m:
                clean = strip_latex_macros(m.group(1))
                headings.append((rel, clean))
    return headings


def collect_taxonomy_names(taxonomy: dict) -> set[str]:
    names: set[str] = set()

    def add(heading: str) -> None:
        names.add(norm_key(re.sub(r"^\d+(?:\.\d+)*\.?\s+", "", heading)))

    def walk(nodes: list[dict]) -> None:
        for n in nodes:
            add(n["name"])
            if n.get("children"):
                walk(n["children"])

    for grp in taxonomy["groups"]:
        add(grp["title"])
        walk(grp["sections"])
    return names


def extract_preprint_citations(preprint_dir: pathlib.Path) -> dict[str, dict]:
    cited_keys: set[str] = set()
    for sub in ("Sections", "Tables"):
        d = preprint_dir / sub
        if not d.exists():
            continue
        for tf in d.rglob("*.tex"):
            txt = tf.read_text(encoding="utf-8", errors="replace")
            txt = re.sub(r"(?<!\\)%[^\n]*", "", txt)
            for m in re.finditer(r"\\cite[a-zA-Z]*\*?(?:\[[^\]]*\])*\{([^}]+)\}", txt):
                for k in m.group(1).split(","):
                    if k.strip():
                        cited_keys.add(k.strip())

    bib_paths = [preprint_dir.parent / "shared" / "reference.bib", preprint_dir / "references_generation.bib"]
    combined = "\n\n".join(p.read_text(encoding="utf-8", errors="replace") for p in bib_paths if p.exists())
    entries = [c.strip() for c in re.split(r"\n(?=@\w+\{)", combined.strip()) if c.strip()]

    cited_by_norm: dict[str, dict] = {}
    for entry in entries:
        km = re.match(r"@\w+\{\s*([^,\s]+),", entry)
        if not km:
            continue
        key = km.group(1)
        if key not in cited_keys:
            continue
        tm = re.search(r"\btitle\s*=\s*(?:\{((?:[^{}]|\{[^{}]*\})*)\}|\"([^\"]*)\")", entry, re.I | re.S)
        ym = re.search(r"\byear\s*=\s*[\{\" ]*(\d{4})", entry, re.I)
        um = re.search(r"\burl\s*=\s*(?:\{([^}]*)\}|\"([^\"]*)\")", entry, re.I)
        dm = re.search(r"\bdoi\s*=\s*(?:\{([^}]*)\}|\"([^\"]*)\")", entry, re.I)
        if not tm:
            continue
        title = re.sub(r"\s+", " ", (tm.group(1) or tm.group(2))).strip()
        year = ym.group(1) if ym else ""
        url = (um.group(1) or um.group(2)).strip() if um else ""
        if not url and dm:
            doi = (dm.group(1) or dm.group(2)).strip()
            url = doi if doi.startswith("http") else f"https://doi.org/{doi}"
        cited_by_norm[norm_key(title)] = {
            "key": key,
            "title": strip_latex_macros(title),
            "year": year,
            "url": url,
            "raw": entry,
        }
    return cited_by_norm


def main() -> int:
    parser = argparse.ArgumentParser(description="Check alignment between Overleaf preprint and companion repo")
    parser.add_argument("--preprint-dir", type=pathlib.Path, default=DEFAULT_PREPRINT_DIR)
    parser.add_argument("--export-missing", type=pathlib.Path, default=None, help="Directory to export missing paper drafts")
    args = parser.parse_args()

    if not args.preprint_dir.exists():
        print(f"Preprint directory not found: {args.preprint_dir}", file=sys.stderr)
        return 1

    taxonomy = json.loads((ROOT / "data" / "taxonomy.json").read_text(encoding="utf-8"))
    tax_names = collect_taxonomy_names(taxonomy)
    headings = extract_preprint_headings(args.preprint_dir)

    print("=== 1. TAXONOMY HEADING ALIGNMENT ===")
    mismatched = []
    for rel, h in headings:
        if norm_key(h) not in tax_names:
            # Allow parenthetical abbreviations like "Optimal Power Flow (OPF)"
            no_paren = re.sub(r"\s*\([^)]*\)", "", h).strip()
            if norm_key(no_paren) not in tax_names:
                mismatched.append((rel, h))
    if not mismatched:
        print(f"OK: all {len(headings)} preprint section headings align with data/taxonomy.json.")
    else:
        print(f"DRIFT ({len(mismatched)} headings not in data/taxonomy.json):")
        for rel, h in mismatched:
            print(f"  - [{rel}] {h}")

    with (ROOT / "data" / "papers.csv").open(encoding="utf-8", newline="") as fh:
        repo_rows = list(csv.DictReader(fh))
    repo_by_norm = {norm_key(r["title"]): r for r in repo_rows}
    preprint_by_norm = extract_preprint_citations(args.preprint_dir)

    overlap = set(repo_by_norm) & set(preprint_by_norm)
    only_repo = sorted(set(repo_by_norm) - set(preprint_by_norm))
    only_preprint = sorted(set(preprint_by_norm) - set(repo_by_norm))

    print("\n=== 2. CITATION COVERAGE ===")
    print(f"Companion repo unique papers: {len(repo_by_norm)}")
    print(f"Preprint cited unique papers: {len(preprint_by_norm)}")
    print(f"Matched overlap:              {len(overlap)}")
    print(f"In repo only (not cited):     {len(only_repo)}")
    for nt in only_repo:
        r = repo_by_norm[nt]
        print(f"  - [{r['year']}] {r['title']} ({r['section']})")
    print(f"In preprint only (not in repo): {len(only_preprint)} (includes foundational/background refs)")

    recent_missing = [preprint_by_norm[nt] for nt in only_preprint if preprint_by_norm[nt]["year"] >= "2024"]
    if recent_missing:
        print(f"  Recent (2024+) cited in preprint but not in repo: {len(recent_missing)}")
        for item in sorted(recent_missing, key=lambda x: (x["year"], x["title"])):
            print(f"    * [{item['year']}] {item['title']} ({item['key']})")

    if args.export_missing:
        args.export_missing.mkdir(parents=True, exist_ok=True)
        csv_out = args.export_missing / "missing_papers_draft.csv"
        bib_out = args.export_missing / "missing_papers_draft.bib"
        with csv_out.open("w", encoding="utf-8", newline="") as fh:
            w = csv.DictWriter(fh, fieldnames=["section", "keywords", "title", "venue", "year", "url"], lineterminator="\n")
            w.writeheader()
            for nt in only_preprint:
                it = preprint_by_norm[nt]
                w.writerow({"section": "TODO", "keywords": "TODO", "title": it["title"], "venue": "TODO", "year": it["year"], "url": it["url"]})
        bib_out.write_text("\n\n".join(preprint_by_norm[nt]["raw"] for nt in only_preprint) + "\n", encoding="utf-8")
        print(f"\nExported drafts to {csv_out} and {bib_out}")

    return 0


if __name__ == "__main__":
    sys.exit(main())
