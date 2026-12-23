"""Optional offline browser check. See docs/ACCESSIBILITY.md."""
import json
from pathlib import Path
import platform
import subprocess
import sys
import time
from urllib.error import URLError
from urllib.request import urlopen

from playwright.sync_api import expect, sync_playwright
import streamlit

ROOT = Path(__file__).resolve().parents[1]
URL = "http://127.0.0.1:8574"


def allow_speech(page):
    # Leave time for AT-SPI events before the next key changes focus.
    if "--orca" in sys.argv:
        page.wait_for_timeout(1200)


def tab_to(page, target, key="Tab"):
    for _ in range(30):
        page.keyboard.press(key)
        if "--orca" in sys.argv:
            page.wait_for_timeout(350)
        if target.evaluate("el => el === document.activeElement"):
            return
    raise AssertionError(f"Could not reach {target} with {key}")


def check(page):
    page.goto(URL)
    box = page.get_by_role("textbox", name="Or paste text")
    expect(box).to_be_visible(timeout=30000)
    status = page.locator('[role="status"]').filter(has_text="Waiting for input")
    expect(status).to_be_visible()
    print(page.locator("body").aria_snapshot(), flush=True)
    for name in ("Upload a paper", "Optional local JSON glossary"):
        region = page.get_by_role("region", name=name)
        expect(region).to_be_visible()
    tab_to(page, box)
    allow_speech(page)
    page.keyboard.insert_text("We observed microglia.")
    page.keyboard.press("Tab")
    expect(page.locator('[role="status"]').filter(has_text="Analysis ready")).to_be_visible()
    print(page.locator("body").aria_snapshot(), flush=True)
    allow_speech(page)
    assert page.evaluate("document.activeElement !== document.body"), "Lost focus after paste"
    expected = ["StudyLens", "Choose a document", "Analysis", "Terms in this document",
                "Exact passages to examine", "Recall prompts"]
    expect(page.get_by_role("heading")).to_have_text(expected)
    term = page.locator("summary").filter(has_text="microglia")
    if not term.evaluate("el => el === document.activeElement"):
        tab_to(page, term)
    page.keyboard.press("Enter")
    definition = page.get_by_text("Immune-related cells", exact=False)
    expect(definition).to_be_visible()
    expect(term).to_be_focused()
    page.keyboard.press("Space")
    expect(definition).not_to_be_visible()
    download = page.get_by_role("button", name="Download analysis JSON")
    tab_to(page, download)
    with page.expect_download(timeout=10000) as event:
        page.keyboard.press("Enter")
    result = json.loads(event.value.path().read_text())
    assert result["passages"][0]["quote"] == "We observed microglia."
    tab_to(page, box, "Shift+Tab")
    page.keyboard.press("Control+a")
    page.keyboard.insert_text("A plain sentence.")
    page.keyboard.press("Tab")
    expect(page.get_by_text("No recall prompts for this text.")).to_be_visible()
    expect(page.locator('[role="status"]').filter(has_text="Passages: 0")).to_be_visible()

    # Choose a synthetic file through Playwright, leaving the native dialog
    # itself and its focus return for a human tester.
    glossary = page.get_by_role("region", name="Optional local JSON glossary")
    tab_to(page, glossary.get_by_role("button", name="Upload", exact=True), "Shift+Tab")
    with page.expect_file_chooser(timeout=5000) as chooser:
        page.keyboard.press("Enter")
    chooser.value.set_files({"name": "bad.json", "mimeType": "application/json",
                             "buffer": b'{"microglia": 1}'})
    expect(page.get_by_role("alert").filter(has_text="Invalid glossary file")).to_be_visible()
    expect(box).to_have_value("A plain sentence.")
    expect(download).to_have_count(0)
    allow_speech(page)
    print(glossary.aria_snapshot(), flush=True)
    remove = glossary.get_by_role("button", name="Remove bad.json")
    if not remove.evaluate("el => el === document.activeElement"):
        tab_to(page, remove)
    page.keyboard.press("Space")
    expect(download).to_be_visible()
    expect(box).to_have_value("A plain sentence.")
    expect(page.get_by_text("No recall prompts for this text.")).to_be_visible()


def main():
    server = subprocess.Popen([
        sys.executable, "-m", "streamlit", "run", "studylens/app.py",
        "--server.headless=true", "--server.address=127.0.0.1", "--server.port=8574",
        "--browser.gatherUsageStats=false",
    ], cwd=ROOT)
    try:
        for _ in range(100):
            if server.poll() is not None:
                raise RuntimeError("Streamlit exited early")
            try:
                with urlopen(URL + "/_stcore/health", timeout=1):
                    break
            except URLError:
                time.sleep(0.1)
        else:
            raise TimeoutError("Streamlit did not start")
        with sync_playwright() as pw:
            reader = "--orca" in sys.argv
            browser = pw.chromium.launch(headless=not reader, args=["--force-renderer-accessibility"],
                                         slow_mo=300 if reader else 0)
            print(platform.platform(), browser.version, streamlit.__version__, flush=True)
            page = browser.new_page()
            page.route("**/*", lambda r: r.continue_() if r.request.url.startswith(URL + "/") else r.abort())
            check(page)
            browser.close()
    finally:
        server.terminate()
        server.wait(timeout=10)


if __name__ == "__main__":
    main()
