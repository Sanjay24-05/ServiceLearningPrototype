# Regional Languages Implementation Plan

> **For agentic workers:** REQUIRED SUB-SKILL: Use superpowers:subagent-driven-development (recommended) or superpowers:executing-plans to implement this plan task-by-task. Steps use checkbox (`- [ ]`) syntax for tracking.

**Goal:** Slide Proof's interface, findings, fixes, change log and summaries read in English, Kannada, Tamil or Malayalam, marked up so NVDA reads them in that language.

**Architecture:**
- A phrase catalogue per language covers fixed interface text.
- A sentence-builder module per language turns findings into whole sentences.
- Both are chosen by a language code that comes from a cookie or `?lang=`.
- English stays byte-for-byte the same.

**Tech Stack:** Python 3.12, FastAPI/Jinja2, pytest, Playwright (Edge) + axe, NVDA with eSpeak NG.

**Spec:** docs/superpowers/specs/2026-12-01-regional-languages-design.md

## Global Constraints

- Language codes and names, exactly: `LANGS = {"en": "English", "kn": "ಕನ್ನಡ", "ta": "தமிழ்", "ml": "മലയാളം"}`. The default is `"en"`.
- Language is resolved in this order: `?lang=` (valid code), then the `lang` cookie, then `"en"`. Choosing a language sets the cookie `lang` (path `/`, SameSite=Lax, one year).
- Every page renders `<html lang="{code}">`.
- English output is unchanged: every existing golden transcript and copy test still passes untouched.
- Text taken from the deck (names, first words) appears inside quotation marks, unchanged and never inflected.
- Use Western digits and "%". Outside English, counts are digits.
- Every non-English page shows the draft notice from the catalogue key `draft_notice`. Its Kannada, Tamil and Malayalam text says "This translation is a draft and has not yet been checked by a native speaker." in that language.
- No new dependencies and no network use. Files are UTF-8.

## Review Focus

1. **An unknown `?lang=xx` or a tampered cookie:** fall back to English, and never crash or reflect the value. → Task 1
2. **A missing key or a placeholder mismatch in one language:** caught by a parity test, never a runtime KeyError on a page. → Tasks 1 and 3
3. **Leftover English words on a Kannada, Tamil or Malayalam page** (apart from deck names and the "Slide Proof" brand): caught by a script test on the rendered demo report. → Task 4
4. **Live progress status:** it reads in the page's language, including "Checking slide 3 of 8". → Task 2
5. **The plain-text report** opens correctly in Notepad: UTF-8 with BOM and CRLF line endings. → Task 5

---

### Task 1: Language core, start-page choice, interface catalogue (English only)

**Files:**
- Create `slideproof/i18n/__init__.py` and `slideproof/i18n/ui_en.py`.
- Modify `slideproof/web/app.py`, every template, and `slideproof/describe/coverage.py`.
- Test: `tests/test_i18n.py`.

**Interfaces:**
- `LANGS`, as given in Global Constraints.
- `resolve_lang(query: str | None, cookie: str | None) -> str`
- `t(lang: str, key: str, **kw) -> str`. It formats the template and falls back to the English entry only if a language module is missing entirely (never per key).
- `UI: dict[str, dict[str, str]]`, keyed by language code. `ui_en.UI` holds every fixed string from the templates and `app.py` errors.
- Jinja global `t` and template variable `lang`. Every template uses `{{ t(lang, "…") }}`.
- `coverage.py` functions gain a `lang="en"` keyword, and their text comes from the catalogue.

**Language choice:**
- The start page has a `<form method="get">` with a `<select name="lang" id="lang">` labelled by the catalogue key `language_label`, and a submit button.
- Each `<option>` carries its own `lang` attribute and shows its name from `LANGS`.

- [ ] **Step 1: Failing tests:**
  - `resolve_lang("kn", None) == "kn"`
  - `resolve_lang("xx", "ta") == "ta"`
  - `resolve_lang(None, "zz") == "en"`
  - `GET /?lang=ta` sets the cookie and renders `<html lang="ta">`.
  - `GET /?lang=<script>` renders `lang="en"` and the value doesn't appear in the HTML.
  - Every `{{ t(... "key") }}` used in templates exists in `ui_en.UI`. The test parses the templates with a regex.
  - Existing transcripts still pass.
