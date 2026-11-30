# Threshold check on installed presentation templates (2026-11-30)

**Who judged this.** Claude judged every finding below (with the corrected C6/C7 rule stated in the ruling section) by looking at its contact sheet (the rendered slide with the finding's box outlined in red). No person did. The judgements are an informed opinion, not ground truth, and the same reviewer that tuned the thresholds also judged the results.

**What was checked.** These are professional templates (Microsoft Office and LibreOffice), not decks made by students. Their sample slides keep placeholders empty and carry decorative artwork, so they are a hard test for false alarms and a weak test for missed errors. The aim: the "visible" tier should hold only problems a sighted audience would notice, with a precision of at least 80%.

Tool: `tools/check_installed_decks.py` converts each template to .pptx with LibreOffice, runs `analyse()` with rendering, writes one contact sheet per visible finding and a CSV. Sheets and temporary decks are not committed.

## Decks and conversion

29 templates: 6 Microsoft `.potx` found in `C:\Program Files\Microsoft Office\root\Templates\1033` (ClassicPhotoAlbum, ContemporaryPhotoAlbum, Pitchbook, QuizShow, Training, WidescreenPresentation; the brief expected 9, only 6 are installed) and 23 LibreOffice `.otp`.

**Conversion failures:** none. All 29 converted and were analysed.

Two things are conversion artefacts, not Slide Proof findings: LibreOffice renders Pitchbook's SmartArt (slide 6) with broken text wrapping, and QuizShow's empty-placeholder prompt text ("Click to add match") shows through the labels. Both were ignored when judging.

## First run (before the C1, C2 and C6-noise changes)

417 findings: 70 visible, 347 minor.

**Visible-tier precision: 58 / 70 = 83%** (real 58, deliberate design 6, false alarm 6). Target 80%: **met**.

| Check | Visible | Real | Deliberate design | False alarm | Precision |
|---|---|---|---|---|---|
| C1 off the slide | 6 | 0 | 6 | 0 | 0% |
| C2 covered content | 5 | 0 | 0 | 5 | 0% |
| C4 distorted picture | 2 | 2 | 0 | 0 | 100% |
| C5 low resolution | 3 | 3 | 0 | 0 | 100% |
| C6 small text | 21 | 20 | 0 | 1 | 95% |
| C7 low contrast | 33 | 33 | 0 | 0 | 100% |

Pitchbook supplies 35 of the 70 visible findings.

### Per-deck counts, first run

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

### Judgement table (every first-run visible finding)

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

## Ruling: what changed, why, and what it costs if wrong

**The rule (controller ruling).** C6 (small text) and C7 (contrast) measure whether the audience can read the text. That is true or false whatever the designer intended, so text that is deliberately small or low-contrast still counts as a real finding, unless it is not meant to be read at all (a placeholder prompt, a decorative watermark). "Deliberate design" stays not-real only for C1 and C2, where the position is the design. An earlier version of this document counted Pitchbook print-style text and some template colour schemes as deliberate design and loosened the C6 and C7 thresholds to match. That was wrong and is reverted: C7 stays visible below the WCAG need (4.5:1, or 3:1 for large text) and C6 stays visible below 12 pt.

What was changed (each test-first): C6 ignores blank spacer lines and superscript ordinals, so a 6 pt "st" no longer sets the size of a heading; C2 is visible only from 15% coverage; C1 treats a textless autoshape cut by the slide edge as a minor design bleed. The first corrects measurement noise; the C1 and C2 changes are judgement calls tuned on this same sample. Caveat: the same reviewer (Claude) tuned the changes and judged the results, and the sample is professional templates, so the figures are not independent validation.

| Check | Change | Why | Cost if wrong |
|---|---|---|---|
| C7 contrast (`contrast.py`) | none (thresholds kept) | Low contrast is unreadable whoever chose it. | Template decks with house-style colours (Pitchbook, Widescreen, Candy, Growing Liberty) keep many visible findings that their designers intended. |
| C6 small text (`textsize.py`) | Blank spacer spans ignored; element size = smallest size carried by at least 10% of its characters (superscript ordinals). Threshold stays 12 pt. | Measurement noise, not a threshold change. | A real tiny run shorter than 10% of an element (a 6 pt footnote mark) is missed. Print-style decks keep many visible findings. |
| C2 covered content (`overlap.py`) | Visible only at 15% coverage or more. 5-15% is minor. | 5-6% overlaps of the Pitchbook logo area and an 11% swirl were not real. The seeded demo error is 19%, so it stays visible. | A picture covering up to 15% of a paragraph is a minor note, so a small overlap can be overlooked. |
| C1 off the slide (`offslide.py`) | A textless autoshape cut by the slide edge is minor. Pictures and any shape with text keep their severity. | Yellow Idea's half-donut (5 findings) is a deliberate bleed. | A decorative-looking shape dragged half off the slide is only a minor note. |

Not changed: the Training swirl (C1) is a picture, and a picture 37% off a corner is a real error in the existing tests, so geometry cannot tell them apart. Two Training C2 findings (a transparent picture, a freeform's bounding box) remain as known false alarms. Contemporary Photo Album's caption is 12 pt rendered as 11.99, a false alarm at the 12 pt line; not tuned further.

## After the changes

Every visible finding after the changes was one of the 70 judged above, so no new judging was needed.

**Visible-tier precision: 58 / 62 = 94%** (real 58, deliberate design 1, false alarm 3). Target 80%: **met**.

| Check | Visible | Real | Not real | Precision |
|---|---|---|---|---|
| C1 off the slide | 1 | 0 | 1 | 0% |
| C2 covered content | 2 | 0 | 2 | 0% |
| C4 distorted picture | 2 | 2 | 0 | 100% |
| C5 low resolution | 3 | 3 | 0 | 100% |
| C6 small text | 21 | 20 | 1 | 95% |
| C7 low contrast | 33 | 33 | 0 | 100% |

The 80% target is met.

### Per-deck counts, after the changes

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
| Pitchbook | 31 | 5 |
| Portfolio | 0 | 6 |
| Progress | 0 | 8 |
| QuizShow | 5 | 1 |
| Sunset | 0 | 3 |
| Training | 3 | 13 |
| Vintage | 0 | 9 |
| Vivid | 0 | 5 |
| WidescreenPresentation | 4 | 5 |
| Yellow_Idea | 0 | 37 |

### Minor tier counts

| Check | Before | After |
|---|---|---|
| C1 | 0 | 5 |
| C10 | 315 | 315 |
| C2 | 0 | 3 |
| C4 | 2 | 2 |
| C5 | 15 | 15 |
| C6 | 2 | 2 |
| C7 | 7 | 7 |
| C9 | 6 | 6 |
| Total | 347 | 355 |

The minor tier is not judged here. C10 (empty placeholders, no title) is 315 of the minor findings, as expected for templates whose sample slides are empty. The rise in minor C1, C2, C6 and C7 is findings moved down from visible by the changes above.
