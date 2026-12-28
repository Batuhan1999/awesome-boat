#!/usr/bin/env python3
"""Render README.md and the agent catalog from resources.csv.

Usage:
  python3 generate_readme.py          # render README.md, catalog.json, llms.txt, llms-full.txt
  python3 generate_readme.py --check  # validate + compare rendered outputs; exit 1 if any differ

Fails (exit 1) on: unknown category, duplicate ID, duplicate link, missing fields.
"""
import csv
import datetime
import difflib
import json
import sys
from pathlib import Path

try:
    import yaml
except ImportError:
    print("pip install pyyaml", file=sys.stderr)
    sys.exit(1)

ROOT = Path(__file__).parent
CSV_PATH = ROOT / "resources.csv"
CONFIG = ROOT / "config.yaml"
OUT = ROOT / "README.md"
CATALOG = ROOT / "catalog.json"
LLMS = ROOT / "llms.txt"
LLMS_FULL = ROOT / "llms-full.txt"
TICKER = ROOT / "data" / "ticker.csv"
FIELDS = ["id", "name", "category", "subcategory", "link", "author", "author_link",
          "active", "date_added", "description"]
REPO = "https://github.com/nikolas-sapa/awesome-boat"
RAW = "https://raw.githubusercontent.com/nikolas-sapa/awesome-boat/main"

PRIMITIVE_HELP = {
    "snapshot": "saved disk state",
    "fork": "copy a sandbox from a snapshot",
    "resume": "stop and start the same sandbox",
    "agent": "runs or drives a coding agent",
    "usage": "cost, spend, or limits",
    "api": "HTTP API, SDK, or CLI",
    "webhooks": "inbound event callbacks",
}


def load_config():
    cfg = yaml.safe_load(CONFIG.read_text())
    return cfg["categories"], cfg.get("intro", ""), cfg.get("note", ""), cfg.get("primitives", []), cfg.get("badges", [])


def load_rows():
    with CSV_PATH.open(newline="", encoding="utf-8") as f:
        return list(csv.DictReader(f))


def is_active(row):
    return row.get("active", "").strip().upper() == "TRUE"


def split_primitives(row):
    return [p.strip() for p in row.get("primitives", "").split(",") if p.strip()]


def validate(rows, categories, primitives=()):
    known = {c["name"] for c in categories}
    allowed = set(primitives)
    ids, links = set(), set()
    errors = []
    for i, r in enumerate(rows, 2):
        for f in ("id", "name", "category", "link", "description"):
            if not r.get(f, "").strip():
                errors.append(f"line {i}: empty required field '{f}'")
        if r["category"] not in known:
            errors.append(f"line {i}: unknown category '{r['category']}'")
        for p in split_primitives(r):
            if p not in allowed:
                errors.append(f"line {i}: unknown primitive '{p}' (allowed: {sorted(allowed)})")
        if r["id"] in ids:
            errors.append(f"line {i}: duplicate id '{r['id']}'")
        if r["link"] in links:
            errors.append(f"line {i}: duplicate link '{r['link']}'")
        ids.add(r["id"])
        links.add(r["link"])
    return errors


def active_github_repos():
    """owner/repo for active rows whose link is a github.com URL."""
    repos = set()
    if not CSV_PATH.exists():
        return repos
    with CSV_PATH.open(newline="", encoding="utf-8") as f:
        for r in csv.DictReader(f):
            if not is_active(r):
                continue
            parts = r.get("link", "").strip().rstrip("/").split("//")[-1].split("/")
            if len(parts) >= 3 and parts[0] == "github.com":
                repos.add(f"{parts[1]}/{parts[2]}")
    return repos


def load_ticker_top(max_rows=10):
    """Return (as_of_date, [rows]) for the newest ticker snapshot, or None when absent/empty.

    Inactive catalog entries stay in the historical ticker file and drop out of this ranking.
    """
    if not TICKER.exists():
        return None
    with TICKER.open(newline="", encoding="utf-8") as f:
        rows = [r for r in csv.DictReader(f) if r.get("date") and r.get("repo")]
    if not rows:
        return None
    latest = max(r["date"] for r in rows)
    allowed = active_github_repos()
    snap = [r for r in rows if r["date"] == latest and r["repo"] in allowed]
    snap.sort(key=lambda r: int(r.get("stars") or 0), reverse=True)
    return latest, snap[:max_rows]


def render_pulse(ticker):
    as_of, snap = ticker
    github_entries = 0
    with CSV_PATH.open(newline="", encoding="utf-8") as f:
        for r in csv.DictReader(f):
            if "github.com" in r.get("link", "") and is_active(r):
                github_entries += 1
    lines = ["## Ecosystem pulse", "",
             f"<sub>Top {len(snap)} GitHub-hosted entries by stars, collected nightly from the "
             f"GitHub API. As of {as_of}; {github_entries} active GitHub-hosted entries in the list.</sub>",
             "", "| Repository | Stars | Forks |", "|---|---:|---:|"]
    for r in snap:
        lines.append(f"| [{r['repo']}](https://github.com/{r['repo']}) | {r['stars']} | {r['forks']} |")
    lines.append("")
    return lines


