"""English interface text. Other languages must define exactly the same keys and placeholders."""
from __future__ import annotations


def _plural(n: int, singular: str, plural_form: str | None = None) -> str:
    return f"{n} {singular if n == 1 else (plural_form or singular + 's')}"


def _join(items, comma: bool = False, word: str = "and") -> str:
    items = list(items)
    if len(items) == 1:
        return items[0]
    return ", ".join(items[:-1]) + (f", {word} " if comma else f" {word} ") + items[-1]


CHECKS_RUN = ("objects that stick out past the slide edge", "stretched pictures",
              "overlapping objects", "low-resolution pictures", "titles out of line with the rest",
              "stray fonts", "empty or stray objects", "text that overflows its box", "small text",
              "low-contrast text", "content hidden behind other objects")
NOT_CHECKED_YET = ("text inside charts and diagrams",)
_NUMBER_WORDS = {1: "one", 2: "two", 3: "three", 4: "four", 5: "five", 6: "six",
                 7: "seven", 8: "eight", 9: "nine", 10: "ten", 11: "eleven", 12: "twelve",
                 13: "thirteen", 14: "fourteen", 15: "fifteen"}


def _checked_sentence() -> str:
    """Short, because it is read before the first finding; the full list is on the About page."""
    n = len(CHECKS_RUN)
    return (f"This version checks {_NUMBER_WORDS.get(n, str(n))} kinds of problem; "
            f"How Slide Proof works lists them. "
            f"{_join(x.capitalize() if i == 0 else x for i, x in enumerate(NOT_CHECKED_YET))} "
            f"{'is' if len(NOT_CHECKED_YET) == 1 else 'are'} not checked yet.")


def _unchecked(count: int, slides: list[int]) -> str:
    word = "slide" if len(slides) == 1 else "slides"
    return (f"Some objects could not be checked: {_plural(count, 'object')} "
            f"on {word} {_join(str(i) for i in slides)}.")


def _report_title(name: str, v: int) -> str:
    return f"{name} – {_plural(v, 'visible problem')} – Slide Proof"


def _summary(slides: int, v: int, m: int, k: int, sv: int, coverage: str) -> str:
    tail = f", {k} probably intentional" if k else ""
    if v == 0 and m == 0 and k == 0:
        return f"{_plural(slides, 'slide')} checked. No problems found. {coverage}"
    if v == 0:
        return f"{_plural(slides, 'slide')} checked. No visible problems. {m} minor{tail}. {coverage}"
    return (f"{_plural(slides, 'slide')} checked. {_plural(v, 'visible problem')} on "
            f"{_plural(sv, 'slide')}, {m} minor{tail}. {coverage}")


def _result_counts(applied: int, resolved: int, new: int) -> str:
    found = ("No new problems found in the corrected copy." if new == 0
             else f"{_plural(new, 'new problem')} found in the corrected copy.")
    return f"{_plural(applied, 'fix', 'fixes')} applied. {_plural(resolved, 'problem')} resolved. {found}"