- [ ] **Step 2:** Run. Expected: FAIL.
- [ ] **Step 3:** Implement.
- [ ] **Step 4:** Run `tests/test_i18n.py tests/test_web.py tests/test_transcript.py tests/test_presentable.py tests/test_layout_map.py`. Expected: PASS, with no transcript diff.
- [ ] **Step 5:** Commit `feat: language choice and interface catalogue (English)`.

### Task 2: Progress messages and errors as keys

**Files:** Modify `slideproof/analysis.py`, `verify.py`, `web/runs.py`, `web/app.py`, and `i18n/ui_en.py`. Test: `tests/test_i18n.py`, `tests/test_web.py`.

**Interfaces:**
- The progress callback type becomes `Callable[[str, dict], None]`: a key and its arguments.
- Keys:
  - `progress_reading`
  - `progress_rendering`
  - `progress_checking_slide {i} {n}`
  - `progress_applying`
  - `progress_copy` (prefix), with `{inner}` holding the formatted inner message
  - `progress_images`
- `RunStore` stores `(key, kwargs)`. `snapshot(run, lang)` returns the message formatted in `lang`. The status route reads the cookie.
- `error(request, key, status, **kw)` takes a catalogue key.
- `tools/record_demo.py` and `tools/nvda_pass.py` are unaffected, because they read the page.

- [ ] **Step 1: Failing tests:**
  - the status JSON for a running check, requested with cookie `lang=en`, equals today's English text;
  - an unknown run with `lang=en` gives today's `EXPIRED` text;
  - every progress and error key exists in `ui_en`.
- [ ] **Step 2:** Run. Expected: FAIL.
- [ ] **Step 3:** Implement.
- [ ] **Step 4:** Run `tests/test_web.py tests/test_analysis.py tests/test_i18n.py tests/test_transcript.py`. Expected: PASS.
- [ ] **Step 5:** Commit `feat: progress and error messages are catalogue keys`.

### Task 3: Per-language sentence builders (English refactor)

**Files:**
- Create `slideproof/describe/lang/__init__.py` and `slideproof/describe/lang/en.py`.
- Modify `describe/__init__.py`, `copy.py`, `spatial.py`, `names.py`, `layout_map.py`, and `web/compare.py` (alt text).
- Test: `tests/test_i18n.py`.

**Interfaces:**
- A language module provides:
  - `COPY` (check id → `(f, ctx) -> (headline, full)`), `GROUPED`, `FALLBACK` and `INTENT_GROUPED`;
  - `intent_sentence(m)`, `marked_sentence()`, `fix_label(f, label, el)` and `change_log(f, label, el)`;
  - `grid_location(rect, slide)`, `coverage_phrase(x)`, `portion_phrase(x)` and `kind_noun(kind)`;
  - `element_label(el, slide)`, `slide_map(slide, deck)`, `slide_prefix(n, hidden)` and `compare_alt(n, lines)`.
- `slideproof.describe.lang.module(code)` returns the module.
- `describe(finding, deck, intentional=False, marked=False, lang="en")`.
- The English module is today's code moved, with the same output.

- [ ] **Step 1: Failing tests:**
  - `module("en")` provides every name above.
  - A parity helper `missing_names(code)` returns `[]` for `"en"`.
  - Describing every demo-deck finding with `lang="en"` equals the output at `master` (snapshot the strings first, in the test).
- [ ] **Step 2:** Run. Expected: FAIL.
- [ ] **Step 3:** Move the code. Keep thin re-exports in `copy.py`, `spatial.py` and `names.py`, so existing imports and tests still work.
- [ ] **Step 4:** Run the full suite. Expected: all pass, with no transcript diff.
- [ ] **Step 5:** Commit `refactor: per-language sentence builders, English unchanged`.

### Task 4: Kannada, Tamil and Malayalam