def entry_line(r):
    """One list line: name, description, then primitives as inline-code chips."""
    tags = " ".join(f"`{p}`" for p in split_primitives(r))
    return f"- [{r['name']}]({r['link']}) — {r['description']}" + (f" {tags}" if tags else "")


def category_anchor(name):
    return name.lower().replace(" ", "-").replace("&", "").replace(",", "")


def render_category(rows):
    """Render one category. Entries with no subcategory stay visible even when siblings have one."""
    lines = []
    loose = [r for r in rows if not r.get("subcategory", "").strip()]
    subs = sorted({r["subcategory"] for r in rows if r.get("subcategory", "").strip()})
    if loose:
        for r in sorted(loose, key=lambda x: x["name"].lower()):
            lines.append(entry_line(r))
        lines.append("")
    for s in subs:
        lines += [f"### {s}", ""]
        grouped = [x for x in rows if x.get("subcategory", "") == s]
        for r in sorted(grouped, key=lambda x: x["name"].lower()):
            lines.append(entry_line(r))
        lines.append("")
    return lines


def render(rows, categories, intro, note, today=None, badges=None):
    if today is None:
        today = datetime.date.today()
    badges = badges if badges is not None else []
    active_rows = [r for r in rows if is_active(r)]
    lines = ["# awesome-boat", ""]
    lines += [b for b in badges]
    if badges:
        lines.append("")
    lines += ["[![Awesome](https://awesome.re/badge.svg)](https://awesome.re)", "",
              intro, "",
              f"<sub>{note}</sub>", "",
              "## Use this list", "",
              "Humans can browse the categories below. Agents should start with the machine-readable files, then follow [AGENTS.md](AGENTS.md) before editing.",
              "",
              f"- Agent index: [llms.txt]({RAW}/llms.txt)",
              f"- Full agent catalog: [llms-full.txt]({RAW}/llms-full.txt)",
              f"- Structured entries: [catalog.json]({RAW}/catalog.json)",
              "- Official Boat docs for agents: [llms.txt](https://docs.boat.dev/llms.txt), [docs MCP](https://docs.boat.dev/mcp), [use Boat from a coding agent](https://docs.boat.dev/ai-tools)",
              "",
              "Primitive tags, used only when the entry itself names them:",
              ""]
    for key, meaning in PRIMITIVE_HELP.items():
        lines.append(f"- `{key}`: {meaning}")
    lines.append("")
    ticker = load_ticker_top()
    if ticker:
        lines += render_pulse(ticker)
    lines += ["## Table of Contents", ""]
    for c in categories:
        n = sum(1 for r in active_rows if r["category"] == c["name"])
        lines.append(f"- [{c['name']}](#{category_anchor(c['name'])}) — {n}")
    lines += ["", "---", ""]
    for c in categories:
        sub = [r for r in active_rows if r["category"] == c["name"]]
        if not sub:
            continue
        lines += [f"## {c['name']}", ""]
        if c.get("description"):
            lines += [f"_{c['description']}_", ""]
        lines += render_category(sub)
    lines += ["---", "",
              "**Adding something?** Open a [resource issue](https://github.com/nikolas-sapa/awesome-boat/issues/new?template=recommend-resource.yml) or a PR. One line on what it does and a link is enough. See [CONTRIBUTING.md](CONTRIBUTING.md).",
              "",
              f"<sub>Descriptions are the authors' own, compressed. Snapshot discipline: stats quoted per-entry carry their capture date. {len(active_rows)} active entries. Last render: {today.isoformat()}.</sub>",
              ""]
    return "\n".join(lines)


def catalog_payload(rows, categories, primitives, today):
    entries = []
    for r in rows:
        entries.append({
            "id": r["id"],
            "name": r["name"],
            "category": r["category"],
            "subcategory": r.get("subcategory", "").strip() or None,
            "link": r["link"],
            "author": r.get("author", "").strip() or None,
            "author_link": r.get("author_link", "").strip() or None,
            "active": is_active(r),
            "date_added": r.get("date_added", "").strip() or None,
            "description": r["description"],
            "primitives": split_primitives(r),
        })
    return {
        "name": "awesome-boat",
        "homepage": REPO,
        "updated": today.isoformat(),
        "source": "resources.csv",
        "license": "CC-BY-4.0",
        "primitives": PRIMITIVE_HELP,
        "allowed_primitives": list(primitives),
        "categories": [{"name": c["name"], "description": c.get("description", "")} for c in categories],
        "counts": {
            "total": len(entries),
            "active": sum(1 for e in entries if e["active"]),
        },
        "entries": entries,
        "agent": {
            "index": f"{RAW}/llms.txt",
            "full": f"{RAW}/llms-full.txt",
            "catalog": f"{RAW}/catalog.json",
            "contribute": f"{REPO}/blob/main/AGENTS.md",
            "boat_docs_llms": "https://docs.boat.dev/llms.txt",
            "boat_docs_mcp": "https://docs.boat.dev/mcp",
        },
    }


