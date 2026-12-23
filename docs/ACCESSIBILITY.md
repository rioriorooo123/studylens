# StudyLens keyboard and screen-reader audit

## Run offline

From the repository root, use Python 3.10+ with the UI extra already installed
(`python -m pip install -e ".[ui,test]"` during setup). Save a local file named
`bad.json` containing just `{"microglia": 1}`. Disconnect from the internet.
Keep localhost available and run:

```sh
python -m streamlit run studylens/app.py --server.address=127.0.0.1 --browser.gatherUsageStats=false
```

Open http://127.0.0.1:8501. Start with the keyboard alone, then repeat with a
screen reader. On Windows, Narrator toggles with Ctrl+Windows+Enter. Use the
reader's heading navigation command in browse mode and switch to editing mode
to type. Focus is the control that receives your next key.

## Checklist

Mark each row Pass, Fail, or Untested. Record the actual words heard and
the control that received focus after each update.

| Check | What to do | What should happen |
| --- | --- | --- |
| Reading order | Start at the top and read forward, then jump by heading after analysis. | StudyLens, warning, Choose a document, inputs, Analysis, terms, passages, recall prompts and download occur in order. Each source follows its question. |
| Control names | Tab forward and Shift+Tab back. Listen to both browse buttons, removal controls, paste box and download. | You can tell paper from glossary and identify each action without seeing the screen. Record identical names even when nearby labels differ. |
| File picker | Use Enter to open the paper picker, Escape to cancel, then select `examples/sample-paper.txt`. Remove it using the keyboard. | Focus returns predictably, the filename is readable, and removal restores the paste option. |
| Focus and results | Paste `We observed microglia.` in Or paste text. Press Tab and wait. | Focus remains visible and moves forward without jumping to the browser or getting trapped. The reader announces analysis and counts without requiring a search. |
| Terms | Tab to microglia. Press Enter, read the definition, then Space. | The control announces expanded and collapsed states and keeps focus. |
| Download | Tab to Download analysis JSON, press Enter, then Shift+Tab back. | The JSON saves locally and backward navigation works. |
| Errors | Upload bad.json as the glossary, then remove it and try `examples/glossary.json`. | Hear a glossary error and recovery instructions. Paste stays available, stale results disappear, and a valid glossary shows a warning and restores results. |
| No matches | Replace pasted text with `A plain sentence.` and Tab away. Clear the field and repeat. | Hear zero counts, then the waiting state. Each empty section explains what happened. |
| Color | Repeat with grayscale enabled. | Words identify warnings, errors, categories and empty states. The focus outline remains visible. |
| Offline | Complete the steps while disconnected. | Analysis and download work without credentials, paid services or remote documents. |

Copy this record for each environment and include any workaround or blocker:

```text
Date / commit / OS / browser version / Streamlit version / screen reader and version or off
Check / keys / expected / actual speech and focus / Pass, Fail or Untested / limitations
```

## Automated checks and limitations

Run `python -m pytest` for the UI and report tests. For the browser check,
install Playwright 1.49+ and its Chromium browser during setup with
`python -m pip install "playwright>=1.49"` and `python -m playwright install chromium`.
Then run `python tests/keyboard.py` offline. It starts and stops its own local
Streamlit server on port 8574 and blocks external browser HTTP requests.

The two file pickers have distinct region names, but Streamlit's inner buttons
both say “Upload”. Read the enclosing region to distinguish them. The automated
check uses a synthetic file selection. Native file-picker navigation, visual
focus contrast, grayscale, and real-device usability require manual checks.
Updates with identical counts may produce identical status text.
