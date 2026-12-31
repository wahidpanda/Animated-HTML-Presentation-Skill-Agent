# Testing report (2026-12-30, v0.3.0)

**Passed**
- Unit tests (8): frontmatter, links, deck validation and fresh builds, research rules, validator
  rejections, escaping, theme contrast, quote checker (fake fetcher), PPTX export.
- Chromium: every example and template at 1280×720 and 390×800 (no horizontal overflow, no console
  errors, active slide not offset), keys, overview, notes, sandboxed `srcdoc` preview navigation,
  Studio paste/download/injection, prompt builder, template preview, text editing, evidence, poll.
- Screenshot review of the Studio and a selection of slides.

**Fixed in 0.3.0:** crash in sandboxed previews; active slide stayed offset with slide, up and zoom
transitions; gaps in the bento grid.

**Not tested:** Firefox, WebKit, real phones, pop-ups, printing, screen readers, right-to-left,
Microsoft PowerPoint, installing into Claude or other agents, different AI models, live source
verification of the examples.
