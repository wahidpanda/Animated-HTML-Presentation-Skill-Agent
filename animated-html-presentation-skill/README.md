# 🎬 Animated HTML Presentation Skill

**Say what you need. Present it beautifully.** An open-source AI skill that turns a plain request into an animated, interactive presentation in one HTML file.

### 👉 [Live website and demos](https://wahidpanda.github.io/Animated-HTML-Presentation-Skill-Agent/)

## Who is it for?
Students, teachers, researchers, office teams, founders, marketers and developers. No coding needed.

## Start here (pick one)

### A. No install: any AI chat
1. Open the [Studio](https://wahidpanda.github.io/Animated-HTML-Presentation-Skill-Agent/studio.html).
2. Pick a template and type your topic.
3. Press **Copy prompt** and paste it into your AI chat.
4. Paste the AI’s answer back into the Studio.
5. Press **Show presentation** or **Download HTML**.

### B. Claude app
1. Download [the skill ZIP](dist/animated-html-presentation.zip).
2. Turn on code execution, open **Skills**, and upload the ZIP.
3. Ask: *“Make 8 slides about the water cycle for 12-year-olds, with a quiz.”*

### C. Claude Code and other coding agents
Copy `skills/animated-html-presentation` into the agent’s skills folder (Claude Code: `~/.claude/skills/`).

## How it works
```mermaid
flowchart LR
  A[Your request] --> B[AI researches] --> C[AI writes deck.json] --> D[Scripts check] --> E[Engine builds] --> F[presentation.html]
```

## What you get
- Animated slides, charts, quizzes, polls, flip cards and process diagrams
- 18 themes and 10 starting templates
- Speaker notes, speaker view, full screen, PDF through printing
- Sources recorded per claim, viewable during the talk
- Editable PowerPoint export (content only, no animation)

## Controls
| Key | Action |
|---|---|
| Arrows or swipe | Move |
| F | Full screen |
| O | Slide overview |
| S / N | Speaker view / notes |
| V | Show sources |
| E / T | Edit text / change theme |

## Good prompts
Say **who** the audience is, **how long** you have, **which language**, and give **your real numbers**.

## For developers
```bash
cd skills/animated-html-presentation
python3 scripts/validate.py ../../examples/climate-change.json --research
python3 scripts/build.py ../../examples/climate-change.json -o deck.html
cd ../.. && python3 -m unittest discover -s tests
sh scripts_site.sh   # rebuild the website folder
```
| Folder | Contents |
|---|---|
| `skills/` | The skill: instructions, engine, scripts |
| `examples/` | Sample decks and templates |
| `site/` | The website |
| `docs/` | [User guide](docs/user-guide.md), [installation](docs/installation.md), [testing report](docs/testing-report.md) |

## Please note
- Always check important facts yourself. A recorded source does not prove a claim.
- Writing quality depends on the AI you use; the design engine stays the same.
- Browsers other than Chromium have not been tested yet.

[Contributing](CONTRIBUTING.md) · [Security](SECURITY.md) · [MIT License](LICENSE)
