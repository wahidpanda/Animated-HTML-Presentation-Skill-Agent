# Advanced customisation and export

Default is the bundled engine: no dependencies, offline. Switch only when the user needs something
it cannot do. Check the current version and licence before adding anything.

| Need | Tool (version checked 2026-12-29, licence) |
|---|---|
| Plugins, nested slides, mature PDF export | reveal.js 6.0.2, MIT |
| Markdown workflow for developers | @slidev/cli 54.0.0, MIT (released 2026-12-29: prefer an older release) |
| PowerPoint from JavaScript | PptxGenJS 4.0.1, MIT (bundled exporter uses python-pptx) |
| Many chart types | Chart.js 4.6.4, MIT; D3 7.9.2, ISC |
| Auto-layout diagrams | Mermaid 13.0.0, MIT (new major: read migration notes) |
| Equations | KaTeX 0.19.4, MIT; MathJax 4.1.3, Apache-2.0 |
| Code highlighting | highlight.js 11.13.0, BSD-3-Clause; Prism 1.30.0, MIT |
| Complex motion | Motion 15.0.3, MIT; GSAP 3.15.1, its own no-charge licence (read it) |

Prefer versions at least two weeks old. Pin exact versions, add Subresource Integrity for CDN files
(or vendor the file for offline use), and update the Content-Security-Policy meta tag, which blocks
all external scripts by default. Tell the user what now needs internet.

**Restyle:** append CSS to a copy of the built file, e.g. `body{--accent:#006a4e}`.

**Export:** PDF: Ctrl/Cmd+P → Save as PDF → enable background graphics (Chrome or Edge recommended).
Hosting: rename to `index.html` and upload to GitHub Pages or any static host. 
PowerPoint: `scripts/to_pptx.py` (needs python-pptx) writes editable text, tables, native charts and
notes. Animations, polls, flips and builds become static text. Check the layout before presenting.
