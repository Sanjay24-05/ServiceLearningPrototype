"""The report as plain text, for saving, sharing or reading in Notepad, in any language."""
from __future__ import annotations

from slideproof import intent
from slideproof.describe import describe
from slideproof.i18n import t
from slideproof.prioritise import prioritise


def text_report(analysis, lang: str, marked: frozenset = frozenset(), coverage: str = "",
                changes: list[str] | None = None, notes: list[str] | None = None,
                rolled: list[str] | None = None) -> str:
    """Title, summary, coverage, then each tier's findings (short line, full text, fix), then the
    change log when a corrected copy exists. Lines are joined with "\\n"; the caller picks line
    endings and encoding."""
    deck = analysis.deck
    rep = prioritise(analysis.findings, len(deck.slides), intent.threshold(), marked)
    v, m, k = len(rep.visible), len(rep.minor), len(rep.intentional)
    lines = [t(lang, "report_h1", name=deck.path.name), "",
             t(lang, "summary", slides=rep.slides_checked, v=v, m=m, k=k,
               sv=rep.slides_with_visible, coverage=coverage).rstrip()]
    lines += [n for n in (notes or []) if n]
    tiers = ((t(lang, "visible_h", n=v), rep.visible, False),
             (t(lang, "minor_h", n=m), rep.minor, False),
             (t(lang, "intentional_h", n=k), rep.intentional, True))
    for heading, findings, intentional in tiers:
        if not findings:
            continue
        lines += ["", heading, "=" * len(heading)]
        for f in findings:
            d = describe(f, deck, intentional, f.id in marked, lang)
            lines += ["", d.short, d.full]
            if d.fix_label:
                lines.append(f"{t(lang, 'fix_legend')}: {d.fix_label}")
    for key, items in (("changes_h", changes), ("rolled_h", rolled)):
        if items:
            heading = t(lang, key)
            lines += ["", heading, "=" * len(heading)] + [f"- {c}" for c in items]
    return "\n".join(lines) + "\n"
