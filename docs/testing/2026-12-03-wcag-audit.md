## Accessibility Audit: Slide Proof web interface (all pages)
**Standard:** WCAG 2.1 AA | **Date:** 2026-12-03 | **Branch:** `regional-languages` (98acbad)

**Pages covered:**
- start page
- About page
- progress page
- report, with every `<details>` closed and then open
- result page, including the before/after pictures
- 404 / expired page
- empty-upload error
- bad-file error

Each page was checked in English and Kannada, in light and in dark mode.

**Method:**
- axe-core (every rule, not only serious ones) through Playwright and Edge.
- Scripted keyboard Tab walk, with the computed focus outline recorded at each stop.
- Contrast worked out from the CSS tokens.
- Reflow at 320 CSS px, which is the same as 400% zoom at 1280 px.
- WCAG 1.4.12 text-spacing override.
- Reading the templates in `slideproof/web/templates/`.

No new screen-reader session was run for this audit. NVDA results come from [nvda-walkthrough.md](nvda-walkthrough.md) and [2026-12-01-regional-languages.md](2026-12-01-regional-languages.md).

### Summary
**Issues found:** 7 | **Critical:** 0 | **Major:** 2 | **Minor:** 5

axe found **0 violations** on every page, in both languages and both colour schemes. Its only "needs review" item was the contrast of text inside a closed `<details>`, and that text passes once the section is open. Every colour pair passes with a wide margin. The pages reflow at 320 px without sideways scrolling.

The problems below are about how the pages behave, not markup errors.

### Findings

#### Perceivable
| # | Issue | WCAG Criterion | Severity | Recommendation |
|---|-------|---------------|----------|----------------|
| 1 | On Kannada, Tamil and Malayalam pages, text quoted from the deck (for example `"Team photo"`, `"Our team"`) has no `lang` attribute. NVDA therefore reads English deck text with the Kannada/Tamil/Malayalam voice. 0 elements inside `<main>` have a `lang` attribute. | 3.1.2 Language of Parts | 🟡 Major | Wrap quoted deck text in `<span lang="…">`. Take the language from the run's own `a:rPr/@lang` (PowerPoint stores one per text run), or use `en` when the text is in Latin script. Then check with eSpeak NG how it sounds. |

#### Operable
| # | Issue | WCAG Criterion | Severity | Recommendation |
|---|-------|---------------|----------|----------------|
| 2 | **"Mark as intentional" / "Move back to the main list" throws away the user's fix choices.** Reproduced: untick `fix-C10-…`, mark finding C4, and after the reload C10 is ticked again. A blind user who works down the list will not notice that earlier choices were reset. | 3.2.2 On Input (unexpected change); WCAG 3.3.4 intent | 🟡 Major | Keep the ticks on the server. Either send the current ticks with the mark form (`<button formaction>` inside the export form, with mark/unmark as `name`/`value`), or store the choices on `run` and use them when the report is drawn again. |
| 3 | The language `<select>` is 89×19 px. Every button is ≥ 44 px tall. | 2.5.5 Target Size (AAA; 2.5.8 in WCAG 2.2) | 🟢 Minor | Give `select` the same `min-height: 44px; font: inherit` as the buttons. Checkboxes (20 px) are fine because the whole label can be clicked. |

#### Understandable
| # | Issue | WCAG Criterion | Severity | Recommendation |
|---|-------|---------------|----------|----------------|
| 4 | Pressing "Check slides" with no file opens a separate error page. Focus lands on `<body>`, and the user has to go back to the form. The error text is clear, and `role="alert"` announces it. | 3.3.1 Error Identification (passes); 3.3.3 Error Suggestion | 🟢 Minor | Show the start page again with the error next to the field. Use `aria-invalid="true"` and `aria-describedby` on `#file`, and move focus to it. Add `required` so the browser catches it first. |
| 5 | The error page's `<h1>` says only "Slide Proof", so a heading jump does not say what went wrong. | 2.4.6 Headings and Labels | 🟢 Minor | Use the problem title (the "Problem" key) as the `<h1>`. |
| 6 | After marking a finding, focus goes to its heading, which is now under "Probably intentional". Nothing says that the finding moved. | 4.1.3 Status Messages (best practice; this is a page load) | 🟢 Minor | Add a one-line `role="status"` note such as "Moved to Probably intentional.", in each of the four languages. |

#### Robust
| # | Issue | WCAG Criterion | Severity | Recommendation |
|---|-------|---------------|----------|----------------|
| 7 | Each finding is a named `<section>`, so NVDA lists it as a "region" landmark: 10 on the demo deck. Two findings on the same slide also have identical "Layout of slide 4" summaries, which is unclear in the list of form controls. | 1.3.1 / 2.4.6 (best practice) | 🟢 Minor | Use `<article>`, or keep `<section>` without the label, to tidy the landmark list. Name the summary after its finding, for example `aria-describedby="{{ it.f.id }}"` on `<summary>`. |

