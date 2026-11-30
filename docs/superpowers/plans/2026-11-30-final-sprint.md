# Final Sprint (M4 + M5, NVDA only) Implementation Plan

> **For agentic workers:** REQUIRED SUB-SKILL: Use superpowers:subagent-driven-development (recommended) or superpowers:executing-plans to implement this plan task-by-task. Steps use checkbox (`- [ ]`) syntax for tracking.

**Goal:** Finish every planned Slide Proof feature (fixes F5–F7, "Mark as intentional", threshold check, NVDA-only documents) and update tomorrow's presentation to match.

**Architecture:** Each new fix is planned by its check and stored as `Fix.params`, written to the copy by a new writer function, and verified by the existing `export_and_verify` loop. Marking a finding as intentional is per-run state that `prioritise` reads.

**Tech Stack:** Python 3.12 venv, python-pptx 1.0.2, FastAPI/Jinja2, LibreOffice 26.8.3, pytest, Playwright (Edge), NVDA.

**Spec:** docs/superpowers/specs/2026-11-30-final-sprint-design.md (main spec: docs/superpowers/specs/2026-11-20-slide-layout-checker-design.md §9)

## Global Constraints

- F5, F6 and F7 have safety `"confirm"`, so they are never pre-ticked. Fix labels end with "Check the result." instead of "Safe fix."
- Fix order stays `FIX_ORDER = ["F4", "F5", "F3", "F2", "F1", "F7", "F6"]`.
- The fixer edits only frames, run font names, run font sizes, or deletes shapes. Nothing else in the XML changes.
- No new dependencies and no downloads. Never disable TLS verification.
- NVDA only: remove JAWS from plans and from user-facing text, and say why where it matters ("JAWS is paid; NVDA is free").
- Any existing golden transcript that changes is regenerated with `UPDATE_TRANSCRIPTS=1`, and its diff is read. Line-ending-only changes are restored.
- Commit by explicit path, on a green targeted run. Run the full suite at the end of Tasks 4 and 6.

## Review Focus

1. **F6 has no room:** the slide is full, or the cover is a background or a group member. Expect no fix, and the advice "No automatic fix for this one." → Task 3
2. **F7 needs a size below 14 pt:** expect no fix. → Task 2
3. **F5 when the main font is the theme font:** remove the explicit font so the theme font applies; never write the name "(theme)". → Task 1
4. **A finding marked intentional:** it moves sections, leaves the counts, and its fix is not applied even if the form still sends it. → Task 4
5. **The demo still matches its answer key,** with F6 now offered on slide 3 and F7 on slide 6. → Task 3

---

### Task 1: F5, use the deck's main font

**Files:** Modify `slideproof/checks/fonts.py`, `slideproof/fixes/__init__.py`, `slideproof/fixes/writer.py`, `slideproof/describe/__init__.py`. Test: `tests/test_fonts.py`, `tests/test_fixes.py`.

**Interfaces:**
- Produces `Fix("F5", "confirm", e.id, {"font": str | None})`. `None` means the theme font: remove the explicit `latin` typeface.
- Produces `set_font(prs, slide_id: int, shape_id: int, font: str | None) -> None` in `writer.py`. It sets every run in the shape and keeps size, bold and italic.
- Fix label: `Change it to {font}. Check the result.`, or `Change it to the theme font. Check the result.`
- Change log: `Slide {n}: {label} now uses {font}.`, or `… now uses the theme font.`

- [ ] **Step 1: Failing tests:**
  - On the demo deck, C9 on slide 5 has `fix.kind == "F5"`, with safety `"confirm"` and params `{"font": None}`, because the demo's main font is the theme font.
  - Applying it and reloading gives runs whose `font.name` is None.
  - A deck whose main font is the explicit "Arial" gives `{"font": "Arial"}`.
  - Export-and-verify on the demo with only F5 selected: the slide 5 C9 is resolved and nothing is rolled back.
- [ ] **Step 2:** Run. Expected: FAIL.
- [ ] **Step 3:** Implement. No fix for elements in a group (`e.group_id`) or not `e.fixable`, the same as F3.
- [ ] **Step 4:** Run `tests/test_fonts.py tests/test_fixes.py tests/test_describe.py`. Expected: PASS.
- [ ] **Step 5:** Commit `feat: F5 uses the deck's main font`.

### Task 2: F7, fit text by shrinking the font

**Files:** Modify `slideproof/checks/overflow.py`, `fixes/__init__.py`, `fixes/writer.py`, `describe/__init__.py`. Test: `tests/test_overflow.py`, `tests/test_fixes.py`.

**Interfaces:**
- Produces `Fix("F7", "confirm", e.id, {"sizes": list[float]})`, with one new size per paragraph, in points.
- Produces `set_paragraph_sizes(prs, slide_id, shape_id, sizes: list[float]) -> None`. It sets every run in paragraph i to `sizes[i]`.

