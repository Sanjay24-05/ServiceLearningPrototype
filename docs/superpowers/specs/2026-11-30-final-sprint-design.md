# Slide Proof final sprint (M4 + M5, NVDA only): short design

Approved in conversation on 2026-11-30.

**Intent.** Finish every planned Slide Proof feature in one day, built on the version that will be presented on 2026-12-01. After this, the next project is natural regional-language voices for NVDA (Kannada, Malayalam, Tamil).

**Approaches.**
- A: sprint on a branch, with a cut-off time. Rejected.
- **B: build straight onto what is presented. Picked.** Work still goes through a branch and a pull request, as usual.
- C: do only the fixes. Rejected, because M5 would not be done.

**Decided.**
- **JAWS is dropped.** It is paid software, and the community may not afford it. Slide Proof targets NVDA, which is free, and includes a guide to using it.
- **No PowerPoint or Google Slides integration.** Any tool that saves a .pptx already works.
- **Office suite (Word, Excel)** goes in the pitch as "where this could go next", not as current capability.

**Work.**
1. **F5, use the deck's main font.**
2. **F7, fit text by shrinking the font size.** Drop the spec's "turn on shrink-to-fit" step, because LibreOffice does not apply it and the check would stop looking.
3. **F6, resolve an overlap**, as in main spec §9.1.
4. **"Mark as intentional"** for this run.
5. **Change-log wording** for the new fixes.
6. **Threshold check** on 9 Microsoft PowerPoint templates and 23 LibreOffice templates. These are professional templates, not user decks, and the write-up says so. Nothing is downloaded.
7. **Documents:** an NVDA quick-start guide, study materials, and spec updates that drop JAWS.
8. **Wrap-up:** an NVDA pass, one fresh review, an updated demo script and talk deck, and a re-recorded backup video.

**Safety.** F5, F6 and F7 are "confirm" fixes, so they start unticked. Every fix is re-checked after it is applied, and rolled back if its problem remains or it causes a new visible problem for that object.

**Non-goals.** JAWS, Office add-ins, Google account access, and new checks.
