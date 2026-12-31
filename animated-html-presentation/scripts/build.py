#!/usr/bin/env python3
"""Build a single offline HTML deck from a deck JSON file.
Usage: build.py deck.json -o deck.html   |   build.py --studio -o studio.html
"""
import argparse, html, json, sys
from pathlib import Path

ASSETS = Path(__file__).resolve().parent.parent / "assets"
CSP = ("default-src 'none'; style-src 'unsafe-inline'; script-src 'unsafe-inline'; "
       "img-src data: https: file:; base-uri 'none'; form-action 'none'")


def build(deck: dict) -> str:
    css = (ASSETS / "engine.css").read_text(encoding="utf-8")
    js = (ASSETS / "engine.js").read_text(encoding="utf-8")
    meta = deck.get("meta", {})
    data = json.dumps(deck, ensure_ascii=False).replace("<", "\\u003c")
    return (f'<!doctype html>\n<html lang="{html.escape(meta.get("lang", "en"))}">\n<head>\n'
            f'<meta charset="utf-8">\n<meta name="viewport" content="width=device-width,initial-scale=1">\n'
            f'<meta http-equiv="Content-Security-Policy" content="{CSP}">\n'
            f'<title>{html.escape(meta.get("title", "Presentation Studio"))}</title>\n<style>\n{css}</style>\n</head>\n<body>\n'
            f'<noscript>Please enable JavaScript to view this presentation.</noscript>\n'
            f'<script type="application/json" id="deck-data">{data}</script>\n<script>\n{js}</script>\n</body>\n</html>\n')


def main():
    p = argparse.ArgumentParser(description=__doc__)
    p.add_argument("deck", nargs="?")
    p.add_argument("-o", "--out", required=True)
    p.add_argument("--studio", action="store_true", help="empty deck: paste-JSON page for no-code users")
    a = p.parse_args()
    if not a.studio and not a.deck:
        p.error("give a deck.json or --studio")
    try:
        deck = json.loads((ASSETS / "templates.json").read_text(encoding="utf-8")) if a.studio else json.loads(Path(a.deck).read_text(encoding="utf-8"))
    except (OSError, json.JSONDecodeError) as e:
        sys.exit(f"Cannot read deck: {e}")
    out = Path(a.out)
    out.parent.mkdir(parents=True, exist_ok=True)
    out.write_text(build(deck), encoding="utf-8")
    print(f"Wrote {out} ({out.stat().st_size // 1024} KB)")


if __name__ == "__main__":
    main()
