#!/usr/bin/env python3
"""Write a research report (what was searched, which sources, which claim rests where).
Usage: report.py deck.json -o research-report.md"""
import argparse, json
from pathlib import Path


def cell(x):
    return str(x or "").replace("|", "\\|").replace("\n", " ")


def report(deck):
    m, r = deck.get("meta", {}), deck.get("meta", {}).get("research", {})
    out = [f"# Research report: {m.get('title', '')}", "", f"Research date: {r.get('date', 'not recorded')}", "",
           "## Searches run", *([f"- {q}" for q in r.get("queries", [])] or ["- not recorded"]), "",
           "## Limits", r.get("limits", "not recorded"), "", "## Sources", "",
           "| id | type | publisher | year | title | url | accessed |", "|---|---|---|---|---|---|---|"]
    for s in deck.get("sources", []):
        out.append("| " + " | ".join(cell(s.get(k)) for k in ("id", "type", "publisher", "year", "title", "url", "accessed")) + " |")
    out += ["", "## Claims", "", "| slide | claim | source | where | quote | checked |", "|---|---|---|---|---|---|"]
    for n, s in enumerate(deck.get("slides", []), 1):
        for e in s.get("evidence", []):
            out.append(f"| {n} | " + " | ".join(cell(e.get(k)) for k in ("claim", "source", "locator", "quote", "checked")) + " |")
        if s.get("illustrative"):
            out.append(f"| {n} | Illustrative data, not real | | | | |")
    return "\n".join(out) + "\n"


if __name__ == "__main__":
    p = argparse.ArgumentParser(description=__doc__)
    p.add_argument("deck")
    p.add_argument("-o", "--out", required=True)
    a = p.parse_args()
    Path(a.out).write_text(report(json.loads(Path(a.deck).read_text(encoding="utf-8"))), encoding="utf-8")
    print("Wrote", a.out)
