# Threshold check on installed presentation templates (2026-11-30)

**Who judged this.** Claude judged every finding below by looking at its contact sheet (the rendered slide with the finding's box outlined in red). No person did. The judgements are an informed opinion, not ground truth, and the same reviewer that tuned the thresholds also judged the results.

**What was checked.** These are professional templates (Microsoft Office and LibreOffice), not decks made by students. Their sample slides keep placeholders empty and carry decorative artwork, so they are a hard test for false alarms and a weak test for missed errors. The aim: the "visible" tier should hold only problems a sighted audience would notice, with a precision of at least 80%.

Tool: `tools/check_installed_decks.py` converts each template to .pptx with LibreOffice, runs `analyse()` with rendering, writes one contact sheet per visible finding and a CSV. Sheets and temporary decks are not committed.

## Decks and conversion

29 templates: 6 Microsoft `.potx` found in `C:\Program Files\Microsoft Office\root\Templates\1033` (ClassicPhotoAlbum, ContemporaryPhotoAlbum, Pitchbook, QuizShow, Training, WidescreenPresentation; the brief expected 9, only 6 are installed) and 23 LibreOffice `.otp`.

**Conversion failures:** none. All 29 converted and were analysed.

Two things are conversion artefacts, not Slide Proof findings: LibreOffice renders Pitchbook's SmartArt (slide 6) with broken text wrapping, and QuizShow's empty-placeholder prompt text ("Click to add match") shows through the labels. Both were ignored when judging.

## First run (before any change)

417 findings: 70 visible, 347 minor.

**Visible-tier precision: 21 / 70 = 30%** (real 21, deliberate design 41, false alarm 8). Target 80%: **not met**.

| Check | Visible | Real | Deliberate design | False alarm | Precision |
|---|---|---|---|---|---|
| C1 off the slide | 6 | 0 | 6 | 0 | 0% |
| C2 covered content | 5 | 0 | 0 | 5 | 0% |
| C4 distorted picture | 2 | 2 | 0 | 0 | 100% |
| C5 low resolution | 3 | 3 | 0 | 0 | 100% |
| C6 small text | 21 | 0 | 18 | 3 | 0% |
| C7 low contrast | 33 | 16 | 17 | 0 | 48% |

Pitchbook alone supplies 35 of the 70 visible findings (21 small-text, 12 contrast, 2 overlap; none real). Without Pitchbook the first-run precision would be 21/35 = 60%, still under target.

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
| Pitchbook | C6 | 2 | About the Template | deliberate design | 10-11 pt header/body text; the template says it is print-oriented, dense by design. |
| Pitchbook | C6 | 2 | Pitchbooks are structure | deliberate design | 10-11 pt header/body text; the template says it is print-oriented, dense by design. |
| Pitchbook | C6 | 2 | Customizing the Logo | deliberate design | 10-11 pt header/body text; the template says it is print-oriented, dense by design. |
| Pitchbook | C6 | 2 | To customize this templa | deliberate design | 10-11 pt header/body text; the template says it is print-oriented, dense by design. |
| Pitchbook | C6 | 2 | Sections of Slides | deliberate design | 10-11 pt header/body text; the template says it is print-oriented, dense by design. |
| Pitchbook | C6 | 2 | To distinguish between s | deliberate design | 10-11 pt header/body text; the template says it is print-oriented, dense by design. |
| Pitchbook | C6 | 4 | Fiscal Year 2005 Annual | deliberate design | 10-11 pt header/body text; the template says it is print-oriented, dense by design. |
| Pitchbook | C6 | 4 | Market Risk | deliberate design | 10-11 pt header/body text; the template says it is print-oriented, dense by design. |
| Pitchbook | C6 | 4 | Fiscal Year 2004 | deliberate design | 10-11 pt header/body text; the template says it is print-oriented, dense by design. |
| Pitchbook | C6 | 5 | Market Distribution | deliberate design | 10-11 pt header/body text; the template says it is print-oriented, dense by design. |
| Pitchbook | C6 | 5 | 1st Year Sales Figures | false alarm | The 6 pt run is a superscript ordinal ("st", "rd"); the text is 10-11 pt. |
| Pitchbook | C6 | 5 | Our perennial 3rd Quarte | false alarm | The 6 pt run is a superscript ordinal ("st", "rd"); the text is 10-11 pt. |
| Pitchbook | C6 | 5 | Financial Summary | deliberate design | 10-11 pt header/body text; the template says it is print-oriented, dense by design. |
| Pitchbook | C6 | 6 | Market Share by Division | deliberate design | 10-11 pt header/body text; the template says it is print-oriented, dense by design. |
| Pitchbook | C6 | 6 | Organizational Structure | deliberate design | 10-11 pt header/body text; the template says it is print-oriented, dense by design. |
| Pitchbook | C6 | 6 | Business Process Model | deliberate design | 10-11 pt header/body text; the template says it is print-oriented, dense by design. |
| Pitchbook | C6 | 6 | Summary | deliberate design | 10-11 pt header/body text; the template says it is print-oriented, dense by design. |
| Pitchbook | C6 | 6 | This has been a pivotal | deliberate design | 10-11 pt header/body text; the template says it is print-oriented, dense by design. |
| Pitchbook | C7 | 2 | About the Template | deliberate design | Bold white on tan header bar, 3.4:1; legible, consistent house style. |
| Pitchbook | C7 | 2 | Customizing the Logo | deliberate design | Bold white on tan header bar, 3.4:1; legible, consistent house style. |
| Pitchbook | C7 | 2 | Sections of Slides | deliberate design | Bold white on tan header bar, 3.4:1; legible, consistent house style. |
| Pitchbook | C7 | 4 | Fiscal Year 2005 Annual | deliberate design | Bold white on tan header bar, 3.4:1; legible, consistent house style. |
| Pitchbook | C7 | 4 | Market Risk | deliberate design | Bold white on tan header bar, 3.4:1; legible, consistent house style. |
| Pitchbook | C7 | 4 | Fiscal Year 2004 | deliberate design | Bold white on tan header bar, 3.4:1; legible, consistent house style. |
| Pitchbook | C7 | 5 | Market Distribution | deliberate design | Bold white on tan header bar, 3.4:1; legible, consistent house style. |
| Pitchbook | C7 | 5 | 1st Year Sales Figures | deliberate design | Bold white on tan header bar, 3.4:1; legible, consistent house style. |
| Pitchbook | C7 | 5 | Financial Summary | deliberate design | Bold white on tan header bar, 3.4:1; legible, consistent house style. |
| Pitchbook | C7 | 6 | Market Share by Division | deliberate design | Bold white on tan header bar, 3.4:1; legible, consistent house style. |
| Pitchbook | C7 | 6 | Organizational Structure | deliberate design | Bold white on tan header bar, 3.4:1; legible, consistent house style. |
| Pitchbook | C7 | 6 | Business Process Model | deliberate design | Bold white on tan header bar, 3.4:1; legible, consistent house style. |
| Pitchbook | C7 | 6 | Summary | deliberate design | Bold white on tan header bar, 3.4:1; legible, consistent house style. |
| QuizShow | C7 | 8 | Distance | real | White label on amber button, 1.8:1; hard to read. |
| QuizShow | C7 | 8 | Temperature | real | White label on amber button, 1.8:1; hard to read. |
| QuizShow | C7 | 8 | Elapsed Time | real | White label on amber button, 1.8:1; hard to read. |
| QuizShow | C7 | 8 | Weight | real | White label on amber button, 1.8:1; hard to read. |
| QuizShow | C7 | 8 | Rate of Travel | real | White label on amber button, 1.8:1; hard to read. |
| Training | C1 | 5 | Picture 12 | deliberate design | Decorative swirl bleeding off the corner. |
| Training | C2 | 3 | Picture 11 | false alarm | Transparent swirl picture over the title; the text stays fully legible. |
| Training | C2 | 5 | Picture 12 | false alarm | Transparent swirl picture over the title; the text stays fully legible. |
| Training | C2 | 12 | Freeform 15 | false alarm | Arrow bounding box overlaps the "Get Experienced" box; the arrow curve itself does not touch the text. |
| WidescreenPresentation | C6 | 8 | 16x9 | deliberate design | 10 pt "16x9"/"4x3" labels of an aspect-ratio test pattern. |
| WidescreenPresentation | C6 | 8 | 4x3 | deliberate design | 10 pt "16x9"/"4x3" labels of an aspect-ratio test pattern. |
| WidescreenPresentation | C7 | 1 | Tips and tools for creat | deliberate design | Large white title on teal, 2.9:1; legible, house style. |
| WidescreenPresentation | C7 | 5 | Widescreen Pictures | deliberate design | Large white title on teal, 2.9:1; legible, house style. |
| Candy | C7 | 2 | 2 | real | White "2" on light blue, 1.9:1; barely visible. |
| Candy | C7 | 6 | 2 | deliberate design | Large bold purple number on amber, 2.9:1; legible step marker. |
| Candy | C7 | 10 | 3 | deliberate design | Large bold purple number on amber, 2.9:1; legible step marker. |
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

Precision was far below 80%, so thresholds were changed, each test-first (the new test failed, then the change made it pass). Caveat: the changes were tuned on these same 29 templates, so the new figure is a fit to this sample, not an independent measurement. Re-check on real student decks before trusting it.

| Check | Change | Why | Cost if wrong |
|---|---|---|---|
| C7 contrast (`contrast.py`) | Visible only when the ratio is below 2.5:1. From 2.5:1 up to the WCAG need (3 or 4.5) is now minor. | Every real contrast problem here was at or under 2.4:1. Bold white on tan (3.4:1) and large white on teal (2.9:1) read fine on screen. | Text at 2.5-4.4:1 (for example mid-grey on white) is no longer in the visible list; a sighted viewer might find it hard to read and the author would only see a minor note. |
| C6 small text (`textsize.py`) | Visible below 10 pt (was 12). 10-12 pt is minor for any kind of text. Blank spacer spans are ignored. The size of an element is the smallest size carried by at least 10% of its characters, so a superscript "st" no longer makes a heading look 6 pt. | 10-11 pt is dense, not unreadable; the template itself says it is for print. 12 pt text rendered as 11.99. | 10-11.9 pt text on a projector may be too small and is now a minor note. A real tiny run shorter than 10% of an element (a 6 pt footnote mark) is missed. |
| C2 covered content (`overlap.py`) | Visible only at 15% coverage or more. 5-15% is minor. | 5-6% overlaps of the Pitchbook logo area and an 11% swirl were not real. The seeded demo error is 19%, so it stays visible. | A picture covering up to 15% of a paragraph is a minor note, so a small overlap can be overlooked. |
| C1 off the slide (`offslide.py`) | A textless autoshape cut by the slide edge is minor. Pictures and any shape with text keep their severity. | Yellow Idea's half-donut (5 findings) is a deliberate bleed. | A decorative-looking shape dragged half off the slide is only a minor note. |

Not changed: the Training swirl (C1) is a picture, and a picture 37% off a corner is a real error in the existing tests, so geometry cannot tell them apart. Two Training C2 findings (a transparent picture, a freeform's bounding box) remain as known false alarms.

## After the changes

Every visible finding after the changes was one of the 70 judged above, so no new judging was needed.

**Visible-tier precision: 21 / 24 = 88%** (real 21, deliberate design 1, false alarm 2). Target met.

| Check | Visible | Real | Not real | Precision |
|---|---|---|---|---|
| C1 off the slide | 1 | 0 | 1 | 0% |
| C2 covered content | 2 | 0 | 2 | 0% |
| C4 distorted picture | 2 | 2 | 0 | 100% |
| C5 low resolution | 3 | 3 | 0 | 100% |
| C7 low contrast | 16 | 16 | 0 | 100% |

C1 and C2 have no real finding in this sample, so their per-check precision is 0%; their 3 remaining findings are the known false alarms (Training swirl, transparent picture, arrow bounding box).

### Per-deck counts, after the changes

| Deck | Visible | Minor |
|---|---|---|
| Beehive | 0 | 4 |
| Blue_Curve | 0 | 4 |
| Blueprint_Plans | 0 | 4 |
| Candy | 1 | 66 |
| ClassicPhotoAlbum | 4 | 3 |
| ContemporaryPhotoAlbum | 3 | 5 |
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
| Pitchbook | 0 | 36 |
| Portfolio | 0 | 6 |
| Progress | 0 | 8 |
| QuizShow | 5 | 1 |
| Sunset | 0 | 3 |
| Training | 3 | 13 |
| Vintage | 0 | 9 |
| Vivid | 0 | 5 |
| WidescreenPresentation | 0 | 9 |
| Yellow_Idea | 0 | 37 |

### Minor tier counts

| Check | Before | After |
|---|---|---|
| C1 | 0 | 5 |
| C10 | 315 | 315 |
| C2 | 0 | 3 |
| C4 | 2 | 2 |
| C5 | 15 | 15 |
| C6 | 2 | 23 |
| C7 | 7 | 24 |
| C9 | 6 | 6 |
| Total | 347 | 393 |

The minor tier is not judged here. C10 (empty placeholders, no title) is 315 of the minor findings, as expected for templates whose sample slides are empty. The rise in minor C1, C2, C6 and C7 is findings moved down from visible by the changes above.
