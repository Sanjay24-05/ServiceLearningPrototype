# Slide Proof in Kannada, Tamil and Malayalam (2026-12-01)

Environment: Windows 11, NVDA 2026.3.1 with eSpeak NG and Windows OneCore voices, Microsoft Edge. Branch `regional-languages`.

## What is translated

- The start page shows a language choice, with each language written in its own script. The choice is remembered on the computer, and `?lang=kn|ta|ml|en` also selects it.
- Every page carries `<html lang="…">`, so screen readers know which language they are reading.
- Text in all four languages:
  - interface and errors
  - live progress messages
  - every finding, fix and change-log line
  - the "Layout of slide N" lists
  - before/after picture descriptions
  - the "How Slide Proof works" page
  - the plain-text report download
- Names and text taken from the deck stay exactly as they are, in quotation marks.
- English output is unchanged, apart from two new controls: the language choice on the start page and the "Download this report as text" link.

**The translations are drafts written by Claude.** Every non-English page says so. Each language is a single phrase table (`slideproof/describe/lang/<code>.py` and `slideproof/i18n/ui_<code>.py`), so a native speaker can correct the wording without changing code. A review of the Kannada, Tamil and Malayalam text by native speakers is still needed, one language at a time.

## Real NVDA check (`tools/nvda_pass.py <log> <deck> <runs> <code>`)

NVDA's log records each change of speech language. The log was read for the demo-deck flow: start page, report, corrected copy, before/after section.

| Voice | Language | NVDA switched to it | Result |
|---|---|---|---|
| Windows OneCore "David" (this laptop's setting) | Kannada | yes, 52 times | ❌ NVDA said "Kannada (not supported)". Windows logged "Language kn not supported ({en_in, en_us})": only English Windows voices are installed |
| eSpeak NG (temporary NVDA settings) | Kannada | yes, 34 times | ✅ no "not supported" warnings |
| eSpeak NG | Tamil | yes, 34 times | ✅ no warnings |
| eSpeak NG | Malayalam | yes, 34 times | ✅ no warnings |

In each eSpeak run, NVDA's log shows the same steps in that language: the report, the result ("4 ಸರಿಪಡಿಕೆಗಳನ್ನು ಅನ್ವಯಿಸಲಾಗಿದೆ.", "4 திருத்தங்கள் பயன்படுத்தப்பட்டன.", "4 തിരുത്തുകൾ പ്രയോഗിച്ചു.") and the before/after picture descriptions. NVDA's own controls ("button", "check box") stay in NVDA's interface language.

The user's own NVDA settings were not changed: the eSpeak runs used a separate settings folder (`nvda.exe -c`).

**Not verified:** how eSpeak NG sounds in these languages. The PC was muted, so these results come from NVDA's log, not from listening. eSpeak NG voices are clear but robotic. Users and reviewers should judge them.

## What users need to do

- **Choose eSpeak NG** as NVDA's voice (NVDA+Ctrl+S, then eSpeak NG). Windows voices for these languages were not available on this laptop.
- **Keep automatic language switching on.** It is on by default, under NVDA's speech settings.
- The "How Slide Proof works" page now explains both steps, in each language.

NVDA's menus are also available in Kannada, Tamil and Malayalam (NVDA menu, Preferences, Settings, General).

## Tests

- **Language coverage:**
  - Parity tests check that every language has every interface key, with the same placeholders, and every sentence builder.
  - Every kind of finding, fix, grouped finding and "probably intentional" sentence is generated in each language and checked for leftover English.
- **Rendered pages:** the report, result, About and start pages in each language must:
  - carry the right `lang`;
  - show the draft notice;
  - be mostly in that language's script;
  - contain no English words except deck names and product names.
- **Accessibility:** axe finds no serious problems on the Kannada, Tamil and Malayalam pages, in light and dark mode.
- **Transcript:** a golden transcript of the Kannada report.
- **Text report:** saved as UTF-8 with a BOM and CRLF line endings. It carries the same warnings as the page.
- **Full suite:** 502 passed before this write-up. The About-page note changed the About transcript only.

## Known limits

- The translations are drafts, with no native-speaker review yet.
- Before/after picture descriptions stay in the language that was chosen when the corrected copy was made.
- If NVDA uses a voice without the language, NVDA announces "(not supported)" and the text may be skipped or misread. Slide Proof cannot change the user's voice.

## Follow-up NVDA check (2026-12-03, eSpeak NG, Kannada report)

Run after the WCAG audit fixes (`a11y-fixes`). NVDA's log was searched for Kannada text spoken under a non-Kannada language.

**Works:**
- Quoted deck names inside Kannada sentences switch to English and back mid-sentence, e.g. "ಸ್ಲೈಡ್ 4," (Kannada), `"Our team"` (English), ": ಚಿತ್ರ" (Kannada), `"Team photo"` (English). This applies in headings, finding text, button names and the layout summaries.
- "Mark as intentional" and "Layout of slide N" now carry their finding in their own name, which is spoken in Kannada. Before this, the finding was given as an `aria-describedby` description, and NVDA spoke that in its own interface language (English).

**Still spoken with NVDA's English voice** (17 cases in the run; the same before and after the fix):
- Fix checkbox labels, and the "Fix for this problem" group name.
- The file field's name.
- Live progress messages (`role="status"`).
- Page titles, announced when a page loads.

When a name comes from a separate `<label>` or `<legend>`, or for live-region and title announcements, NVDA appears to drop the page's language. Names that come from an element's own content keep it. This needs a workaround, or a report to NV Access; neither has been tried yet.
