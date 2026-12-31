#!/usr/bin/env python3
"""Quality gate for a deck JSON: structure, readability, citations, safety.
Usage: validate.py deck.json [--strict]   Exit 1 on errors (or on warnings with --strict).
"""
import argparse, json, re, sys
from pathlib import Path

NEEDS = {"title": [], "section": [], "closing": [], "references": [], "bullets": ["items"], "cards": ["items"],
         "compare": ["columns"], "stats": ["items"], "chart": ["kind", "labels", "values"], "flow": ["steps"],
         "timeline": ["events"], "quote": ["quote"], "code": ["code"], "table": ["headers", "rows"],
         "quiz": ["question", "options", "answer"], "tokens": ["text"], "poll": ["options"], "statement": [], "bento": ["items"], "flip": ["cards"], "image": ["src", "alt"]}
LIMITS = {"bullets": ("items", 5), "cards": ("items", 6), "compare": ("columns", 3), "stats": ("items", 4),
          "flow": ("steps", 5), "timeline": ("events", 5), "table": ("rows", 7), "quiz": ("options", 4), "poll": ("options", 5), "bento": ("items", 5), "flip": ("cards", 3),
          "chart": ("values", 8)}
THEMES = set(re.findall(r"\.theme-([\w-]+)\{", (Path(__file__).parent.parent / "assets/engine.css").read_text(encoding="utf-8")))


def check(deck, research=False):
    errors, warnings = [], []
    if not isinstance(deck, dict) or not isinstance(deck.get("slides"), list) or not deck["slides"]:
        return ["'slides' must be a non-empty list"], []
    meta = deck.get("meta", {})
    for key in ("title", "lang"):
        if not meta.get(key):
            errors.append(f"meta.{key} is required")
    if meta.get("theme", "light-pro") not in THEMES:
        errors.append(f"unknown theme {meta.get('theme')!r}; choose from {sorted(THEMES)}")
    sources = deck.get("sources", [])
    ids = [s.get("id") for s in sources]
    if len(ids) != len(set(ids)):
        errors.append("duplicate source ids")
    for s in sources:
        if not s.get("title") or not re.match(r"https?://", str(s.get("url", ""))):
            errors.append(f"source {s.get('id')}: needs a title and an http(s) url")
    used = set()
    for n, s in enumerate(deck["slides"], 1):
        t, where = s.get("type"), f"slide {n}"
        if t not in NEEDS:
            errors.append(f"{where}: unknown type {t!r}")
            continue
        missing = [k for k in NEEDS[t] if s.get(k) in (None, "", [])]
        if missing:
            errors.append(f"{where} ({t}): missing {', '.join(missing)}")
            continue
        if not s.get("title"):
            errors.append(f"{where}: every slide needs a title")
        for c in s.get("cite", []):
            used.add(c)
            if c not in ids:
                errors.append(f"{where}: cites unknown source {c!r}")
        if t in ("chart", "stats") and not s.get("cite") and not s.get("illustrative"):
            errors.append(f"{where}: numbers need 'cite' or 'illustrative': true")
        if t == "chart":
            if len(s["labels"]) != len(s["values"]):
                errors.append(f"{where}: labels and values differ in length")
            if not all(isinstance(v, (int, float)) for v in s["values"]):
                errors.append(f"{where}: chart values must be numbers")
            elif s["kind"] == "donut" and min(s["values"]) < 0:
                errors.append(f"{where}: donut cannot show negative values")
            if s["kind"] not in ("bar", "line", "donut"):
                errors.append(f"{where}: kind must be bar, line or donut")
            if not s.get("summary"):
                warnings.append(f"{where}: add a one-sentence 'summary' of the chart")
        if t == "quiz" and not (isinstance(s["answer"], int) and 0 <= s["answer"] < len(s["options"])):
            errors.append(f"{where}: 'answer' must be the index of an option (starts at 0)")
        if t == "image" and re.match(r"(?!https:|data:image/)([a-z]+:|//)", s["src"], re.I):
            errors.append(f"{where}: unsafe image src")
        if t in LIMITS and len(s[LIMITS[t][0]]) > LIMITS[t][1]:
            warnings.append(f"{where}: more than {LIMITS[t][1]} {LIMITS[t][0]}; split the slide")
        if len(s.get("title", "")) > 75:
            warnings.append(f"{where}: title over 75 characters")
        if t == "bullets" and any(len(x) > 110 for x in s["items"]):
            warnings.append(f"{where}: a bullet is over 110 characters; move detail to notes")
        proven = set()
        for e in s.get("evidence", []):
            if not e.get("claim") or e.get("source") not in ids:
                errors.append(f"{where}: evidence needs a claim and a known source id")
            if e.get("checked") not in ("page", "excerpt", "user"):
                errors.append(f"{where}: evidence 'checked' must be page, excerpt or user")
            if len(str(e.get("quote", "")).split()) >= 15:
                errors.append(f"{where}: keep evidence quotes under 15 words")
            proven.add(e.get("source"))
        if research:
            for c in s.get("cite", []):
                if c not in proven:
                    errors.append(f"{where}: cites {c!r} without an evidence entry")
            if t not in ("title", "section", "closing", "references", "quote", "statement") and len(str(s.get("title", "")).split()) < 3:
                warnings.append(f"{where}: write the title as a full takeaway sentence")
    if research:
        if sources and not meta.get("research", {}).get("date"):
            errors.append("meta.research.date is required for a researched deck")
        for s in sources:
            if s.get("type") not in ("primary", "official", "academic", "reputable", "user", "other"):
                errors.append(f"source {s.get('id')}: set 'type'")
            if not s.get("accessed"):
                errors.append(f"source {s.get('id')}: set 'accessed' date")
    for unused in [i for i in ids if i not in used]:
        warnings.append(f"source {unused!r} is never cited")
    if used and not any(s.get("type") == "references" for s in deck["slides"]):
        warnings.append("sources are cited but there is no 'references' slide")
    return errors, warnings


def main():
    p = argparse.ArgumentParser(description=__doc__)
    p.add_argument("deck")
    p.add_argument("--strict", action="store_true")
    p.add_argument("--research", action="store_true", help="require evidence for every citation")
    a = p.parse_args()
    try:
        deck = json.loads(Path(a.deck).read_text(encoding="utf-8"))
    except (OSError, json.JSONDecodeError) as e:
        sys.exit(f"ERROR cannot read deck: {e}")
    errors, warnings = check(deck, a.research)
    for e in errors:
        print("ERROR", e)
    for w in warnings:
        print("WARN ", w)
    print(f"{len(errors)} errors, {len(warnings)} warnings")
    sys.exit(1 if errors or (a.strict and warnings) else 0)


if __name__ == "__main__":
    main()
