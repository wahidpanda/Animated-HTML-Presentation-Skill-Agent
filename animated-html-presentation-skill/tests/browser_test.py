"""Real-browser smoke test (needs: pip install playwright && playwright install).
Usage: python tests/browser_test.py [chromium|firefox|webkit] [screenshot_dir]"""
import json, sys
from pathlib import Path
from playwright.sync_api import sync_playwright

ROOT = Path(__file__).resolve().parent.parent
engine = sys.argv[1] if len(sys.argv) > 1 else "chromium"
shots = Path(sys.argv[2]) if len(sys.argv) > 2 else None
fails = []

def check(ok, msg):
    if not ok:
        fails.append(msg)

with sync_playwright() as p:
    browser = getattr(p, engine).launch()
    for f in sorted((ROOT / "examples").rglob("*.html")):
        deck = json.loads(f.with_suffix(".json").read_text(encoding="utf-8"))
        n = len(deck["slides"])
        for w, h in ((1280, 720), (390, 800)):
            page = browser.new_page(viewport={"width": w, "height": h})
            errors = []
            page.on("pageerror", lambda e: errors.append(str(e)))
            page.on("console", lambda m: errors.append(m.text) if m.type == "error" else None)
            page.goto(f.as_uri())
            page.keyboard.press("m")
            for i in range(n):
                page.evaluate("i => location.hash = '#' + (i + 1)", i)
                page.wait_for_timeout(60)
                page.evaluate("document.querySelectorAll('.on .frag').forEach(x => x.classList.add('shown'))")
                over = page.evaluate("""() => { const s = document.querySelector('.slide.on');
                    return s.scrollWidth - s.clientWidth; }""")
                check(over <= 2, f"{f.name} {w}px slide {i+1}: horizontal overflow {over}px")
                page.wait_for_timeout(700)
                check(page.evaluate("getComputedStyle(document.querySelector('.slide.on')).transform") == "none",
                      f"{f.name}: active slide is offset")
                if shots and w == 1280:
                    page.screenshot(path=str(shots / f"{f.stem}-{i+1}.png"))
            page.keyboard.press("Home"); page.wait_for_timeout(60)
            page.keyboard.press("ArrowRight"); page.wait_for_timeout(60)
            check(page.evaluate("location.hash") == "#2", f"{f.name}: ArrowRight failed")
            page.keyboard.press("o")
            check(page.locator(".overview button").count() == n, f"{f.name}: overview")
            page.keyboard.press("Escape")
            page.keyboard.press("n")
            check(page.locator(".notes").is_visible(), f"{f.name}: notes")
            check(not errors, f"{f.name}: console errors {errors}")
            page.close()
    # Studio: paste JSON wrapped in a code fence, show it, and confirm HTML is not executed.
    page = browser.new_page(accept_downloads=True)
    page.goto((ROOT / "skills/animated-html-presentation/assets/studio.html").as_uri())
    evil = {"meta": {"title": "t", "lang": "en"}, "slides": [{"type": "title", "title": "<img src=x onerror=window.pwned=1></script>"}]}
    page.fill("textarea[aria-label='Deck JSON']", "Here you go:\n```json\n" + json.dumps(evil) + "\n```")
    with page.expect_download() as d:
        page.get_by_text("Download HTML").click()
    out = Path("/tmp/studio-download.html"); d.value.save_as(out)
    page.get_by_text("Show presentation").click()
    check(page.locator("h1").inner_text().startswith("<img"), "studio: title not shown as text")
    check(page.evaluate("window.pwned") is None, "studio: injection executed")
    page2 = browser.new_page(); page2.goto(out.as_uri())
    check(page2.locator(".slide").count() == 1 and page2.evaluate("window.pwned") is None, "studio download broken or unsafe")
    # Sandboxed preview (about:srcdoc), where URL changes are forbidden.
    page = browser.new_page()
    errs = []
    page.on("pageerror", lambda e: errs.append(str(e)))
    page.set_content("<iframe sandbox='allow-scripts' style='width:1000px;height:600px'></iframe>")
    page.eval_on_selector("iframe", "(f, h) => f.srcdoc = h", (ROOT / "examples/climate-change.html").read_text(encoding="utf-8"))
    frame = page.frame_locator("iframe")
    frame.get_by_label("Next (→)").click()
    check(frame.locator("nav span").inner_text().startswith("2"), "sandbox navigation")
    check(not errs, f"sandbox errors {errs}")
    # Studio prompt builder, template preview, editing, evidence and poll.
    page = browser.new_page()
    errs = []
    page.on("pageerror", lambda e: errs.append(str(e)))
    page.goto((ROOT / "skills/animated-html-presentation/assets/studio.html").as_uri())
    page.click('[data-id=office]')
    page.get_by_text("Copy prompt").click()
    check("Office status report" in page.input_value(".prompt"), "studio: prompt builder")
    page.get_by_text("Preview template").click()
    page.keyboard.press("e")
    page.locator(".on h1").fill("Edited title")
    with page.expect_download() as d:
        page.get_by_text("Save edited HTML").click()
    d.value.save_as("/tmp/edited.html")
    page.goto(Path("/tmp/edited.html").as_uri())
    check(page.locator(".on h1").inner_text() == "Edited title", "edit not saved")
    page.keyboard.press("t")
    page.goto((ROOT / "examples/climate-change.html").as_uri() + "#4")
    page.keyboard.press("v")
    check(page.locator(".proof li").count() == 2, "evidence panel")
    page.goto((ROOT / "examples/ai-for-students.html").as_uri() + "#2")
    page.locator(".poll button").first.click()
    check(page.locator(".votes").first.inner_text() == "1", "poll")
    check(not errs, f"page errors {errs}")
    browser.close()

print("\n".join(fails) if fails else f"PASS ({engine})")
sys.exit(1 if fails else 0)
