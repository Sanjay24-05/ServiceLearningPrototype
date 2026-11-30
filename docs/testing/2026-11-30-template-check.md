# Threshold check on installed presentation templates (2026-11-30)

**Result: visible-tier precision 58 / 70 = 83%, judged by Claude. The 80% target was met with no threshold changes.**

**Who judged this.** Claude judged every finding by looking at its contact sheet (the rendered slide with the finding's box outlined in red). No person did. The same reviewer wrote the rule below and judged the results, so the figures are an informed opinion, not independent ground truth.

**Sample.** These are professional templates (Microsoft Office and LibreOffice), not decks made by students. Their sample slides keep placeholders empty and carry decorative artwork, so they test false alarms. **There is no recall test**: nothing here shows that real mistakes are found. Pitchbook dominates the sample (35 of the 70 visible findings).

**The rule.** C6 (small text) and C7 (contrast) measure whether the audience can read the text. That is true or false whatever the designer intended, so deliberately small or low-contrast text counts as real, unless it is not meant to be read (a placeholder prompt, a decorative watermark). "Deliberate design" is not-real only for C1 and C2, where the position is the design.

**53 of the 58 real findings are C6/C7 findings, which count as real by that rule, so the figure mostly reflects the rule.**

**Tuning.** An earlier pass loosened C1, C2, C6 and C7 and reached 94%. It was reverted: the target was already met under the corrected rule, and each loosening could hide a real mistake (a picture clipping the end of a line, a demoted arrow or callout, a real 8 pt source line). The only code change kept is that C6 ignores blank spacer spans, with its test.

Tool: `tools/check_installed_decks.py` converts each template to .pptx with LibreOffice, runs `analyse()` with rendering, writes one contact sheet per visible finding and a CSV. Sheets and temporary decks are not committed.

## Decks and conversion

29 templates: 6 Microsoft `.potx` from `C:\Program Files\Microsoft Office\root\Templates\1033` (ClassicPhotoAlbum, ContemporaryPhotoAlbum, Pitchbook, QuizShow, Training, WidescreenPresentation; the brief expected 9, only 6 are installed) and 23 LibreOffice `.otp`.

**Conversion failures:** none. All 29 converted and were analysed.

Two conversion artefacts were ignored when judging: LibreOffice renders Pitchbook's SmartArt (slide 6) with broken wrapping, and QuizShow's empty-placeholder prompt text shows through the labels.

## Counts

417 findings: 70 visible, 347 minor.

| Check | Visible | Real | Deliberate design | False alarm | Precision |
|---|---|---|---|---|---|
| C1 off the slide | 6 | 0 | 6 | 0 | 0% |
| C2 covered content | 5 | 0 | 0 | 5 | 0% |
| C4 distorted picture | 2 | 2 | 0 | 0 | 100% |
| C5 low resolution | 3 | 3 | 0 | 0 | 100% |
| C6 small text | 21 | 20 | 0 | 1 | 95% |
| C7 low contrast | 33 | 33 | 0 | 0 | 100% |
| **All** | 70 | 58 | 6 | 6 | 83% |

### Known limits (future work, not tuned)

C1 and C2 were 0 of 11 real on these templates: 6 deliberate design (Yellow Idea half-donut, Training swirl) and 5 false alarms (two Pitchbook logo overlaps of 5-6%, two Training transparent swirls, one arrow bounding box). C6 has one false alarm: a 12 pt caption rendered as 11.99 pt. These are listed for future work; none was tuned.

### Per-deck counts

| Deck | Visible | Minor |
|---|---|---|
| Beehive | 0 | 4 |
| Blue_Curve | 0 | 4 |
| Blueprint_Plans | 0 | 4 |
| Candy | 3 | 64 |
| ClassicPhotoAlbum | 4 | 3 |
| ContemporaryPhotoAlbum | 4 | 4 |
| DNA | 0 | 2 |
| Focus | 0 | 11 |
| Forestbird | 0 | 8 |
| Freshes | 0 | 34 |
| Grey_Elegant | 0 | 30 |
| Growing_Liberty | 8 | 66 |
| Inspiration | 0 | 2 |
| Lights | 0 | 7 |
| Metropolis | 0 | 2 |
| Midnightblue | 0 | 6 |
| Nature_Illustration | 0 | 4 |
| Pencil | 0 | 4 |
| Piano | 0 | 4 |
| Pitchbook | 33 | 3 |
| Portfolio | 0 | 6 |
| Progress | 0 | 8 |
| QuizShow | 5 | 1 |
| Sunset | 0 | 3 |
| Training | 4 | 12 |
| Vintage | 0 | 9 |
| Vivid | 0 | 5 |
| WidescreenPresentation | 4 | 5 |
| Yellow_Idea | 5 | 32 |

### Minor tier counts (not judged)

| Check | Count |
|---|---|
| C10 | 315 |
| C4 | 2 |
| C5 | 15 |
| C6 | 2 |
| C7 | 7 |
| C9 | 6 |
| Total | 347 |

C10 (empty placeholders, no title) dominates, as expected for templates with empty sample slides.

## Judgement table (every visible finding)

| Deck | Check | Slide | Element | Verdict | Reason |
|---|---|---|---|---|---|
| ClassicPhotoAlbum | C4 | 2 | j0390471.jpg | real | Photo is 600x591 px shown at 3:4; the original .potx has the same 26% stretch, no crop. |
| ClassicPhotoAlbum | C4 | 4 | Rectangle 3 | real | Photo is 600x591 px shown at 3:4; the original .potx has the same 26% stretch, no crop. |
| ClassicPhotoAlbum | C5 | 6 | mnts-sky.png | real | Picture at 68 dpi; soft when projected. |
| ClassicPhotoAlbum | C5 | 7 | waterfall_j0262353.png | real | Full-slide picture at 47 dpi; visibly soft. |
| ContemporaryPhotoAlbum | C5 | 1 | j0178459.jpg | real | Title picture at 70 dpi; soft edges visible. |
| ContemporaryPhotoAlbum | C6 | 3 | …then click the placehol | false alarm | Rendered size is 11.99 pt: 12 pt text counted as 11. |
| ContemporaryPhotoAlbum | C7 | 3 | Choose a layout… | real | White on orange/green sample text, 2.1-2.2:1; weak on the slide. |
| ContemporaryPhotoAlbum | C7 | 3 | …then click the placehol | real | White on orange/green sample text, 2.1-2.2:1; weak on the slide. |
| Pitchbook | C2 | 2 | My Logo | false alarm | 5-6% bounding-box overlap with the logo area; nothing collides on the slide. |
| Pitchbook | C2 | 2 | ContosoLogo.jpg | false alarm | 5-6% bounding-box overlap with the logo area; nothing collides on the slide. |
| Pitchbook | C6 | 2 | About the Template | real | 10-11 pt header/body text, below 12 pt; hard to read when projected, whatever the print intent. |
| Pitchbook | C6 | 2 | Pitchbooks are structure | real | 10-11 pt header/body text, below 12 pt; hard to read when projected, whatever the print intent. |
| Pitchbook | C6 | 2 | Customizing the Logo | real | 10-11 pt header/body text, below 12 pt; hard to read when projected, whatever the print intent. |
| Pitchbook | C6 | 2 | To customize this templa | real | 10-11 pt header/body text, below 12 pt; hard to read when projected, whatever the print intent. |
| Pitchbook | C6 | 2 | Sections of Slides | real | 10-11 pt header/body text, below 12 pt; hard to read when projected, whatever the print intent. |
| Pitchbook | C6 | 2 | To distinguish between s | real | 10-11 pt header/body text, below 12 pt; hard to read when projected, whatever the print intent. |
| Pitchbook | C6 | 4 | Fiscal Year 2005 Annual | real | 10-11 pt header/body text, below 12 pt; hard to read when projected, whatever the print intent. |
| Pitchbook | C6 | 4 | Market Risk | real | 10-11 pt header/body text, below 12 pt; hard to read when projected, whatever the print intent. |
| Pitchbook | C6 | 4 | Fiscal Year 2004 | real | 10-11 pt header/body text, below 12 pt; hard to read when projected, whatever the print intent. |
| Pitchbook | C6 | 5 | Market Distribution | real | 10-11 pt header/body text, below 12 pt; hard to read when projected, whatever the print intent. |
| Pitchbook | C6 | 5 | 1st Year Sales Figures | real | 10-11 pt header/body text, below 12 pt; hard to read when projected, whatever the print intent. |
| Pitchbook | C6 | 5 | Our perennial 3rd Quarte | real | 10-11 pt header/body text, below 12 pt; hard to read when projected, whatever the print intent. |
| Pitchbook | C6 | 5 | Financial Summary | real | 10-11 pt header/body text, below 12 pt; hard to read when projected, whatever the print intent. |
| Pitchbook | C6 | 6 | Market Share by Division | real | 10-11 pt header/body text, below 12 pt; hard to read when projected, whatever the print intent. |
| Pitchbook | C6 | 6 | Organizational Structure | real | 10-11 pt header/body text, below 12 pt; hard to read when projected, whatever the print intent. |
| Pitchbook | C6 | 6 | Business Process Model | real | 10-11 pt header/body text, below 12 pt; hard to read when projected, whatever the print intent. |
| Pitchbook | C6 | 6 | Summary | real | 10-11 pt header/body text, below 12 pt; hard to read when projected, whatever the print intent. |
| Pitchbook | C6 | 6 | This has been a pivotal | real | 10-11 pt header/body text, below 12 pt; hard to read when projected, whatever the print intent. |
| Pitchbook | C7 | 2 | About the Template | real | Small bold white on tan header bar, 3.4:1 (needs 4.5); meant to be read, hard to read projected. |
| Pitchbook | C7 | 2 | Customizing the Logo | real | Small bold white on tan header bar, 3.4:1 (needs 4.5); meant to be read, hard to read projected. |
| Pitchbook | C7 | 2 | Sections of Slides | real | Small bold white on tan header bar, 3.4:1 (needs 4.5); meant to be read, hard to read projected. |
| Pitchbook | C7 | 4 | Fiscal Year 2005 Annual | real | Small bold white on tan header bar, 3.4:1 (needs 4.5); meant to be read, hard to read projected. |
| Pitchbook | C7 | 4 | Market Risk | real | Small bold white on tan header bar, 3.4:1 (needs 4.5); meant to be read, hard to read projected. |
| Pitchbook | C7 | 4 | Fiscal Year 2004 | real | Small bold white on tan header bar, 3.4:1 (needs 4.5); meant to be read, hard to read projected. |
| Pitchbook | C7 | 5 | Market Distribution | real | Small bold white on tan header bar, 3.4:1 (needs 4.5); meant to be read, hard to read projected. |
| Pitchbook | C7 | 5 | 1st Year Sales Figures | real | Small bold white on tan header bar, 3.4:1 (needs 4.5); meant to be read, hard to read projected. |
| Pitchbook | C7 | 5 | Financial Summary | real | Small bold white on tan header bar, 3.4:1 (needs 4.5); meant to be read, hard to read projected. |
| Pitchbook | C7 | 6 | Market Share by Division | real | Small bold white on tan header bar, 3.4:1 (needs 4.5); meant to be read, hard to read projected. |
| Pitchbook | C7 | 6 | Organizational Structure | real | Small bold white on tan header bar, 3.4:1 (needs 4.5); meant to be read, hard to read projected. |
| Pitchbook | C7 | 6 | Business Process Model | real | Small bold white on tan header bar, 3.4:1 (needs 4.5); meant to be read, hard to read projected. |
| Pitchbook | C7 | 6 | Summary | real | Small bold white on tan header bar, 3.4:1 (needs 4.5); meant to be read, hard to read projected. |
| QuizShow | C7 | 8 | Distance | real | White label on amber button, 1.8:1; hard to read. |
| QuizShow | C7 | 8 | Temperature | real | White label on amber button, 1.8:1; hard to read. |
| QuizShow | C7 | 8 | Elapsed Time | real | White label on amber button, 1.8:1; hard to read. |
| QuizShow | C7 | 8 | Weight | real | White label on amber button, 1.8:1; hard to read. |
| QuizShow | C7 | 8 | Rate of Travel | real | White label on amber button, 1.8:1; hard to read. |
| Training | C1 | 5 | Picture 12 | deliberate design | Decorative swirl bleeding off the corner. |
| Training | C2 | 3 | Picture 11 | false alarm | Transparent swirl picture over the title; the text stays fully legible. |
| Training | C2 | 5 | Picture 12 | false alarm | Transparent swirl picture over the title; the text stays fully legible. |
| Training | C2 | 12 | Freeform 15 | false alarm | Arrow bounding box overlaps the "Get Experienced" box; the arrow curve itself does not touch the text. |
| WidescreenPresentation | C6 | 8 | 16x9 | real | 10 pt "16x9"/"4x3" labels are meant to be read and are below 12 pt. |
| WidescreenPresentation | C6 | 8 | 4x3 | real | 10 pt "16x9"/"4x3" labels are meant to be read and are below 12 pt. |
| WidescreenPresentation | C7 | 1 | Tips and tools for creat | real | Large white title on teal, 2.9:1 (needs 3); meant to be read, marginal. |
| WidescreenPresentation | C7 | 5 | Widescreen Pictures | real | Large white title on teal, 2.9:1 (needs 3); meant to be read, marginal. |
| Candy | C7 | 2 | 2 | real | White "2" on light blue, 1.9:1; barely visible. |
| Candy | C7 | 6 | 2 | real | Step number on amber, 2.9:1 (needs 3); meant to be read, marginal. |
| Candy | C7 | 10 | 3 | real | Step number on amber, 2.9:1 (needs 3); meant to be read, marginal. |
| Growing_Liberty | C7 | 2 | 01 | real | Pale green numerals on white, 1.9:1; faint. |
| Growing_Liberty | C7 | 2 | 02 | real | Pale green numerals on white, 1.9:1; faint. |
| Growing_Liberty | C7 | 2 | 03 | real | Pale green numerals on white, 1.9:1; faint. |
| Growing_Liberty | C7 | 2 | 04 | real | Pale green numerals on white, 1.9:1; faint. |
| Growing_Liberty | C7 | 4 | 1 | real | White number on blue circle, 2.4:1; weak. |
| Growing_Liberty | C7 | 4 | 2 | real | White number on blue circle, 2.4:1; weak. |
| Growing_Liberty | C7 | 4 | 3 | real | White number on blue circle, 2.4:1; weak. |
| Growing_Liberty | C7 | 4 | 4 | real | White number on blue circle, 2.4:1; weak. |
| Yellow_Idea | C1 | 8 | shape | deliberate design | Half-donut chart running off the right edge on purpose. |
| Yellow_Idea | C1 | 8 | shape | deliberate design | Half-donut chart running off the right edge on purpose. |
| Yellow_Idea | C1 | 8 | shape | deliberate design | Half-donut chart running off the right edge on purpose. |
| Yellow_Idea | C1 | 8 | shape | deliberate design | Half-donut chart running off the right edge on purpose. |
| Yellow_Idea | C1 | 8 | shape | deliberate design | Half-donut chart running off the right edge on purpose. |