UI: dict = {
    # shared
    "brand": "Slide Proof",
    "footer_about": "How Slide Proof works",
    "check_another": "Check another file",
    "draft_notice": "",
    "language_label": "Language",
    "language_button": "Change language",
    # start page
    "index_title": "Check slide layout – Slide Proof",
    "index_h1": "Check slide layout",
    "privacy_line": "Your file stays on this computer. Nothing is uploaded to the internet.",
    "before_start": "Before you start",
    "file_label": "PowerPoint file (.pptx)",
    "check_button": "Check slides",
    "no_file": "No file to hand?",
    "demo_button": "Try the demo presentation",
    "lo_missing": ("LibreOffice was not found. Text overflow, contrast and text size checks "
                   "will be skipped. Install LibreOffice 7.6 or later, or set SOFFICE_PATH."),
    "font_missing": "The {label} font is not installed; text measurements may be less accurate.",
    # progress page
    "checking_title": "Checking {name} – Slide Proof",
    "checking_h1": "Checking {name}",
    "show_when_ready": "Show the report when ready",
    # report page
    "report_title": _report_title,
    "report_h1": "Report for {name}",
    "summary": _summary,
    "finding_title": "Slide {n}: {headline}",
    "finding_title_named": 'Slide {n}, "{title}": {headline}',
    "download_text_report": "Download this report as text",
    "fix_legend": "Fix for this problem",
    "no_fix": "No automatic fix for this one.",
    "mark_button": "Mark as intentional",
    "unmark_button": "Move back to the main list",
    "layout_of": "Layout of slide {n}",
    "visible_h": "Visible problems ({n})",
    "minor_h": "Minor polish ({n})",
    "intentional_h": "Probably intentional ({n})",
    "intentional_intro": ("These were marked as intentional, by you or by Slide Proof's model. "
                          "Check them if you are unsure."),
    "apply_h": "Apply fixes",
    "apply_p": "Selected fixes are applied to a copy. Your original file is not changed.",
    "create_copy": "Create corrected copy",
    # result page
    "no_copy_title": "No copy made",
    "copy_title": "Corrected copy created",
    "no_corrected_title": "No corrected copy created",
    "none_selected": "No fixes were selected, so no copy was made.",
    "back_report": "Back to the report",
    "result_counts": _result_counts,
    "none_applied": "No corrected copy was made because no fix could be applied.",
    "rolled_h": "Fixes that could not be applied safely",
    "rolled_item": "Couldn't safely fix: {headline}. Reason: {reason}.",
    "changes_h": "Changes made",
    "show_changed": "Show the changed slides",
    "compare_intro": "Each picture shows the original slide on the left and the corrected slide on the right.",
    "download_copy": "Download {stem} (checked).pptx",
    # about page
    "about_title": "How Slide Proof works – Slide Proof",
    "about_h1": "How Slide Proof works",
    "about_intro": ("Slide Proof checks how your slides will look to a sighted audience and tells you, "
                    "in words, what a sighted person would notice. It can also fix some problems for "
                    "you, on a copy."),
    "about_checks_h": "What it checks",
    "about_intent_h": 'What "Probably intentional" means',
    "about_intent_p": ("Some things that look like mistakes are deliberate design: a logo that bleeds "
                       "off a corner, a band that runs along an edge, a background shape behind "
                       "everything. Slide Proof has a small model that runs on this computer and "
                       "learned from example decks which patterns usually look deliberate. When it is "
                       'fairly sure, the finding goes under "Probably intentional" with the reasons. '
                       "Nothing is hidden: it is still listed and counted, and its fix is available "
                       "but not ticked for you. The model learned from synthetic example decks, so it "
                       "is a guess; check those findings if you are unsure."),
    "about_accuracy_h": "How accurate the model is",
    "about_accuracy_p": ("On synthetic test decks it never saw, it kept {mistake}% of planted mistakes "
                         "in the main lists and recognised {deliberate}% of deliberate designs. All "
                         "training data is synthetic; see the model card."),
    "about_fixes_h": "How fixes work",
    "about_fixes_p": ("Fixes are only applied to a copy of your file, never the original. After fixing, "
                      "Slide Proof checks the copy again and undoes any fix that did not work or that "
                      "caused a new visible problem for that object."),
    "about_voice_h": 'Hearing Slide Proof in your language',
    "about_voice_p": "Slide Proof marks each page with its language, and NVDA switches voice automatically. The voice must know the language: NVDA's built-in eSpeak NG voice speaks Kannada, Tamil and Malayalam. To choose it, press NVDA+Ctrl+S and pick eSpeak NG. Automatic language switching is in NVDA's speech settings and is on by default.",
    "about_privacy_h": "Your privacy",
    "about_privacy_p": ("Your file stays on this computer. Nothing is uploaded to the internet, and files "
                        "from earlier sessions are deleted each time Slide Proof starts."),
    "about_cannot_h": "What it cannot do yet",
    "about_check_link": "Check a presentation",
    # progress messages
    "progress_starting": "Starting…",
    "progress_reading": "Reading slides…",
    "progress_rendering": "Rendering slides…",
    "progress_checking_slide": "Checking slide {i} of {n}…",
    "progress_applying": "Applying fixes…",
    "progress_copy": "Checking the corrected copy: {inner}",
    "progress_images": "Preparing the before and after images…",
    # errors
    "err_expired": "This check has expired. Check the file again.",
    "err_choose_file": "Choose a PowerPoint file (.pptx) first.",
    "err_save_pptx": "Save as .pptx and try again.",
    "err_too_large": "This file is larger than 50 MB.",
    "err_bad_name": "This file name can't be used. Rename the file and try again.",
    "err_demo": "The demo presentation could not be created.",
    "err_not_in_report": "This problem is not in the report.",
    "err_not_finished": "This check is not finished yet.",
    "err_no_image": "This image is not available.",
    "err_no_copy": "There is no corrected copy to download.",
    "err_generic": ("Something went wrong while checking this file. Try saving it "
                    "again in PowerPoint and checking it again."),
    "err_not_pptx": "This file could not be opened as a PowerPoint presentation.",
    "err_too_many_slides": "This presentation has more than {limit} slides; the limit is {limit}.",
    # notes on the report
    "skipped_note": "Note: text overflow, contrast and text size checks were skipped because {reason}.",
    "reason_no_lo": "LibreOffice is not installed",
    "reason_timeout": "LibreOffice took too long",
    "reason_cannot_render": "LibreOffice could not render this file",
    "reason_page_count": "page count did not match slide count",
    "intent_unavailable": 'The "probably intentional" judgement is unavailable in this setup.',
    # error page
    "error_h1": 'Something went wrong',
    "moved_intentional": 'Moved to Probably intentional.',
    "moved_main": 'Moved back to the main list.',
    "problem_title": "Problem – Slide Proof",
    # coverage
    "checks_run": lambda: [x[0].upper() + x[1:] for x in CHECKS_RUN],
    "checked_sentence": _checked_sentence,
    "not_checked_sentence": lambda: f"Not checked yet: {_join(NOT_CHECKED_YET)}.",
    "cannot_check_sentence": lambda: f"It does not check {_join(NOT_CHECKED_YET, word='or')} yet.",
    "unchecked_sentence": _unchecked,
    "intent_coverage": ('A small on-device model sorts findings that look like deliberate design '
                        'into "Probably intentional".'),
}
