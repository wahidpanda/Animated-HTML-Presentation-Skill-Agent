# Research and citations

1. List the claims that need proof (numbers, dates, "first/largest", causal and medical claims).
2. Search; open the page. Prefer, in order: primary paper or official report; government or
   intergovernmental data; university or professional body; reputable journalism.
3. Cross-check anything surprising or decision-relevant with a second independent source.
4. Record title, publisher, year, exact URL and access date in `sources`; cite on the slide.
5. State the year of every figure. Use the newest reliable figure and check it is not superseded.
6. Keep quotes under 15 words; otherwise paraphrase.

By deck type:
- **Academic:** include method, limitations, and dataset size when known; separate correlation from
  causation; cite the original paper, not a blog about it.
- **Business:** separate measured, estimated (show the calculation) and assumed. Never invent market
  size, traction or team members; ask, or use `illustrative`.
- **Health, legal, finance:** name the jurisdiction and date; add that it is not professional advice.
- **User's own documents:** cite them by name; do not present their claims as independently verified.

If sources disagree, show the range and say why. If you could not verify, say so on the slide or drop it.

## Evidence record (required for every citation)
In `meta.research`: `{"date": "YYYY-MM-DD", "queries": ["…"], "limits": "what was not checked"}`.
On each source: `type` = `primary`, `official`, `academic`, `reputable`, `user` or `other`, and `accessed`.
On each cited slide:
```json
"evidence": [{"claim": "…", "source": "id", "locator": "section, table or page",
              "quote": "under 15 words, copied exactly", "checked": "page"}]
```
`checked`: `page` (you opened and read it), `excerpt` (search snippet only), `user` (their material).
A quote lets `verify_sources.py` confirm the words are there; it cannot confirm your interpretation, so
reread the passage and ask whether the claim truly follows.

## Your own analysis
When you calculate or compare a figure (not copy it), show inputs and formula in `notes`, cite the
input sources, and call it your estimate on the slide.
