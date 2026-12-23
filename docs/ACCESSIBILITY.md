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

## Recorded audit

[Keyboard and Orca run](https://github.com/rioriorooo123/studylens/actions/runs/51210611336)
on December 22, 2026 (US Eastern), commit `3d10d1f`, Ubuntu 26.04.1 LTS,
Python 3.12, Streamlit 1.69.0, Chromium 161.0.8219.4 and Orca 50.3
with AT-SPI 2.60.4. Playwright sent keys first in headless Chromium,
then in a virtual desktop with Orca. Evidence comes from browser assertions
and Orca's speech output log. No human listening session was performed.

| Check | Recorded result |
| --- | --- |
| Heading sequence | Passed. The browser exposed one level 1 title, two level 2 headings and three level 3 result headings in reading order. |
| Keyboard | Passed. Tab reached the paste box. Tab after input triggered analysis without focus dropping to the page body. Enter opened microglia, Space closed it, Enter downloaded valid JSON, and Shift+Tab returned to the paste box. |
| Speech | Orca reported the beta warning, expanded and collapsed states, the term name and download completion. |
| Analysis updates | The browser exposed counts in a polite status region. The first Orca log did not confirm automatic speech for the new counts. Navigate to Analysis to read them. |
| Other environments | Windows Narrator, NVDA and macOS VoiceOver remain untested. |

To reproduce the speech check, follow the [keyboard workflow](../.github/workflows/keyboard.yml)
in a disposable Ubuntu desktop with Orca, Xvfb, Openbox and D-Bus installed. Run
`dbus-run-session -- xvfb-run -a bash tests/orca.sh`. Use only the supplied
synthetic inputs. The runner enables desktop accessibility and temporarily
logs screen-reader output. Review the speech lines separately from the
browser assertions. A passing run alone cannot confirm every announcement.

In a [second pass](https://github.com/rioriorooo123/studylens/actions/runs/51211002325)
with longer pauses, Orca identified both upload regions, the paste box,
the download button and the invalid glossary recovery instructions. The
run failed its final check for speech of the window title, which depended
on page-load timing. The [native status run](https://github.com/rioriorooo123/studylens/actions/runs/51211407751)
on `95fba85` recorded the analysis counts, paste label and error recovery
instructions. Space removed the bad file and restored the results. A
[parallel run](https://github.com/rioriorooo123/studylens/actions/runs/51211440930)
on the same code announced the counts but missed focus labels and the error.
Treat that speech as intermittent. Use the Analysis heading to check for
errors if speech stops. The workflow now starts a window manager for focus,
requires the analysis announcement and reports missing paste or error
speech as warnings for manual review.