**Algorithm, offered only for edge `"bottom"`:**
- `scale = 0.95 / (1 + amount)`.
- Each paragraph gets `floor(size × scale)`, where size comes from `e.paragraphs`; a None size counts as 18.
- If any new size is below 14, offer no fix.
- No fix for elements in a group or not `e.fixable`.

**Copy:**
- Label: `Make the text smaller to fit (down to {min} point). Check the result.`
- Change log: `Slide {n}: text in {label} made smaller to fit its box (now {min} point).`

- [ ] **Step 1: Failing tests:**
  - Synthetic: C3 with `amount=0.2` and paragraphs at 24 pt gives sizes `[floor(24 × 0.95 / 1.2)] = [19]`.
  - 16 pt paragraphs with `amount=0.5` give no fix (10 < 14).
  - A right-edge C3 gives no fix.
  - Writer: sizes are applied per paragraph.
  - (soffice) On the demo deck, slide 6 C3 offers F7; exporting only F7 resolves it, or it is reported as rolled back with a reason. Assert whichever really happens, and ledger which.
- [ ] **Step 2:** Run. Expected: FAIL.
- [ ] **Step 3:** Implement.
- [ ] **Step 4:** Run `tests/test_overflow.py tests/test_fixes.py`. Expected: PASS.
- [ ] **Step 5:** Commit `feat: F7 fits overflowing text by shrinking it`.

### Task 3: F6, resolve an overlap

**Files:** Create `slideproof/fixes/placement.py`. Modify `checks/overlap.py`, `checks/hidden.py`, `fixes/__init__.py`, `describe/__init__.py`. Test: `tests/test_placement.py`, `tests/test_overlap.py`.

**Interfaces:**
- Produces `find_placement(mover: Rect, obstacles: list[Rect], slide: Rect) -> tuple[Rect, float] | None` in `placement.py`. It returns the new frame and its scale.
- Produces `Fix("F6", "confirm", upper.id, {"frame": [x, y, w, h], "scale": float})`, applied with the existing `set_frame`.

**Algorithm (main spec §9.1, made exact):**
- The usable area is the slide inset by 0.2 in (182880 EMU).
- Candidates are positions on a 0.1 in grid at scales 1.0, 0.9, 0.8 and 0.7. Keep the aspect ratio, scaled about the original centre.
- A candidate is valid if it lies inside the usable area and intersects no obstacle.
- Cost = (centre displacement in inches) + 2 × (1 − scale) × (longer side in inches). Choose the lowest cost; on a tie, the first by (scale descending, y, x).
- Return None if no candidate is valid.

**Who moves:**
- The upper element of a C2 or C11 pair, only when it is a picture or filled shape without text, `fixable`, not in a group, with rotation 0, and not a background.
- Obstacles are the `content_box` of every other element on the slide (rendered spans when linked), excluding background elements.

**Copy:**
- Label: `Move the {label} so it no longer covers anything{, and shrink it to {pct}%}. Check the result.`
- Change log: `Slide {n}: {label} moved so it no longer covers other content{ and shrunk to {pct}%}.`

- [ ] **Step 1: Failing tests:**
  - `find_placement`:
    - A free slide half: the mover shifts right with scale 1.0 and the smallest displacement.
    - A full slide: returns None.
    - The result never intersects an obstacle and stays inside the 0.2 in margin.
  - The demo deck's slide 3 C2 offers F6. (soffice) Exporting only F6 resolves it with `new_visible == 0`.
  - The demo answer-key tests still pass unchanged.
- [ ] **Step 2:** Run. Expected: FAIL.
- [ ] **Step 3:** Implement.
- [ ] **Step 4:** Run `tests/test_placement.py tests/test_overlap.py tests/test_hidden.py tests/test_corpus.py -k demo`. Expected: PASS.
- [ ] **Step 5:** Commit `feat: F6 moves a covering picture or shape out of the way`.

### Task 4: Mark as intentional

**Files:** Modify `slideproof/prioritise.py`, `web/runs.py`, `web/app.py`, `web/templates/report.html`, `describe/__init__.py`, `describe/copy.py`. Test: `tests/test_web.py`, `tests/test_prioritise.py`, plus transcripts.

**Interfaces:**
- `Run.marked: set[str]` holds `Finding.id` values.
- `prioritise(findings, slides_checked, intent_threshold=None, marked: frozenset[str] = frozenset())`: findings in `marked` go to `intentional`.
- `POST /runs/{id}/mark/{finding_id}` and `POST /runs/{id}/unmark/{finding_id}` return 303 to `/runs/{id}/report#{finding_id}`, or 404 for an unknown id.
- `describe(..., marked: bool = False)` appends `You marked this as intentional.`