**Files:**
- Create `slideproof/i18n/ui_kn.py`, `ui_ta.py`, `ui_ml.py`, and `slideproof/describe/lang/kn.py`, `ta.py`, `ml.py`.
- Test: `tests/test_i18n.py` and `tests/transcripts/report_kn.txt`.

**Rules for the drafts:**
- Write natural sentences in each language. Don't word-swap the English.
- Every sentence keeps the deck's quoted names standing alone, without case endings attached.
- Keep "Slide Proof", NVDA and file names as they are.
- Confidence words get translated.

- [ ] **Step 1: Failing tests, parametrised over kn, ta and ml:**
  - `missing_names(code) == []`.
  - The UI catalogue has the same keys as English, with the same `{placeholders}`.
  - The rendered demo report and result pages (`?lang=code`):
    - contain `<html lang="code">` and the `draft_notice`;
    - after removing quoted deck text, "Slide Proof", NVDA, digits, punctuation and file names, contain no word of three or more ASCII letters;
    - contain at least 50% characters from the language's Unicode block: Kannada U+0C80–0CFF, Tamil U+0B80–0BFF, Malayalam U+0D00–0D7F.
  - Every demo finding, every fix label and every change log describes without error in each language.
  - A golden transcript of the Kannada report, `report_kn.txt`.
- [ ] **Step 2:** Run. Expected: FAIL.
- [ ] **Step 3:** Write the three languages, one commit each, so a native reviewer can review one language at a time.
- [ ] **Step 4:** Run `tests/test_i18n.py tests/test_transcript.py tests/test_a11y.py`, plus axe on the Kannada report in light and dark modes. Expected: PASS.
- [ ] **Step 5:** Commit `feat: Kannada interface and findings (draft)`, `… Tamil …` and `… Malayalam …`.

### Task 5: Plain-text report

**Files:** Modify `web/app.py` and `templates/report.html`. Create `slideproof/describe/text_report.py`. Test: `tests/test_text_report.py`.

**Interfaces:**
- `text_report(analysis, lang, marked=frozenset()) -> str` produces, in this order:
  - the title line;
  - the summary sentence;
  - the coverage sentence;
  - then, for each tier heading, each finding's short line and full text, and its fix label if one exists;
  - in the result variant, the change log.
- `GET /runs/{id}/report.txt` serves it, encoded `utf-8-sig`, with `\r\n` line endings and `Content-Disposition` filename `{stem} report ({code}).txt`.
- The report page has a link labelled by the catalogue key `download_text_report`.

- [ ] **Step 1: Failing tests:**
  - The English text contains the summary and every finding headline.
  - The bytes start with `EF BB BF`.
  - The text has CRLF line endings.
  - The Kannada version passes the Task 4 script rule.
  - An unknown run gives 404.
- [ ] **Step 2:** Run. Expected: FAIL.
- [ ] **Step 3:** Implement.
- [ ] **Step 4:** Run the tests. Expected: PASS.
- [ ] **Step 5:** Commit `feat: download the report as text, in the chosen language`.

### Task 6: Verify with NVDA and document

**Files:** Modify `tools/nvda_pass.py` (optional `--lang`), main spec §8 and §12.3, and the About page. Create `docs/testing/2026-12-01-regional-languages.md`.

- [ ] **Step 1:** Run the full suite. Expected: all pass.
- [ ] **Step 2:** Ask the user first, because it needs hands off for about 3 minutes. Run `tools/nvda_pass.py --lang kn`. NVDA's log records each utterance's language. Confirm that the report's speech is tagged `kn`, and that NVDA switched language (automatic language switching is on by default). Record what eSpeak said, and repeat for ta and ml. If NVDA did not switch, write down the setting the user needs, and don't claim it works.
- [ ] **Step 3:** Write the doc:
  - what is translated;
  - that the translations are drafts by Claude;
  - what NVDA did;
  - how to switch NVDA's voice language;
  - a request for native-speaker review, one language at a time.
- [ ] **Step 4:** Update the spec §12.3 entry from "regional voices" to "regional-language output (done, drafts)".
- [ ] **Step 5:** Commit `docs: regional-language output and NVDA check`.
