"""Turn findings into spoken-friendly descriptions."""
from __future__ import annotations

from dataclasses import dataclass

from slideproof.describe.copy import (COPY, FALLBACK, GROUPED, INTENT_GROUPED, Ctx, and_list,
                                    intent_sentence)
from slideproof.describe.names import element_label
from slideproof.describe.spatial import grid_location
from slideproof.findings import Finding
from slideproof.units import Rect


@dataclass
class Description:
    headline: str
    short: str
    full: str
    fix_label: str | None
    change_log: str | None


def _slide_of(deck, n: int):
    return next(s for s in deck.slides if s.index == n)


def _min_size(f: Finding, el) -> str:
    """Smallest new size among paragraphs that have text (sizes are whole points)."""
    sizes = f.fix.params["sizes"]
    shown = [z for (chars, _), z in zip(el.paragraphs, sizes) if chars > 0] or sizes
    return str(int(min(shown)))


def _pct(f: Finding) -> int:
    return round(f.fix.params["scale"] * 100)


def _fix_label(f: Finding, label: str | None, el=None) -> str | None:
    if f.fix is None:
        return None
    if f.fix.kind == "F1":
        if f.fix.params.get("scaled"):
            return "Move it back onto the slide and shrink it to fit. Safe fix."
        return "Move it back onto the slide. Safe fix."
    if f.fix.kind == "F2":
        return "Restore its natural shape, keeping it centred. Safe fix."
    if f.fix.kind == "F3":
        return "Move the title to the same position as on the other slides. Safe fix."
    if f.fix.kind == "F4":
        return f"Remove the {label}. Safe fix."
    if f.fix.kind == "F5":
        font = f.fix.params.get("font")
        return f"Change it to {font or 'the theme font'}. Check the result."
    if f.fix.kind == "F6":
        steps = [f"Move the {label} so it no longer covers anything"]
        if f.fix.params["scale"] < 1.0:
            steps.append(f"shrink it to {_pct(f)}%")
        if f.fix.params.get("reshaped"):
            steps.append("restore its natural shape")
        return f"{and_list(steps)}. Check the result."
    if f.fix.kind == "F7":
        return f"Make the text smaller to fit (down to {_min_size(f, el)} point). Check the result."
    return None


def _change_log(f: Finding, label: str, el) -> str | None:
    if f.fix is None:
        return None
    n = f.slide_index
    if f.fix.kind == "F1":
        extra = " and shrunk to fit" if f.fix.params.get("scaled") else ""
        return f"Slide {n}: {label} moved back onto the slide{extra}."
    if f.fix.kind == "F2":
        new = Rect.from_list(f.fix.params["frame"])
        if new.w != el.frame.w:
            change = "narrower" if new.w < el.frame.w else "wider"
        else:
            change = "taller" if new.h > el.frame.h else "shorter"
        return (f"Slide {n}: {label} restored to its natural shape; "
                f"it is now {change} and still centred.")
    if f.fix.kind == "F3":
        return f"Slide {n}: the title moved to the same position as on the other slides."
    if f.fix.kind == "F4":
        return f"Slide {n}: an {label} was removed."
    if f.fix.kind == "F5":
        return f"Slide {n}: {label} now uses {f.fix.params.get('font') or 'the theme font'}."
    if f.fix.kind == "F6":
        steps = [f"{label} moved so it no longer covers other content"]
        if f.fix.params["scale"] < 1.0:
            steps.append(f"shrunk to {_pct(f)}%")
        if f.fix.params.get("reshaped"):
            steps.append("restored to its natural shape")
        return f"Slide {n}: {and_list(steps)}."
    if f.fix.kind == "F7":
        return (f"Slide {n}: text in {label} made smaller to fit its box "
                f"(now {_min_size(f, el)} point).")
    return None


def describe(finding: Finding, deck, intentional: bool = False,
             marked: bool = False, lang: str = "en") -> Description:
    from slideproof.describe.lang import module
    L = module(lang)
    f = finding
    n = f.slide_index
    grouped = "grouped" in f.measurements
    label = loc = None
    el = None
    if not grouped:
        el = deck.element(f.element_ids[0])
        label = L.element_label(el, _slide_of(deck, f.slide_index))
        loc = L.grid_location(el.bbox, deck.slide_rect)

    if grouped:
        c = f.measurements["grouped"]
        h, fl = L.GROUPED.get(f.check_id, L.FALLBACK)
        conf = L.conf_word(f.confidence)
        headline, full = h.format(c=c, conf=conf), fl.format(c=c, conf=conf)
    elif f.check_id in L.COPY:
        headline, full = L.COPY[f.check_id](f, Ctx(deck, _slide_of(deck, n), el, label, loc, L))
    else:
        headline, full = L.FALLBACK[0], L.FALLBACK[1].format(conf=L.conf_word(f.confidence))

    if marked:
        full = f"{full} {L.marked_sentence()}"
    elif grouped and intentional:
        full = f"{full} {L.INTENT_GROUPED}"
    elif intentional and "intent_p" in f.measurements:
        full = f"{full} {L.intent_sentence(f.measurements)}"

    slide = _slide_of(deck, n)
    prefix = L.slide_prefix(n, slide.hidden)
    return Description(
        headline=headline,
        short=f"{prefix}: {headline}",
        full=full,
        fix_label=L.fix_label(f, label, el),
        change_log=None if grouped else L.change_log(f, label, el),
    )