**Report:**
- Each visible or minor finding gets `<button formaction="/runs/{id}/mark/{fid}" formmethod="post">Mark as intentional</button>` after its fix fieldset.
- A finding marked by the user gets `Move back to the main list` in the same way.
- After the redirect, focus goes to the heading named in the URL fragment if it exists, otherwise to the h1.
- Export ignores fix ids of marked findings.

- [ ] **Step 1: Failing tests:**
  - Prioritise moves a marked finding.
  - Web: marking moves the finding, the summary counts change (`1 probably intentional`), and the fix is unticked. Posting that fix to export does not apply it.
  - Unmarking restores it.
  - An unknown id gives 404.
- [ ] **Step 2:** Run. Expected: FAIL.
- [ ] **Step 3:** Implement. The focus script lives in `report.html`.
- [ ] **Step 4:** Run the web, prioritise and a11y tests. Regenerate the transcripts and read their diffs. Run the full suite. Expected: PASS.
- [ ] **Step 5:** Commit `feat: mark a finding as intentional for this run`.

### Task 5: Threshold check on installed templates

**Files:** Create `tools/check_installed_decks.py` and `docs/testing/2026-11-30-template-check.md`.

- [ ] **Step 1:** Write the script:
  - It converts `C:\Program Files\Microsoft Office\root\Templates\1033\*.potx` (9 decks) and the 23 LibreOffice `.otp` templates to .pptx in a temp folder.
  - It analyses each with rendering.
  - It writes one contact sheet per visible finding (the slide PNG with the finding's box outlined in red) and a CSV.
- [ ] **Step 2:** Judge every visible finding by looking at its sheet: real, intended design, or false alarm. Record the table and the precision of the visible tier in the doc, stating that Claude judged it, not a person, and that these are templates, not user decks.
- [ ] **Step 3:** If precision is below 80%, find the check responsible, fix the threshold with a failing test first, and ledger a ruling. Otherwise change nothing.
- [ ] **Step 4:** Commit `docs: threshold check on installed templates`.

### Task 6: NVDA guide, study materials, spec and presentation

**Files:**
- Create `docs/guides/nvda-quick-start.md` and `docs/study/` (`protocol.md`, `consent.md`, `tasks.md`, `sus.md`).
- Modify the main spec (§2, §8.3, §13 and the M4/M5 rows of §14), `slideproof/web/templates/about.html` (fix the rollback wording), `tools/make_talk_deck.py`, `docs/presentation/demo-script.md`, and the tests that pin those texts.

- [ ] **Step 1: NVDA guide.** Get NVDA free from nvaccess.org. Cover start and stop, the keys Slide Proof needs (H, 2, Tab, Space, Enter, Ctrl, NVDA+Down Arrow / NVDA+A), and how to check a deck with Slide Proof. Note that NVDA's menus come in Kannada, Malayalam and Tamil (under Preferences, General).
- [ ] **Step 2: Study materials,** following main spec §13: NVDA only, 5–8 participants, planted-error decks, the SUS questions, and offline handling of personal decks.
- [ ] **Step 3: Spec.**
  - Target users: NVDA, with JAWS removed because it costs money.
  - M4 and M5 rows ✅, with what was really done.
  - Change F7 to shrinking the font.
  - Add Office suite and regional languages as future work.
- [ ] **Step 4: About page.** Change the rollback sentence to: "If a fix doesn't work, or causes a new visible problem for that object, it is undone."
- [ ] **Step 5: Talk deck.**
  - Slide 3: "Blind presenters who use NVDA".
  - Slide 6: "Testing with blind users", "Teaching NVDA and Slide Proof", "Kannada, Malayalam and Tamil", "Word and Excel next", and "Can you introduce us to testers?"
  - Update the tests and rebuild the deck.
- [ ] **Step 6: Demo script.** At 2:30, tick the slide 3 overlap fix (its key sequence) and update the expected result line. Add a mark-as-intentional moment for the 15-minute version. Add Q&A entries on JAWS and on Word/Excel.
- [ ] **Step 7:** Run the full suite. Expected: all pass. Commit `docs: NVDA guide, study materials, spec and presentation for the final sprint`.

### Task 7: Verify, review, re-record

- [ ] **Step 1:** Run the realistic-deck audit script again (demo deck, corpus, templates): every offered fix applied, 0 new visible problems, and rollbacks listed.
- [ ] **Step 2:** Do an NVDA pass with `tools/nvda_pass.py` and compare the script's quotes. **Ask the user first: hands off, about 3 minutes.**
- [ ] **Step 3:** Get a fresh final review on the most capable model, then make one fix pass.
- [ ] **Step 4:** Update `record_demo.py`'s steps if the flow changed. Re-record the backup video, asking the user first. Update the PR description.
- [ ] **Step 5:** Push and open the PR.
