#!/usr/bin/env python3
"""Export a deck JSON to an EDITABLE PowerPoint (native text, tables, charts, notes).
Animations and interactions are not carried over. Needs: pip install python-pptx
Usage: to_pptx.py deck.json -o deck.pptx"""
import argparse, json, re
from pathlib import Path
from pptx import Presentation
from pptx.chart.data import CategoryChartData
from pptx.dml.color import RGBColor
from pptx.enum.chart import XL_CHART_TYPE
from pptx.enum.shapes import MSO_SHAPE
from pptx.util import Inches, Pt

CSS = (Path(__file__).parent.parent / "assets/engine.css").read_text(encoding="utf-8")


def colors(name):
    body = re.search(r"\.theme-%s\{([^}]+)\}" % re.escape(name), CSS) or re.search(r"\.theme-light-pro\{([^}]+)\}", CSS)
    return {k: RGBColor.from_string(v) for k, v in re.findall(r"--(bg|surface|fg|muted|accent):#(\w{6})", body.group(1))}


def lines(s):
    """Text lines for the slide body. Interactive types become readable static text."""
    t = s["type"]
    if t == "bullets": return s["items"]
    if t in ("cards", "bento"): return [f"{c['title']}: {c['text']}" for c in s["items"]]
    if t == "compare": return [f"{c['title']}: {'; '.join(c['items'])}" for c in s["columns"]]
    if t == "stats": return [f"{x.get('prefix', '')}{x['value']}{x.get('suffix', '')}  {x['label']}" for x in s["items"]]
    if t == "flow": return [f"{i}. {x['title']}: {x.get('text', '')}" for i, x in enumerate(s["steps"], 1)]
    if t == "timeline": return [f"{x['when']}  {x['title']}: {x.get('text', '')}" for x in s["events"]]
    if t in ("quiz", "poll"): return [s.get("question", "")] + [f"• {o}" for o in s["options"]]
    if t == "flip": return [f"{c['front']} → {c['back']}" for c in s["cards"]]
    if t == "quote": return [f"“{s['quote']}”", f"— {s.get('by', '')}"]
    if t == "code": return s["code"].splitlines()
    if t == "tokens": return [s["text"], s.get("explain", "")]
    if t == "image": return [s.get("alt", ""), s.get("caption", ""), s.get("credit", "")]
    return [s.get("subtitle", "")]


def export(deck, out):
    meta = deck.get("meta", {})
    c = colors(meta.get("theme", "light-pro"))
    prs = Presentation()
    prs.slide_width, prs.slide_height = Inches(13.333), Inches(7.5)

    def box(slide, x, y, w, h, texts, size, color, bold=False):
        tf = slide.shapes.add_textbox(Inches(x), Inches(y), Inches(w), Inches(h)).text_frame
        tf.word_wrap = True
        for i, text in enumerate(texts):
            p = tf.paragraphs[0] if i == 0 else tf.add_paragraph()
            p.text, p.space_after = str(text), Pt(10)
            p.font.size, p.font.bold, p.font.color.rgb = Pt(size), bold, c[color]

    sources = deck.get("sources", [])
    for s in deck["slides"]:
        slide = prs.slides.add_slide(prs.slide_layouts[5])  # "Title Only": keeps titles in outline view
        slide.background.fill.solid()
        slide.background.fill.fore_color.rgb = c["bg"]
        title = slide.shapes.title
        title.left, title.top, title.width, title.height = Inches(.8), Inches(.5), Inches(11.7), Inches(1.3)
        title.text = s.get("title", "")
        p = title.text_frame.paragraphs[0]
        p.font.size, p.font.bold, p.font.color.rgb = Pt(36), True, c["fg"]
        t = s["type"]
        if t == "chart":
            data = CategoryChartData()
            data.categories = s["labels"]
            data.add_series(s.get("unit") or "Value", s["values"])
            kind = {"bar": XL_CHART_TYPE.COLUMN_CLUSTERED, "line": XL_CHART_TYPE.LINE_MARKERS, "donut": XL_CHART_TYPE.DOUGHNUT}[s["kind"]]
            chart = slide.shapes.add_chart(kind, Inches(1), Inches(2), Inches(11.3), Inches(4), data).chart
            chart.font.color.rgb = c["fg"]
            chart.has_legend = s["kind"] == "donut"
            if s["kind"] == "bar":
                fill = chart.plots[0].series[0].format.fill
                fill.solid()
                fill.fore_color.rgb = c["accent"]
            box(slide, 1, 6.1, 11.3, .6, [s.get("summary", "")], 16, "muted")
        elif t == "table":
            rows = [s["headers"], *s["rows"]]
            table = slide.shapes.add_table(len(rows), len(s["headers"]), Inches(.8), Inches(2), Inches(11.7), Inches(.5 * len(rows))).table
            for i, row in enumerate(rows):
                for j, value in enumerate(row):
                    table.cell(i, j).text = str(value)
        elif t == "references":
            box(slide, .8, 2, 11.7, 4.8, [f"{r.get('publisher', '')} ({r.get('year', '')}) {r['title']} {r['url']}" for r in sources], 13, "fg")
        elif t in ("cards", "bento", "compare", "stats", "flow", "timeline"):
            items = lines(s)
            cols = 2 if len(items) == 4 else min(len(items), 3)
            rows = (len(items) + cols - 1) // cols
            w, h = 11.7 / cols, 4.4 / rows
            for i, text in enumerate(items):
                x, y = .8 + (i % cols) * w, 2.1 + (i // cols) * h
                card = slide.shapes.add_shape(MSO_SHAPE.ROUNDED_RECTANGLE, Inches(x), Inches(y), Inches(w - .2), Inches(h - .2))
                card.adjustments[0] = .06
                card.fill.solid()
                card.fill.fore_color.rgb = c["surface"]
                card.line.color.rgb = c["accent"]
                tf = card.text_frame
                tf.word_wrap = True
                tf.text = text
                for para in tf.paragraphs:
                    para.font.size, para.font.color.rgb = Pt(20), c["fg"]
        else:
            box(slide, .8, 2.1, 11.7, 4.6, lines(s), 16 if t == "code" else 22, "fg")
        cited = "; ".join(f"{r.get('publisher') or r['title']}, {r.get('year', '')}" for r in sources if r["id"] in s.get("cite", []))
        flag = "Illustrative data, not real" if s.get("illustrative") else ""
        box(slide, .8, 6.85, 11.7, .4, [" · ".join(x for x in (flag, cited) if x)], 11, "muted")
        proof = "\n".join(f"Evidence: {e['claim']} [{e['source']}, {e.get('locator', '')}]" for e in s.get("evidence", []))
        slide.notes_slide.notes_text_frame.text = "\n".join(x for x in (s.get("notes", ""), proof) if x)
    prs.save(out)


if __name__ == "__main__":
    p = argparse.ArgumentParser(description=__doc__)
    p.add_argument("deck")
    p.add_argument("-o", "--out", required=True)
    a = p.parse_args()
    export(json.loads(Path(a.deck).read_text(encoding="utf-8")), a.out)
    print("Wrote", a.out)
