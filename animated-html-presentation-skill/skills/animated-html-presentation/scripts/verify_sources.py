#!/usr/bin/env python3
"""Open every source URL in a deck and check that each evidence quote is really on the page.
Usage: verify_sources.py deck.json [-o verification.md]     Exit 1 if a quote is missing.
It proves the words exist at that address, NOT that the slide's claim follows from them.
"""
import argparse, html, ipaddress, json, re, socket, sys
from pathlib import Path
from urllib.parse import urlparse
from urllib.request import HTTPRedirectHandler, Request, build_opener

MAX = 8_000_000


def public(url):
    u = urlparse(url)
    if u.scheme not in ("http", "https") or not u.hostname:
        raise ValueError("not an http(s) address")
    for info in socket.getaddrinfo(u.hostname, None):
        if not ipaddress.ip_address(info[4][0]).is_global:
            raise ValueError("private or local address refused")


class Safe(HTTPRedirectHandler):
    def redirect_request(self, req, fp, code, msg, headers, newurl):
        public(newurl)
        return super().redirect_request(req, fp, code, msg, headers, newurl)


def fetch(url):
    public(url)
    with build_opener(Safe).open(Request(url, headers={"User-Agent": "deck-source-check/1.0"}), timeout=20) as r:
        if "pdf" in r.headers.get("Content-Type", ""):
            raise ValueError("PDF: check by hand")
        return r.read(MAX).decode(r.headers.get_content_charset() or "utf-8", "replace")


def norm(s):
    s = html.unescape(re.sub(r"<(script|style)\b.*?</\1>|<[^>]+>", " ", s, flags=re.S | re.I))
    return " ".join(re.findall(r"\w+", s.casefold()))


def verify(deck, get=fetch):
    pages, rows = {}, []
    quotes = {}
    for s in deck.get("slides", []):
        for e in s.get("evidence", []):
            quotes.setdefault(e.get("source"), []).append(e.get("quote"))
    for src in deck.get("sources", []):
        try:
            pages[src["id"]] = norm(get(src["url"]))
        except Exception as ex:  # any network or decoding failure is reported, never hidden
            rows.append((src["id"], "UNREACHABLE", f"{type(ex).__name__}: {ex}"))
            continue
        wanted = [q for q in quotes.get(src["id"], []) if q]
        if not wanted:
            rows.append((src["id"], "REACHABLE, NO QUOTE", "check the claim by hand"))
        for q in wanted:
            rows.append((src["id"], "QUOTE FOUND" if f" {norm(q)} " in f" {pages[src['id']]} " else "QUOTE MISSING", q))
    return rows


def main():
    p = argparse.ArgumentParser(description=__doc__)
    p.add_argument("deck")
    p.add_argument("-o", "--out")
    a = p.parse_args()
    rows = verify(json.loads(Path(a.deck).read_text(encoding="utf-8")))
    text = "# Source verification\n\n" + "".join(f"- `{i}` **{status}**: {detail}\n" for i, status, detail in rows)
    print(text)
    if a.out:
        Path(a.out).write_text(text, encoding="utf-8")
    sys.exit(1 if any(r[1] == "QUOTE MISSING" for r in rows) else 0)


if __name__ == "__main__":
    main()