### Color Contrast Check
| Element | Foreground | Background | Ratio | Required | Pass? |
|---------|-----------|------------|-------|----------|-------|
| Body text (light) | #1a1a1a | #ffffff | 17.40:1 | 4.5:1 | ✅ |
| Footer / muted (light) | #4a4a4a | #ffffff | 8.86:1 | 4.5:1 | ✅ |
| Link (light) | #0b4fb3 | #ffffff | 7.54:1 | 4.5:1 | ✅ |
| Link on finding card (light) | #0b4fb3 | #f6f7f9 | 7.04:1 | 4.5:1 | ✅ |
| Button text (light) | #ffffff | #0b4fb3 | 7.54:1 | 4.5:1 | ✅ |
| Status box text (light) | #1a1a1a | #e8f0fb | 15.16:1 | 4.5:1 | ✅ |
| Card border (light) | #6b7280 | #ffffff | 4.83:1 | 3:1 | ✅ |
| Focus ring (light, 2 px offset on page) | #0b4fb3 | #ffffff | 7.54:1 | 3:1 | ✅ |
| Body text (dark) | #f0f2f5 | #121417 | 16.45:1 | 4.5:1 | ✅ |
| Footer / muted (dark) | #c3c8d0 | #121417 | 10.98:1 | 4.5:1 | ✅ |
| Link (dark) | #7db4ff | #121417 | 8.65:1 | 4.5:1 | ✅ |
| Link on finding card (dark) | #7db4ff | #1c2026 | 7.67:1 | 4.5:1 | ✅ |
| Button text (dark) | #0a1a30 | #7db4ff | 8.18:1 | 4.5:1 | ✅ |
| Status box text (dark) | #f0f2f5 | #1b2a40 | 12.90:1 | 4.5:1 | ✅ |
| Card border (dark) | #8b93a0 | #121417 | 5.96:1 | 3:1 | ✅ |
| Focus ring (dark) | #7db4ff | #121417 | 8.65:1 | 3:1 | ✅ |

### Keyboard Navigation
| Element | Tab Order | Enter/Space | Escape | Arrow Keys |
|---------|-----------|-------------|--------|------------|
| Start page: file input → Check slides → Try the demo → language select → Change language → How Slide Proof works | 1–6, follows reading order | Opens the file picker / submits | n/a | Select: changes the option without reloading (a separate button applies it, which passes 3.2.2) |
| Report: Download as text → per finding: fix checkbox → Mark button → "Layout of slide N" summary → … → Create corrected copy | Follows reading order | Ticks the box / submits / opens and closes details | n/a | n/a |
| Report after Mark | Focus goes to the moved finding's `<h3>` (`#hash` + script) | — | — | — |
| Progress → report/result | On load, focus goes to the `<h1>` | — | — | — |

There are no keyboard traps. Every stop shows a 3 px solid outline (`:focus-visible`). No timed content.

### Screen Reader
| Element | Announced As | Issue |
|---------|-------------|-------|
| Progress message | `role="status"`, updated no more than every 3 s | none |
| Upload / analysis errors | `role="alert"` | none |
| Mark button | "Mark as intentional, button, <finding heading>" (`aria-describedby`) | none |
| Fix checkbox | "Fix for this problem, grouping, <fix label>, check box" | none |
| Quoted deck text on kn/ta/ml pages | Read with the page's Indic voice | #1 |
| Before/after pictures | Alt text says what changed, e.g. "Slide 4 before and after: picture "Team photo" restored to its natural shape…" | none |

### Also checked, all passed
- Reflow at 320 px: no sideways scrolling on the start, About or report pages.
- WCAG 1.4.12 text spacing: no clipped controls.
- `<html lang>` is correct on every page.
- The language options carry their own `lang`.
- Landmarks are `main` and `footer`.
- Heading order is h1 → h2 → h3.

### Priority Fixes
1. **Keep fix ticks when a finding is marked (#2).** Without this, keyboard and screen-reader users lose choices without being told, and the corrected copy can include fixes they had turned off.
2. **Tag the language of quoted deck text (#1).** This makes deck names understandable for Kannada, Tamil and Malayalam users, who are the main audience of this branch.
3. **Inline upload error and a clearer error heading (#4, #5).** This makes the first step easier to recover from.
4. **Minor polish (#3, #6, #7):** select height, "moved" status line, tidier landmark list.
