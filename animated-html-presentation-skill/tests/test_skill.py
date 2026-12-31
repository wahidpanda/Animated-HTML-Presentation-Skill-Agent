import json, re, sys, unittest
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
SKILL = ROOT / "skills/animated-html-presentation"
sys.path.insert(0, str(SKILL / "scripts"))
from build import build  # noqa: E402
from validate import check  # noqa: E402

DECKS = sorted((ROOT / "examples").rglob("*.json"))


def lum(c):
    v = [int(c[i:i + 2], 16) / 255 for i in (1, 3, 5)]
    v = [x / 12.92 if x <= 0.04045 else ((x + 0.055) / 1.055) ** 2.4 for x in v]
    return 0.2126 * v[0] + 0.7152 * v[1] + 0.0722 * v[2]


class SkillTests(unittest.TestCase):
    def test_frontmatter(self):
        fm = (SKILL / "SKILL.md").read_text(encoding="utf-8").split("---")[1]
        d = dict(line.split(": ", 1) for line in fm.strip().splitlines())
        self.assertEqual(d["name"], SKILL.name)
        self.assertRegex(d["name"], r"^[a-z0-9-]{1,64}$")
        self.assertLessEqual(len(d["description"]), 1024)
        self.assertLessEqual(set(d), {"name", "description", "license"})

    def test_links(self):
        for md in ROOT.rglob("*.md"):
            for link in re.findall(r"\]\((?!https?:|#)([^)]+)\)", md.read_text(encoding="utf-8")):
                self.assertTrue((md.parent / link).exists(), f"{md.name}: {link}")

    def test_examples_valid_and_current(self):
        for f in DECKS:
            deck = json.loads(f.read_text(encoding="utf-8"))
            self.assertEqual(check(deck), ([], []), f.name)
            if f.parent.name == "examples":
                self.assertEqual(check(deck, research=True), ([], []), f.name)
            self.assertEqual(build(deck), f.with_suffix(".html").read_text(encoding="utf-8"), f"rebuild {f.name}")

    def test_validator_rejects_bad_decks(self):
        bad = {"meta": {"title": "t", "lang": "en"}, "slides": [
            {"type": "chart", "title": "c", "kind": "bar", "labels": ["a"], "values": [1, 2]},
            {"type": "image", "title": "i", "src": "javascript:alert(1)", "alt": "x"},
            {"type": "bullets", "title": "b", "items": ["x"], "cite": ["ghost"]}]}
        text = " ".join(check(bad)[0])
        for part in ("illustrative", "differ in length", "unsafe image", "unknown source"):
            self.assertIn(part, text)

    def test_build_escapes_and_stays_offline(self):
        evil = "</script><script>alert(1)</script>"
        out = build({"meta": {"title": evil}, "slides": [{"type": "title", "title": evil}]})
        self.assertNotIn(evil, out)
        self.assertNotRegex(out, r"<(script|link)[^>]+(src|href)=")
        js = (SKILL / "assets/engine.js").read_text(encoding="utf-8")
        self.assertNotRegex(js, r"innerHTML|eval\(|document\.write")

    def test_theme_contrast(self):
        css = (SKILL / "assets/engine.css").read_text(encoding="utf-8")
        themes = re.findall(r"\.theme-([\w-]+)\{([^}]+)\}", css)
        self.assertEqual(len([n for n, _ in themes if n != "studio"]), 18)
        for name, body in themes:
            t = dict(re.findall(r"--(bg|surface|fg|muted|accent):(#\w{6})", body))
            for fg in ("fg", "muted", "accent"):
                for bg in ("bg", "surface"):
                    a, b = sorted((lum(t[fg]), lum(t[bg])), reverse=True)
                    self.assertGreaterEqual((a + .05) / (b + .05), 4.5, f"{name} {fg}/{bg}")

    def test_quote_checker(self):
        from verify_sources import public, verify
        deck = {"sources": [{"id": "a", "url": "https://example.org"}],
                "slides": [{"evidence": [{"source": "a", "quote": "water boils"}, {"source": "a", "quote": "fish fly"}]}]}
        status = [r[1] for r in verify(deck, get=lambda u: "<p>Water <b>boils</b></p>")]
        self.assertEqual(status, ["QUOTE FOUND", "QUOTE MISSING"])
        with self.assertRaises(ValueError):
            public("http://127.0.0.1/")

    def test_pptx_export(self):
        try:
            from pptx import Presentation
            from to_pptx import export
        except ImportError:
            self.skipTest("python-pptx not installed")
        for f in DECKS:
            deck = json.loads(f.read_text(encoding="utf-8"))
            out = Path("/tmp") / (f.stem + ".pptx")
            export(deck, out)
            self.assertEqual(len(Presentation(out).slides), len(deck["slides"]), f.name)


if __name__ == "__main__":
    unittest.main()
