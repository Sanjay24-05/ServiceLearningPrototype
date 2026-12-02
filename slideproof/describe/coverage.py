"""Plain-language statements about what this version of the tool does and does not check."""
from __future__ import annotations

from slideproof.i18n import t

CHECKS_RUN = ("objects that stick out past the slide edge", "stretched pictures",
              "overlapping objects", "low-resolution pictures", "titles out of line with the rest",
              "stray fonts", "empty or stray objects", "text that overflows its box", "small text",
              "low-contrast text", "content hidden behind other objects")
NOT_CHECKED_YET = ("text inside charts and diagrams",)

_NUMBER_WORDS = {1: "one", 2: "two", 3: "three", 4: "four", 5: "five", 6: "six",
                 7: "seven", 8: "eight", 9: "nine", 10: "ten", 11: "eleven", 12: "twelve",
                 13: "thirteen", 14: "fourteen", 15: "fifteen"}
_OPAQUE_KINDS = ("chart", "table", "other")


def plural(n: int, singular: str, plural_form: str | None = None) -> str:
    """'1 problem' / '2 problems' (never a literal '(s)')."""
    return f"{n} {singular if n == 1 else (plural_form or singular + 's')}"


def _join(items, comma: bool = False, word: str = "and") -> str:
    """'a and b', 'a, b and c'; with comma=True 'a, and b' / 'a, b, and c'."""
    items = list(items)
    if len(items) == 1:
        return items[0]
    return ", ".join(items[:-1]) + (f", {word} " if comma else f" {word} ") + items[-1]


def checks_run_items(lang: str = "en") -> list[str]:
    """The checks, one list item each, in the given language."""
    return t(lang, "checks_run")


def not_checked_sentence(lang: str = "en") -> str:
    return t(lang, "not_checked_sentence")


def cannot_check_sentence(lang: str = "en") -> str:
    return t(lang, "cannot_check_sentence")


def checked_sentence(lang: str = "en") -> str:
    return t(lang, "checked_sentence")


def unchecked_sentence(deck, lang: str = "en") -> str | None:
    """Mention objects that were skipped or are opaque (charts, tables, other)."""
    count = 0
    slides: list[int] = []
    for s in deck.slides:
        n = len(s.skipped_shapes) + sum(1 for e in s.elements if e.kind in _OPAQUE_KINDS)
        if n:
            count += n
            slides.append(s.index)
    if not count:
        return None
    return t(lang, "unchecked_sentence", count=count, slides=slides)


INTENT_COVERAGE = ('A small on-device model sorts findings that look like deliberate design '
                   'into "Probably intentional".')
