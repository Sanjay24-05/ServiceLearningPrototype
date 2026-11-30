"""C6: rendered text that is too small to read when projected (spec §7.1)."""
from __future__ import annotations

from math import floor

from slideproof.checks.content import FURNITURE_PLACEHOLDERS as _EXEMPT  # small on purpose
from slideproof.checks.overlap import hidden_ids
from slideproof.findings import Finding

_BODY_KINDS = ("body", "textbox")
_VISIBLE_PT = 10   # template check 2026-11-30: 10-11 pt is dense, not unreadable
_SMALL_PT = 12     # below this any text is at least a minor note
_MINOR_PT = 18
_MIN_SHARE = 0.1    # a size must carry this share of the characters to count


def _text_size(spans) -> float | None:
    """The smallest size carried by at least a tenth of the element's text. Blank spacer lines
    show nothing, and a superscript ordinal ("1st") must not make a whole heading look tiny."""
    counted = sorted((x.size_pt, len(x.text.strip())) for x in spans if x.text.strip())
    total = sum(n for _, n in counted)
    seen = 0
    for size, n in counted:
        seen += n
        if seen >= _MIN_SHARE * total:
            return size
    return None


def check_textsize(deck, render=None) -> list[Finding]:
    if render is None or render.status != "ok":
        return []
    hidden = hidden_ids(deck, render)  # reported once, by C11
    out: list[Finding] = []
    for s in deck.slides:
        for e in s.elements:
            spans = render.linked.get(e.id)
            if not spans or e.placeholder_type in _EXEMPT or e.id in hidden:
                continue
            size = _text_size(spans)
            if size is None:
                continue
            if size < _VISIBLE_PT:
                severity = "visible"
            elif size < _SMALL_PT or (size < _MINOR_PT and e.kind in _BODY_KINDS):
                severity = "minor"
            else:
                continue
            out.append(Finding("C6", s.index, s.slide_id, (e.id,), severity, "definite",
                               (_MINOR_PT - size) / _MINOR_PT, {"size": floor(size)}))
    return out