def render_llms(rows, categories, today):
    active = [r for r in rows if is_active(r)]
    lines = [
        "# awesome-boat",
        "",
        "> Curated list of the Boat (boat.dev) ecosystem: official surfaces and public projects that run on, target, or measure Boat sandboxes.",
        "",
        "Read catalog.json for structured entries. Do not scrape the README when the catalog is available.",
        "Edit resources.csv, then run `python3 generate_readme.py`. Do not edit README.md by hand.",
        "",
        "## Agent files",
        "",
        f"- [catalog.json]({RAW}/catalog.json): every registry row, including inactive entries",
        f"- [llms-full.txt]({RAW}/llms-full.txt): active entries grouped by category",
        f"- [AGENTS.md]({REPO}/blob/main/AGENTS.md): rules for agents that add or correct entries",
        f"- [CONTRIBUTING.md]({REPO}/blob/main/CONTRIBUTING.md): human contribution path",
        "",
        "## Official Boat docs for agents",
        "",
        "- [Boat docs llms.txt](https://docs.boat.dev/llms.txt)",
        "- [Boat docs MCP](https://docs.boat.dev/mcp)",
        "- [Use Boat from a coding agent](https://docs.boat.dev/ai-tools)",
        "",
        "## Categories",
        "",
    ]
    for c in categories:
        n = sum(1 for r in active if r["category"] == c["name"])
        lines.append(f"- {c['name']}: {n}")
    lines += ["", f"Active entries: {len(active)}. Rendered: {today.isoformat()}.", ""]
    return "\n".join(lines)


def render_llms_full(rows, categories, today):
    active = [r for r in rows if is_active(r)]
    lines = [
        "# awesome-boat full catalog",
        "",
        f"Active entries as of {today.isoformat()}. Source of truth: resources.csv.",
        "",
    ]
    for c in categories:
        sub = [r for r in active if r["category"] == c["name"]]
        if not sub:
            continue
        lines += [f"## {c['name']}", ""]
        for r in sorted(sub, key=lambda x: (x.get("subcategory") or "", x["name"].lower())):
            tags = ",".join(split_primitives(r)) or "-"
            subcat = r.get("subcategory", "").strip() or "-"
            lines.append(f"- {r['id']} | {r['name']} | {subcat} | {r['link']} | {tags} | {r['description']}")
        lines.append("")
    return "\n".join(lines)


def rendered_outputs(rows, categories, intro, note, primitives, badges, today=None):
    if today is None:
        today = datetime.date.today()
    readme = render(rows, categories, intro, note, today=today, badges=badges)
    catalog = json.dumps(catalog_payload(rows, categories, primitives, today), indent=2, ensure_ascii=False) + "\n"
    llms = render_llms(rows, categories, today)
    llms_full = render_llms_full(rows, categories, today)
    return {
        OUT: readme,
        CATALOG: catalog,
        LLMS: llms,
        LLMS_FULL: llms_full,
    }


def check_outputs(outputs):
    stale = []
    for path, expected in outputs.items():
        current = path.read_text(encoding="utf-8") if path.exists() else ""
        if current != expected:
            stale.append((path, current, expected))
    return stale


def main():
    categories, intro, note, primitives, badges_cfg = load_config()
    rows = load_rows()
    errors = validate(rows, categories, primitives)
    if errors:
        print("VALIDATION FAILED:")
        for e in errors:
            print(" -", e)
        sys.exit(1)
    outputs = rendered_outputs(rows, categories, intro, note, primitives, badges_cfg)
    if "--check" in sys.argv[1:]:
        stale = check_outputs(outputs)
        if stale:
            for path, current, expected in stale:
                diff = "\n".join(difflib.unified_diff(
                    current.splitlines(), expected.splitlines(),
                    fromfile=f"{path.name} (committed)", tofile=f"{path.name} (rendered)", lineterm=""))
                print(f"{path.name} is out of date; run `make render` and commit:\n{diff}")
            sys.exit(1)
        print("OK: README.md, catalog.json, llms.txt, and llms-full.txt match the registry render")
        return
    for path, text in outputs.items():
        path.write_text(text, encoding="utf-8")
    active = sum(1 for r in rows if is_active(r))
    print(f"OK: {active} active of {len(rows)} entries -> README.md, catalog.json, llms.txt, llms-full.txt")


if __name__ == "__main__":
    main()
