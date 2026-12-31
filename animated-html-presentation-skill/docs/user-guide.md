# User guide

## With a Skill-capable AI (Claude and others)
1. Claude: turn on code execution, open Skills, choose **Upload skill** (the label may differ) and add `animated-html-presentation.zip`.
2. Ask in plain words: "Make 8 slides about the solar system for 12-year-olds."
3. Open the HTML file you get back in Chrome, Edge, Firefox or Safari.

## Without Skills: the Studio
1. Open `studio.html` in your browser.
2. Pick a template, describe your talk, press **Copy prompt**.
3. Paste it into any AI chat.
4. Paste the answer back, then **Show presentation** or **Download HTML**.

## Presenting
Arrows or swipe move. F full screen, O overview, S speaker view, N notes, V evidence, E edit text,
T theme, M motion, B black screen. The toolbar hides while you present; move the mouse to show it.
PDF: Ctrl/Cmd+P, Save as PDF, turn on background graphics.

## In-app previews
Preview windows inside chat apps may block full screen, pop-ups and downloads. Download the file and
open it in your browser to get every feature.

## Publish to GitHub
Create an empty repository, unzip the project, publish it with GitHub Desktop (include `.github`), or:
```bash
git init && git add . && git commit -m "Release v0.3.0"
git branch -M main
git remote add origin https://github.com/YOUR-USERNAME/animated-html-presentation-skill.git
git push -u origin main
```
Then create a release `v0.3.0` and attach `dist/animated-html-presentation.zip`.
