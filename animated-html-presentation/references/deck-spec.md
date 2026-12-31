# Deck JSON specification

```json
{
  "meta": {"title": "…", "lang": "en", "theme": "education", "transition": "fade", "motion": "full"},
  "sources": [{"id": "ipcc", "title": "…", "publisher": "IPCC", "year": 2023,
               "url": "https://…", "accessed": "YYYY-MM-DD"}],
  "slides": [{"type": "title", "title": "…", "notes": "…"}]
}
```

`meta`: `lang` is a BCP-47 code (`en`, `bn`, `ar`); `dir` is automatic for RTL; `transition` is
`fade`, `slide`, `up` or `zoom`; `motion` is `full` or `none`.

Common slide fields: `type`, `title` (required), `kicker`, `notes`, `cite: ["id"]`, `illustrative: true`.

| type | fields | max |
|---|---|---|
| `title`, `section`, `closing` | `subtitle` | |
| `statement` | `subtitle`; `title` is one huge sentence | |
| `bento` | `items: [{title, text}]`, `build`; the first is the largest | 5 |
| `bullets` | `items: [string]`, `build: true` reveals one per key press | 5 |
| `cards` | `items: [{title, text}]`, `build` | 6 |
| `compare` | `columns: [{title, items: []}]` | 3 |
| `stats` | `items: [{value, prefix?, suffix?, decimals?, label}]` count-up | 4 |
| `chart` | `kind: bar\|line\|donut`, `labels`, `values`, `unit?`, `summary` | 8 |
| `flow` | `steps: [{title, text}]` clickable process or architecture | 5 |
| `timeline` | `events: [{when, title, text}]`, `build` | 5 |
| `quote` | `quote`, `by` | |
| `code` | `code`, about 12 lines | |
| `table` | `headers`, `rows` | 7 rows |
| `quiz` | `question`, `options`, `answer` (index from 0), `explain` | 4 |
| `tokens` | `text` (editable), `explain`. Splits text into word-like chips; NOT a real model tokenizer, say so | |
| `image` | `src` (data: URI, https, or relative path), `alt`, `caption`, `credit` | |
| `poll` | `options`, `explain`; presenter taps to tally a show of hands (no remote voting) | 5 |
| `flip` | `cards: [{front, back}]` click to reveal | 3 |
| `references` | none, generated from `sources` | |

`quiz` shows `title` as the question heading, so write the question there and repeat it in `question`.
Offline decks: embed images as `data:` URIs. Strings are plain text; HTML is displayed literally.
